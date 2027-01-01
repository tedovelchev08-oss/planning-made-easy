"""The château's opening film: the golden gates swing open, low over the long water, the fountains leap up one pair after another, and out of the last
one's spray comes the front door, on the very picture chateau_walk.py begins with. Every one of its 60 pictures a second is a render.
  blender -b --python-use-system-env -P chateau_opening.py -- royal <out dir, next to renders/gates> [test] [p<width>] [s<samples>] [every<n>] [from<n>] [to<n>] [frame ...]
  blender ... -P chateau_walk.py -- porch-tall <renders/chateau> arrive p1296 s20      the part after the spray; then chateau_walk.py join tall <renders/chateau> arrive p1296
  python chateau_opening.py join <out dir> <the walk's joined arrive folder> [test] [p<width>] [every<n>] [names]   grade both, lay the spray over the change: film[...]/NNNN.jpg"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FPS = 60; CUT = 9.0; N = round(CUT * FPS)
smooth = lambda t: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(max(0.0, min(1.0, t)))
def along(K, t): return K[0][1] if t <= K[0][0] else next((a[1] + (b[1] - a[1]) * smooth((t - a[0]) / (b[0] - a[0])) for a, b in zip(K, K[1:]) if t < b[0]), K[-1][1])
# how fast we go (any unit: the way is stretched to fit), how far up we look (degrees), how high we are, how far the gates stand open (degrees)
SPEED = [(0, 0), (1.2, 1), (4.3, 10), (7.4, 10), (CUT, 8)]; FROM, TO = -12.0, 56.6
PITCH = [(.6, 20.3), (4.6, 9.5), (7.0, 9.5), (CUT, 14)]; HIGH = [(1.0, 1.45), (4.4, 1.02), (7.2, 1.02), (CUT, 1.5)]; SWING = [(.15, 0), (3.1, 88)]
_t = np.linspace(0, CUT, 8001); _v = np.array([along(SPEED, t) for t in _t]); _c = np.r_[0, np.cumsum((_v[1:] + _v[:-1]) / 2)]; _c = FROM + (TO - FROM) * _c / _c[-1]
def place(t): return float(np.interp(t, _t, _c))
def when(y): return float(np.interp(y, _c, _t))


class Water:
    """every drop of every fountain, each on its own throw: up, over, down, and up again. A fountain starts when it is told to, and grows out of its nozzle"""
    def __init__(self, F, mat, bpy, drops):
        q = np.random.default_rng(11); A = []
        for x, y, z, h, n, r, on in F:
            T = 2 * math.sqrt(2 * h / 9.81); n = int(n * 7); a = q.uniform(0, 2 * math.pi, n); A.append(np.stack([np.full(n, x), np.full(n, y), np.full(n, z), np.full(n, h), np.full(n, T), np.full(n, on) + q.uniform(0, T, n), a, q.uniform(.4, 1, n) * .42 * r, q.normal(0, 1, n) * r, q.normal(0, 1, n) * r, q.uniform(.004, .013, n) * r ** .6], 1))
        self.D = np.concatenate(A); self.o = np.array(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))); self.e = drops([((0, 0, -5), .01)] * len(self.D), mat)
    def at(self, t, eye):
        """a drop is drawn out along its way, as a camera sees it, and never grows big before the eye"""
        x, y, z, h, T, on, a, w, jx, jy, R = self.D.T; age = t - on; p = np.where(age < 0, 0, np.mod(age, T) / T); f = np.clip(2 * p - 1, 0, 1) ** .7; s = .018 + .05 * np.minimum(1, 2 * p); P = np.stack([x + jx * s + w * f * np.cos(a), y + jy * s + w * f * np.sin(a), z + h * 4 * p * (1 - p)], 1); R = np.where(age < 0, 0, np.minimum(R * (1 - .30 * f), .0016 * np.linalg.norm(P - np.array(eye), axis=1)))
        S = np.stack([R, R, np.where(age < 0, 0, R * 1.3 + np.abs(4 * h * (1 - 2 * p) / T) * .007)], 1); V = (P[:, None] + self.o[None] * S[:, None]).reshape(-1); me = self.e.data; me.vertices.foreach_set("co", V.astype(np.float32)); me.update(); self.e.update_tag()


def pale(me):
    """the bowls' marble with a little light of its own, or the lake dyes them blue"""
    for i, m in enumerate(me.materials):
        if "gild" in m.name.lower(): m = m.copy(); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .56, .18, 1); b.inputs["Emission Strength"].default_value = .42; [m.node_tree.links.remove(l) for n_ in ("Metallic", "Base Color") for l in list(b.inputs[n_].links)]; b.inputs["Metallic"].default_value = .25; b.inputs["Base Color"].default_value = (.80, .48, .13, 1); me.materials[i] = m   # a gold rim over a blue lake turns green
        if "marble" in m.name.lower(): m = m.copy(); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .94, .86, 1); b.inputs["Emission Strength"].default_value = .28; me.materials[i] = m
    return me


