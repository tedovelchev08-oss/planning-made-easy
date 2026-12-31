"""The web files for Riviera, from yacht.py's renders. A draft (<scene>-test) stands in until the real one is there.
  python pack_yacht.py <renders/yacht> <public/designs/riviera/assets>
It also writes the place for the names into luma-trip.js (between the /*tall*/ and /*wide*/ marks)."""
import json, os, re, sys
import numpy as np
from PIL import Image
from packing import film, save, sizes
src, out = sys.argv[1:3]; at = lambda n: os.path.join(src, n); find = lambda n: next((at(n + e) for e in (".jpg", ".png", "-test.jpg", "-test.png") if os.path.exists(at(n + e))), None)
def flat(n, w, q):
    if not find(n): return print("missing", n)
    i = Image.open(find(n)).convert("RGB"); save(i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i, out, n, q)
def cut(n, w, q=82, trim=True):
    f = next((at(n + e) for e in (".png", "-test.png") if os.path.exists(at(n + e))), None)
    if not f: return print("missing", n)
    i = Image.open(f).convert("RGBA"); i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 150 else 0).getbbox()) if trim else i; i = i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i; save(i, out, n, q); print(n, i.size, round(i.width / i.height, 4))
for s, w in (("tall", 1080), ("wide", 1760)): flat("open-" + s, w, 82); flat("end-" + s, w, 80); film(at("open-" + s), 72, os.path.join(out, "open-" + s + ".mp4"), 24, "", 22)
cut("boat", 340); cut("buoy", 900); cut("front", 1200)
for k in "abc": cut("jetty-" + k, 1240, 78, False)
for c in ("tan", "red", "navy", "green"): cut("tag-" + c, 460, 84)
flat("boards", 1000, 66)
if find("boards"):                                                                       # the scan evened out along the boards, so one repeat runs into the next
    a = np.asarray(Image.open(find("boards")).convert("RGB").resize((1000, 1000), Image.LANCZOS), float); b = np.roll(a, 500, 0); k = np.clip((np.abs(np.linspace(-1, 1, 1000)) - .72) / .26, 0, 1)[:, None, None]; save(Image.fromarray((a * (1 - k) + b * k).clip(0, 255).astype(np.uint8)), out, "boards", 66)
if os.path.exists(at("sticker.png")): i = Image.open(at("sticker.png")).convert("RGBA"); save(i.resize((460, 460), Image.LANCZOS), out, "sticker", 84)
js = os.path.join(out, "..", "luma-trip.js"); s = open(js, encoding="utf-8").read()
for k in ("tall", "wide"):
    f = at("open-%s.json" % k)
    if os.path.exists(f): s, n = re.subn(r"/\*%s\*/.*?/\*\*/" % k, lambda m: "/*%s*/%s/**/" % (k, json.dumps(json.load(open(f))["band"], separators=(",", ":"))), s, count=1, flags=re.S); assert n, k
open(js, "w", encoding="utf-8", newline="\n").write(s); sizes(out)
