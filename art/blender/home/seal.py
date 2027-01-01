"""The foot of an email: the letter's end, closed with a wax seal that has our two rings in it, touched with gold. From
straight above in the envelope's own daylight (letter.py), on nothing but its shadow.
args: <seal|ribbon|envelope> <out dir> <width> <samples>      seal: only the seal on the letter's end"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "concepts"))
from common import *
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

kind, out, W, SPP = sys.argv[-4], sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1])
CW = .170; SEEN = CW / .82; TALL = {"seal": .075, "ribbon": .100, "envelope": .112}[kind]; EW = .200
sc = reset(W, round(W * TALL / SEEN), SPP); sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.62
world((0.90, 0.93, 1.0), 0.42); sun("Sun", 128, 36, 3.0, 1.6, (1, 0.90, 0.76))
ground(principled("Table", (0.9, 0.86, 0.8), 0.9)[0], 3).is_shadow_catcher = True
paperhue = principled("Letter", (0.93, 0.90, 0.84), 0.75)[0]


def sheet(name, pts, z, mat, thick=.0005):
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, 0) for x, y in pts], [], [list(range(len(pts)))]); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location.z = z; me.materials.append(mat); uv = me.uv_layers.new()
    for lp in me.loops: x, y, _ = me.vertices[lp.vertex_index].co; uv.data[lp.index].uv = (x / EW + .5, y / (EW / 2) + .5)
    s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = -1; b = o.modifiers.new("b", "BEVEL"); b.width = .00015; b.segments = 2; return o


def rounded(pts, r=.003, n=8):
    res = []
    for i, p in enumerate(pts):
        p = mathutils.Vector(p); a = mathutils.Vector(pts[i - 1]); c = mathutils.Vector(pts[(i + 1) % len(pts)]); A, C = p + (a - p).normalized() * r, p + (c - p).normalized() * r
        res += [tuple(A.lerp(p, t).lerp(p.lerp(C, t), t)) for t in (k / n for k in range(n + 1))]
    return res


def grid(name, x, y, z, mat, keep=None, mask=None):
    """a surface given by its heights; mask is kept on the points as 'gold'"""
    k, n = x.shape; keep = np.ones_like(x, bool) if keep is None else keep; ids = -np.ones(k * n, int); K = np.flatnonzero(keep.ravel()); ids[K] = np.arange(len(K)); I = ids.reshape(k, n)
    f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); f = f[(f >= 0).all(1)]; me = bpy.data.meshes.new(name); me.from_pydata(np.c_[x.ravel()[K], y.ravel()[K], z.ravel()[K]].tolist(), [], f.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat)
    if mask is not None: me.attributes.new("gold", "FLOAT", "POINT").data.foreach_set("value", mask.ravel()[K].astype(np.float32))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def seal(at, r):
    n = 760; x, y = np.meshgrid(np.linspace(-1.5, 1.5, n), np.linspace(-1.5, 1.5, n)); a, q = np.arctan2(y, x), np.hypot(x, y)
    def drawn(w, grow=0):
        im = Image.new("L", (n * 2, n * 2), 0); d = ImageDraw.Draw(im); P = lambda u, v: ((u / 3 + .5) * 2 * n, (.5 - v / 3) * 2 * n)
        for cx, cy, R in ((-.25, -.10, .40), (.25, -.14, .40)): d.ellipse((*P(cx - R, cy + R), *P(cx + R, cy - R)), outline=255, width=w)
        d.polygon([P(-.25, .30), P(-.43, .48), P(-.34, .60), P(-.16, .60), P(-.07, .48)], fill=255); return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32)[::-1] / 255
    rel = gaussian_filter(drawn(36), 2.0); rim = np.exp(-((q - .84) / .016) ** 2); gold = np.clip(gaussian_filter(drawn(32), 1.0) * 1.3 + rim * .9, 0, 1)
    lobes = .06 * np.sin(3 * a + 1) + .05 * np.sin(5 * a + 2) + .035 * np.sin(8 * a); lump = gaussian_filter(np.random.default_rng(5).standard_normal((n, n)), 26); lump /= lump.std()
    edge = 1.24 + lobes; body = np.sqrt(np.clip(1 - np.clip((q - (edge - .30)) / .30, 0, 1) ** 2, 0, 1)); p = 1 / (1 + np.exp((q - .95) * 40))
    z = body * (.0046 * (1 - .22 * np.clip(q / edge, 0, 1) ** 2) * (1 - .46 * p) + .0007 * np.exp(-((q - 1.06) / .07) ** 2)) + p * (rel * .0016 + .0006 * rim) + body * .00010 * lump
    m = principled("Wax", (.17, .006, .012), .24)[0]; N, L = m.node_tree.nodes, m.node_tree.links; b = next(k for k in N if k.type == "BSDF_PRINCIPLED")
    for k, v in (("Subsurface Weight", .12), ("Subsurface Radius", (1, .1, .08)), ("Subsurface Scale", .002), ("Coat Weight", .35), ("Coat Roughness", .12)): b.inputs[k].default_value = v
    g = N.new("ShaderNodeBsdfPrincipled"); g.inputs["Base Color"].default_value = (.95, .64, .27, 1); g.inputs["Metallic"].default_value = 1; g.inputs["Roughness"].default_value = .27; t = N.new("ShaderNodeAttribute"); t.attribute_name = "gold"; mix = N.new("ShaderNodeMixShader"); o = next(k for k in N if k.type == "OUTPUT_MATERIAL")
    L.new(t.outputs["Fac"], mix.inputs[0]); L.new(b.outputs[0], mix.inputs[1]); L.new(g.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], o.inputs["Surface"])
    grid("wax", x * r, y * r, np.where(body > 0, z * r / .015, -.004), m, q < 1.45, gold).location = at


def ribbon(a, b, w, z0, seed, mat, bend=.008):
    """a length of silk from a to b, lying in soft waves, its end cut in a swallow's tail"""
    a, b = np.array(a), np.array(b); d = b - a; ln = np.hypot(*d); d = d / ln; s = np.array([-d[1], d[0]]); k, n = 260, 48; t, v = np.meshgrid(np.linspace(0, 1, k), np.linspace(-1, 1, n), indexing="ij"); t = t * (1 - .075 * (1 - np.abs(v)) * np.linspace(0, 1, k)[:, None] ** 6)
    off = bend * np.sin(2.1 * np.pi * t + seed) * t; X = a[0] + d[0] * ln * t + s[0] * (v * w / 2 + off); Y = a[1] + d[1] * ln * t + s[1] * (v * w / 2 + off)
    far = np.clip((t * ln - .016) / .018, 0, 1); far = far * far * (3 - 2 * far)          # flat where the wax holds it
    Z = z0 + .0017 * (1 + np.sin(4.1 * np.pi * t + seed + .5 * v)) * far + .00022 * np.sin(4.5 * v + 3 * t + seed) * far + .0003
    o = grid("silk", X, Y, Z, mat); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .00018


