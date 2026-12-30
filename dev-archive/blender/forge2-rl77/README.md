# The RL-77C rocket launcher, rebuilt with Forge2 (`HR-034`)

Tefa's Meshy launcher (50 pieces, 8 movements) built again as clean solids from measurements, painted again, and put back into a copy
of the same file, so every node and every movement stays as it was. **Forge2 is presidentkoopa's workshop, used on our PC with
permission; nothing of it is in here**, and these scripts do not run without it (`FORGE2`, `FORGE2_LIBS` say where it is).

| File | What it does |
| --- | --- |
| `rl77_shop.py` | helpers: outlines given a thickness, round things, bolts, hoses, weld beads, stencils that read the right way on both sides |
| `rl77_chassis.py`, `rl77_addons.py` | the shapes, in centimetres (x to the nose, y left, z up): body and trigger; magazine + dock, drum + cradle, handle + axles + track, designator + shoe |
| `rl77_muzzles.py` | the two mouths: one plain hole, one big one that comes with the round drum |
| `rl77_make.py` | builds one group in Blender, unwraps it, measures its surface |
| `rl77_paint.py` | its paint and wear, then colour / relief / roughness-metal pictures (ordinary Python) |
| `rl77_into_glb.py` | swaps the shapes and pictures into a copy of the launcher; nodes and movements copied number for number |
| `same_moves.py` | proves that: every node, place and movement compared, PASS or FAIL |
| `studio_shot.py`, `side_by_side.py` | the same studio for any launcher file, a movement at any picture of it; comparison sheets |
| `all.sh` | everything: `RL77_SRC=<launcher.glb> CHASSIS=4096 bash all.sh <folder> 2048 24 <name>` (about 5 minutes) |
| `look.sh`, `brown_like_the_game.py` | a quick repaint with two pictures, and how near its brown is to the game's own gun |
| `finish_v2.sh`, `room.py` | the last heavy steps one at a time, each only when the PC has the memory free |

This is the launcher as it was built (`-no-drum` = the starting gun). The next weapons are built with a small tool of our own that grew out of
these scripts, so this folder stays as it is.
