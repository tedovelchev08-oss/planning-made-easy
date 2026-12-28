"""Three ideas for each of the four new themes. Pictures to choose from, not parts of a page.
  blender -b --python-use-system-env -P new_ideas.py -- <scene> <out dir> [test]      (test: half size, few samples)
scenes: gate | wings | nave (heaven)   bloom | door | bouquet (flowers)   villa | aisle | model (venue)   bandit | reels | jackpot (slots)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; TEST = "test" in ARGS
import options as O
from options import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; AFTER = []
rng = np.random.default_rng(11); FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../public/og/fonts")


# ---------------------------------------------------------------- things the library has no scan of
def translucent(name, a, b, rough=.55, k=.4, scale=6, sub=0.0):
    """petals, feathers: colour a drifting to b, light coming through"""
    m, n, l, s = principled(name, a, rough); tc = n.new("ShaderNodeTexCoord"); v = noise(n, l, scale, 3, tc.outputs["Object"], 0, 1); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*a, 1); mx.inputs["B"].default_value = (*b, 1); l.new(v, mx.inputs["Factor"]); l.new(mx.outputs["Result"], s.inputs["Base Color"])
    t = n.new("ShaderNodeBsdfTranslucent"); l.new(mx.outputs["Result"], t.inputs["Color"]); x = n.new("ShaderNodeMixShader"); x.inputs["Fac"].default_value = k; l.new(s.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m


def clouds(size, loc, top, scale=.35, density=1.2, cover=.50, seed=0.0):
    """a bank of real cloud: a volume whose billows thin out towards `top` (world height)"""
    m = bpy.data.materials.new("cloud"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"]); g = n.new("ShaderNodeNewGeometry"); ad = n.new("ShaderNodeVectorMath"); ad.operation = "ADD"; ad.inputs[1].default_value = (seed, seed * .7, 0); l.new(g.outputs["Position"], ad.inputs[0])
    z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = 7; z.inputs["Roughness"].default_value = .56; l.new(ad.outputs[0], z.inputs["Vector"]); sp = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Position"], sp.inputs[0])
    h = n.new("ShaderNodeMapRange"); h.inputs["From Min"].default_value = top - 1.6; h.inputs["From Max"].default_value = top + .9; h.inputs["To Min"].default_value = .22; h.inputs["To Max"].default_value = -.30; l.new(sp.outputs["Z"], h.inputs["Value"]); a = n.new("ShaderNodeMath"); l.new(z.outputs["Fac"], a.inputs[0]); l.new(h.outputs[0], a.inputs[1])
    r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = cover; r.inputs["From Max"].default_value = cover + .13; r.inputs["To Max"].default_value = density; l.new(a.outputs[0], r.inputs["Value"]); v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (.99, .985, .98, 1); v.inputs["Anisotropy"].default_value = .45; l.new(r.outputs[0], v.inputs["Density"]); l.new(v.outputs[0], n["Material Output"].inputs["Volume"]); box("cloud", size, loc, m, 0)


def haze(size, loc, density, col=(1, .95, .86), an=.6):
    m = bpy.data.materials.new("haze"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"]); v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = an; l.new(v.outputs[0], n["Material Output"].inputs["Volume"]); box("haze", size, loc, m, 0)


def feathers(name, F, mat, k=16):
    """F: (root, way it points, the way it faces, length, half width, curl)"""
    V, Q = [], []
    for p, d, f, L, w, curl in F:
        d = Vector(d).normalized(); s = d.cross(Vector(f)).normalized(); u = s.cross(d); i0 = len(V); nick = rng.uniform(.3, .9)
        for j in range(k + 1):
            t = j / k; c = Vector(p) + d * L * t + s * L * curl * t * t - u * L * .10 * t * t; q = w * (math.sin(math.pi * min(1, .12 + t * .88)) ** .45 if t < .999 else .02) * (1 - .25 * t); e = 1 - .07 * (abs(t - nick) < .035)
            V += [c - s * q * .72 * e - u * q * .16, c - s * q * .36 - u * q * .03, c + u * w * .05, c + s * q * .5 - u * q * .04, c + s * q * e - u * q * .20]
            if j < k: a = i0 + 5 * j; Q += [(a + i, a + i + 1, a + i + 6, a + i + 5) for i in range(4)]
    U = []
    return mesh(name, V, Q, mat, None, True, 180)


def rose_mesh(n, open_=1.0, seed=1, ruffle=.02, name="rose", k=(12, 11)):
    """a garden rose: every petal is wrapped round the flower's own axis outside the one before it, so none cuts through another; about 1 across.
    UV: u across the petal, v from its foot to its lip"""
    q = np.random.default_rng(seed); V, F, U = [], [], []; c = 0; R_ = math.radians; T = np.linspace(0, 1, k[0] + 1); X = np.linspace(-1, 1, k[1])
    for i in range(n):
        s = (i / (n - 1)) ** .9; o = s * open_; L = (.17 + .33 * s ** .9) * q.uniform(.95, 1.05); W = R_(86 - 40 * s) * q.uniform(.92, 1.08); mid, lip = R_(-8 + 56 * o ** 1.5), R_(-52 + 150 * o ** 1.05 + q.uniform(-11, 11)); ph = q.uniform(0, 6.28, 3); a0 = i * 2.39996 + q.uniform(-.12, .12); P = np.zeros((len(T), len(X), 3))
        for b, x in enumerate(X):
            top = 1 - .20 * abs(x) ** 2.8 - .025 * math.exp(-(x / .16) ** 2) * s; t = T * top; f = np.where(t < .45, R_(78) + (mid - R_(78)) * (t / .45) ** .8, mid + (lip - mid) * ((np.clip(t, .45, 1) - .45) / .55) ** 1.5); f = f + s * .30 * abs(x) ** 3 * t; d = L * top / k[0]; r = .010 + .030 * s + np.r_[0, np.cumsum(np.sin((f[1:] + f[:-1]) / 2) * d)]; z = np.r_[0, np.cumsum(np.cos((f[1:] + f[:-1]) / 2) * d)]
            r = r + (.016 + .010 * s) * x * T ** .6 + ruffle * L * T ** 5 * (math.sin(x * 2.6 + ph[0]) + .4 * math.sin(x * 6.4 + ph[1])); z = z + ruffle * L * .8 * T ** 5 * math.sin(x * 3.1 + ph[2]) - .05 * s; a = a0 + x * W * np.minimum(1, .30 + 1.5 * T) ** .8 * (1 - .10 * T ** 3); P[:, b] = np.stack([r * np.cos(a), r * np.sin(a), z], 1)
        V.append(P.reshape(-1, 3)); m = len(X)
        for j in range(k[0]):
            for b in range(m - 1): F.append((c + j * m + b, c + j * m + b + 1, c + (j + 1) * m + b + 1, c + (j + 1) * m + b)); U += [(b / (m - 1), T[j]), ((b + 1) / (m - 1), T[j]), ((b + 1) / (m - 1), T[j + 1]), (b / (m - 1), T[j + 1])]
        c += (k[0] + 1) * m
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], F); me.uv_layers.new(name="UV").data.foreach_set("uv", np.asarray(U, np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); return me


def veined(name, foot, body, lip, k=.42, veins=.5, spread=26):
    """a petal's skin: warm at the foot, pale at the lip, fine veins running up it"""
    m, n, l, b = principled(name, body, .5); uv = n.new("ShaderNodeUVMap"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(uv.outputs[0], sp.inputs[0]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e.new(.5); [(setattr(x, "position", p), setattr(x, "color", (*c, 1))) for x, p, c in zip(e, (.12, .60, 1), (foot, body, lip))]; l.new(sp.outputs[1], r.inputs[0]); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (spread, 1.3, 1); l.new(uv.outputs[0], mp.inputs["Vector"]); v = noise(n, l, 1.0, 4, mp.outputs["Vector"], 0, 1); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; l.new(v, mx.inputs["Factor"]); l.new(r.outputs[0], mx.inputs["A"]); mx.inputs["B"].default_value = (1 - .10 * veins, 1 - .30 * veins, 1 - .28 * veins, 1); l.new(mx.outputs["Result"], b.inputs["Base Color"]); bump_from(n, l, b, v, .35 * veins, .003); b.inputs["Sheen Weight"].default_value = .35; b.inputs["Sheen Roughness"].default_value = .4; b.inputs["Specular IOR Level"].default_value = .25
    t = n.new("ShaderNodeBsdfTranslucent"); l.new(mx.outputs["Result"], t.inputs["Color"]); x = n.new("ShaderNodeMixShader"); x.inputs["Fac"].default_value = k; l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m


def big_leaf(at, d, L, mat, seed):
    """a rose leaf close to: a toothed edge, a folded midrib, the blade puckered between its veins"""
    q = np.random.default_rng(seed); d = Vector(d).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); u = s.cross(d); A, B = 90, 21; V, F, U = [], [], []; bend = q.uniform(.15, .4)
    for j in range(A + 1):
        t = j / A; w = L * .33 * math.sin(math.pi * t ** .82) ** .85 * (1 + .055 * ((t * 22) % 1 - .5)) + .0005; c = Vector(at) + d * L * t - u * L * bend * t * t
        for b in range(B): x = b / (B - 1) * 2 - 1; V.append(c + s * w * x + u * (w * .34 * abs(x) ** 1.2 + .006 * L * math.sin((t * 11 - abs(x) * 1.6) * 6.283) * min(1, abs(x) * 3))); U.append((x * .5 + .5, t))
    for j in range(A):
        for b in range(B - 1): F.append((j * B + b, j * B + b + 1, (j + 1) * B + b + 1, (j + 1) * B + b))
    return mesh("leaf", V, F, mat, [U[i] for f in F for i in f], True, 180)


def put(me, mat, loc, way, size, spin=None):
    o = bpy.data.objects.new("f", me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(way).to_track_quat("Z", "Y") @ mathutils.Quaternion((0, 0, 1), rng.uniform(0, 6.28) if spin is None else spin); o.scale = (size,) * 3
    if not me.materials: me.materials.append(None)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat; return o


def halo(cx, cy, r, col, k):
    def f(im):
        a = np.asarray(im.convert("RGB"), np.float32) / 255; H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W] / H; d = np.hypot(x - cx * W / H, y - cy) / r; g = (np.exp(-d * d) + .4 * np.exp(-d * .9))[..., None] * np.array(col) * k; return Image.fromarray(((1 - (1 - a) * (1 - np.clip(g, 0, 1))) * 255).astype(np.uint8))
    AFTER.append(f)


def lines(*L):
    """the names as they would stand: (text, centre x, centre y, size, colour, font, how far they glow); all in parts of the picture"""
    def f(im):
        im = im.convert("RGB"); W, H = im.size
        for t, x, y, s, col, fn, gl in L:
            lay = Image.new("L", im.size); ImageDraw.Draw(lay).text((x * W, y * H), t, font=font(os.path.join(FONTS, fn), s * H), fill=255, anchor="mm")
            if gl: im = Image.composite(Image.new("RGB", im.size, tuple(int(c * .25) for c in col) if gl < 0 else col), im, lay.filter(ImageFilter.GaussianBlur(abs(gl) * H)).point(lambda v: int(v * .55)))
            im = Image.composite(Image.new("RGB", im.size, col), im, lay)
        return im
    AFTER.append(f)


# ---------------------------------------------------------------- heaven
def gate():
    """steps of white marble climb out of the cloud to a gold gate standing open"""
    grade([(0, (1.0, .74, .50)), (.10, (.98, .72, .62)), (.30, (.52, .62, .86)), (.75, (.16, .30, .66))], 1.0); ma = scanned("marble", "Marble012", 1.6, (1, .97, .93), .5, 1.15, 1, (.18, .4), .2, .001); go = brass("gold", (1.0, .70, .30), .20, False)
    for i in range(17): box("step", (3.3, .46, .17), (0, i * .40, i * .165), ma, .022)
    y, z = 7.0, 17 * .165; box("landing", (4.6, 3, .2), (0, y + 1.2, z - .02), ma, .03)
    for s in (-1, 1):
        x = s * 1.55; box("base", (.86, .86, .5), (x, y, z + .25), ma, .03); box("shaft", (.62, .62, 3.0), (x, y, z + 1.9), ma, .04); box("cap", (.80, .80, .10), (x, y, z + 3.42), ma, .02); box("cap", (.94, .94, .12), (x, y, z + 3.54), ma, .03); lathe("urn", rounded([(0, 0), (.20, 0), (.18, .06), (.07, .12), (.09, .18), (.27, .40), (.31, .62), (.24, .68), (.27, .73), (.10, .86), (.05, .98), (0, 1.02)], .02), go, 80).location = (x, y, z + 3.6)
        h = Vector((s * 1.22, y - .1, z)); a = math.radians(62); d = Vector((-s * math.cos(a), math.sin(a), 0)); top = lambda t: 2.35 + .85 * math.sin(t * math.pi / 2)
        for i in range(9):
            t = i / 8; b = h + d * 1.18 * t; tube("bar", [b + Vector((0, 0, .08)), b + Vector((0, 0, top(t)))], .017 if 0 < i < 8 else .03, go); lathe("tip", [(0, -.05), (.035, 0), (.012, .05), (.030, .09), (0, .22)], go, 20).location = b + Vector((0, 0, top(t)))
        for f in (lambda t: .14, lambda t: 1.05, lambda t: 1.25, lambda t: top(t) - .12): tube("rail", [h + d * 1.18 * t + Vector((0, 0, f(t))) for t in np.linspace(0, 1, 24)], .022, go)
        for c, r in ((.27, .25), (.75, .25), (.5, .17)):
            for w in (1, -1): tube("scroll", [h + d * 1.18 * (c + w * (r * .55 * k / 40) * math.cos(k * .30) / 1.18) + Vector((0, 0, 1.75 + w * (r * k / 40) * math.sin(k * .30))) for k in range(41)], .011, go)
    tube("arch", [(1.5 * math.cos(a), y, z + 3.62 + 1.25 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 60)], .035, go); tube("arch", [(1.28 * math.cos(a), y, z + 3.62 + 1.03 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 60)], .022, go); [tube("ray", [(1.28 * math.cos(a), y, z + 3.62 + 1.03 * math.sin(a)), (1.5 * math.cos(a), y, z + 3.62 + 1.25 * math.sin(a))], .014, go) for a in np.linspace(.2, math.pi - .2, 17)]
    clouds((60, 44, 4.4), (0, 18, -.4), .75, .75, 5, .49, 3.1); clouds((7, 11, 5), (-5.4, 6, 2.6), 3.0, .8, 5, .50, 7.7); clouds((7, 11, 5), (5.4, 7, 2.6), 2.8, .8, 5, .50, 12.4); bpy.context.scene.cycles.volume_bounces = 6
    sun("sun", 80, 26, 5.5, 2, (1, .80, .56)); area("front", (-6, -7, 9), (0, 6, 3), (6, 6), 1500, (1, .84, .70)); cam = camera((0, -4.6, 1.7), (0, 7, 3.95), 36); cam.data.clip_end = 4000; halo(.5, .42, .13, (1, .82, .56), .42); lines(("Ana & Boris", .5, .115, .056, (255, 246, 226), "cormorant-garamond-300-normal.ttf", -.004))


def gateway(steps=17):
    """the steps, the pillars and the gold gate standing open; returns (y, z) of the landing"""
    ma = scanned("marble", "Marble012", 1.6, (1, .97, .93), .5, 1.15, 1, (.18, .4), .2, .001); go = brass("gold", (1.0, .70, .30), .20, False)
    for i in range(steps): box("step", (3.3, .46, .17), (0, i * .40, i * .165), ma, .022)
    y, z = steps * .40 + .2, steps * .165; box("landing", (4.6, 3, .2), (0, y + 1.2, z - .02), ma, .03)
    for s in (-1, 1):
        x = s * 1.55; box("base", (.86, .86, .5), (x, y, z + .25), ma, .03); box("shaft", (.62, .62, 3.0), (x, y, z + 1.9), ma, .04); box("cap", (.80, .80, .10), (x, y, z + 3.42), ma, .02); box("cap", (.94, .94, .12), (x, y, z + 3.54), ma, .03); lathe("urn", rounded([(0, 0), (.20, 0), (.18, .06), (.07, .12), (.09, .18), (.27, .40), (.31, .62), (.24, .68), (.27, .73), (.10, .86), (.05, .98), (0, 1.02)], .02), go, 80).location = (x, y, z + 3.6)
        h = Vector((s * 1.22, y - .1, z)); a = math.radians(62); d = Vector((-s * math.cos(a), math.sin(a), 0)); top = lambda t: 2.35 + .85 * math.sin(t * math.pi / 2)
        for i in range(9):
            t = i / 8; b = h + d * 1.18 * t; tube("bar", [b + Vector((0, 0, .08)), b + Vector((0, 0, top(t)))], .017 if 0 < i < 8 else .03, go); lathe("tip", [(0, -.05), (.035, 0), (.012, .05), (.030, .09), (0, .22)], go, 20).location = b + Vector((0, 0, top(t)))
        for f in (lambda t: .14, lambda t: 1.05, lambda t: 1.25, lambda t: top(t) - .12): tube("rail", [h + d * 1.18 * t + Vector((0, 0, f(t))) for t in np.linspace(0, 1, 24)], .022, go)
        for c, r in ((.27, .25), (.75, .25), (.5, .17)):
            for w in (1, -1): tube("scroll", [h + d * 1.18 * (c + w * (r * .55 * k / 40) * math.cos(k * .30) / 1.18) + Vector((0, 0, 1.75 + w * (r * k / 40) * math.sin(k * .30))) for k in range(41)], .011, go)
    tube("arch", [(1.5 * math.cos(a), y, z + 3.62 + 1.25 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 60)], .035, go); tube("arch", [(1.28 * math.cos(a), y, z + 3.62 + 1.03 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 60)], .022, go); [tube("ray", [(1.28 * math.cos(a), y, z + 3.62 + 1.03 * math.sin(a)), (1.5 * math.cos(a), y, z + 3.62 + 1.25 * math.sin(a))], .014, go) for a in np.linspace(.2, math.pi - .2, 17)]
    return y, z, ma, go


def cumulus(blobs, seed=1, density=9, voxels=110, name="cu", glow_=None):
    """a towering cloud: heaps of spheres turned into a volume, its skin broken up twice over. blobs: (x, y, z, radius)"""
    q = np.random.default_rng(seed); V, F = [], []; c = 0
    def add(p, r):
        nonlocal c
        A, B = 14, 8; P = [(p[0] + r * math.sin(b) * math.cos(a), p[1] + r * math.sin(b) * math.sin(a), p[2] + r * math.cos(b)) for b in np.linspace(.02, math.pi - .02, B) for a in np.linspace(0, 6.2832, A, endpoint=False)]; V.extend(P); F.extend((c + j * A + i, c + (j + 1) * A + i, c + (j + 1) * A + (i + 1) % A, c + j * A + (i + 1) % A) for j in range(B - 1) for i in range(A)); F.append(tuple(c + i for i in range(A))); F.append(tuple(c + (B - 1) * A + i for i in reversed(range(A)))); c += len(P)
    for x, y, z, r in blobs:
        add((x, y, z), r)
        for _ in range(16): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]) * .9 - .15; k = q.uniform(.30, .55); add(np.array((x, y, z)) + d * r * .86, r * k)
    src = mesh(name, V, F, None, None, False); src.hide_render = True; vo = bpy.data.volumes.new(name); o = bpy.data.objects.new(name, vo); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("m", "MESH_TO_VOLUME"); m.object = src; m.resolution_mode = "VOXEL_AMOUNT"; m.voxel_amount = voxels; m.density = 1; R = float(np.mean([b[3] for b in blobs]))
    for sc, st in ((.55, .55), (.20, .26)): t = bpy.data.textures.new(name, "CLOUDS"); t.noise_scale = R * sc; t.noise_depth = 3; dm = o.modifiers.new("d", "VOLUME_DISPLACE"); dm.texture = t; dm.strength = R * st; dm.texture_mid_level = (.5, .5, .5)
    mt = bpy.data.materials.new(name); mt.use_nodes = True; n, l = mt.node_tree.nodes, mt.node_tree.links; n.remove(n["Principled BSDF"]); v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (1, .99, .98, 1); v.inputs["Density"].default_value = density / R; v.inputs["Anisotropy"].default_value = .35; bpy.context.scene.cycles.volume_bounces = 14; bpy.context.scene.cycles.max_bounces = 18
    if glow_: v.inputs["Emission Color"].default_value = (*glow_[0], 1); v.inputs["Emission Strength"].default_value = glow_[1] / R
    l.new(v.outputs[0], n["Material Output"].inputs["Volume"]); vo.materials.append(mt); return o


