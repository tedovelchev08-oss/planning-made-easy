"""Six ideas as photographs: All In (table, wheel, case) and The Crossing (desk, sea, bottle). Pictures to choose from,
not parts of a page. Metres throughout, so blur and light fall off as they would for a real camera.
  blender -b --python-use-system-env -P six_scenes.py -- <scene> <out dir> [test]"""
import math, os, random, sys
import numpy as np
import bpy, mathutils
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "concepts"))
from common import *
import common as C
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter

A = sys.argv[sys.argv.index("--") + 1:]
SCENE, OUT, TEST = A[0], A[1], "test" in A
JOST = C.FONTS + "jost-400-normal.ttf"
random.seed(4); rng = np.random.default_rng(4)
TMP = os.path.join(OUT, "tex"); os.makedirs(TMP, exist_ok=True)


# ---------------------------------------------------------------- helpers
def sky(hdr, strength, turn=0, seen=True, tint=(1, 1, 1)):
    w = bpy.context.scene.world; n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(turn))
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(C.LIBRARY, "hdris", hdr + "_2k.hdr"))
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1; mx.inputs["B"].default_value = (*tint, 1)
    l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], e.inputs["Vector"]); l.new(e.outputs["Color"], mx.inputs["A"]); l.new(mx.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength; w.cycles_visibility.camera = seen


def load(model, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, only=None):
    f = os.path.join(C.LIBRARY, "models", model, model + "_2k.blend")
    with bpy.data.libraries.load(f) as (s, t):
        t.objects = [o for o in s.objects if only is None or any(k in o for k in only)]
    e = bpy.data.objects.new(model, None); bpy.context.scene.collection.objects.link(e); got = {}
    for o in t.objects:
        if o is None or "stash" in o.name: continue
        bpy.context.scene.collection.objects.link(o); got[o.name] = o
    for o in got.values():
        if o.parent is None or o.parent.name not in got: o.parent = e
    e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (scale,) * 3
    bpy.context.view_layer.update(); return e, got


def mesh(name, verts, faces, mat=None, uvs=None, smooth=True, sharp=35):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if uvs is not None:
        lay = me.uv_layers.new(name="UV"); lay.data.foreach_set("uv", np.asarray(uvs, np.float32).ravel())
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def lathe(name, prof, mat=None, seg=160, sharp=35):
    """prof: (r, z) from one end to the other; UV u goes round, v along the profile"""
    P = np.asarray(prof, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; d /= d[-1]
    vs = [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for r, z in P for k in range(seg)]
    fs, uv = [], []
    for i in range(len(P) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg; fs.append((a, b, b + seg, a + seg)); u0, u1 = k / seg, (k + 1) / seg
            uv += [(u0, d[i]), (u1, d[i]), (u1, d[i + 1]), (u0, d[i + 1])]
    return mesh(name, vs, fs, mat, uv, True, sharp)


def rounded(pts, r=0.0008, n=4):
    """a profile with its corners rounded off, so edges catch the light"""
    P = [np.asarray(p, float) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a - b, c - b; lu, lv = np.hypot(*u), np.hypot(*v); k = min(r, lu * .45, lv * .45); p, q = b + u / lu * k, b + v / lv * k
        out += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in np.linspace(0, 1, n)]
    return [tuple(p) for p in out + [P[-1]]]


def box(name, size, loc, mat, bevel=0.002, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(a) for a in rot]); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat)
    b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 4; bpy.ops.object.shade_auto_smooth(angle=0.6); return o


def picture(name, im, data=False):
    p = os.path.join(TMP, name + ".png"); im.save(p); i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i


def noise(n, l, scale, detail=5, vec=None, lo=0, hi=1, a=.35, b=.65):
    z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = detail
    if vec is not None: l.new(vec, z.inputs["Vector"])
    m = n.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b; m.inputs["To Min"].default_value = lo; m.inputs["To Max"].default_value = hi
    l.new(z.outputs["Fac"], m.inputs["Value"]); return m.outputs["Result"]


def printed(name, img, span=None, foil=None, rough=(.45, .62), bump=0.05, wear=.12, grain=2500, coat=0.0):
    """a printed surface: a picture laid flat over the object (span = its size in metres) or by UV; foil = where it is metal"""
    m, n, l, b = principled(name, (1, 1, 1), .5); tc = n.new("ShaderNodeTexCoord"); v = tc.outputs["UV"]
    if span:
        mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / span[0], 1 / span[1], 1); mp.inputs["Location"].default_value = (.5, .5, 0); l.new(tc.outputs["Object"], mp.inputs["Vector"]); v = mp.outputs["Vector"]
    t = n.new("ShaderNodeTexImage"); t.image = img; t.extension = "EXTEND"; t.interpolation = "Cubic"; l.new(v, t.inputs["Vector"])
    geo = n.new("ShaderNodeObjectInfo"); ad = n.new("ShaderNodeVectorMath"); l.new(tc.outputs["Object"], ad.inputs[0]); l.new(geo.outputs["Location"], ad.inputs[1])
    d = noise(n, l, 160, 6, ad.outputs[0], 1 - wear, 1.0); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
    cc = n.new("ShaderNodeCombineColor"); [l.new(d, cc.inputs[i]) for i in range(3)]; l.new(t.outputs["Color"], mx.inputs["A"]); l.new(cc.outputs[0], mx.inputs["B"]); l.new(mx.outputs["Result"], b.inputs["Base Color"])
    r = noise(n, l, 300, 6, ad.outputs[0], *rough); l.new(r, b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .12
    if foil:
        f = n.new("ShaderNodeTexImage"); f.image = foil; f.extension = "EXTEND"; f.interpolation = "Cubic"; l.new(v, f.inputs["Vector"]); l.new(f.outputs["Color"], b.inputs["Metallic"])
        rm = n.new("ShaderNodeMix"); l.new(f.outputs["Color"], rm.inputs["Factor"]); l.new(r, rm.inputs["A"]); rm.inputs["B"].default_value = .24; l.new(rm.outputs["Result"], b.inputs["Roughness"])
    z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = grain; z.inputs["Detail"].default_value = 3; l.new(tc.outputs["Object"], z.inputs["Vector"]); bump_from(n, l, b, z.outputs["Fac"], bump * 4, .00012)
    return m


def glass(name="Glass", tint=(1, 1, 1), ior=1.5, rough=0.0):
    """clear glass that lets light through to what stands behind it"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"])
    g = n.new("ShaderNodeBsdfGlass"); g.inputs["Color"].default_value = (*tint, 1); g.inputs["IOR"].default_value = ior; g.inputs["Roughness"].default_value = rough
    t = n.new("ShaderNodeBsdfTransparent"); t.inputs["Color"].default_value = (*[c * .92 for c in tint], 1); p = n.new("ShaderNodeLightPath"); x = n.new("ShaderNodeMixShader")
    l.new(p.outputs["Is Shadow Ray"], x.inputs["Fac"]); l.new(g.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m


def glow(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = strength; return m


def ball(loc, r, mat, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.active_object; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o


def lamp(name, loc, target, watts, color, r=.03, angle=60, blend=.6):
    L = bpy.data.lights.new(name, "SPOT"); L.energy = watts; L.color = color; L.shadow_soft_size = r; L.spot_size = math.radians(angle); L.spot_blend = blend
    o = bpy.data.objects.new(name, L); o.location = loc; bpy.context.scene.collection.objects.link(o); aim(o, target); return o


def point(loc, watts, color, r=.01):
    L = bpy.data.lights.new("p", "POINT"); L.energy = watts; L.color = color; L.shadow_soft_size = r; o = bpy.data.objects.new("p", L); o.location = loc; bpy.context.scene.collection.objects.link(o); return o


def font(p, s): return ImageFont.truetype(p, int(s))
def centre(d, xy, t, f, fill): d.text(xy, t, font=f, fill=fill, anchor="mm")


def heart(cx, cy, s, n=120):
    t = np.linspace(0, 2 * np.pi, n); return [(cx + s * x / 17, cy - s * y / 17) for x, y in zip(16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))]


def dust(area_, z, count, size=(.00008, .00035), mat=None):
    """specks and lint: a clean table is what gives a render away"""
    m = mat or principled("dust", (.8, .76, .68), .9)[0]; x0, x1, y0, y1 = area_; V, F = [], []
    for _ in range(count):
        x, y, s, a = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(*size), rng.uniform(0, 6.3); L = s * rng.choice([1, 1, 1, 5]); i = len(V); c, q = math.cos(a), math.sin(a)
        V += [(x + c * L * u - q * s * w, y + q * L * u + c * s * w, z + s * .5 + s * h) for u, w, h in ((-1, -1, 0), (1, -1, .4), (1, 1, 0), (-1, 1, .4))]; F.append((i, i + 1, i + 2, i + 3))
    return mesh("dust", V, F, m, None, False)


# ---------------------------------------------------------------- chips, cards, felt
CHIP_R, CHIP_T = .0195, .0034; PLAIN = False                                    # PLAIN: a heart where the initials go, for the page


def chip_mesh(kind):
    S = 1200; body, spot, ink = {"oxblood": ((104, 14, 22), (236, 224, 200), (120, 18, 26)), "black": ((22, 20, 20), (201, 158, 84), (28, 24, 22)), "green": ((16, 66, 48), (238, 228, 206), (18, 70, 52)), "ivory": ((230, 218, 194), (112, 16, 24), (112, 16, 24))}[kind]
    im = Image.new("RGB", (S, S), body); d = ImageDraw.Draw(im); foil = Image.new("L", (S, S), 0); fd = ImageDraw.Draw(foil); c = S / 2; big = (-S, -S, 2 * S, 2 * S)
    for k in range(6):
        a = k * 60; d.pieslice(big, a - 12, a + 12, fill=spot); d.pieslice(big, a - 3.4, a + 3.4, fill=body)
    R = S * .355; d.ellipse((c - R, c - R, c + R, c + R), fill=body)
    for q in range(48):                                                          # the mould's little pattern round the edge of the inlay
        a = q / 48 * 2 * math.pi; x, y = c + math.cos(a) * S * .335, c + math.sin(a) * S * .335; e = [(x + math.cos(a + t) * w, y + math.sin(a + t) * w) for t, w in ((0, 14), (math.pi / 2, 7), (math.pi, 14), (-math.pi / 2, 7))]; d.polygon(e, fill=tuple(int(v * .55) for v in body))
    R = S * .305; d.ellipse((c - R, c - R, c + R, c + R), fill=(240, 230, 208)); gold = (222, 168, 82)
    for R, w in ((S * .305, 11), (S * .272, 4)):
        for dd, col in ((d, gold), (fd, 255)): dd.ellipse((c - R, c - R, c + R, c + R), outline=col, width=w)
    f = font(C.BODONI, S * .20)
    for dd, col in ((d, gold), (fd, 255)): dd.polygon(heart(c, c - 6, S * .13), fill=col) if PLAIN else centre(dd, (c, c - 8), "A&B", f, col)
    f2 = font(JOST, S * .042); PLAIN or centre(d, (c, c - S * .165), "ALL IN", f2, ink); PLAIN or centre(d, (c, c + S * .16), "12 . 06 . 27", f2, ink)
    m = printed("chip-" + kind, picture("chip-" + kind, im), (CHIP_R * 2, CHIP_R * 2), picture("chipf-" + kind, foil, True), (.38, .62), .10, .22)
    r, t = CHIP_R, CHIP_T; o = lathe("chip-" + kind, rounded([(0.00001, 0), (r * .62, 0), (r * .64, .0002), (r, .0002), (r, t - .0002), (r * .64, t - .0002), (r * .62, t - .00035), (0.00001, t - .00035)], .0005), m, 96); me = o.data
    bpy.data.objects.remove(o); return me


CHIPS = {}


def chip(kind, loc, turn=None, tilt=(0, 0)):
    if kind not in CHIPS: CHIPS[kind] = chip_mesh(kind)
    o = bpy.data.objects.new("chip", CHIPS[kind]); o.location = loc; o.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), rng.uniform(0, 6.3) if turn is None else math.radians(turn)); bpy.context.scene.collection.objects.link(o); return o


def stack(x, y, kinds, z=0.0, loose=.0006):
    for i, k in enumerate(kinds): chip(k, (x + rng.normal(0, loose), y + rng.normal(0, loose), z + i * CHIP_T))


def card_face(rank, name, initial):
    W, H = 1260, 1760; im = Image.new("RGB", (W, H), (244, 238, 224)); d = ImageDraw.Draw(im); red, gold = (104, 2, 12), (150, 90, 18); f = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(f)
    d.rounded_rectangle((180, 150, W - 180, H - 150), 26, outline=red, width=5); d.rounded_rectangle((196, 166, W - 196, H - 166), 18, outline=gold, width=9); fd.rounded_rectangle((196, 166, W - 196, H - 166), 18, outline=255, width=9)
    t = np.linspace(0, 2 * np.pi, 6000); cx, cy = W / 2, H / 2
    for k in range(9):                                                            # engine-turned rosettes, as on real card backs and banknotes
        for (base, amp, lobes, col) in ((345, 38, 18, red), (288, 26, 24, gold)):
            r = base + amp * np.sin(lobes * t + k * 2 * np.pi / 9) + 12 * np.cos(6 * t); p = list(zip(cx + r * np.cos(t), cy + r * np.sin(t) * 1.28)); d.line(p, fill=col, width=4)
    R = 250; d.ellipse((cx - R, cy - R * 1.28, cx + R, cy + R * 1.28), fill=(244, 238, 224), outline=red, width=4)
    d.polygon(heart(cx, cy - 6, 205), fill=red); centre(d, (cx, cy - 18), initial, font(C.BODONI, 250), (247, 232, 200))
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(top); centre(q, (cx, 292), name, font(C.CORM_I, 235), (*red, 255)); centre(q, (98, 150), rank, font(C.BODONI, 190), (*red, 255)); q.polygon(heart(98, 300, 52), fill=(*red, 255))
    im.paste(top, (0, 0), top); top = top.rotate(180); im.paste(top, (0, 0), top); return im, f


def play_card(rank, name, initial, loc, rot):
    w, h, r = .063, .088, .0035; pts = [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a), 0) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + k * 9) for k in range(11)]]
    im, f = card_face(rank, name, initial); m = printed("card" + rank, picture("card" + rank, im), (w, h), picture("cardf" + rank, f, True), (.30, .42), .05, .05, 5200, .25)
    o = mesh("card", pts, [tuple(range(len(pts)))], m, None, False); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .00032; s.offset = -1; o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o


def felt(tint, size=(1.4, 1.6), line=None, hairs=True, centre_=(0, .25)):
    """wool baize: a scanned cloth, a sheen, and in front of the lens real standing fibres"""
    m = scanned("Felt", "polar_fleece", .10, tint, 0.0, 1.0, 1.0, (.92, 1.0), .35, .0004); n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .35; b.inputs["Sheen Roughness"].default_value = .4; b.inputs["Sheen Tint"].default_value = (*[min(1, c * 5) for c in tint], 1); b.inputs["Specular IOR Level"].default_value = .1
    if line:
        base = b.inputs["Base Color"].links[0].from_socket; mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; tc = n.new("ShaderNodeTexCoord"); vm = n.new("ShaderNodeVectorMath"); vm.operation = "DISTANCE"; vm.inputs[1].default_value = (line[0], line[1], 0); l.new(tc.outputs["Object"], vm.inputs[0]); fac = None
        for r in line[2:]:
            s = n.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = r; ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; lt = n.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .0016
            l.new(vm.outputs["Value"], s.inputs[0]); l.new(s.outputs[0], ab.inputs[0]); l.new(ab.outputs[0], lt.inputs[0])
            if fac: a = n.new("ShaderNodeMath"); a.operation = "MAXIMUM"; l.new(fac, a.inputs[0]); l.new(lt.outputs[0], a.inputs[1]); fac = a.outputs[0]
            else: fac = lt.outputs[0]
        l.new(fac, mx.inputs["Factor"]); l.new(base, mx.inputs["A"]); mx.inputs["B"].default_value = (.62, .44, .19, 1); l.new(mx.outputs["Result"], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); g = bpy.context.active_object; g.scale = (*size, 1); bpy.ops.object.transform_apply(scale=True); g.data.materials.append(m); g.location = (centre_[0], centre_[1], 0)
    if hairs:
        k = (60000 if TEST else 260000) * (3 if SPREAD else 1); x, y = rng.uniform(-.13, .13, k), rng.uniform(-.17, .16, k)
        if SPREAD:                                                               # a wide view sees where the fibres stop: let them thin out instead
            q = np.arange(k) % 5 > 0; x = np.where(q, rng.normal(0, .19, k), x); y = np.where(q, rng.normal(.02, .17, k), y)
        a = rng.uniform(0, 6.28, k); L = rng.uniform(.0004, .0014, k); up = rng.uniform(.1, .7, k); w = .000011
        dx, dy = np.cos(a) * L, np.sin(a) * L; px, py = -np.sin(a) * w, np.cos(a) * w; z = L * up
        V = np.stack([np.c_[x - px, y - py, 0 * x], np.c_[x + px, y + py, 0 * x], np.c_[x + dx * .6 + px, y + dy * .6 + py, z], np.c_[x + dx, y + dy, z * .7]], 1).reshape(-1, 3); F = np.arange(4 * k).reshape(-1, 4)
        hm, _, _, hb = principled("fibre", tuple(min(1, c * 1.5) for c in tint), .9); mesh("fibres", V.tolist(), F.tolist(), hm, None, False)
    return g


def bokeh(n, x, y, z, r=(.02, .05), power=(8, 40)):
    for i in range(n):
        c = random.choice([(1, .55, .2), (1, .68, .34), (1, .42, .16), (1, .8, .55)]); ball((rng.uniform(*x), rng.uniform(*y), rng.uniform(*z)), rng.uniform(*r), glow("b%d" % i, c, rng.uniform(*power) * .12), 16)


# ---------------------------------------------------------------- the scenes
SPREAD, TURN = False, 150


def table_bare():
    """the table before the deal: felt, stacks, lamp and the room"""
    sky("warm_bar", .10, TURN, True, (1, .72, .5)); felt((.016, .098, .058), (1.6, 1.9), (0, .62, .60, .607)); d = .0
    stack(.040, .030, ["black", "black", "oxblood", "oxblood", "ivory", "oxblood", "black", "green", "oxblood", "black", "oxblood", "oxblood", "ivory"]); stack(-.006, .058, ["green"] * 3 + ["ivory", "green", "oxblood", "oxblood", "black"] + ["oxblood"] * 9)
    stack(-.052, .046, ["oxblood", "black", "ivory", "oxblood", "green", "oxblood", "black", "oxblood"]); stack(.079, .020, ["oxblood", "ivory", "black", "oxblood", "oxblood", "green", "ivory", "black", "oxblood", "black"]); stack(-.080, -.012, ["black", "ivory", "oxblood", "oxblood"])
    dust((-.12, .12, -.15, .1), .0003, 260)
    b = brass("shade", (.70, .46, .20), .22, False); s = lathe("shade", [(.02, .62), (.03, .60), (.05, .565), (.10, .51), (.135, .455), (.137, .45), (.133, .45), (.095, .505), (.045, .56)], b); s.location = (.16, 1.55, -.02); s.scale = (1.35, 1.35, 1); ball((.16, 1.55, .435), .05, glow("bulb", (1, .60, .26), 30)); lamp("pendant", (.16, 1.55, .42), (.16, 1.5, 0), 9, (1, .66, .34), .05, 120, 1); lathe("cord", [(.002, 1.6), (.002, .5)], principled("cord", (.01, .01, .01), .6)[0], 12).location = (.16, 1.55, 0)
    lamp("key", (-.16, .12, .62), (0, .0, .02), 9.5, (1, .76, .50), .03, 40, 1.0); area("face", (.22, -.42, .34), (0, 0, .04), (.16, .16), 2.0, (1, .84, .66)); area("rim", (.34, .42, .26), (0, .03, .03), (.05, .3), 2.4, (1, .60, .30))
    bokeh(46, (-1.6, 1.6), (2.2, 5), (.1, 1.5))


def table():
    table_bare()
    play_card("Q", "Ana", "A", (-.030, .0165, .0425), (71, 0, 9)); play_card("K", "Boris", "B", (.020, -.0005, .0418), (69, 0, -8))
    chip("ivory", (-.047, -.052, 0), 24); chip("oxblood", (-.028, -.066, 0), 70); chip("black", (.054, -.050, 0), 12); chip("oxblood", (.046, -.034, .0029), 95, (6, -7)); chip("green", (.005, -.105, 0), 40)
    camera((.010, -.42, .160), (.0, .02, .083), 57, 4.0, .418)


def wheel():
    ORDER = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]; RED = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
    sky("warm_bar", .16, 200, True, (1, .74, .52)); N = 37; at = ORDER.index(12); step = 360 / N
    wood = scanned("mahogany", "rosewood_veneer1", .30, (1.0, .50, .30), 1.05, .85, 1.25, (.22, .36), .05, .0002); wood.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .9; wood.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .04
    br = brass("wbrass", (.86, .60, .27), .16, False); lathe("bowl", rounded([(.268, .012), (.300, .030), (.372, .052), (.380, .080), (.392, .092), (.425, .094), (.436, .084), (.440, -.05)], .006, 8), wood, 256)
    for r, z in ((.268, .0135), (.3725, .0535)): lathe("ring", rounded([(r - .002, z - .003), (r - .002, z + .0012), (r + .002, z + .0022), (r + .002, z - .003)], .0008), br, 256)
    W, H = 37 * 260, 560; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); f = font(C.EBG, 250)
    for i, v in enumerate(ORDER):
        x = i * 260; d.rectangle((x, 0, x + 260, H), fill=(12, 84, 48) if v == 0 else (134, 14, 22) if v in RED else (13, 12, 12)); t = Image.new("L", (260, H), 0); centre(ImageDraw.Draw(t), (130, H / 2), str(v), f, 255); t = t.transpose(Image.FLIP_LEFT_RIGHT) if False else t; im.paste((240, 220, 176), (x, 0), t); d.rectangle((x - 4, 0, x + 4, H), fill=(196, 146, 66))
    nums = printed("nums", picture("nums", im), None, None, (.16, .28), .02, .06, 900, .6)
    rot = bpy.data.objects.new("rotor", None); bpy.context.scene.collection.objects.link(rot); parts = [lathe("numbers", [(.262, .0135), (.214, .0065)], nums, 37 * 8)]
    inner = Image.new("RGB", (37 * 40, 8)); dd = ImageDraw.Draw(inner)
    for i, v in enumerate(ORDER): dd.rectangle((i * 40, 0, i * 40 + 40, 8), fill=(10, 74, 42) if v == 0 else (112, 12, 18) if v in RED else (13, 12, 12))
    parts.append(lathe("pockets", rounded([(.214, .0065), (.2125, -.009), (.176, -.012), (.170, .010)], .003), printed("pk", picture("pk", inner), None, None, (.25, .4), .05, .1), 37 * 8))
    for r, z in ((.214, .0070), (.170, .0105)): parts.append(lathe("ring", rounded([(r - .0016, z - .003), (r - .0016, z + .001), (r + .0016, z + .0016), (r + .0016, z - .003)], .0006), br, 256))
    for i in range(N):
        a = math.radians(i * step); o = box("fret", (.044, .0011, .019), (math.cos(a) * .192, math.sin(a) * .192, -.0015), br, .0004); o.rotation_euler[2] = a; parts.append(o)
    parts += [lathe("cone", [(.170, .010), (.13, .021), (.08, .036), (.05, .046)], wood, 192), lathe("turret", rounded([(.056, .044), (.056, .050), (.040, .054), (.022, .062), (.016, .082), (.024, .090), (.024, .096), (.013, .104), (.011, .128), (.019, .139), (.019, .147), (.008, .156), (.0001, .160)], .003, 6), br, 128)]
    for k in range(4):
        a = math.radians(k * 90 + 38); o = lathe("arm", rounded([(.0001, 0), (.0042, .002), (.0042, .055), (.0085, .062), (.0085, .072), (.0001, .079)], .002, 6), br, 40); o.rotation_euler = (0, math.radians(82), a); o.location = (0, 0, .090); parts.append(o)
    for p in parts: p.parent = rot
    rot.rotation_euler[2] = math.radians(-90 - (at + .5) * step)
    for k in range(8):
        a = math.radians(k * 45 + 14); o = lathe("deflector", rounded([(.0001, .007), (.006, .003), (.0075, 0), (.0075, -.002)], .001), br, 4, 20); o.location = (math.cos(a) * .336, math.sin(a) * .336, .043); o.scale = (1, 2.0 if k % 2 else 1, 1); o.rotation_euler = (0, math.radians(-17), a)
    ball((.0022, -.196, .0005), .0092, principled("ivory", (.86, .82, .73), .16)[0], 64); dust((-.1, .1, -.26, -.2), .012, 30, (.00005, .00015))
    area("lamp", (-.45, .25, .75), (0, -.12, 0), (.16, .30), 9, (1, .76, .50)); area("strip", (.5, -.2, .35), (0, -.2, 0), (.06, .5), 5, (1, .62, .34)); area("front", (0, -.75, .5), (0, -.2, 0), (.3, .1), 3, (1, .84, .66))
    bokeh(50, (-2, 2), (2.5, 5.5), (-.1, 2.2), (.02, .06), (8, 36)); camera((.050, -.475, .205), (.0, -.105, .024), 50, 4.0, .335)


def case_():
    sky("wooden_lounge", .22, 60, True, (1, .78, .58)); top = scanned("desk", "black_walnut_veneer_01", .55, (.42, .28, .20), 1, .42, 1.2, (.22, .40), .1, .0003, rot=(0, 0, 90)); g = ground(top, 3)
    lea = scanned("leather", "brown_leather", .22, (.60, .25, .14), 1.2, .95, 1.15, (.34, .58), .55, .0007); vel = scanned("velvet", "velour_velvet", .09, (.16, .012, .022), .9, 1.0, 1.0, (.8, .95), .4, .0004); vb = vel.node_tree.nodes["Principled BSDF"]; vb.inputs["Sheen Weight"].default_value = .8; vb.inputs["Sheen Tint"].default_value = (.85, .16, .18, 1); vb.inputs["Sheen Roughness"].default_value = .35
    br = brass("cbrass", (.80, .55, .24), .24, False); w, h, z = .245, .185, .046
    for sx, sy, px, py in ((w, .008, 0, -h / 2), (w, .008, 0, h / 2), (.008, h, -w / 2, 0), (.008, h, w / 2, 0)): box("wall", (sx + .008 if sy < .01 else sx, sy, z), (px, py, z / 2), lea, .0028)
    box("base", (w, h, .005), (0, 0, .003), lea); nx, ny = 220, 300; rows = 4; pitch = .0425; x, y = np.meshgrid(np.linspace(-w / 2 + .004, w / 2 - .004, nx), np.linspace(-h / 2 + .004, h / 2 - .004, ny)); R = .0202; k = np.abs((y + pitch * rows / 2) % pitch - pitch / 2); zz = .040 - np.where(k < R, np.sqrt(np.maximum(R * R - k * k, 0)), 0) * ((np.abs(x) < .108) & (np.abs(y) < pitch * rows / 2)); zz = gaussian_filter(zz, 1.1)
    V = np.c_[x.ravel(), y.ravel(), zz.ravel()].tolist(); F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; mesh("tray", V, F, vel)
    kinds = ["oxblood", "black", "ivory", "green"]
    for r in range(rows):
        yy = -pitch * rows / 2 + pitch * (r + .5); xx = -.1065; gap = .034 if r == 0 else 0
        while xx < .1035 - gap: chip(kinds[(r + (1 if xx > 0 else 0)) % 4] if r != 1 else "black", (xx, yy, .0402 + rng.normal(0, .0002)), None).rotation_mode = "ZYX"; bpy.context.scene.collection.objects[-1].rotation_euler = (0, math.radians(90 + rng.normal(0, .5)), rng.uniform(0, 6.3)); xx += CHIP_T + .00004
    lid = bpy.data.objects.new("lid", None); bpy.context.scene.collection.objects.link(lid); L = [box("lid", (w + .008, h + .008, .030), (0, h / 2, .015), lea, .006), box("lining", (w - .010, h - .010, .003), (0, h / 2, .0300), vel, .001)]
    W, H = 1800, 1320; m = np.zeros((H, W), np.float32); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); centre(d, (W / 2, H * .42), "Ana & Boris", font(C.CORM_I, 330), 255); centre(d, (W / 2, H * .66), "12 June 2027", font(C.EBG, 110), 255); d.rounded_rectangle((70, 70, W - 70, H - 70), 30, outline=255, width=7); d.rounded_rectangle((94, 94, W - 94, H - 94), 22, outline=255, width=3)
    n, l = vel.copy(), None; n.name = "foilvelvet"; nn, ll = n.node_tree.nodes, n.node_tree.links; t = nn.new("ShaderNodeTexImage"); t.image = picture("lidfoil", im, True); t.extension = "CLIP"; tc = nn.new("ShaderNodeTexCoord"); mp = nn.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / (w - .010), 1 / (h - .010), 1); mp.inputs["Location"].default_value = (.5, .5, 0); ll.new(tc.outputs["Object"], mp.inputs[0]); ll.new(mp.outputs[0], t.inputs[0])
    gf = nn.new("ShaderNodeBsdfPrincipled"); gf.inputs["Base Color"].default_value = (.93, .62, .25, 1); gf.inputs["Metallic"].default_value = 1; gf.inputs["Roughness"].default_value = .3; ms = nn.new("ShaderNodeMixShader"); ll.new(t.outputs["Color"], ms.inputs[0]); ll.new(nn["Principled BSDF"].outputs[0], ms.inputs[1]); ll.new(gf.outputs[0], ms.inputs[2]); ll.new(ms.outputs[0], nn["Material Output"].inputs[0]); L[1].data.materials[0] = n
    for o in L: o.parent = lid
    lid.location = (0, h / 2 + .004, z); lid.rotation_euler[0] = math.radians(74)
    for sx in (-.07, .07): box("hinge", (.028, .006, .010), (sx, h / 2 + .005, z), br, .001); box("latch", (.022, .004, .016), (sx, -h / 2 - .0055, z - .010), br, .0012); ball((sx, -h / 2 - .008, z - .010), .0022, br, 24)
    chip("oxblood", (-.030, -.150, 0), 20); chip("ivory", (.012, -.163, 0), 200); chip("black", (.034, -.150, .0031), 150, (7, 5)); dust((-.2, .2, -.25, -.09), 0, 90, (.00005, .00014))
    area("window", (-.55, -.05, .55), (0, 0, .04), (.32, .42), 9, (1, .86, .70)); area("warm", (.5, .35, .30), (0, .05, .08), (.08, .3), 4, (1, .62, .32)); area("lidlight", (.05, -.5, .62), (0, .12, .13), (.25, .12), 6, (1, .86, .68)); camera((.045, -.62, .36), (.004, -.002, .070), 47, 5.6, .60)


def chart_picture():
    W, H = 3000, 3900; old = Image.open(C.scan_file("Paper006", "color")).convert("L").resize((W, W)); p = np.tile(np.asarray(old, np.float32) / 255, (2, 1))[:H]; p = p / p.mean(); st = smooth_noise((H // 6, W // 6), 40, 3); st = np.asarray(Image.fromarray(st.astype(np.float32)).resize((W, H), Image.BICUBIC)); fine = np.asarray(Image.fromarray(smooth_noise((H // 3, W // 3), 5, 9).astype(np.float32)).resize((W, H), Image.BICUBIC)); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); e = np.minimum.reduce([xx, W - xx, yy, H - yy]); dark = 1 - .30 * np.exp(-(e + 40 * fine) / 170) - .045 * np.clip(st, -1, 2) - .02 * fine
    base = np.array([222, 196, 148], np.float32)[None, None] * (p * dark)[..., None] ** np.array([.8, 1.0, 1.35])
    s = 6; h = smooth_noise((H // s, W // s), 62, 41) + .45 * smooth_noise((H // s, W // s), 20, 7) + .12 * smooth_noise((H // s, W // s), 6, 8); gx = (np.mgrid[0:H // s, 0:W // s][1] / (W // s) - .5) * 2; gy = (np.mgrid[0:H // s, 0:W // s][0] / (H // s) - .5) * 2; h = h + 3.4 * gx ** 2 + .6 * gy - 1.5; h = np.asarray(Image.fromarray(h.astype(np.float32)).resize((W, H), Image.BICUBIC)); land = h > 0; ink = np.zeros((H, W), np.float32)
    from scipy.ndimage import distance_transform_edt as edt
    small = land[::3, ::3]; dist = np.asarray(Image.fromarray(edt(~small).astype(np.float32) * 3).resize((W, H), Image.BILINEAR)); din = np.asarray(Image.fromarray(edt(small).astype(np.float32) * 3).resize((W, H), Image.BILINEAR))
    ink = np.maximum(ink, np.exp(-((dist - 2) / 3.2) ** 2) + 0)
    for k, o in enumerate((12, 25, 40, 58, 80)): ink = np.maximum(ink, np.exp(-((dist - o) / 1.7) ** 2) * (.75 - .11 * k))        # the shore, echoed as engravers did
    hatch = (np.abs((xx * .5 + yy + 3 * fine) % 13 - 6.5) < 1.5) * np.exp(-din / 46) * land * .75; ink = np.maximum(ink, hatch)
    wash = np.exp(-dist / 90) * ~land * .24; col = base * (1 - wash[..., None] * np.array([.75, .36, .28])); col = col * (1 - (land * .07)[..., None] * np.array([.2, .7, 1.4])); im = Image.fromarray((255 * (1 - np.clip(ink, 0, 1))).astype(np.uint8)); d = ImageDraw.Draw(im, "L")
    cx, cy = W * .47, H * .60
    for k in range(32): a = k * math.pi / 16; d.line((cx, cy, cx + 5000 * math.cos(a), cy + 5000 * math.sin(a)), fill=178 if k % 4 else 140, width=2)
    r2 = random.Random(8); f = font(C.EBG_I, 46)
    for _ in range(420):
        x, y = r2.uniform(120, W - 120), r2.uniform(120, H - 120)
        if not land[int(y), int(x)] and dist[int(y), int(x)] > 95: d.text((x, y), str(r2.randint(4, 64)), font=f, fill=95, anchor="mm")
    d.ellipse((cx - 330, cy - 330, cx + 330, cy + 330), fill=255, outline=30, width=6)
    for r in (318, 262, 250): d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=40, width=4)
    for k in range(72): a = k * math.pi / 36; r = 285 if k % 2 else 262; d.line((cx + r * math.cos(a), cy + r * math.sin(a), cx + 318 * math.cos(a), cy + 318 * math.sin(a)), fill=40, width=5)
    for q, (R, hw) in enumerate(((150, .20), (190, .20), (245, .17))):
        for k in range({0: 8, 1: 4, 2: 4}[q]):
            a = k * math.pi / (4 if q == 0 else 2) + {0: math.pi / 8, 1: math.pi / 4, 2: 0}[q]
            for sgn, fill in ((1, 25), (-1, 246)): d.polygon([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a)), (cx + 62 * math.cos(a + sgn * .39), cy + 62 * math.sin(a + sgn * .39))], fill=fill, outline=25)
    for i, w in ((60, 7), (84, 3), (128, 3)): d.rectangle((i, i, W - i, H - i), outline=35, width=w)
    for k in range(0, 40, 2): d.rectangle((86, 128 + k * (H - 256) / 40, 126, 128 + (k + 1) * (H - 256) / 40), fill=35); d.rectangle((W - 126, 128 + k * (H - 256) / 40, W - 86, 128 + (k + 1) * (H - 256) / 40), fill=35)
    title = Image.new("L", (W, H), 0); q = ImageDraw.Draw(title)
    if PLAIN: q.rounded_rectangle((W * .10, H * .125, W * .90, H * .40), 200, fill=255)                                  # open sea, for the page to write on
    else: centre(q, (W * .455, H * .265), "Ana & Boris", font(C.EBG_I, 425), 255); centre(q, (W * .47, H * .362), "THE  CROSSING", font(C.EBG, 132), 255); centre(q, (W * .47, H * .405), "12 June 2027", font(C.EBG_I, 135), 255)
    clear = np.asarray(title.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255; i = np.asarray(im, np.float32) / 255; i = i + (1 - i) * np.clip(clear * 1.5, 0, 1) * .85
    if not PLAIN: i = np.minimum(i, 1 - np.asarray(title, np.float32) / 255 * .99)
    fade = .93 + .06 * np.clip(st, -1, 1) + .05 * fine; i = 1 - (1 - i) * np.clip(fade, .7, 1); inkc = np.array([30, 17, 10], np.float32); out = col * i[..., None] + inkc * (1 - i[..., None])
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); P = [(W * .30 + (W * .40) * t + 170 * math.sin(3.2 * t), H * .90 - H * .42 * t) for t in np.linspace(0, 1, 90)]
    for k in range(0, 88, 3): d.line(P[k:k + 3], fill=(142, 24, 26), width=13)
    return im


def wax(loc, r=.017, turn=0):
    """a pressed seal: the pool spills past the stamp unevenly, the letters stand up"""
    n = 360; x, y = np.meshgrid(np.linspace(-1.45, 1.45, n), np.linspace(-1.45, 1.45, n)); a, q = np.arctan2(y, x), np.hypot(x, y); edge = 1.20 + .06 * np.sin(3 * a + 1) + .05 * np.sin(5 * a + 2) + .035 * np.sin(8 * a); body = np.sqrt(np.clip(1 - np.clip((q - (edge - .24)) / .24, 0, 1) ** 2, 0, 1)); im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im); centre(d, (n / 2, n / 2 - 4), "A&B", font(C.CORM_I, n * .30), 255); t = gaussian_filter(np.asarray(im, np.float32)[::-1] / 255, 1.3)
    press = 1 / (1 + np.exp((q - .93) * 42)); z = body * .0042 * (1 - .42 * press) + press * (t * .0007 + .00045 * np.exp(-((q - .82) / .02) ** 2)) + body * .00012 * smooth_noise((n, n), 22, 5); idx = q < edge + .01; V = np.c_[(x * r).ravel(), (y * r).ravel(), z.ravel()]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1) if idx[j, i] and idx[j + 1, i + 1]]
    m, nn, l, b = principled("wax", (.30, .012, .018), .30); b.inputs["Subsurface Weight"].default_value = .15; b.inputs["Subsurface Radius"].default_value = (1, .1, .08); b.inputs["Subsurface Scale"].default_value = .002; b.inputs["Coat Weight"].default_value = .2; l.new(noise(nn, l, 400, 5, None, .24, .42), b.inputs["Roughness"]); o = mesh("wax", V.tolist(), F, m, None, True, 80); o.location = loc; o.rotation_euler[2] = math.radians(turn); return o


def candles(loc, turn, scale, watts):
    """the scanned candleholders, with a flame on each candle"""
    e, got = load("brass_candleholders", loc, (0, 0, turn), scale); fl = glow("flame", (1, .50, .16), 26)
    for o in got.values():
        if o.type != "MESH": continue
        q = np.array([o.matrix_world @ v.co for v in o.data.vertices]); top = q[q[:, 2] > q[:, 2].max() - .004].mean(0); print("CANDLE", o.name, top, q.min(0), q.max(0))
        f = lathe("flame", [(.0001, 0), (.0030, .003), (.0046, .009), (.0040, .016), (.0018, .026), (.0001, .034)], fl, 24); f.location = top; point(top + np.array([0, 0, .02]), watts, (1, .54, .22), .008)


def desk():
    sky("fireplace", .10, 90, True, (1, .74, .5)); ground(scanned("oak", "wood_table_worn", .9, (.62, .46, .34), 1, .55, 1.15, (.38, .62), .5, .0012, rot=(0, 0, 90)), 4)
    W, H = .42, .546; n, k = 160, 208; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); x, y = (u - .5) * W, (v - .5) * H; z = .0006 + .0011 * np.clip(smooth_noise((k, n), 26, 2), -1, 2) + .0011
    for dd, amp in ((W / 2 - x, .020), (x + W / 2, .012), (H / 2 - y, .030), (y + H / 2, .016)): z = z + amp * np.exp(-np.clip(dd, 0, None) / .022) * (1 + .35 * np.sin(9 * (x + y)))
    for fy in (-.09, .09): z = z + .0012 * np.exp(-np.abs(y - fy) / .004)
    uv = [c for j in range(k - 1) for i in range(n - 1) for c in ((u[j, i], v[j, i]), (u[j, i + 1], v[j, i]), (u[j + 1, i + 1], v[j + 1, i]), (u[j + 1, i], v[j + 1, i]))]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    pm = printed("chart", picture("chart", chart_picture()), None, None, (.72, .9), .16, .06, 900); c = mesh("chart", np.c_[x.ravel(), y.ravel(), z.ravel()].tolist(), F, pm, uv, True, 80); c.modifiers.new("s", "SOLIDIFY").thickness = .00025; c.rotation_euler[2] = math.radians(4); c.location = (0, .13, 0)
    load("seadogs_compass", (.050, -.050, .0030), (0, 0, 332), 1.12); wax((-.088, .008, .0026), .0165, 12); load("magnifying_glass_01", (.185, .235, .012), (90, 0, 150), .62)
    load("wooden_lantern_01", (-.085, .425, .004), (0, 0, 24), .46); ball((-.085, .425, .068), .0001, glow("x", (1, 1, 1), 0), 8); lathe("candle", rounded([(.0001, .012), (.016, .012), (.016, .050), (.0001, .050)], .002), glow("tallow", (1, .42, .12), 1.2), 40).location = (-.080, .412, 0); lathe("flame", [(.0001, 0), (.0030, .003), (.0046, .009), (.0040, .016), (.0018, .026), (.0001, .034)], glow("flame", (1, .50, .16), 160), 24).location = (-.080, .412, .052); point((-.085, .425, .075), 7, (1, .54, .22), .008); load("book_encyclopedia_set_01", (.145, .47, .012), (0, 90, 78), 1, ["book17", "book15"])
    dust((-.2, .2, -.1, .1), .0030, 160); area("window", (.55, .10, .50), (0, .06, 0), (.12, .4), 4.2, (.62, .74, 1)); area("lamplight", (-.34, .40, .42), (.02, .04, 0), (.10, .10), 4.6, (1, .62, .30)); area("soft", (-.1, -.55, .5), (0, 0, 0), (.3, .2), 2.2, (1, .82, .62))
    camera((.030, -.345, .300), (-.006, .088, .020), 38, 9.0, .43)


def ocean(size, rep, res, height, wind, mat, seed=3, foam=None):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; m = o.modifiers.new("o", "OCEAN"); m.geometry_mode = "GENERATE"; m.repeat_x = m.repeat_y = rep; m.resolution = m.viewport_resolution = res; m.spatial_size = int(size); m.wave_scale = height; m.wind_velocity = wind; m.choppiness = 1.1; m.wave_scale_min = .02; m.random_seed = seed; m.time = 2.0; m.wave_alignment = .25; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o


def glow_side(hdr):
    """how far to turn a sky so its brightest part stands behind the subject (the camera looks along +Y)"""
    i = bpy.data.images.load(os.path.join(C.LIBRARY, "hdris", hdr + "_2k.hdr")); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[h // 2:h // 2 + h // 12, :, :3].mean((0, 2)); a = gaussian_filter(a, w / 40, mode="wrap"); print("GLOW", a.max(), a.min()); return (.5 - (a.argmax() + .5) / w) * 360 - 90


def moon():
    """the moon's own seas, from noise: a plain disc looks like a hole in the sky"""
    m = glow("moon", (1, .93, .80), 1); n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord"); v = noise(n, l, .16, 9, tc.outputs["Object"], 1.0, 3.2, .38, .62); l.new(v, b.inputs["Emission Strength"]); return m


def sea():
    sky("qwantani_dusk_2_puresky", .10, glow_side("qwantani_dusk_2_puresky") - 6, True, (1.0, .84, .80)); m, n, l, b = principled("water", (.004, .014, .024), .06); b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = .5; tc = n.new("ShaderNodeTexCoord"); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 2.2; z.inputs["Detail"].default_value = 9; l.new(tc.outputs["Object"], z.inputs["Vector"]); bump_from(n, l, b, z.outputs["Fac"], .35, .10)
    o = ocean(64, 9, 11 if TEST else 15, .95, 11, m); o.location = (-290, -90, 0); e, g = load("dutch_ship_medium", (2.0, 46, -.25), (2.5, 3, 152), 1.0)
    w = (1, .56, .22)
    for p, k in (((0, 9.2, 4.6), 260), ((1.6, -1, 2.6), 90), ((-1.4, 3, 2.7), 90), ((0, -9, 3.1), 120)): q = e.matrix_world @ Vector(p); point(q, k * 5, w, .12); ball(q, .11, glow("lan", w, 90), 16)
    fr = area("fill", (-30, 10, 26), (2, 46, 9), (14, 14), 900, (.55, .70, 1))
    dark = principled("hills", (.006, .009, .015), 1)[0]; X = np.linspace(-420, 420, 500); hgt = 13 + 9 * smooth_noise((500,), 34, 4) + 2.5 * smooth_noise((500,), 6, 5); mesh("hills", [(x, 520, -3) for x in X] + [(x, 520, max(1, h)) for x, h in zip(X, hgt)], [(i, i + 1, 501 + i, 500 + i) for i in range(499)], dark, None, False)
    for i in range(95): x = rng.normal(-34, 60); h = np.interp(x, X, hgt); ball((x, 516, rng.uniform(1.2, max(2, h * .62)) if rng.random() < .55 else rng.uniform(1, 2.4)), rng.uniform(.22, .55), glow("h%d" % i, random.choice([(1, .6, .25), (1, .74, .42), (1, .5, .2)]), rng.uniform(14, 50)), 8)
    cam = camera((-3.5, 0, 3.1), (1.2, 46, 10.8), 36, None); cam.data.clip_end = 5000


def bottle():
    sky("wooden_lounge", .50, float(os.environ.get("TURN", 232)), True, (1, .82, .66)); ground(scanned("shelf", "wood_table_001", .8, (.66, .48, .36), 1, .6, 1.1, (.30, .5), .3, .0008, rot=(0, 0, 90)), 3); R = .078
    outer = [(.0001, .010), (.045, .006), (.060, .001), (.070, .004), (.0765, .018), (R, .045), (R, .108), (.0765, .128), (.066, .150), (.044, .170), (.026, .184), (.0205, .200), (.0200, .236), (.0245, .239), (.0250, .248), (.0215, .252)]; t = .0026; ins = [(.0165, .252), (.0168, .200), (.0230, .186), (.041, .172), (.0632, .1515), (.0738, .128), (R - t, .108), (R - t, .045), (.0735, .020), (.066, .0085), (.055, .0060), (.040, .0105), (.0001, .0145)]
    def smooth(P):
        from scipy.interpolate import PchipInterpolator; P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, d[-1], 130); return [(max(.0001, a), b) for a, b in zip(PchipInterpolator(d, P[:, 0])(q), PchipInterpolator(d, P[:, 1])(q))]
    lathe("bottle", smooth(outer) + smooth(ins), glass("bottleglass", (.955, .985, .965), 1.47), 200, 80)
    m, n, l, b = principled("sea", (.012, .085, .115), .10); b.inputs["Coat Weight"].default_value = .6; b.inputs["Coat Roughness"].default_value = .05; k = 420; x, y = np.meshgrid(np.linspace(-1, 1, k), np.linspace(-1, 1, k)); q = np.hypot(x, y); wv = (.0017 * np.sin(14 * x + 5 * y + 2 * np.sin(4 * y)) + .0008 * np.sin(27 * y - 12 * x) + .0007 * smooth_noise((k, k), 13, 3) + .0002 * smooth_noise((k, k), 4, 4)) * (1 - .7 * np.clip((q - .8) / .2, 0, 1)); r = .0744; zz = .040 + wv; V = np.c_[(x * r).ravel(), (y * r).ravel(), zz.ravel()]; ok = q < 1; F = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(k - 1) for i in range(k - 1) if ok[j, i] and ok[j + 1, i + 1] and ok[j, i + 1] and ok[j + 1, i]]
    at = mesh("sea", V.tolist(), F, m, None, True, 80); ca = at.data.color_attributes.new("foam", "FLOAT_COLOR", "POINT"); fo = .55 * np.clip((wv - .0026) / .001, 0, 1) * np.clip(smooth_noise((k, k), 2.2, 6), 0, 1); wake = np.exp(-((x * r + .002) / .013) ** 2) * np.exp(-((y * r) / .036) ** 2); fo = np.clip(fo + (wake > .32) * (smooth_noise((k, k), 1.8, 12) > .7) * .8, 0, 1); ca.data.foreach_set("color", np.stack([fo, fo, fo, np.ones_like(fo)], -1).astype(np.float32).ravel()); an = n.new("ShaderNodeVertexColor"); an.layer_name = "foam"; mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(an.outputs["Color"], mx.inputs["Factor"]); mx.inputs["A"].default_value = (.016, .13, .17, 1); mx.inputs["B"].default_value = (.82, .86, .84, 1); l.new(mx.outputs["Result"], b.inputs["Base Color"])
    lathe("deep", [(.0001, .0150), (.040, .0110), (.055, .0066), (.0655, .0090), (.0730, .0202), (.0748, .040)], m, 160)
    load("dutch_ship_medium", (0, .004, .0415), (3, -4, 66), .0054); ck = scanned("cork", "coast_sand_01" if os.path.isdir(os.path.join(C.LIBRARY, "textures", "coast_sand_01")) else "Travertine009", .05, (.62, .40, .23), .9, 1, 1.2, (.8, .95), .6, .0006); lathe("cork", rounded([(.0001, .225), (.0160, .225), (.0195, .272), (.0001, .272)], .0016), ck, 80)
    rope = principled("twine", (.36, .24, .13), .9)[0]; nn = rope.node_tree.nodes; wv_ = nn.new("ShaderNodeTexWave"); wv_.inputs["Scale"].default_value = 260; wv_.bands_direction = "DIAGONAL"; bump_from(nn, rope.node_tree.links, nn["Principled BSDF"], wv_.outputs["Fac"], .9, .0008)
    for i in range(5): bpy.ops.mesh.primitive_torus_add(major_radius=.0215, minor_radius=.00125, location=(0, 0, .2055 + i * .0024), rotation=(rng.normal(0, .02), rng.normal(0, .02), 0), major_segments=96, minor_segments=12); bpy.context.active_object.data.materials.append(rope); bpy.ops.object.shade_smooth()
    W, H = 1300, 760; im = Image.new("RGB", (W, H), (232, 212, 172)); d = ImageDraw.Draw(im); centre(d, (W / 2 + 50, H * .42), "Ana & Boris", font(C.CORM_I, 235), (48, 30, 20)); centre(d, (W / 2 + 50, H * .70), "12 June 2027", font(C.EBG, 92), (120, 26, 28)); d.rounded_rectangle((36, 36, W - 36, H - 36), 14, outline=(120, 26, 28), width=5); d.ellipse((70, H / 2 - 34, 138, H / 2 + 34), fill=(24, 16, 12)); w, h = .058, .034; pm = printed("tag", picture("tag", im), (w, h), None, (.7, .9), .3, .16, 900); c = card("tag", w, h, .0007, pm, .0002); c.location = (.046, -.056, .1775); c.rotation_euler = [math.radians(a) for a in (62, -9, 16)]; 
    P = [(-.002, -.0222, .209), (.006, -.030, .206), (.014, -.044, .196), (.0215, -.0605, .1845)]; cu = bpy.data.curves.new("string", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0008; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(P) - 1)
    for bp, p in zip(sp.bezier_points, P): bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    so = bpy.data.objects.new("string", cu); so.data.materials.append(rope); bpy.context.scene.collection.objects.link(so)
    candles((.20, .30, 0), 0, 1.0, 1.6); dust((-.2, .2, -.2, .1), 0, 150, (.00005, .00015))
    area("window", (-.65, -.10, .50), (0, 0, .11), (.35, .55), 12, (1, .90, .76)); area("inside", (0, .40, .30), (0, 0, .10), (.25, .25), 5, (1, .88, .72)); area("rim", (.45, .50, .35), (0, 0, .12), (.10, .45), 9, (1, .68, .38)); point((.03, .02, .085), .05, (1, .62, .30), .004); camera((.02, -.66, .235), (.004, 0, .128), 62, 5.0, .59); bpy.context.scene.cycles.transmission_bounces = 18; bpy.context.scene.cycles.max_bounces = 20


