"""The web files for Palm Springs, from ocean_strip.py's renders. A draft (<scene>-test) stands in until the real one is there.
  python pack_ocean_strip.py <renders/strip> <public/designs/palm-springs/assets>
It also writes the places for names and hours into luma-springs.js (between the /*tall*/ /*wide*/ /*front*/ marks)."""
import json, os, re, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from packing import film, save, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); at = lambda n: os.path.join(src, n)
find = lambda n: next((at(n + e) for e in (".jpg", ".png", "-test.jpg", "-test.png") if os.path.exists(at(n + e))), None)
def flat(n, w, q, name=None):
    f = find(n)
    if not f: print("missing", n); return
    i = Image.open(f).convert("RGB"); i = i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i; save(i, out, name or n, q)
def cut(n, w, q=82, name=None, trim=True):
    f = find(n)
    if not f: print("missing", n); return
    i = Image.open(f).convert("RGBA"); i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 14 else 0).getbbox()) if trim else i; i = i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i; save(i, out, name or n, q); print(n, i.size)
for s in ("tall", "wide"):
    w = 1080 if s == "tall" else 1760
    for n in ("lit", "late", "bay"): flat(n + "-" + s, w, 80)
    flat("drive-" + s if find("drive-" + s) else "lit-" + s, w, 80, "drive-" + s); film(at("drive-" + s), 100, os.path.join(out, "drive-" + s + ".mp4"), 24, "scale=810:-2," if s == "tall" else "scale=1440:-2,", 22)
for k in "abc":
    for on in ("", "on"): flat("front-" + k + on, 1000, 76)
cut("car", 1000, 84, trim=False); cut("side", 1300, 84); cut("tree", 760, 70); cut("hat", 360); cut("hat2", 360); cut("plate", 640, 84); cut("starter", 440, 84)
if find("road"):                                                                          # laid edge to edge: its light evened out, its borders faded into its own middle
    a = np.asarray(Image.open(find("road")).convert("RGB").resize((1000, 1000), Image.LANCZOS), float); low = np.dstack([gaussian_filter(a[..., i], 170) for i in range(3)]); a = a / low * (.55 * a.mean((0, 1)) + .45 * low); b = np.roll(a, (500, 500), (0, 1)); g = np.abs(np.linspace(-1, 1, 1000)); k = np.maximum(g[:, None], g[None]); k = np.clip((k - .55) / .4, 0, 1)[..., None]; k = k * k * (3 - 2 * k); save(Image.fromarray((a * (1 - k) + b * k).clip(0, 255).astype(np.uint8)), out, "road", 62)
js = os.path.join(out, "..", "luma-springs.js"); s = open(js, encoding="utf-8").read(); r = lambda q: json.dumps(q, separators=(",", ":"))
def put(mark, text):
    global s; s, n = re.subn(r"/\*%s\*/.*?/\*\*/|/\*%s\*/.*?(?= \}[,\n])" % (mark, mark), lambda m: "/*%s*/%s%s" % (mark, text, "/**/" if m.group(0).endswith("/**/") else ""), s, count=1, flags=re.S); assert n, mark
for k in ("tall", "wide"):
    f = at("drive-%s.json" % k); f = f if os.path.exists(f) else at("lit-%s.json" % k)
    if os.path.exists(f): j = json.load(open(f)); put(k, "%s, board: %s" % (r(j["at"]), r(j["board"])))
if os.path.exists(at("front.json")): put("front", r(json.load(open(at("front.json")))))
open(js, "w", encoding="utf-8", newline="\n").write(s); sizes(out)