def dove(at, way, s, m, lift=.6):
    """a white dove on the wing"""
    B = bpy.data.objects.new("dove", None); bpy.context.scene.collection.objects.link(B); P = []
    for k in (-1, 1):
        for row, (n_, L0, L1, w, y0) in enumerate(((11, .34, .62, .050, 0), (11, .20, .30, .042, -.012), (10, .10, .14, .034, -.022))):
            for i in range(n_): t = i / (n_ - 1); a = math.radians(8 + 74 * t ** 1.3); r = .10 + .50 * t; P.append(((k * r * math.cos(lift), .10 - .06 * t, r * math.sin(lift) - y0), (k * math.sin(a) * math.cos(lift), -math.cos(a), math.sin(a) * math.sin(lift)), (0, 0, 1), L0 + (L1 - L0) * t, w, -k * .12))
    for i in range(7): a = (i - 3) * .13; P.append(((0, -.20, 0), (math.sin(a), -math.cos(a), 0), (0, 0, 1), .30, .045, 0))
    w = feathers("dw", P, m, 8); b = lathe("db", [(0, -.30), (.05, -.22), (.105, -.02), (.095, .12), (.055, .22), (.058, .28), (.045, .33), (.012, .36), (0, .40)], m, 24); b.rotation_euler = (-math.pi / 2, 0, 0); w.parent = b.parent = B; B.location = at; B.scale = (s,) * 3; B.rotation_mode = "QUATERNION"; B.rotation_quaternion = Vector(way).to_track_quat("Y", "Z")


