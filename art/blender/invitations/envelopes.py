"""Five invitations that open like a letter, for the Celebration plan: one picture shut and one opening of each.
  blender -b --python-use-system-env -P envelopes.py -- <olive|vellum|royal|post|lace> <shut|open> <out dir> [test]
Seen from above on a table, in daylight; metres. The names are only for the pictures: on the page they are real text."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "concepts")]
from common import *
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from lace import Lace

A = sys.argv[sys.argv.index("--") + 1:]; KIND, STATE, OUT = A[:3]; TEST = "test" in A; OPEN = STATE == "open"
FONTS = os.path.join(HERE, "..", "..", "..", "public", "og", "fonts"); STAMP = os.path.join(HERE, "..", "..", "..", "public", "og", "bg", "aegean.jpg"); q = np.random.default_rng(11)
sc = reset(432 if TEST else 1080, 768 if TEST else 1920, 24 if TEST else 160); sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .42
sc.cycles.transparent_max_bounces = 24; sc.cycles.transmission_bounces = 10; sc.cycles.max_bounces = 12


# ------------------------------------------------------------------ shapes
def put(name, me, mat, z=0):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location.z = z
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
    return o


def grid(name, P, mat, thick=0, keep=None, attr=None, lay=None):
    """a surface from a k x n x 3 array of points; its UV runs 0..1 both ways"""
    P = np.asarray(P, float); k, n = P.shape[:2]; keep = np.ones((k, n), bool) if keep is None else keep; ids = -np.ones(k * n, int); K = np.flatnonzero(keep.ravel()); ids[K] = np.arange(len(K)); I = ids.reshape(k, n)
    f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); f = f[(f >= 0).all(1)]
    me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3)[K].tolist(), [], f.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    uv = np.stack(np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)), -1).reshape(-1, 2)[K]; uv = uv if lay is None else np.asarray(lay).reshape(-1, 2)[K]; me.uv_layers.new().data.foreach_set("uv", uv[f.ravel()].astype(np.float32).ravel())
    if attr is not None: me.attributes.new("gold", "FLOAT", "POINT").data.foreach_set("value", attr.ravel()[K].astype(np.float32))
    o = put(name, me, mat)
    if thick: s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = 0; s.material_offset = 1 if isinstance(mat, (list, tuple)) else 0
    return o


def rounded(pts, r=.003, n=8):
    res = []
    for i, p in enumerate(pts):
        p = Vector(p); a = Vector(pts[i - 1]); c = Vector(pts[(i + 1) % len(pts)]); S, C = p + (a - p).normalized() * r, p + (c - p).normalized() * r
        res += [tuple(S.lerp(p, t).lerp(p.lerp(C, t), t)) for t in (k / n for k in range(n + 1))]
    return res


def sheet(name, pts, z, mat, thick=.0004, box=None):
    """a flat piece of paper cut to this outline; UV over `box` (x0, y0, x1, y1)"""
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, 0) for x, y in pts], [], [list(range(len(pts)))]); o = put(name, me, mat, z); uv = me.uv_layers.new()
    X = [p[0] for p in pts]; Y = [p[1] for p in pts]; x0, y0, x1, y1 = box or (min(X), min(Y), max(X), max(Y))
    for lp in me.loops: x, y, _ = me.vertices[lp.vertex_index].co; uv.data[lp.index].uv = ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))
    s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = -1; b = o.modifiers.new("b", "BEVEL"); b.width = .00012; b.segments = 2; return o


rect = lambda x0, y0, x1, y1, r=.0012: rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)


def words(s, font, size, at, mat, turn=0, parent=None):
    c = bpy.data.curves.new(s, "FONT"); c.body = s; c.font = bpy.data.fonts.load(os.path.join(FONTS, font + ".ttf")); c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .00004; c.bevel_depth = .00002; c.offset = size * .009 * (mat.name == "Foil"); c.resolution_u = 10
    o = bpy.data.objects.new(s, c); sc.collection.objects.link(o); o.location = at; o.rotation_euler.z = turn; c.materials.append(mat); o.parent = parent; return o


def tube(name, P, r, mat, n=10):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(T, (0, 0, 1.0001)); S /= np.linalg.norm(S, axis=1)[:, None]; U = np.cross(S, T); a = np.linspace(0, 2 * np.pi, n + 1); R = np.broadcast_to(r, len(P))[:, None, None]
    return grid(name, P[:, None] + R * (np.cos(a)[None, :, None] * S[:, None] + np.sin(a)[None, :, None] * U[:, None]), mat)


def leaf(at, a, L, w, mat, lift=.2, fold=.35, curl=.2, tip=.8):
    """a leaf folded along its rib, rising from where it grows"""
    t, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-1, 1, 11), indexing="ij"); W = w / 2 * np.sin(np.pi * t ** tip) ** .9 + 1e-5; d = np.array((math.cos(a), math.sin(a))); s = np.array((-d[1], d[0]))
    z = L * (lift * t - curl * t * t) + np.abs(v) * W * fold; P = np.stack([at[0] + d[0] * L * t + s[0] * v * W, at[1] + d[1] * L * t + s[1] * v * W, np.maximum(z, -at[2] + .0004) + at[2]], -1); return grid("leaf", P, mat)


def ribbon(P, w, mat, up=(0, 0, 1), waves=.06, seed=0, side=None):
    """silk along these points, w wide (a number or one for each point), its width lying across `up`"""
    P = np.asarray(P, float); k = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(np.broadcast_to(up, P.shape), T) if side is None else np.broadcast_to(np.array(side, float), P.shape).copy(); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; N = np.cross(T, S); v = np.linspace(-1, 1, 37); W = np.broadcast_to(w, k)[:, None]; full = W.max()
    pinch = np.clip(1 - W / full, 0, 1); h = W * waves * np.sin(v[None] * 4.6 + seed + np.linspace(0, 2.4, k)[:, None]) + full * .09 * pinch * np.cos(v[None] * 11 + seed)
    return grid("silk", P[:, None] + S[:, None] * (v[None] * W / 2)[..., None] + N[:, None] * h[..., None], mat, .00016)


def loop(s, L, y, dy, z, high, w, mat):
    """one ear of a bow, lying down: out along the table, round, and back over itself"""
    t = np.linspace(0, 1, 110); X = (1 - np.cos(2 * np.pi * t)) / 2; P = np.c_[s * L * X, y + dy * X, z + high * np.sin(2 * np.pi * t) * (.35 + .65 * X) * -1]
    return ribbon(P, w * (.26 + .74 * X ** .6), mat, side=(-s * dy / L, 1, 0), waves=.035, seed=1 + s)


# ------------------------------------------------------------------ stuffs
def shiny(name, c, rough=.5):
    m, n, l, b = principled(name, c, rough)
    for k, v in (("Sheen Weight", .35), ("Sheen Roughness", .4), ("Anisotropic", .7), ("Specular IOR Level", .5)): b.inputs[k].default_value = v
    return m


PAPERS = {}
def stock(name, tint, amt=.5, seed=4, rough=.85):
    """heavy paper with a real grain"""
    if "maps" not in PAPERS: ht, tone, _ = paper_maps(2400, 1700, seed=seed); z = np.zeros_like(ht); PAPERS["maps"] = image_from("grain", [ht, tone, z, z])
    m = card_material(name, PAPERS["maps"], cream=tint, paper_amt=amt); next(k for k in m.node_tree.nodes if k.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = rough; return m


def printed(name, im, rough=.75, alpha=False, gold=None):
    """a picture on paper; with alpha, what is not drawn is not there; gold: a second picture, white where it is foil"""
    m, n, l, b = principled(name, (1, 1, 1), rough); uv = n.new("ShaderNodeTexCoord")
    def tex(a, s="sRGB"): p = os.path.join(OUT, f"_{name}-{s}-{a.mode}.png"); a.save(p); t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p); t.image.colorspace_settings.name = s; t.interpolation = "Cubic"; l.new(uv.outputs["UV"], t.inputs["Vector"]); return t
    t = tex(im); l.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha: l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if gold is not None:
        g = tex(gold, "Non-Color"); l.new(g.outputs["Color"], b.inputs["Metallic"]); r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = rough; r.inputs["To Max"].default_value = .26; l.new(g.outputs["Color"], r.inputs["Value"]); l.new(r.outputs["Result"], b.inputs["Roughness"]); bump_from(n, l, b, g.outputs["Color"], .5, .00008)
    return m


def vellum(name="Vellum"):
    """tracing paper: what touches it is clear, what is further off is milk"""
    m, n, l, b = principled(name, (.98, .985, .98), .26); b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.08; d = n.new("ShaderNodeBsdfTranslucent"); d.inputs["Color"].default_value = (.95, .95, .93, 1); w = n.new("ShaderNodeBsdfDiffuse"); w.inputs["Color"].default_value = (.95, .95, .93, 1)
    x = n.new("ShaderNodeMixShader"); x.inputs[0].default_value = .5; l.new(d.outputs[0], x.inputs[1]); l.new(w.outputs[0], x.inputs[2]); y = n.new("ShaderNodeMixShader"); y.inputs[0].default_value = .15; l.new(b.outputs[0], y.inputs[1]); l.new(x.outputs[0], y.inputs[2])
    lp = n.new("ShaderNodeLightPath"); tr = n.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (.82, .82, .80, 1); z = n.new("ShaderNodeMixShader"); l.new(lp.outputs["Is Shadow Ray"], z.inputs[0]); l.new(y.outputs[0], z.inputs[1]); l.new(tr.outputs[0], z.inputs[2]); l.new(z.outputs[0], n["Material Output"].inputs["Surface"]); return m


def seal(at, r, wax, letters="A&B", gilt=None, crack=0, rough=.24):
    """wax pressed with the couple's letters; crack: metres between its two halves"""
    n = 640; x, y = np.meshgrid(np.linspace(-1.5, 1.5, n), np.linspace(-1.5, 1.5, n)); a, d = np.arctan2(y, x), np.hypot(x, y); im = Image.new("L", (n * 2, n * 2), 0); dr = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(FONTS, "cormorant-garamond-400-italic.ttf"), int(n * .42)); dr.text((n, n * .985), letters, 255, f, anchor="mm", stroke_width=3)
    let = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32)[::-1] / 255; rel = gaussian_filter(let, 1.8); rim = np.exp(-((d - .84) / .018) ** 2) + np.exp(-((d - .76) / .009) ** 2) * .6; gold = np.clip(gaussian_filter(let, .9) * 1.3 + rim * .9, 0, 1) if gilt else None
    lobes = .06 * np.sin(3 * a + 1) + .05 * np.sin(5 * a + 2) + .035 * np.sin(8 * a); lump = gaussian_filter(np.random.default_rng(5).standard_normal((n, n)), 26); lump /= lump.std(); edge = 1.22 + lobes; body = np.sqrt(np.clip(1 - np.clip((d - (edge - .30)) / .30, 0, 1) ** 2, 0, 1)); p = 1 / (1 + np.exp((d - .95) * 40))
    z = body * (.0046 * (1 - .22 * np.clip(d / edge, 0, 1) ** 2) * (1 - .46 * p) + .0007 * np.exp(-((d - 1.06) / .07) ** 2)) + p * (rel * .0016 + .0006 * rim) + body * .0001 * lump; z = np.where(body > 0, z * r / .015, -.004)
    m, N, L, b = principled("Wax", wax, rough)
    for k, v in (("Subsurface Weight", .12), ("Subsurface Radius", (1, .6, .4)), ("Subsurface Scale", .002), ("Coat Weight", .35), ("Coat Roughness", .12)): b.inputs[k].default_value = v
    if gilt: g = N.new("ShaderNodeBsdfPrincipled"); g.inputs["Base Color"].default_value = (*gilt, 1); g.inputs["Metallic"].default_value = 1; g.inputs["Roughness"].default_value = .25; t = N.new("ShaderNodeAttribute"); t.attribute_name = "gold"; mx = N.new("ShaderNodeMixShader"); L.new(t.outputs["Fac"], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    P = np.stack([x * r, y * r, z], -1); line = .10 * np.sin(x * 5 + 1) + .05 * np.sin(x * 17) + .22 * x - .03; parts = [(d < 1.45, 0)] if not crack else [((d < 1.45) & (y > line), 1), ((d < 1.45) & (y < line), -1)]
    return [(setattr(o, "location", Vector(at) + Vector((0, s * crack / 2, 0))), o)[1] for k, s in parts for o in [grid("wax", P, m, 0, k, gold)]]


# ------------------------------------------------------------------ the envelope itself
def envelope(c, w, h, out, inside, up, tip=.62, z=0, liner=None):
    """back, sides and lower fold, and the flap: up = 0 shut, 1 lying open behind. Returns where the flap's tip is"""
    cx, cy = c; x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2; B = (x0, y0, x1, y1); m = cy - h * .06
    sheet("Back", rect(*B, .002), z + .0006, inside, box=B)
    if liner: sheet("Liner", rect(x0 + .003, y0, x1 - .003, y1 - .0006, .001), z + .0008, liner, .0001, B)
    for s in (-1, 1): sheet("Side", rounded([(cx + s * w / 2, y1), (cx + s * w / 2, y0), (cx + s * .003, m - .003), (cx + s * .003, m + .004)][::s], .0018), z + .0036, out, box=B)
    sheet("Lower", rounded([(x0, y0), (x1, y0), (cx + .009, m + .004), (cx - .009, m + .004)], .0035), z + .0042, out, box=B)
    L = h * tip; V = np.linspace(0, 1, 70); a0 = math.radians(180 * (1 - up) + 3 * (up < .5) * 0); bend = math.radians(-26 if 0 < up < 1 else 5 * (up >= 1)); th = a0 + bend * (V - .15); ds = L / 69; Y = np.r_[0, np.cumsum(np.cos(th[1:]) * ds)]; Z = np.r_[0, np.cumsum(np.sin(th[1:]) * ds)]
    k = np.linspace(-1, 1, 61); half = (w / 2 * (1 - V) + .010 * np.sqrt(np.clip(1 - ((V - .86) / .14).clip(0) ** 2, 0, 1)) * np.clip((V - .0) / .4, 0, 1)); base = z + (.0050 if up == 0 else .0012)
    def flap(name, mat, scale, off): return grid(name, np.stack([cx + k[None] * half[:, None] * scale, np.broadcast_to((y1 + Y)[:, None], (70, 61)), np.broadcast_to((base + np.maximum(Z, 0 if up in (0, 1) else -1) + off)[:, None], (70, 61))], -1), mat, .0004, lay=np.stack([.5 + k[None] * half[:, None] * scale / w, np.broadcast_to((V * L / h)[:, None], (70, 61))], -1))
    flap("Flap", [out, inside] if up else out, 1, 0)
    if liner and up: flap("FlapLiner", liner, .95, .0006)
    return Vector((cx, y1 + Y[-1], base + Z[-1]))


def daylight(az=128, el=40, k=5.2, col=(1, .90, .75), sky=(.72, .84, 1.0), amb=.55):
    """sun and sky; what mirrors (foil, brass, wax, silk) sees a warm room with dark corners instead, or gold turns grey"""
    world(sky, amb); T = sc.world.node_tree; n, l = T.nodes, T.links; g = n.new("ShaderNodeBackground"); g.inputs["Strength"].default_value = 1.5; z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 3.4; z.inputs["Detail"].default_value = 1.5; c = n.new("ShaderNodeTexCoord"); l.new(c.outputs["Generated"], z.inputs["Vector"])
    e = n.new("ShaderNodeValToRGB"); e.color_ramp.elements[0].position = .40; e.color_ramp.elements[0].color = (.10, .07, .05, 1); e.color_ramp.elements[1].position = .60; e.color_ramp.elements[1].color = (1, .93, .82, 1); l.new(z.outputs["Fac"], e.inputs[0]); l.new(e.outputs[0], g.inputs["Color"]); lp = n.new("ShaderNodeLightPath"); m = n.new("ShaderNodeMixShader"); l.new(lp.outputs["Is Glossy Ray"], m.inputs[0]); l.new(n["Background"].outputs[0], m.inputs[1]); l.new(g.outputs[0], m.inputs[2]); l.new(m.outputs[0], n["World Output"].inputs["Surface"])
    sun("Sun", az, el, k, .9, col); area("Window", (-.5, .5, .55), (0, 0, 0), (.5, .3), 5, (1, .97, .92))


def branch_shadow(at, a, n=14, L=.05, w=.014, gap=.014, high=.16, az=128, el=40):
    """a branch out of the picture: only its shadow falls in"""
    D = sun_dir(az, el); g = principled("Gobo", (.1, .2, .05), .9)[0]; d = Vector((math.cos(a), math.sin(a)))
    for k in range(n):
        o = leaf((0, 0, 0), a + (1 if k % 2 else -1) * q.uniform(.5, 1.0), L * q.uniform(.75, 1.15), w, g, 0, 0, 0); p = Vector(at) + d * gap * k; o.location = Vector((p.x, p.y, 0)) + D * (high / D.z); o.visible_camera = False; o.visible_diffuse = o.visible_glossy = False


def look(w=.190, y=0, tilt=.16):
    c = camera((0, y - tilt, 1.0), (0, y, 0), 1); c.data.lens = 36 * math.hypot(1, tilt) / (w * 16 / 9); c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 5.6; c.data.dof.focus_distance = math.hypot(1, tilt)


def table(mat): ground(mat, 3)


GOLD = gold_foil("Foil"); _b = GOLD.node_tree.nodes["Principled BSDF"]; _b.inputs["Base Color"].default_value = (.80, .44, .11, 1); _b.inputs["Roughness"].default_value = .30; CORM, ITAL, SCRIPT = "cormorant-garamond-300-normal", "cormorant-garamond-400-italic", "pinyon-script-400-normal"


def sprig(at, a, L, leaves, wood, n=13, fruit=None, size=.030, w=.0075, bend=.25, flat=1):
    t = np.linspace(0, 1, 40); d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a))); P = np.array([(at[0] + d[0] * L * u + s[0] * bend * L * u * u, at[1] + d[1] * L * u + s[1] * bend * L * u * u, at[2] + (.003 + .006 * math.sin(u * 3)) * flat) for u in t]); tube("twig", P, .0011 * (1 - .6 * t), wood)
    for k in range(n):
        i = int(3 + k * 35 / n); g = math.atan2(*(P[min(39, i + 1)] - P[i])[[1, 0]]); side = 1 if k % 2 else -1; leaf(P[i], g + side * q.uniform(.45, .95), size * q.uniform(.8, 1.1) * (1 - .35 * k / n), w * q.uniform(.85, 1.1), leaves[int(q.integers(len(leaves)))], q.uniform(.1, .45) * flat, .30 * flat, q.uniform(.1, .35) * flat, .85)
        if fruit and k % 4 == 1: bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=.0044, location=P[i] + np.array((s[0] * -side * .008, s[1] * -side * .008, .002))); o = bpy.context.active_object; o.scale = (1, 1.35, 1); o.rotation_euler.z = a + side; o.data.materials.append(fruit); bpy.ops.object.shade_smooth()
    leaf(P[-1], a + bend, size * .7, w * .8, leaves[0], .3 * flat, .3 * flat, .2 * flat)


