"""Nine bolder ideas, three for each theme still to come. Pictures to choose from, not parts of a page.
  blender -b --python-use-system-env -P bold_ideas.py -- <scene> <out dir> [test]      (test: small, few samples)
scenes: wisteria | lake | poppies (flowers)   fireworks | candles | island (venue)   palace | burst | luck (slots)
by day: wisteria_day | meadow | island_day | cliff | luck_day | burst_day
What the gates taught: big scale, deep colour, one strong light from behind."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS
import new_ideas as I, options as O
from new_ideas import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS; AFTER = I.AFTER
GOLD = (1.0, .70, .30); LIGHT = "cormorant-garamond-300-normal.ttf"; col = lambda: bpy.context.scene.collection


def kept(o):
    """only the mesh, to be used many times over"""
    me = o.data; bpy.data.objects.remove(o); return me


def again(me, loc, rot=(0, 0, 0), s=1.0):
    o = bpy.data.objects.new("i", me); o.location = loc; o.rotation_euler = rot; o.scale = (s,) * 3 if np.isscalar(s) else s; col().objects.link(o); return o


def joined(L):
    bpy.ops.object.select_all(action="DESELECT")
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); return kept(bpy.context.view_layer.objects.active)


def bulbs(P, r, mat, seg=10):
    me = kept(ball((0, 0, 0), r, mat, seg)); [again(me, p) for p in P]


def quads(name, Q, mat):
    """many flat panes facing the camera: (x, y, z, width, height), z at the foot"""
    V, F = [], []
    for x, y, z, w, h in Q: i = len(V); V += [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)]; F.append((i, i + 1, i + 2, i + 3))
    return mesh(name, V, F, mat, None, False)


def lit(name, k):
    """a material whose own picture shines"""
    n, l = bpy.data.materials[name].node_tree.nodes, bpy.data.materials[name].node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); l.new(next(x for x in n if x.type == "TEX_IMAGE").outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = k


def far_sun(z, r, colour, k, y=420):
    o = ball((0, y, z), r, glow("sun", colour, k), 96); o.visible_diffuse = o.visible_shadow = False; return o


def hills(y, h, colour, seed, w=400, n=160):
    q = smooth_noise((1, n), (0, 9), seed)[0]; q = (q - q.min()) / (np.ptp(q) + 1e-6); X = np.linspace(-w, w, n); mesh("hill", [(x, y, -5) for x in X] + [(x, y, h * (.25 + .75 * k)) for x, k in zip(X, q)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], glow("hill", colour, 1), None, False)


def heart(s, c, n=60):
    return [(c[0] + s * 16 * math.sin(a) ** 3 / 17, c[1], c[2] + s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def blue(im):
    """a deep blue behind the picture, thin enough for the stars to come through"""
    a = np.asarray(im.convert("RGBA"), np.float32) / 255; H, W = a.shape[:2]; y = (np.mgrid[0:H, 0:W][0] / H)[..., None]; c = np.array((.020, .040, .17)) * (1 - y) + np.array((.10, .20, .52)) * y; t = (1 - a[..., 3:]) * .80; al = a[..., 3:] + t; q = (a[..., :3] * a[..., 3:] + c * t) / np.maximum(al, 1e-4); return Image.fromarray((np.clip(np.concatenate([q, al], -1), 0, 1) * 255).astype(np.uint8), "RGBA")


def shade(cy, r, k):
    """a quiet place for the names"""
    def f(im):
        a = np.asarray(im.convert("RGB"), np.float32); H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W] / H; g = np.exp(-((y - cy) / r) ** 2 - ((x - .5 * W / H) / (r * 4)) ** 4); return Image.fromarray((a * (1 - k * g[..., None])).astype(np.uint8))
    return f


# ---------------------------------------------------------------- flowers
def wisteria():
    """a tunnel of wisteria over still water, the sun standing at its end"""
    grade([(0, (1.0, .50, .26)), (.12, (1.0, .36, .34)), (.35, (.72, .22, .52)), (.8, (.20, .10, .46))], .75); q = np.random.default_rng(3); R = []
    for i, (a, b) in enumerate((((.52, .30, .90), (.82, .64, 1.0)), ((.72, .34, .84), (.96, .70, .96)), ((.92, .46, .68), (1.0, .82, .88)))):
        m = translucent("w%d" % i, a, b, .5, .55, 7); P = []
        for k in range(210):
            t = q.uniform(0, 1) ** .85; r = .125 * (1 - t) ** .7 + .012; a_ = q.uniform(0, 6.283); d = (math.cos(a_), math.sin(a_), q.uniform(-.7, .3)); P.append(((d[0] * r * .55, d[1] * r * .55, -t), d, (d[0], d[1], 1.2), q.uniform(.045, .075) * (1 - .5 * t), .026 * (1 - .45 * t), .15))
        R.append(kept(feathers("raceme", P, m, 4)))
    W, L = 2.35, 24; roof = lambda x: 2.05 + 1.75 * math.sqrt(max(0, 1 - (x / (W + .1)) ** 2)); n = 0
    while n < 3000:
        x, y = q.uniform(-W, W), q.uniform(-2.5, L); side = abs(x) > 1.55
        if side and q.random() < .35: z = q.uniform(1.0, roof(x))                                                  # the walls hang lower
        else: z = roof(x) + q.uniform(-.1, .12)
        s = q.uniform(.55, 1.05) * (1.35 if side else .85); s = min(s, z - .12)
        if abs(x) < .75 + .03 * max(0, y - 6) and z - s < 2.0 + .02 * y: s = max(.25, z - 2.0 - .02 * y - q.uniform(0, .5))
        again(R[int(q.choice(3, p=[.52, .28, .20]))], (x, y, z), (q.normal(0, .05), q.normal(0, .05), q.uniform(0, 6.28)), (1.15, 1.15, s)); n += 1
    go = brass("gold", GOLD, .22, False)
    for y in range(-2, L + 1, 3): tube("rib", [(W * 1.06 * math.cos(a), y, 2.0 + 1.95 * math.sin(a)) for a in np.linspace(0, math.pi, 40)], .028, go); [tube("post", [(s * W * 1.06, y, -.2), (s * W * 1.06, y, 2.0)], .028, go) for s in (-1, 1)]
    G, D = [], []
    for _ in range(9000): x = q.uniform(-W, W); G.append((x * 1.06, q.uniform(-2, L), roof(x) + q.uniform(.0, .3))); D.append(q.normal(0, 1, 3) + (0, 0, -.5))
    leaves("green", G, D, .12, leaf_mat("g", (.05, .13, .04), (.30, .42, .10)))
    water("lake", (.05, .025, .06), .015, 2.4, 1, .10, .02, 0, -8, 900, 400); feathers("floating", [((q.uniform(-1.9, 1.9), q.uniform(-1, 20), .006), (*q.normal(0, 1, 2), 0), (0, 0, 1), .055, .024, .1) for _ in range(1000)], bpy.data.materials["w1"], 4); feathers("falling", [((q.normal(0, 1.1), q.uniform(.4, 14), q.uniform(.2, 3)), q.normal(0, 1, 3), q.normal(0, 1, 3), .055, .024, .2) for _ in range(150)], bpy.data.materials["w2"], 4)
    far_sun(6, 27, (1, .60, .28), 4.5); sun("s", 90, 9, 13, 1.0, (1, .56, .30)); area("end", (0, L + 1, 2.0), (0, 0, 1.6), (4, 3.4), 2300, (1, .56, .34)); area("front", (0, -3.5, 1.2), (0, 6, 2.6), (3, 1.4), 420, (.92, .72, 1)); [area("in", (0, y, .25), (0, y + .5, 3), (2.6, 2.6), 130, (1, .58, .56)) for y in (4, 9, 14, 19)]; AFTER.append(shade(.175, .075, .42)); lines(("Ana & Boris", .5, .175, .066, (255, 244, 232), LIGHT, -.006))
    cam = camera((0, -1.9, 1.10), (0, 10, 1.95), 27); cam.data.clip_end = 9000; halo(.5, .555, .11, (1, .62, .38), .40); rays(.5, .55, .42, (1, .66, .46), .6, .86); rich(1.22, 1.24)


def lake():
    """a rose as big as a house opens on a lake at night, lit from its own heart"""
    sc = bpy.context.scene; sc.render.film_transparent = True; grade([(0, (.07, .10, .32)), (.25, (.03, .05, .22)), (.7, (.008, .014, .08))], .8); q = np.random.default_rng(6); m = veined("petal", (1.0, .52, .20), (.93, .20, .27), (.98, .52, .50), .55); ax = Vector((0, -.95, 1)).normalized(); c = Vector((0, 13, 1.15))
    o = put(rose_mesh(60, 1.0, 5, .050, k=(30, 27)), m, c, ax, 7.2, 0); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; point(c + ax * 1.5, 1500, (1, .52, .20), .35); point(c + ax * .7, 900, (1, .42, .18), .3); [point(c + ax * .5 + Vector((1.9 * math.cos(a), 0, 1.0 * math.sin(a))), 260, (1, .36, .22), .3) for a in (.3, 1.5, 2.8)]
    water("lake", (.004, .010, .030), .02, 1.1, 3, .22, .05); hills(700, 62, (.010, .016, .055), 4); hills(500, 30, (.006, .010, .036), 9); small = [rose_mesh(26, .9, 90 + k, .04, k=(12, 11)) for k in range(3)]; wm = glow("wick", (1, .60, .24), 26)
    for _ in range(150):
        x, y = q.uniform(-7, 7), q.uniform(.6, 26)
        if abs(x) < .9 + .02 * y and y < 9 or math.hypot(x, y - 13) < 4.6 or abs(x) > .7 + y * .34: continue
        z = q.uniform(.34, .62); p = Vector((x, y, .06)); put(small[int(q.integers(3))], m, p, (q.normal(0, .12), -.25, 1), z); point(p + Vector((0, -.02, z * .42)), 5.5, (1, .52, .20), .03); ball(p + Vector((0, 0, z * .34)), .012, wm, 10)
    bulbs([(q.normal(0, 2.6), q.uniform(4, 15), .4 + abs(q.normal(0, 3.0))) for _ in range(150)], .007, glow("fly", (1, .60, .22), 12), 8); feathers("float", [((q.normal(0, 2.4), q.uniform(2.5, 10), .012), (*q.normal(0, 1, 2), 0), (0, 0, 1), .22, .10, .1) for _ in range(60)], m, 5)
    area("moon", (-9, 2, 12), (0, 13, 2), (4, 4), 900, (.36, .48, 1)); cam = camera((0, -4.2, 1.7), (0, 13, 4.1), 34); cam.data.clip_end = 6000; AFTER.append(lambda im: stars(im, .62, 1.25)); halo(.5, .60, .11, (1, .56, .28), .36); halo(.5, .60, .42, (1, .34, .28), .16); rays(.5, .60, .50, (1, .52, .34), .7, .74); lines(("Ana & Boris", .5, .135, .062, (255, 232, 208), LIGHT, -.004)); rich(1.2, 1.22)


def poppy(q, red, dark, green, wide=(.75, 1.25)):
    """one plant about .8 tall: a bent stem, four crumpled petals, a dark heart"""
    b = q.normal(0, .10, 2); top = Vector((b[0], b[1], .78)); L = [tube("stem", [(b[0] * t * t, b[1] * t * t, .78 * t) for t in np.linspace(0, 1, 9)], .0052, green)]; V, F = [], []; A, B = 18, 35; op = q.uniform(*wide)
    for k in range(5):
        a0 = k * 2.51 + q.normal(0, .1); i0 = len(V); w = 1.02; f = q.uniform(0, 6.28, 2); o = op * (1 + .10 * (k % 2))
        for j in range(A):
            t = j / (A - 1)
            for i in range(B): x = i / (B - 1) * 2 - 1; e = t * (1 - .10 * abs(x) ** 3); r = .012 + .115 * math.sin(e * 1.45) * o; z = .105 * e ** 1.7 * (1.35 - o * .85) + .007 * t ** 3 * (math.sin(x * 9 + f[0]) + .35 * math.sin(x * 23 + f[1])) + .004 * k * t; a = a0 + x * w * min(1, .35 + t); r += .008 * t ** 3 * math.sin(x * 7 + f[1]); V.append(top + Vector((r * math.cos(a), r * math.sin(a), z)))
        F += [(i0 + j * B + i, i0 + j * B + i + 1, i0 + (j + 1) * B + i + 1, i0 + (j + 1) * B + i) for j in range(A - 1) for i in range(B - 1)]
    L.append(mesh("petals", V, F, red, None, True, 180)); L.append(lathe("pod", [(0, -.012), (.012, -.004), (.015, .014), (.018, .022), (0, .026)], dark, 16)); L[-1].location = top; L.append(feathers("stamen", [(top, (math.cos(a), math.sin(a), 1.0), (0, 0, 1), .030, .0022, 0) for a in np.linspace(0, 6.28, 26)], dark, 2)); return joined(L)


def poppies(kinds=None):
    """a field of poppies with the whole sunset coming through their petals"""
    grade([(0, (1.0, .46, .10)), (.10, (1.0, .30, .07)), (.26, (.95, .13, .10)), (.50, (.46, .05, .26)), (.85, (.07, .025, .20))], .75); q = np.random.default_rng(9); red = translucent("red", (.90, .030, .016), (1.0, .13, .04), .5, .60, 9); dark = principled("dark", (.012, .008, .014), .6)[0]; green = translucent("stem", (.05, .11, .03), (.12, .18, .04), .6, .3, 9); ME = [poppy(q, red, dark, green) for _ in range(7)] if not kinds else [poppy(q, a, b, green, (.42, .95)) for a, b in kinds(red, dark) for _ in range(3)]
    H = lambda x, y: .30 * math.sin(x * .16 + 1) * min(1, y / 8) + .012 * max(0, y - 6); n = 0
    while n < (3600 if kinds else 8500):
        y = .35 + 75 * q.random() ** 1.9; x = q.uniform(-1, 1) * (1.2 + .42 * y)
        again(ME[int(q.integers(len(ME)))], (x, y, H(x, y) - q.uniform(0, .34 if kinds else .20)), (q.normal(0, .12 if kinds else .07), q.normal(0, .12 if kinds else .07), q.uniform(0, 6.28)), q.uniform(.62, 1.10) if kinds else q.uniform(.75, 1.15)); n += 1
    tuft = [kept(feathers("tuft", [((q.normal(0, .06), q.normal(0, .06), 0), (q.normal(0, .28), q.normal(0, .28), 1), (q.normal(0, 1), -1, 0), q.uniform(.25, .62), .0045, q.normal(0, .2)) for _ in range(26)], green, 5)) for _ in range(5)]
    for _ in range(26000 if kinds else 9000): y = .4 + 58 * q.random() ** 2.0; x = q.uniform(-1, 1) * (1.2 + .42 * y); again(tuft[int(q.integers(5))], (x, y, H(x, y) - .03), (0, 0, q.uniform(0, 6.28)), q.uniform(1.0, 1.45) if kinds else q.uniform(.7, 1.15))
    k = 60; X, Yy = np.meshgrid(np.linspace(-60, 60, k), np.linspace(-2, 120, k)); i = np.arange(k * k).reshape(k, k); mesh("earth", [(a, b, H(a, b) - .06) for a, b in zip(X.ravel(), Yy.ravel())], np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), principled("earth", (.05, .035, .015), .95)[0], None, True, 180); hills(900, 48, (.42, .07, .09), 5); hills(600, 24, (.20, .03, .06), 12)
    feathers("fly", [((q.normal(0, 1.4), q.uniform(1.2, 9), q.uniform(.5, 3.6)), q.normal(0, 1, 3), q.normal(0, 1, 3), .075, .038, .2) for _ in range(120)], red, 5); bulbs([(q.normal(0, 1.6), q.uniform(1, 9), q.uniform(.4, 2.2)) for _ in range(220)], .0028, glow("dust", (1, .60, .22), 22), 6)
    far_sun(47, 44, (1, .50, .14), 5); sun("s", 90, 7, 12, 1.0, (1, .46, .16)); area("front", (-1.5, -2.5, 3.4), (0, 3, .8), (3, 2), 190, (1, .56, .52)); cam = camera((0, -1.0, 1.42), (0, 10, 1.38), 30, 5.6, 3.6); cam.data.clip_end = 9000; halo(.5, .475, .15, (1, .56, .20), .40); rays(.5, .475, .40, (1, .56, .24), .6, .84); lines(("Ana & Boris", .5, .165, .070, (255, 238, 214), LIGHT, -.004)); rich(1.2, 1.24)


# ---------------------------------------------------------------- venue
def firework(c, r, colour, n, seed, k=9, fall=.22, w=.026):
    """one burst: a trail for every spark, bending down as it goes out"""
    q = np.random.default_rng(seed); cu = bpy.data.curves.new("burst", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = w; cu.bevel_resolution = 0; tips = []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; s = math.sqrt(1 - z * z); d = Vector((s * math.cos(a), s * math.sin(a), z)); L = r * q.uniform(.82, 1.06); a0 = q.uniform(.12, .38); sp = cu.splines.new("POLY"); sp.points.add(11)
        for j, p in enumerate(sp.points): t = a0 + (1 - a0) * j / 11; v = Vector(c) + d * L * t - Vector((0, 0, r * fall * t * t)); p.co = (*v, 1); p.radius = .12 + .88 * (j / 11) ** 1.6
        tips.append(v)
    o = bpy.data.objects.new("burst", cu); col().objects.link(o); cu.materials.append(glow("burst", colour, k)); bulbs(tips, w * 1.7, glow("tip", tuple(.5 + .5 * x for x in colour), k * 2.2), 6)


def fireworks():
    """a palace across the water on the night, and the sky going off above it"""
    grade([(0, (.10, .07, .26)), (.20, (.035, .030, .16)), (.7, (.006, .008, .05))], .8); q = np.random.default_rng(5); st = principled("stone", (.78, .68, .54), .8)[0]; rf = principled("roof", (.10, .12, .20), .5)[0]; wn = glow("win", (1, .60, .22), 5); go = brass("gold", GOLD, .25, False); Y = 62; Q = []; dark = principled("bush", (.012, .030, .016), .9)[0]
    box("terrace", (52, 14, 1.4), (0, Y + 3, .7), st, .05)
    for i in range(7): box("stair", (11 - .5 * i, .7, .22), (0, Y - 4.6 + i * .6, .12 + i * .2), st, .02)
    def wing(x, w, h, d, floors, bays, y=0):
        box("wing", (w, 9, h), (x, Y + 5 - d, 1.4 + h / 2), st, .05); [box("band", (w + .5, 9.5, .32), (x, Y + 5 - d, 1.4 + z), st, .05) for z in (h, h * .52)]; f = Y + .5 - d
        for i in range(bays):
            u = x - w / 2 + w * (i + .5) / bays
            for z, hh in ((.9, h * .34), (h * .60, h * .27))[:floors]: Q.append((u, f - .03, 1.4 + z, w / bays * .46, hh)); box("sill", (w / bays * .62, .22, .16), (u, f - .1, 1.4 + z - .1), st, .02); box("head", (w / bays * .62, .22, .2), (u, f - .1, 1.4 + z + hh + .12), st, .02)
            lathe("col", rounded([(0, 0), (.26, 0), (.20, .25), (.17, h - .5), (.28, h - .15), (0, h - .15)], .03), st, 20).location = (x - w / 2 + w * i / bays, f - .25, 1.4)
        lathe("col", rounded([(0, 0), (.26, 0), (.20, .25), (.17, h - .5), (.28, h - .15), (0, h - .15)], .03), st, 20).location = (x + w / 2, f - .25, 1.4)
    def mansard(x, w, z, h, d): y0, y1 = Y + .4 - d, Y + 9.6 - d; a = 1.5; mesh("roof", [(x - w / 2, y0, z), (x + w / 2, y0, z), (x + w / 2, y1, z), (x - w / 2, y1, z), (x - w / 2 + a, y0 + a, z + h), (x + w / 2 - a, y0 + a, z + h), (x + w / 2 - a, y1 - a, z + h), (x - w / 2 + a, y1 - a, z + h)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], rf, None, False); tube("crest", [(x - w / 2 + a, y0 + a, z + h), (x + w / 2 - a, y0 + a, z + h)], .09, go)
    for s in (-1, 1): wing(s * 10.5, 11, 6.6, 0, 2, 5); mansard(s * 10.5, 11.6, 8.1, 2.6, 0); wing(s * 19, 6.5, 7.6, 1.6, 2, 3); mansard(s * 19, 7.2, 9.1, 3.8, 1.6); [(Q.append((s * 10.5 + u, Y + .75, 8.7, .75, 1.1)), box("dormer", (1.1, 1.2, 1.7), (s * 10.5 + u, Y + 1.4, 9.2), st, .03)) for u in (-3.4, 0, 3.4)]
    wing(0, 10, 8.6, 2.4, 2, 5); mesh("ped", [(-5.6, Y - 2.4, 10.1), (5.6, Y - 2.4, 10.1), (0, Y - 2.4, 12.3), (-5.6, Y - 1, 10.1), (5.6, Y - 1, 10.1), (0, Y - 1, 12.3)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], st, None, False); lathe("drum", rounded([(0, 0), (3.6, 0), (3.6, .5), (3.2, .6), (3.2, 3.0), (3.7, 3.2), (3.7, 3.5), (0, 3.5)], .08), st, 80).location = (0, Y + 3, 10.6); lathe("dome", [(3.35 * math.cos(a), 3.9 * math.sin(a)) for a in np.linspace(0, 1.45, 30)] + [(.42, 3.95), (.42, 5.0), (.62, 5.1), (.2, 5.9), (.05, 7.0), (0, 7.4)], rf, 80).location = (0, Y + 3, 14.0); [tube("rib", [(3.38 * math.cos(b) * math.cos(a), Y + 3 + 3.38 * math.cos(b) * math.sin(a), 14 + 3.93 * math.sin(b)) for b in np.linspace(0, 1.45, 16)], .07, go) for a in np.linspace(0, 6.283, 17)[:-1]]
    [Q.append((3.25 * math.sin(a), Y + 3 - 3.25 * math.cos(a) - .05, 11.6, .62 * math.cos(a) + .06, 1.7)) for a in np.linspace(-1.2, 1.2, 7)]; quads("windows", Q, wn); [area("wash", (x, Y - 5.5, 1.6), (x, Y + 1, 8), (4, .5), 330, (1, .54, .22)) for x in (-19, -10.5, -3, 3, 10.5, 19)]
    W = 5.4; water("pool", (.004, .006, .018), .012, .9, 1, .10, .035, 0, -10, Y - 5, W); gr = principled("lawn", (.012, .028, .012), .95)[0]; [box("lawn", (60, Y + 4, .3), (s * (W + 30.4), Y / 2 - 7, .02), gr, .02) for s in (-1, 1)]; [box("edge", (.7, Y + 3, .36), (s * (W + .3), Y / 2 - 7, .04), st, .03) for s in (-1, 1)]; g = glow("lamp", (1, .52, .17), 4)
    for i in range(13):
        for s in (-1, 1): y = 4 + i * 4.3; lathe("yew", [(0, 0), (.85, .1), (.70, 1.2), (.32, 2.6), (0, 3.4)], dark, 24).location = (s * (W + 2.0), y + 2.1, .15); ball((s * (W + .3), y, .42), .11, g, 24); point((s * (W + .3), y, .62), 26, (1, .54, .2), .06)
    for c, r, k, n, sd in (((-1.0, 84, 38), 13.0, (1, .60, .20), 330, 1), ((-10.5, 96, 30), 8.5, (1, .14, .28), 210, 2), ((10.0, 92, 33), 9.0, (.48, .44, 1.0), 220, 3), ((6.5, 80, 24.5), 5.0, (1, .78, .46), 90, 4), ((-7.0, 82, 22), 4.4, (1, .40, .62), 80, 5), ((13, 100, 47), 6.5, (1, .24, .34), 150, 6)): firework(c, r, k, n, sd, 3.4)
    [tube("rise", [(x0 + (x1 - x0) * t, 84, 8 + (z - 8) * t) for t in np.linspace(.25, 1, 12)], .035, glow("rise", (1, .66, .34), 2.2)) for x0, x1, z in ((0, -1.5, 41), (8, 6.5, 24.5))]
    lines(("Ana & Boris", .5, .095, .064, (255, 238, 210), LIGHT, -.005)); cam = camera((0, -3.5, 1.9), (0, 60, 17.5), 31); cam.data.clip_end = 6000; halo(.48, .33, .15, (1, .54, .22), .24); halo(.24, .41, .10, (1, .16, .30), .20); halo(.78, .39, .10, (.45, .42, 1), .20); rays(.5, .56, .22, (1, .62, .32), .4, .8); rich(1.2, 1.2)


def candles():
    """a glass hall at night, a thousand candles hanging in the air, the moon in its great window"""
    sc = bpy.context.scene; sc.render.film_transparent = True; grade([(0, (.10, .18, .46)), (.3, (.04, .08, .28)), (.8, (.012, .02, .10))], .9); q = np.random.default_rng(14); ir = brass("iron", (.90, .62, .28), .28, False); W, H, L = 3.7, 3.0, 34
    arch = lambda y, r=0: [(s * (W - r), y, z) for s, z in ((-1, 0), (-1, H))] + [((W - r) * math.cos(a), y, H + (W - r) * math.sin(a)) for a in np.linspace(math.pi, 0, 40)] + [(W - r, y, H), (W - r, y, 0)]
    for y in range(-2, L + 1, 3): tube("rib", arch(y), .055, ir); tube("rib", arch(y, .16), .022, ir)
    for y in np.arange(-1.25, L, .75): tube("thin", arch(y), .013, ir)
    for a in np.linspace(0, math.pi, 13): tube("purlin", [(W * math.cos(a), -2, H + W * math.sin(a)), (W * math.cos(a), L, H + W * math.sin(a))], .022, ir)
    for s in (-1, 1): [tube("rail", [(s * W, -2, z), (s * W, L, z)], .022, ir) for z in (.9, 1.6, 2.3, 3.0)]
    [tube("fan", [(0, L, H), (W * math.cos(a), L, H + W * math.sin(a))], .035, ir) for a in np.linspace(0, math.pi, 13)]; [tube("fan", [(r * math.cos(a), L, H + r * math.sin(a)) for a in np.linspace(0, math.pi, 40)], .035, ir) for r in (1.2, 2.4)]; [tube("mull", [(x, L, 0), (x, L, H)], .035, ir) for x in np.linspace(-W, W, 9)]
    fl = scanned("floor", "marble_01", 1.6, (.52, .50, .54), .4, .9, 1.1, (.03, .10), .05, .0004); mesh("fl", [(-W, -6, 0), (W, -6, 0), (W, L, 0), (-W, L, 0)], [(0, 1, 2, 3)], fl, None, False)
    wax = principled("wax", (.93, .84, .66), .5)[0]; b = wax.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .42, .12, 1); b.inputs["Emission Strength"].default_value = .8; fm = glow("flame", (1, .56, .18), 34); c = lathe("c", rounded([(0, 0), (.022, 0), (.022, .20), (.017, .205), (0, .198)], .002), wax, 16); f = lathe("f", [(0, .205), (.014, .226), (.011, .254), (0, .30)], fm, 12); ME = joined([c, f]); n = 0
    while n < 1500:
        y = 3.4 + (L - 4) * q.random() ** 1.15; x = q.uniform(-3.2, 3.2); z = q.uniform(1.9, 5.9)
        e = math.atan2(z - 1.45, y + 3.6)
        if (x / 3.45) ** 2 + (max(0, z - H) / 3.4) ** 2 > 1 or abs(x) < 1.0 + .02 * y and z < 3.7 or .44 < e < .63 and abs(x) / (y + 3.6) < .30: continue
        again(ME, (x, y, z), (0, 0, 0), q.uniform(.85, 1.25)); n += 1
    [point((s * 1.9, y, 3.7), 150, (1, .52, .20), .5) for y in range(3, L, 5) for s in (-1, 1)]; roses = [rose_mesh(k, o, 30 + k, .03) for k, o in ((24, .8), (32, 1.0))]; cs = [veined("r%d" % i, *c) for i, c in enumerate((I.CREAM, ((.96, .86, .70), (.95, .78, .72), (.98, .90, .86))))]; P, D = [], []
    for s in (-1, 1):
        for _ in range(850): y = 1.0 + (L - 3) * q.random() ** 1.5; x = s * q.uniform(1.75, 3.4); z = .12 + (abs(x) - 1.7) * .42 + q.uniform(0, .22); put(roses[int(q.integers(2))], cs[int(q.integers(2))], (x, y, z), (-s * .5 + q.normal(0, .3), -.7, 1), q.uniform(.16, .30)); [(P.append((x + q.normal(0, .1), y + q.normal(0, .1), z - .03)), D.append(q.normal(0, 1, 3))) for _ in range(5)]
    leaves("green", P, D, .16, leaf_mat("g", (.02, .07, .03), (.06, .16, .05))); feathers("pet", [((q.normal(0, .75), q.uniform(-1, 24), .008), (*q.normal(0, 1, 2), 0), (0, 0, 1), .09, .040, .1) for _ in range(330)], cs[0], 5)
    mo = glow("moon", (.86, .92, 1), 1.6); ball((0, 420, 92), 30, mo, 96).visible_diffuse = False; area("moonlight", (0, L + 5, 7), (0, 4, 0), (5, 5), 2600, (.46, .62, 1)); cam = camera((0, -3.6, 1.45), (0, 10, 2.95), 28); cam.data.clip_end = 6000
    AFTER.append(lambda im: stars(blue(im), .8, 1.3)); halo(.5, .40, .13, (.62, .74, 1), .30); halo(.5, .45, .5, (1, .52, .22), .13); rays(.5, .40, .40, (.80, .86, 1), .5, .82); AFTER.append(shade(.145, .06, .45)); lines(("Ana & Boris", .5, .145, .066, (255, 240, 214), LIGHT, -.006)); rich(1.18, 1.2)


def island():
    """a white chapel on its rock in the sea, a road of lanterns out to it, and the whole moon behind"""
    grade([(0, (.34, .24, .46)), (.10, (.16, .16, .44)), (.35, (.030, .055, .24)), (.8, (.008, .014, .08))], .85); q = np.random.default_rng(21); wh = principled("white", (.80, .78, .74), .85)[0]; bl = principled("dome", (.03, .10, .30), .35)[0]; wn = glow("win", (1, .54, .18), 9); rk = scanned("rock", "rough_plaster_03", 3.0, (.30, .29, .32), .4, .7, 1.4, (.8, .95), 1.0, .05); C = Vector((0, 78, 0)); k = 150
    X, Yy = np.meshgrid(np.linspace(-24, 24, k), np.linspace(-20, 20, k)); r = np.hypot(X / 1.25, Yy); N = smooth_noise((k, k), 5, 3); N2 = smooth_noise((k, k), 13, 8); N /= np.abs(N).max(); N2 /= np.abs(N2).max(); hh = lambda r: 12.5 * np.clip(1 - r / 15.5, 0, 1) ** .72; Z = np.round(hh(r) / 1.7 + .35 * N2) * 1.7 * .55 + hh(r) * .45 + N * 1.0 * (r < 16) - .8; Z = np.where(r < 3.6, 12.0, Z); i = np.arange(k * k).reshape(k, k); mesh("rock", np.stack([X.ravel(), Yy.ravel() + C.y, Z.ravel()], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), rk, None, True, 40)
    z_at = lambda x, y: float(Z[int(np.clip((y + 20) / 40 * (k - 1), 0, k - 1)), int(np.clip((x + 24) / 48 * (k - 1), 0, k - 1))]); Q = []
    for _ in range(95):                                                                                             # the village, stepping up the rock
        a = q.uniform(-2.9, -.24); d = q.uniform(5.2, 13.6); x, y = 1.25 * d * math.cos(a), d * math.sin(a); z = z_at(x, y)
        if abs(x) < 1.5 and y < -7 or z < .8: continue
        w, h, e = q.uniform(1.4, 2.6), q.uniform(1.5, 2.7), q.uniform(1.6, 2.4); box("house", (w, e, h + 2), (x, C.y + y, z + h / 2 - 1), wh, .06); f = C.y + y - e / 2 - .02; [Q.append((x + u * w * .25, f, z + h * .30, .26, .46)) for u in ((-1, 1) if w > 1.9 else (0,)) if q.random() < .8]
        if q.random() < .22: lathe("d", [(.95 * math.cos(b) * w / 2, .8 * math.sin(b) * w / 2) for b in np.linspace(0, math.pi / 2, 16)], bl if q.random() < .4 else wh, 36).location = (x, C.y + y, z + h)
    y = C.y; box("church", (5.0, 5.4, 4.2), (0, y, 13.8), wh, .10); lathe("drum", rounded([(0, 0), (1.95, 0), (1.95, 1.5), (2.1, 1.6), (0, 1.6)], .05), wh, 60).location = (0, y, 15.9); lathe("dome", [(1.98 * math.cos(b), 2.15 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 24)], bl, 72).location = (0, y, 17.5); [tube("cross", P, .085, wh) for P in ([(0, y, 19.5), (0, y, 21.2)], [(-.45, y, 20.6), (.45, y, 20.6)])]; Q += [(0, y - 2.74, 11.9, 1.1, 2.3), (-1.6, y - 2.74, 13.0, .42, 1.2), (1.6, y - 2.74, 13.0, .42, 1.2)] + [(1.98 * math.sin(a), y - 1.98 * math.cos(a) - .03, 16.3, .34 * math.cos(a) + .04, .8) for a in (-.95, -.32, .32, .95)]
    box("tower", (1.7, 1.7, 7.4), (-3.7, y - 1.2, 15.2), wh, .08); [box("belfry", (.34, 1.7, 1.7), (-3.7 + s * .68, y - 1.2, 19.7), wh, .04) for s in (-1, 1)]; box("cap", (1.9, 1.9, .3), (-3.7, y - 1.2, 20.6), wh, .05); lathe("td", [(.8 * math.cos(b), .95 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 16)], bl, 40).location = (-3.7, y - 1.2, 20.75); lathe("bell", [(0, 0), (.34, 0), (.24, .3), (.13, .55), (0, .6)], brass("b", GOLD, .3, False), 32).location = (-3.7, y - 1.2, 19.2)
    quads("windows", Q, wn); [point((x, C.y + yy, z), w, (1, .50, .18), .3) for x, yy, z, w in ((0, -4.2, 13.4, 420), (-6, -9, 7, 300), (6, -9, 6.5, 300), (0, -12, 4.6, 300), (-11, -5, 5, 240), (11, -5, 5, 240), (-3.7, -1.9, 19.6, 60))]
    sm = scanned("road", "Travertine009", 2.2, (.62, .60, .62), .5, .9, 1.1, (.35, .6), .7, .006); g = glow("lamp", (1, .50, .15), 3.2); iron = principled("iron", (.02, .02, .025), .5, .8)[0]; [box("slab", (2.5, 1.46, .5), (0, y_, .22), sm, .05, (0, 0, q.normal(0, .3))) for y_ in np.arange(-4, 66, 1.5)]; [box("st", (2.4, .8, .5), (0, 64.6 + j * .62, .5 + j * .52), sm, .04) for j in range(21)]
    for j, y_ in enumerate(np.arange(1.2, 64, 3.0)):
        for s in (-1, 1): x = s * 1.12; box("p", (.16, .16, .62), (x, y_, .72), sm, .02); ball((x, y_, 1.17), .085, g, 32); [tube("cage", [(x + a * .10, y_ + b_ * .10, 1.03), (x + a * .10, y_ + b_ * .10, 1.32)], .010, iron) for a in (-1, 1) for b_ in (-1, 1)]; lathe("lid", [(.16, 0), (.05, .10), (0, .16)], iron, 16).location = (x, y_, 1.32); point((x, y_, 1.18), 16, (1, .54, .20), .08)
    water("sea", (.006, .020, .050), .03, .8, 2.2, .42, .10); m, n, l, b = principled("moon", (0, 0, 0), 1); tc = n.new("ShaderNodeTexCoord"); v = noise(n, l, 1.9, 9, tc.outputs["Normal"], .30, 1.0, .38, .60); r_ = n.new("ShaderNodeValToRGB"); r_.color_ramp.elements[0].color = (.34, .28, .28, 1); r_.color_ramp.elements[1].color = (1, .84, .62, 1); l.new(v, r_.inputs[0]); l.new(r_.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.15; o = ball((0, 900, 228), 172, m, 128); o.visible_diffuse = False
    sun("moonlight", 90, 24, 1.6, 2, (.62, .74, 1)); area("fill", (-20, 40, 34), (0, 78, 8), (14, 14), 9000, (.40, .54, 1)); lines(("Ana & Boris", .5, .10, .062, (255, 238, 210), LIGHT, -.004)); cam = camera((0, -4.2, 2.1), (0, 78, 17.5), 36); cam.data.clip_end = 9000; halo(.5, .36, .24, (1, .86, .66), .17); rich(1.2, 1.2)


# ---------------------------------------------------------------- slots
def neon(P, r, colour, k=9, cyclic=True): return tube("neon", P, r, glow("neon", colour, k), cyclic)


def palace():
    """a slot machine the size of a theatre; you stand at the foot of its steps"""
    grade([(0, (.05, .015, .10)), (.5, (.02, .008, .06)), (1, (.006, .003, .02))], .5); q = np.random.default_rng(31); red = principled("enamel", (.42, .008, .022), .18)[0]; red.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1; go = brass("gold", (1, .66, .24), .20, False); dk = principled("dark", (.010, .006, .010), .5)[0]; bm = glow("bulb", (1, .66, .28), 26); Y = 12.0; zc = 4.9; B = []
    arch = lambda w, z0, h, r, n=30: [(-w, z0), (w, z0)] + [(w * math.cos(a), h + r * math.sin(a)) for a in np.linspace(0, math.pi, n * 2)]
    for w0, z0, w1, z1 in ((-4.2, 0, -2.72, 7.0), (2.72, 0, 4.2, 7.0), (-2.72, 6.15, 2.72, 7.0), (-2.72, 2.9, 2.72, 3.65)): box("body", (w1 - w0, 2.6, z1 - z0), ((w0 + w1) / 2, Y + 1.6, (z0 + z1) / 2), red, .04)
    prism("crown", arch(4.2, 6.99, 7.0, 4.3), Y + .3, Y + 2.9, red, .05); prism("back", arch(4.9, 0, 7.0, 5.0), Y + 2.4, Y + 3.0, go, .06); box("in", (5.5, .1, 3), (0, Y + 2.8, zc), dk, .01)
    for i, (x, c) in enumerate(zip((-1.80, 0, 1.80), I.SETS)): reel(x, Y + 1.75, zc, 1.55, 1.66, c, "R%d" % i, 0, 1.66 / 1.623); lit("R%d" % i, .9); area("face", (x, Y - 1.1, zc + 1.5), (x, Y + .3, zc), (1.5, .3), 60, (1, .84, .62))
    for x in (-2.72, -.9, .9, 2.72): box("bar", (.15, .34, 2.75), (x, Y + .14, zc), go, .04)
    for z in (3.62, 6.18): box("bar", (5.9, .40, .24), (0, Y + .12, z), go, .05)
    for r, w, h in ((3.95, 3.95, 4.05), (4.55, 4.55, 4.65)): B += [(w * math.cos(a), Y + (.22 if r < 4 else 2.32), 7.0 + h * math.sin(a)) for a in np.linspace(0, math.pi, 41)] + [(s * w, Y + (.22 if r < 4 else 2.32), z) for s in (-1, 1) for z in np.arange(.4, 7, .32)]
    B += [(x, Y - .10, z) for x in np.linspace(-2.75, 2.75, 19) for z in (3.62, 6.18)]; bulbs(B, .062, bm, 12); [tube("ray", [(.95 * math.cos(a), Y + .28, 7.35 + .95 * math.sin(a)), ((3.55 if i % 2 else 3.0) * math.cos(a), Y + .28, 7.35 + (3.55 if i % 2 else 3.0) * math.sin(a))], .050, go) for i, a in enumerate(np.linspace(.12, math.pi - .12, 25))]; neon(heart(1.0, (0, Y + .12, 8.35)), .055, (1, .06, .16), 14); neon(heart(.78, (0, Y + .12, 8.35)), .035, (1, .30, .34), 9); point((0, Y - .8, 8.3), 160, (1, .10, .18), .4)
    for s in (-1, 1):
        lathe("col", rounded([(0, 0), (.62, 0), (.62, .3), (.44, .5), (.36, .7), (.34, 6.0), (.46, 6.3), (.60, 6.5), (.60, 6.8), (0, 6.8)], .05), go, 48).location = (s * 6.1, Y + .8, 0); lathe("globe", [(0, 0), (.42, .2), (.52, .55), (.42, .9), (0, 1.1)], glow("globe", (1, .62, .30), 5), 40).location = (s * 6.1, Y + .8, 6.8); point((s * 6.0, Y - .3, 7.3), 420, (1, .56, .24), .4)
    lathe("hub", rounded([(0, 0), (.5, 0), (.5, .25), (.3, .4), (0, .4)], .04), go, 60).matrix_world = mathutils.Matrix.Translation((4.2, Y + .6, 3.8)) @ mathutils.Matrix.Rotation(math.pi / 2, 4, "Y"); tube("arm", [(4.6, Y + .5, 3.8), (4.72, Y - .1, 5.2), (4.62, Y - .4, 6.5)], .10, go); rb = principled("knob", (.55, .006, .02), .08)[0]; ball((4.62, Y - .45, 6.85), .36, rb)
    ma = scanned("steps", "Marble016", 2.0, (.20, .18, .20), .4, .6, 1.2, (.06, .16), .1, .0006); car = scanned("carpet", "velour_velvet", .8, (.62, .02, .05), 1.1, .9, 1, (.85, .95), .6, .004)
    for i in range(9): w = 11 - i * .25; box("step", (w, 1.0, .30), (0, 4.6 + i * .8, .15 + i * .30 - .30), ma, .02); box("tread", (2.7, 1.02, .02), (0, 4.59 + i * .8, .012 + i * .30), car, .005); box("riser", (2.7, .02, .30), (0, 4.09 + i * .8, -.14 + i * .30), car, .004); bulbs([(s * 1.55, 4.14 + i * .8, -.12 + i * .30) for s in (-1, 1)], .035, bm, 10)
    box("door", (3.6, .2, 1.2), (0, Y + .4, 2.95), dk, .02); area("tray", (0, Y + .1, 3.0), (0, 4, .5), (3.2, .5), 420, (1, .60, .22)); fl = principled("floor", (.012, .004, .008), .06)[0]; mesh("fl", [(-30, -8, -.3), (30, -8, -.3), (30, 60, -.3), (-30, 60, -.3)], [(0, 1, 2, 3)], fl, None, False); box("runner", (2.7, 9, .02), (0, -.3, -.29), car, .004); me = I.coin((1, .66, .24)); K = []
    for _ in range(900): i = int(q.integers(0, 9)); K.append(((q.normal(0, 1.0), 4.2 + i * .8 + q.uniform(0, .7), .05 + i * .30), (q.normal(0, .35), q.normal(0, .35), q.uniform(0, 6))))
    K += [((q.normal(0, 1.6), q.uniform(.5, 4), -.25), (q.normal(0, .12), q.normal(0, .12), q.uniform(0, 6))) for _ in range(150)] + [(p, tuple(q.uniform(0, 6, 3))) for p in ((q.choice([-1, 1]) * q.uniform(.1, 4.6), q.uniform(5, 11), q.uniform(.8, 10)) for _ in range(420)) if not (abs(p[0]) < 2.9 and p[2] > 2.6 - .1 * (11 - p[1]) and p[2] < 6.4) and abs(p[0]) > 1.0][:150]; [again(me, p, r, 6.5) for p, r in K]
    area("back", (0, Y + 6, 12), (0, 4, 2), (9, 3), 3600, (.42, .16, 1)); area("key", (-6, 2, 9), (0, Y, 5), (3, 3), 900, (1, .66, .42)); area("cool", (7, 0, 6), (0, Y, 5), (3, 3), 420, (.46, .22, 1)); haze((90, 40, 70), (0, 14, 20), .006, (.80, .66, 1)); area("steps", (0, 1, 7), (0, 7, 1), (4, 2), 700, (1, .62, .40)); camera((0, -5.4, 1.9), (0, Y, 5.4), 33); halo(.5, .27, .12, (1, .14, .20), .30); rays(.5, .40, .40, (1, .60, .28), .55, .80); AFTER.append(shade(.955, .03, .7)); lines(("12 June 2027", .5, .955, .032, (255, 232, 190), LIGHT, -.004)); rich(1.18, 1.18)


def burst():
    """the moment it pays: light through the reels and gold coming straight at you"""
    grade([(0, (.46, .10, .05)), (.5, (.16, .02, .13)), (1, (.05, .01, .10))], .7); q = np.random.default_rng(41); go = brass("gold", (1, .64, .22), .16, False); red = principled("enamel", (.50, .010, .05), .14)[0]; red.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1; bm = glow("bulb", (1, .66, .28), 26); S = 10.0; dk = principled("dark", (.01, .005, .01), .5)[0]
    for i, (z, c) in enumerate(zip((1.45, 0, -1.45), (I.SETS[0], I.SETS[1], I.SETS[2]))):
        reel(0, 1.0, z, .98, 2.55, c, "R%d" % i, 0, 2.55 / 1.026); lit("R%d" % i, .75); [box("bar", (3.6, .36, .24), (0, .06, z + s * .725), go, .06) for s in (-1, 1)]; [box("post", (.42, .40, 1.3), (s * 1.52, .10, z), go, .05) for s in (-1, 1)]
        bulbs([(s * 1.52, -.13, z + u) for s in (-1, 1) for u in (-.4, 0, .4)], .060, bm, 14); area("face", (0, -1.0, z + .9), (0, .1, z), (2.2, .2), 9, (1, .86, .66))
    P = [(-2.1, -2.7), (2.1, -2.7)] + [(2.1 * math.cos(a), 2.3 + 1.5 * math.sin(a)) for a in np.linspace(0, math.pi, 50)]; prism("case", P, 1.2, 2.2, red, .06); tube("trim", [(x, 1.1, z) for x, z in P], .09, go, True); neon(heart(.50, (0, .9, 2.92)), .038, (1, .06, .18), 14); bulbs([(2.1 * math.cos(a), 1.0, 2.3 + 1.5 * math.sin(a)) for a in np.linspace(0, math.pi, 25)], .055, bm, 12)
    [area("card", (x, -6.5, z), (0, 0, 0), (1.6, 3.2), 62, (1, .90, .70)) for x, z in ((-3.4, 2.5), (3.4, -2), (3.2, 3.4))]
    me = I.coin((1, .66, .24)); n = 0
    while n < 900:
        a = q.uniform(0, 6.283); t = q.random(); y = .9 - 5.2 * t; rr = 1.0 + 1.9 * abs(q.normal(0, 1)) * (.55 + .4 * (1 - t)); x, z = rr * math.cos(a), rr * math.sin(a) - .15 * t
        g = (7.6 + y) / 7.6
        if abs(x) < 1.42 * g + .12 and abs(z + .5 * (1 - g)) < 2.25 * g + .12 or abs(x) < .95 and 1.7 < z < 3.6: continue                                    # the names stay clear
        again(me, (x, y, z), tuple(q.uniform(0, 6.28, 3)), q.uniform(3.6, 5.6)); n += 1
    bulbs([(q.normal(0, 1.7), q.uniform(-4, 1), q.normal(0, 2.4)) for _ in range(240)], .010, glow("spark", (1, .62, .26), 30), 6); area("back", (0, 3.4, .3), (0, -4, 0), (4.4, 6), 1500, (1, .46, .16)); [area("rim", (s * 4, 1.6, 1.5), (0, -1.5, 0), (1, 4), 420, c) for s, c in ((-1, (1, .30, .34)), (1, (.66, .34, 1)))]; area("key", (-.8, -5.5, 3.4), (0, 0, 0), (1.5, 1.5), 110, (1, .82, .60)); camera((0, -7.6, -.5), (0, 0, .22), 40, 1.8, 7.55); halo(.5, .20, .12, (1, .16, .24), .22); rays(.5, .5, .55, (1, .54, .26), .62, .78); rich(1.18, 1.2)


def cactus(x, y, h, m, q):
    """a saguaro: fluted trunk, two or three arms"""
    def limb(P, r): 
        V, F = [], []; k = 40; n = len(P)
        for j, p in enumerate(P):
            e = r * (math.sqrt(max(.02, 1 - max(0, (j / (n - 1) - .86) / .14) ** 2))); d = (Vector(P[min(n - 1, j + 1)]) - Vector(P[max(0, j - 1)])).normalized(); u = d.orthogonal().normalized() if abs(d.z) < .9 else Vector((1, 0, 0)); v = d.cross(u); V += [Vector(p) + (u * math.cos(a) + v * math.sin(a)) * e * (1 + .10 * math.cos(a * 10)) for a in np.linspace(0, 6.283, k, endpoint=False)]
        F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)]; mesh("cactus", V, F, m, None, True, 180)
    limb([(x, y, h * t) for t in np.linspace(0, 1, 24)], h * .062)
    for s, z, e in ((-1, .42, .30), (1, .52, .34)): r = h * .15; limb([(x + s * r * math.sin(min(1, t * 2) * math.pi / 2) * 1.2, y, h * z + r * (1 - math.cos(min(1, t * 2) * math.pi / 2)) + max(0, t - .5) * 2 * h * e) for t in np.linspace(0, 1, 26)], h * .040)


def luck():
    """a little white chapel out in the desert, its window three reels, a heart burning on the steeple"""
    sc = bpy.context.scene; sc.render.film_transparent = True; grade([(0, (.55, .14, .34)), (.15, (.26, .07, .36)), (.4, (.07, .03, .24)), (.8, (.012, .010, .09))], .75); q = np.random.default_rng(52); wd = scanned("boards", "wood_table_worn", 1.6, (1.9, 1.75, 1.7), .10, 1.7, .8, (.5, .75), .5, .002); rf = principled("roof", (.045, .030, .055), .7)[0]; go = brass("gold", GOLD, .22, False); bm = glow("bulb", (1, .56, .20), 4); PK, BL = (1, .05, .30), (.16, .42, 1); Y = 9.0; W = 2.15
    for i in range(17): z = .10 + i * .20; box("board", (2 * W, .06, .192), (0, Y + .012 * (i % 2), z), wd, .008)
    box("hall", (2 * W - .02, 5, 3.42), (0, Y + 2.56, 1.70), wd, .01); mesh("gable", [(-W, Y - .02, 3.40), (W, Y - .02, 3.40), (0, Y - .02, 5.65), (-W, Y + 5, 3.40), (W, Y + 5, 3.40), (0, Y + 5, 5.65)], [(0, 1, 2)], wd, None, False)
    for s in (-1, 1): mesh("slope", [(s * (W + .35), Y - .40, 3.02), (0, Y - .40, 5.86), (0, Y + 5.2, 5.86), (s * (W + .35), Y + 5.2, 3.02)], [(0, 1, 2, 3)], rf, None, False); neon([(s * (W + .35), Y - .44, 3.04), (0, Y - .44, 5.90)], .034, PK, 13, False); bulbs([(s * (W + .30) * (1 - t), Y - .46, 3.18 + 2.62 * t - .16) for t in np.linspace(.04, .94, 15)], .038, bm, 10); box("post", (.16, .16, 3.4), (s * (W - .02), Y - .06, 1.7), wd, .02)
    box("tower", (1.15, 1.15, 2.3), (0, Y + .85, 6.35), wd, .02); mesh("spire", [(-.75, Y + .10, 7.5), (.75, Y + .10, 7.5), (.75, Y + 1.6, 7.5), (-.75, Y + 1.6, 7.5), (0, Y + .85, 9.7)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], rf, None, False); neon(heart(.42, (0, Y + .16, 6.62)), .034, PK, 16); neon(heart(.30, (0, Y + .16, 6.62)), .020, (1, .42, .50), 10); point((0, Y - .5, 6.6), 110, PK, .2)
    zc = 3.52; box("in", (3.0, .1, 1.1), (0, Y - .06, zc), principled("dark", (.01, .006, .01), .5)[0], .01)
    for i, (x, c) in enumerate(zip((-.98, 0, .98), I.SETS)): reel(x, Y + .30, zc, .62, .92, c, "R%d" % i, 0, .92 / .649); lit("R%d" % i, 1.0)
    box("over", (3.30, .5, .16), (0, Y - .30, zc + .56), go, .03); box("over", (3.30, .5, .16), (0, Y - .30, zc - .56), go, .03); [box("bar", (.10, .44, 1.1), (x, Y - .32, zc), go, .02) for x in (-1.5, -.49, .49, 1.5)]; bulbs([(x, Y - .60, zc + s * .56) for x in np.linspace(-1.55, 1.55, 15) for s in (-1, 1)], .034, bm, 10)
    [quads("open", [(0, Y - .05 - .002 * i, .30 + .115 * i, 1.35 - .19 * i, 2.15 - .27 * i)], glow("in%d" % i, (1, .30 + .075 * i, .06 + .055 * i), .30 + .24 * i ** 1.35)) for i in range(6)]; neon(heart(.13, (0, Y - .10, 1.45)), .012, (1, .10, .16), 8); wdr = scanned("door", "wood_table_worn", .9, (.95, .14, .20), 1.2, 1.4, 1, (.35, .5), .5, .002); [box("leaf", (.72, .06, 2.2), (s * 1.02, Y - .34, 1.38), wdr, .01, (0, 0, s * 62 + 90)) for s in (-1, 1)]; area("spill", (0, Y - .2, 1.4), (0, 0, 0), (1.3, 2.0), 330, (1, .54, .22)); [box("st", (2.4 - .3 * i, .5, .16), (0, Y - 1.55 + i * .42, .05 + i * .10), wd, .02) for i in range(3)]
    for s in (-1, 1): quads("side", [(s * 1.62, Y - .06, 1.05, .48, 1.35)], glow("glass", (1, .22, .16), .9)); neon([(s * 1.62 + a, Y - .09, z) for a, z in ((-.28, 1.0), (.28, 1.0), (.28, 2.3), (0, 2.62), (-.28, 2.3))], .022, BL, 12)
    sand = scanned("sand", "coast_sand_01", 1.6, (.72, .44, .40), .9, .8, 1.1, (.8, .95), .8, .012); k = 90; X, Yy = np.meshgrid(np.linspace(-40, 40, k), np.linspace(-6, 90, k)); N = smooth_noise((k, k), 5, 4); N = N / np.abs(N).max() * .35 * np.clip((np.abs(X) - 2.0) / 4, 0, 1); i = np.arange(k * k).reshape(k, k); mesh("desert", np.stack([X.ravel(), Yy.ravel(), N.ravel()], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), sand, None, True, 180); hills(700, 60, (.10, .022, .11), 6); hills(480, 26, (.045, .010, .060), 14)
    g = principled("cactus", (.045, .11, .055), .75)[0]; [cactus(x, y, h, g, q) for x, y, h in ((-3.7, 8.2, 3.6), (3.95, 10.5, 4.3), (-6.4, 16, 4.2), (7.2, 20, 4.4), (2.9, 4.6, 1.5))]
    for s in (-1, 1):
        L = [Vector((s * (.95 + .1 * i * 0), -1.5 + i * 1.5, 0)) for i in range(7)]; [(box("stake", (.05, .05, 1.0), (p.x, p.y, .5), wd, .008), ball((p.x, p.y, 1.07), .055, bm, 32), point((p.x, p.y, 1.1), 13, (1, .55, .22), .06)) for p in L]; [tube("wire", [a.lerp(b, t) + Vector((0, 0, 1.0 - .22 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 12)], .006, rf) for a, b in zip(L, L[1:])]; bulbs([a.lerp(b, t) + Vector((0, 0, .97 - .22 * 4 * t * (1 - t))) for a, b in zip(L, L[1:]) for t in (.2, .4, .6, .8)], .022, bm, 14)
    car = scanned("runner", "velour_velvet", .8, (.62, .03, .10), 1.1, .9, 1, (.85, .95), .6, .004); box("runner", (1.25, 11, .02), (0, 2.2, .02), car, .004); feathers("pet", [((q.normal(0, .5), q.uniform(-2, 7), .045), (*q.normal(0, 1, 2), 0), (0, 0, 1), .08, .036, .1) for _ in range(260)], translucent("p", (.95, .40, .46), (.98, .72, .70), .5, .3, 9), 5)
    area("dusk", (0, 34, 9), (0, 9, 3), (24, 8), 9000, (1, .22, .42)); area("cool", (-8, -3, 8), (0, 9, 3), (4, 4), 520, (.42, .46, 1)); area("warm", (3, 1, 3.2), (0, 9, 3), (1.5, 1.5), 240, (1, .66, .42)); cam = camera((0, -4.6, 1.25), (0, 9, 4.2), 33); cam.data.clip_end = 6000; AFTER.append(lambda im: stars(im, .66, 1.0)); halo(.5, .33, .09, (1, .10, .34), .32); rays(.5, .60, .30, (1, .56, .30), .5, .82); lines(("12 June 2027", .5, .085, .036, (255, 230, 214), LIGHT, -.004)); rich(1.2, 1.18)


# ---------------------------------------------------------------- by day
SKY = [(0, (.74, .90, 1.0)), (.09, (.32, .67, 1.0)), (.28, (.07, .35, .90)), (.8, (.03, .17, .66))]


def day(az=-60, el=40, k=5.0, tints={}, hillsides=((.30, .52, .62), (.16, .36, .24)), sea=None, warm=(1, .93, .80), up=1.0, lamps=False, cloud=((-120, 500, 95, 230, 0, "d"), (150, 560, 150, 300, 1, "a"), (20, 640, 60, 420, 1, "d"))):
    """the same places at noon: the lamps are off, one sun is on, the sky is blue"""
    import gates as G
    g = globals(); no = lambda *a, **b: None; W = Vector; g.update(point=no, area=g["area"] if lamps else no, far_sun=no, halo=no, rays=no, stars=lambda im, *a: im, blue=lambda im: im); base = {n: g[n] for n in ("scanned", "principled", "glow", "water", "sun")}; H = list(hillsides); g["grade"](SKY, up); g["grade"] = no
    g["scanned"] = lambda name, asset, tile, tint=(1, 1, 1), *a, **b: base["scanned"](name, asset, tile, tints.get(name, tint), *a, **b)
    g["principled"] = lambda name, c, *a, **b: base["principled"](name, tints.get(name, c), *a, **b)
    g["glow"] = lambda name, c, w: base["glow"](name, H.pop(0) if name == "hill" and H else tints.get(name, c), w * (1 if name == "hill" else .12 if name in ("win", "lamp") else .45))
    g["water"] = lambda name, c, *a, **b: base["water"](name, sea or c, *a, **b)
    g["sun"] = no; base["sun"]("noon", az, el, k, .6, warm); G.OUT = os.path.join(os.path.dirname(os.path.abspath(OUT)), "gates"); G.CARDS.clear()
    for x, y, z, w, f, c in cloud: G.card(c, x, y, z, w, bool(f), 0, 1)
    for o, t, *_, fade, y in G.CARDS: t["front"].default_value = (.80, .77, .72); t["back"].default_value = (.12, .12, .12); t["all"].default_value = (.74, .80, .90); fade.default_value = 1


def shown(): bpy.context.scene.render.film_transparent = False


def gone(*names):
    """what only belongs to the night"""
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split(".")[0] in names]: bpy.data.objects.remove(o)


PINKS = (((.98, .50, .60), (.96, .26, .42), (1.0, .60, .68)), ((1.0, .66, .42), (.98, .42, .30), (1.0, .70, .56)), ((.98, .92, .74), (.98, .92, .84), (1.0, .98, .94)), ((.90, .20, .36), (.86, .08, .28), (.96, .30, .46)))


def wisteria_day():
    """the same tunnel at noon, open on a turquoise lake and mountains"""
    day(78, 38, 9, {"g": (.12, .28, .05)}, sea=(.004, .22, .24), up=1.5, cloud=((-60, 500, 90, 240, 0, "d"), (70, 600, 60, 300, 1, "d"))); w0, s0 = water, shade; globals().update(water=lambda n, c, ro, sc, st, k, *a, **b: w0(n, c, .05, sc, st, .38, *a, **b), shade=lambda cy, r, k: s0(cy, .15, .46)); hills(900, 95, (.40, .60, .82), 7); hills(620, 46, (.16, .42, .44), 15); wisteria(); [I.area("fill", (0, y, .3), (0, y + 2.0, 3.2), (3.4, 2.6), e, (1, .94, .98)) for y, e in ((-3, 330), (1, 230), (5, 230), (9, 230), (13, 230), (17, 230), (21, 230))];  shown()


def meadow():
    """a meadow in full flower under a blue sky, as low as a child would see it"""
    day(-62, 46, 5.0, {"stem": (.16, .36, .05), "earth": (.10, .14, .03)}, ((.36, .58, .74), (.20, .46, .22)), cloud=((-150, 500, 62, 250, 0, "a"), (165, 560, 84, 270, 1, "a"), (0, 700, 40, 560, 1, "d")))
    ye = principled("heart", (.95, .55, .04), .7)[0]; C = [translucent("k%d" % i, a, b, .5, .45, 9) for i, (a, b) in enumerate((((.96, .28, .46), (1.0, .55, .66)), ((.96, .94, .90), (1.0, .98, .94)), ((1.0, .62, .05), (1.0, .80, .25)), ((.98, .36, .16), (1.0, .60, .36)), ((.36, .30, .90), (.62, .56, 1.0))))]
    poppies(lambda red, dark: [(red, dark), (C[0], ye), (C[0], ye), (C[1], ye), (C[1], ye), (C[2], dark), (C[3], dark), (C[4], ye)]); shown()


def island_day():
    """the white island at noon: turquoise water, blue domes, flowers all the way along the road"""
    day(-58, 48, 5.2, {"white": (.93, .92, .90), "dome": (.02, .20, .62), "road": (1.0, .97, .90), "rock": (1.25, 1.05, .82), "win": (.03, .10, .20), "iron": (.5, .4, .3)}, sea=(.002, .34, .38), cloud=((-215, 700, 110, 330, 0, "a"), (235, 760, 160, 350, 1, "a"), (0, 860, 70, 760, 1, "d"))); q = np.random.default_rng(77); island(); gone("moon", "lamp", "iron")
    me = [rose_mesh(a, o, 60 + a, .03) for a, o in ((22, .8), (30, 1.0))]; cs = [veined("b%d" % i, *c) for i, c in enumerate(PINKS)]; P, D = [], []
    for y_ in np.arange(1.2, 64, 3.0):
        for s in (-1, 1):
            for _ in range(34): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]) * .9 - .1; p = Vector((s * 1.12, y_, 1.10)) + Vector(d) * .24; put(me[int(q.integers(2))], cs[int(q.choice(4, p=[.42, .14, .20, .24]))], p, d, q.uniform(.13, .20)); [(P.append(p + Vector(q.normal(0, .06, 3))), D.append(q.normal(0, 1, 3))) for _ in range(5)]
    leaves("green", P, D, .11, leaf_mat("g", (.04, .16, .03), (.22, .40, .08))); feathers("pet", [((q.normal(0, .6), q.uniform(-2, 24), .50), (*q.normal(0, 1, 2), 0), (0, 0, 1), .10, .045, .1) for _ in range(330)], translucent("lp", (.98, .36, .52), (1.0, .64, .72), .5, .3, 9), 5); shown()


def cliff():
    """the ceremony on the cliff: an arch heavy with flowers, and nothing behind it but the sea"""
    day(-48, 44, 5.0, sea=(.002, .32, .38), cloud=((-195, 700, 95, 330, 0, "a"), (215, 760, 130, 340, 1, "a"), (0, 860, 66, 760, 1, "d"))); q = np.random.default_rng(88); st = scanned("terrace", "Travertine009", 2.2, (1.0, .95, .86), .7, 1.1, 1, (.5, .8), .5, .004); mesh("floor", [(-14, -8, 0), (14, -8, 0), (14, 12.5, 0), (-14, 12.5, 0)], [(0, 1, 2, 3)], st, None, False); cl = principled("cloth", (.74, .72, .68), .8)[0]; box("runner", (1.5, 18, .02), (0, 1.6, .012), cl, .006); water("sea", (0, 0, 0), .22, .30, 2.0, .45, .20, -26, 14, 6000, 6000); hills(2600, 120, (.34, .60, .78), 22, 2200); wd = principled("post", (.93, .92, .88), .6)[0]
    for x in np.arange(-13, 13.1, .42):
        if abs(x) > 2.6: lathe("bal", rounded([(0, 0), (.11, 0), (.11, .06), (.05, .12), (.10, .32), (.055, .56), (.09, .66), (.09, .72), (0, .72)], .01), wd, 24).location = (x, 12.2, .1)
    for s in (-1, 1): box("rail", (10.5, .30, .12), (s * 7.9, 12.2, .88), wd, .02); box("foot", (10.5, .34, .12), (s * 7.9, 12.2, .06), wd, .02); box("pier", (.5, .5, 1.05), (s * 2.55, 12.2, .52), wd, .03)
    me = [rose_mesh(a, o, 50 + a, .035) for a, o in ((22, .75), (30, 1.0), (26, .9))]; cs = [veined("b%d" % i, *c) for i, c in enumerate(PINKS)]; S = []; Y = 9.0; R, Zc = 1.75, 2.75
    path = lambda t: Vector((-R, Y, t * 3 * Zc)) if t < 1 / 3 else Vector((R, Y, (1 - t) * 3 * Zc)) if t > 2 / 3 else Vector((-R * math.cos((t - 1 / 3) * 3 * math.pi), Y, Zc + R * math.sin((t - 1 / 3) * 3 * math.pi)))
    for _ in range(2300): t = q.uniform(0, 1); d = q.normal(0, 1, 3); d /= np.linalg.norm(d); w = .30 + .16 * math.sin(t * 19) + .22 * abs(t - .5); S.append((path(t) + Vector(d) * w * q.uniform(.75, 1.0), d, q.uniform(.17, .34)))
    for s in (-1, 1):
        for _ in range(1500): y = 8.6 - 9.6 * q.random() ** .8; a = q.uniform(.1, math.pi - .1); r = .42 * (1 + .25 * math.sin(y * 3 + s)); d = Vector((math.cos(a), q.normal(0, .3) - .35, math.sin(a))); S.append((Vector((s * 1.32 + r * math.cos(a), y, r * 1.15 * math.sin(a))), d, q.uniform(.15, .28)))
    P, D = [], []; [(put(me[i % 3], cs[int(q.choice(4, p=[.30, .22, .32, .16]))], p, (d[0], d[1] - .55, d[2]), z), [(P.append(p + Vector(q.normal(0, .10, 3))), D.append(Vector(d) + Vector(q.normal(0, .7, 3)))) for _ in range(2)]) for i, (p, d, z) in enumerate(S)]; leaves("green", P, D, .12, leaf_mat("g", (.04, .16, .03), (.24, .42, .08)))
    pm = translucent("lp", (.98, .42, .54), (1.0, .70, .76), .5, .3, 9); feathers("pet", [((q.normal(0, .42), q.uniform(-2.5, 8.6), .03), (*q.normal(0, 1, 2), 0), (0, 0, 1), .085, .038, .1) for _ in range(520)], pm, 5); feathers("fly", [((q.normal(0, 1.6), q.uniform(1, 9), q.uniform(.6, 5)), q.normal(0, 1, 3), q.normal(0, 1, 3), .08, .036, .2) for _ in range(90)], pm, 5)
    lines(("Ana & Boris", .5, .115, .064, (255, 255, 252), LIGHT, -.006)); cam = camera((0, -4.4, 2.35), (0, 9, 2.75), 32); cam.data.clip_end = 9000; rich(1.18, 1.12)


def luck_day():
    """the little chapel at noon: pink boards, blue sky, red desert"""
    day(-52, 46, 5.2, {"boards": (3.2, 1.35, 1.55), "roof": (.92, .90, .86), "sand": (1.9, 1.15, .70), "cactus": (.10, .30, .13), "runner": (.95, .05, .14), "bulb": (1, .80, .45), "inside": (.3, .1, .1)}, ((.86, .46, .38), (.72, .28, .18)), cloud=((-140, 460, 118, 260, 0, "a"), (150, 520, 170, 300, 1, "a"), (0, 660, 60, 560, 1, "d"))); luck(); shown()


def burst_day():
    """the win, in broad daylight: gold against a blue sky"""
    day(-66, 50, 5.0, {"enamel": (.96, .16, .30), "bulb": (1, .85, .55)}, lamps=True, cloud=((-6, 16, 3.4, 15, 0, "a"), (7, 18, -1.5, 17, 1, "a"), (0, 22, -7.5, 30, 1, "d"), (1, 20, 8.5, 16, 0, "b"))); q = np.random.default_rng(3); burst()
    for i, c in enumerate(((.98, .30, .48), (.98, .96, .92), (1.0, .66, .30))): feathers("pet", [(p, q.normal(0, 1, 3), q.normal(0, 1, 3), .17, .075, .2) for p in ((q.normal(0, 2.0), q.uniform(-3.5, 1), q.normal(0, 2.8)) for _ in range(150)) if abs(p[0]) > 1.45 or abs(p[2]) > 2.6], translucent("pp%d" % i, c, tuple(min(1, x * 1.1) for x in c), .5, .4, 9), 5)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); reset(*((360, 640, 48) if TEST else (900, 1600, 220))); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .06 if TEST else .02; sc.cycles.transparent_max_bounces = 48; globals()[NAME]()
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type != "SUN": o.visible_camera = False; o.visible_glossy = o.data.type == "AREA" and NAME.split("_")[0] in ("palace", "burst", "luck")   # gold needs lamps to mirror
    F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F); im = Image.open(F)
    for f in AFTER: im = f(im)
    im.convert("RGB").save(F[:-4] + ".jpg", quality=93)
