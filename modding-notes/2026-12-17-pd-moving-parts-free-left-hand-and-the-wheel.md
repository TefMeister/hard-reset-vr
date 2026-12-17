# 2026-12-17 (Build PC, Opus, /pd, no game running): parts that move, the free left hand, the weapon wheel

Step 2 of bringing Hard Reset up to Ashes, Village and The Darkness. Follows
`2026-12-17-pd-the-ammo-counter-found-and-the-magazine-built.md`. Rows HR-010, HR-011, HR-018, HR-019. Staging
`91f3b2b`, add-on build `c8a6ffb6d33e`, NOT installed. **The game was not launched and nothing here has been run in
it**; everything below is from the compiled scripts and from tests on made-up data (and one real rip, read only).

## 1. HRG3: the rifle's parts can move (HR-010) `[compile-verified 2026-12-17]`, tests `[verified-numerically 2026-12-17]`

The graft draws our gun inside the game's own gun draw, on one of the game's bones. A part that moves needs its own
matrix, and the game's shader only reads bone matrices, so:

- **File** `gun_graft_<morph>.bin` "HRG3" = HRG2 with both counts always written, then the body's bone and a table of
  parts: role (magazine, bolt, counter face, rigid), the bone SLOT it borrows, its index range, its slide in model
  space. Every vertex of a part carries the slot in all four bone bytes; its triangles are one index range.
- **Drawing** (`hr_graft.c`): just before our draw, each part's slot (VS c28 + 3 x slot) is set to the body's bone
  as it was sent to the device, times the part's slide; right after our draw the game's own values go back. The
  device is PURE (no Get), so `hr_gun.c` now keeps a copy of every vertex constant as it was SENT on (after our gun
  move): `gun_vs_sent`, `gun_vs_raw`, cleared at a Reset.
- **The moves** (`graft_part_share`, from `pad_mag()`): the magazine slides out in the first quarter of the
  reload, is away (folded to a point: not drawn) until 55%, slides back in by 80%; the bolt goes back and home only
  during the rack (after a dry reload); the counter face never moves. All eased. `pad_mag()` now also gives
  `rack_from`, where the rack begins in the reload's time.
