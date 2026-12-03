"""hr_fingers.py - the gloves' fingers on the simulator (2026-12-03): VR Bench sets squeeze/trigger, the bridge takes a
picture of each state into %TEMP%\hr_fingers. Needs the game in play on the simulator with `vrbench.py start <exe>`.
The log's "bent anew" counts one re-bend per change, then 0 while nothing changes."""
import os, subprocess, sys, time
sys.path.insert(0, os.path.expanduser("~/github-backups/_lanes-next-wt/plugins/lanes/tools/vrbench"))
import vb_input as V

OUT = os.path.join(os.environ.get("TEMP", "."), "hr_fingers")
os.makedirs(OUT, exist_ok=True)
CLI = os.path.expanduser("~/github-backups/mcp-game-bridge-cubed/tools/bridge_cli.py")
LOG = r"D:\SteamLibrary\steamapps\common\HardReset\d3d9_proxy_log.txt"

def state(tag, lt=0.0, ls=0.0, rt=0.0, rs=0.0):
    inp = V.Input().mode(poses="set", buttons="set")
    inp.hand(0, grip=V.pose_from_ypr((-0.2, 1.4, -0.4), 0, 0), aim=V.pose_from_ypr((-0.2, 1.4, -0.4), 0, 0),
             trigger=lt, squeeze=ls)
    inp.hand(1, grip=V.pose_from_ypr((0.2, 1.4, -0.4), 0, 0), aim=V.pose_from_ypr((0.2, 1.4, -0.4), 0, 0),
             trigger=rt, squeeze=rs)
    V.write(inp)
    time.sleep(2.0)
    subprocess.run([sys.executable, CLI, "hardreset.exe", "shot", os.path.join(OUT, "fing_%s.png" % tag), "0.6"],
                   capture_output=True)
    b = subprocess.run([sys.executable, CLI, "hardreset.exe", "get", "buttons"], capture_output=True, text=True).stdout
    tail = open(LOG, "rb").read()[-20000:].decode("latin1").splitlines()
    hp = [l for l in tail if "hands per s" in l][-1:]
    print(tag, b.strip()[:120])
    for l in hp:
        i = l.find("hands with moving fingers")
        print("   ", l[i:i + 140])

state("open")
state("left_squeeze", ls=1.0)
state("both_fist", ls=1.0, lt=1.0, rs=1.0)
state("right_squeeze_only", rs=1.0)
state("open_again")
