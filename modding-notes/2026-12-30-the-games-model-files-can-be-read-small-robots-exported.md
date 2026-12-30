# 2026-12-30 (Build PC, Opus, no game running): the game's model files can be read; the two small robots exported

Tefa: "can you please extract the round enemy from Hard Reset, the very first weakest one".

Out of the original game's own files, not out of a running game. Output (the game's model: stays on the PC, never in a
repo): work folder "Hard Reset GLB/enemies": `bomb_robot.glb` (the round one, it runs up and explodes) and
`saw_robot_legs1.glb` (its brother with the saw). Tools: `dev-archive/blender/robots/`.

## Which one it is

- All small robots share one set, `data/characters/birds_bigger/` in `data_10_chars.bin`: bomb, saw, stacker.
- Health in the scripts `[measured 2026-12-30, scripts]`: `bird_saw_1` 0.75 (weakest), `bird_bomb_1` 5, `bird_saw_2` 20,
  `bird_saw` / `bird_saw_3` 50. The ball-shaped one is the bomb robot; the saw robot's body is a lump with corners. Level
  2's scripts name both. Which of the two a player meets first was not checked in the game.
- Parts: bomb = `mesh_body` + legs1. Saw = `korpus_LP` + `Cylinder03` + `pila_LP` + two supports + legs1, 2 or 3 at random.

## How a skinned model is stored `[measured 2026-12-30, n=1 model]`

- **`.rhs`**: all points, then all triangles (16-bit, absolute numbers), then 12 bytes (not worked out). No header, no part names.
  A point is 32 bytes: position 4 x half float, tangent, binormal, normal (4 bytes each, value/127.5 - 1), texture spot
  2 x half float, 4 weights, 4 bone numbers. Metres, z up, the robot faces -y. Same layout as the running game's.
- **`.rhm` + `.meta`**: the loose parts (the ones that break off); `.meta` is plain text with names, counts and pictures.
- **`.hkx`** (Havok 6.6, 32-bit): the same parts WITH names, counts, picture set, and the bones with their rest pose.
  The parts' triangles add up to the `.rhs` exactly (20,856) and each fills a clean block, so the names carry over.
  Equal counts (left / right leg) must be told apart by bone.
- **Pictures**: ordinary `.dds`; the bump picture's green points down (turned over for GLB). `_e` = glow, its alpha is a
  separate mask (not used; looks like the painted areas `[hypothesis]`). Shine in our GLB is made from `_s`, approximate.

## Checked `[measured 2026-12-30, n=2 files]`

Reopened in an empty Blender: bomb 6,910 triangles, 3 parts, 1.38 m tall; saw 5,413, 7 parts, 1.22 m; 40 bones, 8
pictures; moving the left thigh bone 10 cm moves the left leg 10 cm and nothing else. The moves (`animations/`, 59) are
not exported.

## What it opens

Every other enemy is stored the same way (gorillas, trooper, biomech, bosses): not tried yet, `build_robot.py` holds this
set's part table and needs one per model.