- **The tool** (`graft_build.py --part NAME:ROLE:dx,dy,dz[:SLOT]`): NAME = an object of the OBJ, the slide in the
  camera frame at the rip (metres), turned into model space through the fitted bone. Default slots 75, 74, ...
  (never the body's bone).
- **Checked on the real rifle** (rip `cln1`, Tefa's Meshy rifle as installed): without `--part` the new script writes
  the INSTALLED `gun_graft_cln1.bin` byte for byte (same hash), so nothing changed for the guns there today. With a
  stand-in magazine (the lowest 18% of the rifle cut off in a scratch copy, 900 triangles) the file reads back whole
  in the add-on's own reader: 1 part, slot 75, body on bone 2, 880 vertices, slide 0.150 m.
- Test: `hr_graft_test` 48 checks (was 19): an HRG3 file read, seven broken ones refused (a vertex with one wrong
  bone byte, a part triangle on a body vertex, too many parts, a bad role, a range not on a triangle, a range past the
  file, a slide that is not a number), the slot clashing with the body, the moves at each stage, the matrix (a turned
  bone: the slide goes through its turn; hidden = folded onto the bone's origin).

NOT established: that the game's skinning shader reads slot 75 for our vertices (the palette is declared 76 bones,
`mSkinning[76]`, so it should) `[inferred-static]`; how it looks. The real split (magazine, bolt, the counter's face)
is the Blender step with Tefa. A dropped magazine falling to the floor is not built (it needs a world-space fall,
not a bone slide).

Which step runs last: our draw is the last thing between "set the part's slot" and "put it back", and the game's next
draw comes after the put-back, so the game never sees our values. What can break it: a slot the game never sent (then
there is nothing to put back: counted as `a borrowed bone slot with nothing known to put back`).

## 2. LG frees the left hand (HR-011) `[compile-verified 2026-12-17]`, tests `[verified-numerically 2026-12-17]`

**The game has NO use key** `[inferred-static 2026-12-17]`: the key binding list (`ui.str`) has no "use", and the
player script (`user.nut`) works switches and doors with the FIRE button: `PCFire(button 1)` calls `SetUse(true)` and,
when `qm_Usable != -1`, returns without firing. `HandleUseAction` (run every update) sets `qm_Usable` to the nearest
usable thing a trace from the camera reaches (a 1.5-unit search around the eye), and shows the "usable" crosshair.

So:

- `two_hand=lg` (the new default, `hr_aim.c`): both hands on the gun unless the left grip is held, wherever the left
  controller is. The aim stays by the gun hand (`two_hand_aim=line` is ignored in this mode: the left controller is
  not where its hand is drawn).
- LG held: the left hand is drawn at its controller; LG let go: it glides back onto the fore-grip (0.15 s, eased,
  `[hands] foregrip_glide_s`); also gliding off when LG is pressed.
- LG held + left trigger = the game's FIRE button, sent only while the game says something is in reach
  (`weapon_usable()`, read from `qm_User.qm_Usable` with the morph), held until the trigger is let go. With nothing in
  reach nothing is sent (no shot); counted in the log (`left hand per s:`). Alt fire is off while LG is held.
- Log lines: `controls: left hand free (LG): the left trigger works what is in reach`, `left hand per s: ...`,
  `hands per s: ... gliding on or off the gun N`.

Open choices (say if wrong): the reach is the game's own (where the camera, i.e. the gun's aim, looks), not where the
left hand is; "by nearness of the hand" needs the places of usable objects (later). The gun hand's trigger still
works a switch the game sees in reach (the game's own behaviour). Hard Reset's guns are all long guns, so "the hand
travels to the grip of a one-handed weapon" has nothing to apply to yet.

## 3. The weapon wheel (HR-018) `[compile-verified 2026-12-17]`, tests `[verified-numerically 2026-12-17]`

The Darkness's picking rule (DRK-021, `vr_wheel_logic.*`), written again in C with the same conventions (`hr_wheel.c`):
B held 0.25 s opens it in the room where the head looked (no roll, tilt held within -40..25 degrees), 0.45 m ahead,
0.34 m wide; the GUN hand's pointing ray lights a slice (0 at the top, clockwise as seen) gold; letting go of B takes
it; letting go in the middle (30%) or pointing away keeps the gun in hand. No shot while it is open. Drawn by the
hands' drawer (`d3d9_hands.txt` needed): dark slices, the gun in hand blue-grey, the lit one gold, a white outline of
each gun (the rifle long with a magazine below, the shotgun with a drum). `[wheel] guns=cln1,cln2` (slice order),
`dist_m`, `size_m`.

**Switching** uses the game's own keys `[inferred-static 2026-12-17]`: Q = `select_weapon 1` (CLN), E = `select_weapon 2`
(NRG), 1..5 = `weapon_mode 1..5` of the gun in hand (`weapon.nut SelectWeaponMode`, a mode asked for too soon after a
change is queued by the game). The add-on taps the gun's key when the gun differs, waits until `weapon_morph()` shows
that gun, then taps the mode's key; a tap that changes nothing in 1 s is tried again, three times, then given up
(logged: a locked mode or a scene). `[mag] wheel_stub` is gone.

Test `hr_wheel_test` 29 checks: where it hangs (ahead, turned with the head, tilt limit, no roll), which slice is
picked (top / bottom / right / left, the middle, pointing away, the wheel behind the controller), the key sequence
(same gun: the mode key; other gun: Q, wait through the game's own swap, the mode key; a mode that never comes: three
taps then given up; the gun changed under us), and the picture (whole triangles, the lit slice gold and on top, all in
the wheel's plane, too little room gives nothing).

## 4. The dash (HR-019): what each way costs (for Tefa)

The game has no dash, only a sprint (duration, cooldown, acceleration) `[inferred-static 2026-12-17]`. Ways to make one:

| way | what it is | cost |
| --- | --- | --- |
| A. keys only | the stick press holds the sprint key and the stick's direction for ~0.3 s | small, half a session; but it is the game's sprint with its slow start and its cooldown, not a burst |
| B. the game's own speed | the player script has `SetPlayerSpeed` -> the engine's `PC.SetSpeed(multiplier)`; a dash = the speed x3 for 0.2 s | one /pd session to find the engine function behind `SetSpeed` (the name is in the exe) and call it on the game's own thread, then one flat run |
| C. a push | the engine's `SetVelocity` (also in the exe): a real burst along the stick | like B, plus finding how the player's body takes a velocity; the best feel |

My pick: C if B's search shows the way in (they share the work). Either way the right stick press (the way arrow
today) needs a new home first: Tefa's call.

## 5. Inbox folded (two hand-offs of 2026-11-28, never drained until today)

- Gold Digger 2026-11-28: the first headset look (Meshy gun frames, Virtual Desktop) ended in a crash inside
  `VirtualDesktop.LibOVRRT32_1.dll` (stack buffer overrun), nothing of ours warned before it `[measured 2026-11-28,
  n=1]`; Camera Jitter on the same run: 85% of pictures carry the head pose from before last, so the camera trails the
  head by one frame (a swim more than a jitter) `[measured 2026-11-28, n=1]`; Ghost Hand: left hand 2 frames behind
  its controller, right 1. Now on the board as a [PD] row (the late pose) and a watch line (the crash).
- /gs 2026-11-28: the OPEN block was stale then (it is current now); the invented tag `[verified by eye]` in
  `2026-11-27-meshy-gloves-skinned-and-skin-checker.md` is changed to `[reported 2026-11-27, Tefa]`.

## Next

- [FLAT] one run with build `c8a6ffb6d33e`: the counter read live and the gate's overshoot (the two HR-010 rows),
  plus: B held 0.4 s with the gun hand pointed up then let go (the wheel opens, slice 0 lit, no switch if the rifle
  is already in hand; then pointed down = the shotgun: `wheel: picked slice 1 ... switching`, `the gun in hand is now
  morph 1`), and LG + left trigger at a door switch (`left hand per s: works something in reach 1`).
- [USER] Blender with Tefa: the rifle's magazine, bolt and counter face as separate objects, then
  `graft_build.py --part`.
- Installed now: an UNSTAMPED d3d9.dll (`f2ca8492caba...`, 473,600 bytes), not the stamped one: back it up before the
  run and record the new one (`deployed.sh record`).
