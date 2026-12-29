# 2026-12-29 (Build PC, Opus, no game running): the energy gun's glowing orb exported in all five modes (HR-033)

Tefa: "can you please export the 5 different energy weapon that coil part where the electricity is in, it changes shape
according to weapon - i want to use this part, but make the frame for it in Meshy".

Source: the rips of 2026-11-27 (`rips/nrg1..nrg5` in the game folder). Tool:
`dev-archive/blender/export_energy_orbs.py` (Blender 5.3, headless, 12 s). The output is the game's model: it stays on
the PC (work folder "Hard Reset GLB/energy orbs"), never in a repo.

## What the orb is `[measured 2026-12-29, n=1 rip per mode]`

Two draws: the **bubble** (index start 102648, 624 triangles, the lightning picture on its glow stage, the same mesh in
every mode, stretched by its three bones) and **the shape inside** (another mesh per mode, a starry blue glow picture):

| mode | inside: index start x triangles | shape | bubble, cm (x, y muzzle, z) | inside, cm | bubble centre from mode 1's, cm |
| --- | --- | --- | --- | --- | --- |
| 1 plasma | 77376 x 624 | ball | 26.5 26.9 26.6 | 22.9 23.1 22.9 | 0 0 0 |
| 2 shock | 90156 x 60 | spiked star | 20.7 26.6 20.8 | 16.4 14.7 17.0 | 0 -0.1 0 |
| 3 mortar | 90336 x 3636 | small coil | 21.2 21.3 21.1 | 8.0 8.3 8.1 | 0 -1.4 0.9 |
| 4 railgun | 101244 x 468 | cylinder | 26.8 27.1 27.0 | 7.4 10.2 7.5 | 0 0 0 |
| 5 smartgun | 79248 x 3636 | long coil | 27.8 28.0 27.7 | 16.5 17.3 16.5 | 0 -2.5 0 |

The **coil cage** around it: 8 prongs with their feet (bones 24-31 front, 37-44 back) on a front ring (15672) and a back
ring (36165); the same parts in every mode, moved.

## The files

Per mode `energy_orb_<n>_<name>.glb` (bubble + inside, 2 objects) and `..._with_coil_cage.glb` (20 objects). All ten are
in the gun's own space through the lower body part (74292 x 1028, one bone; worst gap 0.007 mm), metres, one shared
shift (mode 1's bubble centre = origin), so all five fit one gun body. Reopened: parts, sizes and textures as written.

- The bubble's see-through is ours (made from the lightning's brightness); the game does it in its shader.
- One frozen moment: the rip is one frame, and the bubble may pulse in play (not measured).

## Next

Tefa's frame(s) from Meshy, hollow in the middle; fitted on the orb's centre, drawn through the graft (`hr_graft.c`) with
the game's frame, prongs and rings hidden and the two orb draws left alone, so the game keeps drawing its own live orb and
nothing of the game goes into our download (HR-029). Not tried yet: hiding the cage while the orb stays.