def satin(name, c):
    m = principled(name, c, .52)[0]; b = next(k for k in m.node_tree.nodes if k.type == "BSDF_PRINCIPLED")
    for k, v in (("Sheen Weight", .35), ("Sheen Roughness", .4), ("Anisotropic", .75), ("Specular IOR Level", .45)): b.inputs[k].default_value = v
    return m


os.makedirs(out, exist_ok=True); foot = 0
if kind == "envelope":
    ht, tone, _ = paper_maps(2000, 1000, seed=4); zero = np.zeros_like(ht); paper = card_material("Envelope", image_from("EnvMaps", [ht, tone, zero, zero]), cream=(0.80, 0.735, 0.63), paper_amt=0.22)
    lin = scanned("Liner", "crepe_satin", 0.08, tint=(0.30, 0.020, 0.030), sat=0.0, val=0.9, rough=(0.30, 0.5), bump=0.3, depth=0.0002)
    hw, top, bot, mid = EW / 2, .030, -.060, -.012                 # the mouth, the bottom edge, where the folds meet
    sheet("Back", rounded([(-hw, bot), (hw, bot), (hw, top), (-hw, top)], .002), .0006, paper); sheet("Lining", [(-hw * .97, bot), (hw * .97, bot), (hw * .97, top - .0012), (-hw * .97, top - .0012)], .0008, lin, .0001)
    sheet("LetterSheet", [(-CW / 2, bot + .01), (CW / 2, bot + .01), (CW / 2, .4), (-CW / 2, .4)], .0019, paperhue, .0006)
    for s in (-1, 1): sheet("Side", rounded([(s * hw, top), (s * hw, bot), (s * .004, mid - .006), (s * .004, mid + .002)][::s], .0016), .0030, paper)
    sheet("Lower", rounded([(-hw, bot), (hw, bot), (.007, mid + .001), (-.007, mid + .001)], .003), .0038, paper); seal((0, mid, .0039), .0175); mid_y = (.056 + bot - .010) / 2; cy = bot - .010 + TALL / 2
else:
    sheet("LetterSheet", [(-CW / 2, 0), (CW / 2, 0), (CW / 2, .4), (-CW / 2, .4)], .0012, paperhue, .0006)
    if kind == "ribbon":
        silk = satin("Silk", (.74, .50, .42)); ribbon((-.003, .004), (-.034, -.052), .0165, .0014, .6, silk); ribbon((.003, .004), (.029, -.058), .0165, .0020, 2.4, silk)
        ribbon((-.004, .004), (-.100, .006), .0165, .0014, 1.5, silk, .0025); ribbon((.004, .004), (.100, .003), .0165, .0014, 3.3, silk, .0025)
    seal((0, .004, .0024 if kind == "ribbon" else .0012), .0175); cy = (-.066 if kind == "ribbon" else -.036) + TALL / 2
area("Window", (-.10, .16, .16), (0, 0, 0), size=(.10, .05), energy=.7, color=(1, .97, .92))
cam = camera((0, 0, 1), (0, 0, 0)); cam.data.type = "ORTHO"; cam.data.ortho_scale = SEEN; cam.location = (0, cy, 1); cam.rotation_euler = (0, 0, 0); sc.camera = cam
render_still(os.path.join(out, f"foot-{kind}.png"))
