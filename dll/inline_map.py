"""inlinee name -> host functions holding an inlined copy, for the whole official executable (slow; cached).

dbghelp resolves the cross-module inline records that whole-program optimisation leaves in the PDB.
  python inline_map.py <soh.exe> <folder of soh.pdb> <out.json>
"""
import collections
import ctypes
import ctypes.wintypes as wt
import json
import struct
import sys

import capstone

EXE, PDBDIR, OUT = sys.argv[1:4]


class SYMBOL_INFO(ctypes.Structure):
    _fields_ = [("SizeOfStruct", wt.ULONG), ("TypeIndex", wt.ULONG), ("Reserved", ctypes.c_ulonglong * 2),
                ("Index", wt.ULONG), ("Size", wt.ULONG), ("ModBase", ctypes.c_ulonglong), ("Flags", wt.ULONG),
                ("Value", ctypes.c_ulonglong), ("Address", ctypes.c_ulonglong), ("Register", wt.ULONG),
                ("Scope", wt.ULONG), ("Tag", wt.ULONG), ("NameLen", wt.ULONG), ("MaxNameLen", wt.ULONG),
                ("Name", ctypes.c_char * 1024)]


def load_pdb():
    dbg = ctypes.WinDLL("dbghelp")
    dbg.SymLoadModuleEx.restype = ctypes.c_ulonglong
    h = ctypes.c_void_p(0x7777)
    dbg.SymSetOptions(0x2 | 0x10)  # undname, load lines
    dbg.SymInitialize(h, PDBDIR.encode(), False)
    base = dbg.SymLoadModuleEx(h, None, EXE.encode(), None, ctypes.c_ulonglong(0x140000000), 0, None, 0)
    if not base:
        sys.exit("dbghelp could not load the executable's symbols")
    funcs = {}
    proto = ctypes.WINFUNCTYPE(wt.BOOL, ctypes.POINTER(SYMBOL_INFO), wt.ULONG, ctypes.c_void_p)

    def cb(info, size, ctx):
        s = info.contents
        if s.Tag == 5:  # SymTagFunction
            funcs[s.Address] = (s.Name.decode("utf-8", "replace"), s.Size)
        return True

    dbg.SymEnumSymbols(h, ctypes.c_ulonglong(base), b"*", proto(cb), None)
    return dbg, h, base, funcs


def inline_map(dbg, h, base, funcs):
    """inlinee name -> set of host function names that contain an inlined copy."""
    exe = open(EXE, "rb").read()
    pe = struct.unpack_from("<I", exe, 0x3C)[0]
    nsec = struct.unpack_from("<H", exe, pe + 6)[0]
    opt = struct.unpack_from("<H", exe, pe + 20)[0]
    sections = [struct.unpack_from("<8sIIII", exe, pe + 24 + opt + 40 * i) for i in range(nsec)]
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    dbg.SymAddrIncludeInlineTrace.argtypes = [ctypes.c_void_p, ctypes.c_ulonglong]
    result = collections.defaultdict(set)
    for address, (name, size) in funcs.items():
        rva = address - base
        for _, vsize, vaddr, rsize, raw in sections:
            if vaddr <= rva < vaddr + min(vsize, rsize):
                code = exe[raw + rva - vaddr: raw + rva - vaddr + size]
                break
        else:
            continue
        seen = set()
        for iaddr, _, _, _ in md.disasm_lite(code, address):
            count = dbg.SymAddrIncludeInlineTrace(h, iaddr)
            if not count:
                continue
            context, frame = wt.DWORD(), wt.DWORD()
            if not dbg.SymQueryInlineTrace(h, ctypes.c_ulonglong(iaddr), 0, ctypes.c_ulonglong(iaddr),
                                           ctypes.c_ulonglong(iaddr), ctypes.byref(context), ctypes.byref(frame)):
                continue
            for i in range(count):
                key = context.value + i
                if key in seen:
                    pass
                info = SYMBOL_INFO()
                info.SizeOfStruct = 88
                info.MaxNameLen = 1023
                disp = ctypes.c_ulonglong()
                if dbg.SymFromInlineContext(h, ctypes.c_ulonglong(iaddr), key, ctypes.byref(disp), ctypes.byref(info)):
                    result[info.Name.decode("utf-8", "replace")].add(name)
    return result


dbg, h, base, funcs = load_pdb()
result = inline_map(dbg, h, base, funcs)
if not result:
    sys.exit("no inlined functions found: the symbols do not match the executable")
with open(OUT, "w") as handle:
    json.dump({k: sorted(v) for k, v in result.items()}, handle)
