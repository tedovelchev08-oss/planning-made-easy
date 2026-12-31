"""The web files for Aegean, from aegean.py's renders.
  python pack_aegean.py <renders/aegean> <public/designs/aegean/assets>"""
import glob, os, shutil, sys, tempfile
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from packing import save as save_, film, sizes
pool = ThreadPoolExecutor(5); jobs = []
def save(*a): jobs.append(pool.submit(save_, *a))
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); STRIP = 80
def op(n, e="png"): return Image.open(os.path.join(src, n + "." + e))
def light(i, h):
    """noon lime is white, evening walls are warm, and lamplight behind a window is the colour of a flame"""
    a = np.asarray(i.convert("RGBA"), np.float32); c = a[..., :3]
    if h == "noon": c = 255 * (c / 255) ** .70 * np.array((1.015, 1.0, .985))
    if h == "gold": c = 255 * (c / 255) ** np.array((.86, 1.0, 1.16)) * np.array((1.05, 1.0, .96))
    if h in ("dusk", "night"): c = 255 * (c / 255) ** (.92 if h == "dusk" else .95); k = np.clip((c.min(-1, keepdims=True) - 205) / 40, 0, 1); c = c * (1 - k) + c * np.array((1.0, .84, .52)) * k
    a[..., :3] = np.clip(c, 0, 255); return Image.fromarray(a.astype(np.uint8), "RGBA")


HOURS = ("noon", "gold", "dusk", "night")
for f in sorted(glob.glob(os.path.join(src, "house-*-*.png"))):
    n = os.path.basename(f)[:-4]; _, kind, h = n.split("-")
    if h not in HOURS: continue
    i = light(Image.open(f), h); W, H = i.size; save(i.crop((0, 0, W, H - STRIP)), out, kind + "-" + h, 80); s = i.crop((0, H - STRIP, W, H)); t = Image.new("RGBA", (W, 2 * STRIP)); t.paste(s, (0, 0)); t.paste(s.transpose(Image.FLIP_TOP_BOTTOM), (0, STRIP)); save(t, out, kind + "-wall-" + h, 74)
for h in HOURS:
    for n in ("edge", "sails"):
        if os.path.exists(os.path.join(src, "%s-%s.png" % (n, h))): i = light(op("%s-%s" % (n, h)), h); k = 1.45 if (n, h) == ("edge", "night") else 1.2 if (n, h) == ("edge", "dusk") else 1; r = i.split(); save(Image.merge("RGBA", [c.point(lambda v, k=k: min(255, int(v * k))) for c in r[:3]] + [r[3]]), out, "%s-%s" % (n, h), 78)
    for s in ("tall", "wide"):
        if os.path.exists(os.path.join(src, "sea-%s-%s.jpg" % (s, h))): save(op("sea-%s-%s" % (s, h), "jpg"), out, "sea-%s-%s" % (s, h), 74)
for s in ("tall", "wide"):
    i = op("home-" + s, "jpg").convert("RGB"); y = round(i.height * (.485 if s == "tall" else .33)); w = np.asarray(i, np.float32).copy(); c = w[y:]; k = np.clip((c.min(-1, keepdims=True) - 170) / 50, 0, 1); w[y:] = c * (1 - k) + c * np.array((1.04, .86, .54)) * k; save(Image.fromarray(np.clip(w, 0, 255).astype(np.uint8)), out, "home-" + s, 80)          # lamplight, below the moon
    o = sorted(glob.glob(os.path.join(src, "open-%s-[0-9][0-9][0-9].jpg" % s)))
    if len(o) == 112: t = tempfile.mkdtemp(); [shutil.copy(f, os.path.join(t, "%03d.jpg" % k)) for k, f in enumerate(o)]; film(t, 112, os.path.join(out, "open-%s.mp4" % s), 25); shutil.rmtree(t); save(Image.open(o[0]), out, "start-" + s, 60); save(Image.open(o[-1]), out, "first-" + s, 84)
for n, w in (("bell", 300), ("boat", 200), ("cupola", 260), ("sign", 900), ("tag", 320)):
    if os.path.exists(os.path.join(src, n + ".png")): i = op(n).convert("RGBA"); i = i.resize((w, round(w * i.height / i.width)), Image.LANCZOS); save(light(i, "noon" if n in ("cupola", "boat") else ""), out, n, 88)
[j.result() for j in jobs]; sizes(out)