def sign(text, at, width, mat, depth=.035):
    """the names, standing in the arch as cut gold"""
    cu = bpy.data.curves.new("sign", "FONT"); cu.body = text; cu.font = bpy.data.fonts.load(os.path.join(FONTS, "cormorant-garamond-400-italic.ttf")); cu.align_x = "CENTER"; cu.extrude = depth; cu.bevel_depth = .006; cu.bevel_resolution = 3; cu.size = 1; o = bpy.data.objects.new("sign", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); bpy.context.view_layer.update(); k = width / o.dimensions.x; o.scale = (k,) * 3; o.location = at; o.rotation_euler = (math.pi / 2, 0, 0); return o


def rays(cx, cy, k=.55, col=(1, .84, .58), length=.55, cut=.72):
    """light streaming out from behind things: the bright parts smeared away from the sun"""
    def f(im):
        a = np.asarray(im.convert("RGB"), np.float32) / 255; H, W = a.shape[:2]; s = 4; b = np.clip(np.asarray(im.convert("L").resize((W // s, H // s), Image.BILINEAR), np.float32) / 255 - cut, 0, 1) / (1 - cut); h, w = b.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); out = np.zeros_like(b); N = 90
        for i in range(N): t = 1 - length * i / N; out += b[np.clip(cy * h + (y - cy * h) * t, 0, h - 1).astype(int), np.clip(cx * w + (x - cx * w) * t, 0, w - 1).astype(int)] * (1 - i / N)
        out = np.asarray(Image.fromarray((np.clip(gaussian_filter(out / N * 2, 1.2), 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; return Image.fromarray(((1 - (1 - a) * (1 - np.clip(out[..., None] * np.array(col) * k, 0, 1))) * 255).astype(np.uint8))
    AFTER.append(f)


def rich(sat=1.25, con=1.18, warm=(1, 1, 1)):
    """the grade: deeper shadows, fuller colour"""
    def f(im):
        a = np.asarray(im.convert("RGB"), np.float32) / 255 * np.array(warm); g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * sat, 0, 1); q = a * a * (3 - 2 * a); return Image.fromarray((np.clip(a + (q - a) * (con - 1) * 2.4, 0, 1) * 255).astype(np.uint8))
    AFTER.append(f)


def heap(side, y, z, r, q): return [(side * (r * .9 + abs(q.normal(0, r * .5))) + side * 1.9, y + q.normal(0, r * .7), z + q.uniform(-.4, .8) * r, r * q.uniform(.6, 1.1)) for _ in range(5)]


def gate_sun():
    """1: the sun itself stands in the gate, and the whole sky is on fire"""
    grade([(0, (1.0, .62, .20)), (.30, (1.0, .50, .13)), (.42, (1.0, .27, .09)), (.56, (.70, .10, .18)), (.82, (.10, .025, .17))], .62); y, z, ma, go = gateway(19); q = np.random.default_rng(4); sign("Ana & Boris", (0, y - .1, z + 5.35), 4.1, glow("lit", (1, .74, .34), 2.6))
    for s in (-1, 1): cumulus(heap(s, 3, 1.0, 1.1, q) + heap(s, 6.5, 2.6, 1.6, q) + heap(s * 1.15, 11, 5.0, 2.6, q), 5 + s, name="c%d" % s, density=7, glow_=((1, .30, .16), .020))
    cumulus([(q.uniform(-14, 14), 26 + q.uniform(-3, 4), q.uniform(-1, 3), q.uniform(2.5, 4.4)) for _ in range(11)], 9, name="far", density=6, glow_=((1, .34, .14), .035)); ball((0, 420, 186), 25, glow("sun", (1, .74, .36), 30), 64); sun("s", 90, 20, 16, 1.2, (1, .50, .20)); area("gold", (0, y + 3.2, z + 2.6), (0, 0, 0), (2.4, 3.6), 1500, (1, .58, .22)); area("front", (-5, -6, 7), (0, 6, 3), (4, 4), 420, (1, .56, .50))
    dm = translucent("dove", (.97, .93, .88), (.95, .88, .80), .6, .35, 9); [dove(p, w, s, dm, l) for p, w, s, l in (((-1.75, 3.4, 4.6), (.7, .5, .5), .72, .7), ((1.55, 4.6, 7.2), (-.5, .7, .5), .62, .25), ((.55, 1.6, 3.0), (-.8, .3, .6), .55, .95), ((-1.9, 6.5, 8.0), (.4, .8, .3), .6, .5))]
    cam = camera((0, -4.9, 1.35), (0, 7, 4.35), 32); cam.data.clip_end = 9000; halo(.5, .455, .15, (1, .60, .24), .42); rays(.5, .44, .42, (1, .66, .32), .66, .90); rich(1.22, 1.32)


def gate_night():
    """2: heaven by night: a sky of stars, the gate pouring gold light down the steps"""
    grade([(0, (.05, .10, .34)), (.25, (.022, .045, .20)), (.7, (.006, .012, .07))], .9); y, z, ma, go = gateway(19); q = np.random.default_rng(8); sign("Ana & Boris", (0, y - .1, z + 5.35), 4.1, glow("lit", (1, .60, .22), 2.6)); bpy.context.scene.render.film_transparent = True
    for s in (-1, 1): cumulus(heap(s, 3, .8, 1.1, q) + heap(s, 6.5, 2.2, 1.5, q) + heap(s * 1.1, 11, 3.8, 2.3, q), 15 + s, name="c%d" % s, density=7, glow_=((.16, .24, .60), .012))
    cumulus([(q.uniform(-13, 13), 24 + q.uniform(-3, 4), q.uniform(-1, 1.6), q.uniform(2.2, 3.6)) for _ in range(10)], 19, name="far")
    area("door", (0, y + 2.4, z + 2.4), (0, -4, 0), (2.2, 3.6), 1700, (1, .56, .20)); point((0, y + 1.4, z + 2.0), 900, (1, .60, .24), .5); area("moon", (-9, -6, 13), (0, 6, 3), (4, 4), 1500, (.34, .48, 1)); [point((s * 1.55, y - .7, z + 4.3), 160, (1, .55, .2), .1) for s in (-1, 1)]; gl = glow("spark", (1, .66, .28), 30)
    for i in range(19):
        if i % 2 == 0: [(ball((s * 1.45, i * .40 - .02, i * .165 + .15), .045, gl, 16), point((s * 1.45, i * .40 - .05, i * .165 + .26), 16, (1, .54, .20), .04)) for s in (-1, 1)]
    for _ in range(90): ball((q.normal(0, 1.5), q.uniform(-1, 10), q.uniform(.6, 9)), q.uniform(.006, .020), gl, 8)
    cam = camera((0, -4.9, 1.35), (0, 7, 4.35), 32); cam.data.clip_end = 9000; AFTER.append(lambda im: stars(im, .80, 1.5)); halo(.5, .485, .15, (1, .70, .34), .95); rays(.5, .485, .85, (1, .66, .32), .6, .70); rich(1.28, 1.26)


def gate_bloom():
    """3: paradise: the gate grown over with roses, petals on the wind, a sky of rose and gold"""
    grade([(0, (1.0, .72, .42)), (.30, (1.0, .62, .36)), (.44, (1.0, .38, .36)), (.60, (.72, .24, .52)), (.90, (.10, .10, .48))], .62); y, z, ma, go = gateway(19); q = np.random.default_rng(12); sign("Ana & Boris", (0, y - .55, z + 5.85), 4.3, glow("lit", (1, .80, .46), 2.8))
    for s in (-1, 1): cumulus(heap(s, 2.5, .4, 1.0, q) + heap(s, 7, 1.9, 1.5, q) + heap(s * 1.2, 12, 4.4, 2.6, q), 25 + s, name="c%d" % s, density=7, glow_=((1, .42, .42), .020))
    cumulus([(q.uniform(-14, 14), 26 + q.uniform(-3, 4), q.uniform(-1, 3), q.uniform(2.5, 4.2)) for _ in range(11)], 29, name="far", density=6, glow_=((1, .46, .36), .035)); me = [rose_mesh(a, o, 80 + a, .03) for a, o in ((24, .8), (32, 1.0), (28, .9))]; cs = [veined("r%d" % i, *c) for i, c in enumerate((((.90, .40, .20), (.86, .12, .22), (.96, .42, .44)), ((.93, .60, .30), (.94, .36, .36), (.98, .66, .58)), CREAM, ((.55, .02, .06), (.62, .015, .08), (.85, .08, .18))))]; GP, GD, S = [], [], []
    for _ in range(520): a = q.uniform(.02, math.pi - .02); d = q.normal(0, .15, 3); S.append(((1.42 * math.cos(a) + d[0], y - .15 + d[1], z + 3.62 + 1.18 * math.sin(a) + d[2]), d))
    for s in (-1, 1):
        for _ in range(230): h = q.uniform(0, 1) ** 1.5 * 3.7; d = q.normal(0, .12, 3); S.append(((s * (1.55 + .22 * math.sin(h * 2.2 + s)) + d[0], y - .40 + d[1] * .5, z + h), d))
        for i in range(19):
            for _ in range(15): d = q.normal(0, .11, 3); S.append(((s * (1.42 + abs(d[0])), i * .40 + d[1], i * .165 + .13 + abs(d[2])), (d[0], -.1, .15)))
    for i, (p, d) in enumerate(S): put(me[i % 3], cs[int(q.choice(4, p=[.36, .30, .16, .18]))], p, (d[0] * 4, -1, d[2] * 4 + .4), q.uniform(.15, .30)); [(GP.append(Vector(p) + Vector(q.normal(0, .09, 3))), GD.append(q.normal(0, 1, 3) + (0, -.4, 0))) for _ in range(5)]
    leaves("green", GP, GD, .15, leaf_mat("g", (.025, .085, .030), (.12, .24, .06))); feathers("pet", [((q.normal(0, 1.5), q.uniform(-3, 7), q.uniform(.6, 7.5)), q.normal(0, 1, 3), q.normal(0, 1, 3), .10, .045, .2) for _ in range(170)] + [((q.uniform(-1.4, 1.4), i * .40 + q.uniform(-.2, .15), i * .165 + .10), (*q.normal(0, 1, 2), 0), (0, 0, 1), .10, .042, .1) for i in range(19) for _ in range(11)], translucent("lp", (.92, .22, .30), (.97, .55, .52), .5, .4, 9), 6)
    ball((0, 420, 186), 22, glow("sun", (1, .80, .50), 24), 64); sun("s", 92, 20, 11, 1.2, (1, .58, .32)); area("gold", (0, y + 3.2, z + 2.6), (0, 0, 0), (2.4, 3.6), 900, (1, .62, .34)); area("front", (-4, -7, 7), (0, 6, 3), (4, 4), 1000, (1, .74, .70)); cam = camera((0, -4.9, 1.35), (0, 7, 4.45), 32); cam.data.clip_end = 9000; halo(.5, .455, .15, (1, .68, .40), .38); rays(.5, .44, .34, (1, .72, .46), .66, .90); rich(1.24, 1.30)


def wings():
    """a pair of wings, folded over the names, opens feather by feather"""
    m = translucent("down", (.95, .93, .90), (.86, .85, .86), .7, .22, 14); n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .4
    grade([(0, (1.0, .66, .42)), (.12, (.98, .62, .50)), (.34, (.78, .56, .66)), (.8, (.30, .38, .68))], .62); sun("sun", 78, 24, 5, 2, (1, .72, .46)); halo(.5, .46, .22, (1, .72, .44), .38); clouds((14, 9, 2.6), (0, 3.4, -1.55), -.75, 1.1, 5, .47, 5.2); clouds((5, 3, 2.2), (0, .9, -1.55), -.95, 1.6, 6, .49, 9.1); bpy.context.scene.cycles.volume_bounces = 6
    for s in (-1, 1):
        F = []; arm = lambda t: Vector((s * (.045 + .52 * math.sin(t * 1.5) ** 1.1), 0, 1.02 + .66 * math.sin(t * 1.75)))
        def fan(n, t0, t1, a0, a1, L0, L1, w, y, face=-1):
            for i in range(n):
                t = i / (n - 1); a = math.radians(a0 + (a1 - a0) * t); p = arm(t0 + (t1 - t0) * t); L = (L0 + (L1 - L0) * math.sin(t * math.pi * .62)) * rng.uniform(.96, 1.04); F.append(((p.x, y - .0035 * i * (1 if t1 > t0 else -1), p.z), (s * math.sin(a), rng.uniform(-.03, .03), -math.cos(a)), (0, face, 0), L, w * rng.uniform(.92, 1.08), -s * .10))
        fan(13, .15, 1.0, -4, 30, .80, 1.62, .068, .14); fan(17, .08, 1.0, -4, 36, .55, 1.02, .058, .075); fan(21, .05, 1.0, -6, 44, .36, .62, .048, .02); fan(25, .03, 1.0, -8, 54, .22, .36, .040, -.03); fan(29, .02, 1.0, -10, 66, .14, .21, .032, -.07); fan(31, .0, 1.02, -12, 84, .09, .13, .026, -.10); fan(31, .0, 1.02, -14, 100, .06, .085, .022, -.12); feathers("wing", F, m)
    for i in range(9): feathers("loose", [((rng.uniform(-.5, .5), rng.uniform(-.7, -.1), rng.uniform(-.55, 1.0)), rng.normal(0, 1, 3), rng.normal(0, 1, 3), rng.uniform(.07, .13), .016, .25)], m)
    area("key", (-2.6, -2.2, 3.2), (0, 0, .9), (1.2, 1.2), 260, (1, .84, .64)); area("back", (1.8, .5, 2.6), (0, .3, 1), (.8, .8), 40, (1, .80, .60)); area("fill", (3, -3, .5), (0, 0, .8), (2, 2), 26, (.70, .82, 1)); camera((0, -4.6, .20), (0, 0, .62), 40, 8, 4.6); lines(("Ana & Boris", .5, .12, .060, (255, 250, 240), "cormorant-garamond-300-normal.ttf", -.006))


def nave():
    """a white nave, the sun through its high windows, feathers coming down in the beams"""
    grade([(0, (.9, .9, 1)), (1, (.6, .75, 1))], .7); st = scanned("stone", "white_plaster_02", 2.4, (.92, .88, .82), .6, 1.05, 1, (.75, .95), .4, .004); fl = scanned("floor", "marble_01", 1.8, (.96, .93, .90), .5, 1.0, 1, (.06, .18), .1, .001); go = brass("gold", (1, .70, .32), .25, False); B, W, H = 3.0, 2.6, 5.6
    mesh("floor", [(-9, -8, 0), (9, -8, 0), (9, 40, 0), (-9, 40, 0)], [(0, 1, 2, 3)], fl, None, False); prof = rounded([(0, 0), (.42, 0), (.42, .16), (.36, .24), (.38, .32), (.30, .40), (.29, H - .8), (.33, H - .74), (.30, H - .66), (.44, H - .36), (.50, H - .34), (.50, H - .2), (0, H - .2)], .02)
    ring = lambda r0, r1, y0, y1, cx, cz, n=40: mesh("arch", [(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in np.linspace(0, math.pi, n) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))], [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)], st)
    for k in range(9):
        y = -3 + k * B; ring(W - .32, W + .1, y - .28, y + .28, 0, H - .2)
        for s in (-1, 1):
            lathe("col", prof, st, 64).location = (s * W, y, 0); r0, r1 = B / 2 - .30, B / 2; n = 30; V = [(s * W + x, y + B / 2 + r * math.cos(a), H - .2 + r * math.sin(a)) for a in np.linspace(0, math.pi, n) for x, r in ((-.26, r0), (-.26, r1), (.26, r1), (.26, r0))]; mesh("side", V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)], st)
            box("outer", (.4, 1.5, 9), (s * (W + 2.6), y, 4.5), st, .03); box("sill", (.4, B, 2.0), (s * (W + 2.6), y + B / 2, 1.0), st, .03)
    n = 48; mesh("vault", [((W + .08) * math.cos(a), y, H - .2 + (W + .08) * math.sin(a)) for y in (-6, 25) for a in np.linspace(0, math.pi, n)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], st)
    for s in (-1, 1): mesh("roof", [(s * W, -6, H + 1.5), (s * (W + 3), -6, H + 3.0), (s * (W + 3), 25, H + 3.0), (s * W, 25, H + 1.5)], [(0, 1, 2, 3)], st, None, False)
    ap = glow("light", (1, .90, .72), 3.2); mesh("window", [(1.15 * math.cos(a), 24.6, 4.4 + 1.15 * math.sin(a)) for a in np.linspace(0, math.pi, 40)] + [(-1.15, 24.6, 1.3), (1.15, 24.6, 1.3)], [tuple(range(42))], ap, None, False); box("altar", (2.0, .8, 1.0), (0, 22.6, .5), st, .04); wl = box("end", (12, .3, 12), (0, 24.9, 4), st, .02)
    f = translucent("down", (.97, .95, .92), (.9, .88, .86), .7, .3, 14); feathers("f", [((rng.uniform(-1.3, 1.3), y, rng.uniform(.4, 5.0)), rng.normal(0, 1, 3) * (1, 1, .5), rng.normal(0, 1, 3), .24, .035, .3) for y in np.linspace(-2.6, 9, 34)] + [((rng.uniform(-1.6, 1.6), rng.uniform(-1, 9), .03), (*rng.normal(0, 1, 2), 0), (0, 0, 1), .22, .03, .3) for _ in range(22)], f)
    haze((11, 34, 9), (0, 10, 4.4), .030); sun("sun", 10, 40, 17, .6, (1, .82, .58)); area("in", (0, -5, 5), (0, 8, 2), (3, 3), 620, (.90, .92, 1)); camera((0, -4.6, 1.35), (0, 10, 3.35), 24); halo(.5, .50, .10, (1, .88, .64), .5); lines(("Ana & Boris", .5, .30, .058, (255, 248, 232), "cormorant-garamond-300-normal.ttf", -.005))


# ---------------------------------------------------------------- flowers
BLUSH = ((.93, .66, .36), (.92, .44, .40), (.97, .76, .69)); CREAM = ((.90, .82, .42), (.95, .85, .68), (.98, .94, .86)); WINE = ((.30, .02, .05), (.42, .015, .05), (.62, .05, .11)); APRICOT = ((.95, .60, .16), (.95, .48, .24), (.98, .74, .52))


def bloom():
    """one garden rose, so close it fills the screen; it opens petal by petal under the names"""
    sky("studio_small_09", .22, 40, False); m = veined("petal", (.93, .62, .30), (.92, .40, .36), (.97, .74, .66)); ax = Vector((0, -.80, 1)).normalized(); o = put(rose_mesh(68, 1.0, 5, .050, k=(30, 27)), m, (0, 0, 0), ax, .98, 0); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; q = ax.to_track_quat("Z", "Y")
    lm, n, l, b = principled("leaf", (.030, .085, .035), .36); uv = n.new("ShaderNodeUVMap"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6, 14, 1); l.new(uv.outputs[0], mp.inputs["Vector"]); v = noise(n, l, 1, 5, mp.outputs["Vector"], 0, 1); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (.022, .070, .030, 1); mx.inputs["B"].default_value = (.060, .125, .045, 1); l.new(v, mx.inputs["Factor"]); l.new(mx.outputs["Result"], b.inputs["Base Color"]); bump_from(n, l, b, v, .3, .002)
    for i, a in enumerate((-2.72, -2.10, -1.35, -.62, .02, .75, 1.6, 2.4)): d = q @ Vector((math.cos(a), math.sin(a), -.10)); big_leaf(d * .22 - ax * .12, d, .52 + .06 * (i % 3), lm, 70 + i)
    mesh("fl", [(-30, -10, -1.4), (30, -10, -1.4), (30, 40, -1.4), (-30, 40, -1.4)], [(0, 1, 2, 3)], principled("fl", (.022, .036, .030), .9)[0], None, False)
    area("key", (-1.7, -.5, 1.9), (0, 0, 0), (.6, .6), 62, (1, .86, .70)); area("rim", (1.5, .9, .9), (0, 0, .05), (.5, .5), 40, (1, .66, .52)); area("fill", (.6, -2.2, .6), (0, 0, 0), (1.2, 1.2), 9, (.82, .88, 1)); camera(ax * 2.35 + Vector((0, 0, .05)), (0, .02, .045), 46, 5.6, 2.15); lines(("Ana & Boris", .5, .120, .058, (255, 238, 224), "cormorant-garamond-300-normal.ttf", -.004), ("12 June 2027", .5, .900, .026, (255, 238, 224), "cormorant-garamond-300-normal.ttf", -.004))


def door():
    """an old door in a wall of roses, ajar on a garden full of sun"""
    sky("sunny_rose_garden", .9, 0, True, (1, .92, .78)); wl = scanned("wall", "rough_plaster_03", 1.8, (.90, .78, .62), .8, 1.0, 1.1, (.85, .97), .8, .010); wd = scanned("door", "wood_table_worn", .9, (.95, 1.55, 1.40), .6, 2.6, 1.05, (.5, .75), .9, .004); ir = principled("iron", (.03, .028, .026), .5, .8)[0]; R, Z = .62, 1.62; n = 40
    arc = [(R * math.cos(a), Z + R * math.sin(a)) for a in np.linspace(0, math.pi, n)]; V = []; F = []
    hole = [(R, 0)] + arc + [(-R, 0)]; ray = lambda a: min(4 / max(abs(math.cos(a)), 1e-6), 3.6 / max(math.sin(a), 1e-6)); out = [(4, 0)] + [(ray(a) * math.cos(a), Z + ray(a) * math.sin(a)) for a in np.linspace(0, math.pi, n)] + [(-4, 0)]; N = len(hole)
    for y in (0, .45): V += [(x, y, z) for x, z in hole] + [(x, y, z) for x, z in out]
    F = [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)] + [(2 * N + i, 2 * N + i + 1, i + 1, i) for i in range(N - 1)]; mesh("wall", V, F, wl, None, True, 30)
    a = math.radians(58); hx = -R + .02
    for i in range(6):
        x0, x1 = -R + 2 * R * i / 6, -R + 2 * R * (i + 1) / 6; xm = (x0 + x1) / 2; h = Z + math.sqrt(max(.01, R * R - (abs(xm) + .06) ** 2)); d = xm + R; box("plank", (2 * R / 6 - .008, .05, h), (hx + d * math.cos(a), .30 + d * math.sin(a), h / 2 + .01), wd, .005, (0, 0, 58))
    for z in (.45, 1.60): box("strap", (.95, .014, .055), (hx + .5 * math.cos(a) + .030 * math.sin(a), .30 + .5 * math.sin(a) - .030 * math.cos(a), z), ir, .004, (0, 0, 58))
    st = scanned("path", "Travertine009", 1.2, (.86, .78, .66), .8, 1, 1.1, (.6, .85), .8, .006); mesh("grass", [(-9, -4, -.02), (9, -4, -.02), (9, 26, -.02), (-9, 26, -.02)], [(0, 1, 2, 3)], principled("soil", (.05, .085, .025), .95)[0], None, False); [box("slab", (1.05 + rng.uniform(-.1, .1), .52, .05), (rng.uniform(-.04, .04), -2.6 + i * .58, .0), st, .015, (0, 0, rng.uniform(-2, 2))) for i in range(26)]
    lf = leaf_mat("ivy", (.025, .085, .025), (.13, .24, .06)); gl = leaf_mat("sun", (.10, .20, .04), (.34, .44, .10)); P, D = [], []; edge = lambda: rng.uniform(0, 1)
    def near(x, z): return min(math.hypot(x, z - Z) - R if z > Z else abs(x) - R, 9)
    dens = lambda x, z: math.exp(-max(near(x, z), 0) / .42) + .55 * (z > 2.5) + .35 * (abs(x) > 1.25)
    while len(P) < 9500:
        x, z = rng.uniform(-2.2, 2.2), rng.uniform(0, 4.4)
        if near(x, z) > -.04 and not (3.08 < z < 3.55 and abs(x) < .85 and rng.random() < .93) and rng.random() < dens(x, z) * (.5 + .5 * math.sin(x * 5 + z * 3) ** 2): P.append((x, -.02 - rng.uniform(0, .16), z)); D.append((rng.normal(0, .6), -.8, rng.normal(-.5, .6)))
    leaves("ivy", P, D, .085, lf); roses = [rose_mesh(k, o, 20 + k, .03) for k, o in ((26, .7), (34, 1.0), (30, .9))]; cs = [veined("r%d" % i, *c) for i, c in enumerate((BLUSH, CREAM, APRICOT))]; c = 0
    while c < 125:
        x, z = rng.uniform(-1.7, 1.7), rng.uniform(.25, 3.9)
        if near(x, z) > .02 and not (3.02 < z < 3.62 and abs(x) < .95) and rng.random() < dens(x, z): put(roses[c % 3], cs[int(rng.choice(3, p=[.55, .3, .15]))], (x, -.19 - rng.uniform(0, .05), z), (rng.normal(0, .5), -1, rng.normal(.1, .4)), rng.uniform(.13, .22)); c += 1
    P, D = [], []
    for _ in range(15000): x, y = rng.uniform(-5, 5), rng.uniform(1.2, 12); P.append((x, y, rng.uniform(0, .25) + max(0, abs(x) - .6) * rng.uniform(0, .75))); D.append((rng.normal(0, .5), rng.normal(-.3, .5), rng.uniform(.1, 1)))
    leaves("garden", [p for p in P if abs(p[0]) > .62], [d for p, d in zip(P, D) if abs(p[0]) > .62], .16, gl)
    for _ in range(170): x = rng.choice([-1, 1]) * rng.uniform(.7, 3); put(roses[int(rng.integers(3))], cs[int(rng.integers(3))], (x, rng.uniform(1.4, 9), .28 + (abs(x) - .6) * .6), (rng.normal(0, .4), -.8, 1), rng.uniform(.15, .26))
    pt = [((rng.uniform(-.7, .7), rng.uniform(-2.4, .6), .035), (*rng.normal(0, 1, 2), .1), (0, 0, 1), .05, .022, .1) for _ in range(90)]; feathers("fallen", pt, translucent("loose", (.93, .50, .46), (.97, .76, .68), .55, .35, 20), 5)
    haze((9, 12, 5), (0, 7.2, 2.4), .012, (1, .92, .74)); sun("sun", 62, 34, 9, .8, (1, .80, .52)); area("front", (-2.5, -4, 3.5), (0, 0, 1.6), (2.4, 2.4), 340, (.92, .94, 1)); camera((.10, -3.9, 1.45), (0, .2, 1.72), 34, 6, 3.9); lines(("Ana & Boris", .5, .118, .050, (70, 44, 30), "cormorant-garamond-300-normal.ttf", 0))


def bouquet():
    """the florist's table: the bride's bouquet, and the names on its ribbon"""
    sky("photo_studio_loft_hall", .35, 200, False); wd = scanned("table", "wood_table_worn", 1.1, (.92, .86, .74), .25, 1.7, 1.0, (.45, .7), .6, .002); box("table", (3, 2.4, .06), (0, .3, -.03), wd, .004); mesh("back", [(-5, 1.7, -1), (5, 1.7, -1), (5, 1.7, 4), (-5, 1.7, 4)], [(0, 1, 2, 3)], scanned("w", "rough_plaster_03", 2, (.66, .68, .60), .5, 1.1, 1, (.85, .95), .5, .006), None, False)
    c = Vector((.0, .16, .17)); ax = Vector((-.10, -.52, .42)).normalized(); me = [rose_mesh(k, o, 40 + k, .03) for k, o in ((30, .8), (40, 1.0), (34, .92))]; cs = [veined("r%d" % i, *q) for i, q in enumerate((BLUSH, CREAM, WINE, APRICOT))]; st = ax.to_track_quat("Z", "Y"); P, D = [], []
    for i in range(58):
        t = (i + .5) / 58; th = math.acos(1 - t * .93); a = i * 2.39996; d = st @ Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))); p = c + d * .215 * rng.uniform(.94, 1.05); put(me[i % 3], cs[int(rng.choice(4, p=[.36, .32, .14, .18]))], p - d * .05, d, rng.uniform(.135, .185))
        for _ in range(0 if t < .62 else 12): P.append(p + Vector(rng.normal(0, .035, 3)) - d * .10); D.append(d + Vector(rng.normal(0, .5, 3)))
    leaves("green", P, D, .10, leaf_mat("g", (.05, .10, .05), (.20, .28, .14))); sm = principled("stem", (.12, .20, .06), .5)[0]; back = -ax
    for i in range(34): a = i * 2.4; r = .030 * math.sqrt(i / 34); u = st @ Vector((math.cos(a), math.sin(a), 0)); tube("stem", [c + u * r * 2.2 + back * .02, c + u * r + back * .18, c - u * r * 2.2 + back * .37], .0042, sm)
    sa = scanned("silk", "crepe_satin", .12, (.97, .90, .80), .35, 1.15, 1, (.28, .45), .15, .0004)
    def ribbon(pts, w, mat, up): V = []; n_ = len(pts); [V.extend((Vector(p) - Vector(up(i / (n_ - 1))) * w / 2, Vector(p) + Vector(up(i / (n_ - 1))) * w / 2)) for i, p in enumerate(pts)]; return mesh("ribbon", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n_ - 1)], mat, [q for i in range(n_ - 1) for q in ((i / (n_ - 1), 0), ((i + 1) / (n_ - 1), 0), ((i + 1) / (n_ - 1), 1), (i / (n_ - 1), 1))], True, 180)
    t = np.linspace(0, 1, 90); im = Image.new("RGB", (4096, 560), (246, 234, 214)); ImageDraw.Draw(im).text((2010, 270), "Ana & Boris", font=font(os.path.join(FONTS, "cormorant-garamond-300-normal.ttf"), 370), fill=(150, 96, 40), anchor="mm"); pm, n, l, b = principled("named", (1, 1, 1), .38); tx = n.new("ShaderNodeTexImage"); tx.image = picture("ribbon", im); l.new(tx.outputs["Color"], b.inputs["Base Color"]); b.inputs["Sheen Weight"].default_value = .5; bump_from(n, l, b, noise(n, l, 900, 2), .1, .0002)
    ribbon([(-.52 + 1.04 * q, -.40 + .035 * math.sin(q * 5.2), .006 + .010 * (1 + math.sin(q * 13 + 1))) for q in t], .112, pm, lambda q: (0, 1, .10 * math.sin(q * 9)))
    for k in range(5): g = c + back * (.15 + .013 * k); ribbon([g + st @ Vector((.046 * math.cos(a), .046 * math.sin(a), .006 * math.sin(a + k))) for a in np.linspace(0, 6.3, 60)], .022, sa, lambda q: tuple(ax))
    for s, e in ((1, .34), (-1, .22)): g = c + back * .18; ribbon([g + Vector((s * e * q, -.10 * q + .05 * math.sin(q * 7), -(g.z - .012) * min(1, q * 1.5) ** .7 + .012 * math.sin(q * 14) ** 2)) for q in t], .034, sa, lambda q: (0, .8, .6 * (1 - q)))
    load("brass_vase_01", (.52, .82, 0), (0, 0, 20), .9); [put(me[i % 3], cs[int(rng.integers(4))], (x, y, .02), (rng.normal(0, .5), -.8, .8), .12) for i, (x, y) in enumerate(((-.42, -.10), (.40, -.12), (-.50, .42), (.34, .30)))]; feathers("petals", [((rng.uniform(-.55, .55), rng.uniform(-.5, .1), .004), (*rng.normal(0, 1, 2), .05), (0, 0, 1), .042, .018, .1) for _ in range(34)], translucent("loose", (.93, .50, .46), (.97, .76, .68), .55, .35, 20), 5)
    area("window", (-1.9, -.1, 1.5), (0, 0, .1), (.9, 1.2), 84, (1, .88, .74)); area("fill", (1.8, -1.4, 1.2), (0, 0, .1), (1, 1), 9, (.75, .86, 1)); camera((0, -1.36, .92), (0, -.02, .13), 47, 5, 1.5)


