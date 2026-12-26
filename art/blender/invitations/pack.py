"""Turns cast_gold.py's frames into Liquid Gold's own files.  Run with Blender's Python:
  python art/blender/invitations/pack.py <folder of frames> <public/designs/liquid-gold/assets/cast> [<public/og/bg/liquid-gold.jpg>]"""
import sys, os
from PIL import Image, ImageEnhance
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
frame = lambda n: Image.open(os.path.join(src, n + ".png")).convert("RGBA")


def sheet(name, frames, cols, w, h, q):
    s = Image.new("RGBA", (cols * w, -(-len(frames) // cols) * h))
    for i, f in enumerate(frames):
        s.paste(frame(f).resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
    s.save(os.path.join(out, name + ".webp"), quality=q, method=6, alpha_quality=60)


for c in [*"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "amp"]:
    sheet("l-" + c, ["%s-%02d" % (c, i) for i in range(20)], 5, 440, 500, 56)
sheet("merge", ["merge-%02d" % i for i in range(24)], 6, 640, 404, 74)
for c in "0123456789":                       # each figure cut to its own width, all to one height
    im = frame(c + "-12"); x0, _, x1, _ = im.getchannel("A").point(lambda a: 255 * (a > 20)).getbbox()
    im.crop((max(0, x0 - 8), 26, min(im.width, x1 + 8), im.height - 26)).save(os.path.join(out, "f-%s.webp" % c), quality=82, method=6)
g = Image.new("RGBA", (1200, 630), (5, 4, 3, 255)); g.alpha_composite(frame("spill").resize((1200, 630)))
g.convert("RGB").save(os.path.join(out, "spill.webp"), quality=80, method=6)
if len(sys.argv) > 3:
    ImageEnhance.Brightness(g.convert("RGB")).enhance(0.9).save(sys.argv[3], quality=84)
print(sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out)) // 1024, "KB in all")
