<p align="center">
  <img src="docs/images/icon.png" alt="Vanilla Mouse/Keyboard icon" width="160">
</p>

<h1 align="center">Vanilla Mouse/Keyboard</h1>

<p align="center"><b>Hyrule, point and click.</b><br>
Real mouse and keyboard support for <i>Ocarina of Time</i> on Ship of Harkinian, menus included.</p>

<p align="center"><b>English</b> · <a href="README.pt-BR.md">Português (Brasil)</a></p>

---

## About

Playing on PC should not mean pretending your keyboard is a gamepad. This mod teaches the **original menus** to
understand a mouse: hover a file and click it, drag an item onto a C button, buy from a shop shelf by pointing at it,
type your save name on your real keyboard. In the field, the mouse moves the camera, swings the sword, raises the
shield and spins, and the ocarina sits right under your fingers on WASD.

The game keeps its vanilla look. Plug in a controller and it still works, with the on-screen prompts switching back to
controller icons.

### Highlights

- 🖱️ **Clickable menus:** title screen, File Select (copy, erase, options, name entry), pause menu and map, dialogue
  choices, shops, Game Over and the Boss Rush menu.
- ⚔️ **Mouse combat:** camera, first-person aiming, attack and shield on the mouse buttons, shield tilting and the spin
  attack by circling the mouse.
- 🎵 **Keyboard ocarina:** W/A/S/D and Q, or the left mouse button for the A note.
- 💬 **A dedicated Chat key (F):** talk, open, read, put away and dive without accidentally rolling.
- 🎨 **Matching button prompts,** with optional HD icon packs (English, or Portuguese including the title screen).
- 🖥️ **Many window shapes:** 4:3, widescreen, ultrawide and *Advanced Resolution* were covered in testing.

> **Status:** a fan project in active testing. It is delivered as **source patches** that you compile yourself: there is
> no ready-made download, and no game files are included.

## Installation (Windows)

### What you need

