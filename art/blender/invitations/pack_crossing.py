"""The web files for The Crossing, from crossing.py's renders; and the chart itself, drawn here (paper, coasts, soundings).
  python pack_crossing.py <renders/crossing> <public/designs/map/assets> [og.jpg]"""
import glob, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, zoom
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."); lib = os.path.join(root, "..", "blender-library", "textures")
save = lambda i, n, q: i.save(os.path.join(out, n + ".webp"), quality=q, method=6); op = lambda n: Image.open(os.path.join(src, n))
at = np.arange(256) / 255; X = (0, .25, .75, 1); CURVES = ((0, .245, .76, .985), (0, .245, .765, .985), (0, .235, .72, .95))
def grade(m):
    a = m.getchannel("A") if m.mode == "RGBA" else None; g = m.convert("RGB").point([int(v * 255 + .5) for c in CURVES for v in np.interp(at, X, c)])
    if a: g.putalpha(a)
    return g
curve = "curves=" + ":".join("%s='%s'" % (n, " ".join("%g/%g" % p for p in zip(X, c))) for n, c in zip("rgb", CURVES))


def film(d, n, name, crf=25):
    f = sorted(glob.glob(os.path.join(src, d, "*.jpg")))
    if len(f) < n: return print(d, "film not ready:", len(f))
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(src, d, "%03d.jpg"), "-c:v", "libx264", "-preset", "veryslow", "-vf", "hqdn3d=1.5:1.5:5:5," + curve + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", os.path.join(out, name + ".mp4")], check=True)


def scan(asset): d = os.path.join(lib, asset); return Image.open(next(p for p in sorted(glob.glob(d + "/*")) if any(k in p.lower() for k in ("color", "diff", "albedo")) and p.lower().endswith((".jpg", ".png")))).convert("RGB")
def cloud(shape, s, seed): r = gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s, mode="wrap"); return r / r.std()


def paper():
    a = np.asarray(scan("Paper006").convert("L").resize((720, 720), Image.LANCZOS), float); a = a / gaussian_filter(a, 60, mode="wrap"); a = 1 + (a - 1) * 1.3 - .022 * np.clip(cloud(a.shape, 70, 3), -1, 2) - .012 * cloud(a.shape, 14, 5); save(Image.fromarray((np.array([233, 211, 171]) * a[..., None] ** np.array([.8, 1, 1.35])).clip(0, 255).astype(np.uint8)), "paper", 62)
    o = np.asarray(scan("wood_table_worn").resize((900, 900), Image.LANCZOS), float) / 255; save(Image.fromarray(((o / o.mean((0, 1))) ** 1.6 * np.array([52, 29, 16])).clip(0, 255).astype(np.uint8)), "oak", 58)


