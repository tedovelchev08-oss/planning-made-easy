"""The web files for Inscription, from marble.py's renders.
  python pack_marble.py <renders/marble> <public/designs/inscription/assets> [og.jpg]
Shadows and reliefs become see-through layers (dark where the light is held back, white where it is caught),
so they sit on whatever part of the stone is under them."""
import sys, os
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
load = lambda n: Image.open(os.path.join(src, n + ".png")).convert("RGB")


def layer(name, size, dark, quality, floor=0.0):
    a = np.asarray(load(name)).astype(float).mean(-1); flat = np.median(a[a > a.max() * 0.8]) if name == "shade" else np.median(a[:40]); r = a / flat
    shadow = np.clip((1 - r - floor) * dark, 0, 0.9); glow = np.clip((r - 1 - floor) * 6, 0, 0.75)
    rgba = np.zeros(a.shape + (4,), np.uint8); rgba[..., :3] = np.where((glow > shadow)[..., None], (255, 253, 246), (52, 42, 34)); rgba[..., 3] = np.maximum(shadow, glow) * 255
    im = Image.fromarray(rgba).resize(size, Image.LANCZOS); im.save(os.path.join(out, name + ".webp"), quality=quality, alpha_quality=quality, method=6)


load("slab-tall").save(os.path.join(out, "slab-tall.webp"), quality=80, method=6)
load("slab-wide").save(os.path.join(out, "slab-wide.webp"), quality=78, method=6)
layer("shade", (840, 1080), 1.0, 60, 0.012); layer("wreath", (1050, 1050), 1.25, 84, 0.008); layer("garland", (1700, 479), 1.25, 84, 0.008)
if len(sys.argv) > 3:
    s = load("slab-wide").resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652)).convert("RGBA"); sh = Image.open(os.path.join(out, "shade.webp")).resize((1200, 1543)).crop((0, 0, 1200, 630)); s.alpha_composite(sh); s.convert("RGB").save(sys.argv[3], quality=86)
for f in sorted(os.listdir(out)):
    print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
