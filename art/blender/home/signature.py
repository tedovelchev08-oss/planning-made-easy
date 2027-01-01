"""The end of every email: the letter signed by hand, going back into its envelope (seal.py envelope, foot_picture.py).
The hand is Pinyon Script (OFL, public/og/fonts), drawn into the picture so that no mail app can change it.
python signature.py <envelope.jpg> <pinyon ttf> <out folder>      writes with-love-<lang>.jpg; the same words are in api/_lib/emails.ts"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
env, font, out = Image.open(sys.argv[1]).convert("RGB"), sys.argv[2], sys.argv[3]; W, UP, K = 1200, 350, 3; CARD, PAGE, L = (252, 244, 230), (239, 230, 214), 108
SAID = {"en": ("With love,", "the Twofold family"), "fr": ("Affectueusement,", "la famille Twofold"), "de": ("Alles Liebe,", "Ihre Twofold-Familie"), "es": ("Con cariño,", "la familia Twofold"), "it": ("Con affetto,", "la famiglia Twofold")}
for lang, (a, b) in SAID.items():
    P = Image.new("RGB", (W, env.height + UP), PAGE); P.paste(CARD, (L, 0, W - L, UP + 2)); P.paste(env, (0, UP)); ink = Image.new("L", (W * K, (UP + 120) * K), 0); d = ImageDraw.Draw(ink)
    for words, size, y in ((a, 92, 104), (b, 138, 264)):
        f = ImageFont.truetype(font, size * K)
        while d.textlength(words, font=f) > 850 * K: size -= 2; f = ImageFont.truetype(font, size * K)
        d.text((W * K / 2, y * K), words, font=f, fill=255, anchor="ms")
    ink = ink.resize((W, UP + 120), Image.LANCZOS); m = np.asarray(ink).astype(float)[..., None] / 255
    # gold that catches the light from the upper left, as the rings do, and a hair of shadow where it is pressed in
    y, x = np.mgrid[:m.shape[0], :W]; t = (.5 + .5 * np.sin((x * .9 + y * 1.6) / 92))[..., None] ** 1.6; gold = np.array((104, 70, 20)) * (1 - t) + np.array((158, 114, 44)) * t
    low = np.asarray(ink.filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255; low = np.roll(low, (2, 1), (0, 1)) * .22
    p = np.asarray(P).astype(float).copy(); h = m.shape[0]; p[:h] = p[:h] * (1 - low) + np.array((90, 66, 38)) * low; p[:h] = p[:h] * (1 - m) + gold * m
    Image.fromarray(p.clip(0, 255).round().astype("uint8")).save(f"{out}/with-love-{lang}.jpg", quality=86, optimize=True, progressive=True, subsampling=0)
