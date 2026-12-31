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
def palm_springs(): i = op("strip/late-wide.jpg").convert("RGB"); return times(crop(i, 0, i.height - i.width * 630 / 1200, i.width), .62)
def tide(): i = op("tide/shore-wide.jpg").convert("RGB"); w = i.width * .74; return times(crop(i, i.width * .10, i.height - w * 630 / 1200, w), .94)
def shore_dinner():
    i = Image.open(os.path.join(OUT, "../../designs/shore-dinner/assets/end-tall-lit.webp")).convert("RGB"); return times(crop(i, 0, i.height * .168, i.width), .92)
def riviera(): i = op("yacht/open-wide/000.jpg").convert("RGB"); return times(crop(i, i.width * .19, i.height * .28, i.width * .6), .72)
def amalfi():
    p = op("lemons/dish-0.png").convert("RGBA"); a = np.asarray(p, float).copy(); a[..., :3] *= (1.09, 1.07, 1.02); p = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((1920, 1920), Image.LANCZOS)
    l = times(op("lemons/linen.png").convert("RGB").resize((1200, 1200), Image.LANCZOS), (1.16, 1.11, 1.05)).crop((0, 0, 1200, 630)); l.paste(p, (600 - round(.502 * 1920), 315 - round(.498 * 1920)), p); return l
def gate(id):
    """the gate stands lower than on the page, and the sky above it goes on (its own top, turned over), so the names have room"""
    i = Image.open(os.path.join(OUT, "../../designs/%s/assets/end-wide.webp" % id)).convert("RGB").resize((1200, 675), Image.LANCZOS); up = 198; o = Image.new("RGB", (1200, 630)); t = i.crop((0, 0, 1200, 100)); o.paste(t.transpose(Image.FLIP_TOP_BOTTOM), (0, up - 100)); o.paste(t, (0, up - 200)); o.paste(i, (0, up)); return o
def starlight(): return gate("starlight")
def sunrise(): return gate("sunrise")
def paradise(): return gate("paradise")
def passage():
    """among the flowers over the boat's bow, with a quiet place for the names"""
    i = Image.open(os.path.join(OUT, "../../designs/passage/assets/first-wide.webp")).convert("RGB").resize((1200, 675), Image.LANCZOS).crop((0, 45, 1200, 675)); a = np.asarray(i, np.float32); y, x = np.mgrid[0:630, 0:1200]; g = np.exp(-(((x - 600) / 470) ** 4) - ((y - 300) / 235) ** 4)[..., None] * .62; return Image.fromarray((a * (1 - g) + np.array((58, 28, 130)) * g).astype(np.uint8))
def wildflower():
    """the mixed field at noon, more of its sky than its flowers, the sky a little deeper behind the names"""
    o = Image.open(os.path.join(OUT, "../../designs/wildflower/assets/mixed-tall.webp")).convert("RGB"); w = o.width; o = o.crop((0, round(o.height * .5 - w * .3885), w, round(o.height * .5 - w * .3885) + round(w * .525))).resize((1200, 630), Image.LANCZOS); a = np.asarray(o, np.float32); y, x = np.mgrid[0:630, 0:1200]; g = (np.exp(-(((x - 600) / 520) ** 4) - ((y - 240) / 230) ** 4) * .55)[..., None]; return Image.fromarray((a * (1 - g) + np.array((16, 84, 178)) * g).astype(np.uint8))
def rosewater():
    """the lit rose under the stars, let down so that the names have the sky to themselves (its top, mirrored, fills the room above)"""
    o = Image.open(os.path.join(OUT, "../../designs/rosewater/assets/wide-03.webp")).convert("RGB").resize((1200, 675), Image.LANCZOS); i = Image.new("RGB", (1200, 630)); i.paste(o, (0, 196)); i.paste(o.crop((0, 0, 1200, 196)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); return i
def aegean():
    """the chapel and its bell over the sea at noon, the sky deeper behind the names"""
    o = Image.open(os.path.join(OUT, "../../designs/aegean/assets/first-wide.webp")).convert("RGB").resize((1200, 675), Image.LANCZOS); i = Image.new("RGB", (1200, 630)); i.paste(o, (0, 130)); i.paste(o.crop((0, 0, 1200, 130)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); a = np.asarray(i, np.float32); y = np.mgrid[0:630, 0:1200][0]; g = (np.clip((400 - y) / 120, 0, 1) * .62)[..., None]; return Image.fromarray((a * (1 - g) + np.array((4, 66, 176)) * g).astype(np.uint8))
def jackpot():
    """one window of the machine, its bulbs lit, the names on the ivory"""
    return Image.open(os.path.join(R, "jackpot/link.jpg")).convert("RGB").resize((1200, 630), Image.LANCZOS)
for f in (jackpot, aegean, rosewater, wildflower, passage, starlight, sunrise, paradise, palm_shadow, celestial, palm_springs, tide, shore_dinner, riviera, amalfi):
    n = f.__name__.replace("_", "-")
    if not ONLY or n in ONLY: f().save(os.path.join(OUT, n + ".jpg"), quality=88); print(n)