def finish(F):
    """what a real lens adds: a little halation, falloff and grain"""
    im = np.asarray(Image.open(F).convert("RGB"), np.float32) / 255; H, W = im.shape[:2]; hi = np.clip(im - .72, 0, 1); im = im + sum(gaussian_filter(hi, (W * k, W * k, 0)) * g for k, g in ((.008, .35), (.035, .35), (.11, .30)))
    y, x = np.mgrid[0:H, 0:W]; im *= (1 - .30 * np.clip(((x / W - .5) ** 2 * 1.5 + (y / H - .5) ** 2 * 1.6) * 2, 0, 1) ** 1.4)[..., None]; im += gaussian_filter(rng.standard_normal((H, W)), .7)[..., None] * .008; Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(F.replace(".png", ".jpg"), quality=93)


if __name__ == "__main__":
    reset(540, 960, 64) if TEST else reset(1080, 1920, 512)
    sc = bpy.context.scene; sc.cycles.adaptive_threshold = .03 if TEST else .008; sc.cycles.max_bounces = 10; sc.cycles.sample_clamp_indirect = 6
    {"table": table, "wheel": wheel, "case": case_, "desk": desk, "sea": sea, "bottle": bottle}[SCENE]()
    F = os.path.join(OUT, SCENE + ("-test" if TEST else "") + ".png"); render_still(F)
    finish(F)