| Requirement | Notes |
|---|---|
| Windows 10 or 11, 64-bit | Only Windows 11 was tested |
| [Visual Studio **2022** Community (installer)](https://aka.ms/vs/17/release/vs_community.exe) | Install **Desktop development with C++**, including **MSVC v143** and a **Windows SDK**. Visual Studio 2026 alone does not work with the commands below |
| [Git](https://git-scm.com/download/win) | |
| [Python 3](https://www.python.org/downloads/) | Used to generate `soh.o2r` |
| [CMake](https://cmake.org/download/) 3.26 or newer | |
| 8 GB of RAM or more | |
| About 15 GB of free disk space | A fresh Release build from these steps took about 10 GB |
| Internet connection | The first configuration downloads the libraries (through vcpkg); it can take a long time |
| **Your own** *Ocarina of Time* ROM | A version [supported by Ship of Harkinian](https://github.com/HarbourMasters/Shipwright#readme). Do not ask for ROMs here |

### Step by step

While installing Git, Python and CMake, choose the option that **adds them to PATH**; then open a new PowerShell window
and check that `git --version`, `python --version` and `cmake --version` answer.

Open **PowerShell** in an empty folder with a short path (for example `C:\Dev`) and run each block in order. On the
test PC (4 threads) steps 1 and 2 took about 30 seconds, and the three `cmake` commands of step 3 about 37 minutes in
total (about 11 of them in the first, which also downloads and builds the libraries).

**1. Download the game source this mod is built on** (the [`ocarina-coop`](https://github.com/cranebeaker/ocarina-coop)
fork, at a fixed commit):

```powershell
git clone https://github.com/cranebeaker/ocarina-coop.git ShipMouse
```

```powershell
git -C ShipMouse checkout 7b912675f2e0627fb5c9a7e4a5ae937e574160f1
```

```powershell
git -C ShipMouse submodule update --init --recursive
```

**2. Download the mod and apply it:**

```powershell
git clone https://github.com/Buloque/vanilla-mouse-keyboard.git
```

```powershell
powershell -ExecutionPolicy Bypass -File .\vanilla-mouse-keyboard\scripts\apply-patches.ps1 -ShipSource .\ShipMouse
```

You should see two `OK:` lines, one for each patch. If the script stops with an error, nothing was compiled yet: start
again from a clean copy (step 1).

**3. Compile:**

```powershell
cd ShipMouse
```

```powershell
cmake -S . -B build/x64 -G "Visual Studio 17 2022" -T v143 -A x64
```

```powershell
cmake --build build/x64 --target GenerateSohOtr --config Release
```

```powershell
cmake --build build/x64 --target soh --config Release
```

`GenerateSohOtr` creates `soh.o2r`, which carries the mod's mouse icons. Do not reuse a `soh.o2r` from another build.

**4. Play:**

1. Go to `ShipMouse\x64\Release`. Keep `soh.exe`, `soh.o2r` and the `assets` folder together.
2. For better controller detection, copy `ShipMouse\build\x64\gamecontrollerdb.txt` there too.
3. Run `soh.exe`. On the first launch, point it to your ROM so it can create `oot.o2r`.
4. The fork this mod is built on shows a **Zelda Online** panel at launch until you turn it off. To play offline, press
   **Esc**, go to **Network > Zelda Online** and click **Disable** (the choice is saved).
5. Click to start. Press **Esc** for the Ship menu.

> **Already use Ship of Harkinian?** Keep this build in its own folder, and back up your saves and
> `shipofharkinian.json` before copying anything into it. Saves from other builds were not tested.

### Optional HD icons

Copy **one** of these into the game's `mods` folder, and keep *Alt Assets* enabled (the **Tab** key toggles it):

| Pack | What it does |
|---|---|
| `pack/VanillaMouseHD.o2r` | HD mouse icons, "Decide / Cancel" |
| `pack/VanillaMouseHD-PtBr.o2r` | HD mouse icons, "Decidir / Cancelar" and "CLIQUE PARA INICIAR" on the title screen |

To turn it off, remove the file or disable it in the Mod Menu.

### Updating or removing

The mod is compiled into the game. To update, clone a fresh copy of the source (step 1) and apply the new patches; to
remove it, just use your previous Ship of Harkinian folder.

## Controls

| Mouse | In menus | In gameplay |
|---|---|---|
| Move | Point and highlight | Camera, aiming; switch target while Z-targeting |
| Left button | Confirm | Sword (B). Circle the mouse and click for a spin attack |
| Right button | Back (closes the pause menu) | Shield (R). Move while holding to tilt it |
| Wheel | Turn pause menu pages | |

| Keyboard (defaults) | Action |
|---|---|
| W A S D | Move |
| F | Chat: A without rolling |
| X or Ctrl | A |
| C | B |
| Space | Z-target |
| R / Q | R / L |
| E | Start (pause) |
| N, 1, 2, 3 | C-Up, C-Left, C-Down, C-Right |
| T, G, V, H | D-Pad up, down, left, right |
| Ocarina: W A S D, Q | C-Up, C-Left, C-Down, C-Right, A (left click also plays A, right click stops) |
| Esc | Ship menu |

These are the defaults of a **new profile**. If you already have saved controls, your keys are kept (only F/Chat and
D-Pad left may move, and missing ocarina note keys are added); to get this layout, reset the keyboard mappings in the
controller editor.

Keys can be changed in the controller editor. Useful options there: **Enable Mouse Controls**, **Chat Key (F) Can Roll**
and **Customize Ocarina Controls** (the old mode, with mouse pitch).

### Settings the mod changes for you

The first time it runs, even on an existing profile, the mod turns on Free Look, right-stick aiming and moving in first
person, and turns off aim, shield and camera inversion and first-person auto-centering. *Customize Ocarina Controls* is
off by default (profiles from an earlier version of this mod get it turned off once). On existing profiles the keyboard's
D-Pad left also moves to **V** so that **F** can be Chat (only if you were still on the old defaults).

## Not tested yet

- **PAL ROMs:** the PAL name entry screen was never run.
- **German, French and Japanese** hint strips were never seen in the game (only the English and Portuguese ones).
- **Linux, macOS** and any platform other than Windows 11.
- **A complete Boss Rush** with real fights through the credits (only the flow was exercised).
- **The official Ship of Harkinian source:** the patches target the fork and commit above only.
- **Playing the Release build:** a fresh build from these steps opened and showed the title screen (also with the
  Portuguese pack), but gameplay testing used the Debug build.
- **These instructions on a brand-new PC:** they were followed from download to title screen in an empty folder, on a PC
  that already had Visual Studio Build Tools 2022, Git, Python and CMake. Creating `oot.o2r` from a ROM on first launch
  was skipped (an existing file was used).
- The fork's **online co-op features**, **Randomizer** play and **Master Quest** together with the mouse.
- Minigames such as fishing have no special mouse handling; they use the normal gameplay controls.

## Known and possible issues

- In a tall 700x1000 window the game got stuck at launch in 3 of 6 attempts (`imgui` assertion, cause unknown, seen
  with the test launcher).
- In one of two measurements, clicking a shop shelf arrow made no sound.
- With the classic font, the English "CLICK TO START" has slightly uneven letter spacing.
- Using both HD packs at once is not supported: pick one.
- With an old `soh.o2r` (without the mod's textures) the File Select hint strip can look corrupted.
- Texture or translation packs that replace the same icons may override the mod's prompts.
- Existing keyboard or camera preferences may be changed by the first-run settings above.

## Found a problem? Open an issue

Anything at all, whether a bug, a question or an idea: just
[**open an issue**](https://github.com/Buloque/vanilla-mouse-keyboard/issues/new/choose). English or Portuguese are both
welcome. It helps a lot to include your Windows version, window size or resolution, installed mods, what you did, what
happened, and a screenshot or the file from the game's `logs` folder. **Never attach ROMs or `oot.o2r`.**

## For developers

Patch layout, export scripts and the optional test bridge are in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md). Test history
is in [CHANGELOG.md](CHANGELOG.md) and [docs/](docs/) (mostly in Portuguese).

## License and credits

- **Code written for the mod** and documentation: [MIT](LICENSE).
- **Icons and hint strips** made for the mod: [CC BY-NC 4.0 with extra permission for Ship projects](ASSETS-LICENSE.md),
  modeled on Ship of Harkinian's asset license.
- **Ship of Harkinian and fork code, libultraship and the game** remain with their owners: see [NOTICE.md](NOTICE.md).

Thanks to Harbour Masters, the authors of the forks this builds on, and libultraship: see [CREDITS.md](CREDITS.md).

*Unofficial fan project, not affiliated with or endorsed by Nintendo or Harbour Masters. The Legend of Zelda and
Ocarina of Time are trademarks of Nintendo. You need your own legally obtained copy of the game.*
