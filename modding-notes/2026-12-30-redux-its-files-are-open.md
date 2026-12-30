# Hard Reset Redux: its files are open, its rules are readable text

2026-12-30, Build PC, no game launched, nothing in the game folder changed.

- **Two programs**, `hr.Win32.exe` and `hr.x64.exe`; both draw with **Direct3D 11** (the 2011 game: Direct3D 9, 32 bit only) `[measured 2026-12-30]`.
  Our `d3d9.dll` add-on cannot be dropped in; the picture side is new work.
- **Archives** (`*.bin`, 17 of them): a list of names, then the data, zlib packed and not locked, unlike the 2011 game's `[measured 2026-12-30, n=1
  archive read through]`: 4,890 script files unpack from `pc_arch_scripts.bin` without an error. Reader: `dev-archive/recon/redux_bin.py`.
- **`pc_arch_scripts.bin` holds every rule three times:** `data/scripts/` (Squirrel **source text**), `data/scriptsbin/` and `data/scriptsbin64/`
  (compiled, going by the folder names; only the text was opened) `[measured 2026-12-30]`. `hr.x64.exe` names all three folders. Which one the shipped
  game runs, and whether it takes a changed or loose file, is **not tried**: that is the first run to make.
  ✅ Tried the same day: the 64 bit game runs `scriptsbin64` and takes a changed number; see `2026-12-30-redux-takes-a-changed-rule.md`. A loose file is still untried.
- **3,766 of the 2011 game's 3,922 rule files** have the same path in Redux (`scriptsbin` read as `scripts`) `[measured 2026-12-30]`; whether their
  contents match is not compared. What the 2011 notes say about the player, the guns and the ammo is a first guess here, to be checked name by name.
- Seen in the text `[inferred-static 2026-12-30]`: the bullet gun uses the counter `EP1`, the energy gun `EP2`, 200 at most each; BOTH refill
  themselves by 3.5 a second up to 50, starting 2 seconds after the last shot (`user.nut`); sprint is 1.25; a transformer's blast does
  120 within 5 units to enemies; there is a damage kind `ELECTRICITY_STUN`, a small inventory (one item per slot) and a cable object.
- Names from another game (crossbow, revolver, shop pages) are in there too: a name in the list does not mean it is used in Redux.
