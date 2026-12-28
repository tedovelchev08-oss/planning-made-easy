"""The web files for Dinner on the shore, from shore_dinner.py's passes; also writes where flames and words stand into luma-dinner.js.
  python pack_dinner.py <renders/dinner> <public/designs/shore-dinner/assets> <blender-library/textures>"""
import json, os, re, sys
import numpy as np
from PIL import Image
from packing import save, sizes
src, out, tex = sys.argv[1:4]; S = {}
SEA = {"sea-tall": (.517, .665), "sea-wide": (.495, .735), "end-tall": (.325, .325), "end-wide": (.235, .235)}              # horizon, and where the sand begins
LIT = {"end": dict(dusk=.55, a=1, b=1, c=1, lamp=2.2), "sea": dict(dusk=.4, blue=.6), "place": dict(dusk=.5, a=2.1, b=2.1), "seats": dict(night=2.4)}
def rosy(i, hz):
    """under a red sky the back of the wave came out grey-green: there the water takes the sky's colour"""
    a = np.asarray(i, float).copy(); H = len(a); r = slice(int(H * hz), int(H * (hz + .13))); b = a[r]; g = np.minimum(b[..., 1], .62 * b[..., 0] + .24 * b[..., 2]); red = np.maximum(b[..., 0], b[..., 1] * 1.12); a[r] = np.stack([red, g, np.maximum(b[..., 2], b[..., 1] * 1.05)], -1); return Image.fromarray(a.clip(0, 255).astype("uint8"))
for n in ("end-tall", "end-wide", "sea-tall", "sea-wide", "place-tall", "place-wide", "seats"):
    j = json.load(open(os.path.join(src, n + ".json"))); w = 900 if n.endswith("tall") else 1000 if n == "seats" else 1600; t = 0
    for p, e in j["expo"].items():
        i = Image.open(os.path.join(src, f"{n}-{p}.png")).convert("RGB"); i = rosy(i, SEA[n][0]) if n.startswith("end") and p == "dusk" else i; i = i.resize((w, round(w * i.height / i.width)), Image.LANCZOS); save(i, out, f"{n}-{p}", 80); t = t + (np.asarray(i, float) / 255) ** 2.2 * LIT[n.split("-")[0]].get(p, 0) / 2 ** e
    save(Image.fromarray(((1 - np.exp(-1.35 * t)) ** (1 / 2.2) * 255).astype("uint8")), out, n + "-lit", 72)
    S[n] = dict(ratio=round(j["ratio"], 5), expo=j["expo"], flames=[[round(v, 4) for v in f[:3]] + [f[3]] for f in j["flames"]], words={k: [[round(v, 4) for v in p] for p in q] for k, q in j["words"].items()}, **({"sea": SEA[n]} if n in SEA else {}))
for n, w in (("taper", 100), ("stick", 300), ("lantern", 300)):
    i = Image.open(os.path.join(src, n + ".png")).convert("RGBA"); i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()); save(i.resize((w, round(w * i.height / i.width)), Image.LANCZOS), out, n, 86); print(n, i.size)
p = next(os.path.join(r, f) for r, _, fs in os.walk(os.path.join(tex, "Paper001")) for f in fs if re.search("color|diff", f, re.I)); i = np.asarray(Image.open(p).convert("RGB").resize((700, 700), Image.LANCZOS), float); i = i / i.mean((0, 1)) * (243, 229, 203); save(Image.fromarray(i.clip(0, 255).astype("uint8")), out, "paper", 70)
f = os.path.join(out, "..", "luma-dinner.js"); s = open(f, encoding="utf-8", newline="").read(); s = re.sub(r"/\*scenes\*/.*?/\*end\*/", lambda m: "/*scenes*/" + json.dumps(S, separators=(",", ":")) + "/*end*/", s, flags=re.S); open(f, "w", encoding="utf-8", newline="").write(s); sizes(out)
