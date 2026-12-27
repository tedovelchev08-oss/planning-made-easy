"""LIQUID GOLD, for the invitation of that name: letters and figures as puddles of real molten gold,
and the spill behind them. Rendered from above on nothing, so the page's own black shows round them.

  letters  A-Z and &: a strip of 20 frames each. 0-8 the gold wells up out of the dark, stem first,
           then the hairlines; 9-19 it lies still and the studio turns round it, so the light slides over it.
  figures  0-9, one frame each, for the date
  merge    two pools of gold flowing into one, 24 frames ("Two become one")
  spill    gold run in from the edges, dark in the middle: the shared link's picture

Run:  blender -b --python-use-system-env -P art/blender/invitations/cast_gold.py -- <letters|figures|merge|spill> <out> [which characters | test]
Then pack.py turns the frames into the design's own small files."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "concepts"), os.path.join(HERE, "..", "materials")]
from common import *  # noqa: E402,F403
from liquids import liquid_gold, studio  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter  # noqa: E402

RISE, TURN = 9, 11


def drop(q, px, flat, coarse=3):
    """the shape a liquid really takes over a puddle: round over a stream or a bead, level in the middle of a pool.
    q: distance to the edge in units, negative outside. Solves the membrane u'' - u / flat^2 = -c on a coarser grid;
    height is sqrt(u). (Heights read straight off the distance come to a ridge in the middle, and a drip ends in a cone.)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    H, W = q.shape; qc = q[::coarse, ::coarse]; m = qc > 0; n = int(m.sum()); s = px / coarse; c = 0.77
    if not n:
        return np.zeros_like(q)
    ids = np.full(qc.shape, -1); ids[m] = np.arange(n); I, J = np.nonzero(m); rows, cols, vals = [], [], []; diag = np.full(n, 1 / flat ** 2)
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a, b = I + di, J + dj; ok = (a >= 0) & (a < qc.shape[0]) & (b >= 0) & (b < qc.shape[1])
        k = np.full(n, -2); k[ok] = ids[a[ok], b[ok]]                     # -2: past the picture, where the gold just goes on
        inside = k >= 0; edge = k == -1
        rows.append(np.nonzero(inside)[0]); cols.append(k[inside]); vals.append(np.full(inside.sum(), -s * s)); diag[inside] += s * s
        qn = np.zeros(n); qn[edge] = -qc[a[edge], b[edge]]; qi = qc[m]
        f = np.clip(qi[edge] / np.maximum(qi[edge] + qn[edge], 1e-6), 0.25, 1); diag[edge] += s * s / f      # the edge lies between two cells
    rows.append(np.arange(n)); cols.append(np.arange(n)); vals.append(diag)
    u = np.zeros(qc.shape); u[m] = np.maximum(spsolve(coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsc(), np.full(n, c)), 0)
    # close to the edge u grows with the distance: carry that slope up to the fine grid, so the edge keeps the fine grid's sharpness
    w = (qc > 0.6 / s).astype(float); r = gaussian_filter(np.where(w > 0, u / np.maximum(qc, 1e-6), 0), 1.8) / np.maximum(gaussian_filter(w, 1.8), 1e-3)
    from scipy.ndimage import map_coordinates
    at = np.mgrid[0:H, 0:W] / coarse; up = lambda z: map_coordinates(z, at, order=3, mode="nearest")
    t = smoothstep(2.0, 5.0, q * s); fine = np.maximum(up(r) * q * (1 - t) + up(u) * t, 0)
    return gaussian_filter(np.sqrt(fine), 2.4).astype(np.float32)      # upright at the very edge, more than a grid can follow


