#!/bin/bash
# finish_v2.sh <folder> <name>: the last piece's paint, the files, the proof, the pictures. One heavy step at a time, each only when there is room.
cd "$(dirname "$0")/.." || exit 1
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$(dirname "$RL77_SRC")"; N="$1/$2"; export RL77_THREADS=3
room() { py -3.12 scripts/room.py "$1" 150 || { echo "STOPPED: no room"; exit 1; }; }
if [ ! -s "$1/chassis_colour.png" ]; then room 9; py -3.12 scripts/rl77_paint.py "$1" chassis 2>&1 | tail -2; fi
[ -s "$1/chassis_rm.png" ] || { echo "STOPPED: the body has no paint"; exit 1; }
room 5
py -3.12 scripts/rl77_into_glb.py "$RL77_SRC" "$1" "$N.glb" | tail -1
py -3.12 scripts/rl77_into_glb.py "$RL77_SRC" "$1" "$N-no-drum.glb" no-drum | tail -1
py -3.12 scripts/rl77_into_glb.py "$P/RL-77C-showcase-v3.glb" "$1" "$N-showcase.glb" | tail -1
for a in "RL-77C-v3|" "RL-77C-v3|-no-drum" "RL-77C-showcase-v3|-showcase"; do py -3.12 scripts/same_moves.py "$P/${a%%|*}.glb" "$N${a##*|}.glb" | tail -1; done
shot() { room 5; "$B" -b --factory-startup --python scripts/studio_shot.py -- "$1" shots "$2" "$3" </dev/null 2>&1 | grep -a "STUDIO\|rror:"; }
shot "$N-no-drum.glb" v2a hero,front,back,muzzle; shot "$N.glb" v2b hero,front,back,muzzle
py -3.12 scripts/side_by_side.py shots "$1/two-muzzles.png" v2a,v2b hero,front 1000; py -3.12 scripts/side_by_side.py shots "$1/other-side.png" v2a,v2b back,muzzle 1000
py -3.12 scripts/brown_like_the_game.py shots/game_hero.png shots/v2b_hero.png; echo ALLDONE
