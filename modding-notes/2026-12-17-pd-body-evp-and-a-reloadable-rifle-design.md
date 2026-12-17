# 2026-12-17 (Build PC, Fable, /pd, no game running): Hard Reset brought up to Ashes, Village and The Darkness: the design

Tefa, 2026-12-17: *"Hard Reset needs what we have done in ashes, re8 and the darkness - evp made usable in game, full
body rig, and the first gun made in parts so it can be reloaded - something that has to be added to the game as this
game has doom-like gameplay, no reloads just shooting - the assault rifle. gameplay will again be so that LG will take
the hand off the gun to press switches or open doors, interact, but no LG held puts the long gun back in the left
hand, and one handed weapon gets the left hand travel back to the gun grip, once LG is released. no manual reload so
all the reload animations are quick and custom made. for both ashes and Hard reset, while LG is held, B does not reload
the weapon, reload can only happen wehn both hands are on the gun."* Then: *"we have to build custom ammo counters
into the guns."* and *"and vitals and other info on the left hand"*.

IDs: HR-008 EVP usable in the game · HR-009 full body rig · HR-010 the assault rifle in parts with a magazine and a
reload · HR-011 LG takes the left hand off · HR-012 quick custom reload animations · HR-013 B reloads only with both
hands on the gun (Ashes: ASH-060) · HR-014 an ammo counter built into each gun · HR-015 vitals on the left hand.

## What was found today in the game's own scripts `[inferred-static 2026-12-17]`

The script archives were opened on this PC (work folder `D:\Hard Reset work`, outside every repo, never committed;
the scripts are compiled Squirrel, so only their names were read, not their logic).

- `main/gameSystem/gameObjects/weapon.nut` has `TryFire`, `TryFireInternal`, `ExecuteFire`, `OutOfAmmo`,
  `GetNumberAvailableShots`, `IsReloading`, `ReloadWeapon`, and the fields `qm_Reloading`, `qm_ReloadTime` beside the
  `qm_WeaponMode` the add-on already reads.
- "Reload" in this game is the pause between two shots: each fire mode's `Stats` carry `ReloadTime`, `EP_cost`,
  `Missrate`, `DirectDamage`; there is no magazine anywhere `[inferred-static]`, which matches the game as played.
- Ammo is a counter on the owner: `GetNumberAvailableShots` reads the weapon's `AmmoType` (the rifle's is `EP1`),
  the owner's `GetStats().GetCounter(...)`, and the mode's `EP_cost`. So bullets left = that counter, one shot costs
  `EP_cost`.
- NOT established: where the counter sits in memory (the stats object is reached from the PC instance the add-on
  already walks to; its layout is not read yet), whether `qm_Reloading` flips on every shot, and anything live.

## The design, piece by piece

### A reload in a game that has none (HR-010, HR-012, HR-013)

The magazine is ours and lives in the add-on, not in the game:

- `mag_left` per own gun (rifle first; size a named number in `d3d9_vr.ini`, first guess 40).
- **Counting shots:** the game's own ammo counter read every frame, the same guarded way as the weapon mode; a drop
  of N x `EP_cost` = N shots. Fallback if the counter cannot be reached: `qm_Reloading` going true.
- **Empty or reloading = no fire:** the add-on does not send the fire key. Which step runs last: the game decides a
  shot in script `TryFire` on its own thread, reading the mouse button; our controller-to-key step (`pad_step`) runs
  BEFORE that and is the only source of the button, so holding it back is upstream of the decision, not after it.
  The overshoot (shots between our read and the block) is measured and logged: counter before, after, shots let through.
- **B = reload**, only when both hands are on the gun (LG not held) and the magazine is not full; an empty magazine
  reloads by itself when the trigger is pulled with both hands on. While LG is held B does nothing.
  ⚠️ B was "switch gun" until now; switching moves to the holster zones / weapon wheel of the ten-own-guns row.
- **The animation is ours, quick, and timed** (no hand-racking): left hand leaves the fore-grip, magazine drops,
  hand brings a new one from the hip, seats it, taps the bolt, back on the fore-grip. Authored as keys on a slider in
  Enhanced VR Presence (its "Moves" and "Hand poses" tabs), played by time in the game. Target about 1.2 s.
- The game's total ammo is untouched; our magazine only gates it.

### The rifle in parts (HR-010)

The rifle is already 6 parts in the .blend (`own_guns_split.py`, 2026-11-28) and joined into one rigid piece for the
graft. The graft draws our vertices on ONE of the anchor's bones. For parts that move:

- `HRG3`: each vertex carries a part number in its bone-index byte; the add-on keeps a small table of part matrices
  (body, magazine, bolt, ...) and, for our draw only, writes them into the bone constants the game's shader reads
  (VS c28.., the same slots the gun mover already rewrites), each = the gun's bone x the part's own move.
  The shader, lights and textures stay the game's, so the parts keep the "melted into the game" look.
