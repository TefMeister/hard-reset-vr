# 2026-12-23 (`/pd`, Build PC, Opus): the head pose and the finished picture both came late (HR-021)

**The game was not launched. Nothing here has been run in the game.** Code: staging `1596237`, add-on build
`3d54ffca4b46`, NOT installed.

## In plain words

The board said "the camera trails the head by one frame", on the word of the jitter checker. That word turned out to be
worth nothing for this game. Reading the game itself found two real delays instead, and both now have a fix, each with
its own off-switch and its own number in the log.

## 1. The checker's verdict does not hold for this game

HR-021 came from Camera Jitter saying "85% of pictures carry the pose from BEFORE last" `[measured 2026-11-28, n=1]`.
The checker compares the last camera write before each picture-out line with the last two pose reads. In Hard Reset the
pose read and the picture-out line come from the headset thread 1.6 ms apart, and the camera is written by the game's
own thread. Logs made up with **no lag at all**, given to the real checker unchanged `[verified-numerically 2026-12-23]`:

| headset Hz | game Hz | read to picture ms | camera writes a frame | real lag | share called "pose before last" |
| --- | --- | --- | --- | --- | --- |
| 90 | 60 | 1.6 | 1 | 0 | 1.00 |
| 90 | 60 | 1.6 | 12 | 0 | 0.33 |
| 90 | 90 | 1.6 | 12 | 0 | 1.00 |
| 72 | 60 | 1.6 | 12 | 0 | 0.32 |
| 90 | 60 | 5.0 | 12 | 0 | 0.00 |
| 90 | 60 | 1.6 | 12 | one pose | 1.00 |
| 90 | 90 | 1.6 | 12 | one pose | 1.00 |

So 85% fits a lag and fits none. Filed as fault F-520. Script: `dev-archive/recon/2026-12-23-late-head-pose/`.

## 2. Two real delays `[inferred-static 2026-12-23]`

**The head pose is taken before a wait.** With `r_render_thread` on (it is: the logs show the read and write frame
apart) the game has a drawing thread. Its own thread builds the frame's camera with our newest pose, then at the end of
the frame (`0x97c2b0`) waits for the drawing thread to finish the picture before (`WaitForSingleObject` at `0x97c346`),
swaps the two frames (`0x9717a0`) and wakes the drawing thread (`0x97c426`). All that waiting is age on the pose. The
drawing thread (`0x979120` -> `0x978ec0`) copies the frame's camera out at ONE place, `0x979060 call 0x973700`, and then
draws both eyes (`0x96af70`).

**A finished picture waited one Present more than it had to.** The non-waiting readback never looked at the copy it had
just asked for, so picture N was always handed over at Present N+1 (every log: "handed over 60 of 60, not ready 0"),
though the graphics card is 32% busy and was done long before.

At 60 pictures a second each of the two can be worth up to about 16 ms. How much it really is, is for the run to say.

## 3. What was built

- **Late head pose** (`src/hr_late.c`, `hr_head.c`): the call at `0x979060` goes through ours, only if its bytes are
  exactly the call that was read. The camera in the render frame is built again from the same makings with the newest
  pose, for both eyes; our hands, the gun and the pose sent to the headset with the picture follow, so the headset's
  own correction stays right. Refused, leaving the frame as it was, when: the view in the frame is not bit for bit the
  one we wrote, there is no newer pose, the head turned more than the culling margin less 1 degree (4 by default) or
  moved more than 15 cm. Off while playing: `d3d9_late_pose.off` beside the exe.
- **Early hand-over** (`d3d9_readback.c` `rb_poll`): looked for every 128 draw calls and at each eye change, only while
  a copy is on its way, only on the drawing thread. Off: `d3d9_readback_early.off`.
- **Honest numbers.** Every pose carries the time it was read. New log lines, each second:
  `late head pose per s (ON): pictures N, newer pose taken N, none newer N, not our camera N, head moved too far N, no
  turned camera N; age of the head pose when drawing starts: X ms avg, X max (without this: Y avg)` and
  `picture delay per s (early hand-over ON): from Present to handed over X ms avg ... head pose age when its picture
  first went to the headset: Z ms avg`. **Z is the number that matters.**
- **The jitter recorder writes the camera once a picture**, with the pose the picture is really drawn with (it was 2 to
  170 times). This was its own board row.
- `build.sh` runs its compiles, then its tests, side by side: 38 s -> 14 s. A failing step stops it (tried).

## 4. What was checked, with no game

- Same source, one-shot compile and split compile: the same DLL byte for byte `[measured 2026-12-23]`.
- `hr_late_test`, 17 checks `[verified-numerically 2026-12-23]`: the split-out maths gives the shipped matrices bit for
  bit (400 random frames); after a latch the frame holds bit for bit the camera the newer pose would have built; nothing
  else in the frame is touched; every refusal leaves it untouched; at the 4 degree limit both eyes stay inside the lens
  the game culled with. It caught one mistake of mine: a pose that was not a number was accepted as "no turn".
- `d3d9_readback_test`, 8 checks on a real Direct3D 9 device in a hidden window `[measured 2026-12-23]`: hand-over
  21.8 ms after Present before, **4.1 ms** now (a picture took 22 ms there); 182 pictures, none with another picture's
  pose, half old or out of order; 25 drops in the middle of a hand-over.
- `0x973700` and `0x96af70` read no register before writing it, and nothing is carried across the call
  `[inferred-static 2026-12-23]`: a plain C function may stand in between.
- All 23 test programs pass `[compile-verified 2026-12-23]`.

## 5. NOT established

- That it works in the game at all, and what it saves there. The 4.1 ms is a tiny test picture on an idle device.
- Things the game decided with the older pose stay as they were: which objects are drawn, sprites turned to the camera,
  shadow cascades. Small, and inside the limits, but only eyes can say.
- During a very fast head turn (over 4 degrees between the two reads) a picture keeps its first pose. The headset
  corrects each picture by the pose it was drawn with, so this should not show as a step `[hypothesis]`.

## 6. The run, and what each outcome means

Simulator is enough for the numbers (still head included: every pose read counts as newer). Then
`grep -a "late head pose\|picture delay" d3d9_proxy_log.txt | tail -6`, four times: both on, `d3d9_late_pose.off`,
`d3d9_readback_early.off`, both off.

- `newer pose taken` close to `pictures`, and Z well under the both-off Z: works. Then Tefa wears it.
- `NOT wired in`: another exe than the one read. Nothing else changes.
- `pictures 0`: the game draws through another path than the one read; section 2 is wrong about where the copy is.
- `not our camera` most of the time: something changes the camera between our write and the drawing; the place is right,
  the "it is still ours" test is what to look at.
- `no turned camera` most of the time: the frame number the drawing thread reads is not the one our pose was stored
  under.
- Gun or hands swimming against the world with it on and not off: `gun_place` gets a different base than `gun_frame`.
