"""The web files for Under the Surface, from undersea.py's renders; a draft (<scene>-test) stands in until the real one is there.
  python pack_undersea.py <renders/undersea> <public/designs/undersea/assets>"""
import os, sys
from PIL import Image
import numpy as np
from packing import save, sizes
src, out = sys.argv[1:3]
def op(n):
    f = next((os.path.join(src, n + e) for e in (".png", "-test.png") if os.path.exists(os.path.join(src, n + e))), None)
    if not f: print("missing", n); return None
    if f.endswith("-test.png"): print("draft", n)
    return Image.open(f)
def tone(i, gain, add=(0, 0, 0), gamma=1):                                               # what swims stands in water, not in a studio: the colour of the light there
    a = np.asarray(i.convert("RGBA")).astype(float); a[..., :3] = np.clip((a[..., :3] / 255) ** gamma * 255 * gain + np.array(add), 0, 255); return Image.fromarray(a.astype("uint8"), "RGBA")
def flat(n, w, q, tint=None):
    i = op(n)
    if i: i = (tone(i, tint) if tint else i).convert("RGB"); save(i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) if i.width > w else i, out, n, q)
for s, w in (("tall", 1080), ("wide", 1760)): flat("over-" + s, w, 82); flat("under-" + s, w, 78); flat("bed-" + s, w, 80, (.78, 1.0, 1.14))
for k in "abc":                                                                          # shut and open share one frame, so nothing jumps when a shell opens
    for e in ("", "-open"):
        i = op("shell-" + k + e)
        if i: i = i.convert("RGBA"); s = i.width / 1000; i = i.crop([round(v * s) for v in (215, 195, 785, 795)]); save(i.resize((480, round(480 * i.height / i.width)), Image.LANCZOS), out, "shell-" + k + e, 84)
for n, w in (("manta", 2160), ("jelly", 1680)):
    i = op(n)
    if i: i = tone(i, (1.0, 1.35, 1.55), (6, 34, 50)) if n == "manta" else i.convert("RGBA"); save(i.resize((w, w * 4 // 6), Image.LANCZOS) if i.width > w else i, out, n, 74)
i = op("fish")
if i: i = tone(i, (1.15, 1.2, 1.2), (44, 62, 66), .7); i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox()); save(i.resize((120, round(120 * i.height / i.width)), Image.LANCZOS), out, "fish", 88)
sizes(out)
