#!/bin/bash
# One frame-rate measurement on the simulator, behind Tefa's windows (2026-11-28):
#   hr_measure.sh <tag> [console line]...
# starts through hr_start_simulator.sh (the game must already be set up: size, ini, switches), stands still where the
# save puts it, measures 10 s, then for each console line given: types it, waits, measures 10 s again. Quits by
# hr_stop.sh. One line per measurement: frames a second (median of 10), draws a frame, eye copy ms, where it ran.
set -u
tag="$1"; shift
D="$HOME/github-backups/hard-reset-vr/dev-archive"
g="/d/SteamLibrary/steamapps/common/HardReset"; L="$g/d3d9_proxy_log.txt"
B="python $HOME/github-backups/mcp-game-bridge-cubed/tools/bridge_cli.py hardreset.exe"
tasklist | grep -qi hardreset && { echo "already running"; exit 1; }
python "$D/set_runtime.py" sim >/dev/null
bash "$D/hr_start_simulator.sh" 2>&1 | grep -E "gave up|not in play|menu not" | tail -2
if ! tail -c 30000 "$L" | grep -aq "weapon: morph [0-9]"; then echo "$tag: NOT IN PLAY"; bash "$D/hr_stop.sh"; exit 2; fi
grep -a -E "DXVK|real d3d9.dll|eye copy runs|eye swapchains" "$L" | cut -c16-130 | sort -u | sed 's/^/   /'
measure() {
    sleep 14; [ -n "${SETTLE_EXTRA:-}" ] && sleep "$SETTLE_EXTRA"
    python - "$L" "$1" <<'EOF'
import re, statistics, sys
t = open(sys.argv[1], "rb").read()[-400000:].decode("latin1").splitlines()
fps, dr, cp, where = [], [], [], "?"
for l in t:
    m = re.search(r"\] per s: present (\d+) .*elsewhere (\d+)", l)
    if m: fps.append(int(m.group(1))); dr.append(int(m.group(2)) / max(1, int(m.group(1))))
    m = re.search(r"memcpy ([\d.]+)/[\d.]+ \(avg/max; the memcpy (on its own thread|on the game thread)", l)
    if m: cp.append(float(m.group(1))); where = "own thread" if "own" in m.group(2) else "game thread"
fps, dr, cp = fps[-10:], dr[-10:], cp[-10:]
print("%-34s %5.1f fps (%s)  draws/frame %5.0f  eye copy %.2f ms on the %s" % (sys.argv[2], statistics.median(fps),
      " ".join(map(str, sorted(fps))), statistics.median(dr), statistics.median(cp) if cp else 0, where))
EOF
}
measure "$tag"
for line in "$@"; do
    $B switch controls off >/dev/null; sleep 1
    $B console $line >/dev/null
    sleep 1; $B switch controls on >/dev/null
    measure "$tag + $line"
done
$B shot "/d/Hard Reset GLB/work/shots/measure_$tag.png" 0.5 >/dev/null
bash "$D/hr_stop.sh" | tail -1
