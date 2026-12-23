"""HR-021: does "the camera trails the head by one frame" come from a real lag, or from the order Hard Reset logs in?
Builds made-up logs in Hard Reset's own thread order and gives them to the real checker, unchanged.
  headset thread, each headset frame: wait -> pose read (P) -> picture upload -> xrEndFrame -> picture out (F)
  game thread, on its own clock: camera written (C) from the NEWEST pose there is (no lag of any kind)
usage: python hr21_order.py <folder of jitter_log_check.py> <folder for the made-up logs>"""
import os, sys
sys.path.insert(0, sys.argv[1])
import jitter_log_check as jc

def log(path, hs_hz, game_hz, upload_ms, writes, extra_lag, seconds=12.0, rate=30.0):
    ev = []
    n = int(seconds * hs_hz)
    poses = []
    for i in range(n):
        t = i / hs_hz
        poses.append((t, rate * t))
        ev.append((t, "P", rate * t))
        ev.append((t + upload_ms / 1000.0, "F", 0.0))
    g = 0
    while g / game_hz < seconds:
        for w in range(writes):                              # the camera update runs several times a picture
            t = g / game_hz + 0.0031 + w * (0.6 / game_hz) / max(1, writes)
            j = min(n - 1, int(t * hs_hz + 1e-9)) - extra_lag   # newest pose at that moment, or one older
            if j >= 0:
                ev.append((t, "C", poses[j][1]))
        g += 1
    ev.sort(key=lambda e: e[0])
    with open(path, "w") as f:
        f.write("#jitterlog 1 game=hr21 runtime=none\n")
        for t, k, y in ev:
            f.write("%d %s %.3f 0.000 0 0 1.6 0\n" % (int(t * 1e6), k, y))
        f.write("#end\n")

print("headset Hz, game Hz, P->F ms, camera writes a frame, real extra lag -> share the checker calls 'pose before last'")
for hs, gm, up, wr, lag in [(90, 60, 1.6, 1, 0), (90, 60, 1.6, 12, 0), (90, 90, 1.6, 12, 0), (72, 60, 1.6, 12, 0),
                            (90, 60, 5.0, 12, 0), (90, 60, 1.6, 12, 1), (90, 90, 1.6, 12, 1)]:
    p = os.path.join(sys.argv[2], "hr21_%d_%d_%d_%d_%d.jl" % (hs, gm, int(up * 10), wr, lag))
    log(p, hs, gm, up, wr, lag)
    s = jc.analyse(jc.read_log(p)[1])
    sh = sorted(w["lag_share"] for w in s["windows"] if w.get("kind") in ("smooth", "JITTER"))
    print("%3d %3d %4.1f %3d %d -> %.2f" % (hs, gm, up, wr, lag, sh[len(sh) // 2] if sh else -1))
