#!/bin/bash
# all.sh <folder> <picture size> <light samples> <name>: every group built and painted, then the launcher file. RL77_SRC = Tefa's own launcher file.
cd "$(dirname "$0")/.." || exit 1
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
mkdir -p "$1"
one() { "$B" -b --factory-startup --python scripts/rl77_make.py -- "$1" "$4" "$2" "$3" </dev/null > "$1/$4.log" 2>&1; grep -a "^RL done\|Error:" "$1/$4.log"; py -3.12 scripts/rl77_paint.py "$1" "$4" </dev/null 2>&1 | tail -3; }
for g in ${GROUPS_:-chassis mag drum handle desig muzzle}; do s=$2; [ $g = chassis ] && s=${CHASSIS:-$2}; one "$1" "$s" "$3" "$g" & done; wait
py -3.12 scripts/rl77_into_glb.py "$RL77_SRC" "$1" "$1/$4.glb" | tail -1 &
py -3.12 scripts/rl77_into_glb.py "$RL77_SRC" "$1" "$1/$4-no-drum.glb" no-drum | tail -1 & wait
