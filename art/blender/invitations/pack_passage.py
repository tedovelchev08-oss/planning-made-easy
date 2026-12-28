"""The web files for Passage, from passage.py's and passage_parts.py's renders.
  python pack_passage.py <renders/passage> <public/designs/passage/assets>"""
import glob, os, shutil, sys, tempfile
import numpy as np
from PIL import Image
from packing import save, film, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
def fit(i, w): return i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i
def op(n, keep=False):
    f = os.path.join(src, "part-%s.png" % n)
    if not os.path.exists(f): print("missing", n); return None
    i = Image.open(f).convert("RGBA"); return i if keep else i.crop(i.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox())


for s in ("tall", "wide"):
    ride = [f for f in sorted(glob.glob(os.path.join(src, "ride-%s-[0-9][0-9][0-9].jpg" % s)))]
    if len(ride) == 72:
        for k, f in enumerate(ride): save(fit(Image.open(f), 640 if s == "tall" else 1080), out, "%s-%02d" % (s, k), 62)
        save(Image.open(ride[0]), out, "first-" + s, 86)
    o = sorted(glob.glob(os.path.join(src, "open-%s-[0-9][0-9][0-9].jpg" % s)))
    if len(o) == 112:
        t = tempfile.mkdtemp(); [shutil.copy(f, os.path.join(t, "%03d.jpg" % k)) for k, f in enumerate(o)]; film(t, 112, os.path.join(out, "open-%s.mp4" % s), 25); shutil.rmtree(t); save(Image.open(o[0]), out, "start-" + s, 60)
for n in ("lantern-off", "lantern-on"):
    i = op(n, True); a = op("lantern-off", True)
    if i and a: b = a.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox(); i = i.crop(b)
    if n == "lantern-on":                   # lit from inside: the light goes through the paper, warmest at the ends
        r, g, bl, al = i.split(); h = i.height; k = [abs(y / h - .60) * 2.2 for y in range(h)]; m = Image.new("L", (1, h)); m.putdata([int(255 * max(.0, min(1, v))) for v in k]); m = m.resize(i.size)
        warm = Image.composite(Image.merge("RGB", (r, g.point(lambda v: int(v * .70)), bl.point(lambda v: int(v * .42)))), Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.12))), g.point(lambda v: int(v * .98)), bl.point(lambda v: int(v * .74)))), m); warm.putalpha(al); i = warm
    save(fit(i, 620), out, n, 84); print(n, i.size)
for n, w in (("boat", 460), ("oar", 700)):
    i = op(n)
    if i: print(n, i.size); save(fit(i, w), out, n, 84)
i = op("board")
if i:                                       # the three planks, found by the gaps between them
    a = np.asarray(i.getchannel("A")); W, H = i.size; full = (a[:, W // 3:W // 2] > 200).mean(1) > .5; e = np.flatnonzero(np.diff(np.r_[0, full.astype(int), 0])); P = [(x, y) for x, y in zip(e[::2], e[1::2]) if y - x > 60]; print("planks", P)
    save(fit(i.crop((0, 0, W, P[0][0])), 900), out, "rope", 84); save(fit(i.crop((0, *P[0][:1], W, P[0][1])), 900), out, "plank-a", 84); b = i.crop((0, P[1][0], W, P[1][1])); save(fit(b, 900), out, "plank-b", 84); save(fit(b.transpose(Image.FLIP_LEFT_RIGHT), 900), out, "plank-c", 84); print("rope ratio", P[0][0] / W)
i = op("linen")
if i: i = Image.merge("RGBA", [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(i.split(), (1.17, 1.15, 1.12, 1))])
if i:                                       # rod and ropes, the part that is drawn out, the hem
    i = fit(i, 900); W, H = i.size; a, b = round(H * .245), round(H * .80); print("linen", i.size, a, b); save(i.crop((0, 0, W, a)), out, "linen-top", 86); save(i.crop((0, a, W, a + 40)), out, "linen-mid", 90); m = i.crop((0, a, W, a + 1)).resize((W, H - b)); g = Image.new("L", (1, H - b)); g.putdata([max(0, 255 - k * 2) for k in range(H - b)]); e = Image.composite(m, i.crop((0, b, W, H)), g.resize((W, H - b))); save(e, out, "linen-end", 86)
i = op("water", True)
if i: save(Image.merge("RGB", [c.point(lambda v, k=k, o=o: min(255, int(v * k + o))) for c, k, o in zip(fit(i.convert("RGB"), 900).split(), (1.0, .92, .95), (34, 8, 42))]), out, "water", 74); w_ = Image.open(os.path.join(out, "water.webp")).convert("RGB"); t = Image.new("RGB", (w_.width, w_.height * 2)); t.paste(w_, (0, 0)); t.paste(w_.transpose(Image.FLIP_TOP_BOTTOM), (0, w_.height)); save(t, out, "water", 72)
sizes(out)
