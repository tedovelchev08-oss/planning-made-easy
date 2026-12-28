"""The web files for Starlight, Sunrise and Paradise, from gates.py's and gate_parts.py's renders.
  python pack_gates.py <renders/gates> <public/designs> [starlight|sunrise|paradise ...]"""
import os, sys
from PIL import Image
import numpy as np
from packing import save, film, sizes
src, root = sys.argv[1:3]; ONLY = sys.argv[3:] or ["starlight", "sunrise", "paradise"]
def op(n):
    f = os.path.join(src, n)
    if not os.path.exists(f): print("missing", n); return None
    return Image.open(f)
def fit(i, w): return i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i
def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def enc(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def cloud(k, name, front, back, all_, out, w=900):
    """each cloud was lit three times; here the lights are coloured and added up"""
    p = [op("cloud-%s-%s.png" % (k, x)) for x in ("front", "back", "all")]
    if not all(p): return
    a = [np.asarray(fit(i.convert("RGBA"), w)).astype(float) / 255 for i in p]; rgb = sum(lin(i[..., :3]) * np.array(t) for i, t in zip(a, (front, back, all_))); rgb = enc(1 - np.exp(-rgb * 1.15)); al = a[0][..., 3:]
    h = al.shape[0]; edge = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * .04), 0, 1)[:, None, None]; i = Image.fromarray((np.concatenate([rgb, al * edge], 2) * 255).astype("uint8"), "RGBA"); save(i.crop(i.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()), out, name, 72)


def gate(kind, out):
    for s, w in (("tall", 1080), ("wide", 1920)):
        d = os.path.join(src, "%s-%s" % (kind, s))
        for a, n in (("000.jpg", "start"), ("111-end.jpg", "end"), ("111-near.jpg", "near")):
            i = op("%s-%s/%s" % (kind, s, a))
            if i: save(fit(i.convert("RGB"), 810 if n == "start" and s == "tall" else 1440 if n == "start" else w), out, "%s-%s" % (n, s), 60 if n == "start" else 80)
        film(d, 112, os.path.join(out, "gate-%s.mp4" % s), 25)


def cut(n, name, w, out, q=84, box=None):
    i = op(n)
    if i: i = i.convert("RGBA"); i = i.crop(box) if box else i; save(fit(i, w), out, name, q)


def sheet(names, cols, w, name, out, q=80, box=None):
    f = [op(n) for n in names]
    if not all(f): return
    f = [(i.convert("RGBA").crop(box) if box else i.convert("RGBA")) for i in f]; h = round(w * f[0].height / f[0].width); s = Image.new("RGBA", (cols * w, -(-len(f) // cols) * h))
    for k, i in enumerate(f): s.paste(i.resize((w, h), Image.LANCZOS), (k % cols * w, k // cols * h))
    save(s, out, name, q)


for id in ONLY:
    out = os.path.join(root, id, "assets"); os.makedirs(out, exist_ok=True)
    if id == "starlight":
        gate("night", out); cut("leaf.png", "leaf", 560, out, 86)
        for v in ("dark", "lit"): cut("step-%s.png" % v, "step-" + v, 1200, out, 82, (0, 90, 1500, 900)); cut("lantern-%s.png" % v, "lantern-" + v, 220, out, 88)
        i = op("starsky.png")
        if i: a = np.asarray(i.convert("RGB")).astype(float) / 255; g = a.mean(2, keepdims=True); star = np.clip((g - .42) * 2.4, 0, 1); a = np.clip((g - .10) * np.array([.62, .80, 1.55]) + np.array([.030, .055, .165]), 0, .62) * (1 - star) + star * (.35 + .65 * a / np.maximum(a.max(2, keepdims=True), .01)); save(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")), out, "stars", 74)                        # deep blue like the gate's own night, not grey
        for k in "abd": cloud(k, "cloud-" + k, (.16, .25, .62), (.34, .20, .12), (.05, .08, .24), out)
    if id == "sunrise":
        gate("dawn", out); cut("sit.png", "sit", 420, out, 88, (170, 130, 580, 520)); cut("medal.png", "medal", 1000, out, 86); cut("rail.png", "rail", 544, out, 84, (356, 60, 900, 500)); sheet(["fly-%02d.png" % k for k in range(10)], 10, 320, "fly", out)
        for k in "abd": cloud(k, "dawn-" + k, (.95, .30, .24), (1.1, .50, .16), (.34, .10, .16), out); cloud(k, "noon-" + k, (1.5, 1.45, 1.4), (.55, .55, .6), (.30, .42, .70), out)
    if id == "paradise":
        gate("bloom", out); cut("wreath.png", "wreath", 1000, out, 82); cut("vine.png", "vine", 420, out, 80)
        for t in ("blush", "coral", "cream", "red"): sheet(["rose-%s-%02d.png" % (t, k) for k in range(20)], 5, 300, "rose-" + t, out, 78)
        for k in "abd": cloud(k, "cloud-" + k, (.80, .32, .42), (1.0, .42, .30), (.30, .12, .30), out)
    print(id); sizes(out)
