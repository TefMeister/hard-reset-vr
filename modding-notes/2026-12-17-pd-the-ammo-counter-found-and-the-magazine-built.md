# 2026-12-17 (Build PC, Fable, /pd, no game running): the ammo counter found, the magazine built

Follows `2026-12-17-pd-body-evp-and-a-reloadable-rifle-design.md` (step 1 of its order of work). Rows HR-010, HR-013,
HR-018, HR-019, HR-020. Nothing was run in the game: everything below is from the compiled scripts and from tests on
made-up data. Build `7e16845a94c0` of the add-on (staging), NOT installed.

## A tool first: the game's compiled scripts can now be read

`dev-archive/recon/nut_dis.py <file.nut> [function ...]` lists a compiled Squirrel 2.2 script as steps with the names
it uses. The game's build differs from stock Squirrel in two small ways `[inferred-static 2026-12-17]`: an object's
type tag in the file is 16 bits (1 int, 2 float, 4 string) and a function ends with one byte each for "generator" and
"variable arguments". It parsed every file tried (objectStats, weapon, agent, gameObject, user, player, W1_SmartGun).
The scripts themselves stay outside the repo (work folder on D:, the game's files).

## Where the ammo is `[inferred-static 2026-12-17]`

There is no C++ ammo field and no stats struct in `hardreset.exe`: the whole thing is script objects, which the add-on
already walks (`hr_weapon.c`).

| What | Where | From |
| --- | --- | --- |
| the stats object | `PC.qm_Stats` (an instance, class `QPCStats`) | `agent.nut` `GetStats` returns `qm_Stats` |
| a counter | `qm_Stats.qm_Tab[name]`, a float | `objectStats.nut` `GetCounter`; `CreateDefaultCounter` does `tofloat`, and keeps `name_max` beside it |
| which name | `weapon.qm_Template.AmmoType` | the W1 (CLN) gun's template says `EP1` |
| a shot | `qm_Stats.SubFrom(AmmoType, EP_cost)` once per shot | `weapon.nut` `ExecuteFire`; skipped for an immortal owner or a zero cost |
| the game's "reload" | `weapon.qm_Reloading` is a TIME: `ReloadWeapon(reload)` sets it to `CurrentTime + reload` when later, `qm_ReloadTime = reload`; the gun may fire again when `CurrentTime` reaches it | `weapon.nut` `ReloadWeapon`, `IsReloading` |
| the clock | root table `CurrentTime` | same |

- Float objects are type `0x00050002` (the exe holds that constant 150 times, int `0x00050001` 262 times; the file
  format uses the same low numbers) `[inferred-static]`.
- Modes with `IndependentReload` keep their own `mode._Reload` instead of `qm_Reloading`.
- `EP_cost` goes through `CalculateStat` (upgrade multipliers), so the add-on does not read it: it learns what one
  shot costs from the counter's own drops.
- Not established: anything live. Whether the NRG gun's type is `EP2`, and whether the counter regenerates between
  shots enough to matter, are for the first run.

## What was built `[compile-verified 2026-12-17]`, tests `[verified-numerically 2026-12-17]`

- **`hr_weapon.c`**: on the walk it now also finds the counter's table node, the clock's node and the weapon's two
  reload fields; each pass (at most once a clock tick) it reads the four numbers and publishes them
  (`weapon_ammo()`, any thread). A node whose key changed (the table grew) is not trusted until the next walk. The
  morph is still read when the ammo cannot be. Once a second: `weapon: ammo EP1 = N (read), game clock ..., the
  game's own reload until ...`. Test: a fake world in the game's layout, 15 new checks (float and int counters, a
  shot, a moved node, a missing type).
- **`hr_mag.c` / `hr_mag.h`** (pure C): the magazine. `size + 1`; shots counted from the counter's drops (fallback:
  the reload clock moving on); the fire key held back when empty or reloading; a reload with a round chambered ends
  without the rack (40 + 1), after running dry it ends with the rack (39 + 1); B let go before 0.25 s = reload, only
  when LG was not held at any moment of the press, not when full, not during a reload; B held 0.25 s = wheel request
  and never a reload; the trigger pulled anew on an empty gun with both hands on reloads by itself; a reload takes no
  more than the game's counter holds; a magazine per morph, a switch drops a running reload. Test: 49 checks on a
  made-up game, including the gate's overshoot when the counter is seen only every 6th step (3 shots past empty,
  all counted).
- **`hr_pad.c`**: B is no longer "switch gun"; the trigger goes through the magazine; one look at the counter per
  presented frame; `pad_mag()` gives magazine, chamber, wheel and reload progress to whoever draws them (HR-012,
  HR-014, HR-018). Log once a second: `magazine per s: ... counter A -> B ..., shots counted N, let through past
  empty N (last: counter A -> B), fire held back N updates, reloads ...`.
- `d3d9_vr.ini` `[mag]`: `on`, `size_cln1` .. `size_nrg5` (only the rifle has one: 40), `reload_s` 1.2, `rack_s`
  0.35, `wheel_stub` (until the wheel is drawn, B held taps the game's own switch-gun key so guns can still be
  swapped in tests).

Which step runs last: the game decides a shot in `TryFire` from the mouse button; `pad_step` is the only source of
that button and runs before it. So the gate is upstream. What it cannot stop is a shot taken between our last look
and the gate closing: that is the overshoot the log counts.

A second gate exists if the overshoot turns out to matter: writing a far-future time into `weapon.qm_Reloading` makes
the game itself refuse the shot (`IsReloading`), with no overshoot at all. Not built: it writes into the game's
objects from another thread, riskier than the thing it guards.

## Open choices I made (say if they are wrong)

- A reload, once started, runs to its end even if LG is pressed during it.
- The wheel opens whatever the left hand does; only the reload needs both hands.
- Running dry with the trigger held does not reload: the trigger has to be let go and pulled again.

## The dash question (HR-019) `[inferred-static 2026-12-17]`

The 2012 game has no dash, only a sprint: `user.nut` and the player template carry `SprintSpeed`, `SprintDuration`,
`SprintCooldown`, `SprintAcceleration`, `qm_SprintLeft` and nothing named dash, dodge or evade (searched every
script). So the dash is ours to design. Found on the way, for the screen-effects list: the sprint has a blur
(`sprintBlur`) and a console setting `g_disable_sprint_effects`.

## Left for a run with the game up

Deploy build `7e16845a94c0` first (back up the installed one), `d3d9_controls.txt` on, in a level with the rifle.

1. Counter read live: the log line `weapon: ammo EP1 = <n> (read)`. `(read)` with a number that falls when firing =
   the chain is right. `PC has no qm_Stats` / `stats have no qm_Tab` / `no counter of that type` = that link is wrong,
   the text names it.
2. The gate's overshoot: hold the trigger through a whole magazine; `magazine per s` must show 41 shots counted, then
   `fire held back` rising and `let through past empty 0` (or the number that slipped, with the counter around it).
   Also read `one shot costs`: it should settle on one value.