# ------------------------------------------------------------------ the five
def olive():
    """tied with silk and an olive branch: a pull on the ribbon and it falls open"""
    daylight(132, 42); branch_shadow((-.13, .19), -.55, 16, .046, .012); table(scanned("Stone", "rough_linen", .30, (1.0, .87, .70), .0, 1.30, 1.0, (.8, .95), .8, .0012)); look(.196, .012)
    paper = stock("Cotton", (.93, .885, .79), 1.0); inner = stock("Inner", (.52, .56, .42), .6); g = [shiny("OliveA", (.17, .22, .10), .5), shiny("OliveB", (.25, .30, .17), .55), shiny("OliveC", (.42, .46, .36), .6)]; wood = principled("Twig", (.19, .12, .06), .8)[0]; f = shiny("Fruit", (.075, .085, .03), .28); silk = shiny("Silk", (.40, .46, .34), .42)
    w, h = .164, .116; c = (0, -.046 if OPEN else 0); envelope(c, w, h, paper, inner, 1 if OPEN else 0, tip=.86 if OPEN else .62)
    if not OPEN:
        y, Z = -.006, .0066; x = np.linspace(-w / 2 - .0016, w / 2 + .0016, 80); ribbon(np.c_[x, y + 0 * x, Z - .0062 * (np.abs(x) > w / 2 - .0002)], .019, silk, seed=1)
        sprig((.046, y - .030, Z), 2.42, .120, g, wood, 17, f); sprig((.030, y - .018, Z), 2.95, .070, g, wood, 10, f, bend=-.2); t = np.linspace(0, 1, 70); S = np.sin(np.pi * t)
        for s, dy in ((-1, .010), (1, .008)):
            loop(s, .050, y, dy, Z + .0075, .0085, .025, silk)
            u = np.linspace(0, 1, 70); ribbon(np.c_[s * (.004 + .030 * u + .008 * np.sin(u * 4)), y - .004 - .062 * u, Z + .0052 * (1 - u) ** 2 + .0012 + .0030 * np.abs(np.sin(u * 5 + s)) * u], .0175 * np.clip(.35 + u * 2.4, 0, 1), silk, (0, 0, 1), .07, 3 + s)
        a, v = np.meshgrid(np.linspace(0, np.pi, 30), np.linspace(-1, 1, 26), indexing="ij"); grid("knot", np.stack([v * .0062 + .0010 * np.sin(a * 3), y - .0088 * np.cos(a) * (1 - .12 * v * v), Z + .005 + .0088 * np.sin(a) * (1 - .1 * v * v) + .0005 * np.sin(v * 9 + a)], -1), silk)
    else:
        sheet("Card", rect(-.074, -.080, .074, .072, .001), .0026, stock("Card", (.96, .93, .86), .7), .0011); words("together with their families", ITAL, .0078, (0, .059, .0028), g[0]); words("Ana & Boris", CORM, .0285, (0, .038, .0028), GOLD); words("12 June 2027", ITAL, .0092, (0, .018, .0028), g[0])
        u = np.linspace(0, 1, 160); ribbon(np.c_[-.105 + .21 * u, -.118 + .012 * np.sin(u * 7.5) + .012 * u, .0010 + .0040 * np.sin(u * 11) ** 2], .019, silk, seed=2); sprig((.088, -.108, .004), 2.55, .115, g, wood, 16, f)
        for p, a in (((-.083, .120), 2.2), ((.081, .135), 1.0), ((-.070, .158), .4)): leaf((*p, .0006), a, .028, .0075, g[1], .2)


