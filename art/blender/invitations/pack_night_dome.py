"""The web files for Celestial, from night_dome.py's renders.
  python pack_night_dome.py <renders/night> <public/designs/celestial/assets> [og.jpg]"""
import glob, os, sys
import numpy as np
from PIL import Image
from packing import save, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); has = lambda n: os.path.exists(os.path.join(src, n))
def op(n): return Image.open(os.path.join(src, n + ".png" if has(n + ".png") else n + "-test.png")).convert("RGBA")      # the draft stands in until the real one is there
def solid(i, floor=34): i.putalpha(i.getchannel("A").point(lambda v: max(0, (v - floor) * 255 // (255 - floor)))); return i.crop(i.getchannel("A").point(lambda v: 255 if v > 14 else 0).getbbox())
for n in ("dome-tall", "dome-wide", "shut-l-tall", "shut-r-tall", "shut-l-wide", "shut-r-wide"):
    if has(n + ".png") or has(n + "-test.png"): save(op(n), out, n, 80)
if has("chart.png"): i = op("chart"); save(i.resize((1040, 1200), Image.LANCZOS), out, "chart", 82)
save(op("eye").resize((1000, 1000), Image.LANCZOS), out, "eye", 82)
if has("plate.png"): i = solid(op("plate"), 60); save(i.resize((900, round(900 * i.height / i.width)), Image.LANCZOS), out, "plate", 82); print("plate", i.width / i.height)
save(op("desk").convert("RGB").resize((1000, 1000), Image.LANCZOS), out, "desk", 64)
F = sorted(glob.glob(os.path.join(src, "moon", "[0-9][0-9].png")))
if len(F) >= 30:                                                                # all thirty nights on one sheet, 6 across
    s = Image.new("RGBA", (6 * 300, 5 * 300))
    for k, f in enumerate(F[:30]): s.paste(Image.open(f).convert("RGBA").resize((300, 300), Image.LANCZOS), (k % 6 * 300, k // 6 * 300))
    save(s, out, "moon", 80)
p = Image.open(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../blender-library/textures/Paper003/*Color*"))[0]).convert("RGB").resize((900, 900), Image.LANCZOS); g = np.asarray(p, float); g = g / g.mean((0, 1)); save(Image.fromarray(((1 + (g - 1) * 1.3) * (232, 222, 202)).clip(0, 255).astype(np.uint8)), out, "paper", 60)
sizes(out)
