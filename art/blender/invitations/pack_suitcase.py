"""The web files for Riviera, from suitcase.py's renders.
  python pack_suitcase.py <renders/trip> <public/designs/riviera/assets> [og.jpg]"""
import os, sys
import numpy as np
from PIL import Image, ImageEnhance
from packing import film, save, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); has = lambda n: os.path.exists(os.path.join(src, n)); GRADE = "eq=contrast=1.10:saturation=1.12:gamma=1.03,"
def op(n, e=".png"): return Image.open(os.path.join(src, n + e if has(n + e) else n + "-test" + e))                  # the draft stands in until the real one is there
def cut(i, floor=30): i.putalpha(i.getchannel("A").point(lambda v: max(0, (v - floor) * 255 // (255 - floor)))); return i.crop(i.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())
def grade(i):                                                                                            # what ffmpeg's eq does to the film, so film and still match
    a = np.asarray(i.convert("YCbCr"), float); y = np.clip((a[..., 0] / 255 - .5) * 1.10 + .5, 0, 1) ** (1 / 1.03) * 255; c = (a[..., 1:] - 128) * 1.12 + 128; return Image.fromarray(np.dstack([y, c]).clip(0, 255).astype(np.uint8), "YCbCr").convert("RGB")
for n in ("open-tall", "open-wide", "end-tall", "end-wide"):
    i = grade(op(n, ".jpg")); save(i, out, n, 80)
for n in ("open-tall", "open-wide"): film(os.path.join(src, n), 66, os.path.join(out, n + ".mp4"), 24, GRADE)
for n in ("olive", "oxblood", "tan", "navy"): i = cut(op("case-" + n).convert("RGBA")); save(i.resize((760, round(760 * i.height / i.width)), Image.LANCZOS), out, "case-" + n, 82); print(n, i.width / i.height)
i = op("tag").convert("RGBA"); a = np.asarray(i).copy(); k = a[..., :3].max(2) < 46; a[k, 3] = (a[k, 3] * .30).astype(np.uint8); i = cut(Image.fromarray(a), 20); print("tag", i.width / i.height); save(i.resize((1000, round(1000 * i.height / i.width)), Image.LANCZOS), out, "tag", 82)
t = np.asarray(op("table").convert("RGB").resize((900, 900), Image.LANCZOS), float); m = np.linspace(0, 1, 900); save(Image.fromarray(t.astype(np.uint8)), out, "stone", 66)
a = op("art").convert("RGB"); w, h = a.size; save(a.crop((round(w * .024), round(h * .032), round(w * .976), round(h * .70))).resize((1300, round(1300 * (h * .668) / (w * .952))), Image.LANCZOS), out, "view", 80)
import glob
p = np.asarray(Image.open(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../blender-library/textures/Paper003/*Color*"))[0]).convert("L").resize((800, 800), Image.LANCZOS), float); p /= p.mean(); save(Image.fromarray(((1 + (p - 1) * 1.2)[..., None] * (238, 232, 216)).clip(0, 255).astype(np.uint8)), out, "paper", 60)
if len(sys.argv) > 3: i = grade(op("open-wide", ".jpg")); k = 1200 / i.width * 1.42; i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x = round(i.width * .508 - 600); i.crop((x, 40, x + 1200, 670)).save(sys.argv[3], quality=88)
sizes(out)
