"""The ground of the shared link's picture for the six designs built on kit.js (1200 x 630, public/og/bg/<design>.jpg).

  python link_pictures.py <renders folder> <repo>/public/og/bg [design ...]

The names and the day are drawn over the middle by api/_lib/previewImage.ts, so each one is framed
to leave a calm place there: the lit wall, the open sky, the motel's sign, wet sand, the sea, the plate.
Under the Surface has no picture here: its light is drawn live, so public/og/bg/undersea.jpg is a
1200 x 630 photograph of the page's own first screen without the words.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R, OUT, ONLY = sys.argv[1], sys.argv[2], sys.argv[3:]
def op(p): return Image.open(os.path.join(R, p))
def crop(i, x, y, w): return i.resize((1200, 630), Image.LANCZOS, box=(x, y, x + w, y + w * 630 / 1200))
def times(i, k): return Image.fromarray((np.asarray(i.convert("RGB"), float) * k).clip(0, 255).astype(np.uint8))
def palm_shadow(): return times(crop(op("palmsun/wall-wide.jpg").convert("RGB"), 680, 262, 546), 1.12)
def celestial():
    rng = np.random.default_rng(12); t = np.linspace(0, 1, 630)[:, None, None]; sky = Image.fromarray(np.broadcast_to((1 - t) * (6, 9, 32) + t * (26, 40, 92), (630, 1200, 3)).astype(np.uint8)); d = ImageDraw.Draw(sky)
    for _ in range(330): x, y, b = rng.uniform(0, 1200), rng.uniform(0, 630), rng.pareto(2.6); r = min(2.1, .5 + b * .5); c = int(min(255, 90 + b * 120)); d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, min(255, c + 14)))
    plough = [(210, 34), (280, 50), (330, 72), (388, 92), (396, 140), (484, 134), (498, 78)]                       # the Plough, high in a June evening
    for a, b in list(zip(plough, plough[1:])) + [(plough[6], plough[3])]: d.line((*a, *b), fill=(92, 104, 146), width=1)
    glow = Image.new("RGB", sky.size); g = ImageDraw.Draw(glow)
    for x, y in plough: g.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(190, 200, 255)); d.ellipse((x - 2.6, y - 2.6, x + 2.6, y + 2.6), fill=(255, 250, 235))
    sky = Image.fromarray(np.maximum(np.asarray(sky), np.asarray(glow.filter(ImageFilter.GaussianBlur(5)))))
    dome = crop(op("night/dome-wide.png").convert("RGBA"), 435, 0, 990); sky.paste(dome, (0, 0), dome); return sky
def palm_springs(): return times(crop(op("motel/on-wide.jpg").convert("RGB"), 608, 222, 652), .80)
def tide(): i = op("tide/shore-wide.jpg").convert("RGB"); w = i.width * .74; return times(crop(i, i.width * .10, i.height - w * 630 / 1200, w), .94)
def shore_dinner():
    i = Image.open(os.path.join(OUT, "../../designs/shore-dinner/assets/end-tall-lit.webp")).convert("RGB"); return times(crop(i, 0, i.height * .168, i.width), .92)
def riviera():
    i = op("trip/open-wide/000.jpg").convert("RGB"); k = 1200 / i.width; i = i.resize((1200, round(i.height * k)), Image.LANCZOS); s = Image.new("RGB", (1200, 630)); s.paste(i.resize((1200, 250), Image.LANCZOS, box=(0, 0, 1200, 130)), (0, 0)); s.paste(i.crop((0, 130, 1200, 510)), (0, 250)); return times(s, (.86, .90, .92))
def amalfi():
    p = op("lemons/dish-0.png").convert("RGBA"); a = np.asarray(p, float).copy(); a[..., :3] *= (1.09, 1.07, 1.02); p = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((1920, 1920), Image.LANCZOS)
    l = times(op("lemons/linen.png").convert("RGB").resize((1200, 1200), Image.LANCZOS), (1.16, 1.11, 1.05)).crop((0, 0, 1200, 630)); l.paste(p, (600 - round(.502 * 1920), 315 - round(.498 * 1920)), p); return l
for f in (palm_shadow, celestial, palm_springs, tide, shore_dinner, riviera, amalfi):
    n = f.__name__.replace("_", "-")
    if not ONLY or n in ONLY: f().save(os.path.join(OUT, n + ".jpg"), quality=88); print(n)
