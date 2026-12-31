"""The web files for The Picture House, from cinema_grand.py's and cinema_parts.py's renders.
  python pack_cinema.py <renders/cinema> <public/designs/cinema/assets> [og.jpg]"""
import sys, os, glob, subprocess
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
at = np.arange(256) / 255; X = (0, .25, .82, 1); CURVES = ((0, .27, .985, 1), (0, .235, .945, 1), (0, .235, .855, .95))      # a warm lamp in the projector
def grade(m):
    a = m.getchannel("A") if m.mode == "RGBA" else None
    g = m.convert("RGB").point([int(v * 255 + .5) for c in CURVES for v in np.interp(at, X, c)])
    if a: g.putalpha(a)
    return g
curve = "curves=" + ":".join("%s='%s'" % (n, " ".join("%g/%g" % p for p in zip(X, c))) for n, c in zip("rgb", CURVES))
save = lambda i, n, q: i.save(os.path.join(out, n + ".webp"), quality=q, method=6)
hall = os.path.join(os.path.dirname(src.rstrip("/\\")), "grand")                      # the theatre, from cinema_grand.py: its film and its sharp closing frame, already warm
for shape, crf in (("tall", 25), ("wide", 26)):
    f = sorted(glob.glob(os.path.join(hall, shape + "-film", "*.jpg"))); end = os.path.join(hall, shape + "-100.jpg")
    if os.path.exists(end):
        last = Image.open(end).convert("RGB"); save(last, "theatre-" + shape, 84)
        if shape == "wide" and len(sys.argv) > 3: last.crop((230, 118, 1690, 884)).resize((1200, 630), Image.LANCZOS).save(sys.argv[3], quality=86)      # the shared link: the screen in its frame
    if len(f) < 144: print(shape, "film not ready:", len(f)); continue
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(os.path.dirname(f[0]), "%03d.jpg"), "-c:v", "libx264", "-preset", "veryslow",
                    "-vf", "hqdn3d=1.2:1.2:4:4,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", os.path.join(out, "theatre-%s.mp4" % shape)], check=True)
    save(Image.open(f[0]).convert("RGB"), "first-" + shape, 74)
part = lambda n: Image.open(os.path.join(src, "part-%s.png" % n))
for n, w, q in (("bulbs", 192, 84), ("bulbsoff", 192, 80), ("slot", 760, 84), ("ticket", 640, 78), ("case", 540, 84), ("film", 92, 84), ("drape", 900, 66)):
    i = part(n); i = grade(i.convert("RGBA" if i.mode == "RGBA" else "RGB")); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); save(i, n, q)
    if n == "film": save(i.rotate(90, expand=True), "film-across", q)
b = np.asarray(part("board").convert("RGB").resize((240, 240), Image.LANCZOS)).astype(float); save(Image.fromarray((b * (3.2, 2.9, 2.7) + 8).clip(0, 255).astype(np.uint8)), "board", 60)
lib = os.path.join(os.path.dirname(os.path.dirname(src.rstrip("/\\"))), "blender-library", "textures")      # the lobby's plaster and the poster's paper, both CC0
for n, folder, w, tint, amount in (("wall", "white_plaster_02", 700, (240, 208, 178), 0.32), ("paper", "Paper001", 512, (247, 233, 205), 2.2)):
    p = next(x for x in sorted(glob.glob(os.path.join(lib, folder, "*"))) if any(k in os.path.basename(x).lower() for k in ("color", "diff")) and x.lower().endswith((".jpg", ".png")))
    a = np.asarray(Image.open(p).convert("L").resize((w, w), Image.LANCZOS)).astype(float); a = 1 + (a / a.mean() - 1) * amount
    save(Image.fromarray((a[..., None] * tint).clip(0, 255).astype(np.uint8)), n, 60)
for f in sorted(os.listdir(out)):
    if os.path.isfile(os.path.join(out, f)): print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