def coast(name, seed, side, W=900, H=1000):
    """an engraved piece of coast on clear film, drawn as chart_picture() draws the real one"""
    s = 5; h, w = H // s, W // s; yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1); x = xx if side > 0 else 1 - xx; f = .95 * cloud((h, w), 15, seed) + .42 * cloud((h, w), 6, seed + 1) + .12 * cloud((h, w), 2, seed + 2); f = f + 6.5 * (.13 - x) + 1.2 - 9 * np.abs(yy - .5) ** 2; f = zoom(f, s, order=3)[:H, :W]; land = f > 0; Y, XX = np.mgrid[0:H, 0:W].astype(float); fine = zoom(cloud((H // 4, W // 4), 3, seed + 4), 4, order=1)[:H, :W]
    dist, din = edt(~land), edt(land); ink = np.exp(-((dist - 1.6) / 1.3) ** 2) * ~land
    for k, o in enumerate((6, 13, 21, 31, 43)): ink = np.maximum(ink, np.exp(-((dist - o) / .95) ** 2) * (.62 - .09 * k))
    ink = np.maximum(ink, (np.abs((XX * .5 + Y + 2 * fine) % 7 - 3.5) < .8) * np.exp(-din / 24) * land * .55); im = Image.fromarray((255 * ink).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = random.Random(seed); g = ImageFont.truetype(next(p for p in glob.glob(os.path.join(root, "public/og/fonts/*")) if "garamond" in p.lower() and "ital" in p.lower()), 25)
    for _ in range(90):
        px, py = r.uniform(30, W - 30), r.uniform(40, H - 40)
        if dist[int(py), int(px)] > 52: d.text((px, py), str(r.randint(4, 64)), font=g, fill=120, anchor="mm")
    a = np.asarray(im, float) / 255; tint = land * (.20 + .06 * fine.clip(-1, 1)) + ~land * np.exp(-dist / 46) * .10; al = np.maximum(a * .86, tint); inner = 1 - x_full(W, H, side); al *= np.clip(np.minimum(Y, H - Y) / 130, 0, 1) * np.clip((1 - inner) / .3, 0, 1); al = al.clip(0, 1); base = np.where((a * .86 >= tint)[..., None], np.array([46, 28, 16]), np.where(land[..., None], np.array([104, 70, 40]), np.array([70, 104, 98])))
    save(Image.fromarray(np.dstack([base, al * 255]).astype(np.uint8), "RGBA"), name, 60)
def x_full(W, H, side): x = np.tile(np.linspace(0, 1, W), (H, 1)); return x if side < 0 else 1 - x


if __name__ == "__main__":
    paper(); coast("coast-a", 11, 1); coast("coast-b", 28, -1); coast("coast-c", 45, 1)
    for n, s, q in (("compass", 330, 84), ("lens", 480, 84), ("dividers", 440, 84), ("pin", 72, 88)): i = grade(op(n + ".png").convert("RGBA")); save(i.resize((s, round(s * i.height / i.width)), Image.LANCZOS), n, q)
    i = np.asarray(op("needle.png").convert("RGBA").resize((330, 330), Image.LANCZOS), float).copy(); g = i[..., :3].max(2, keepdims=True) * 1.5; top = np.arange(330)[:, None] < 163; i[..., :3] = np.where(top[..., None], g * np.array([1, .16, .12]) + np.array([92, 6, 6]), g * .8 + 10); save(Image.fromarray(i.clip(0, 255).astype(np.uint8), "RGBA"), "needle", 88)
    for s in ("tall", "wide"):
        if os.path.exists(os.path.join(src, "desk-%s.jpg" % s)): save(grade(op("desk-%s.jpg" % s)), "desk-" + s, 78)
        film("desk-" + s, 96, "desk-" + s)
    film("seal", 54, "seal", 23); f = sorted(glob.glob(os.path.join(src, "seal", "*.jpg")))
    if f: save(grade(Image.open(f[0])), "seal-0", 80); save(grade(op("seal.jpg")).resize((1080, 1080), Image.LANCZOS), "seal-1", 80)
    if os.path.exists(os.path.join(src, "seal-bare.jpg")): save(grade(op("seal-bare.jpg")).resize((1080, 1080), Image.LANCZOS), "seal-bare", 80)
    if len(sys.argv) > 3:                                                         # a shared link's picture: the open chart, room for the names between two coasts
        t = Image.open(os.path.join(out, "paper.webp")).convert("RGB"); c = Image.new("RGB", (1200, 630)); [c.paste(t, (x, y)) for x in (0, 720) for y in (0, 720)]
        for n, x, y in (("coast-a", -190, -60), ("coast-b", 640, -40)): k = Image.open(os.path.join(out, n + ".webp")).resize((740, 822), Image.LANCZOS); c.paste(k, (x, y), k)
        yy, xx = np.mgrid[0:630, 0:1200]; e = np.minimum.reduce([xx, 1199 - xx, yy, 629 - yy]); a = np.asarray(c, float) * (1 - .34 * np.exp(-e / 46))[..., None]; a[(np.abs(e - 20) < 1.5) | (np.abs(e - 28) < 1)] *= .4; Image.fromarray(a.astype(np.uint8)).save(sys.argv[3], quality=84)
    for f in sorted(os.listdir(out)): print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