def film():
    import chateau_gates as G; bpy, mathutils = G.bpy, G.mathutils; import time
    A = G.ARGS[2:]; num = lambda c, d: next((int(a[len(c):]) for a in A if a.startswith(c) and a[len(c):].isdigit()), d); TEST = G.TEST; P = num("p", 540 if TEST else 1296); S = num("s", 12 if TEST else 20); every = num("every", 1); only = [int(a) for a in A if a.isdigit()]
    out = os.path.join(G.OUT, "gate-p%d" % P + ("-test" if TEST else "")); os.makedirs(out, exist_ok=True); name = lambda i: os.path.join(out, "%04d.png" % i); jobs = [i for i in (only or range(num("from", 0), num("to", N), every)) if only or not os.path.exists(name(i))]
    if not jobs: return print("nothing left")
    G.reset(P, P * 16 // 9, S); sc = bpy.context.scene; c = sc.cycles; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transparent_max_bounces = 24; c.adaptive_threshold = .045; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    M = G.Mats(); G._P["S"] = G.scrolls(M); R = G._P["R"] = G.Riches(M, G.LACE); F = []; pour = G.drops
    bowl = []; basin = G.basin; G.basin = lambda M: bowl.append(pale(basin(M))) or bowl[0]; G.plume = lambda x, y, z, h, n, q, X, r=1.0: F.append((x, y, z, h, n, r)); G.drops = lambda X, m: None
    cam = G.royal(M, R); G.shown(); cam.data.clip_end = 9000
    wb = bpy.data.materials["lake"].node_tree.nodes["Principled BSDF"]; wb.inputs["Base Color"].default_value = (.002, .03, .045, 1); wb.inputs["Emission Color"].default_value = (.006, .24, .33, 1); wb.inputs["Emission Strength"].default_value = .75   # lit from within, so no shadow lies on it like paint
    bpy.data.materials["mortar"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.46, .39, .30, 1)
    gb = M.gold.node_tree.nodes["Principled BSDF"]; gb.inputs["Emission Color"].default_value = (1, .56, .18, 1); gb.inputs["Emission Strength"].default_value = .10
    b = bowl[0]
    for s in (-1, 1): G.again(b, (s * 2.3, 48, .1), (0, 0, 0), 1.6); F.append((s * 2.3, 48, 1.54, 5.6, 2200, 1.6))
    water = Water([(*f, when(f[1] - (34 if f[3] > 7 else 25))) for f in F], bpy.data.materials["spray"], bpy, pour); maps = [n for m in ("lake",) for n in bpy.data.materials[m].node_tree.nodes if n.type == "MAPPING"]
    sc.render.fps = FPS; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; cam.rotation_mode = "XYZ"
    for i in range(-1, N + 2):
        t = i / FPS; cam.location = (0, place(t) if i <= N else place(CUT) + (place(CUT) - place(CUT - 1 / FPS)) * (i - N), along(HIGH, t)); cam.rotation_euler = (math.radians(90 + along(PITCH, t)), 0, 0); cam.keyframe_insert("location", frame=i); cam.keyframe_insert("rotation_euler", frame=i)
        for o, s in G.LEAVES: o.rotation_euler = (0, 0, s * math.radians(along(SWING, t))); o.keyframe_insert("rotation_euler", frame=i)
    for i in jobs:
        t0 = time.time(); sc.frame_set(i); water.at(i / FPS, cam.location)
        for n in maps: n.inputs["Location"].default_value = (.10 * i / FPS, .22 * i / FPS, 0)
        tmp = name(i)[:-4] + ".part.png"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, name(i)); print("FRAME %d %.1f s" % (i, time.time() - t0), flush=True)