# ---------------------------------------------------------------- a wedding venue
def cypress(x, y, h, mat, n=2600):
    P, D = [], []
    for _ in range(n): t = rng.random() ** .8; r = .115 * h * math.sin(math.pi * min(1, .10 + t * .92)) ** .7 * rng.uniform(.75, 1.05); a = rng.uniform(0, 6.283); P.append((x + r * math.cos(a), y + r * math.sin(a), .25 + t * h)); D.append((math.cos(a) * .45, math.sin(a) * .45, 1))
    leaves("cyp", P, D, .034 * h, mat, .1)


def villa():
    """the road between the cypresses, and at its end the house, its windows lit for you"""
    grade([(0, (1, .46, .22)), (.10, (.92, .36, .34)), (.28, (.36, .24, .46)), (.7, (.055, .08, .24))], .55); wl = scanned("plaster", "yellow_plaster", 3.4, (.96, .74, .56), .8, 1.0, 1, (.85, .95), .5, .010); st = scanned("stone", "Travertine009", 2, (.86, .76, .64), .7, 1, 1, (.6, .85), .5, .006); rf = scanned("roof", "terracotta_floor_tiles", 1.4, (.85, .48, .34), .9, .8, 1, (.7, .9), 1, .02); sh = principled("shutter", (.05, .10, .085), .6)[0]; gw = glow("win", (1, .56, .20), 5); dk = principled("ir", (.02, .02, .02), .5)[0]; y = 30
    box("body", (15, 8, 8.2), (0, y + 4, 4.1), wl, .04); box("mid", (5.6, 1.0, 9.4), (0, y - .3, 4.7), wl, .04); box("cornice", (15.5, 8.6, .32), (0, y + 4, 8.3), st, .06); box("cornice", (6.0, 1.5, .32), (0, y - .3, 9.5), st, .06); box("band", (15.1, 8.1, .2), (0, y + 4, 4.35), st, .04); mesh("roof", [(-8, y - .5, 8.45), (8, y - .5, 8.45), (8, y + 9, 8.45), (-8, y + 9, 8.45), (-4.5, y + 4, 10.6), (4.5, y + 4, 10.6)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], rf, None, False); mesh("ped", [(-3.0, y - 1.05, 9.66), (3.0, y - 1.05, 9.66), (0, y - 1.05, 11.0), (-3.0, y + .6, 9.66), (3.0, y + .6, 9.66), (0, y + .6, 11.0)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], st, None, False)
    for x in (-6.2, -4.2, -1.7, 0, 1.7, 4.2, 6.2):
        f = y - .82 if abs(x) < 2.6 else y - .02
        for z, h in ((1.9, 2.1), (6.2, 1.8)):
            if x == 0 and z < 3: continue
            box("sur", (1.30, .12, h + .34), (x, f, z), st, .02); box("w", (.96, .14, h), (x, f - .012, z), gw, .004); [box("bar", (.05, .16, h), (x + q, f - .02, z), dk, .004) for q in (-.24, 0, .24)]; [box("bar", (.96, .16, .05), (x, f - .02, z + q * h / 4), dk, .004) for q in (-1, 0, 1)]; [box("sh", (.46, .06, h + .05), (x + s * .92, f - .05, z), sh, .008) for s in (-1, 1)]
        point((x, f - 1.1, 1.3), 45, (1, .52, .20), .2)
    box("door", (1.7, .16, 3.0), (0, y - .84, 1.75), gw, .01); box("ds", (2.2, .12, 3.4), (0, y - .80, 1.85), st, .03); [box("st", (4.2 - i * .4, 2.0 - i * .4, .16), (0, y - 1.6, .08 + i * .15), st, .02) for i in range(3)]
    gr = scanned("gravel", "coast_sand_01", 1.6, (.82, .66, .52), .6, .9, 1.1, (.85, .97), 1, .02); mesh("road", [(-2.1, -8, 0), (2.1, -8, 0), (2.1, 23, 0), (-2.1, 23, 0)], [(0, 1, 2, 3)], gr, None, False); mesh("court", [(-12, 23, -.004), (12, 23, -.004), (12, 31, -.004), (-12, 31, -.004)], [(0, 1, 2, 3)], gr, None, False); mesh("lawn", [(-300, -10, -.02), (300, -10, -.02), (300, 600, -.02), (-300, 600, -.02)], [(0, 1, 2, 3)], principled("lawn", (.035, .060, .022), .95)[0], None, False); P = [(s * rng.uniform(2.05, 7), rng.uniform(-6, 24), -.02) for _ in range(16000) for s in (rng.choice([-1, 1]),)]; leaves("grass", P, [(rng.normal(0, .3), rng.normal(0, .3), 1) for _ in P], .13, leaf_mat("gr", (.04, .075, .02), (.12, .16, .05)), .3)
    cm = leaf_mat("cyp", (.012, .030, .014), (.045, .075, .028))
    for i in range(6): [cypress(s * 3.5, .5 + i * 4.1, 6.3 + rng.uniform(-.4, .5), cm) for s in (-1, 1)]
    for i in range(9): [(load("wooden_lantern_01", (s * 2.15, -1.6 + i * 2.6, 0), (0, 0, 30 * i), 1.3), point((s * 2.15, -1.6 + i * 2.6, .20), 11, (1, .46, .15), .04), point((s * 1.95, -1.75 + i * 2.6, .5), 9, (1, .50, .18), .05)) for s in (-1, 1)]
    lathe("basin", rounded([(1.7, 0), (1.7, .5), (1.55, .55), (1.45, .5), (1.45, .2), (0, .2)], .04), st, 90).location = (0, 25.2, 0); lathe("tier", rounded([(0, 0), (.25, 0), (.16, .5), (.2, 1.1), (.9, 1.35), (.95, 1.45), (.8, 1.42), (.15, 1.3), (.12, 1.9), (0, 2.1)], .03), st, 80).location = (0, 25.2, .2); point((0, 24.0, .8), 90, (1, .62, .30), .2)
    area("moon", (-14, -10, 20), (0, 12, 2), (8, 8), 1500, (.46, .56, 1)); cam = camera((0, -7.2, 1.7), (0, 26, 5.6), 34); cam.data.clip_end = 5000; halo(.5, .60, .10, (1, .52, .22), .35); lines(("Ana & Boris", .5, .15, .062, (255, 232, 204), "cormorant-garamond-300-normal.ttf", -.006))


