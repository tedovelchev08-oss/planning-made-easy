"""Lays table names and guests' initials over the pictures of rooms.py, as the planner would, and puts the pictures on one sheet.
  python rooms_sheet.py <dir of the pictures>"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "public", "og", "fonts"); font = lambda n, s: ImageFont.truetype(os.path.join(F, n + ".ttf"), s)
WHO = "AB MK JT SL DR EV NP CH IG TO LM RW KS FA YB PD VZ OC HN GE".split()
NAMES = {"lawn": "The lawn", "barn": "The stone barn", "hall": "The manor hall"}


def laid(room, when):
    """the picture with its letters: a small light disc on each chair's cushion, a name on each table"""
    im = Image.open(os.path.join(D, "%s-%s.png" % (room, when))).convert("RGB"); W, H = im.size; k = W / 24; J = json.load(open(os.path.join(D, room + ".json"))); S = 2; top = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(top); at = lambda x, y, z: ((W / 2 + x * k * 36 / (36 - z)) * S, (H / 2 - y * k * 36 / (36 - z)) * S); f = font("jost-400-normal", int(.155 * k * S)); g = font("cormorant-garamond-300-normal", int(.30 * k * S))
    for i, (x, y, n, j) in enumerate(J["seats"]):
        if (i * 7) % 9 == 4 and n != "Sweetheart": continue   # somebody hasn't been seated yet
        px, py = at(x, y, .5); r = .155 * k * S; d.ellipse((px - r, py - r, px + r, py + r), fill=(250, 247, 240, 235)); d.text((px, py), WHO[i * 7 % len(WHO)] if n != "Sweetheart" else "MT"[j], font=f, fill=(44, 36, 28, 255), anchor="mm")
    for x, y, n, c, kind in J["tables"]:
        px, py = at(x, y, .8); w = d.textlength(n, font=g) / 2 + .12 * k * S; h = .20 * k * S; d.rounded_rectangle((px - w, py - h, px + w, py + h), radius=h, fill=(28, 24, 20, 205)); d.text((px, py - h * .06), n, font=g, fill=(250, 244, 232, 255), anchor="mm", stroke_width=1, stroke_fill=(250, 244, 232, 255))
    im.paste(top.resize((W, H), Image.LANCZOS), (0, 0), top.resize((W, H), Image.LANCZOS)); return im


if __name__ == "__main__":
    P = 70; w = 1440; h = 960; sheet = Image.new("RGB", (2 * w + 3 * P, 3 * (h + 110) + P), (247, 244, 238)); d = ImageDraw.Draw(sheet); f = font("cormorant-garamond-300-normal", 62); s = font("jost-400-normal", 30)
    for r, room in enumerate(("lawn", "barn", "hall")):
        for c, when in enumerate(("day", "evening")):
            x, y = P + c * (w + P), 104 + r * (h + 110); full = Image.open(os.path.join(D, "%s-%s.png" % (room, when))).convert("RGB"); sheet.paste(full.resize((w, h), Image.LANCZOS), (x, y)); d.text((x, y - 20), "%d  %s" % (r + 1, NAMES[room]) if not c else "", font=f, fill=(36, 30, 24), anchor="ls"); d.text((x + w, y - 22), when, font=s, fill=(120, 108, 92), anchor="rs")
    sheet.save(os.path.join(D, "three-places.jpg"), quality=90)
    # as it would be on a phone: one corner of the room, close enough to read
    ph = Image.new("RGB", (3 * 1080 + 4 * 50, 1500 + 100), (247, 244, 238))
    for i, (room, when, cx, cy) in enumerate((("lawn", "day", -6.8, 2.2), ("barn", "evening", -7.3, 2.2), ("hall", "day", -7.4, 2.0))): im = laid(room, when); k = im.width / 24; hw, hh = 3.6, 5.0; X, Y = im.width / 2 + cx * k, im.height / 2 - cy * k; ph.paste(im.crop((int(X - hw * k), int(Y - hh * k), int(X + hw * k), int(Y + hh * k))).resize((1080, 1500), Image.LANCZOS), (50 + i * 1130, 50))
    ph.save(os.path.join(D, "close.jpg"), quality=91)
