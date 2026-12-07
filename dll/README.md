# Building the DLL

This folder turns the patches in [`../patches/9.3.2`](../patches/9.3.2) into
`50_VanillaMouseKeyboard.dll`, a [SoH Mod Loader](https://github.com/Buloque/soh-mod-loader) plugin for the
**official** Ship of Harkinian 9.3.2. Players do not need any of this: download the release instead.

The same scripts also build the DLL for **Ocarina Story Co-op v1.0.5**: use
[`../patches/coop-1.0.5`](../patches/coop-1.0.5) on cranebeaker's fork at that commit, and the `soh.exe` and `soh.pdb`
of the same build (the release zip has no `.pdb`; the project's GitHub Actions Windows artifact does, while it has not
expired). Set `VMK_WORK` to a separate folder and `VMK_TARGET_NAME` to the name shown for a wrong executable.

## How it works

1. The official release zip includes `debug\soh.pdb`, which has the address of every function in `soh.exe`.
2. `build.py` compiles the files the mod touches, without whole-program optimisation, both as released and as
   patched, and keeps the functions that changed.
3. `prelink.py` links them against the addresses of the official executable. Game variables stay the game's own.
4. When the game starts, `plugin\plugin.cpp` checks that `soh.exe` is the expected one, maps the new code into memory
   and writes a jump at the start of each changed function. The file on disk is never modified.

Functions the compiler inlined have no start to redirect, so their callers are redirected (`inline_map.py` finds them).

## Automatic build

[`auto-build.yml`](../.github/workflows/auto-build.yml) checks every day for a new official Ship of Harkinian
release. For a new one it applies `patches/9.3.2`, builds the DLL and leaves a **draft** release. The game is not run
there, so the draft has to be tested before it is published. The draft notes compare the build with the tested one
(`baseline.json`); after testing a build that differs, run `python ci_report.py report.json --update`.
If a step fails, it opens an issue; close the issue to let it try again. It can also be started by hand from the
Actions tab. The Co-op build is not automated.

When the mod is ported to newer sources, update `PATCHES` in the workflow and the number in `VERSION`.
GitHub turns scheduled workflows off in a public repository after 60 days without activity; turn it on again in the
Actions tab.

## Requirements

- Visual Studio 2022 with **Desktop development with C++**, Python 3, Git and CMake
- Shipwright at tag `9.3.2` (with submodules), both patches applied
  (`0001` at the root, `0002` inside `libultraship`), **uncommitted**, and configured with CMake for x64
- The official 9.3.2 Windows zip, extracted
- The `include` folder of the [mod loader](https://github.com/Buloque/soh-mod-loader)

## Build

Tell the script where things are:

```powershell
$env:VMK_SOURCE = "C:\Dev\Shipwright"
```

```powershell
$env:VMK_BUILD_TREE = "C:\Dev\Shipwright\build\x64"
```

```powershell
$env:VMK_GAME_DIR = "C:\Dev\SoH-9.3.2"
```

```powershell
$env:VMK_LOADER_INCLUDE = "C:\Dev\soh-mod-loader\include"
```

Set `VMK_VCVARS` too if `vcvars64.bat` is not in the default Visual Studio 2022 Community folder. Then:

```powershell
python build.py
```

The DLL is written to `build\mod\`. These steps were run on the author's machine, where the source tree had already
been compiled once; a build from a freshly configured tree has not been tested.

A new Ship version needs the patches ported and the DLL rebuilt. Never distribute `soh.pdb`, `soh.exe` or game assets.
