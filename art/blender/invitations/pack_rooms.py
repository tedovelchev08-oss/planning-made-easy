"""Makes the page one can play with (rooms_play.html) out of the pictures of room_pieces.py: one sheet of pieces a room, one of things, one of floors, each with a small blurred copy for the shadows.
  python pack_rooms.py <dir of the pieces> <dir of the page>"""
import json, os, shutil, sys
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None; D, P = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); SHEETS, CELLS = {}, {}; os.makedirs(P, exist_ok=True)
def lit(im, k, warm=(1, 1, 1), deep=1.0):
    """white linen white again: lighter, without burning out"""
    a = np.asarray(im, np.float32) / 255; v = a[..., :3] ** deep * k * np.array(warm, np.float32); v = np.where(v > .85, .85 + .13 * np.tanh((v - .85) / .13), v); a = np.concatenate([v, a[..., 3:]], -1); return Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8), im.mode)
for src, n in (("lawn-set", "lawn"), ("barn-set", "barn"), ("hall-set", "hall"), ("things", "things"), ("surfaces", "surfaces")):
    im = Image.open(os.path.join(D, src + ".png")).convert("RGBA"); J = json.load(open(os.path.join(D, src + ".json"))); k = im.width / J["w"]; al = np.asarray(im)[..., 3] > 20
    im = lit(im, 1.20, (1.01, 1, .97), 1.12); SHEETS[n] = [round(k, 3), im.width, im.height]
    for name, (x, y, w, h) in J["cells"].items():
        cx, cy = im.width / 2 + x * k, im.height / 2 - y * k; x0, y0, x1, y1 = (max(0, round(v)) for v in (cx - w * k / 2, cy - h * k / 2, cx + w * k / 2, cy + h * k / 2)); ys, xs = np.where(al[y0:y1, x0:x1]); hx = max(cx - x0 - xs.min(), x0 + xs.max() - cx) + 2; hy = max(cy - y0 - ys.min(), y0 + ys.max() - cy) + 2
        if n == "surfaces":
            box = [round(v) for v in (cx - hx, cy - hy, cx + hx, cy + hy)]
            if name != "white": f = im.crop([round(v) for v in (cx - 4.15 * k, cy - 4.15 * k, cx + 4.15 * k, cy + 4.15 * k)]).convert("RGB"); lit(f, *{"oak": (.98, (1.05, 1, .90), 1.75), "stage": (.90, (1, 1, 1), 1.5)}.get(name, (1, ))).save(os.path.join(P, "floor-" + name + ".webp"), quality=84, method=6); continue
            im.crop(box).save(os.path.join(P, "white.webp"), quality=88, method=6); continue
        CELLS[name if n == "things" else n + "-" + name] = [n] + [round(v / k, 3) for v in (cx, cy, hx, hy)]
    if n == "surfaces": continue
    im.save(os.path.join(P, n + ".webp"), quality=86, method=6); a = im.getchannel("A").resize((round(J["w"] * 50), round(im.height / k * 50)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.5)); z = Image.new("RGBA", a.size, (22, 16, 10, 0)); z.putalpha(a); z.save(os.path.join(P, n + "-s.webp"), quality=70, method=6)
for r in ("lawn", "barn", "hall"):
    lit(Image.open(os.path.join(D, r + "-floor.png")).convert("RGB"), {"lawn": 1.06, "barn": 1.05, "hall": 1.12}[r]).save(os.path.join(P, r + "-floor.webp"), quality=84, method=6)
    Image.open(os.path.join(os.path.dirname(os.path.abspath(D)), r + "-day.png")).convert("RGB").resize((360, 240), Image.LANCZOS).save(os.path.join(P, r + "-thumb.webp"), quality=82)
open(os.path.join(P, "pieces.js"), "w").write("// where each piece lies on its sheet, in metres: [sheet, middle x, middle y, half its width, half its depth]; SHEETS = dots a metre, width, height\nconst SHEETS = " + json.dumps(SHEETS) + ";\nconst PIECES = " + json.dumps(CELLS).replace("], ", "],\n") + ";\n"); shutil.copy(os.path.join(HERE, "rooms_play.html"), os.path.join(P, "index.html"))
print(len(CELLS), "pieces", sum(os.path.getsize(os.path.join(P, f)) for f in os.listdir(P)) // 1024, "KB"); print(sorted(os.listdir(P)))
