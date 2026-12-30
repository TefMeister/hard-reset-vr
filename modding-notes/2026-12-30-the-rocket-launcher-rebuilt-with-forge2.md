# 2026-12-30: can Forge2 remodel the Meshy weapons? Yes, by building them again; the rocket launcher is done (`HR-034`)

Tefa: *"can you use Koopa's Forge on these to remodel them with it? does forge2 even work like this? if it does, please try the
finalized rocket launcher on it first"* (the latest Meshy weapons with moving parts, and the two spider robots).

## The answer
- Forge2 has **no step that takes a finished model and remodels it** `[measured 2026-12-30, its readme, recipe and code read]`. Its one step for
  finished models only puts hands on them. It BUILDS a gun: solids from a script, bevelled, then its painter lays wear, dents, chips and
  rust from the measured surface.
- So a Meshy model is a drawing to measure, not an input. Each piece is built again in the same place, and the finished shapes go into a
  copy of the Meshy file. The movements are nodes, not shapes, so they carry over untouched.

## The launcher RL-77C `[measured 2026-12-30, pictures and file compared; not in the game, Tefa has not seen it]`
- 990 solids in 5 groups, about 180,000 triangles (Meshy's: 49,428), 12 new pieces: body, trigger (a node of its own now), magazine, dock,
  drum, cradle, handle, 2 axles, track, designator, shoe. The amber lights, rockets in flight and laser pulse are still Meshy's.
- All 8 movements the same number for number (`same_moves.py` PASS). Looked at mid-movement: handle, magazine and drum clear everything.
- Put right on the way: writing on the left side was backwards; a hole in the top cover; daylight between the body's sections; the drum's hanger
  was part of the turning drum and swung through its own mount (now a still cradle); the designator had feet on one side only; the handle's
  hinge sat about 1 cm off the point it turns about.
- ⚠️ 180,000 triangles is a master. The guns drawn in the game so far had about 16,000: a slimmed copy is needed before it goes in.

## What the next one needs to know
- Forge2's measuring averages material numbers where two materials meet, and the number in between is another material (`lamp`, `glow`, white): lit
  dots or white specks along the seams. `rl77_paint.py` gives a dot with fewer than 3 like neighbours the nearest real material (38,000 to 81,000
  dots a group at 2048).
- A turned ring whose ends are not on the middle line gets a flat lid at both ends (it hid the lens): cut the hole instead.
- The painter only paints materials it knows; a new one comes out black. The red glass is put on after painting.
- The first Blender run after a driver or Blender change warms the graphics card up for about 3 minutes, once; after that a group takes 10 to 40 s.
- `render.filepath` must be a full path: a relative one lands at the root of C:.
- A slanted plate needs the middle of ITS part to know which way is out (`slab(mid_z=)`), or it goes inside.
- Same way for the rest: the other Meshy weapons are the same kind of job. The two spiders (59,920 and 73,610 triangles, many leg pieces) are
  hard-surface too, but a leg is built once and used for all of them. `[hypothesis]`

## Second round, the same day: the game's brown, and two mouths `[measured 2026-12-30, pictures and files; not in the game]`
Tefa: *"colour, yes, to the brownish colour of the original ballistic gun from vanilla game, and the muzzle to look like rockets fly out of there. a
single hole without the attachement that lets me fire 4 rockets in one go, a big hole muzzle with the round attachement at the bottom"*.
- **Colour, measured off the game's own gun** (its brown plates, sRGB): middle 82 63 57, darkest tenth 45 35 33, lightest tenth 129 97 90; its steel
  49 51 49. One even brown looked pink and clean beside it. What it is: two browns in patches with soot smudged over, on metal that keeps its colour
  where it shines (`copper()` in `rl77_paint.py`). In the same studio, middle: the game's 99 75 70 / 86 65 60, ours 81 63 58 / 85 65 59.
- **Two mouths**, each with its own bore on its own node: `Muzzle_Single` and `Muzzle_Volley`, both on `Recoil_Root`. Two files: the drum brings
  the big one; `-no-drum` hides the drum and shows the single hole. The game will show one or the other. All 8 movements PASS in both.
- Anything you look into needs `tube()`, a turned piece cut by a turned piece; `lathe` closes its ends.
- 198,234 triangles. Still a master; the light copy for the game is the next thing the tool has to learn.
- The memory of the PC ran out while the body was painted at 4096 (6.4 GB at the peak) beside a 17 GB picture job: `room.py` waits for room now.
- Looked at in flight (`04_RapidFire_Four` at 0.37 s, `05_DrumVolley_4` at 1.25 s): one rocket leaves the single hole, four leave the big one, none
  touches the rim. The rockets are still Meshy's own: 3 cm thick and plain, small beside a 9 cm hole.