- A dropped magazine is the same part drawn a second time with a falling matrix for half a second.
- First do the split in Blender together with Tefa (magazine, bolt/charging handle, the counter's screen face).

### Both hands on the gun, LG lets go (HR-011)

- Default: the left hand is drawn on the fore-grip of a long gun whatever the left controller does (today it is drawn
  there only when near). The aim stays by the gun hand, as now.
- **LG held:** the left hand is at its controller. In that state the left trigger is "use" (the game's interact key)
  instead of alt fire, so a switch or door is worked by reaching and squeezing. Proximity (the hand near a switch works
  it by itself) needs the places of the game's usable objects, not read yet: a later step.
- **LG released:** long gun: the hand is back on the fore-grip at once (a short glide, `stepped_glide.h` from Ashes);
  one-handed weapon: the hand travels to the grip over about 0.2 s.
- Not carried over unasked: Ashes's "long gun one-handed = 20% accuracy" and the lantern.

### The body (HR-009)

The game gives the player no body the add-on can reach (its models are Havok files with no tools), so, as in Ashes,
the body is ours and the add-on draws it:

- Maths: Ashes's `engine/body_rig.h` (head + two controllers in, joints out) and `body_bones.h` (a place and a turn
  per bone) are pure headers with their own tests; they are C++, the add-on is C: one small C++ file in the add-on's
  build with a C face, the headers taken unchanged.
- Drawing: the glove skinner (`hr_hands_skin.c`, `.hrsk`, dual quaternions) grown from 16 bones to a whole body; the
  two gloves become the body's hands. Legs follow walking speed (the stick and the game's eye speed).
- Model: Major Fletcher, headless with a neck, the bone names of Enhanced VR Presence (`L_IndexF1` ...). A box figure
  first (Ashes's script-built stand-in, exported to `.hrsk`), then the real one, made the Ashes way (best detail
  first, picture before 3D, with Tefa).
- Needs the DEPTH row first or the body shows through walls and the gun.

### Enhanced VR Presence in the game (HR-008)

The link is small files in one folder, read and written a few times a second by a part inside the game. Hard Reset
already has the MCP Game Bridge inside the add-on (the Game tab works as it is). To add: `hr_evp.c`, the link's
reader and writer in C (state file out: gun place and turn, parts, hands, fingers; in: `evp.json`, `zones.json`,
`tracks.json`, pose files, the fly switch). What this game supplies: the gun's frame (have it), part anchors (the
`HRG3` parts), finger joints by name (the glove rig, renamed to the app's names), the arm solve (the body rig).
This is the first game where every joint is ours, so nothing has to be found in the game for it.

### Ammo counter on the gun (HR-014), vitals on the left hand (HR-015)

- Counter: a small screen face on each own gun, digits drawn by the add-on from a digit strip texture onto that part
  (magazine count large, total small). The number comes from the magazine logic above.
- Left hand: the game already builds its HUD as two 3D screens attached to the player (`animatix_hud_3d_stats` on
  `arm02_attachment`: radar, health, shield, ammo; bars on `main_attachment`), drawn near the gun. First try: move
  those draws to the left forearm (the gun mover already moves near-eye draws by shader role; the dial is one of
  them). If they cannot be told apart from the gun's parts, read health and shield from the player's stats counters
  and draw our own wrist panel.

## Order of work

1. [PD, FABLE] find the ammo counter and `qm_Reloading` in memory (static: the stats object's layout from
   `hardreset.exe` and the names in `objectStats.nut`), write `hr_mag.c` with its test: shot counting, fire gate, B rule.
2. [PD, OPUS] `HRG3` parts in `graft_build.py` and `hr_graft.c`, with the file test; LG rule in `hr_hands.c` / `hr_pad.c`.
3. [USER] Blender with Tefa: the rifle's parts (magazine, bolt, counter face).
4. [FLAT/simulator] one run: counter read live, fire gate overshoot, parts move, LG rule.
5. [PD, OPUS] `hr_evp.c`; body maths into the build with the box figure; depth for our draws.
6. [VR USER] Tefa wears it.

## Tefa's answers, the same day (they replace the guesses above)

Tefa: *"wheel like the darkness ... the wheel for hard reset - B long press, 0.25 sec, same for Ashes when the time
comes, same for resident evil games, and the darkness. i do want to put dash in all of the games, activated with right
thumbstick press. 14 40 + 1 in the chamber, needs rackiing only when depleted - also something that all games need."*

- **Switching guns (HR-018):** a weapon wheel like The Darkness's, opened by holding B 0.25 s. A short B press is the
  reload (HR-013). So B is timed: released before 0.25 s with both hands on = reload; held past it = wheel, no reload.
- **The magazine (HR-010, HR-020):** 40 + 1 in the chamber. State = rounds in the magazine + chambered yes/no. A
  reload with a round chambered gives 40 + 1 and ends without a rack; a reload after running dry gives 40, ends with
  the rack (the chambering takes one from the magazine: 39 + 1). The rack is part of our automatic animation: this
  game has no manual reload (my reading of the two rules together).
- **Dash (HR-019):** on a right thumbstick press. Today that press is the way arrow (R): it needs a new home. Whether
  the 2012 game has a dash of its own is not checked.