def blossom(at, r, mats, heart, n=8, a0=0., flat=.10, z=0.):
    """a pressed cosmos: eight broad ribbed petals round a yellow heart"""
    for k in range(n):
        a = a0 + 2 * np.pi * k / n + q.uniform(-.06, .06); t, v = np.meshgrid(np.linspace(0, 1, 22), np.linspace(-1, 1, 19), indexing="ij"); W = r * .41 * np.clip(t * 1.25, 0, 1) ** .7 * (1 - .28 * np.clip((t - .75) / .25, 0, 1) ** 2); R = r * (.10 + .90 * t) * (1 - .05 * np.abs(v) ** 3 * t - .05 * t * np.cos(v * 9) ** 2 * (t > .9)); d, s = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        grid("petal", np.stack([at[0] + d[0] * R + s[0] * v * W, at[1] + d[1] * R + s[1] * v * W, at[2] + z + .0003 * (k % 2) + flat * r * t * t * .6 + .00016 * np.cos(v * 16) + .0001 * k / n], -1), mats[k % len(mats)])
    for k in range(70): a, d = q.uniform(0, 6.28), r * .13 * math.sqrt(q.uniform()); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r * .018, location=(at[0] + d * math.cos(a), at[1] + d * math.sin(a), at[2] + z + .0009 + (r * .13 - d) * .3)); bpy.context.active_object.data.materials.append(heart)


