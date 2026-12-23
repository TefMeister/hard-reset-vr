# Another Hard Reset Redux VR mod: Dimobox, first VR build 2026-12-17

**Status:** 🆕 new · **Priority:** high, because of the watch rule (a game with someone else's VR mod is paused unless
Tefa says otherwise), not because our work is blocked.

Read online on 2026-12-23: the repository's release pages, its Russian manual and build notes, its settings file and the
comments of its stereo shader. Nothing was downloaded, nothing copied. All `[reported 2026-12-23]`.

## What it is

- **"Dimobox HR Recompilated"** by Dimobox: <https://github.com/Dimobox-official/Dimobox-HR-recompilated>. Created 2026-12-16; the first build with VR is
  "original-mods" 0.6.1 of 2026-12-17; the newest is 0.6.16 of 2026-12-21, whose own notes say that build was checked on a
  monitor and **not in a headset**. No stars, no licence on the repository.
- It runs the player's own **Steam** copy of Hard Reset Redux (the 64-bit, Direct3D 11 program) through ReShade's add-on
  interface plus an OpenXR module. **GOG is not supported.** Quest Touch controllers, through Quest Link or SteamVR.
- **The second eye is made from the depth picture**, not drawn by the game: the shader's own header says it shifts surfaces
  by a disparity worked out from the game's depth and rebuilds each eye by marching along the row, and the program falls
  back to one flat picture when the depth is not available. There is a "stereo strength" setting.

## What it has

Weapon wheel (hold Y, right stick picks a slice); a red laser instead of the crosshair; the menus as a panel fixed in the
room; the intro and loading on a virtual screen 2.6 m wide at 2.4 m; teleport and stick movement; grabbing loose objects;
hits by swinging a crowbar or stun baton; a wrist radar; both eyes mirrored side by side on the monitor. **Hand reloading
is for guns it imports from the player's own Half-Life 2 / Half-Life 2 VR or Modern Warfare 3 install**, with the game's own two guns on
button X.

## How it differs from ours

| | Dimobox | ours |
|---|---|---|
| Second eye | rebuilt from depth | the game draws both eyes (its own 3D Vision Direct Mode) |
| Game version | Redux, 64-bit, Direct3D 11, Steam only | the Direct3D 9, 32-bit road in dossier §3 |
| Guns | other games' guns for hand reloading | our own guns, in parts, with hand reloading |
| Body | hands, gloves, leg position guessed from the headset | body and zone spheres planned |

A rebuilt second eye costs far less than drawing it (our wall is the game's own two-eye processor work), but it guesses at
everything one eye cannot see: edges of near things smear, and glass, smoke and the gun in the hand are the weak spots
`[hypothesis: general property of the method, not checked on this mod]`.

## Ideas worth comparing with our board (ideas only)

- **A new grab is needed for every new item**: the grip has to be let go and pressed again before the next magazine
  appears in the hand, which stops a held grip from pulling a second one.
- **The tip for a lost controller:** when the headset loses the hand behind the back, start the grab beside the ear. Our
  ammo spot should accept that place too.
- **A letter above the ammo counter names the next step** of a hand reload.
- **After the headset sleeps**, hands and head come back only when OpenXR gives the focus back, and no key or mouse
  presses are sent while the game window is not in front.

## What it does not give us

Its Android build carries the game's own program translated to another processor. That is somebody else's game code, so
that part of the repository is not a source for us and is not linked further.

## Next step it unlocks

Tefa's decision: keep ours going (it is a different mod: real two-eye drawing, own guns, own body) or pause it under the
watch rule. The drop for `claude-memory/WATCHING.md` is in `engine-research/inbox/`.
