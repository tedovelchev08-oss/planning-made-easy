"""The web files for All In, from all_in.py's renders.
  python pack_allin.py <renders/allin> <public/designs/all-in/assets> [og.jpg]"""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
at = np.arange(256) / 255; X = (0, .25, .75, 1); CURVES = ((0, .27, .86, 1), (0, .255, .84, 1), (0, .245, .81, .98))
def grade(m):
    a = m.getchannel("A") if m.mode == "RGBA" else None; g = m.convert("RGB").point([int(v * 255 + .5) for c in CURVES for v in np.interp(at, X, c)])
    if a: g.putalpha(a)
    return g
curve = "curves=" + ":".join("%s='%s'" % (n, " ".join("%g/%g" % p for p in zip(X, c))) for n, c in zip("rgb", CURVES))
save = lambda i, n, q: i.save(os.path.join(out, n + ".webp"), quality=q, method=6); op = lambda n: Image.open(os.path.join(src, n))
for shape in ("tall", "wide"):
    save(grade(op("deal-%s.jpg" % shape)), "table-" + shape, 76); f = sorted(glob.glob(os.path.join(src, "deal-" + shape, "*.jpg")))
    if len(f) < 84: print(shape, "film not ready:", len(f)); continue
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(os.path.dirname(f[0]), "%03d.jpg"), "-c:v", "libx264", "-preset", "veryslow", "-vf", "hqdn3d=1.5:1.5:5:5," + curve + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                    "-crf", "24", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", os.path.join(out, "deal-%s.mp4" % shape)], check=True)
    if shape == "wide" and len(sys.argv) > 3:                                    # a shared link: the lights above, the cards just looking in under the words
        g = grade(op("deal-wide.jpg")).resize((1200, 675), Image.LANCZOS); o = Image.new("RGB", (1200, 630)); o.paste(g.crop((0, 0, 1200, 190)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); o.paste(g, (0, 190))
        dim = np.interp(np.arange(630), (0, 300, 470, 520), (.42, .5, .6, 1))[:, None, None]; Image.fromarray((np.asarray(o, float) * dim).astype(np.uint8)).save(sys.argv[3], quality=84)
save(grade(op("bet.png").convert("RGB")), "bet", 74); save(op("back.png").convert("RGBA").resize((520, 726), Image.LANCZOS), "back", 74); save(op("button.png").convert("RGBA").resize((180, 180), Image.LANCZOS), "button", 86)
chips = [grade(op("chips-%s.png" % k).convert("RGBA")) for k in ("oxblood", "black", "green", "ivory")]; bb = [i.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox() for i in chips]; b = (min(q[0] for q in bb), min(q[1] for q in bb), max(q[2] for q in bb), max(q[3] for q in bb)); print("chip box", b, "of", chips[0].size)
for k, i in zip(("oxblood", "black", "green", "ivory"), chips): save(i.crop(b), "chip-" + k, 86)
a = np.asarray(op("felt.png").convert("RGB"), float); a = a / gaussian_filter(a, (90, 90, 0), mode="wrap") * a.mean((0, 1)); m = np.linspace(0, 1, 90)
for ax in (0, 1):                                                            # its edges melted into each other, so the cloth has no seam
    a = np.moveaxis(a, ax, 0); k = a[:-90].copy(); w = m[:, None, None]; k[:90] = k[:90] * w + a[-90:] * (1 - w); a = np.moveaxis(k, 0, ax)
g = a.mean((0, 1)); a = (a / g - 1) * 1.5 + 1; save(Image.fromarray((a * (15, 62, 40)).clip(0, 255).astype(np.uint8)), "felt", 58)
r = op("rail.png").convert("RGB"); w = r.width // 2; L = np.asarray(r, float); m = np.linspace(0, 1, 120)[None, :, None]; T = L[:, :-120].copy(); T[:, :120] = T[:, :120] * m + L[:, -120:] * (1 - m); r = Image.fromarray(T.astype(np.uint8)); r = r.resize((round(r.width * 138 / r.height), 138), Image.LANCZOS); save(r, "rail", 78)
lib = os.path.join(os.path.dirname(os.path.dirname(src.rstrip("/\\"))), "blender-library", "textures", "Paper001"); p = next(x for x in sorted(glob.glob(lib + "/*")) if "color" in x.lower() and x.lower().endswith((".jpg", ".png")))
a = np.asarray(Image.open(p).convert("L").resize((512, 512), Image.LANCZOS), float); a = 1 + (a / a.mean() - 1) * 1.6; save(Image.fromarray((a[..., None] * (246, 238, 220)).clip(0, 255).astype(np.uint8)), "card", 58)
for f in sorted(os.listdir(out)): print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
