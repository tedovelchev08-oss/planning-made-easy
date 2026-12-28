"""The web files for Wildflower, from meadow.py's and meadow_parts.py's renders.
  python pack_wildflower.py <renders/meadow> <public/designs/wildflower/assets>"""
import glob, os, shutil, sys, tempfile
import numpy as np
from PIL import Image
from packing import save, film, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
fit = lambda i, w: i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i
box = lambda i: i.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
def op(n): f = os.path.join(src, "part-%s.png" % n); return Image.open(f).convert("RGBA") if os.path.exists(f) else print("missing", n)
def level(i):
    """the same light all the way down, so that a paper drawn out longer shows no join"""
    a = np.asarray(i, float).copy(); H = len(a); m = a[:, i.width // 8:-i.width // 8, :3].mean(1); ok = np.flatnonzero(a[:, i.width // 8:-i.width // 8, 3].min(1) > 250); m[:ok[0] + 6] = m[ok[0] + 6]; m[ok[-1] - 12:] = m[ok[-1] - 12]; k = np.ones(161) / 161; m = np.stack([np.convolve(np.pad(m[:, c], 80, "edge"), k, "valid") for c in range(3)], 1); y = np.arange(H) / H; w = np.clip(np.minimum((y - .16) / .08, 1), 0, 1)[:, None]; g = 1 + (m[H // 2] / m - 1) * w; a[..., :3] *= g[:, None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def times(i, k): return Image.merge("RGBA", [c.point(lambda v, m=m: min(255, int(v * m))) for c, m in zip(i.split(), (*k, 1))])


for s in ("tall", "wide"):
    for k in ("mixed", "poppy", "gold", "cosmos", "corn", "daisy"):
        f = os.path.join(src, "field-%s-%s.jpg" % (k, s))
        if os.path.exists(f): save(Image.open(f), out, "%s-%s" % (k, s), 74)
    o = sorted(glob.glob(os.path.join(src, "open-%s-[0-9][0-9][0-9].jpg" % s)))
    if len(o) == 112: t = tempfile.mkdtemp(); [shutil.copy(f, os.path.join(t, "%03d.jpg" % k)) for k, f in enumerate(o)]; film(t, 112, os.path.join(out, "open-%s.mp4" % s), 25); shutil.rmtree(t); save(Image.open(o[0]), out, "start-" + s, 60); save(Image.open(o[-1]), out, "end-" + s, 80)
for k in ("poppy", "gold", "cosmos", "corn", "daisy"):
    for n in (1, 2, 3):
        i = op("stem-%s-%d" % (k, n))
        if i: a = np.asarray(i.getchannel("A")); y0 = box(i)[1]; foot = np.flatnonzero(a[box(i)[3] - 6] > 60).mean(); i = i.crop((0, 0, i.width, box(i)[3])); save(fit(i, 420), out, "%s-%d" % (k, n), 82); h = np.asarray(i.getchannel("A"))[y0:y0 + 90] > 90; x = np.flatnonzero(h.any(0)); print(k, n, "foot %.3f head %.3f %.3f ratio %.3f" % (foot / i.width, x.mean() / i.width, (y0 + 60) / i.height, i.width / i.height))
i = op("jar")
if i: i = i.crop(box(i)); print("jar", i.size); save(fit(i, 460), out, "jar", 88)
i = op("ledge")
if i: i = i.crop(box(i)); i = times(i, (1.06, .98, .86)); save(i, out, "ledge", 80); print("ledge", i.size)
for n, k, a, b in (("sheet", (1.20, 1.17, 1.10), .30, .70), ("packet", (1.22, 1.16, 1.02), .32, .70)):
    i = op(n)
    if i: i = fit(times(i.crop(box(i)), k), 900); W, H = i.size; i = level(i); y0, y1 = round(H * a), round(H * b); save(i.crop((0, 0, W, y0)), out, n + "-top", 86); save(i.crop((0, y1, W, H)), out, n + "-end", 86); mid = i.crop((0, y0, W, y1)); m = Image.new("RGBA", (W, mid.height * 2)); m.paste(mid, (0, 0)); m.paste(mid.transpose(Image.FLIP_TOP_BOTTOM), (0, mid.height)); save(m, out, n + "-mid", 80); print(n, W, H, y0, H - y1)
C = [op("clock-%d" % k) for k in range(9)]
if all(C): w, h = 200, round(200 * C[0].height / C[0].width); S = Image.new("RGBA", (w * 9, h)); [S.paste(c.resize((w, h), Image.LANCZOS), (w * k, 0)) for k, c in enumerate(C)]; save(S, out, "clock", 84); print("clock", w, h)
f = os.path.join(src, "wing.png")
if os.path.exists(f): save(Image.open(f).convert("RGBA").resize((120, 120), Image.LANCZOS), out, "wing", 84)
f = os.path.join(src, "../../blender-library/skies/kloofendal_48d_partly_cloudy_puresky.jpg")
if os.path.exists(f):                       # behind the reply: only sky
    i = Image.open(f).convert("RGB"); W, H = i.size
    for s, (w, h) in (("tall", (900, 1600)), ("wide", (1600, 900))): c = H * (.40 if s == "tall" else .30); x = W * (.40 if s == "tall" else .30); b = i.crop((round(x), round(H * .47 - c), round(x + c * w / h), round(H * .47))).resize((w, h), Image.LANCZOS); a = np.asarray(b, float); g = a.mean(2, keepdims=True); k = (a[..., 2:] - a[..., :1]).clip(0, 90) / 90; a = a + k * (-52, -4, 14); save(Image.fromarray(a.clip(0, 255).astype(np.uint8)), out, "sky-" + s, 74)
sizes(out)