def thin(name, c, k=.45):
    m, n, l, b = principled(name, c, .6); t = n.new("ShaderNodeBsdfTranslucent"); t.inputs["Color"].default_value = (*c, 1); x = n.new("ShaderNodeMixShader"); x.inputs[0].default_value = k; l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m


def vellum_():
    """flowers pressed between two leaves of tracing paper: they unfold and the petals lift"""
    daylight(125, 46, 4.9, (1, .93, .82), amb=.9); branch_shadow((.02, .20), -.2, 12, .05, .02); table(scanned("Plaster", "white_plaster_02", .6, (1.0, .83, .74), .35, 1.45, .8, (.8, .95), .5, .002)); look(.190, 0)
    card = stock("Card", (.965, .945, .90), .6); green = principled("Ink", (.13, .17, .10), .7)[0]; cw, ch = .124, .188; ve = vellum(); pinks = [thin("P1", (.86, .25, .42)), thin("P2", (.93, .46, .58)), thin("P3", (.97, .72, .77))]; white = [thin("W1", (.97, .94, .90)), thin("W2", (.98, .90, .88))]; lilac = [thin("L1", (.52, .36, .74)), thin("L2", (.66, .52, .84))]; heart = principled("Heart", (.86, .50, .05), .7)[0]; fern = [thin("F1", (.20, .33, .10), .3), thin("F2", (.30, .44, .16), .3)]; wood = principled("Stem", (.25, .36, .12), .7)[0]
    sheet("Card", rect(-cw / 2, -ch / 2, cw / 2, ch / 2, .001), .0016, card, .0012); z = .0019
    words("Ana", CORM, .034, (0, .036, .0018), GOLD); words("&", ITAL, .018, (0, .013, .0018), GOLD); words("Boris", CORM, .034, (0, -.012, .0018), GOLD); words("12 June 2027", ITAL, .0098, (0, -.042, .0018), green)
    for p, r, m, a in (((-.040, .070), .019, pinks[:2], .2), ((-.014, .081), .0125, white, .5), ((-.050, .044), .0115, lilac, .1), ((.038, -.068), .020, pinks[1:], .3), ((.012, -.081), .0135, lilac, .7), ((.051, -.043), .0125, white, .2), ((-.047, -.075), .0115, pinks[:2], .9), ((.050, .076), .0105, white, .4)): blossom((*p, z + .0014), r, m, heart, 8, a, .012)
    for p, a, L, b in (((-.056, .055), .55, .055, .2), ((-.030, .060), -1.9, .060, .25), ((.054, -.058), 3.4, .058, .2), ((.030, -.060), 1.15, .055, .25), ((-.052, -.085), 1.35, .045, -.1), ((.055, .085), -1.6, .045, .1)): sprig((*p, z - .0002), a, L, fern, wood, 15, None, .013, .0038, b, .08)
    up = math.radians(0 if not OPEN else 138)
    for s, k, zz in ((-1, 1.0, .0060), (1, .84, .0065)):
        ln = cw * .58; n = 50; V = np.linspace(0, 1, n); b = math.radians(16 if OPEN else 1.5); th = up * (1 if s < 0 else .93) + b * (V - .5); X = np.r_[0, np.cumsum(np.cos(th[1:]) * ln / (n - 1))]; Z = np.r_[0, np.cumsum(np.sin(th[1:]) * ln / (n - 1))]; yy = np.linspace(-ch / 2 - .001, ch / 2 + .001, 30)
        grid("Leaf", np.stack([np.broadcast_to((s * (cw / 2 + .0016) - s * X)[:, None], (n, 30)), np.broadcast_to(yy, (n, 30)), np.broadcast_to((zz + Z)[:, None], (n, 30))], -1), ve, .00014)
    if not OPEN: seal((.006, 0, .0068), .0130, (.62, .20, .17), rough=.28, gilt=(.97, .72, .38))
    else:
        for k in range(15): a = q.uniform(0, 6.28); leaf((q.uniform(-.075, .075), q.uniform(-.14, .15), q.uniform(.02, .10)), a, q.uniform(.010, .016), q.uniform(.008, .012), (pinks + white)[int(q.integers(5))], q.uniform(-.6, .8), .25, .3, .6)


