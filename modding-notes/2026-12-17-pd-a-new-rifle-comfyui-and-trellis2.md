# 2026-12-17 (Build PC, Opus, /pd, no game running): a new rifle with ComfyUI and TRELLIS.2 (HR-022)

Tefa, 2026-12-17: *"we need a new rifle, something bold and worn, but clearly high quality and military made to last,
please make one, cyberpunk and futuristic but still low tech without neon and some wires showing, let's put comfy and
trellis 2 to the test with this"*. Work folder `D:\Hard Reset GLB\new rifle HR-022` (pictures, recipes, models: our
own, kept off GitHub for size); masters copied into the 3D model library.

## Pictures (ComfyUI, FLUX.1 schnell, the game-assets skill's side-view prompt, parts named in order)

- Batch `rifle` (10): pic_check passed 6, but only 2 were true flat side views (the other 4 turned: the "two rifles"
  trap of 2026-12-16). Batch `rifleb` (12, cables "clamped flat at both ends", "chunky angular armour plates"):
  passed 5, 1 flat side view. FLUX ignores "no ... lettering": fake text on both picks.
- Picked: **A** = `rifle_7` (rifle proportions, a sight box on top, ribbed handguard with slots); **B** =
  `rifleb_5` (boxy, shorter, a dark screen set into the receiver: a ready face for the ammo counter, HR-014). Neither
  shows the asked-for wires: FLUX drew loose cables (dangling = loose bits) or none; the wires are easier added as
  clean tubes in Blender.
- Pitfall: Lanes' shipped `make_pictures.py` (in the plugin's makers/scripts) failed every picture on this PC: it looks
  for the models under ComfyUI's `LanesMakers` link, this PC's are under `D-drive`; the Ashes copy works. On the fault list.

## 3D (TRELLIS.2 master: 1536_cascade, 1,000,000 faces, 4096 paint; BiRefNet cut-out; a fresh process each)

- A in 141 s, B in 131 s, ~80 MB each; RAM held (ComfyUI freed first: 18.6 GB free before).
- model_check: both PASS, one piece, thickness 12-13% of the length (a doubled gun would be over 20%); the top views
  show one rifle each `[measured 2026-12-17]`.
- Paint: the black parts came out slightly blue (texture darks R 50 G 50 B 55 against the picture's 49 48 40) and the
  preview's light makes it look worse; `match_colours.py` made A yellow and kept the blues, so it was dropped. The
  game copy's colours are matched to the game's own gun anyway (`graft_build.py --tex`), and in Blender.

## Next (Tefa)

Pick A or B (sheet `HR-022 compare the two rifles.png` in the work folder). Then: the magazine as its own model so it
can drop (one picture of the lone magazine shape), the wires as tubes, the parts split for HRG3 (HR-010's Blender row),
a game copy by `slim_game.py`, then `graft_build.py --part`.