def aisle():
    """the garden set for the ceremony, the arch in flower, one chair for each guest"""
    grade([(0, (1, .72, .42)), (.08, (1, .74, .52)), (.28, (.62, .70, .84)), (.8, (.22, .40, .74))], .95); hl = principled("hill", (.16, .22, .20), 1)[0]
    for k, (y, h, c) in enumerate(((420, 60, (.42, .44, .52)), (260, 36, (.28, .33, .34)), (120, 14, (.14, .20, .12)))): q = smooth_noise((400,), 14 + 6 * k, 8 + k); X = np.linspace(-300, 300, 400); mesh("hill", [(x, y, z) for x, a in zip(X, q) for z in (-3, h * (.55 + .32 * a / (np.abs(q).max() + 1e-6)))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(399)], principled("h", c, 1)[0], None, False)
    mesh("lawn", [(-300, -10, 0), (300, -10, 0), (300, 500, 0), (-300, 500, 0)], [(0, 1, 2, 3)], principled("lawn", (.05, .09, .025), .95)[0], None, False); P = [(rng.uniform(-6, 6), y, 0) for y in -4 + 20 * rng.random(90000) ** 1.6]; P = [p for p in P if abs(p[0]) > .62]; leaves("grass", P, [(rng.normal(0, .35), rng.normal(0, .35), 1) for _ in P], .055, leaf_mat("gr", (.06, .115, .025), (.20, .27, .07)), .3)
    ln = scanned("runner", "rough_linen", .5, (1, .88, .72), .5, 1.1, 1, (.85, .95), .5, .002); k = 120; mesh("runner", [(x, -5 + 15.4 * i / k, .035 + .008 * math.sin(i * 1.1 + x * 3)) for i in range(k + 1) for x in (-.58, -.2, .2, .58)], [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(k) for j in range(3)], ln, None, True, 180)
    wd = scanned("wood", "walnut_veneer_02", .7, (1.0, .72, .46), .7, 1.2, 1, (.35, .55), .4, .001); me = [rose_mesh(a, o, 60 + a, .03) for a, o in ((22, .8), (28, 1.0), (24, .9))]; cs = [veined("r%d" % i, *q) for i, q in enumerate((BLUSH, CREAM, APRICOT))]; gm = leaf_mat("g", (.05, .10, .045), (.20, .28, .12)); GP, GD = [], []
    for i in range(6):
        y = .2 + i * 1.30
        for s in (-1, 1):
            for j in range(3):
                x = s * (1.02 + j * .62); [box("leg", (.035, .035, h), (x + a * .19, y + b * .19, h / 2), wd, .004) for a in (-1, 1) for b, h in ((-1, .94), (1, .45))]; box("seat", (.44, .44, .04), (x, y, .46), wd, .008); box("cush", (.40, .40, .05), (x, y, .50), ln, .02); [box("slat", (.38, .02, .055), (x, y - .19, z), wd, .004) for z in (.64, .76, .90)]
            for _ in range(5): put(me[int(rng.integers(3))], cs[int(rng.integers(3))], (s * (.80 + rng.normal(0, .035)), y - .24 + rng.normal(0, .03), .84 + rng.normal(0, .06)), (rng.normal(0, .5) - s * .5, -1, .3), rng.uniform(.10, .15))
            for _ in range(60): GP.append((s * .80 + rng.normal(0, .05), y - .20 + rng.normal(0, .03), .82 + rng.normal(0, .09))); GD.append((rng.normal(0, 1), -.4, rng.normal(-.4, .8)))
    Y = 9.6; A = [(1.35, 0), (1.35, 1.9)] + [(1.35 * math.cos(a), 1.9 + 1.35 * math.sin(a)) for a in np.linspace(.05, math.pi - .05, 40)] + [(-1.35, 1.9), (-1.35, 0)]; [tube("arch", [(x, Y + d, z) for x, z in A], .03, wd) for d in (-.2, .2)]; S = np.array(A); L = np.r_[0, np.cumsum(np.hypot(*np.diff(S, axis=0).T))]
    at = lambda u: (np.interp(u * L[-1], L, S[:, 0]), np.interp(u * L[-1], L, S[:, 1]))
    for i in range(330): x, z = at(rng.random()); d = rng.normal(0, .13, 3); put(me[i % 3], cs[int(rng.choice(3, p=[.4, .42, .18]))], (x + d[0], Y - .14 - abs(d[1]), max(.1, z + d[2])), (d[0] * 4, -1, d[2] * 4 + .1), rng.uniform(.17, .30))
    for _ in range(3600): x, z = at(rng.random()); d = rng.normal(0, .19, 3); GP.append((x + d[0], Y + d[1], max(.05, z + d[2]))); GD.append((d[0] * 6, d[1] * 6 - .3, d[2] * 6))
    leaves("green", GP, GD, .15, gm); feathers("petals", [((rng.choice([-1, 1]) * (.52 + abs(rng.normal(0, .16))), rng.uniform(-3.5, 9), .055), (*rng.normal(0, 1, 2), .1), (0, 0, 1), .07, .03, .1) for _ in range(700)], translucent("loose", (.93, .50, .46), (.97, .76, .68), .55, .35, 20), 5)
    sun("sun", 112, 15, 6.5, 1, (1, .70, .40)); area("fill", (-3, -6, 5), (0, 4, 1), (4, 4), 480, (1, .88, .74)); cam = camera((0, -3.6, 1.32), (0, 8, 1.95), 32, 8, 7); cam.data.clip_end = 3000; halo(.60, .46, .16, (1, .74, .42), .45); lines(("Ana & Boris", .5, .15, .060, (255, 250, 238), "cormorant-garamond-300-normal.ttf", -.006))


