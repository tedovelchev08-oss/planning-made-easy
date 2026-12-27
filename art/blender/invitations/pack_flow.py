"""Turns gold_flow.py's frames into Liquid Gold's opening film, its moving pools, rivers and frame.
  python art/blender/invitations/pack_flow.py <folder with flow-tall_frames ...> <folder with river-0.png, river-1.png, frame-0.png> <public/designs/liquid-gold/assets/flow> [tall|wide]"""
import sys, os, subprocess
from PIL import Image
import imageio_ffmpeg
src, stills, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
for shape in sys.argv[4:] or ("tall", "wide"):
    for name, crf in (("flow", 22), ("idle", 21)):
        f = os.path.join(src, "%s-%s_frames" % (name, shape))
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "24", "-start_number", "1", "-i", os.path.join(f, "f%04d.png"),
                        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-crf", str(crf), "-preset", "slow", "-movflags", "+faststart", os.path.join(out, "%s-%s.mp4" % (name, shape))], check=True)
    Image.open(os.path.join(src, "idle-%s_frames" % shape, "f0001.png")).convert("RGB").save(os.path.join(out, "pools-%s.jpg" % shape), quality=86, progressive=True)
for n in (0, 1):
    im = Image.open(os.path.join(stills, "river-%d.png" % n)).convert("RGBA")
    im.save(os.path.join(out, "river-%d.webp" % n), quality=86, method=6)
im = Image.open(os.path.join(stills, "river-0.png")).convert("RGBA")          # one bead, cut out of the river
k = im.height / 0.86; cx, cy, r = im.width / 2 + 0.18 * k, im.height / 2 + 0.25 * k, 0.034 * k + 3
im.crop([round(v) for v in (cx - r, cy - r, cx + r, cy + r)]).save(os.path.join(out, "bead.webp"), quality=92, method=6)
im = Image.open(os.path.join(stills, "frame-0.png")).convert("RGBA")
im.crop(im.getbbox()).save(os.path.join(out, "frame.webp"), quality=88, method=6)
for f in sorted(os.listdir(out)):
    print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB", Image.open(os.path.join(out, f)).size if not f.endswith("mp4") else "")
