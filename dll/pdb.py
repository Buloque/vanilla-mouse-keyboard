"""Minimal PDB (MSF 7.00) reader: public symbols and per-object-file procedures/data, as RVAs.

DbgHelp does not say which object file a static belongs to; the prelinker needs that to tell apart the many
file-scope statics that share a name.
"""
import struct

S_END, S_BLOCK32, S_LDATA32, S_GDATA32, S_PUB32 = 0x0006, 0x1103, 0x110C, 0x110D, 0x110E
S_LPROC32, S_GPROC32, S_LPROC32_ID, S_GPROC32_ID = 0x110F, 0x1110, 0x1146, 0x1147
S_THUNK32, S_INLINESITE, S_INLINESITE_END, S_PROC_ID_END, S_SEPCODE = 0x1102, 0x114D, 0x114E, 0x114F, 0x1132
PROCS = (S_LPROC32, S_GPROC32, S_LPROC32_ID, S_GPROC32_ID)


class Pdb:
    def __init__(self, path, exe_path):
        with open(path, "rb") as handle:
            self.data = handle.read()
        assert self.data.startswith(b"Microsoft C/C++ MSF 7.00"), "not a PDB 7 file"
        block, _, _, directory_bytes, _, map_block = struct.unpack_from("<IIIIII", self.data, 32)
        self.block = block
        count = (directory_bytes + block - 1) // block
        directory_blocks = struct.unpack_from(f"<{count}I", self.data, map_block * block)
        directory = b"".join(self._block(b) for b in directory_blocks)[:directory_bytes]
        streams = struct.unpack_from("<I", directory, 0)[0]
        sizes = struct.unpack_from(f"<{streams}I", directory, 4)
        offset = 4 + 4 * streams
        self.streams = []
        for size in sizes:
            size = 0 if size == 0xFFFFFFFF else size
            n = (size + block - 1) // block
            self.streams.append((struct.unpack_from(f"<{n}I", directory, offset), size))
            offset += 4 * n
        self.sections = self._sections(exe_path)
        self.tls_start = self._tls_start(exe_path)
        self._read_dbi()

    def _block(self, index):
        return self.data[index * self.block:(index + 1) * self.block]

    def stream(self, index):
        blocks, size = self.streams[index]
        return b"".join(self._block(b) for b in blocks)[:size]

    @staticmethod
    def _sections(exe_path):
        with open(exe_path, "rb") as handle:
            header = handle.read(0x2000)
        pe = struct.unpack_from("<I", header, 0x3C)[0]
        count = struct.unpack_from("<H", header, pe + 6)[0]
        start = pe + 24 + struct.unpack_from("<H", header, pe + 20)[0]
        return [struct.unpack_from("<I", header, start + 40 * i + 12)[0] for i in range(count)]

    def _tls_start(self, exe_path):
        with open(exe_path, "rb") as handle:
            data = handle.read()
        pe = struct.unpack_from("<I", data, 0x3C)[0]
        image_base = struct.unpack_from("<Q", data, pe + 24 + 24)[0]
        directory = struct.unpack_from("<I", data, pe + 24 + 112 + 8 * 9)[0]
        count = struct.unpack_from("<H", data, pe + 6)[0]
        start = pe + 24 + struct.unpack_from("<H", data, pe + 20)[0]
        for i in range(count):
            size, address, _, raw = struct.unpack_from("<IIII", data, start + 40 * i + 8)
            if address <= directory < address + size:
                return struct.unpack_from("<Q", data, raw + directory - address)[0] - image_base
        return None

    def rva(self, segment, offset):
        return self.sections[segment - 1] + offset if 0 < segment <= len(self.sections) else None

    @staticmethod
    def _records(blob, start, end):
        position = start
        while position + 4 <= end:
            length, kind = struct.unpack_from("<HH", blob, position)
            if length < 2:
                break
            yield kind, blob[position + 4:position + 2 + length]
            position += 2 + length

    @staticmethod
    def _name(body, offset):
        return body[offset:body.index(b"\0", offset)].decode("utf-8", "replace")

    def _read_dbi(self):
        dbi = self.stream(3)
        symrec = struct.unpack_from("<H", dbi, 20)[0]
        module_bytes = struct.unpack_from("<i", dbi, 24)[0]
        self.modules = []  # (module name, symbol stream, symbol bytes)
        position, end = 64, 64 + module_bytes
        while position < end:
            stream, symbol_bytes = struct.unpack_from("<HI", dbi, position + 34)
            name_end = dbi.index(b"\0", position + 64)
            name = dbi[position + 64:name_end].decode("utf-8", "replace")
            object_end = dbi.index(b"\0", name_end + 1)
            position = (object_end + 1 + 3) & ~3
            self.modules.append((name, stream, symbol_bytes))
        self.publics = {}  # decorated name -> (rva, is_function)
        self.globals = {}  # global (typed) data name -> rva
        records = self.stream(symrec)
        for kind, body in self._records(records, 0, len(records)):
            if kind == S_PUB32:
                flags, offset, segment = struct.unpack_from("<IIH", body, 0)
                rva = self.rva(segment, offset)
                if rva is not None:
                    self.publics[self._name(body, 10)] = (rva, bool(flags & 3))
            elif kind in (S_GDATA32, S_LDATA32):
                _, offset, segment = struct.unpack_from("<IIH", body, 0)
                rva = self.rva(segment, offset)
                if rva is not None:
                    self.globals[self._name(body, 10)] = rva

    def inline_hosts(self, names):
        """{function name: {(module name, host procedure)}} for every place the optimiser pasted one of `names`."""
        ipi = self.stream(4)
        header, first = struct.unpack_from("<II", ipi, 4)
        ids, index = {}, first
        for kind, body in self._records(ipi, header, len(ipi)):
            if kind in (0x1601, 0x1602):  # LF_FUNC_ID, LF_MFUNC_ID
                name = self._name(body, 8)
                if name in names:
                    ids[index] = name
            index += 1
        found = {}
        for module, stream, symbol_bytes in self.modules:
            if stream == 0xFFFF:
                continue
            blob = self.stream(stream)
            procedure = None
            for kind, body in self._records(blob, 4, symbol_bytes):
                if kind in PROCS:
                    procedure = self._name(body, 35)
                elif kind == S_INLINESITE:
                    inlinee = struct.unpack_from("<I", body, 8)[0]
                    if inlinee in ids:
                        found.setdefault(ids[inlinee], set()).add((module, procedure))
        return found

    def module(self, object_name):
        """Symbols of one object file: {'procs': {name: rva}, 'data': {name: [(function or None, rva)]}}.

        object_name is the end of the object's path, e.g. src\\code\\z_play.c.obj.
        """
        procs, data, found = {}, {}, False
        wanted = "\\" + object_name.replace("/", "\\").lower()
        for name, stream, symbol_bytes in self.modules:
            if not ("\\" + name.replace("/", "\\").lower()).endswith(wanted) or stream == 0xFFFF:
                continue
            found = True
            blob = self.stream(stream)
            scope = []  # enclosing procedure name per open scope
            for kind, body in self._records(blob, 4, symbol_bytes):
                if kind in PROCS:
                    offset, segment = struct.unpack_from("<IH", body, 28)
                    proc = self._name(body, 35)
                    rva = self.rva(segment, offset)
                    if rva is not None:
                        procs[proc] = rva
                    scope.append(proc)
                elif kind in (S_BLOCK32, S_INLINESITE, S_THUNK32, S_SEPCODE):
                    scope.append(scope[-1] if scope else None)
                elif kind in (S_END, S_INLINESITE_END, S_PROC_ID_END):
                    if scope:
                        scope.pop()
                elif kind in (S_LDATA32, S_GDATA32):
                    _, offset, segment = struct.unpack_from("<IIH", body, 0)
                    rva = self.rva(segment, offset)
                    if rva is not None:
                        data.setdefault(self._name(body, 10), []).append((scope[-1] if scope else None, rva))
        if not found:
            raise KeyError(f"object file not in PDB: {object_name}")
        return {"procs": procs, "data": data}
