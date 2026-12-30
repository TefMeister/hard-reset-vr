#!/bin/bash
# look.sh <folder> <name>: repaint what is built there, put it together, two pictures and the brown's numbers. RL77_SRC = Tefa's launcher file.
cd "$(dirname "$0")/.." || exit 1
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
for g in chassis mag desig drum muzzle handle; do py -3.12 scripts/rl77_paint.py "$1" $g > "$1/p_$g.log" 2>&1 || echo "FAILED $g" & done; wait
py -3.12 scripts/rl77_into_glb.py "$RL77_SRC" "$1" "$1/look.glb" | tail -1
"$B" -b --factory-startup --python scripts/studio_shot.py -- "$1/look.glb" shots "$2" hero,left </dev/null 2>&1 | grep -a "rror:"
py -3.12 scripts/brown_like_the_game.py shots/game_hero.png shots/game_left.png "shots/$2_hero.png" "shots/$2_left.png"
