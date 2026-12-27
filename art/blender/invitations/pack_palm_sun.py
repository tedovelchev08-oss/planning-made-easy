"""The web files for Palm Shadow, from palm_sun.py's renders.
  python pack_palm_sun.py <renders/palmsun> <public/designs/palm-shadow/assets> [og.jpg]"""
import glob, os, sys
import numpy as np
from PIL import Image
from packing import film, save, sizes
src, out = sys.argv[1:3]; op = lambda n: Image.open(os.path.join(src, n)); os.makedirs(out, exist_ok=True)
for n, q in (("wall-tall", 80), ("wall-wide", 80), ("night-tall", 78), ("night-wide", 78)):
    if os.path.exists(os.path.join(src, n + ".jpg")): save(op(n + ".jpg"), out, n, q)
for n in ("wall-tall", "wall-wide"): film(os.path.join(src, n), 90, os.path.join(out, n + ".mp4"), 24)
film(os.path.join(src, "blinds"), 40, os.path.join(out, "blinds.mp4"), 23)
if os.path.exists(os.path.join(src, "blinds-shut.jpg")): save(op("blinds-shut.jpg"), out, "blinds-shut", 80); save(op("blinds.jpg"), out, "blinds-lit", 80)
# the wall itself, in shade and in sun: the scan it was rendered with, brought to the colours the render gave it
w = op("wall-tall.jpg").convert("RGB"); W, H = w.size; mean = lambda b: np.asarray(w.crop([int(v * s) for v, s in zip(b, (W, H, W, H))]), float).mean((0, 1)); shade, lit = mean((.02, .30, .16, .55)), mean((.28, .36, .55, .60)); print("shade", shade.round(), "lit", lit.round())
t = Image.open(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../blender-library/textures/white_plaster_02/*diff*"))[0]).convert("RGB").resize((1000, 1000), Image.LANCZOS); a = np.asarray(t, float); a = np.maximum(a / a.mean((0, 1)), .05); g = a.mean(2, keepdims=True)
for n, c, k in (("shade", shade, .8), ("lit", lit, 1.0)): save(Image.fromarray((c * (1 + (g - 1) * k) * (1 + (a / g - 1) * .5)).clip(0, 255).astype(np.uint8)), out, n, 62)
for n in ("frond-a", "frond-b"): l = np.asarray(op(n + ".png").convert("L").resize((800, 800), Image.LANCZOS), float); l = np.clip(1 - l / l.max(), 0, 1) ** .8; save(Image.fromarray(np.dstack([np.full((800, 800, 3), (58, 36, 18), np.uint8), (l * 255).astype(np.uint8)]), "RGBA"), out, n, 60)
i = op("dial.png").convert("RGBA"); b = i.getbbox(); b = i.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox(); save(i.crop(b).convert("RGB").resize((1200, 978), Image.LANCZOS), out, "dial", 82)
if len(sys.argv) > 3: w = op("wall-wide.jpg").convert("RGB"); k = 1200 / w.width * 1.5; w = w.resize((round(w.width * k), round(w.height * k)), Image.LANCZOS); x, y = int(w.width * .497 - 600), int(w.height * .40 - 300); w.crop((x, y, x + 1200, y + 630)).save(sys.argv[3], quality=88)
sizes(out)
