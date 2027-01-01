"""The picture under an email's last words, from seal.py's renders: soft shadows, and the letter starting in exactly the
colour the email's own ends in (api/_lib/emails.ts). roses: blooms from the gates (gates.py) tucked under the seal.
python foot_picture.py <ribbon|envelope|roses> <folder of the renders> <folder of the roses> <out jpg>"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_fill_holes, label
kind, src, blooms, out = sys.argv[1:5]; PAGE, CARD, LETTER, W = (239, 230, 214), (252, 244, 230), .82, 1200; L = W * (1 - LETTER) / 2
m = Image.open(f"{src}/foot-{'seal' if kind == 'roses' else kind}.png").convert("RGBA"); a = np.asarray(m).astype(float); H = a.shape[0]; y, x = np.mgrid[:H, :W]


def soft(a):
    """what only darkens the page is a shadow: brown, lighter, and gone before the picture's edge"""
    a = a.copy(); s = (a[..., 3] < 252); al = np.asarray(Image.fromarray(a[..., 3].astype("uint8")).filter(ImageFilter.GaussianBlur(5))).astype(float); fade = np.clip(np.minimum(np.minimum(x, W - 1 - x), H - 1 - y) / 24, 0, 1)
    dark = s & (a[..., :3].max(2) < 120); a[dark, :3] = (92, 70, 46); a[dark, 3] = (al * .42 * fade)[dark]; return Image.fromarray(a.clip(0, 255).astype("uint8"))


def shade(P, im, at, k=.30):
    for b, d in ((3, 4), (12, 13)):
        s = Image.new("L", P.size, 0); s.paste(im.getchannel("A"), (at[0] + d, at[1] + d)); s = s.filter(ImageFilter.GaussianBlur(b)).point(lambda v: int(v * k)); P = Image.composite(Image.new("RGBA", P.size, (84, 64, 42, 255)), P, s)
    P.paste(im, at, im); return P


P = Image.new("RGBA", (W, H), PAGE); P.alpha_composite(soft(a)); p = np.asarray(P.convert("RGB")).astype(float)
if kind != "envelope":                                            # the plain letter is the email's own colour all the way down
    flat = (a[..., 3] > 252) & (a[..., :3].min(2) > 205) & (np.ptp(a[..., :3], 2) < 34); flat = np.asarray(Image.fromarray((flat * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))).astype(float)[..., None] / 255; p = p * (1 - flat) + np.array(CARD) * flat
else: p = np.where(((a[..., 3] > 252) & (a[..., :3].min(2) > 228) & (y < 260))[..., None], p * .35 + np.array(CARD) * .65, p)
s = np.clip(1 - y / (90 if kind != "envelope" else 110), 0, 1)[..., None]; s = s * s * (3 - 2 * s); p = p * (1 - s) + np.where(((x >= L) & (x < W - L))[..., None], np.array(CARD), np.array(PAGE)) * s
P = Image.fromarray(p.clip(0, 255).round().astype("uint8")).convert("RGBA")
if kind == "roses":
    red = (a[..., 0] - a[..., 1] > 42) & (a[..., 3] > 250); lab, n = label(red); k = np.argmax(np.bincount(lab.ravel())[1:]) + 1; w = Image.fromarray((binary_fill_holes(lab == k) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)); wax = m.copy(); wax.putalpha(w); box = wax.getbbox(); wax = wax.crop(box); cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    for dx, dy, size, c, f, turn in ((-345, 18, 105, "cream", 9, 40), (350, 8, 105, "blush", 9, 200), (-262, -12, 150, "blush", 13, 110), (262, 24, 155, "cream", 13, 300), (-95, 92, 120, "cream", 11, 20), (98, 96, 115, "blush", 10, 150), (-160, 18, 205, "cream", 18, 250), (160, -4, 205, "blush", 18, 75)):
        r = Image.open(f"{blooms}/rose-{c}-{f:02d}.png").convert("RGBA").rotate(turn, Image.BICUBIC, expand=True); r = r.crop(r.getbbox()); q = size * 1.2 / max(r.size); r = r.resize((round(r.width * q), round(r.height * q)), Image.LANCZOS); P = shade(P, r, (round(cx + dx - r.width / 2), round(cy + dy - r.height / 2)))
    P = shade(P, wax, box[:2], .42)
P.convert("RGB").save(out, quality=86, optimize=True, progressive=True, subsampling=0); print(kind, P.size)
