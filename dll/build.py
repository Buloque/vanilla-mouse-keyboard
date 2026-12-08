"""Builds the Vanilla Mouse/Keyboard plugin DLL for the official soh.exe.

  python build.py            -> build\\mod\\50_VanillaMouseKeyboard.dll

The mod's changed source files are compiled without whole-program optimisation, compared with the same files at the
official tag to find the changed functions, and prelinked against the symbols of the official executable.
"""
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

from pdb import Pdb
from srcdiff import functions_of
from prelink import CODE, EXTERNAL, LABEL, STATIC, WRITE, Linker, Object, Unresolved, host_identity, plain_name, \
    write_header

ROOT = os.path.dirname(os.path.abspath(__file__))
def setting(name, default):
    return os.path.abspath(os.environ.get(name, os.path.join(ROOT, default)))


# Set these to your folders (see README.md).
SOURCE = setting("VMK_SOURCE", "Shipwright")            # official 9.3.2 sources with the mod's patches applied
BUILD_TREE = setting("VMK_BUILD_TREE", os.path.join("Shipwright", "build", "x64"))   # same sources, after CMake
GAME = setting("VMK_GAME_DIR", "game")                  # official release zip, extracted
HOST = os.path.join(GAME, "soh.exe")
HOST_PDB = os.path.join(GAME, "debug", "soh.pdb")
VCVARS = setting("VMK_VCVARS", os.path.join(os.environ.get("ProgramFiles", "C:/Program Files"),
                                            "Microsoft Visual Studio/2022/Community/VC/Auxiliary/Build/vcvars64.bat"))
LOADER_INCLUDE = setting("VMK_LOADER_INCLUDE", os.path.join("soh-mod-loader", "include"))

TARGET_NAME = os.environ.get("VMK_TARGET_NAME", "o soh.exe oficial 9.3.2")   # shown for any other executable
WORK = setting("VMK_WORK", "build")             # one folder per target executable
BUILD = os.path.join(WORK, "mod")
HEAD = os.path.join(WORK, "head")               # sources as released, for comparison
OVERLAY = os.path.join(WORK, "overlay")
MOUSE = r"soh\soh\Enhancements\controls\Mouse.cpp"
WINDOW = r"libultraship\src\fast\backends\gfx_dxgi.cpp"

# Not compiled for the DLL:
#   OTRGlobals.cpp  its two changes are made by the plugin (extra controller button, no automatic mouse capture)
#   Context.cpp     only served the old launcher
SKIPPED = {r"soh\soh\OTRGlobals.cpp", r"libultraship\src\ship\Context.cpp"}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout


def modified_files():
    files = []
    for prefix in ("", "libultraship"):
        repo = os.path.join(SOURCE, prefix)
        names = git(repo, "diff", "--name-only", "--ignore-submodules", "HEAD").decode().split()
        files += [(prefix, name) for name in names]
    return files


def sync_head():
    for part in (r"soh\soh", r"soh\src", r"soh\include", r"soh\assets", r"libultraship\src", r"libultraship\include"):
        target = os.path.join(HEAD, part)
        if not os.path.isdir(target):
            shutil.copytree(os.path.join(SOURCE, part), target,
                            ignore=shutil.ignore_patterns("*.png", "*.o2r", "*.bin", "*.xml"))
    for prefix, name in modified_files():
        path = os.path.join(HEAD, prefix, name.replace("/", "\\"))
        content = git(os.path.join(SOURCE, prefix), "show", "HEAD:" + name)
        if not os.path.exists(path) or open(path, "rb").read() != content:
            with open(path, "wb") as handle:
                handle.write(content)


def write_overlay():
    """Fast3dGui gained a member in the mod; the host allocates the old size, so here it becomes a static."""
    with open(os.path.join(SOURCE, r"libultraship\include\fast\Fast3dGui.h"), encoding="utf-8") as handle:
        text = handle.read()
    old = "    GameImageRect mGameImageRect{};"
    assert old in text
    os.makedirs(os.path.join(OVERLAY, "fast"), exist_ok=True)
    path = os.path.join(OVERLAY, "fast", "Fast3dGui.h")
    content = text.replace(old, "    inline static GameImageRect mGameImageRect{};")
    if not os.path.exists(path) or open(path, encoding="utf-8").read() != content:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)


