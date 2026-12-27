"""The web files for Red Thread, from thread.py's renders.
  python pack_thread.py <renders/thread> <public/designs/red-thread/assets> [og.jpg]
Films are packed only once all their frames are there."""
import sys, os, glob, subprocess
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); FRAMES = 84
load = lambda n, m="RGBA": Image.open(os.path.join(src, n + ".png")).convert(m)
c = np.asarray(load("cord")).astype(float); extra = c.shape[1] - 1024; w = np.linspace(0, 1, extra)[None, :, None]      # the last two twists melt into the first
tile = c[:, :1024].copy(); a = tile[..., 3:].copy(); tile[:, :extra] = c[:, :extra] * w + c[:, 1024:] * (1 - w); tile[..., 3:][:, :extra] = np.maximum(a[:, :extra], 0)
Image.fromarray(tile.clip(0, 255).astype(np.uint8)).save(os.path.join(out, "cord.webp"), quality=88, method=6)
load("ring").resize((320, 320), Image.LANCZOS).save(os.path.join(out, "ring.webp"), quality=88, method=6)
load("needle").resize((80, 600), Image.LANCZOS).save(os.path.join(out, "needle.webp"), quality=88, method=6)
l = np.asarray(load("linen", "RGB")).astype(float); l = (l - l.mean((0, 1))) * 0.85 + (246, 239, 225); Image.fromarray(l.clip(0, 255).astype(np.uint8)).resize((900, 900), Image.LANCZOS).save(os.path.join(out, "linen.webp"), quality=62, method=6)
for shape, size in (("tall", "1080:1920"), ("wide", "1920:1080")):
    d = os.path.join(src, "knot-" + shape); f = sorted(glob.glob(os.path.join(d, "f*.png")))
    if len(f) < FRAMES: print(shape, "film not ready:", len(f)); continue
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(d, "f%03d.png"), "-c:v", "libx264", "-preset", "veryslow", "-vf", "hqdn3d=1.5:1.5:6:6,curves=g='0/0 0.24/0.17 0.7/0.70 1/0.985':b='0/0 0.24/0.22 0.7/0.665 1/0.93'", "-crf", "29", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(out, "knot-%s.mp4" % shape)], check=True)
    if shape == "wide":
        m = Image.open(f[-1]).convert("RGB")      # the linen as warm as the page's cream, the cord still crimson, like the films
        at = np.arange(256) / 255; curve = lambda ys: [int(v * 255 + .5) for v in np.interp(at, (0, .24, .7, 1), ys)]
        m = m.point(list(range(256)) + curve((0, .17, .70, .985)) + curve((0, .22, .665, .93)))
        m.resize((1600, 900), Image.LANCZOS).save(os.path.join(out, "knot.webp"), quality=62, method=6)
if len(sys.argv) > 3:      # the shared link's ground: two cords above and below, the middle left free for the names
    from scipy.ndimage import map_coordinates, gaussian_filter
    W, H, T = 1200, 630, 24; y, x = np.mgrid[0:H, 0:W].astype(float); cloth = np.asarray(Image.open(os.path.join(out, "linen.webp")).convert("RGB")).astype(float); pic = np.tile(cloth, (1, 2, 1))[:H, :W]
    pic *= (1.02 - 0.10 * np.hypot((x - W * .4) / W, (y - H * .4) / H))[..., None]; k = 128 / (T * 1.28)
    def cord(f):
        g = f(x[0]); slope = np.gradient(g); run = np.cumsum(np.hypot(1, slope)); c = 1 / np.hypot(1, slope); off = (y - g) * c
        at = [off * k + 63.5, np.broadcast_to(run * k % 1024, off.shape)]; ok = np.abs(off) < T * .64
        return np.stack([map_coordinates(tile[..., n], at, order=1, mode="grid-wrap") * ok for n in range(4)], -1)
    for f in (lambda t: 62 + 34 * np.sin(t / 1200 * 6.28 * 1.5 + .4), lambda t: 62 - 34 * np.sin(t / 1200 * 6.28 * 1.5 + .4), lambda t: 566 + 32 * np.sin(t / 1200 * 6.28 * 1.5 + 2), lambda t: 566 - 32 * np.sin(t / 1200 * 6.28 * 1.5 + 2)):
        c = cord(f); a = c[..., 3:].clip(0, 255) / 255; sh = gaussian_filter(np.roll(a[..., 0], (9, 6), (0, 1)), 6)[..., None]
        pic = pic * (1 - .42 * sh) + np.array((74, 44, 28)) * .42 * sh; pic = pic * (1 - a) + c[..., :3] * a
    Image.fromarray(pic.clip(0, 255).astype(np.uint8)).save(sys.argv[3], quality=84)
for f in sorted(os.listdir(out)): print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
