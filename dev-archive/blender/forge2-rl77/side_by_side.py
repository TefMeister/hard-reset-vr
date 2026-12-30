"""python side_by_side.py <folder> <out.png> <name,name> <view,view> [width of one]: names under each other, views next to each other."""
import sys

from PIL import Image

folder, out, names, views = sys.argv[1:5]
w = int(sys.argv[5]) if len(sys.argv) > 5 else 1000
names, views = names.split(","), views.split(",")
pics = [[Image.open("%s/%s_%s.png" % (folder, n, v)).convert("RGB") for v in views] for n in names]
h = w * pics[0][0].height // pics[0][0].width
sheet = Image.new("RGB", (w * len(views), h * len(names)))
for r, row in enumerate(pics):
    for c, p in enumerate(row):
        sheet.paste(p.resize((w, h), Image.LANCZOS), (c * w, r * h))
sheet.save(out)