def write_glue():
    """Mouse.cpp plus a function that registers the init hooks the mod added (the host has the older ones)."""
    mouse = os.path.join(SOURCE, MOUSE)
    with open(mouse, encoding="utf-8") as handle:
        text = handle.read()
    old = git(SOURCE, "show", "HEAD:" + MOUSE.replace("\\", "/")).decode()
    pattern = re.compile(r"^static RegisterShipInitFunc (\w+)\(([^;]*)\);", re.M)
    existing = {m.group(1) for m in pattern.finditer(old)}
    added = [m for m in pattern.finditer(text) if m.group(1) not in existing]
    # The hash rewrites this file when Mouse.cpp changes; otherwise its object would be reused with the old code.
    lines = [f"// Mouse.cpp {hashlib.sha1(text.encode()).hexdigest()}", f'#include "{mouse.replace(chr(92), "/")}"', "",
             "static void Vmk_DisableAutoCapture() {",
             "    Ship::Context::GetRawInstance()->GetWindow()->SetAutoCaptureMouse(false);",
             "}", "",
             'extern "C" void Vmk_RegisterNew() {',
             "    static RegisterShipInitFunc autoCapture(Vmk_DisableAutoCapture);"]
    lines += [f"    static RegisterShipInitFunc {m.group(1)}Added({m.group(2)});" for m in added]
    lines += ["}", ""]
    path = os.path.join(BUILD, "vmk_glue.cpp")
    content = "\n".join(lines)
    os.makedirs(BUILD, exist_ok=True)
    if not os.path.exists(path) or open(path, encoding="utf-8").read() != content:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
    print("new init registrations:", [m.group(1) for m in added])
    return path


def compiler_environment():
    out = subprocess.run(f'cmd /c ""{VCVARS}" >nul && set"', capture_output=True, text=True, errors="replace").stdout
    return dict(line.split("=", 1) for line in out.splitlines() if "=" in line)


def find_tool(env, name):
    for directory in env.get("Path", env.get("PATH", "")).split(";"):
        if os.path.exists(os.path.join(directory, name)):
            return os.path.join(directory, name)
    raise SystemExit("tool not found: " + name)


_settings = {}


def project_settings(project):
    if project not in _settings:
        ns = {"m": "http://schemas.microsoft.com/developer/msbuild/2003"}
        for group in ET.parse(project).getroot().findall("m:ItemDefinitionGroup", ns):
            if "Release|x64" in group.get("Condition", ""):
                compile_ = group.find("m:ClCompile", ns)
                get = lambda tag: (compile_.findtext("m:" + tag, "", ns) or "")
                includes = [p for p in get("AdditionalIncludeDirectories").split(";") if p and "%(" not in p]
                defines = [p for p in get("PreprocessorDefinitions").split(";") if p and "%(" not in p]
                options = []
                words = iter(p.strip('"') for p in get("AdditionalOptions").split() if "%(" not in p)
                for word in words:
                    if word == "/external:I":  # two words; cl does not accept the pair from a response file
                        includes.append(next(words))
                    else:
                        options.append(word)
                _settings[project] = includes, defines, options
    return _settings[project]


