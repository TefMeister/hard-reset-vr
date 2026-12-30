"""python brown_like_the_game.py <picture> ...: the brown in studio pictures, dark to light, to hold the game's gun and ours side by side."""
import sys

import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGB")).astype(float).reshape(-1, 3)
    q = a[(a[:, 0] > a[:, 2] * 1.18) & (a[:, 0] - a[:, 2] > 8) & (a[:, 0] < 235)]
    print("%-28s" % p.replace("\\", "/").split("/")[-1], *("%d%%: %3d %3d %3d |" % (k, *np.percentile(q, k, 0)) for k in (10, 30, 50, 70, 90)))
