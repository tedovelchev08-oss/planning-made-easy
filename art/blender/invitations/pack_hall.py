"""Turns mirror_hall.py's frames into Mirror Palace's film and its first and last pictures.
  python art/blender/invitations/pack_hall.py <folder with hall-tall_frames, hall-wide_frames> <public/designs/mirror-palace/assets/hall> [<public/og/bg/mirror-palace.jpg>]"""
import sys, os, subprocess
from PIL import Image, ImageEnhance
import imageio_ffmpeg
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for shape in ("tall", "wide"):
    f = os.path.join(src, "hall-%s_frames" % shape)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "24", "-start_number", "1", "-i", os.path.join(f, "f%04d.png"),
                    "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-crf", "23", "-preset", "slow", "-movflags", "+faststart", os.path.join(out, "hall-%s.mp4" % shape)], check=True)
    for name, k in (("doors", 1), ("hall", 84)):
        Image.open(os.path.join(f, "f%04d.png" % k)).convert("RGB").save(os.path.join(out, "%s-%s.jpg" % (name, shape)), quality=84, progressive=True)
if len(sys.argv) > 3:
    im = Image.open(os.path.join(out, "hall-wide.jpg")); h = round(1280 * 630 / 1200); y = (720 - h) // 2
    ImageEnhance.Brightness(im.crop((0, y, 1280, y + h)).resize((1200, 630), Image.LANCZOS)).enhance(0.5).save(sys.argv[3], quality=84)
for f in sorted(os.listdir(out)):
    print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
