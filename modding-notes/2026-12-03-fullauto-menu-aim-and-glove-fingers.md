# 2026-12-03 /fullauto (Build PC, Claude driving, game 2 of 2): the menu aim measured, the gloves' fingers seen

No build changed. Installed `d3d9.dll f2ca8492caba` (the 2026-11-29 state: copy thread on, DXVK off, 4 GB flag on,
1280x720). Saves backed up first to `profiles-backup-2026-12-03-before-fullauto`; nothing was saved in the game.
Four launches on the OpenXR Simulator (two of them by mistake on Virtual Desktop, see 3), each closed by the console.

## 1. The controller aim at the main menu `[measured 2026-12-03, n=1]`

Board row "the controller aim blocks main-menu clicks" (2026-11-24: "quiet 9796" yet "mouse sent ~300 a second").
Before changing code, a look: new `dev-archive/hr_menu_aim.sh` launches with the aim LEFT ON through the menus,
presses nothing, and prints the aim lines for 20 s at the main menu.

- The aim went quiet the whole time: every step "quiet", **mouse sent 12-14 a second** (the 3-count nudges, left and
  right in turn), not ~300. The camera stood still (yaw -0.2, pitch 1.5 every second), so the idea that the menu's
  swaying 3D scene keeps waking the aim is **`[disproved]`** for this build.
- ~400 aim steps a second at the menu against ~126 in play: the menu scene sets the camera many times a frame, and
  the nudge wait counts steps, so nudges come ~13 a second instead of the ~2 meant. Harmless-looking (3 counts,
  alternating); left as it is: making it time-based inside the loop must keep the left/right turns even, or the
  pointer drifts.
- The 11-24 run was the game in front with the real pointer (SendInput); today it was behind other windows with the
  add-on's focus keeper posting the moves to the game's window. That difference is the likeliest reason the 300 a
  second did not come back `[hypothesis]`. Menus are driven by keys anyway (`hr_menu.py`, KNOWN.md).

## 2. Tefa's gloves on the pretend controllers `[verified-live 2026-12-03, n=1, simulator]`

- Log: `hands: left hand = the glove hand_left.hrsk` and `right hand = the glove hand_right.hrsk`, both textures read;
  per second `meshes: left glove, right glove`, ~500 glove draws, 0 failures.
- Pictures: both gloves textured, two different gloves, our own rifle in the right one, both eyes
  (`dev-archive/recon/2026-12-03-fullauto/`).
- Fingers: VR Bench set squeeze and trigger (`dev-archive/hr_fingers.py`); the add-on read them back over the bridge
  (`squeeze=1.00/...`) and re-bent the glove once per change (6 re-bends for the 6 changes made, then 0 while nothing
  changed, as built). Picture: the left glove open, then a fist.
- What this does NOT settle: how the gloves sit on a real controller (the which-way-up row), the size and the look in
  the headset (Tefa's rows).
- The dial's numbers looked missing in a 0.6-size picture; at full size they are there (`dial-numbers-shown.png`).

## 3. Tools on the way

- **`hr_start_simulator.sh` now switches the runtime to the simulator itself.** `hr_stop.sh` puts Virtual Desktop back
  for Tefa, so two starts today ran with no headset at all (`xr: no headset system (XrResult -35)`, 130 fps, no hands
  drawn). Fixed and used for the third start.
- **State-o-matiC called the side-by-side gameplay window "cutscene"** (the black bars above and below the two eyes);
  the add-on's log and a bridge picture said gameplay. Line in the control profile's KNOWN.md; fault row.
- Pause menu: the arrow keys showed no highlight in pictures; nothing was pressed blind (KNOWN.md).
- BeG0nE: both new reports say the head and hands were held still (nothing to judge), as they were.
- Game folder: no `d3d9.dll.bak-*` builds are left beside the exe (the 15 of the board row are gone).
