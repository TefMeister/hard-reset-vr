# Hard Reset Redux in the headset: the plan for the picture side (Direct3D 11). FOR TEFA'S YES: nothing of it is built

2026-12-31, Build PC, /pd (Fable), `HR-038`. A design. **The game was not launched.** What is called "read" below was read in `hr.x64.exe` and in the game's own
shader sources on 2026-12-31; none of it has run. Addresses: `hr.x64.exe`, base 0x140000000.

## The short of it

The 2011 game was brought into the headset by a trick: the engine can draw two eyes by itself (it was made for NVIDIA's 3D glasses), so we pretended to be the
graphics driver, let the engine draw left and right, caught both pictures and handed them to the headset. **Redux still has all of that inside**, on its newer
picture system. So the plan is the same road again, not a new one: about half of the 2011 add-on's ideas come along, the picture-catching half is written new.

## What was read today (the ground the plan stands on)

| | finding | how sure |
| --- | --- | --- |
| A | The frame routine (0x1401484D0) walks a range of eyes (renderer + 0x12820C8 .. + 0x12820CC). With more than one eye it tells the driver which eye is next before each (0x14014852E: the first eye is LEFT = 2, the second RIGHT = 1, by the driver's public numbering, taken from memory) and draws the scene once for each. For each eye the shared block of camera values is built anew (0x140146000: 0x260 bytes at renderer + 0x1282500, sent by 0x14034F450) from a set of matrices kept PER EYE (renderer + 0x1280AE0, 0x40 bytes each, picked by view x 14 + eye; worked out once a frame in 0x14013A770) | `[inferred-static]` |
| B | **One eye or two is decided with no question to the driver at all**: a camera is marked two-eyed when `r_stereo_enable` is not 0 and the convergence number is not 0 (0x1401D3C76 .. 0x1401D3CA0); the mark travels with the camera into the frame (0x1401D47B2) and the eye range is 1 or 2 by it (0x1401449F0). Only AFTER that the driver is asked (0x14013CE10), and only an answer that SUCCEEDS can switch the setting back off; a driver that answers with an error, or no driver, leaves two eyes on. The same shape as the 2011 game's last gate, without its other two | `[inferred-static]` |
| C | The driver's helper library is asked for by its bare name, `nvapi64.dll` (0x14075AFF9), and used through its one question-and-answer door (`nvapi_QueryInterface`). A file of that name in the game's folder is found first, as in 2011 | `[inferred-static]`, the 2011 game `[verified-live]` |
| D | The game asks the driver "is two-eye mode active?" and switches it on or off (0x14013CE10); the settings `r_stereo_enable`, `r_stereo_separation`, `r_stereo_convergence`, `r_stereo_eye_separation` are all still there | `[inferred-static]` |
| E | The shader sources ship in readable form (75 files, `data/shaders/` in `pc_arch_level2.bin`). ONE shared block of values, `GlobalCB` in slot b0, holds the camera for every shader: `mWorldToScreen`, `mCameraToScreen`, `mWorldToCamera`, `vHUDStereoParams`, `vCameraPosWS`, `vPosDecodingParams` and the fog. The HUD and the fonts are shifted per eye by `vHUDStereoParams` in the shader itself | `[measured: the files]` |
| F | Picture: `D3D11CreateDevice` and `CreateDXGIFactory1` are the only two picture functions the program asks Windows for by name. Pad: `XInputGetState`, `XInputSetState` | `[measured: the import list]` |
| G | Settings for the screen effects exist by name: `r_fxaa`, `r_ssao`, `r_draw_lens_flares`, `r_draw_flares`, `r_draw_hud`, `r_fov`, `r_weapon_fov`, `r_resolution_scale`, `r_vsync`; blur, depth of field, colour fringing and radial blur are shader files of their own (`ppdof`, `ppradialblur`, `ppchromaticaberration`, `ppblur`) | `[measured: names]`, what each does `[hypothesis]` |
| H | Rules are open: new behaviour goes in as text (note `2026-12-31-redux-new-rules-go-in-as-text.md`) | `[inferred-static]`, one start owed |

## The steps. Each has its own proof and is not begun before the one above it holds

**Step 0. New rules as text** `[FLAT]`, one start. Prepared (`redux_text_rule_test.py`). Proof: the main menu's lamp is magenta.

**Step 1. Our own file is in the game** `[FLAT]`. A 64 bit `nvapi64.dll` of ours in the game's folder that answers the driver's questions with "not here" and writes a
log. Proof: the game starts and plays as always, and the log lists which questions the game asked, in order. That list IS the map for step 2 (in 2011 it was).
Risk: the game finds the real driver's file first. Then our file comes in another way (step 1b: a small starter that puts it in), decided only if needed.

**Step 2. Two eyes, side by side in the window** `[FLAT]`. Finding B (read the same day) says the setting alone opens the eye range; our file only has to answer the
"is it active" question with an error, as in 2011, so the game never switches it back off. A FIRST LOOK NEEDS NO FILE OF OURS: `r_stereo_enable "1"` in the settings
file, one start: the frame time about doubles and the HUD sits shifted sideways = two eyes are being drawn (each over the other, in one window). Then the proof proper: with `r_stereo_enable 1` the log shows LEFT, RIGHT, LEFT, RIGHT
every frame; a picture of the window shows the scene twice with a small shift, far things further apart than near ones.
New against 2011: catching each eye's picture on Direct3D 11. Our file learns the game's picture device by standing in at finding F's two functions (the program's own
list of names is changed in memory, nothing on disk), and at each "next eye" copies the finished picture into one of two pictures of our own.

**Step 3. A headset's eyes instead of 3D-glasses eyes** `[VR CLAUDE]`, the pretend headset. The engine shifts the two eyes the 3D-glasses way (sideways on the screen);
a headset needs each eye at its own place with its own lens shape. Two ways; finding A says the first exists:
(a) put each eye's camera into the engine's own per-eye matrices right after it has worked them out for the frame (after 0x14013A770, before the eye loop): clean,
the shared block, the HUD shift and everything drawn follow by themselves. Which of the fourteen matrices of an eye is which is the reading that opens this step, or
(b) as in 2011, rewrite the camera values on their way to the shaders (finding E: one block, slot b0, so one place instead of 2011's many).
Proof: in the OpenXR Simulator both eyes line up at every distance (`validate_stereo`), and a head turn moves the picture the right way by the right amount.

**Step 4. Into the headset through OpenXR** `[VR CLAUDE]`. The 2011 add-on's OpenXR half comes along nearly whole (session, eye poses, the late-head-pose fixes of
2026-12-23), and gets simpler: headset and game now speak the same picture system, so the 2011 hand-over between two systems falls away. Proof: the simulator shows the
game with head tracking; then the real headset on the desk.

**Step 5. The head turns the view, the body turns with the stick** `[VR CLAUDE]`. Head position and tilt go into the per-eye camera of step 3; left and right turning
stays the game's (decoupled pitch: only the head tilts up and down). Rules being open, the game's own camera rule may take the head's turn directly: read the camera's
rule text first. Proof: Camera Jitter BeG0nE's report clean on a slow turn and a walk.

**Step 6. The HUD on a panel at a set distance** `[VR CLAUDE]`. The HUD is drawn in 3D and shifted per eye in the shader (finding E), so its depth is one number of
ours. The 2011 panel maths comes along. Proof: readable in both eyes in the simulator, no double picture; then Tefa's eyes.

**Step 7. Gameplay only: every screen effect off in VR** `[FLAT]`, then seen in VR. From finding G: which setting or shader file is which effect; each switched off by
the VR build only. One that has no switch gets a board row. Proof: a picture before and after each.

**Step 8. Hands and guns** `[VR CLAUDE]`, then `[VR USER]`. The controllers become the pad through finding F's pad function (2011: the same idea). The gun follows the
hand: in 2011 this was done by moving the gun's parts on their way to the picture; in Redux the gun's place may be settable by a rule, which would be far simpler: read
the weapon rules first. Then, in the order the 2011 add-on has them: aim, the left hand on the gun only while LG is held, the gloves and fingers, holds per weapon, the
weapon wheel (B held 0.25 s), dash on the right stick's press, reload by hand with the magazine in the left hand (HR-048), smoothing for guns only. Each has its board row.

**Step 9. The live connector** `[FLAT]`. A live read connector from day one is the rule; here it can be a rule file of ours that answers questions over a small
channel (the game can run a script file on demand: a console command for it is in the program). Decided in detail when step 0 has passed.

**Step 10. The installer** (no game). `redux_put.py` grown into the mod's installer: the player's own archive copied aside, our rule texts put into a changed copy,
everything else proven untouched, one command back to the original. The game's archive is never shipped.

## What comes along from the 2011 add-on, and what is new

| comes along (the idea, and mostly the code) | new work |
| --- | --- |
| pretending to be the driver's helper library, and the list of its questions | the 64 bit build of it |
| the OpenXR half: session, eye poses, the head-pose timing | catching the eyes' pictures on Direct3D 11 |
| the HUD panel maths; the 3D HUD is the same kind | the camera for each eye in Redux's own records or its one shared block |
| gun aim, holds, gloves and fingers (the Blender work), wheel, dash, comfort options | the gun's place by a rule instead of by moving parts, if the rules allow |
| BeG0nE recorders, the menu routes' method, the always-on collector | every rule of the game (ammo, energy, pace, reload): now readable text |
| | the installer that changes the player's own archive |

## What could stop it, said now

- ~~Finding B's gates may ask for something our pretend driver cannot give.~~ Read the same day: there is no such gate (finding B). What is left to learn in step 2 is where
  each eye's finished picture can be caught, since without the driver both eyes are drawn into the same picture one after the other.
- Step 3 is the heart: if neither the engine's per-eye record nor the shared block gives a clean per-eye camera, the fallback is drawing each eye in its own frame
  (half the rate, the look we call eye lag): to be avoided, named so it is not reached for quietly.
- The 3D HUD's "refraction" and the mirror effect have per-eye code of their own in the shaders (`vFogColorMirrorEnabled`: "3.0 left eye, 1.0 right eye"): likely
  first to look wrong.
- Another maker's VR mod for Redux exists since 2026-12-17 (Dimobox; `external-research/topics/2026-12-23-dimobox-another-hard-reset-redux-vr-mod.md`). Tefa decided on
  2026-12-23: "hard reset, we keep ours". Theirs builds the second eye from the depth picture; this plan has the game draw both eyes itself, which is the difference
  worth keeping. Look at their newest release once more before step 1 is built.

## The yes that is asked for

One yes for steps 0 to 4 as written (rules as text, our file in the game, two eyes, headset eyes, OpenXR): they are the smallest road to "the game in the headset
with head tracking". Steps 5 to 10 are listed so the whole road is seen; each gets its own short plan when it is its turn.
