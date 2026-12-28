"""Under the Surface: a dive. The waterline climbs over the lens; then the sea from below, its bed, and what lives there.
Nothing here carries a name or a date: the page writes those in light, and in fish.
  blender -b --python-use-system-env -P undersea.py -- <scene> <out dir> [test]
scenes: over-tall | over-wide   the sea at eye level under a gold sky      under-tall | under-wide   looking up at the surface from below
        bed-tall | bed-wide   the bottom, a pool of light on bare sand      shell-a|b|c [and -open]   a scallop, shut or with its pearl
        manta | jelly   24 pictures on one sheet, 6 by 4, for the page to play      fish   one of the school, from the side"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REAL = list(sys.argv); sys.argv[sys.argv.index("--") + 1] = "x"
import tide_sand as T
from next_six import *
ARGS = REAL[REAL.index("--") + 1:]; NAME = ARGS[0]; TEST = "test" in ARGS; SC = bpy.context.scene
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_, do_unlink=True)


def out(tag=""): return os.path.join(OUT, NAME + tag + ("-test" if TEST else "") + ".png")
def size(w, h): SC.render.resolution_x, SC.render.resolution_y = (w // 2, h // 2) if TEST else (w, h)
def shape(kind): size(*((1080, 1920) if kind == "tall" else (1760, 990)))
def nodes(m): return m.node_tree.nodes, m.node_tree.links
def math_(n, l, op, a, b=None, c=None):
    q = n.new("ShaderNodeMath"); q.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: l.new(v, q.inputs[i])
    return q.outputs[0]


def swell(mat, scale=.45, wind=6, at=(0, 0, 0), size_=36, res=20, rep=5, seed=3, t=1.0):
    bpy.ops.mesh.primitive_plane_add(); o = bpy.context.object; md = o.modifiers.new("sea", "OCEAN"); md.geometry_mode = "GENERATE"; md.spatial_size = size_; md.resolution = md.viewport_resolution = 13 if TEST else res; md.repeat_x = md.repeat_y = rep
    md.wave_scale = scale; md.choppiness = 1.1; md.wind_velocity = wind; md.random_seed = seed; md.time = t; md.wave_scale_min = .01; o.location = (at[0] - size_ * rep / 2, at[1], at[2]); o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o


def over(kind):
    T.glory(8.5, 1.5); m, n, l, b = principled("water", (.004, .16, .19), .035); b.inputs["IOR"].default_value = 1.33; b.inputs["Subsurface Weight"].default_value = .25; b.inputs["Subsurface Radius"].default_value = (.1, .7, .7)
    swell(m, .62, 7, (0, .6, -.10), 36, 20, 6); sun("sun", 90 - 8.5, 0, 3.0, 1.2, (1, .62, .34)); shape(kind); c = camera((0, -1, .62), (0, 9, .62 + (.75 if kind == "tall" else .35)), 26 if kind == "tall" else 30, None); c.data.clip_end = 9000; render_still(out()); soften(out(), .5)


def under(kind):
    sky("spiaggia_di_mondello", 4.2, 32, True, (.74, 1.0, .98)); m = bpy.data.materials.new("surf"); m.use_nodes = True; n, l = nodes(m); n.remove(n["Principled BSDF"]); o = n["Material Output"]; g = n.new("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value = 1.33; g.inputs["Roughness"].default_value = .0; g.inputs["Color"].default_value = (.80, .98, .97, 1)
    z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 1.6; z.inputs["Detail"].default_value = 5; tc = n.new("ShaderNodeTexCoord"); l.new(tc.outputs["Object"], z.inputs["Vector"]); bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .10; l.new(z.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], g.inputs["Normal"])
    cd = n.new("ShaderNodeCameraData"); f = math_(n, l, "SUBTRACT", 1.0, math_(n, l, "EXPONENT", math_(n, l, "MULTIPLY", cd.outputs["View Distance"], -.062))); em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (.012, .37, .45, 1); em.inputs["Strength"].default_value = 1; mx = n.new("ShaderNodeMixShader"); l.new(f, mx.inputs[0]); l.new(g.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs["Surface"])
    swell(m, 1.05, 7, (0, -40, 0), 40, 19, 5, 5)
    e = bpy.data.materials.new("deep"); e.use_nodes = True; n, l = nodes(e); n.remove(n["Principled BSDF"]); em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (.012, .37, .45, 1); l.new(em.outputs[0], n["Material Output"].inputs["Surface"])      # the blue all round, and below
    lathe("deep", [(0, -30), (95, -30), (95, -.6)], e, 60); sun("sun", 18, 20, 5, 2, (1, .97, .9)); shape(kind); c = camera((0, 0, -3.1), (0, 6, -3.1 + (4.2 if kind == "tall" else 2.7)), 20 if kind == "tall" else 24, None); c.data.clip_end = 500; render_still(out()); soften(out(), .8)


def fog(F, col, thick, start=0.0):
    """the water between the lens and everything: the distance is rendered once more, as a grey, and the blue laid in by it"""
    m = bpy.data.materials.new("far"); m.use_nodes = True; n, l = nodes(m); n.remove(n["Principled BSDF"]); cd = n.new("ShaderNodeCameraData"); em = n.new("ShaderNodeEmission"); l.new(math_(n, l, "DIVIDE", cd.outputs["View Distance"], 40.0), em.inputs["Strength"]); l.new(em.outputs[0], n["Material Output"].inputs["Surface"])
    SC.view_layers[0].material_override = m; SC.world = bpy.data.worlds.new("w"); SC.world.use_nodes = True; SC.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); keep = SC.view_settings.view_transform; SC.view_settings.view_transform = "Raw"; s = SC.cycles.samples; SC.cycles.samples = 16; D = F[:-4] + "-far.png"; render_still(D); SC.view_settings.view_transform = keep; SC.cycles.samples = s; SC.view_layers[0].material_override = None
    a = np.asarray(Image.open(F).convert("RGB"), np.float32) / 255; d = np.asarray(Image.open(D).convert("L").resize((a.shape[1], a.shape[0])), np.float32) / 255; d = np.where(d <= .0405, d / 12.92, ((d + .055) / 1.055) ** 2.4) if d.max() > .99 and False else d; k = 1 - np.exp(-np.clip(d * 40 - start, 0, 99) * thick); os.remove(D)
    H = a.shape[0]; y = np.linspace(0, 1, H)[:, None, None]; c = np.array(col[0]) * (1 - y) + np.array(col[1]) * y; tint = np.array([.88, .99, 1.0]); a = a * (tint * (1 - k[..., None]) + (1 - tint) * 0) + c * k[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(F)


def coral(at, h, mat, seed, r=.05):
    R = np.random.default_rng(seed)
    def grow(p, d, l_, r_, k):
        q = [p + d * l_ * i / 6 + Vector(R.normal(0, .004, 3)) * i for i in range(7)]; tube("coral", [tuple(v) for v in q], r_, mat)
        ball(tuple(q[-1]), r_ * 1.12, mat, 16)
        if k:
            for _ in range(R.integers(2, 4)): grow(q[-1], (d + Vector((R.normal(0, .42), R.normal(0, .42), R.uniform(.25, .6)))).normalized(), l_ * R.uniform(.62, .86), r_ * .86, k - 1)
    for _ in range(4): grow(Vector(at) + Vector((R.normal(0, .08), R.normal(0, .08), 0)), Vector((R.normal(0, .45), R.normal(0, .45), 1)).normalized(), h * .34, r, 3)


def bumpy(name, c, scale, k=.6):
    m, n, l, b = principled(name, c, .75); v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = scale; tc = n.new("ShaderNodeTexCoord"); l.new(tc.outputs["Object"], v.inputs["Vector"]); bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = k; bp.inputs["Distance"].default_value = .01; l.new(v.outputs["Distance"], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"]); b.inputs["Subsurface Weight"].default_value = .2; return m


def bed(kind):
    w = SC.world; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.02, .20, .30, 1); bg.inputs[1].default_value = .55; m = scanned("sand", "coast_sand_01", .8, (1.0, .90, .74), .9, 1.1, 1, (.75, .95), .6, .003); n, l = nodes(m); b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    k = 300 if TEST else 700; X, Y = 13, 26; gx, gy = np.meshgrid(np.linspace(-X, X, k), np.linspace(-2, Y, k)); wob = smooth_noise((k, k), k / 22, 3); g = .030 * np.sin(gy * 9 + 1.6 * np.sin(gx * 1.1) + 2.2 * wob) * (.5 + .5 * smooth_noise((k, k), k / 9, 7).clip(-1, 1)) + .30 * smooth_noise((k, k), k / 7, 4) * np.clip((np.hypot(gx, (gy - 2) * .7) - 1.6) / 3, 0, 1)
    i = np.arange(k * k).reshape(k, k); mesh("bed", np.stack([gx.ravel(), gy.ravel(), g.ravel()], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), m, None, True, 180)
    s = 1 if kind == "tall" else 1.75
    for x, y, t, q in ((-1.75 * s, 4.6, 30, .11), (2.0 * s, 5.4, 200, .13), (-3.4 * s, 9.5, 90, .2), (4.4 * s, 12, 150, .26)): load("coast_rocks_01", (x, y, -.22), (0, 0, t), q)
    pink, cream, rust = bumpy("pink", (1.0, .16, .20), 60), bumpy("cream", (1.0, .62, .26), 60), bumpy("rust", (1.0, .27, .05), 60)
    for x, y, h, mt, sd in ((-1.15 * s, 3.2, .62, pink, 1), (-1.75 * s, 3.9, .95, cream, 2), (1.35 * s, 3.5, .78, rust, 3), (1.95 * s, 4.3, 1.05, pink, 4), (-2.7 * s, 6.4, 1.2, rust, 5), (2.9 * s, 7.4, 1.3, cream, 6)): coral((x, y, -.05), h, mt, sd, .042)
    gr = leaf_mat("weed", (.05, .20, .10), (.20, .50, .16)); R = np.random.default_rng(8)
    for cx, cy in ((-2.2 * s, 4.7), (2.5 * s, 5.0), (-1.45 * s, 3.45), (3.6 * s, 8.2), (-4.1 * s, 8.8), (1.7 * s, 6.2)):
        V, F = [], []
        for _ in range(70):
            x, y = cx + R.normal(0, .26), cy + R.normal(0, .26); h, a, ph, wd = R.uniform(.4, 1.25), R.uniform(0, 6.28), R.uniform(0, 6), R.uniform(.012, .022); q = len(V)
            for j in range(9): u = j / 8; ox = .16 * u * math.sin(ph + u * 3.4) + .22 * u * u; ww = wd * (1 - u ** 3); V += [(x + ox - ww * math.cos(a), y - ww * math.sin(a), h * u - .03), (x + ox + ww * math.cos(a), y + ww * math.sin(a), h * u - .03)]
            F += [(q + 2 * j, q + 2 * j + 1, q + 2 * j + 3, q + 2 * j + 2) for j in range(8)]
        mesh("weed", V, F, gr, None, True, 180)
    sun("sun", 20, 74, 3.2, 1.5, (1, .98, .86)); L = bpy.data.lights.new("pool", "SPOT"); L.energy = 2600; L.spot_size = math.radians(34 if kind == "tall" else 48); L.spot_blend = 1; L.shadow_soft_size = .12; L.color = (1, .97, .84); o = bpy.data.objects.new("pool", L); SC.collection.objects.link(o); o.location = (1.2, 1.6, 9); o.rotation_euler = (o.location - Vector((0, 2.6, 0))).to_track_quat("Z", "Y").to_euler()      # the net of light itself is drawn by the page
    shape(kind); c = camera((0, -1.7, 1.55), (0, 3.4, .72 if kind == "tall" else .45), 24, None); c.data.clip_end = 100; F = out(); render_still(F); fog(F, ((.010, .16, .27), (.02, .34, .42)), .105, 2.2); soften(F, .6)


SHELLS = dict(a=((.90, .24, .20), (1, .62, .50)), b=((.92, .55, .16), (1, .84, .55)), c=((.40, .20, .55), (.80, .58, .85)))
def valve(colour, up, turn):
    """one half of a scallop: ribs fanning from the hinge at the origin, scalloped at the rim"""
    na, nr = 340, 90; A, B = math.radians(84), []; V, UV = [], []; ribs = 17
    for i in range(na):
        t = -A + 2 * A * i / (na - 1); rim = (1.0 + .035 * math.cos(ribs * math.pi * t / A)) * max(.16, math.cos(t)) ** .62
        for j in range(nr):
            u = j / (nr - 1); r = u * rim; dome = (.36 if up else .30) * (math.sin(math.pi * min(1, u ** .62)) ** .8 if u < 1 else 0) * (1 - .80 * abs(t / A) ** 2.2); rib = .028 * u ** 1.2 * math.cos(ribs * math.pi * t / A); ring_ = .004 * math.sin(u * 46) * u
            ear = 0; V.append((r * math.sin(t) * 1.06 + ear, -r * math.cos(t) - 0, dome + rib + ring_))
    F = [(i * nr + j, (i + 1) * nr + j, (i + 1) * nr + j + 1, i * nr + j + 1) for i in range(na - 1) for j in range(nr - 1)]
    m, n, l, b = principled("shell", colour[0], .34); b.inputs["Coat Weight"].default_value = .35; b.inputs["Subsurface Weight"].default_value = .12; tc = n.new("ShaderNodeTexCoord"); ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(tc.outputs["Object"], ln.inputs[0]); wv = math_(n, l, "MULTIPLY_ADD", math_(n, l, "SINE", math_(n, l, "MULTIPLY", ln.outputs["Value"], 21.0)), .5, .5); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 5; l.new(tc.outputs["Object"], z.inputs["Vector"]); mx = n.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = (*colour[0], 1); mx.inputs[2].default_value = (*colour[1], 1); l.new(math_(n, l, "MULTIPLY", wv, math_(n, l, "MULTIPLY", z.outputs["Fac"], .8)), mx.inputs[0])
    gm = n.new("ShaderNodeNewGeometry"); inn = n.new("ShaderNodeMixRGB"); inn.inputs[2].default_value = (1, .80, .76, 1); l.new(mx.outputs[0], inn.inputs[1]); l.new(gm.outputs["Backfacing"] if up else gm.outputs["Backfacing"], inn.inputs[0]); l.new(inn.outputs[0], b.inputs["Base Color"])
    o = mesh("valve", V, F, m, None, True, 180); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = .012; o.matrix_world = Matrix_(-turn, "X") if up else mathutils.Matrix.Diagonal((1, 1, -1, 1)); return o


def shell(k, open_):
    sky("spiaggia_di_mondello", .7, 32, False, (.72, .98, 1.02)); SC.render.film_transparent = True; valve(SHELLS[k], True, 72 if open_ else 1); valve(SHELLS[k], False, 0); tube("hinge", [(x, .015, .0) for x in np.linspace(-.42, .42, 12)], .045, principled("hinge", SHELLS[k][0], .4)[0])
    if open_: p, n, l, b = principled("pearl", (.93, .90, .87), .13); b.inputs["Coat Weight"].default_value = 1; b.inputs["Thin Film Thickness"].default_value = 420; b.inputs["Thin Film IOR"].default_value = 1.4; b.inputs["Subsurface Weight"].default_value = .3; ball((0, -.52, -.03), .19, p, 96); point((0, -.75, .35), 9, (1, .93, .85), .1)
    sun("sun", 20, 38, 3.4, 1.5, (1, .98, .90)); area("fill", (0, -3, 1.6), (0, -.5, .1), (2, 2), 40, (.75, 1, 1)); size(1000, 1000); camera((0, -3.3, 2.7), (0, -.42, .30), 52, None); render_still(out())


def sheet(draw, w=420, frames=24):
    """24 pictures of one loop on one sheet"""
    size(w, w); S_ = SC.render.resolution_x; o = Image.new("RGBA", (S_ * 6, S_ * 4)); step = 6 if TEST else 1
    for i in range(0, frames, step): draw(i / frames); F = out("-one"); render_still(F); o.paste(Image.open(F).convert("RGBA"), (i % 6 * S_, i // 6 * S_)); os.remove(F)
    o.save(out())


def manta():
    """from below, against the light: a dark kite with a pale edge, its wings one long wave"""
    SC.render.film_transparent = True; m, n, l, b = principled("skin", (.012, .05, .075), .5); b.inputs["Emission Color"].default_value = (.01, .10, .14, 1); b.inputs["Emission Strength"].default_value = .5; belly, *_ = principled("belly", (.32, .52, .56), .5); area("sky", (0, 1, 8), (0, 0, 0), (9, 9), 900, (.7, 1, 1)); area("up", (0, 0, -7), (0, 0, 0), (6, 6), 60, (.3, .9, 1)); hold = []
    def draw(t):
        for o in hold: bpy.data.objects.remove(o, do_unlink=True)
        hold.clear(); V, F = [], []; na, nb = 101, 41; ph = 2 * math.pi * t
        for i in range(na):
            s = -1 + 2 * i / (na - 1); a = abs(s); lead = .62 - .30 * a ** 1.4 - .52 * a ** 5; trail = -.62 + .72 * a ** .75 + .10 * math.sin(a * math.pi) - .42 * a ** 6; lift = .62 * a ** 1.9 * math.sin(ph - a * 1.5)
            for j in range(nb): v = j / (nb - 1); y = lead + (trail - lead) * v; th = .115 * (1 - a ** .8) * math.sin(math.pi * v) ** .7 + .004; V.append((s * 1.55 * (1 - .08 * math.sin(ph) ** 2), y, lift + th - .10 * a * (v - .4) * math.cos(ph - a * 1.5)))
        q = len(V); V += [(x, y, z - 2 * (.115 * (1 - abs(-1 + 2 * (k // nb) / (na - 1)) ** .8) * math.sin(math.pi * (k % nb) / (nb - 1)) ** .7 + .004)) for k, (x, y, z) in enumerate(V[:q])]
        F = [(i * nb + j, (i + 1) * nb + j, (i + 1) * nb + j + 1, i * nb + j + 1) for i in range(na - 1) for j in range(nb - 1)]; hold.append(mesh("back", V[:q], F, m, None, True, 180)); hold.append(mesh("belly", V[q:], [f[::-1] for f in F], belly, None, True, 180))
        for sx in (-1, 1): hold.append(tube("horn", [(sx * .13, .55, .0), (sx * .15, .68, -.01), (sx * .125, .80, -.03)], .032, m))
        hold.append(tube("tail", [(.03 * math.sin(ph - u * 2) * u, -.58 - u * 1.15, .02) for u in np.linspace(0, 1, 14)], .011, m))
    camera((0, -.25, -9), (0, -.25, 0), 92, None); sheet(draw)


def jelly():
    """a moon jelly: a clear bell that closes and opens, its ribbons a beat behind"""
    SC.render.film_transparent = True; SC.world.node_tree.nodes["Background"].inputs[1].default_value = .0; m = bpy.data.materials.new("bell"); m.use_nodes = True; n, l = nodes(m); n.remove(n["Principled BSDF"]); lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; em = n.new("ShaderNodeEmission"); ra = n.new("ShaderNodeMixRGB"); ra.inputs[1].default_value = (.95, .42, .55, 1); ra.inputs[2].default_value = (.72, .92, 1, 1); l.new(lw.outputs["Facing"], ra.inputs[0]); l.new(ra.outputs[0], em.inputs[0]); em.inputs[1].default_value = 2.4; tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader"); l.new(math_(n, l, "MULTIPLY_ADD", math_(n, l, "POWER", lw.outputs["Facing"], 1.7), .80, .11), mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n["Material Output"].inputs["Surface"]); SC.cycles.transparent_max_bounces = 40; hold = []
    warm = m.copy(); next(x for x in warm.node_tree.nodes if x.type == "MIX_RGB").inputs[2].default_value = (1, .62, .60, 1)
    def draw(t):
        for o in hold: bpy.data.objects.remove(o, do_unlink=True)
        hold.clear(); p = .5 - .5 * math.cos(2 * math.pi * t); p = p ** 1.4; W, H = 1.0 - .24 * p, .62 + .20 * p
        def ring(r0, r1, z1, wob, mat, name): 
            V, F = [], []; na, nr = 160, 40
            for i in range(na):
                a = 2 * math.pi * i / na
                for j in range(nr): u = j / (nr - 1); r = r0 + (r1 - r0) * math.sin(u * math.pi / 2) - .10 * p * max(0, u - .8) * 5 * r1; z = z1 * math.cos(u * math.pi / 2 * 1.06); rr = r * (1 + wob * u ** 4 * math.cos(16 * a)); V.append((rr * math.cos(a), rr * math.sin(a), z))
            F = [(i * nr + j, (i + 1) % na * nr + j, (i + 1) % na * nr + j + 1, i * nr + j + 1) for i in range(na) for j in range(nr - 1)]; hold.append(mesh(name, V, F, mat, None, True, 180))
        ring(0, W, H, .022, m, "bell"); ring(0, W * .80, H * .66, .0, m, "inner")
        for k in range(4): a = k * math.pi / 2 + .5; hold.append(tube("gonad", [(W * .30 * math.cos(a) + .17 * W * math.cos(b_), W * .30 * math.sin(a) + .17 * W * math.sin(b_), H * .58) for b_ in np.linspace(0, 2 * math.pi, 30)], .022, warm, True))
        for k in range(5):
            a = k * 1.2566 + .3; V, F = [], []
            for j in range(60): u = j / 59; sw = .10 * u * math.sin(6 * u + k - 2 * math.pi * t); x, y = .16 * math.cos(a) * (1 + u) + sw, .16 * math.sin(a) * (1 + u) + sw * .6; w = .085 * (1 - u) ** .7 * (1 + .55 * math.sin(u * 44 + k)); V += [(x - w, y, .30 - 1.75 * u), (x + w, y + .03, .30 - 1.75 * u)]
            F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(59)]; hold.append(mesh("arm", V, F, warm, None, True, 180))
        for k in range(26): a = k * 2 * math.pi / 26; hold.append(tube("thread", [((W * .92 - .12 * u) * math.cos(a) + .09 * u * math.sin(5 * u + k * .5 - 2 * math.pi * t), (W * .92 - .12 * u) * math.sin(a), .02 - (1.15 + .35 * math.sin(k * 2.4)) * u) for u in np.linspace(0, 1, 16)], .0045, m))
    camera((0, -9.5, -.9), (0, 0, -.45), 92, None); sheet(draw)


def fish():
    SC.render.film_transparent = True; sky("spiaggia_di_mondello", .6, 32, False, (.75, 1, 1.05)); m, n, l, b = principled("scale", (.72, .82, .86), .22, 1.0); tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sp.inputs[0]); ra = n.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; e[0].position, e[0].color = .36, (.86, .93, .95, 1); e[1].position, e[1].color = .62, (.03, .14, .20, 1); l.new(math_(n, l, "MULTIPLY_ADD", sp.outputs[2], 2.2, .5), ra.inputs[0]); l.new(ra.outputs[0], b.inputs["Base Color"]); V = []; na, nb = 60, 32
    for i in range(na):
        u = i / (na - 1); h = .20 * (math.sin(math.pi * min(1, u * 1.02) ** .72) ** .85) * (1 - .55 * u) * 1.5 + .012
        for j in range(nb): a = 2 * math.pi * j / nb; V.append((u * 1.5 - .75, .42 * h * math.cos(a), h * math.sin(a)))
    mesh("body", V, [(i * nb + j, (i + 1) * nb + j, (i + 1) * nb + (j + 1) % nb, i * nb + (j + 1) % nb) for i in range(na - 1) for j in range(nb)], m, None, True, 180); fin, *_ = principled("fin", (.25, .42, .48), .4)
    mesh("tail", [(.66, 0, 0), (1.02, .0, .24), (.90, 0, 0), (1.02, 0, -.24)], [(0, 1, 2), (0, 2, 3)], fin, None, False); mesh("top", [(-.15, 0, .20), (.12, 0, .31), (.24, 0, .15)], [(0, 1, 2)], fin, None, False); mesh("low", [(.1, 0, -.18), (.24, 0, -.28), (.32, 0, -.13)], [(0, 1, 2)], fin, None, False); ball((-.56, -.055, .045), .028, principled("eye", (.01, .01, .01), .1)[0], 24); sun("sun", 10, 60, 3, 2, (1, 1, 1)); size(500, 220); camera((.1, -9, .4), (.1, 0, 0), 150, None); render_still(out())


a = NAME.split("-")
dict(over=lambda: over(a[1]), under=lambda: under(a[1]), bed=lambda: bed(a[1]), shell=lambda: shell(a[1], len(a) > 2), manta=manta, jelly=jelly, fish=fish)[a[0]]()
