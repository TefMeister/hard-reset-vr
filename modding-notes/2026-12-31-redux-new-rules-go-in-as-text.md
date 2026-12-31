# Hard Reset Redux: new rules go in as plain text; no compiler of our own is needed

2026-12-31, Build PC, /pd (Fable), `HR-038`. **The game was not launched; nothing in the game folder was changed.** After notes
`2026-12-30-redux-its-files-are-open.md` and `2026-12-30-redux-takes-a-changed-rule.md`. Addresses are of `hr.x64.exe` (base 0x140000000).
Tools: `dev-archive/recon/nut_dis.py` (now reads the 64 bit form), `redux_put.py`, `redux_text_rule_test.py`.

## 1. The answer

**Way (b), and simpler than asked: the game compiles text itself, wherever it expects a compiled rule.** New rules are written as Squirrel text and put in the
player's own archive under the compiled copy's name (`data/scriptsbin64/...`). A compiler of our own (way a) is not needed.

Why, three findings that agree:

1. **The game ships text in its compiled folder itself** `[measured 2026-12-31]`: of the 4,890 `.nut` files under `data/scriptsbin64/`, 4,888 are compiled and two are
   plain text, byte for byte the text copy: `main/common/const.nut` and `main/common/cppconst.nut`. The same two are text under `data/scriptsbin/`. They are the first
   files `init.nut` loads, through the same call as every other rule.
2. **There is one loader, and it takes both** `[inferred-static 2026-12-31]`: 0x14003C510 reads a file's first two bytes; `fa fa` = a compiled rule, read by 0x1400155D0;
   anything else = text (it also knows the three text marks ef bb, ff fe, fe ff), handed to the game's own compiler. The compiled-rule reader has exactly ONE caller,
   that loader; the loader's four callers are the scripts' `dofile` (through 0x14003C6A0), `loadfile`, `loadfileVirtual` and a routine of the engine's own (0x1404F0E70, taken to
   be its script runner; not read). No road reads a
   compiled rule without passing the text test first.
3. **The names a text rule needs are there at run time** `[inferred-static]`: constants and enums are filled when `const.nut` and `cppconst.nut` are compiled at the start
   (which is why they ship as text), before any other rule loads.

Not tried in the game yet: section 4 is the one start that proves it.

## 2. The other two ways, for the record

- **The setting.** "Are compiled rules in use" (`SCRIPT_BINARY`, and with it `SCRIPT_PATH`) is set in 0x14042D8D0 from one game setting, **`s_scripts_compiled_use`**
  ("Use compiled scripts", default 1; value at 0x140D5FC60, registered at 0x140811830). With 0 the game would read `data/scripts/` (`s_scripts_dir`), all text
  `[inferred-static]`. Settings are lines `name "value"` in the profile's `config.cfg`; whether this one is taken from there is not known (it is registered like
  `s_fly_mode`; neither is in this PC's settings file, which proves nothing either way). Kin: `s_scripts_compiled_dir64` (`data/scriptsbin64/`), `s_scripts_compiled_file` (`pc_arch_scripts.bin`),
  `s_custom_modes_dir` (`data/mods/`, handed to the scripts as `MODS_PATH`), and a start option `-autoexec:` with `autoexec.cfg`.
- **Making the compiled form ourselves.** Not needed, but the form is now read in full `[verified-numerically 2026-12-31]`: all 4,888 compiled files of `scriptsbin64` and all
  4,888 of `scriptsbin` are read to their last byte by `nut_dis.py --check`. It is Squirrel 2.2.2 (the program says so) with 64 bit numbers: every whole number, length
  and mark is 8 bytes (`RIQS`, `TRAP`, `LIAT` each followed by four noughts), a float stays 4 bytes, a step stays 8, and Hard Reset's own 16 bit type tag is as in the 2011
  game. **`scriptsbin` and `scriptsbin64` are the same form**: 6,987 of 7,020 files are byte for byte alike, the other 33 differ inside (the three looked at have the same length in both).
- The program also carries `writeclosuretofile` for scripts, and a console command "Run external squirrel file (by default in data/scripts/debug directory)".

## 3. What this means for the mod

- New behaviour (own ammo for each gun, energy rules, the slow pace, reload by hand: HR-039 to HR-048) is written as readable text against the game's own text copy,
  which is the documentation: 3,766 of the 2011 game's rule names are there.
- **The mod never ships the game's archive.** It carries our text files and `redux_put.py`'s step: the player's own `pc_arch_scripts.bin` is copied aside, our files are put
  into a changed copy, and every other file is proven untouched (the tool reads the whole copy back). Taking the mod out = the kept original back.
- A text rule is compiled at every load, a little slower than a compiled one: to measure once there are many.

## 4. The one start that proves it `[FLAT]`

`python dev-archive/recon/redux_text_rule_test.py <the game's pc_arch_scripts.bin> <a changed copy>` makes a copy in which the 64 bit game's COMPILED main menu lamp
is replaced by the game's own TEXT of it plus a small function of ours that works out the lamp's colour. A changed number could not do that: the function is new code.
Made and read back 2026-12-31: one file differs, 9,095 bytes of text where 11,605 compiled bytes were `[measured]`.

With the changed copy in the original's place (the original kept, the same hash put back after), one start of `hr.x64.exe` to the main menu:

| the menu's lamp | meaning |
| --- | --- |
| MAGENTA | new rules as text work. The port's rules side is open: go on with the picture plan |
| turquoise, as always | the file was not taken from there: look for a cache, then try `s_scripts_compiled_use "0"` in `config.cfg` (the lamp test of 2026-12-30 says which copy is read) |
| an error box, or no menu | the text was read but refused in that place: the box's words say why (a missing name = section 1 point 3 is wrong) |

## 5. Not established

- Everything in section 1 until that start.
- Whether a rule can be loaded from a loose file outside the archive (`data/mods/`, the console command): not read further; not needed if section 4 passes.
- Whether the 32 bit program reads `scriptsbin` (same form) the same way: it was never started.
