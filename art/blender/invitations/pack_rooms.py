"""Cuts the pictures of room_pieces.py into single pieces for the page one can play with (docs: the head of rooms_play.html).
  python pack_rooms.py <dir of the pieces> <dir of the page>"""
import json, os, shutil, sys
import numpy as np
from PIL import Image, ImageFilter
D, P = sys.argv[1:3]; OUT = {}; os.makedirs(P, exist_ok=True)
def lit(im, k, warm=(1, 1, 1), deep=1.0):
    """white linen white again: lighter, without burning out"""
    a = np.asarray(im, np.float32) / 255; v = a[..., :3] ** deep * k * np.array(warm, np.float32); v = np.where(v > .85, .85 + .13 * np.tanh((v - .85) / .13), v); a = np.concatenate([v, a[..., 3:]], -1); return Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8), im.mode)
for src in ("lawn-set", "barn-set", "hall-set", "things", "dance"):
    im = Image.open(os.path.join(D, src + ".png")).convert("RGBA"); J = json.load(open(os.path.join(D, src + ".json"))); k = im.width / J["w"]
    for name, (x, y, w, h) in J["cells"].items():
        cx, cy = im.width / 2 + x * k, im.height / 2 - y * k; c = im.crop((round(cx - w * k / 2), round(cy - h * k / 2), round(cx + w * k / 2), round(cy + h * k / 2))); a = np.asarray(c)[..., 3] > 20; ys, xs = np.where(a); H, W = a.shape
        hx, hy = max(W / 2 - xs.min(), xs.max() - W / 2) + 3, max(H / 2 - ys.min(), ys.max() - H / 2) + 3   # cut close, its middle still the middle
        c = c.crop((round(W / 2 - hx), round(H / 2 - hy), round(W / 2 + hx), round(H / 2 + hy))); c = lit(c, *((1.05, (1.04, 1, .93), 1.7) if name == "dance-oak" else (1.22, (1.01, 1, .97)))); n = (src[:4] + "-" if src.endswith("-set") else "") + name; c.save(os.path.join(P, n + ".webp"), quality=88, method=6)
        s = 50 / k; pad = 14; a = c.getchannel("A").resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.LANCZOS); sh = Image.new("L", (a.width + 2 * pad, a.height + 2 * pad)); sh.paste(a, (pad, pad)); sh = sh.filter(ImageFilter.GaussianBlur(4)); z = Image.new("RGBA", sh.size, (22, 16, 10, 0)); z.putalpha(sh); z.save(os.path.join(P, n + "-s.webp"), quality=70, method=6)
        OUT[n] = [round(c.width / k, 3), round(c.height / k, 3), round(z.width / 50, 3), round(z.height / 50, 3)]
for r in ("lawn", "barn", "hall"):
    f = Image.open(os.path.join(D, r + "-floor.png")).convert("RGB"); f = lit(f, {"lawn": 1.06, "barn": 1.05, "hall": 1.12}[r]); f.save(os.path.join(P, r + "-floor.webp"), quality=84, method=6)
    Image.open(os.path.join(os.path.dirname(os.path.abspath(D)), r + "-day.png")).convert("RGB").resize((360, 240), Image.LANCZOS).save(os.path.join(P, r + "-thumb.webp"), quality=82)
open(os.path.join(P, "pieces.js"), "w").write("const PIECES = " + json.dumps(OUT).replace("], ", "],\n") + ";\n"); shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rooms_play.html"), os.path.join(P, "index.html"))
print(len(OUT), "pieces", sum(os.path.getsize(os.path.join(P, f)) for f in os.listdir(P)) // 1024, "KB")