def arabesque(w, h, base, gold=(.93, .68, .32)):
    """a blue liner with a gold pattern: the picture, and where it is foil"""
    L = Lace(w, h, True); s = w / 4
    for i in range(5):
        for j in range(int(h / s * 1.2) + 2):
            c = ((i + .5 * (j % 2)) * s, j * s * .82); L.daisy(c, s * .20, .3 * j, 7, 8)
            for k in range(4): a = math.pi / 4 + k * math.pi / 2; p = (c[0] + s * .22 * math.cos(a), c[1] + s * .22 * math.sin(a)); L.leaf(p, a, s * .30, .42, 6, .2 * (-1) ** k); L.curl(p, a + 1.1, s * .30, 1, 6, 1.1)
    m = Image.fromarray(np.uint8(np.clip((np.asarray(L.A, np.float32) - 215) * 7, 0, 255))); im = Image.new("RGB", (w, h), tuple(int(255 * c ** (1 / 2.2)) for c in base)); im.paste(tuple(int(255 * c ** (1 / 2.2)) for c in gold), mask=m); return im, m


def royal():
    """midnight blue and a wax seal: it cracks in two and the lining is gold"""
    daylight(140, 44, 5.4, (1, .92, .80)); branch_shadow((-.16, .17), -.35, 12, .06, .020); table(scanned("Marble", "marble_01", .55, (1, .96, .90), .6, 1.35, 1.0, (.22, .34), .03, .0005)); look(.192, .014)
    blue = stock("Blue", (.010, .021, .072), .55, rough=.72); im, m = arabesque(2048, 1448, (.009, .019, .065)); lin = printed("Liner", im, .7, gold=m); w, h = .164, .118; c = (0, -.048 if OPEN else 0); e = .0042
    tip = envelope(c, w, h, blue, blue, 1 if OPEN else 0, tip=.86 if OPEN else .62, liner=lin)
    if not OPEN:
        y1 = h / 2; L = h * .62                                           # a hair of gold along the flap
        for s in (-1, 1): a, b = Vector((s * (w / 2 - .012), y1 - .0045, .0057)), Vector((s * .0125, y1 - L + .0125, .0057)); d = (b - a).normalized(); n = Vector((-d.y, d.x, 0)) * .00032; sheet("Line", [tuple((a - n).xy), tuple((b - n).xy), tuple((b + n).xy), tuple((a + n).xy)], .0057, GOLD, .0001)
        seal((0, y1 - L + .006, .0054), .0165, (.72, .44, .15), rough=.30, gilt=(.97, .70, .33))
    else:
        cream = stock("Card", (.965, .94, .88), .5); sheet("Edge", rect(-.0745, -.080, .0745, .0725, .001), .0025, GOLD, .0008); sheet("Card", rect(-.0737, -.080, .0737, .0717, .001), .0027, cream, .0004); ink = principled("Ink", (.016, .032, .105), .6)[0]
        words("together with their families", ITAL, .0078, (0, .059, .0029), ink); words("Ana & Boris", CORM, .0285, (0, .038, .0029), GOLD); words("12 June 2027", ITAL, .0092, (0, .018, .0029), ink)
        a, b = seal((.046, -.134, .0006), .0165, (.72, .44, .15), rough=.30, gilt=(.97, .70, .33), crack=.0001); a.location += Vector((-.006, .006, 0)); a.rotation_euler.z = .25; b.location += Vector((.005, -.007, 0)); b.rotation_euler.z = -.30
        for k in range(26): t = q.uniform(0, 6.28); d = abs(q.normal(0, .020)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=q.uniform(.0004, .0012), location=(.046 + d * math.cos(t), -.134 + d * math.sin(t), .0006)); o = bpy.context.active_object; o.scale = (1, q.uniform(.5, 1), .5); o.data.materials.append(a.data.materials[0])


