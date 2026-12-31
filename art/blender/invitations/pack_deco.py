"""The web files for Art Deco, from deco_doors.py's and deco_parts.py's renders.
  python pack_deco.py <renders/deco> <public/designs/art-deco/assets> [og.jpg]
Films are packed only once all their frames are there."""
import sys, os, glob, subprocess
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); FRAMES = 84
at = np.arange(256) / 255; X = (0, .3, .7, 1)
R, G, B = (0, .30, .775, 1), (0, .295, .775, 1), (0, .29, .785, .985)      # the hall a cleaner ivory, the shadows left alone
def grade(m): return m.convert("RGB").point([int(v * 255 + .5) for c in (R, G, B) for v in np.interp(at, X, c)])
curve = "curves=" + ":".join("%s='%s'" % (n, " ".join("%g/%g" % p for p in zip(X, c))) for n, c in zip("rgb", (R, G, B)))
load = lambda n, m="RGB": Image.open(os.path.join(src, "deco-%s.png" % n)).convert(m)
m = np.asarray(load("marble")).astype(float); g = m.mean(-1, keepdims=True); m = g * (1.0, 0.95, 0.87) * 0.9 + (12, 10, 9)      # white veins, not green ones
Image.fromarray(m.clip(0, 255).astype(np.uint8)).save(os.path.join(out, "marble.webp"), quality=64, method=6)
load("rule").save(os.path.join(out, "rule.webp"), quality=90, method=6)
for n, w in (("panel", 760), ("off", 260), ("lit", 260), ("dial", 900), ("hand", 60)):
    i = load(n, "RGBA")
    if n != "hand":                                              # the studio light is cool: back to a yellow brass and a cream enamel
        a = np.asarray(i).astype(float); v = a[..., :3] / 255; v = v ** 0.95 * (1.06, 0.99, 0.85); v = v + (v - v.mean(-1, keepdims=True)) * 0.10
        i = Image.fromarray(np.dstack([(v * 255).clip(0, 255), a[..., 3]]).astype(np.uint8), "RGBA")
    i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(os.path.join(out, n + ".webp"), quality=84, method=6)
load("medal", "RGBA").resize((560, 560), Image.LANCZOS).save(os.path.join(out, "medal.webp"), quality=86, method=6)
for shape, size in (("tall", (1080, 1920)), ("wide", (1920, 1080))):
    f = sorted(glob.glob(os.path.join(src, "deco-%s_frames" % shape, "f*.png")))
    if len(f) < FRAMES: print(shape, "film not ready:", len(f)); continue
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(os.path.dirname(f[0]), "f%04d.png"), "-c:v", "libx264", "-preset", "veryslow",
                    "-vf", "hqdn3d=1.5:1.5:5:5," + curve, "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(out, "doors-%s.mp4" % shape)], check=True)
    for name, i in (("shut", 0), ("hall", -1)):
        grade(Image.open(f[i])).save(os.path.join(out, "%s-%s.webp" % (name, shape)), quality=74, method=6)
    if shape == "wide" and len(sys.argv) > 3:      # the shared link: the shut doors, darkened behind the words
        p = np.asarray(grade(Image.open(f[0])).resize((1200, 675), Image.LANCZOS)).astype(float)[22:652]
        y, x = np.mgrid[0:630, 0:1200]; d = np.hypot((x - 600) / 560, (y - 315) / 300)
        Image.fromarray((p * (0.10 + 0.80 * np.clip((d - .62) / .55, 0, 1) ** 1.2)[..., None] + 6).clip(0, 255).astype(np.uint8)).save(sys.argv[3], quality=84)
for f in sorted(os.listdir(out)): print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
