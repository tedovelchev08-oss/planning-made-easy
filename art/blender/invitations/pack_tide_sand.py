"""The web files for The Tide, from tide_sand.py's renders.
  python pack_tide_sand.py <renders/tide> <public/designs/tide/assets> [og.jpg]"""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from packing import film, save, sizes
src, out = sys.argv[1:3]; op = lambda n: Image.open(os.path.join(src, n)); has = lambda n: os.path.exists(os.path.join(src, n)); os.makedirs(out, exist_ok=True)
G = 1.38; bright = lambda im: im.point([round(255 * (v / 255) ** (1 / G)) for v in range(256)] * 3)                    # the evening is over: seen from above the beach is lighter
for n, q in (("shore-tall", 82), ("shore-wide", 82), ("wash", 78)):                       # the draft stands in until the real one is there
    f = next((x for x in (n + ".jpg", n + "-test-83.jpg") if has(x)), None)
    if f: save(bright(op(f).convert("RGB")) if n == "wash" else op(f).convert("RGB"), out, n, q)
    film(os.path.join(src, n), 84, os.path.join(out, n + ".mp4"), 25 if n == "wash" else 24, "eq=gamma=%s," % G if n == "wash" else "", 20)
# the sand: two repeats of the scan, with the light on it evened out so it can be laid edge to edge
a = np.asarray(op("tile.png").convert("RGB"), float); low = np.dstack([gaussian_filter(a[..., i], 26, mode="wrap") for i in range(3)]); a = (1 + (a / low - 1) * .72) * a.mean((0, 1)); save(bright(Image.fromarray(a.clip(0, 255).astype(np.uint8))), out, "sand", 66); print("sand", a.mean((0, 1)).round())
e = np.asarray(op("edge.png").convert("RGBA"), float).copy(); l = e[..., :3].mean(2); k = np.clip((l - 70) / 90, 0, 1); e[..., 3] *= .30 + .70 * k * k * (3 - 2 * k); e[..., :3] = e[..., :3] * k[..., None] + (1 - k[..., None]) * (96, 60, 40); save(Image.fromarray(e.astype(np.uint8), "RGBA"), out, "edge", 74)      # between the bubbles the sand shows through
save(bright(op("end.png").convert("RGB")), out, "end", 76)
for n, w in (("shell", 640), ("bottle", 900), ("glass", 640), ("stones", 560), ("pebble", 800)):
    i = op(n + ".png").convert("RGBA")
    if n == "bottle" and has("bottle-shade.png"):
        a, b = np.asarray(i).copy(), np.asarray(op("bottle-shade.png").convert("RGBA").resize(i.size)); k = (a[..., :3].max(2) < 14) & (b[..., :3].max(2) < 14); a[k] = b[k]; a[k, 3] = (a[k, 3] * .74).astype(np.uint8); i = Image.fromarray(a)
    i.putalpha(i.getchannel("A").point(lambda v: max(0, (v - 34) * 255 // 221))); i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 14 else 0).getbbox()); save(i.resize((w, round(w * i.height / i.width)), Image.LANCZOS), out, n, 80); print(n, round(i.width / i.height, 3))
p = Image.open(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../blender-library/textures/Paper003/*Color*"))[0]).convert("RGB").resize((900, 900), Image.LANCZOS); g = np.asarray(p, float); g = g / g.mean((0, 1)); save(Image.fromarray(((1 + (g - 1) * 1.3) * (243, 230, 204)).clip(0, 255).astype(np.uint8)), out, "paper", 60)
if len(sys.argv) > 3 and has("shore-wide.jpg"): w = op("shore-wide.jpg").convert("RGB"); h = round(1200 * w.height / w.width); w = w.resize((1200, h), Image.LANCZOS); w.crop((0, h - 630, 1200, h)).save(sys.argv[3], quality=88)
sizes(out)
