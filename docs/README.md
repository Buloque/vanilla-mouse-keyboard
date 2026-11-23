# Mouse and keyboard support — Ocarina Story Co-op v1.0.5

This folder packages the native source changes and the Windows executable for the matching game build.

## Files

- `soh.exe` — executable named as the game launcher expects.
- `soh-mouse-update.exe` — same compiled executable under a descriptive staging name.
- `source/soh/...` — copies of the modified source files, with project paths preserved.
- `mouse_file_select.patch` — complete Git patch for the audited v1.0.5 source revision.

## Install or test

This is a mod/source package, not a complete game folder. It does not contain the game's full asset bundles. Do not launch `soh.exe` directly from this folder.

To install into a game copy, close the game and copy this folder's `soh.exe` into the complete game folder, replacing its existing `soh.exe`. Keep the game assets and launcher in that folder. The test copy is at:

`D:\Projetos\zelda_mod\OcarinaStoryCoop-v1.0.5-windows-mouse-test`

The provided Desktop game copy is already updated. Its previous executable is backed up as `soh.exe.backup-before-mouse-20261115-022235.bak`.

## Defaults

The modified build defaults `Enable Mouse Controls (Auto Capture in Gameplay)` and `Free Look` to enabled when no saved preference exists. Mouse capture is intended to activate during gameplay and release in menus; validate this behavior in game. The Desktop test copy's old saved `EnableMouse=0` value has been migrated to `1`.

Hold **Alt** to release the cursor temporarily. Releasing Alt restores adaptive capture when gameplay is active and Ship UI is closed. Update 016 also logs capture reasons and clicks on the title/file-select screens for debugging.

## Apply to source

From the root of the audited Ocarina Story Co-op v1.0.5 source checkout, apply:

```powershell
git apply .\mouse_file_select.patch
```

The current patch compiled successfully into `soh.exe`. In-game behavior should still be checked after changes.
