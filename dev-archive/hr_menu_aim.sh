#!/bin/bash
# hr_menu_aim.sh [seconds] - launch Hard Reset on the simulator with the controller aim LEFT ON through the main menu,
# wait at the main menu for <seconds> (default 20), print the add-on's aim lines from that time, then quit with
# hr_stop.sh. Nothing is pressed in the menu. Made 2026-12-03 for the board row "the controller aim blocks main-menu
# clicks": what the aim does (mouse sent, quiet, the camera's yaw/pitch second by second) while a menu is up.
g="/d/SteamLibrary/steamapps/common/HardReset"
D="$HOME/github-backups/hard-reset-vr/dev-archive"
B="python $HOME/github-backups/mcp-game-bridge-cubed/tools/bridge_cli.py hardreset.exe"
L="$g/d3d9_proxy_log.txt"
SECS=${1:-20}
tasklist | grep -qi hardreset && { echo "already running"; exit 1; }
python "$D/set_runtime.py" sim >/dev/null
: > "$L"; touch "$g/d3d9_aim.txt" "$g/d3d9_controls.txt"
python "$HOME/github-backups/_lanes-next-wt/plugins/lanes/tools/backstage/backstage.py" launch --watch hardreset.exe -- "$g/hardreset.exe" >/dev/null
sleep 8
$B switch hud off >/dev/null
# the main menu: its 3D scene draws 13,000+ things a second, the logos ~360 (KNOWN.md); no key is pressed
for i in $(seq 1 90); do
  sleep 2
  n=$(tail -c 60000 "$L" | grep -ao "draws to back buffer [0-9]*" | tail -3 | awk '{print $5}' | sort -n | head -1)
  [ -n "$n" ] && [ "$n" -gt 5000 ] && break
done
[ -n "$n" ] && [ "$n" -gt 5000 ] || { echo "no main menu in the log"; bash "$D/hr_stop.sh"; exit 2; }
echo "main menu reached; watching ${SECS} s"
mark=$(wc -c < "$L"); sleep "$SECS"
tail -c +"$mark" "$L" | grep -a "aim per s" | sed 's/.*aim per s/aim/' | cut -c1-260
bash "$D/hr_stop.sh"
