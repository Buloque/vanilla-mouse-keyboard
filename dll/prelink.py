"""Links selected functions of freshly compiled object files against an already linked game executable.

Input: x64 COFF objects (compiled without /GL) plus the PDB of the target soh.exe.
Output: a C++ header with one memory image (code, data, unwind tables, entry thunks), the few relocations that can
only be applied at run time, and the list of host functions to redirect.

Resolution rules for a symbol referenced by our code:
  * a function being replaced or added            -> our code
  * a static function                             -> our copy (whole-program optimisation may have changed the host's)
  * anything else the host already has            -> the host's address, so state is shared
  * everything else (literals, constants, tables) -> our copy
Only sections reachable from the requested functions are kept.
"""
import ctypes
import os
import re
import struct

_dbghelp = ctypes.WinDLL("dbghelp")


def plain_name(name):
    """Qualified name without types, the way module symbol records spell it."""
    if not name.startswith("?"):
        return name
    buffer = ctypes.create_string_buffer(4096)
    _dbghelp.UnDecorateSymbolName(name.encode(), buffer, 4096, 0x1000)
    return buffer.value.decode("utf-8", "replace")

CODE, UNINIT, WRITE, EXEC, NRELOC_OVFL = 0x20, 0x80, 0x80000000, 0x20000000, 0x01000000
ADDR64, ADDR32, ADDR32NB, REL32, SECREL = 1, 2, 3, 4, 11  # REL32_1..5 follow REL32
EXTERNAL, STATIC, LABEL, WEAK = 2, 3, 6, 105


class Unresolved(Exception):
    def __init__(self, names):
        super().__init__("unresolved symbols: " + ", ".join(sorted(names)))
        self.names = set(names)


class Object:
    def __init__(self, path, module):
        self.path, self.module = path, module
        with open(path, "rb") as handle:
            data = handle.read()
        big = struct.unpack_from("<HH", data, 0) == (0, 0xFFFF)
        if big:
            section_count, symbol_pointer, symbol_count = struct.unpack_from("<III", data, 44)
            header_end, record = 56, 20
        else:
            section_count = struct.unpack_from("<H", data, 2)[0]
            symbol_pointer, symbol_count = struct.unpack_from("<II", data, 8)
            header_end, record = 20 + struct.unpack_from("<H", data, 16)[0], 18
        strings = symbol_pointer + symbol_count * record

        def string(offset):
            return data[strings + offset:data.index(b"\0", strings + offset)].decode("utf-8", "replace")

        self.symbols = [None] * symbol_count
        index = 0
        while index < symbol_count:
            at = symbol_pointer + index * record
            raw = data[at:at + 8]
            name = string(struct.unpack_from("<I", raw, 4)[0]) if raw[:4] == b"\0\0\0\0" else \
                raw.rstrip(b"\0").decode("utf-8", "replace")
            if big:
                value, section, kind, storage, aux = struct.unpack_from("<IiHBB", data, at + 8)
            else:
                value, section, kind, storage, aux = struct.unpack_from("<IhHBB", data, at + 8)
            symbol = {"name": name, "value": value, "section": section, "function": (kind >> 4) == 2,
                      "storage": storage, "weak_default": None}
            if storage == WEAK and aux:
                symbol["weak_default"] = struct.unpack_from("<I", data, at + record)[0]
            self.symbols[index] = symbol
            index += 1 + aux

        self.sections = []
        for i in range(section_count):
            at = header_end + 40 * i
            raw = data[at:at + 8].rstrip(b"\0").decode("utf-8", "replace")
            name = string(int(raw[1:])) if raw.startswith("/") else raw
            size, pointer, reloc_pointer = struct.unpack_from("<III", data, at + 16)
            reloc_count = struct.unpack_from("<H", data, at + 32)[0]
            flags = struct.unpack_from("<I", data, at + 36)[0]
            first = 0
            if flags & NRELOC_OVFL:
                reloc_count = struct.unpack_from("<I", data, reloc_pointer)[0]
                first = 1
            relocations = [struct.unpack_from("<IIH", data, reloc_pointer + 10 * r) for r in range(first, reloc_count)]
            body = bytes(size) if (flags & UNINIT) or not pointer else data[pointer:pointer + size]
            self.sections.append({"name": name, "data": body, "flags": flags, "relocations": relocations,
                                  "align": 1 << (((flags >> 20) & 0xF) - 1) if (flags >> 20) & 0xF else 16})
        # Uninitialised C globals are "common" symbols (no section, value = size): give each one its own storage.
        for symbol in self.symbols:
            if symbol and symbol["section"] == 0 and symbol["value"] and symbol["storage"] == EXTERNAL:
                self.sections.append({"name": ".bss", "data": bytes(symbol["value"]), "flags": UNINIT | WRITE,
                                      "relocations": [], "align": 16})
                symbol["section"], symbol["value"] = len(self.sections), 0


