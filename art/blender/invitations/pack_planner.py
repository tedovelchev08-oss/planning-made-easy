"""The planner's Seating page (src/lib/roomArt.ts) out of the pictures of room_pieces.py: one picture a piece, so only what stands in the room is loaded, one small sheet of blurred shadows a set,
the floors, and a sheet of little pictures for the panel. Run pack_rooms.py first (it writes the floors to cut from and the three small views).
  python pack_planner.py <dir of the pieces> <dir of pack_rooms.py's page> <public/room> <src/lib/roomPieces.ts>"""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageFilter
sys.argv, (D, P, OUT, TS) = [sys.argv[0], "", ""], sys.argv[1:5]; Image.MAX_IMAGE_PIXELS = None; os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.webp")): os.remove(f)
def lit(im, k, warm=(1, 1, 1), deep=1.0):
    a = np.asarray(im, np.float32) / 255; v = a[..., :3] ** deep * k * np.array(warm, np.float32); v = np.where(v > .85, .85 + .13 * np.tanh((v - .85) / .13), v); a = np.concatenate([v, a[..., 3:]], -1); return Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8), im.mode)
PIECES, KEEP = {}, {}; save = lambda im, n, q=86: im.save(os.path.join(OUT, n + ".webp"), quality=q, method=6)
for sheet, parts in (("lawn", ("lawn-set", "lawn-more")), ("barn", ("barn-set", "barn-more")), ("hall", ("hall-set", "hall-more")), ("things", ("things",))):
    shadows, top = [], 0
    for src in parts:
        raw = Image.open(os.path.join(D, src + ".png")).convert("RGBA"); J = json.load(open(os.path.join(D, src + ".json"))); k = raw.width / J["w"]; al = np.asarray(raw)[..., 3] > 20; im = lit(raw, 1.20, (1.01, 1, .97), 1.12)
        for name, (x, y, w, h) in J["cells"].items():
            if name == "chair" and src.endswith("more"): continue
            cx, cy = im.width / 2 + x * k, im.height / 2 - y * k; x0, y0, x1, y1 = (max(0, round(v)) for v in (cx - w * k / 2, cy - h * k / 2, cx + w * k / 2, cy + h * k / 2)); ys, xs = np.where(al[y0:y1, x0:x1])
            hx = max(cx - x0 - xs.min(), x0 + xs.max() - cx) + 2; hy = max(cy - y0 - ys.min(), y0 + ys.max() - cy) + 2; n = name if sheet == "things" else sheet + "-" + name
            cut = im.crop([round(v) for v in (cx - hx, cy - hy, cx + hx, cy + hy)]); save(cut, n); KEEP[n] = (cut, k); PIECES[n] = [round(v, 3) for v in (hx / k, hy / k, cx / k, cy / k + top)]
        shadows.append((top, raw.getchannel("A").resize((round(J["w"] * 50), round(raw.height / k * 50)), Image.LANCZOS))); top += raw.height / k
    a = Image.new("L", (max(s.width for _, s in shadows), round(top * 50)))
    for t, s in shadows: a.paste(s, (0, round(t * 50)))
    a = a.filter(ImageFilter.GaussianBlur(3.5)); z = Image.new("RGBA", a.size, (22, 16, 10, 0)); z.putalpha(a); save(z, sheet + "-s", 70)
page = lambda n: Image.open(os.path.join(P, n + ".webp"))
for r, q in (("lawn", 66), ("barn", 76), ("hall", 78)): save(page(r + "-floor").convert("RGB").resize((2560, 1707), Image.LANCZOS), r + "-floor", q); save(page(r + "-thumb").convert("RGB"), r + "-view", 80)
for n in ("oak", "marble", "stage", "aisle", "rug"): save(page("floor-" + n).convert("RGB"), "floor-" + n, 82)
save(page("white"), "white", 86)
# the panel: every thing at one size, 150 x 100
def small(im):
    f = min(138 / im.width, 92 / im.height); im = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS); z = Image.new("RGBA", (150, 100)); z.paste(im, ((150 - im.width) // 2, (100 - im.height) // 2)); return z
def with_chairs(s, name, at):
    im, k = KEEP[s + "-" + name]; ch = KEEP[s + "-chair"][0]; W = int(im.width + 2.0 * k); z = Image.new("RGBA", (W, W) if name != "head-2" else (W, int(im.height + 1.5 * k)))
    for x, y, a in at: c = ch.rotate(-a, expand=True, resample=Image.BICUBIC); z.alpha_composite(c, (round(z.width / 2 + x * k - c.width / 2), round(z.height / 2 + y * k - c.height / 2)))
    z.alpha_composite(im, ((z.width - im.width) // 2, (z.height - im.height) // 2)); return z.crop(z.getbbox())
T = {}
for s in ("lawn", "barn", "hall"):
    T[s + "-round"] = with_chairs(s, "round-8", [(1.27 * np.cos(a), 1.27 * np.sin(a), np.degrees(a) - 90) for a in np.arange(8) * np.pi / 4])
    T[s + "-rect"] = with_chairs(s, "long-8", [((j - 1.5) * .75, t * .84, 0 if t > 0 else 180) for t in (-1, 1) for j in range(4)])
    T[s + "-square"] = with_chairs(s, "square-8", [(x * np.cos(a) - 1.235 * np.sin(a), x * np.sin(a) + 1.235 * np.cos(a), np.degrees(a)) for a in np.arange(4) * np.pi / 2 for x in (-.36, .36)])
    T[s + "-head"] = with_chairs(s, "head-4", [((j - 1.5) * .8, -.78, 180) for j in range(4)]); T[s + "-sweetheart"] = with_chairs(s, "head-2", [((j - .5) * .8, -.78, 180) for j in range(2)])
    row = Image.new("RGBA", (560, 560)); [row.alpha_composite(KEEP[s + "-chair"][0], (20 + 110 * i, 10 + 185 * j)) for i in range(5) for j in range(3)]; T[s + "-rows"] = row.crop(row.getbbox())
T["dance-lawn"] = page("white").convert("RGBA")
for n, k, w, h in (("dance-barn", "oak", 700, 700), ("dance-hall", "marble", 840, 840), ("stage", "stage", 900, 540), ("aisle", "aisle", 200, 900), ("rug", "rug", 480, 320)): T[n] = page("floor-" + k).convert("RGBA").crop((0, 0, w, h))
for n, src in {"bar": "bar-36", "buffet": "buffet-34", "roses": "roses-24", "hedge": "hedge-24"}.items(): T[n] = KEEP[src][0]
for n in PIECES:
    if "-" not in n: T[n] = KEEP[n][0]
L = sorted(T); sheet = Image.new("RGBA", (1500, 100 * ((len(L) + 9) // 10)))
for i, n in enumerate(L): sheet.paste(small(T[n]), (i % 10 * 150, i // 10 * 100))
save(sheet, "small", 84)
with open(TS, "w", encoding="utf-8", newline="\n") as f:
    f.write("/** Written by art/blender/invitations/pack_planner.py: don't edit. In metres: half a picture's width and depth, then where its shadow lies on its set's sheet. */\nexport const PIECES: Record<string, [number, number, number, number]> = {\n" + "".join("  %s: %s,\n" % (json.dumps(n), json.dumps(v)) for n, v in PIECES.items()) + "};\n\n/** the panel's little pictures, in the order of their sheet: ten a row, 150 by 100 */\nexport const SMALL = " + json.dumps(L) + ";\n")
S = {f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in os.listdir(OUT)}; print(len(S), "files", sum(S.values()), "KB"); print({k: v for k, v in S.items() if v > 60}); print(len(L), "small ones")