def post_front(W=2460, H=1680):
    """an airmail envelope's face: the striped edge, the address by hand, the postmark"""
    im = Image.new("RGB", (W, H), (240, 232, 214)); d = ImageDraw.Draw(im); b = 74; p = 130; k = 0
    for x in range(-H, W + H, p): d.polygon([(x, 0), (x + p * .46, 0), (x + p * .46 - H * .5, H), (x - H * .5, H)], fill=((178, 42, 40), (32, 62, 120))[k % 2]); k += 1
    d.rectangle((b, b, W - b, H - b), fill=(240, 232, 214)); S = lambda f, s: ImageFont.truetype(os.path.join(FONTS, f + ".ttf"), s); ink = (24, 34, 74); layer = Image.new("RGBA", (W, H)); t = ImageDraw.Draw(layer)
    for s, f, z, y in (("For Elena & Martin", "pinyon-script-400-normal", 236, 860), ("come and celebrate with us", ITAL, 104, 1090), ("Villa Ariana, Sofia", ITAL, 104, 1230)): t.text((W * .47, y), s, ink + (238,), S(f, z), anchor="mm")
    im.paste(layer, (0, 0), layer); d.rounded_rectangle((170, 180, 610, 330), 16, outline=(32, 62, 120), width=8); d.text((390, 255), "PAR AVION", (32, 62, 120), S("jost-400-normal", 78), anchor="mm"); return im


def postmark(r=420):
    im = Image.new("L", (r * 5, r * 2 + 40), 0); d = ImageDraw.Draw(im); c = (r + 20, r + 20)
    for k, w in ((r, 12), (r * .62, 8)): d.ellipse((c[0] - k, c[1] - k, c[0] + k, c[1] + k), outline=255, width=w)
    f = ImageFont.truetype(os.path.join(FONTS, "jost-400-normal.ttf"), 96); s = "ANA & BORIS  ·  SOFIA  ·  "
    for i, ch in enumerate(s): a = -math.pi / 2 + 2 * math.pi * i / len(s); g = Image.new("L", (160, 160), 0); ImageDraw.Draw(g).text((80, 80), ch, 255, f, anchor="mm"); g = g.rotate(-math.degrees(a) - 90, Image.BICUBIC); R = r * .81; im.paste(255, (int(c[0] + R * math.cos(a)) - 80, int(c[1] + R * math.sin(a)) - 80), g)
    F = ImageFont.truetype(os.path.join(FONTS, "jost-400-normal.ttf"), 118); d.text((c[0], c[1] - 62), "12 JUN", 255, F, anchor="mm"); d.text((c[0], c[1] + 66), "2027", 255, F, anchor="mm")
    for k in range(5): y = c[1] - r * .62 + k * r * .31; d.line([(c[0] + r + 30 + x, y + 22 * math.sin(x / 75)) for x in range(0, int(r * 2.7), 8)], fill=255, width=13)
    a = np.asarray(im, np.float32) * np.clip(.80 + .30 * gaussian_filter(q.standard_normal(im.size[::-1]), 3) * 6, .15, 1); return Image.merge("RGBA", [Image.new("L", im.size, v) for v in (26, 26, 36)] + [Image.fromarray(np.uint8(np.clip(a * .86, 0, 255)))])