# ---------------------------------------------------------------- the spray, the grade
def cloud(n, seed):
    """soft lumps of mist, 0 to 1"""
    from PIL import Image
    q = np.random.default_rng(seed); a = np.zeros((n, n), np.float32)
    for k, w in ((4, 1), (8, .55), (16, .3), (36, .16)): a += w * np.asarray(Image.fromarray(q.random((k, k)).astype(np.float32)).resize((n, n), Image.BICUBIC))
    return (a - a.min()) / (a.max() - a.min())
def spray(im, t, C):
    """t: seconds from the change. Lumps of bright mist fly outwards past the eye, close up, then tear open"""
    from PIL import Image
    m = smooth((t + .50) / .48) if t < 0 else 1 - smooth(t / .95)
    if m <= 0: return im
    W, H = im.size; a = np.asarray(im, np.float32) / 255; L = np.zeros((H, W), np.float32)
    for c, v, w in zip(C, (1.1, 1.9), (.6, .4)):
        z = math.exp(v * (t + .75)) * .9; n = c.size[0]; r = n * .42 / z; k = r * W / H; L += w * np.asarray(c.transform((W, H), Image.EXTENT, (n / 2 - k, n / 2 - r, n / 2 + k, n / 2 + r), Image.BICUBIC), np.float32)
    y, x = np.mgrid[0:H, 0:W]; d = np.hypot((x - W / 2) / W, (y - H * .55) / W); L = L + .22 * (np.clip(1 - d / .9, 0, 1) - .5)   # thickest where the jet stands
    g = np.clip((m * 1.75 - (1 - L)) / .75, 0, 1); g = (g * g * (3 - 2 * g))[..., None]; g = np.maximum(g, max(0.0, (m - .9) / .1)); k = np.clip((L - .25) / .45, 0, 1)[..., None]; white = np.array((.80, .89, .97)) * (1 - k) + k; a = a * (1 - g) + white * g
    from PIL import ImageDraw, ImageFilter
    q = np.random.default_rng(5); far_, near = [Image.new("L", im.size) for _ in "ab"]; da, db = ImageDraw.Draw(far_), ImageDraw.Draw(near); n = 900   # drops that fly past the eye: small and crisp far off, big and out of focus close by
    for ang, rho, z0, s, k in zip(q.uniform(0, 6.283, n), q.uniform(.03, .6, n), q.uniform(0, 1, n), q.uniform(.0005, .0017, n), q.uniform(.35, 1, n)):
        z = (z0 - (t + .6) * 1.25) % 1 + .07; r = rho / z * W * .5; x, y = W / 2 + r * math.cos(ang), H * .55 + r * math.sin(ang); w = s / z * W; e = w * .55 * k
        if r > H: continue
        close = z < .24; d = db if close else da; c_, s_ = math.cos(ang) * e, math.sin(ang) * e; v = int((150 if close else 225) * k * min(1, (1.07 - z) * 3))
        for j in (-1, 0, 1): d.ellipse([x + j * c_ - w, y + j * s_ - w, x + j * c_ + w, y + j * s_ + w], v)
    f = lambda l, r: np.asarray(l.filter(ImageFilter.GaussianBlur(W * r)), np.float32) / 255
    b = (np.maximum(f(far_, .0012), f(near, .0050)) * min(1, m * 1.5))[..., None]; return Image.fromarray((np.clip(a * (1 - b) + b, 0, 1) * 255 + .5).astype(np.uint8))