def compile_one(env, path, obj, head=False):
    library = "libultraship" in path and not path.startswith(BUILD)
    project = os.path.join(BUILD_TREE, r"libultraship\src\libultraship.vcxproj" if library else r"soh\soh.vcxproj")
    includes, defines, options = project_settings(project)
    if head:
        old = SOURCE.lower().replace("\\", "/")
        includes = [HEAD + i.replace("\\", "/")[len(old):] if i.lower().replace("\\", "/").startswith(old + "/") and
                    os.path.isdir(HEAD + i.replace("\\", "/")[len(old):]) else i for i in includes]
    else:
        includes = [OVERLAY, *includes, os.path.join(SOURCE, "libultraship", "include", "fast")]
    if os.path.exists(obj) and os.path.getmtime(obj) > os.path.getmtime(path):
        return obj
    os.makedirs(os.path.dirname(obj), exist_ok=True)
    language = ["/std:c++20"] if path.endswith(".cpp") else ["/std:clatest"]
    args = ["/nologo", "/c", "/O2", "/Oi", "/Gy", "/Gw", "/MT", "/GS-", "/EHsc", "/utf-8", "/bigobj", "/w",
            "/fp:precise", "/permissive-", "/Zc:preprocessor", *language, *options, *["/I" + i for i in includes],
            *["/D" + d for d in defines], "/Fo" + obj, path]
    response = obj + ".rsp"
    with open(response, "w", encoding="utf-8") as handle:
        handle.write(" ".join('"' + a.replace('"', '\\"') + '"' for a in args))
    result = subprocess.run([find_tool(env, "cl.exe"), "@" + response], env=env, cwd=os.path.dirname(obj),
                            capture_output=True, text=True, errors="replace",
                            creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    if result.returncode:
        if os.path.exists(obj):
            os.remove(obj)
        raise SystemExit(f"compile failed: {path}\n{result.stdout[-4000:]}")
    print("  compiled", os.path.relpath(path, ROOT if path.startswith(ROOT) else SOURCE), flush=True)
    return obj


def module_of(source):
    """PDB object name of a source file, from its path relative to the source tree."""
    if source.startswith("libultraship\\src\\"):
        return "libultraship.dir\\" + source[len("libultraship\\src\\"):] + ".obj"
    return source[len("soh\\"):] + ".obj"


def object_path(folder, source):
    return os.path.join(folder, "obj", source.replace("\\", "_") + ".obj")


# -- what changed ------------------------------------------------------------------------------------------------

def normalise(name):
    return re.sub(r"\?A0x[0-9a-f]{8}", "?A0x", name)


def signatures(obj):
    """{function name: digest} and {data name: digest} of everything the object defines."""
    cache = {}

    def section_digest(index, stack):
        if index in cache:
            return cache[index]
        if index in stack:
            return "cycle"
        section = obj.sections[index]
        body = section["data"]
        digest = hashlib.sha1()
        digest.update(body.replace(HEAD.encode(), SOURCE.encode()))
        for position, symbol_index, kind in section["relocations"]:
            symbol = obj.symbols[symbol_index]
            name = symbol["name"]
            if symbol["section"] > 0 and (name.startswith("??_C@") or name.startswith("$") or "<lambda_" in name
                                          or name == obj.sections[symbol["section"] - 1]["name"]):
                ref = section_digest(symbol["section"] - 1, stack | {index}) + f"+{symbol['value']}"
            else:
                ref = normalise(name)
            digest.update(f"{position}:{kind}:{ref};".encode())
        result = digest.hexdigest()
        if not stack:
            cache[index] = result
        return result

    functions, data = {}, {}
    for symbol in obj.symbols:
        if not symbol or symbol["section"] <= 0 or symbol["storage"] not in (EXTERNAL, STATIC):
            continue
        section = obj.sections[symbol["section"] - 1]
        name = symbol["name"]
        if name == section["name"] or name.startswith(("$", "??_C@", "__real@", "__xmm@")) or "<lambda_" in name:
            continue
        if section["flags"] & CODE:
            if symbol["function"]:
                functions[normalise(name)] = (section_digest(symbol["section"] - 1, set()), name)
        elif not section["name"].startswith((".pdata", ".xdata", ".debug", ".CRT", ".chks", ".voltbl")):
            data[normalise(name)] = (section_digest(symbol["section"] - 1, set()), name,
                                     bool(section["flags"] & WRITE))
    return functions, data


def funclet(name):
    """Unwind and catch fragments belong to their parent function and must never be redirected on their own."""
    return "dtor$" in name or "catch$" in name


def bodies(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    lines = text.split("\n")
    result = {}
    for name, first, last in functions_of(text):
        result.setdefault(name.split("::")[-1], []).append("\n".join(lines[first - 1:last]))
    return result


def edited(source, names):
    new, old = bodies(os.path.join(SOURCE, source)), bodies(os.path.join(HEAD, source))
    result = []
    for name in names:
        short = plain_name(name).split("::")[-1]
        if short not in new or short not in old or new[short] != old[short]:
            result.append(name)
    return result


def compare(env, sources):
    """{source: [changed functions that already existed]}, new function names, changed data."""
    changed, added, changed_data = {}, {}, {}
    for source in sources:
        if source.endswith(".h"):
            continue
        new = Object(compile_one(env, os.path.join(SOURCE, source), object_path(BUILD, source)), module_of(source))
        old = Object(compile_one(env, os.path.join(HEAD, source), object_path(HEAD, source), head=True),
                     module_of(source))
        new_functions, new_data = signatures(new)
        old_functions, old_data = signatures(old)
        changed[source] = [real for key, (digest, real) in new_functions.items()
                           if key in old_functions and old_functions[key][0] != digest and not funclet(real)]
        # Elsewhere most differences are only __LINE__ values in drawing macros. Mouse.cpp changed a macro
        # (mouse on by default) that alters functions whose text is the same.
        if source.startswith("soh\\") and source != MOUSE:
            changed[source] = edited(source, changed[source])
        added[source] = [real for key, (_, real) in new_functions.items() if key not in old_functions]
        changed_data[source] = [real for key, (digest, real, _) in new_data.items()
                                if key in old_data and old_data[key][0] != digest]
    return changed, added, changed_data


def sources_by_module(pdb):
    """module name in the PDB -> source path relative to SOURCE."""
    result = {}
    for name, _, _ in pdb.modules:
        lower = name.replace("/", "\\")
        for marker, prefix in (("libultraship.dir\\", "libultraship\\src\\"), ("soh.dir\\", "soh\\")):
            if marker in lower and lower.endswith(".obj"):
                source = prefix + lower.split(marker, 1)[1][:-4]
                if os.path.exists(os.path.join(SOURCE, source)):
                    result[name] = source
    return result


_texts = {}


def source_texts(project=r"soh\soh.vcxproj"):
    """The sources that are part of the game (the tree also holds files nothing compiles)."""
    if not _texts:
        built = set()
        for vcxproj in (project, r"libultraship\src\libultraship.vcxproj"):
            ns = "{http://schemas.microsoft.com/developer/msbuild/2003}"
            for item in ET.parse(os.path.join(BUILD_TREE, vcxproj)).getroot().iter(ns + "ClCompile"):
                if item.get("Include") and not any("true" == (c.text or "") for c in item.findall(ns + "ExcludedFromBuild")):
                    built.add(os.path.normcase(os.path.normpath(item.get("Include"))))
        for part in (r"soh\src", r"soh\soh", r"libultraship\src"):
            for directory, _, files in os.walk(os.path.join(SOURCE, part)):
                if "dev-bridge" in directory:
                    continue
                for file in files:
                    path = os.path.join(directory, file)
                    if file.endswith((".c", ".cpp")) and os.path.normcase(os.path.normpath(path)) in built:
                        with open(path, encoding="utf-8", errors="replace") as handle:
                            _texts[os.path.relpath(path, SOURCE)] = handle.read()
    return _texts


def find_definitions(names):
    """Source files that define functions or variables the optimiser removed from the host."""
    found = {}
    for name in names:
        plain = plain_name(name)
        parts = plain.split("::")
        short = re.escape(parts[-1])
        patterns = [r'^(?:extern "C" )?(?!extern|static|return|else)(?:[\w:<>,\*&]+[ 	\*&]+)+' + short +
                    r"\s*\([^;{]*\)\s*(?:const\s*)?\{",
                    r'^(?:extern "C" )?(?!extern|static|typedef|#)[A-Za-z_][\w \*]*[ \*]' + short +
                    r"\s*(?:\[[^\]\r\n]*\])*\s*(?:=|;)"]
        if len(parts) > 1:
            patterns.insert(0, r"^(?!\s)[^\r\n;=(]*\b" + re.escape(parts[-2] + "::" + parts[-1]) + r"\s*\([^;{]*\)\s*(?:const\s*)?[:{]")
        for pattern in patterns:
            regex = re.compile(pattern, re.M)
            hits = [path for path, text in source_texts().items() if regex.search(text)]
            if hits:
                found[name] = hits[0]
                break
    return found


def call_site(pdb, callers, callee):
    """RVA of the single `call callee` inside the first of `callers` that has one.

    Where OTRGlobals' constructor does not call it directly, the compiler kept std::make_shared's helper apart.
    """
    with open(HOST, "rb") as handle:
        data = handle.read()
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    start = pe + 24 + struct.unpack_from("<H", data, pe + 20)[0]
    size, address, _, raw = struct.unpack_from("<IIII", data, start + 8)
    target = pdb.publics[callee][0]
    for caller in callers:
        names = [name for name in pdb.publics if name.startswith(caller)]
        if len(names) != 1:
            continue
        begin = pdb.publics[names[0]][0]
        end = min(rva for rva, _ in pdb.publics.values() if rva > begin)
        found = []
        for rva in range(begin, end - 4):
            at = raw + rva - address
            if data[at] == 0xE8 and rva + 5 + struct.unpack_from("<i", data, at + 1)[0] == target:
                found.append(rva)
        if found:
            assert len(found) == 1, f"expected one call to {callee} in {names[0]}, found {len(found)}"
            return found[0]
    raise SystemExit(f"no call to {callee} found in {callers}")


CONTROL_DECK_CALLERS = ("??0OTRGlobals@@QEAA@XZ", "??$_Construct_in_place@VControlDeck@LUS@@")


def window_procedure(pdb):
    """libultraship has public symbols only: the window procedure is the function Init installs in the window class."""
    import capstone
    with open(HOST, "rb") as handle:
        data = handle.read()
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    start = pe + 24 + struct.unpack_from("<H", data, pe + 20)[0]
    size, address, _, raw = struct.unpack_from("<IIII", data, start + 8)
    inits = [rva for name, (rva, _) in pdb.publics.items() if name.startswith("?Init@GfxWindowBackendDXGI@Fast@@")]
    assert len(inits) == 1
    end = min(rva for rva, _ in pdb.publics.values() if rva > inits[0])
    starts = {rva for rva, function in pdb.publics.values() if function}
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    found = set()
    for i in decoder.disasm(data[raw + inits[0] - address:raw + end - address], inits[0]):
        match = re.fullmatch(r"\w+, \[rip ([+-]) (0x[0-9a-f]+|\d+)\]", i.op_str)
        if i.mnemonic == "lea" and match:
            target = i.address + i.size + int(match.group(2), 0) * (1 if match.group(1) == "+" else -1)
            if address <= target < address + size and target not in starts:
                found.add(target)
    # Several callbacks are installed there; the window procedure is the one that logs under its own name.
    name = next(rva for symbol, (rva, _) in pdb.publics.items() if "Fast?3?3gfx_dxgi_wnd_proc@" in symbol)
    matches = []
    for candidate in found:
        limit = min([c for c in found if c > candidate] + [candidate + 0x1000])
        for i in decoder.disasm(data[raw + candidate - address:raw + limit - address], candidate):
            match = re.fullmatch(r"\w+, \[rip ([+-]) (0x[0-9a-f]+|\d+)\]", i.op_str)
            if match and i.address + i.size + int(match.group(2), 0) * (1 if match.group(1) == "+" else -1) == name:
                matches.append(candidate)
                break
    assert len(matches) == 1, f"window procedure candidates: {[hex(f) for f in matches]}"
    return matches[0]


def build():
    env = compiler_environment()
    write_overlay()
    sync_head()
    glue = write_glue()
    pdb = Pdb(HOST_PDB, HOST)

    sources = []
    for prefix, name in modified_files():
        source = os.path.join(prefix, name.replace("/", "\\"))
        if source.endswith((".c", ".cpp")) and source not in SKIPPED:
            sources.append(source)
    changed, added, changed_data = compare(env, sources)

    # Changed functions the optimiser pasted into other functions: those other functions are replaced too.
    inline_json = os.path.join(WORK, "host-inline.json")
    if not os.path.exists(inline_json):
        subprocess.run([sys.executable, os.path.join(ROOT, "inline_map.py"), HOST, os.path.dirname(HOST_PDB),
                        inline_json], check=True)
    with open(inline_json) as handle:
        inline_map = json.load(handle)
    home = {}  # host procedure -> source file
    for module, source in sources_by_module(pdb).items():
        for procedure in pdb.module(source and module_of(source))["procs"] if source.startswith("soh\\") else ():
            home.setdefault(procedure, source)
    inline_extra = {}
    for source, names in changed.items():
        for name in names:
            for procedure in inline_map.get(plain_name(name), ()):
                if procedure.startswith(("std::", "`")):
                    continue  # lambda call wrappers: the replaced registration creates its own
                if procedure not in home:
                    raise SystemExit(f"{plain_name(name)} is inlined into {procedure}, whose source is unknown")
                inline_extra.setdefault(home[procedure], set()).add(procedure)

    all_sources = list(dict.fromkeys(sources + sorted(inline_extra)))
    objects = {}
    while True:
        for source in all_sources:
            if source not in objects:
                if source == MOUSE:
                    path = compile_one(env, glue, object_path(BUILD, "vmk_glue.cpp"))
                else:
                    path = compile_one(env, os.path.join(SOURCE, source), object_path(BUILD, source))
                objects[source] = Object(path, module_of(source))
        replace = {}
        for source in all_sources:
            names = list(changed.get(source, ()))
            for procedure in inline_extra.get(source, ()):
                found = [s["name"] for s in objects[source].symbols
                         if s and s["section"] > 0 and s["function"] and plain_name(s["name"]) == procedure]
                if not found:  # the game would silently keep running its old inlined copy
                    raise SystemExit(f"{procedure} holds an inlined changed function but {source} does not emit it")
                names += found
            if names:
                replace[module_of(source)] = list(dict.fromkeys(names))
        linker = Linker(pdb, [objects[s] for s in all_sources], replace, hooks=["ControlDeck"],
                        known={(module_of(WINDOW), "Fast::gfx_dxgi_wnd_proc"): window_procedure(pdb)},
                        roots=[(module_of(MOUSE), "Vmk_RegisterNew")])
        try:
            result = linker.build()
            break
        except Unresolved as error:
            found = find_definitions(error.names)
            more = sorted(set(found.values()) - set(all_sources))
            print("  also needed:", more)
            if not more:
                raise SystemExit("unresolved:\n  " + "\n  ".join(sorted(error.names)))
            all_sources += more

    glue_object = objects[MOUSE]
    register = next(s for s in glue_object.symbols if s and s["name"] == "Vmk_RegisterNew")
    constructor = "??0ControlDeck@LUS@@QEAA@V?$vector@IV?$allocator@I@std@@@std@@@Z"
    header = os.path.join(BUILD, "image.h")
    write_header(result, header, *host_identity(HOST))
    with open(header, "a", encoding="utf-8") as out:
        out.write(f'#define VMK_TARGET_NAME L"{TARGET_NAME}"\n')
        out.write(f"static const unsigned kRegisterNew = {linker.offset_of(glue_object, register)}u;\n")
        out.write(f"static const unsigned kHookSlot = {result['hook_slots'][0]}u;\n")
        out.write(f"static const unsigned kHookEntry = {result['hook_entries'][0]}u;\n")
        out.write(f"static const unsigned kHookCall = {call_site(pdb, CONTROL_DECK_CALLERS, constructor)}u;\n")
        out.write(f"static const unsigned kControlDeckCtor = {pdb.publics[constructor][0]}u;\n")
        out.write(f"static const unsigned kOtrInstance = {pdb.publics['?Instance@OTRGlobals@@2PEAV1@EA'][0]}u;\n")

    # What a human has to check: state that should be the game's but became a private copy, and data the mod changed.
    report = {
        "changed": {s: sorted(plain_name(n) for n in v) for s, v in changed.items()},
        "new": {s: sorted(plain_name(n) for n in v) for s, v in added.items()},
        "changed_data": {s: sorted(plain_name(n) for n in v) for s, v in changed_data.items() if v},
        "redirects": sorted(name for name, _, _ in result["redirects"]),
        "not_redirected": sorted(f"{m}: {plain_name(n)}" for m, n in linker.missing_host),
        "own_writable": sorted(linker.own_data),
        "initializers": [f"{o.module}: {plain_name(s['name'])}" for o, s in linker.initializers],
    }
    # For the tests: where our variables are inside the image (base = target of the jump at a redirect - entry).
    variables = {}
    for obj in linker.objects:
        for symbol in obj.symbols:
            if symbol and symbol["section"] > 0 and (obj.path, symbol["section"] - 1, symbol["value"]) in linker.referenced:
                variables[plain_name(symbol["name"])] = linker.offset_of(obj, symbol)
    first = result["redirects"][0]
    report["anchor"] = {"rva": first[1], "entry": first[2]}
    report["variables"] = variables
    with open(os.path.join(BUILD, "report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=1)

    dll = os.path.join(BUILD, "50_VanillaMouseKeyboard.dll")
    args = [find_tool(env, "cl.exe"), "/nologo", "/LD", "/O2", "/MT", "/EHsc", "/std:c++20", "/utf-8", "/DUNICODE",
            "/D_UNICODE", "/I" + BUILD, "/I" + ROOT, "/I" + LOADER_INCLUDE, "/Fo" + BUILD + "\\", "/Fe" + dll,
            os.path.join(ROOT, "plugin", "plugin.cpp"), "user32.lib"]
    done = subprocess.run(args, env=env, cwd=BUILD, capture_output=True, text=True, errors="replace",
                          creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    if done.returncode:
        raise SystemExit("plugin build failed\n" + done.stdout[-4000:])
    print(f"redirects {len(result['redirects'])} | not redirected {len(linker.missing_host)} | own writable "
          f"{len(linker.own_data)} | initialisers {len(linker.initializers)} | image {len(result['image'])}")
    print("built", dll)


if __name__ == "__main__":
    sys.exit(build())