def model():
    """the venue cut from paper, in a box on the table: it folds up, and its lights come on"""
    sky("fireplace", .10, 60, False); wd = scanned("table", "black_walnut_veneer_01", 1.0, (.80, .58, .42), .9, .9, 1.1, (.25, .45), .2, .001); box("table", (4, 3, .06), (0, .3, -.03), wd, .004); mesh("back", [(-6, 2.6, -1), (6, 2.6, -1), (6, 2.6, 5), (-6, 2.6, 5)], [(0, 1, 2, 3)], principled("bk", (.035, .030, .040), .9)[0], None, False)
    pp = lambda nm, c: scanned(nm, "Paper003", .22, c, .5, 1.12, 1, (.85, .97), .5, .0006); ivory, sand_, sage, navy = pp("ivory", (1, .95, .86)), pp("sand", (.95, .80, .62)), pp("sage", (.52, .62, .48)), pp("navy", (.055, .075, .15)); warm = glow("warm", (1, .60, .26), 2.4)
    def sheet(name, out, holes, y, mat, th=.0022):
        """a sheet of card cut to an outline with windows cut out of it"""
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = th / 2
        for pts in [out] + holes: s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = True; [setattr(p, "co", (*q, 0, 1)) for p, q in zip(s.points, pts)]
        o = bpy.data.objects.new(name, cu); o.data.materials.append(mat); o.location = (0, y, 0); o.rotation_euler = (math.pi / 2, 0, 0); bpy.context.scene.collection.objects.link(o); return o
    win = lambda x, z, w, h, arch=True: [(x - w, z), (x + w, z)] + ([(x + w * math.cos(a), z + h + w * math.sin(a)) for a in np.linspace(0, math.pi, 14)] if arch else [(x + w, z + h), (x - w, z + h)])
    W, H = .27, .80; fr = lambda k: [(-W, 0), (W, 0), (W, H), (-W, H)]
    hole = [(-W + .03, .03), (W - .03, .03)] + [((W - .03) * math.cos(a), H - .30 + (W - .03) * math.sin(a)) for a in np.linspace(0, math.pi, 40)]; sheet("frame", fr(0), [hole], -.17, ivory, .004)
    for s in (-1, 1): box("side", (.004, .52, H), (s * W, .09, H / 2), ivory, .0005)
    box("lid", (2 * W, .52, .004), (0, .09, H), ivory, .0005); box("base", (2 * W + .03, .58, .010), (0, .09, .005), ivory, .001); box("sky", (2 * W, .004, H), (0, .35, H / 2), navy, .0005); [ball((x, .346, z), r, warm, 12) for x, z, r in zip(rng.uniform(-.25, .25, 60), rng.uniform(.38, .78, 60), rng.uniform(.0006, .0018, 60))]; lathe("moon", [(0, 0), (.036, 0), (.036, .002), (0, .002)], glow("mn", (1, .90, .70), 1.6), 60).matrix_world = mathutils.Matrix.Translation((.10, .342, .62)) @ mathutils.Matrix.Rotation(math.pi / 2, 4, "X")
    z0 = .01; hs = [win(x, .075, .015, .055) for x in (-.155, -.095, .095, .155)] + [win(x, .215, .014, .040) for x in (-.155, -.095, -.035, .035, .095, .155)] + [win(0, z0 + .012, .028, .080)]; sheet("house", [(-.20, z0), (.20, z0), (.20, .30), (.075, .30), (0, .355), (-.075, .30), (-.20, .30)], hs, .20, ivory); box("glow", (.38, .002, .28), (0, .235, .15), glow("gl", (1, .56, .20), 2.6), .0001)
    sheet("cornice", [(-.21, .296), (.21, .296), (.21, .306), (-.21, .306)], [], .196, sand_); sheet("wings", [(-.25, z0), (-.15, z0), (-.15, .19), (-.20, .225), (-.25, .19)], [win(-.20, .06, .014, .05)], .15, sand_); sheet("wings", [(.25, z0), (.15, z0), (.15, .19), (.20, .225), (.25, .19)], [win(.20, .06, .014, .05)], .15, sand_)
    tree = lambda x, h, w: [(x - .003, z0), (x + .003, z0), (x + .003, z0 + .02)] + [(x + w * math.sin(math.pi * t) ** .7 * (1 + .10 * math.sin(t * 60)), z0 + .02 + h * t) for t in np.linspace(.02, 1, 30)] + [(x - w * math.sin(math.pi * t) ** .7 * (1 + .10 * math.sin(t * 60)), z0 + .02 + h * t) for t in np.linspace(1, .02, 30)] + [(x - .003, z0 + .02)]
    for x, h, y in ((-.22, .36, .10), (.225, .38, .09), (-.16, .27, .04), (.165, .28, .03), (-.235, .30, -.06), (.24, .31, -.07)): sheet("tree", tree(x, h, .022), [], y, sage)
    for k, (y, h, c) in enumerate(((-.02, .045, sage), (-.09, .035, sand_), (-.14, .026, ivory))): sheet("hedge", [(-.262, z0)] + [(x, z0 + h * (1 if abs(x) > .06 else .12) * (1 + .16 * math.sin(x * 120 + k))) for x in np.linspace(-.262, .262, 90)] + [(.262, z0)], [], y, c)
    sheet("arch", win(0, z0, .062, .10), [win(0, z0 - .001, .050, .10)], -.055, ivory); bulbs = glow("bulb", (1, .58, .22), 7)
    for y, sag, z in ((.02, .05, .47), (.10, .06, .50), (-.08, .05, .49)): P = [(-W + 2 * W * t, y, z - sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 40)]; tube("wire", P, .0006, navy); [ball(P[i], .0034, bulbs, 14) for i in range(2, 39, 3)]
    point((0, .27, .16), 1.6, (1, .56, .20), .02); point((0, .06, .42), .9, (1, .62, .28), .03); point((0, -.06, .12), .5, (1, .60, .28), .02)
    im = Image.new("RGB", (2400, 700), (240, 228, 206)); d = ImageDraw.Draw(im); d.text((1200, 300), "Ana & Boris", font=font(os.path.join(FONTS, "cormorant-garamond-300-normal.ttf"), 330), fill=(96, 66, 40), anchor="mm"); d.text((1200, 560), "12 June 2027", font=font(os.path.join(FONTS, "cormorant-garamond-300-normal.ttf"), 120), fill=(120, 84, 52), anchor="mm"); cm, n, l, b = principled("card", (1, 1, 1), .85); tx = n.new("ShaderNodeTexImage"); tx.image = picture("card", im); l.new(tx.outputs["Color"], b.inputs["Base Color"]); mesh("card", [(-.19, -.335, .004), (.19, -.335, .004), (.19, -.300, .108), (-.19, -.300, .108)], [(0, 1, 2, 3)], cm, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    area("lamp", (-1.2, -1.3, 1.5), (0, 0, .25), (.5, .5), 24, (1, .80, .60)); area("cool", (1.5, -.8, 1.2), (0, 0, .3), (.8, .8), 4, (.55, .68, 1)); camera((.0, -1.95, .62), (0, 0, .355), 58, 5.6, 1.95)


# ---------------------------------------------------------------- slots
def strip_(cells, W=600, H=560, bg=(244, 232, 206)):
    """a reel's paper strip, one cell under another; a cell is a word, or heart | ring | bell | seven"""
    im = Image.new("RGB", (W, H * len(cells)), bg); f = lambda s: font(os.path.join(FONTS, "gloock-400-normal.ttf") if os.path.exists(os.path.join(FONTS, "gloock-400-normal.ttf")) else os.path.join(FONTS, "cormorant-garamond-300-normal.ttf"), s); d = ImageDraw.Draw(im); red, gold, ink = (176, 24, 34), (196, 138, 40), (34, 24, 28)
    for i, c in enumerate(cells):
        x, y = W / 2, H * (i + .5); d.line([(0, H * i), (W, H * i)], fill=(206, 184, 144), width=5)
        if c == "heart": d.polygon([(x + px * 1.0, y - py * 1.0) for px, py in ((16 * math.sin(a) ** 3 * 11, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * 11) for a in np.linspace(0, 6.283, 200))], fill=red)
        elif c == "ring": [d.ellipse((x + s * 62 - 118, y - 88, x + s * 62 + 118, y + 148), outline=gold, width=26) for s in (-1, 1)]; d.polygon([(x - 62 + a, y - 150 + b) for a, b in ((-44, 0), (44, 0), (66, 28), (0, 74), (-66, 28))], fill=(150, 190, 206))
        elif c == "bell": d.pieslice((x - 118, y - 150, x + 118, y + 90), 180, 360, fill=gold); d.polygon([(x - 118, y - 32), (x + 118, y - 32), (x + 165, y + 100), (x - 165, y + 100)], fill=gold); d.ellipse((x - 34, y + 84, x + 34, y + 150), fill=ink)
        elif c == "seven": d.text((x, y), "7", font=f(440), fill=red, anchor="mm")
        else:
            s = 400
            while d.textlength(c, font=f(s)) > W * .86: s -= 8
            d.text((x, y), c, font=f(s), fill=red if len(c) > 1 else gold, anchor="mm")
    return im


def reel(x, y, z, r, w, cells, name, turn=0.0, wide=600 / 560):
    """a drum on a level axle; the cell `cells[0]` faces the camera (-y)"""
    pm, n, l, b = principled(name, (1, 1, 1), .38); tx = n.new("ShaderNodeTexImage"); tx.image = picture(name, strip_(cells, round(560 * wide))); l.new(tx.outputs["Color"], b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value = .3; k = 120; N = len(cells); V, F, U = [], [], []
    for i in range(k + 1): a = 2 * math.pi * i / k; V += [(x - w / 2, y - r * math.cos(a), z - r * math.sin(a)), (x + w / 2, y - r * math.cos(a), z - r * math.sin(a))]
    for i in range(k):
        v0, v1 = 1 - ((i / k + (.5 + turn) / N) % 1.0), 0; v1 = v0 - 1 / k; F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)); U += [(0, v0), (0, v1), (1, v1), (1, v0)]
    pm.node_tree.nodes; mesh(name, V, F, pm, U, True, 60); cr = principled("rim", (.75, .74, .72), .25, 1)[0]
    for s in (-1, 1): tube("rim", [(x + s * w / 2, y - r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 6.283, 90)][:-1], r * .022, cr, True)