def soft_studio(size=160):
    """the studio out of focus: its window bars, tiny in a drop, look like broken pixels"""
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_ENVIRONMENT":
            n.image.scale(size, size // 2); n.interpolation = "Cubic"


def dome(mask, px, radius, soft, ripple=0.0, seed=0, over=3, wave=0.060):
    """the height of a liquid held in `mask` by its own surface tension: steep at the edge, nearly flat in the
    middle, with a slow ripple there (dead flat, gold mirrors one patch of ceiling and turns brown).
    The mask comes `over` times too big: distances measured on it have no stairs in them, and stairs show as
    a sawtooth in the highlight"""
    H, W = (n // over for n in mask.shape); mask = mask[:H * over, :W * over]
    d = gaussian_filter((edt(mask) - edt(~mask)).astype(np.float32), over * 0.8)
    d = d.reshape(H, over, W, over).mean((1, 3)) / (over * px)
    q = np.clip(d, 0, radius)
    h = np.sqrt(np.maximum(radius ** 2 - (radius - q) ** 2, 0)) * 0.62
    if ripple:
        n = smooth_noise((H, W), wave * px, seed); n = (n - n.mean()) / n.std()
        n2 = smooth_noise((H, W), 0.47 * wave * px, seed + 1); n2 = (n2 - n2.mean()) / n2.std()
        h += ripple * (n + (0.35 if wave < 0.1 else 0.0) * n2) * smoothstep(0.01, max(0.07, radius * 0.6), d)
    h = gaussian_filter(h, soft * px)
    return np.minimum(h, np.maximum(d * 7, -radius)), d     # one wall through the ground, no step at the edge


def surface(name, h, d, px, mat, keep):
    H, W = h.shape
    ys, xs = np.mgrid[0:H, 0:W]
    v = np.stack([(xs - W / 2) / px, (H / 2 - ys) / px, h], -1).reshape(-1, 3)
    use = (d > -keep)
    q = (use[:-1, :-1] | use[1:, :-1] | use[:-1, 1:] | use[1:, 1:])
    i, j = np.nonzero(q); a = i * W + j
    f = np.stack([a, a + W, a + W + 1, a + 1], -1)
    ids = np.unique(f); remap = np.zeros(H * W, int); remap[ids] = np.arange(len(ids))
    me = bpy.data.meshes.new(name); me.from_pydata(v[ids].tolist(), [], remap[f].tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def glyph(ch, px=860, fatten=0.007, over=3):
    """one capital, 1 unit high, centred on its own ink. Bodoni's hairlines are fattened a little: gold that thin would bead"""
    big = px * over; f = ImageFont.truetype(BODONI, int(big * 1.40))
    try:
        f.set_variation_by_axes([28, 560])
    except Exception:
        pass
    x0, y0, x1, y1 = f.getbbox(ch); pad = int(big * 0.10)
    im = Image.new("L", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad)); ImageDraw.Draw(im).text((pad - x0, pad - y0), ch, font=f, fill=255)
    m = np.asarray(im) > 127
    return edt(~m) < fatten * big + 0.5, px


def nothing():
    """a ground that hides what is under it and leaves the picture empty there"""
    bpy.ops.mesh.primitive_plane_add(size=40); o = bpy.context.active_object; o.name = "Ground"; o.is_holdout = True
    m = bpy.data.materials.new("Ground"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.004, 0.0035, 0.003, 1); b.inputs["Roughness"].default_value = 0.35
    o.data.materials.append(m)


def setup(W, H, spp):
    sc = reset(W, H, spp); sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"; sc.cycles.glossy_bounces = 6; sc.cycles.max_bounces = 8
    studio("photo_studio_loft_hall", 0.95, 60); soft_studio()
    nothing()
    return sc


def turn_studio(deg):
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "MAPPING":
            n.inputs["Rotation"].default_value[2] = math.radians(deg)


def overhead(width, height, tilt=16):
    """straight down but for a small lean, so the gold shows its thickness"""
    sc = bpy.context.scene; a = math.radians(tilt); d = 9.0
    cam = camera((0, -d * math.sin(a), d * math.cos(a)), (0, 0, 0), lens=100)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = max(width, height)
    return cam


def cast(chars, out, frames, W, H, spp, scale=1.16):
    sc = setup(W, H, spp); gold = liquid_gold()
    strip = area("Strip", (-2.2, 1.6, 2.6), (0, 0, 0), size=(0.5, 3.0), energy=60, color=(1, 0.93, 0.84))
    # what the flat of the gold sees: two soft panels nearly overhead with dark between them, sliding past as the light turns
    pan = [area("Pan%d" % k, (0, 0, 4), (0, 0, 0), size=(0.55, 5.0), energy=e, color=(1, 0.90, 0.74)) for k, e in ((0, 75), (1, 45))]
    for a_ in (strip, *pan):
        a_.visible_camera = False
    overhead(scale * W / H, scale)
    for ch in chars:
        mask, px = glyph(ch); h, d = dome(mask, px, 0.085, 0.005, 0.0042, ord(ch)); top = float(h.max())
        o = surface("G", h, d, px, gold, 0.03); name = "amp" if ch == "&" else ch
        wide = h.shape[1] / px / (scale * W / H)
        o.scale = (min(1, 0.98 / wide),) * 3                       # W and & are wider than the frame
        for f in frames:
            p = ease_out(min(1, (f + 1) / RISE)); o.location.z = -(1 - p) * top * 1.05
            u = max(0, f - RISE + 1) / TURN; turn_studio(60 + 70 * u)
            strip.location.x = -2.2 + 4.4 * u; aim(strip, mathutils.Vector((0, 0, 0)))
            for k, q_ in enumerate(pan):
                q_.location = (-1.1 + 1.5 * k + 1.5 * u, -2.3, 4.0); aim(q_, mathutils.Vector((0, 0, 0)))
            sc.render.filepath = os.path.join(out, "%s-%02d.png" % (name, f)); bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o)
        print("CAST", name, flush=True)


def lights(shift=0.0):
    for k, e in ((0, 75), (1, 45)):
        a_ = area("Pan%d" % k, (-0.9 + 1.5 * k + shift, -2.3, 4.0), (0, 0, 0), size=(0.55, 5.0), energy=e, color=(1, 0.90, 0.74)); a_.visible_camera = False
    a_ = area("Strip", (-2.2, 1.6, 2.6), (0, 0, 0), size=(0.5, 3.0), energy=60, color=(1, 0.93, 0.84)); a_.visible_camera = False


def merge(out, frames, n=24, W=1070, H=676, spp=64, px=480, over=2):
    """two pools meet: the neck between them is drawn wide by surface tension, and the gold keeps its amount"""
    setup(W, H, spp); lights(); gold = liquid_gold(); overhead(2.3, 2.3)
    big = px * over; ys, xs = np.mgrid[0:int(1.5 * big), 0:int(2.5 * big)]; x = xs / big - 1.25; y = 0.75 - ys / big
    r0 = 0.40; area0 = 2 * np.pi * r0 ** 2
    for f in frames:
        t = ease_io(f / (n - 1)); c = 0.56 * (1 - t)
        d1 = np.hypot(x - c, (y - 0.05 * (1 - t)) * 1.06); d2 = np.hypot(x + c, (y + 0.05 * (1 - t)) * 1.06)
        k = 0.02 + 0.22 * np.sin(np.pi * min(1, t * 1.15)) ** 2
        u = np.clip(0.5 + 0.5 * (d2 - d1) / k, 0, 1); d = d2 * (1 - u) + d1 * u - k * u * (1 - u)
        lo, hi = 0.2, 0.9                                          # the level that holds the same gold
        for _ in range(14):
            m = (lo + hi) / 2
            if (d < m).sum() / big ** 2 < area0: lo = m
            else: hi = m
        h, dd = dome(d < lo, px, 0.34, 0.012, 0.0085, 5, over, 0.15)
        o = surface("M", h, dd, px, gold, 0.03)
        bpy.context.scene.render.filepath = os.path.join(out, "merge-%02d.png" % f); bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o)