def stamp(at, turn):
    """a stamp of our own: the white island from Aegean, with a perforated edge"""
    w, h, n = .0295, .0360, 11; r = w / n / 2.9; P = []
    for (ax, ay), (bx, by), m in (((-w / 2, -h / 2), (w / 2, -h / 2), n), ((w / 2, -h / 2), (w / 2, h / 2), 13), ((w / 2, h / 2), (-w / 2, h / 2), n), ((-w / 2, h / 2), (-w / 2, -h / 2), 13)):
        d = Vector((bx - ax, by - ay)); L = d.length; d /= L; nn = Vector((-d.y, d.x)); 
        for i in range(m): c = Vector((ax, ay)) + d * L * (i + .5) / m; P += [tuple(c + d * -r * math.cos(t) + nn * r * math.sin(t)) for t in np.linspace(0, math.pi, 7)]
    W, H = 885, 1080; pic = Image.open(STAMP).convert("RGB"); k = (W - 130) / (H - 300); pw = int(pic.height * k); x = int(pic.width * .62 - pw / 2); pic = pic.crop((x, 0, x + pw, pic.height)).resize((W - 130, H - 300), Image.LANCZOS)
    im = Image.new("RGB", (W, H), (246, 242, 232)); im.paste(pic, (65, 65)); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(FONTS, "cormorant-garamond-300-normal.ttf"), 128); d.text((W / 2, H - 120), "Ana & Boris", (28, 52, 104), f, anchor="mm"); o = sheet("Stamp", P, 0, printed("Stamp", im, .5), .00012); o.location = at; o.rotation_euler.z = turn; return o


def post():
    """a love letter that came by air: slit along the top with a brass knife"""
    daylight(128, 36, 5.6, (1, .87, .68)); branch_shadow((-.15, .20), -.5, 14, .05, .016, az=128, el=36); table(scanned("Desk", "walnut_veneer_02", .5, (1.0, .78, .56), 1.1, 1.0, 1.1, (.32, .5), .12, .0006, rot=(0, 0, 90))); look(.194, .008)
    w, h = .164, .112; cy = -.044 if OPEN else .0; face = printed("Face", post_front(), .8); plain = stock("Plain", (.90, .84, .72), .5); B = (-w / 2, cy - h / 2, w / 2, cy + h / 2); brassy = brass("Knife", (.86, .62, .30), .20, False)
    sheet("Back", rect(*B, .0015), .0006, plain)
    if OPEN:
        n = 80; x = np.linspace(-w / 2, w / 2, n); torn = [(float(u), cy + h / 2 - .0012 + .0006 * math.sin(u * 700) + float(q.normal(0, .0003))) for u in x[::-1]]; sheet("Face", [(-w / 2, cy - h / 2), (w / 2, cy - h / 2)] + torn, .0046, face, box=B)
        sheet("Letter", rect(-.076, -.070, .076, .118, .001), .0026, stock("Letter", (.965, .945, .89), .8), .0005); ink = principled("Ink", (.022, .035, .12), .6)[0]
        for s, f, z, y in (("Dear Elena & Martin,", SCRIPT, .0130, .099), ("we are getting married,", ITAL, .0098, .080), ("and we would love you there.", ITAL, .0098, .067), ("Ana & Boris", SCRIPT, .0215, .040)): words(s, f, z, (0, y, .0028), ink)
    else: sheet("Face", rect(*B, .0015), .0046, face, box=B)
    zt = .0049; stamp((.060, cy + .031, zt), math.radians(-3.5)); pm = postmark(); o = sheet("Mark", [(-.0385, -.0156), (.0385, -.0156), (.0385, .0156), (-.0385, .0156)], 0, printed("Mark", pm, .8, True), .00002); o.location = (.044, cy + .031, zt + .00035); o.rotation_euler.z = math.radians(8)
    t, v = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, 2 * np.pi, 41), indexing="ij"); L = .148; half = np.where(t < .70, .0066 * np.sqrt(np.clip(1 - (1 - t / .70) ** 2.6, 0, 1)) + .0001, .0050 - .0018 * np.sin((t - .70) / .30 * 9.4) * (t > .72)) * np.clip((1.0 - t) / .016, 0, 1) ** .5; deep = np.where(t < .70, .0011, .0011 + .0026 * np.clip((t - .70) / .05, 0, 1)) * np.clip((1.0 - t) / .016, 0, 1) ** .5
    K = grid("Knife", np.stack([t * L, half * np.cos(v), .0040 + deep * np.sin(v)], -1), brassy); K.location = (-.070, -.136, 0) if not OPEN else (-.072, -.131, 0); K.rotation_euler.z = .09 if not OPEN else -.06
    lav = [thin("Lv", (.42, .30, .66), .2), thin("Lv2", (.56, .44, .78), .2)]; st = principled("Stalk", (.30, .38, .22), .8)[0]
    for s in range(4):
        a = 1.05 + s * .13; x0, y0 = -.080 + s * .010, .078 - s * .003; P = [(x0 + .085 * u * math.cos(a), y0 + .085 * u * math.sin(a), .0016 + .002 * s + .003 * u) for u in np.linspace(0, 1, 30)]; tube("stalk", P, .0006, st)
        for k in range(46): u = .45 + .55 * k / 46; c = P[int(u * 29)]; leaf(c, a + q.uniform(-1.2, 1.2), q.uniform(.004, .0062), .0026, lav[k % 2], q.uniform(0, 1.0), .4, .2)