SETS = (["Ana", "seven", "heart", "bell", "ring", "7"], ["&", "heart", "bell", "ring", "seven", "bell"], ["Boris", "ring", "seven", "heart", "bell", "heart"])


def coin(tint=(1, .72, .30)):
    m = brass("coin", tint, .22, False); P = rounded([(0, .0012), (.0140, .0012), (.0148, .0021), (.0165, .0021), (.0165, -.0021), (.0148, -.0021), (.0140, -.0012), (0, -.0012)], .0004); o = lathe("coin", P, m, 48); h = [(.62 * .0165 * .9 * 16 * math.sin(a) ** 3 / 17, .62 * .0165 * .9 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17) for a in np.linspace(0, 6.283, 40)[:-1]]; n = len(h); q = mesh("h", [(x, y, z) for z in (.0010, .0019) for x, y in h], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, None, True, 30)
    bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.location = (0, 0, -5); return o.data


def coins(me, places):
    for p, rot in places: o = bpy.data.objects.new("c", me); o.location = p; o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o)


def prism(name, out, y0, y1, mat, bevel=.004):
    """an outline (x, z) pushed back from y0 to y1, its edges rounded"""
    n = len(out); o = mesh(name, [(x, y, z) for y in (y0, y1) for x, z in out], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat, None, True, 32); bpy.context.view_layer.objects.active = o; b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 4; b.limit_method = "ANGLE"; b.angle_limit = .5; return o