def spill(out, W=1200, H=630, spp=128, px=420, over=2):
    setup(W, H, spp); lights(); gold = liquid_gold(); w = 2.0; overhead(w, w)
    big = px * over; h_, w_ = int(1.2 * big), int(2.2 * big)
    ys, xs = np.mgrid[0:h_, 0:w_]; x = xs / big - 1.1; y = 0.6 - ys / big
    n = smooth_noise((h_, w_), 0.11 * big, 11); n = (n - n.mean()) / n.std()
    edge = np.sqrt((x / 1.02) ** 2 + (y / 0.60) ** 2) + 0.11 * n + 0.55 * x * y
    h, d = dome(edge > 1.0, px, 0.22, 0.012, 0.0070, 9, over, 0.12)
    surface("S", h, d, px, gold, 0.03)
    render_still(os.path.join(out, "spill.png"))


if __name__ == "__main__":
    which, out = args(); extra = sys.argv[-1] if sys.argv[-1] != out else ""
    os.makedirs(out, exist_ok=True)
    if which == "letters":
        if extra.startswith("test"):
            cast(extra[4:], out, [2, 5, 12, 16, 19], 616, 700, 64)
        else:
            cast(extra or "ABCDEFGHIJKLMNOPQRSTUVWXYZ&", out, range(RISE + TURN), 616, 700, 64)
    if which == "figures":
        cast("0123456789", out, [12], 300, 400, 96, 1.12)
    if which == "merge":
        merge(out, [0, 7, 11, 15, 23] if extra == "test" else range(24))
    if which == "spill":
        spill(out)
