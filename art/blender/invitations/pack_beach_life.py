"""The Tide's finds: renders/tide/<name>.png -> public/designs/tide/assets/<name>.webp, cut to what is there."""
import os, sys
from PIL import Image, ImageFilter
import numpy as np
from packing import save, sizes
R, OUT = sys.argv[1], sys.argv[2]
for name, wide, q in (("boat", 1300, 84), ("camp", 1300, 84), ("star", 420, 84), ("star2", 360, 84), ("frond", 1000, 70)):
    im = Image.open(os.path.join(R, name + ".png")).convert("RGBA")
    a = np.asarray(im.getchannel("A")).astype(float)
    if name == "frond":                                                             # a soft shadow, gone before the picture's right edge
        a = np.asarray(im.getchannel("A").filter(ImageFilter.GaussianBlur(1.8))).astype(float) * np.clip((a.shape[1] - np.arange(a.shape[1])) / 260, 0, 1) ** 1.5; im = Image.new("RGBA", im.size, (34, 14, 6, 255))
    else:                                                                           # the catcher's faint all-over shade would show the frame; what shade is left dies before the edge
        y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; edge = np.minimum.reduce([x, y, a.shape[1] - 1 - x, a.shape[0] - 1 - y]); a = np.where(a > 200, a, np.clip((a - 26) * 200 / 174, 0, 200) * np.clip(edge / 60, 0, 1))
    im.putalpha(Image.fromarray(a.astype("uint8")))
    box = im.getchannel("A").point(lambda a: 255 if a > 4 else 0).getbbox() if name != "frond" else None
    if box: im = im.crop(box)
    print(name, im.size, end=" "); im.thumbnail((wide, wide * 2), Image.LANCZOS); save(im, OUT, name, q)
sizes(OUT)
