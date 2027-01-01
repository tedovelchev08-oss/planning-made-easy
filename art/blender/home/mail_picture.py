"""The picture at the top of every email: the logo, the envelope (letter.py), our two gold rings on it (ring_loader.py) with their shadow,
and the letter running out at the bottom in exactly the colour the email goes on with. The letter is 82% of the picture's width.
python mail_picture.py <letter png> <rings png> <logo png> <out jpg>"""
import sys
import numpy as np
from PIL import Image, ImageChops, ImageFilter

PAGE, CARD, LETTER = (239, 230, 214), (252, 244, 230), .82   # api/_lib/emails.ts uses the same three
env, rings, logo = (Image.open(f).convert("RGBA") for f in sys.argv[1:4])
W, HEAD = 1200, 152                                           # twice the 600 it is shown at; HEAD is the room for the logo

# the picture is cut so that the letter takes up LETTER of it
row = np.asarray(env)[-60, :, :3].astype(int); solid = np.where((np.abs(row - row[env.width // 2]).sum(1) < 24) & (np.asarray(env)[-60, :, 3] > 250))[0]
lo, hi = solid[0], solid[-1] + 1; side = (hi - lo) / LETTER * (1 - LETTER) / 2
env = env.crop((round(lo - side), 0, round(hi + side), env.height)); env = env.resize((W, round(env.height * W / env.width)), Image.LANCZOS)
H = env.height + HEAD - 30; P = Image.new("RGBA", (W, H), PAGE)

# the shadows on the page fade out before the picture's edge, so it has no edge
a = np.asarray(env).astype(float).copy(); h = env.height; x = np.arange(W)[None, :]; y = np.arange(h)[:, None]
fade = np.clip(np.minimum(x, W - 1 - x) / 26, 0, 1) * np.clip(y / 40, 0, 1); a[..., 3] = np.where(a[..., 3] > 250, a[..., 3], a[..., 3] * fade); a[:np.argmax(a[:, W // 2, 3] > 250), :, 3] = 0   # nothing above the envelope itself
P.alpha_composite(Image.fromarray(a.astype("uint8")), (0, HEAD - 30))

# the rings lie on the paper: a tight dark shadow where they touch and a softer one thrown the way the sun throws the others
r = rings.crop(rings.getbbox()); r = r.resize((236, round(r.height * 236 / r.width)), Image.LANCZOS); at = ((W - r.width) // 2, HEAD + 98)
for blur, dx, dy, k in ((2, 3, 4, .42), (7, 8, 10, .30)):
    s = Image.new("L", P.size, 0); s.paste(r.getchannel("A"), (at[0] + dx, at[1] + dy)); s = s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * k))
    P = Image.composite(Image.new("RGBA", P.size, (96, 74, 48, 255)), P, s)
P.alpha_composite(r, at)
g = logo.resize((430, round(logo.height * 430 / logo.width)), Image.LANCZOS); P.alpha_composite(g, ((W - 430) // 2, 46))

# and the letter's own light evens out into one flat colour
a = np.asarray(P.convert("RGB")).astype(float); y = np.arange(H)[:, None, None]; x = np.arange(W)[None, :, None]
s = np.clip((y - (H - 190)) / 175, 0, 1); s = s * s * (3 - 2 * s); L = W * (1 - LETTER) / 2
a = a * (1 - s) + np.where((x >= L) & (x < W - L), np.array(CARD), np.array(PAGE)) * s
Image.fromarray(a.clip(0, 255).round().astype("uint8")).save(sys.argv[4], quality=86, optimize=True, progressive=True, subsampling=0)
print(W, H, "letter", lo, hi)