def papercut(W=1000, H=3000):
    """one door cut out of paper: a rose vine in a frame"""
    L = Lace(W, H); b = 46; t = np.linspace(0, 1, 260); S = np.array([(W * .5 + W * .25 * math.sin(u * 12.6 + .4), H - 70 - (H - 140) * u) for u in t]); L.cord(S, 20); g = np.gradient(S, axis=0); g = np.arctan2(g[:, 1], g[:, 0]); R = [(.13, 165), (.38, 178), (.62, 170), (.86, 150)]
    for k in range(30):
        i = int(8 + k * 8.4); s = 1 if k % 2 else -1; near = min(abs(t[i] - r[0]) for r in R)
        if near > .05: L.leaf(S[i], g[i] + s * .95, 250 + 40 * math.sin(k), .46, 12, -.2 * s)
        if k % 3 == 0: L.curl(S[i], g[i] - s * .9, 200, -s, 12, 1.15)
    for u, r in R: i = int(u * 259); L.a.ellipse((S[i][0] - r, S[i][1] - r, S[i][0] + r, S[i][1] + r), 0); L.rose(tuple(S[i]), r, u * 9, 10)
    d = L.a
    for k in (0, 1): e = k * 78; d.rectangle((e, e, W - 1 - e, H - 1 - e), outline=255, width=b if not k else 12)
    for y in range(60, H, 92): [d.ellipse((x - 21, y - 21, x + 21, y + 21), 255) for x in (64, W - 64)]
    for x in range(64, W, 87): [d.ellipse((x - 21, y - 21, x + 21, y + 21), 255) for y in (64, H - 64)]
    m = np.clip((np.asarray(L.A, np.float32) - 222) * 9, 0, 255); m = np.uint8(gaussian_filter(m, .8)); return Image.merge("RGBA", [Image.new("L", (W, H), 250), Image.new("L", (W, H), 246), Image.new("L", (W, H), 238), Image.fromarray(m)])


def lace():
    """two doors of cut paper: they swing open and their shadows slide off the names"""
    daylight(142, 50, 5.6, (1, .90, .76), amb=.5); branch_shadow((.10, .22), -2.5, 12, .05, .018, az=142, el=50); table(scanned("Blush", "rough_linen", .34, (1.0, .60, .48), .0, 1.35, 1.0, (.8, .95), .7, .0012)); look(.222 if OPEN else .190, 0)
    rose = stock("Rose", (.72, .30, .28), .5); w, h = .126, .190; cut = papercut(); doors = [printed("DoorL", cut, .8, True), printed("DoorR", cut.transpose(Image.FLIP_LEFT_RIGHT), .8, True)]; cream = stock("Card", (.97, .945, .90), .5)
    sheet("Folder", rect(-w / 2 - .001, -h / 2 - .001, w / 2 + .001, h / 2 + .001, .001), .0012, cream, .0010); sheet("Card", rect(-w / 2 + .006, -h / 2 + .006, w / 2 - .006, h / 2 - .006, .001), .0024, rose, .0009)
    for s, f, z, y in (("together with their families", ITAL, .0078, .060), ("Ana", CORM, .036, .032), ("&", ITAL, .018, .006), ("Boris", CORM, .036, -.020), ("12 June 2027", ITAL, .0100, -.056)): words(s, f, z, (0, y, .0026), GOLD)
    up = math.radians(138 if OPEN else 3)
    for s, m in ((-1, doors[0]), (1, doors[1])):
        n = 60; ln = w / 2 - .0004; V = np.linspace(0, 1, n); a = up * (1 if s < 0 else .86) + math.radians(12 if OPEN else 0) * (V - .5); X = np.r_[0, np.cumsum(np.cos(a[1:]) * ln / (n - 1))]; Z = np.r_[0, np.cumsum(np.sin(a[1:]) * ln / (n - 1))]; U = V if s < 0 else V
        P = np.stack([np.broadcast_to((s * w / 2 - s * X)[None], (40, n)), np.broadcast_to(np.linspace(-h / 2, h / 2, 40)[:, None], (40, n)), np.broadcast_to((.0036 + Z)[None], (40, n))], -1); grid("Door", P if s < 0 else P[:, ::-1], m, .0003)
    if not OPEN:
        silk = shiny("Silk", (.80, .42, .38), .45); x = np.linspace(-w / 2 - .003, w / 2 + .003, 60); ribbon(np.c_[x, 0 * x - .004, .0088 - .0078 * (np.abs(x) > w / 2 + .0006)], .009, silk); t = np.linspace(0, 1, 60); S = np.sin(np.pi * t)
        for s in (-1, 1): loop(s, .029, -.004, .006, .0120, .0050, .0135, silk); u = np.linspace(0, 1, 60); ribbon(np.c_[s * (.002 + .016 * u + .005 * np.sin(u * 4)), -.006 - .060 * u, .0098 + .0015 * np.sin(u * 6 + s) ** 2], .009 * np.clip(.4 + 2 * u, 0, 1), silk, seed=s + 3)
        a, v = np.meshgrid(np.linspace(0, np.pi, 24), np.linspace(-1, 1, 20), indexing="ij"); grid("knot", np.stack([v * .0036, -.004 - .0050 * np.cos(a), .0095 + .0056 * np.sin(a)], -1), silk)


os.makedirs(OUT, exist_ok=True); {"olive": olive, "vellum": vellum_, "royal": royal, "post": post, "lace": lace}[KIND](); render_still(os.path.join(OUT, f"{KIND}-{STATE}{'-test' if TEST else ''}.png"))