class Linker:
    def __init__(self, pdb, objects, replace, hooks=(), roots=(), known=None):
        """replace: {module: [function names]} to redirect in the host; added functions are pulled automatically."""
        self.pdb = pdb
        self.objects = objects
        self.replace = replace
        self.host = {}
        for obj in objects:
            if obj.module:
                try:
                    self.host[obj.module] = pdb.module(obj.module)
                except KeyError:  # nothing of this file survived as a separate symbol
                    self.host[obj.module] = {"procs": {}, "data": {}}
        for (module, name), rva in (known or {}).items():  # statics the PDB does not list
            if module in self.host:
                self.host[module]["procs"][name] = rva
        self.referenced = set()  # (object, section, offset) of our variables that kept code uses
        self.exports = {}  # external name -> (object, symbol) defined in our objects
        for obj in objects:
            for symbol in obj.symbols:
                if symbol and symbol["storage"] == EXTERNAL and symbol["section"] > 0:
                    self.exports.setdefault(symbol["name"], (obj, symbol))
        self.kept = []  # (object, section index)
        self.kept_set = set()
        self.queue = []
        self.unresolved = set()
        self.own_data = set()
        self.hooks = list(hooks)  # names of plugin functions the image can jump to
        self.extra_roots = list(roots)  # (module, name) to include without redirecting a host function
        self.initializers = []  # (object, symbol) of static initialisers the plugin must run
        self.missing_host = []  # replaced names without a standalone copy in the host

    def offset_of(self, obj, symbol):
        return self.offsets[(obj.path, symbol["section"] - 1)] + symbol["value"]

    # -- resolution ----------------------------------------------------------------------------------------------
    def host_lookup(self, obj, symbol):
        name, host = symbol["name"], self.host.get(obj.module)
        if symbol["storage"] == EXTERNAL:
            if name in self.pdb.publics:
                return self.pdb.publics[name]
            if name in self.pdb.globals:
                return self.pdb.globals[name], False
            return None
        if host is None:
            return None
        name = plain_name(name)
        if symbol["function"]:
            return (host["procs"][name], True) if name in host["procs"] else None
        found = {rva for _, rva in host["data"].get(name.split("::")[-1], []) + host["data"].get(name, [])}
        return (found.pop(), False) if len(found) == 1 else None

    def keep(self, obj, section_index):
        key = (obj.path, section_index)
        if key not in self.kept_set:
            self.kept_set.add(key)
            self.kept.append((obj, section_index))
            self.queue.append((obj, section_index))

    def target(self, obj, symbol):
        """('own', object, section index, offset) | ('host', rva, is_function) | ('base',) | None"""
        name = symbol["name"]
        if name == "__ImageBase":
            return ("base",)
        if symbol["section"] == 0 or symbol["section"] == -2:
            found = self.host_lookup(obj, dict(symbol, storage=EXTERNAL))
            if found:
                return ("host",) + found
            if name in self.exports:
                other, definition = self.exports[name]
                return self.target(other, definition)
            if symbol["weak_default"] is not None:
                return self.target(obj, obj.symbols[symbol["weak_default"]])
            self.unresolved.add(name)
            return None
        if symbol["section"] == -1:
            return ("host", None, False)
        section_index = symbol["section"] - 1
        section = obj.sections[section_index]
        is_code = bool(section["flags"] & CODE)
        replaced = name in self.replace.get(obj.module, ())
        section_symbol = symbol["storage"] == STATIC and name == section["name"]
        # Closure types are numbered per compilation: the same name in the host may be another lambda.
        if not replaced and not section_symbol and symbol["storage"] != LABEL and "<lambda_" not in name:
            if not (is_code and symbol["storage"] == STATIC):
                found = self.host_lookup(obj, symbol)
                if found:
                    return ("host",) + found
        if symbol["storage"] == EXTERNAL and name in self.exports and self.exports[name][0] is not obj \
                and not replaced:
            other, definition = self.exports[name]  # one shared copy of inline functions and variables
            return self.target(other, definition)
        if section["flags"] & WRITE and not section_symbol:
            self.referenced.add((obj.path, section_index, symbol["value"]))
            self.own_data.add(f"{obj.module}:{name}")
        self.keep(obj, section_index)
        return ("own", obj, section_index, symbol["value"])

    # -- link ----------------------------------------------------------------------------------------------------
    def collect(self):
        roots = {}
        for obj in self.objects:
            wanted = set(self.replace.get(obj.module, ()))
            for symbol in obj.symbols:
                if symbol and symbol["section"] > 0 and symbol["name"] in wanted and \
                        obj.sections[symbol["section"] - 1]["flags"] & CODE:
                    self.keep(obj, symbol["section"] - 1)
                    roots[(obj.module, symbol["name"])] = (obj, symbol)
        for obj in self.objects:
            for symbol in obj.symbols:
                if symbol and symbol["section"] > 0 and (obj.module, symbol["name"]) in self.extra_roots:
                    self.keep(obj, symbol["section"] - 1)
        for module, names in self.replace.items():
            for name in names:
                if (module, name) not in roots:
                    raise SystemExit(f"function not found in object: {module}:{name}")
        processed_pdata = set()
        while True:
            while self.queue:
                obj, index = self.queue.pop()
                for _, symbol_index, _ in obj.sections[index]["relocations"]:
                    self.target(obj, obj.symbols[symbol_index])
            added = False
            for obj in self.objects:  # unwind data of every kept function
                for index, section in enumerate(obj.sections):
                    if section["name"].startswith(".pdata") and (obj.path, index) not in processed_pdata \
                            and section["relocations"]:
                        symbol = obj.symbols[section["relocations"][0][1]]
                        if symbol["section"] > 0 and (obj.path, symbol["section"] - 1) in self.kept_set:
                            processed_pdata.add((obj.path, index))
                            self.keep(obj, index)
                            added = True
            if not added and not self.queue and not self.add_initializers():
                return roots

    def add_initializers(self):
        """Static initialisers of variables that live in our image (the host already ran its own)."""
        added = False
        done = {(o.path, s["section"]) for o, s in self.initializers}
        for obj in self.objects:
            for section in obj.sections:
                if not section["name"].startswith(".CRT$XCU"):
                    continue
                for _, symbol_index, _ in section["relocations"]:
                    symbol = obj.symbols[symbol_index]
                    if (obj.path, symbol["section"]) in done:
                        continue
                    code = obj.sections[symbol["section"] - 1]
                    for _, target_index, _ in code["relocations"]:
                        target = obj.symbols[target_index]
                        index = target["section"] - 1
                        if (obj.path, index, target["value"]) in self.referenced:
                            self.initializers.append((obj, symbol))
                            self.keep(obj, symbol["section"] - 1)
                            added = True
                            break
        return added

    def build(self):
        roots = self.collect()
        if self.unresolved:
            raise Unresolved(self.unresolved)
        image = bytearray()
        offsets = self.offsets = {}

        def align(n, a):
            return (n + a - 1) // a * a

        def place(predicate):
            for obj, index in self.kept:
                section = obj.sections[index]
                if predicate(section):
                    image.extend(bytes(align(len(image), max(section["align"], 4)) - len(image)))
                    offsets[(obj.path, index)] = len(image)
                    image.extend(section["data"])

        def page():
            image.extend(bytes(align(len(image), 0x1000) - len(image)))

        pdata = lambda s: s["name"].startswith(".pdata")
        # code
        place(lambda s: s["flags"] & CODE)
        host_thunks, entry_thunks = {}, {}

        def host_thunk(rva):
            """jmp [rip] to a host function, for fields that can only hold an offset inside this image."""
            if rva not in host_thunks:
                image.extend(bytes(align(len(image), 16) - len(image)))
                host_thunks[rva] = len(image)
                image.extend(b"\xFF\x25\x00\x00\x00\x00" + bytes(8))
            return host_thunks[rva]

        redirects = []  # (host rva, offset of our function)
        names = sorted(roots, key=str)
        for module, name in names:
            obj, symbol = roots[(module, name)]
            found = self.host_lookup(obj, symbol)
            if found:
                redirects.append((plain_name(name), found[0], offsets[(obj.path, symbol["section"] - 1)] + symbol["value"]))
            else:
                self.missing_host.append((module, name))

        # Entry thunks: host callers built with whole-program optimisation may rely on volatile registers surviving
        # a call, so everything but the return registers is preserved around our function.
        def thunk(target):
            image.extend(bytes(align(len(image), 16) - len(image)))
            start = len(image)
            code = bytearray(b"\x55\x48\x89\xE5\x48\x81\xEC\xE0\x00\x00\x00")  # push rbp; mov rbp,rsp; sub rsp,0xE0
            gprs = [(0x48, 0x4C), (0x48, 0x54), (0x4C, 0x44), (0x4C, 0x4C), (0x4C, 0x54), (0x4C, 0x5C)]
            for i, (rex, modrm) in enumerate(gprs):  # mov [rsp+0x60+8i], rcx rdx r8 r9 r10 r11 (32-bit offsets)
                code += bytes([rex, 0x89, modrm + 0x40, 0x24]) + struct.pack("<I", 0x60 + 8 * i)
            for i in range(1, 6):  # movups [rsp+0x90+16(i-1)], xmm1..5
                code += b"\x0F\x11" + bytes([0x84 | (i << 3), 0x24]) + struct.pack("<I", 0x90 + 16 * (i - 1))
            for i in range(8):  # copy stack arguments 5..12: mov rax,[rbp+0x30+8i]; mov [rsp+0x20+8i],rax
                code += b"\x48\x8B\x45" + bytes([0x30 + 8 * i]) + b"\x48\x89\x44\x24" + bytes([0x20 + 8 * i])
            code += b"\xE8" + struct.pack("<i", target - (start + len(code) + 5))
            for i, (rex, modrm) in enumerate(gprs):
                code += bytes([rex, 0x8B, modrm + 0x40, 0x24]) + struct.pack("<I", 0x60 + 8 * i)
            for i in range(1, 6):
                code += b"\x0F\x10" + bytes([0x84 | (i << 3), 0x24]) + struct.pack("<I", 0x90 + 16 * (i - 1))
            code += b"\x48\x89\xEC\x5D\xC3"  # mov rsp,rbp; pop rbp; ret
            image.extend(code)
            entry_thunks[start] = len(image)
            return start

        redirects = [(name, rva, thunk(target)) for name, rva, target in redirects]
        hook_slots, hook_entries = [], []
        for _ in self.hooks:  # entry thunk -> jmp [slot]; the plugin writes its function address into the slot
            image.extend(bytes(align(len(image), 16) - len(image)))
            jump = len(image)
            image.extend(b"\xFF\x25\x00\x00\x00\x00" + bytes(8))
            hook_slots.append(jump + 6)
            hook_entries.append(thunk(jump))
        # reserve room for host thunks referenced by unwind data before leaving the executable pages
        for obj, index in self.kept:
            section = obj.sections[index]
            if section["name"].startswith(".xdata"):
                for _, symbol_index, kind in section["relocations"]:
                    resolved = self.target(obj, obj.symbols[symbol_index])
                    if resolved and resolved[0] == "host" and kind == ADDR32NB:
                        host_thunk(resolved[1])
        page()
        code_end = len(image)
        # read-only data and unwind tables
        place(lambda s: not s["flags"] & CODE and not s["flags"] & WRITE and not pdata(s))
        unwind_info = len(image) + (-len(image) % 4)
        image.extend(bytes(unwind_info - len(image)))
        # UNWIND_INFO of the entry thunks: push rbp; mov rbp,rsp (frame register); sub rsp,0xE0
        image.extend(bytes([1, 11, 4, 0x05]) + bytes([11, 0x01]) + struct.pack("<H", 0xE0 // 8)
                     + bytes([4, 0x03, 1, 0x50]))
        image.extend(bytes(-len(image) % 4))
        functions = []  # RUNTIME_FUNCTION entries
        place(pdata)
        page()
        read_only_end = len(image)
        place(lambda s: s["flags"] & WRITE)
        page()

        absolute = []  # (offset, own offset)             -> *(u64*) = image + own
        imports64 = []  # (offset, host rva, addend)      -> *(u64*) = host + rva + addend
        relative = []  # (offset, extra, host rva, addend) -> rel32 to host
        nb = []  # (offset, host rva, addend)             -> signed (host + rva + addend) - image
        for obj, index in self.kept:
            section = obj.sections[index]
            base = offsets[(obj.path, index)]
            for position, symbol_index, kind in section["relocations"]:
                at = base + position
                resolved = self.target(obj, obj.symbols[symbol_index])
                if resolved[0] == "own":
                    _, other, other_index, value = resolved
                    destination = offsets[(other.path, other_index)] + value
                elif resolved[0] == "base":
                    destination = 0
                if kind == SECREL:
                    assert resolved[0] == "host", f"own thread-local variable in {obj.path}"
                    addend = struct.unpack_from("<I", image, at)[0]
                    struct.pack_into("<I", image, at, resolved[1] - self.pdb.tls_start + addend)
                    continue
                if kind == ADDR64:
                    addend = struct.unpack_from("<q", image, at)[0]
                    if resolved[0] == "host":
                        imports64.append((at, resolved[1], addend))
                    else:
                        absolute.append((at, destination + addend))
                    struct.pack_into("<q", image, at, 0)
                elif kind == ADDR32NB:
                    addend = struct.unpack_from("<i", image, at)[0]
                    if resolved[0] != "host":
                        struct.pack_into("<I", image, at, destination + addend)
                    elif section["name"].startswith(".xdata"):
                        struct.pack_into("<I", image, at, host_thunks[resolved[1]] + addend)
                    else:
                        nb.append((at, resolved[1], addend))
                elif REL32 <= kind <= REL32 + 5:
                    extra = 4 + (kind - REL32)
                    addend = struct.unpack_from("<i", image, at)[0]
                    if resolved[0] == "host":
                        relative.append((at, extra, resolved[1], addend))
                    else:
                        struct.pack_into("<i", image, at, destination + addend - (at + extra))
                else:
                    raise SystemExit(f"unsupported relocation type {kind} in {obj.path} {section['name']}")
            if pdata(section):
                for entry in range(0, len(section["data"]), 12):
                    functions.append(struct.unpack_from("<III", image, base + entry))
        functions += [(start, end, unwind_info) for start, end in entry_thunks.items()]
        functions.sort()
        function_table = len(image)
        for entry in functions:
            image.extend(struct.pack("<III", *entry))
        page()
        return {"image": bytes(image), "code_end": code_end, "read_only_end": read_only_end,
                "data_end": function_table, "function_table": function_table, "function_count": len(functions),
                "host_thunks": sorted((offset + 6, rva) for rva, offset in host_thunks.items()),
                "absolute": absolute, "imports64": imports64, "relative": relative, "nb": nb,
                "redirects": redirects, "hook_slots": hook_slots, "hook_entries": hook_entries,
                "initializers": [offsets[(o.path, s["section"] - 1)] + s["value"] for o, s in self.initializers]}


def write_header(result, path, timestamp, image_size):
    def table(name, kind, rows, template):
        body = ",\n".join("    " + template.format(*row) for row in rows) or "    {}"
        return f"static const {kind} {name}[] = {{\n{body}\n}};\nstatic const size_t {name}Count = {len(rows)};\n"

    image = result["image"]
    with open(path, "w", newline="\n") as out:
        out.write("// Generated by prelink.py. Do not edit.\n")
        out.write(f"static const unsigned long kHostTimeDateStamp = {timestamp}u;\n")
        out.write(f"static const unsigned long kHostSizeOfImage = {image_size}u;\n")
        for key, name in (("code_end", "kCodeEnd"), ("read_only_end", "kReadOnlyEnd"),
                          ("function_table", "kFunctionTable"), ("function_count", "kFunctionCount")):
            out.write(f"static const unsigned {name} = {result[key]}u;\n")
        out.write(f"static const unsigned char kImage[{len(image)}] = {{\n")
        for i in range(0, len(image), 32):
            out.write(",".join(str(b) for b in image[i:i + 32]) + ",\n")
        out.write("};\n")
        out.write(table("kHostThunks", "Pointer", result["host_thunks"], "{{{0}u, {1}u, 0}}"))
        out.write(table("kAbsolute", "Absolute", result["absolute"], "{{{0}u, {1}}}"))
        out.write(table("kImports64", "Pointer", result["imports64"], "{{{0}u, {1}u, {2}}}"))
        out.write(table("kRelative", "Relative", result["relative"], "{{{0}u, {1}u, {2}u, {3}}}"))
        out.write(table("kImageRelative", "Pointer", result["nb"], "{{{0}u, {1}u, {2}}}"))
        out.write(table("kRedirects", "Redirect", result["redirects"], '{{"{0}", {1}u, {2}u}}'))
        out.write(table("kInitializers", "unsigned", [(o,) for o in result["initializers"]], "{0}u"))


def host_identity(exe_path):
    with open(exe_path, "rb") as handle:
        header = handle.read(4096)
    pe = struct.unpack_from("<I", header, 0x3C)[0]
    return struct.unpack_from("<I", header, pe + 8)[0], struct.unpack_from("<I", header, pe + 24 + 56)[0]
