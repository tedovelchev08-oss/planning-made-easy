"""The web files for Palm Springs, from neon_motel.py's renders.
  python pack_neon_motel.py <renders/motel> <public/designs/palm-springs/assets> [og.jpg]    (…-test drafts stand in for what isn't rendered yet)"""
import glob, os, sys
import numpy as np
from PIL import Image
from packing import film, save, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
def op(n):
    for e in (".jpg", ".png", "-test.jpg", "-test.png"):
        f = os.path.join(src, n + e)
        if os.path.exists(f) and not (e == ".jpg" and n.startswith(("door", "key", "sign", "bell"))): return Image.open(f)
    print("no", n)
def put(n, q, size=None, name=None):
    i = op(n)
    if i: save(i.resize(size, Image.LANCZOS) if size else i, out, name or n, q)
for n in ("off-tall", "off-wide", "on-tall", "on-wide"): put(n, 80)
for n in ("on-tall", "on-wide", "water"): film(os.path.join(src, n), 60, os.path.join(out, n + ".mp4"), 25, "" if n != "water" else "scale=720:720,", 20)
put("water", 72, (720, 720)); put("inside", 78, (560, 1200)); put("rack", 82); put("sign-arrow", 84, (1000, 1000), "arrow"); put("sign-tab", 84, (660, 220), "tab"); put("bell", 84, (560, 436))
for c in ("coral", "mustard", "teal"): put("door-" + c, 82, (560, 1200)); put("key-" + c, 84, (560, 703))
t = Image.open(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../blender-library/textures/white_stucco/*diff*"))[0]).convert("RGB").resize((900, 900), Image.LANCZOS); a = np.asarray(t, float).mean(2, keepdims=True); a /= a.mean()
nor = glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../blender-library/textures/white_stucco/*nor*"))
if nor: n = np.asarray(Image.open(nor[0]).convert("RGB").resize((900, 900), Image.LANCZOS), float); a = a * (1 + ((n[..., 1:2] - 127) / 127) * 1.5 - ((n[..., :1] - 127) / 127) * .8)      # the last light rakes across it
save(Image.fromarray((np.array([78, 50, 74]) * a).clip(0, 255).astype(np.uint8)), out, "wall", 70)
if len(sys.argv) > 3: w = op("on-wide").convert("RGB"); w = w.resize((1500, 844), Image.LANCZOS); w.crop((150, 100, 1350, 730)).save(sys.argv[3], quality=88)
sizes(out)