def join():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    A = sys.argv[2:]; out, arr = A[:2]; TEST = "test" in A; num = lambda c, d: next((int(a[len(c):]) for a in A if a.startswith(c) and a[len(c):].isdigit()), d); P = num("p", 540 if TEST else 1296); every = num("every", 1); lane = next((tuple(map(int, a[4:].split("/"))) for a in A if a.startswith("lane")), (0, 1)); src = os.path.join(out, "gate-p%d" % P + ("-test" if TEST else "")); to = src.replace("gate-p", "film-p") + ("-names" if "names" in A else ""); os.makedirs(to, exist_ok=True); size = (P, P * 16 // 9); C = [Image.fromarray(cloud(1400, s)) for s in (3, 8)]; lack = []
    fonts = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../public/og/fonts"); W, H = size; f = ImageFont.truetype(os.path.join(fonts, "pinyon-script-400-normal.ttf"), int(W * .135)); g = ImageFont.truetype(os.path.join(fonts, next(n for n in os.listdir(fonts) if n.startswith("cormorant-garamond-300"))), int(W * .036)); lay = Image.new("L", size); d = ImageDraw.Draw(lay); d.text((W / 2, H * .095), "Ana & Boris", 255, f, "mm"); d.text((W / 2, H * .095 + W * .115), "J U N E   1 2 ,   2 0 2 7", 235, g, "mm"); sh = lay.filter(ImageFilter.GaussianBlur(W * .012))
    def grade(im):
        """as chateau_gates.py grades its still: rich(1.16, 1.12), a little bloom"""
        a = np.asarray(im.convert("RGB"), np.float32) / 255; m = a.mean(-1, keepdims=True); a = np.clip(m + (a - m) * 1.16, 0, 1); a = np.clip(a + (a * a * (3 - 2 * a) - a) * .288, 0, 1); b = np.clip((a - .84) / .16, 0, 1) * a; s = np.zeros_like(a); i8 = Image.fromarray((b * 255).astype(np.uint8))
        for k, w in ((1, .5), (3, .3), (9, .2)): s += w * np.asarray(i8.filter(ImageFilter.GaussianBlur(W * .010 * k)), np.float32) / 255 * (1 + k * .35)
        return Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(s * .30, 0, 1)), 0, 1) * 255).astype(np.uint8))
    last = len(os.listdir(arr)) if every == 1 else 151
    for i in range(0, N + last, every):
        if (i // every) % lane[1] != lane[0]: continue
        p = os.path.join(src, "%04d.png" % i) if i < N else os.path.join(arr, "%04d.jpg" % (i - N)); fo = os.path.join(to, "%04d.jpg" % (i // every))
        if not os.path.exists(p): lack.append(i); continue
        im = Image.open(p); im = (grade(im) if i < N else im.convert("RGB")).resize(size, Image.LANCZOS); im = spray(im, i / FPS - CUT, C); t = i / FPS; k = smooth((t - when(-2.5)) / .9) * (1 - smooth((t - when(36)) / .5))
        if "names" in A and k > 0: im.paste((10, 30, 70), (0, 0), sh.point(lambda v: int(v * .45 * k))); im.paste((255, 252, 244), (0, 0), lay.point(lambda v: int(v * k)))
        im.save(fo, quality=95)
    print("lane", lane, "missing", lack[:20])


if __name__ == "__main__": join() if sys.argv[1:2] == ["join"] else film()
