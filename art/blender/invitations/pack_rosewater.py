"""The web files for Rosewater, from rose.py's and rosewater_parts.py's renders.
  python pack_rosewater.py <renders/rose> <public/designs/rosewater/assets>"""
import glob, os, shutil, sys, tempfile
from PIL import Image
from packing import save, film, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
def fit(i, w): return i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i
def box(i): return i.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
def op(n): return Image.open(os.path.join(src, "part-%s.png" % n)).convert("RGBA")
def lift(i, k): return Image.merge("RGBA", [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(i.split(), (*k, 1))])


for s in ("tall", "wide"):
    way = sorted(glob.glob(os.path.join(src, "way-%s-[0-9][0-9][0-9].jpg" % s)))
    if len(way) == 72:
        for k, f in enumerate(way): save(fit(Image.open(f), 660 if s == "tall" else 1120), out, "%s-%02d" % (s, k), 64)
    o = sorted(glob.glob(os.path.join(src, "open-%s-[0-9][0-9][0-9].jpg" % s)))
    if len(o) == 112: t = tempfile.mkdtemp(); [shutil.copy(f, os.path.join(t, "%03d.jpg" % k)) for k, f in enumerate(o)]; film(t, 112, os.path.join(out, "open-%s.mp4" % s), 25); shutil.rmtree(t); save(Image.open(o[0]), out, "start-" + s, 60)
for n, k in (("red", (1.1, 1.1, 1.1)), ("blush", (1.22, 1.22, 1.20))):      # lip, the part that is drawn out, foot
    i = lift(op(n), k); i = fit(i.crop(box(i)), 900); W, H = i.size; a, b = round(H * .19), round(H * .74); print(n, i.size, "lip %.4f foot %.4f" % (a / W, (H - b) / W)); save(i.crop((0, 0, W, a)), out, n + "-lip", 86); save(i.crop((0, a, W, a + 1)).resize((W, 40)), out, n + "-mid", 90)
    m = i.crop((0, a, W, a + 1)).resize((W, H - b)); g = Image.new("L", (1, H - b)); g.putdata([max(0, 255 - k_ * 2) for k_ in range(H - b)]); f = i.crop((0, b, W, H)); al = f.getchannel("A"); f = Image.composite(m, f, g.resize((W, H - b))); f.putalpha(al); save(f, out, n + "-foot", 86)
for n, w in (("send", 800), ("petal", 420), ("core", 620)): i = op(n); i = i.crop(box(i)); print(n, i.size); save(fit(i, w), out, n, 86)
i = op("petal"); save(fit(i.crop(box(i)), 64), out, "petal-s", 84)
B = [op("bud%02d" % k) for k in range(12)]; S = Image.new("RGBA", (4 * 220, 3 * 220)); [S.paste(b.resize((220, 220), Image.LANCZOS), (k % 4 * 220, k // 4 * 220)) for k, b in enumerate(B)]; save(S, out, "bud", 84)
w = fit(op("water").convert("RGB"), 900); w = w.crop((0, 0, w.width, round(w.height * .36))); t = Image.new("RGB", (w.width, w.height * 2)); t.paste(w, (0, 0)); t.paste(w.transpose(Image.FLIP_TOP_BOTTOM), (0, w.height)); save(t, out, "water", 70)
sizes(out)
