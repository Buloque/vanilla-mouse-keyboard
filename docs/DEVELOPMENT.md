# Development

## Layout

| File | Applies to |
|---|---|
| `patches/0001-vanilla-mouse-keyboard-soh.patch` | the Ship source (`ocarina-coop` fork, based on Ship 9.2.3), commit `7b912675` |
| `patches/0002-vanilla-mouse-keyboard-libultraship.patch` | the `libultraship` submodule, commit `62e973a` |
| `patches/BASE.json` | base commits and number of changed files |

The repository holds **only the patches**, not copies of the game source. To read the changed files in full, apply the
patches to a checkout of the base commit.

`scripts/apply-patches.ps1` checks the base commit, refuses a folder with local changes and uses
`git apply --ignore-whitespace` (the checkout may use CRLF line endings).

## After changing the game source

```powershell
.\scripts\export-from-source.ps1 -ShipSource D:\path\to\ShipSource
```

## Assets

- `scripts/make-mouse-hd-pack.py` builds the optional HD packs (use only one of them in `mods`).
- `scripts/make-mouse-hint-strips.py` builds the German, French and Japanese hint strips.
- `scripts/make-mod-icon.py` renders `docs/images/icon.png`.
- `pack/VanillaMouseButtonPrompts.o2r` repeats the four mouse textures already inside `soh.o2r`; it is a starting point
  for translators (path `alt/textures/...`).
- A pack that contains `alt/textures/vanilla_mouse/gTitleClickPtBrMarker` makes the title screen use Portuguese.

## Dev test bridge (optional, development only)

`-DSOH_DEV_BRIDGE=ON` compiles a local test-input bridge, used by an external test harness. It is **off by default**,
exists only in the Debug configuration and, even when compiled, only activates with the environment variable
`SOH_DEV_BRIDGE=1`. A build without the option contains no bridge code. **Never distribute a build with the bridge.**
