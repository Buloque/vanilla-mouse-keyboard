"""Zips the mod for one Ship version: the built DLL, the mod's textures and the install text. No game files."""
import argparse
import os
import re
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = ("mods/VanillaMouseKeyboard.o2r", "mods/VanillaMouseHD-PtBr.o2r")
FORBIDDEN = re.compile(r"(\.exe|\.pdb|oot[-\w]*\.o2r|soh\.o2r|\.z64|\.n64|\.v64)$", re.I)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dll", required=True)
    parser.add_argument("--textures", required=True, help="an earlier release zip of the mod to take the textures from")
    parser.add_argument("--ship", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    with open(os.path.join(HERE, "VERSION"), encoding="utf-8") as handle:
        mod = handle.read().strip()
    with open(os.path.join(HERE, "LEIA-ME.template.txt"), encoding="utf-8") as handle:
        readme = handle.read().replace("{mod}", mod).replace("{ship}", args.ship)

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, f"VanillaMouseKeyboard-{mod}-SoH-{args.ship}.zip")
    with zipfile.ZipFile(args.textures) as previous, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(args.dll, "plugins/50_VanillaMouseKeyboard.dll")
        for name in TEXTURES:
            archive.writestr(name, previous.read(name))
        archive.writestr("LEIA-ME-VanillaMouseKeyboard.txt", readme)
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
    if any(FORBIDDEN.search(name) for name in names):
        raise SystemExit(f"game files must not be distributed: {names}")
    print(path, names)


if __name__ == "__main__":
    main()