def bandit():
    """an old one-armed bandit on the bar; pull its arm and the reels land on the two of you"""
    sky("warm_bar", .55, 120, True, (1, .82, .66)); wd = scanned("bar", "rosewood_veneer1", .8, (.80, .44, .28), 1, .9, 1.1, (.10, .22), .1, .0006); box("bar", (3, 1.4, .06), (0, .25, -.03), wd, .01); en = principled("enamel", (.36, .012, .030), .16)[0]; en.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1; go = brass("gold", (1, .70, .32), .20, False); ch = principled("chrome", (.88, .87, .85), .09, 1)[0]; dk = principled("dark", (.012, .010, .012), .5)[0]
    arch = lambda w, h, r, n=30: [(-w, 0), (w, 0)] + [(w - r + r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, n)] + [(-w + r + r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(math.pi / 2, math.pi, n)]
    lift = lambda P, z: [(x, q + z) for x, q in P]; prism("foot", arch(.215, .10, .03), -.17, .19, go, .008); prism("body", lift(arch(.190, .50, .17), .09), -.13, .17, en, .012); prism("trim", lift(arch(.178, .475, .158), .10), -.142, -.12, go, .005); prism("face", lift(arch(.166, .450, .146), .11), -.150, -.13, en, .005)
    for i in range(7): s = i - 3; prism("ray", [(s * .034 - .006, .455), (s * .034 + .006, .455), (s * .046 + .009, .53 - abs(s) * .012), (s * .046 - .009, .53 - abs(s) * .012)], -.160, -.14, go, .002)
    box("in", (.272, .030, .122), (0, -.1372, .345), dk, .001); [reel(x, -.060, .345, .112, .080, c, "reel%d" % i) for i, (x, c) in enumerate(zip((-.089, 0, .089), SETS))]; [box("bar", (.0075, .012, .126), (x, -.180, .345), ch, .003) for x in (-.0445, .0445)]
    box("fr", (.300, .016, .014), (0, -.182, .279), ch, .004); box("fr", (.300, .016, .014), (0, -.182, .411), ch, .004); [box("fr", (.014, .016, .146), (s * .143, -.182, .345), ch, .004) for s in (-1, 1)]
    for s in (-1, 1): prism("wing", [(s * a, z) for a, z in ((.06, .245), (.155, .245), (.155, .165), (.115, .165))][::s], -.160, -.14, go, .003)
    tray = lathe("tray", rounded([(0, 0), (.085, 0), (.105, .030), (.110, .032), (.108, .036), (.100, .034), (.082, .008), (0, .008)], .003), ch, 90); tray.scale = (1.25, .75, 1); tray.location = (0, -.215, .045); box("chute", (.12, .05, .05), (0, -.165, .125), dk, .01); me = coin(); coins(me, [((rng.normal(0, .045), -.215 + rng.normal(0, .025), .058 + .004 * (i % 5)), (rng.normal(0, .3), rng.normal(0, .3), 0)) for i in range(38)] + [((x, y, .003), (0, 0, x * 40)) for x, y in ((-.22, -.34), (-.16, -.40), (.10, -.42), (.24, -.33), (.05, -.36))])
    lathe("hub", rounded([(0, 0), (.040, 0), (.040, .02), (.024, .03), (.020, .05), (0, .05)], .004), ch, 60).matrix_world = mathutils.Matrix.Translation((.188, .01, .27)) @ mathutils.Matrix.Rotation(math.pi / 2, 4, "Y"); tube("arm", [(.232, .01, .27), (.246, -.005, .36), (.252, -.03, .47), (.252, -.045, .56)], .0095, ch); rb = principled("ball", (.52, .008, .02), .10)[0]; rb.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1; ball((.252, -.05, .585), .031, rb)
    load("brass_goblets", (-.55, .28, 0), (0, 0, 20), .9); area("key", (-.9, -1.0, 1.2), (0, 0, .35), (.35, .5), 20, (1, .82, .60)); area("rim", (.9, .7, .9), (0, 0, .4), (.3, .6), 22, (1, .55, .25)); area("window", (.1, -.75, .62), (0, -.1, .345), (.3, .08), 2.2, (1, .88, .70)); camera((-.10, -1.55, .52), (.02, 0, .325), 52, 3.2, 1.45); lines(("12 June 2027", .5, .955, .032, (255, 224, 176), "cormorant-garamond-300-normal.ttf", -.005))


def reels():
    """nothing but the three drums, huge, turning past you and clicking home"""
    sky("studio_small_03", .25, 0, False); ch = principled("chrome", (.86, .85, .84), .08, 1)[0]; dk = principled("dark", (.010, .008, .010), .4)[0]; go = brass("gold", (1, .70, .32), .16, False)
    T = (["Ana", "ring", "seven", "bell", "heart", "bell"], ["&", "heart", "ring", "seven", "bell", "heart"], ["Boris", "bell", "heart", "ring", "seven", "ring"]); box("back", (3, .1, 4), (0, 1.0, 0), dk, .01)
    for i, (z, c) in enumerate(zip((.66, 0, -.66), T)):
        reel(0, .32, z, .32, .84, c, "R%d" % i, wide=2.5); [box("bar", (1.3, .07, .075), (0, .02, z + q * .30), go, .018) for q in (-1, 1)]; [box("bar", (1.3, .05, .012), (0, -.012, z + q * .248), ch, .004) for q in (-1, 1)]
        for q in (-1, 1): box("post", (.16, .07, .62), (q * .515, .03, z), go, .02); prism("point", [(q * .435, z), (q * .475, z + .035), (q * .475, z - .035)][::q], -.03, .02, principled("red", (.6, .01, .02), .2)[0], .003)
    area("top", (0, -.9, 1.1), (0, .1, 0), (1.2, .25), 44, (1, .84, .62)); area("low", (0, -.8, -1.1), (0, .1, 0), (1.0, .2), 9, (1, .45, .25)); area("side", (-1.4, -.6, .2), (0, 0, 0), (.3, 1.2), 10, (.80, .88, 1)); camera((0, -2.6, .22), (0, 0, 0), 50, 8, 2.6)


def jackpot():
    """the win: gold coins pour out of the dark, and the names are struck on the biggest"""
    sky("warm_restaurant_night", .22, 40, False, (1, .8, .6)); fl = scanned("felt", "velour_velvet", .6, (.30, .02, .05), 1, .7, 1, (.85, .95), .5, .002); mesh("fl", [(-3, -2, 0), (3, -2, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], fl, None, False); mesh("bk", [(-6, 2.4, -1), (6, 2.4, -1), (6, 2.4, 5), (-6, 2.4, 5)], [(0, 1, 2, 3)], principled("b", (.018, .006, .010), .9)[0], None, False); me = coin(); H = lambda x, y: .15 * math.exp(-(x * x / .055 + (y - .22) ** 2 / .05))
    L = []
    for i in range(2600): x, y = rng.normal(0, .19), rng.normal(.20, .17); h = H(x, y); L.append(((x, y, h * rng.uniform(.75, 1.02) + .003), (rng.normal(0, .35), rng.normal(0, .35), rng.uniform(0, 6))))
    for i in range(120): t = rng.random(); L.append(((rng.normal(.0, .035 + .13 * (1 - t)), .24 + rng.normal(0, .05), .18 + .85 * t), tuple(rng.uniform(0, 6, 3))))
    coins(me, L); S_ = 2048; im = Image.new("L", (S_, S_), 128); d = ImageDraw.Draw(im); g = os.path.join(FONTS, "cormorant-garamond-300-normal.ttf"); d.ellipse((130, 130, S_ - 130, S_ - 130), outline=235, width=14); [d.ellipse((1024 + 860 * math.cos(a) - 13, 1024 + 860 * math.sin(a) - 13, 1024 + 860 * math.cos(a) + 13, 1024 + 860 * math.sin(a) + 13), fill=235) for a in np.linspace(0, 6.283, 85)[:-1]]
    for t, y, s in (("Ana", 690, 430), ("&", 1010, 250), ("Boris", 1320, 430), ("12 · 06 · 2027", 1620, 120)): d.text((1024, y), t, font=font(g, s), fill=245, anchor="mm", stroke_width=7 if s > 200 else 2, stroke_fill=245)
    im = im.filter(ImageFilter.GaussianBlur(3)); bm, n, l, b = principled("big", (1, .72, .30), .2, 1.0); tx = n.new("ShaderNodeTexImage"); tx.image = picture("medal", im, True); bump_from(n, l, b, tx.outputs["Color"], 1.0, .004); mx = n.new("ShaderNodeMapRange"); mx.inputs["From Min"].default_value = .5; mx.inputs["From Max"].default_value = .9; mx.inputs["To Min"].default_value = .34; mx.inputs["To Max"].default_value = .10; l.new(tx.outputs["Color"], mx.inputs["Value"]); l.new(mx.outputs[0], b.inputs["Roughness"])
    R = .17; k = 128; q = mathutils.Matrix.Translation((0, -.075, .185)) @ mathutils.Matrix.Rotation(math.radians(72), 4, "X"); o = mesh("medal", [(R * .955 * math.cos(a), R * .955 * math.sin(a), .0075) for a in np.linspace(0, 6.283, k + 1)[:-1]], [tuple(range(k))], bm, [(.5 + .5 * math.cos(a), .5 + .5 * math.sin(a)) for a in np.linspace(0, 6.283, k + 1)[:-1]], False); o.matrix_world = q; rm = lathe("rim", rounded([(0, -.006), (R, -.006), (R, .011), (R * .95, .011), (R * .95, .006), (0, .006)], .002), brass("g", (1, .72, .30), .18, False), 128); rm.matrix_world = q
    area("key", (-.9, -1.0, 1.3), (0, .05, .15), (.5, .5), 17, (1, .80, .54)); area("rim", (.9, .9, 1.0), (0, .2, .3), (.4, .8), 40, (1, .50, .22)); area("card", (.2, -1.5, .5), (0, 0, .2), (1.2, .3), 1.6, (1, .80, .56)); camera((0, -1.25, .47), (0, .04, .275), 42, 4, 1.25)


if __name__ == "__main__":
    out = OUT; go_ = globals()[NAME]; reset(*((360, 640, 40) if TEST else (900, 1600, 200))); bpy.context.scene.cycles.adaptive_threshold = .06 if TEST else .02; go_(); F = os.path.join(out, NAME + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, .5); im = Image.open(F)
    for f in AFTER: im = f(im)
    im.convert("RGB").save(F[:-4] + ".jpg", quality=92)
