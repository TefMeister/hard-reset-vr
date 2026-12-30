# Hard Reset Redux takes a changed rule, from its third copy

2026-12-30, Build PC, `HR-038`. One start of the 64 bit game, flat, windowed, no mod of ours installed.

## The question

`pc_arch_scripts.bin` holds every rule three times: text, compiled, compiled for 64 bit. Does the game take a changed one, and from which copy?

## The test

The lamp of the main menu (`gameplay/base_templates/misc/main_menu_lights.nut`) has the colour 0.41, 0.90, 0.84 (turquoise). One number was changed to
6.0, a different one in each copy, so that one look answers it: text = red, `scriptsbin` = blue, `scriptsbin64` = green. The changed archive was
compared with the original first: 3 of its 21,257 files differ, the three lamps `[measured 2026-12-30]`. Tool: `dev-archive/recon/redux_lamp_test.py`.

## The answer

- **The lamp was GREEN** (54, 255, 83 on the doorway behind the menu): `hr.x64.exe` runs `scriptsbin64` and takes a changed number in it
  `[verified-live 2026-12-30, n=1]`.
- The text copy and `scriptsbin` were not used for this file by `hr.x64.exe` `[verified-live 2026-12-30, n=1]`. `hr.Win32.exe` was not started.
- No check stopped the changed archive: it started and reached the menu like any other `[verified-live 2026-12-30, n=1]`.
- The original archive was put back afterwards, same SHA-256 as before.

## What it means

- **Changing numbers is proven**: ammo, energy, speeds, damage, times. A number in a compiled rule is swapped in place, the file keeps its length.
- **New rules are not proven yet.** New behaviour needs new compiled code. Two ways to look at next, both without the game: make the 64 bit compiled form
  ourselves from our own text (it begins with the bytes fa fa, then `RIQS`, the mark of Squirrel's compiled files, with 64 bit lengths), or get the game to use its
  text copy (`init.nut` prints "Using text scripts" when `SCRIPT_BINARY` is not true) `[inferred-static 2026-12-30]`.
- A mod must never ship the game's archive: it has to make the change on the player's own copy.

## Starting it

Settings live in `Documents/Hard Reset Redux/`, made at the first start. With a `profiles.cfg` and a small `config.cfg` put there beforehand it opened as a
1280x720 window at the first start `[verified-live 2026-12-30, n=1]`. Details: the control profile `hard-reset-redux`.
