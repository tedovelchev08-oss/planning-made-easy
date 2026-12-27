"""The web files for Amalfi, from lemon_table.py's renders.
  python pack_lemon_table.py <renders/lemons> <public/designs/amalfi/assets> [og.jpg]"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from packing import film, save, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); has = lambda n: os.path.exists(os.path.join(src, n)); C, S, G = 1.06, 1.12, 1.06; GRADE = "eq=contrast=%s:saturation=%s:gamma=%s," % (C, S, G)
def op(n):                                                                                               # the draft stands in until the real one is there
    for f in (n + ".jpg", n + ".png", n + "-test.jpg", n + "-test.png"):
        if has(f) and not (f == n + ".jpg" and has(n + ".png") and n[:4] in ("dish", "frui", "tile")): return Image.open(os.path.join(src, f))
def grade(i): a = np.asarray(i.convert("YCbCr"), float); y = np.clip((a[..., 0] / 255 - .5) * C + .5, 0, 1) ** (1 / G) * 255; c = (a[..., 1:] - 128) * S + 128; return Image.fromarray(np.dstack([y, c]).clip(0, 255).astype(np.uint8), "YCbCr").convert("RGB")
def cut(i, floor=30):
    i = i.convert("RGBA"); a = np.asarray(i).copy(); k = a[..., :3].max(2) < 40; a[k, 3] = (a[k, 3] * .52).astype(np.uint8); i = Image.fromarray(a); i.putalpha(i.getchannel("A").point(lambda v: max(0, (v - floor) * 255 // (255 - floor)))); return i
def warm(i, k=(1.07, 1.04, .98)): a = np.asarray(i.convert("RGBA"), float); a[..., :3] *= k; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
for n in ("lunch-tall", "lunch-wide", "night-tall", "night-wide", "bottle"): save(grade(op(n)), out, n, 80)
for n in ("lunch-tall", "lunch-wide"): film(os.path.join(src, n), 84, os.path.join(out, n + ".mp4"), 24, GRADE)
yy, xx = np.mgrid[0:560, 0:560] / 559 - .5; fade = np.clip((.5 - np.maximum(abs(xx), abs(yy))) / .035, 0, 1)
for k in range(4): i = warm(cut(op("dish-%d" % k), 30)).resize((560, 560), Image.LANCZOS); a = np.asarray(i).copy(); a[..., 3] = (a[..., 3] * fade).astype(np.uint8); save(Image.fromarray(a), out, "dish-%d" % k, 82)
i = warm(cut(op("fruit"), 20)); i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()); save(i.resize((420, round(420 * i.height / i.width)), Image.LANCZOS), out, "fruit", 84); print("fruit", i.width / i.height)
i = warm(cut(op("tiles"), 60)); save(i.resize((1360, 680), Image.LANCZOS), out, "tiles", 84)
t = np.asarray(op("linen").convert("RGB").resize((900, 900), Image.LANCZOS), float); m = t.mean((0, 1)); save(Image.fromarray((m * 0 + np.array((240, 235, 224)) * (1 + (t / m - 1) * .8)).clip(0, 255).astype(np.uint8)), out, "linen", 62)
s = np.asarray(op("shade").convert("L").filter(ImageFilter.GaussianBlur(3)).resize((700, round(700 * 5 / 3)), Image.LANCZOS), float); a = np.clip(1 - s / np.percentile(s, 92), 0, 1); a = a / a.max(); save(Image.fromarray(np.dstack([np.full_like(a, 58), np.full_like(a, 66), np.full_like(a, 88), a * 255]).astype(np.uint8)), out, "shade", 60)
if len(sys.argv) > 3: i = grade(op("lunch-wide")); k = 1200 / i.width * 1.16; i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x = (i.width - 1200) // 2; i.crop((x, i.height - 648, x + 1200, i.height - 18)).save(sys.argv[3], quality=88)
sizes(out)
