"""Six more ideas as photographs, one for each invitation still to remake. Pictures to choose from, not parts of a page.
  blender -b --python-use-system-env -P next_six.py -- <observatory|suitcase|lemons|neon|sand|sunlight> <out dir> [test]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from six_scenes import *
from six_scenes import glow_side
import six_scenes as S
F_ = C.FONTS


def day(turn, strength=1.0, tint=(1, 1, 1), cap=3.0, over="spiaggia_di_mondello"):
    """the bay of Mondello behind a terrace: the sky's own sun is capped (the scene has its own), and a real sea lies where the beach was"""
    sky(over, strength, turn, True, tint); w = bpy.context.scene.world.node_tree; bg = w.nodes["Background"]; src = bg.inputs["Color"].links[0].from_socket; v = w.nodes.new("ShaderNodeVectorMath"); v.operation = "MINIMUM"; v.inputs[1].default_value = (cap,) * 3; w.links.new(src, v.inputs[0]); w.links.new(v.outputs[0], bg.inputs["Color"])
    m, n, l, b = principled("bay", (.006, .10, .19), .10); b.inputs["IOR"].default_value = 1.33; tc = n.new("ShaderNodeTexCoord"); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = .35; z.inputs["Detail"].default_value = 8; l.new(tc.outputs["Object"], z.inputs["Vector"]); bump_from(n, l, b, z.outputs["Fac"], .5, .5); mesh("bay", [(-4000, 12, -28), (4000, 12, -28), (4000, 9000, -28), (-4000, 9000, -28)], [(0, 1, 2, 3)], m, None, False)


def terrace(y, z, h=.16):
    """the low wall of the terrace with its pots"""
    wl = scanned("lowwall", "white_plaster_02", 1.2, (1, .95, .86), .8, 1.05, 1, (.7, .9), .5, .003); box("cap", (9, .34, .05), (0, y, z + h), wl, .012); box("lowwall", (9, .26, 1.6), (0, y, z + h - .82), wl, .01)


def soften(F, k):
    """the lens again, with less halation for daylight (k = 1 is a dark room)"""
    im = np.asarray(Image.open(F).convert("RGB"), np.float32) / 255; H, W = im.shape[:2]; hi = np.clip(im - .74, 0, 1); im = im + sum(gaussian_filter(hi, (W * q, W * q, 0)) * g * k for q, g in ((.008, .35), (.035, .35), (.11, .30))); y, x = np.mgrid[0:H, 0:W]; im *= (1 - .22 * np.clip(((x / W - .5) ** 2 * 1.5 + (y / H - .5) ** 2 * 1.6) * 2, 0, 1) ** 1.4)[..., None]; im += gaussian_filter(rng.standard_normal((H, W)), .7)[..., None] * .010; Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(F.replace(".png", ".jpg"), quality=93)


def tube(name, P, r, mat, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True; sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1); sp.use_cyclic_u = cyclic; sp.use_smooth = True
    for q, p in zip(sp.points, P): q.co = (*p, 1)
    o = bpy.data.objects.new(name, cu); o.data.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o


def turned(o, loc, direction):
    """stand a turned (lathe) piece along a direction"""
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(direction).to_track_quat("Z", "Y"); o.location = loc; return o


def leaves(name, P, D, size, mat, bend=.25):
    """many leaves at once: P where each grows, D the way it points"""
    V, F, U = [], [], []; k = 7
    for p, d in zip(P, D):
        d = Vector(d).normalized(); s = d.cross(Vector(rng.normal(0, 1, 3))).normalized(); u = s.cross(d); L = size * rng.uniform(.7, 1.2); w = L * rng.uniform(.20, .27); b = bend * rng.uniform(.4, 1.4); i0 = len(V)
        for j in range(k + 1):
            t = j / k; c = Vector(p) + d * L * t - u * L * b * t * t; q = w * math.sin(math.pi * t ** .8) ** .8 + .0001; V += [c - s * q + u * q * .35, c, c + s * q + u * q * .35]
            if j < k:
                a = i0 + 3 * j; F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]; t2 = (j + 1) / k; U += [(0, t), (.5, t), (.5, t2), (0, t2), (.5, t), (1, t), (1, t2), (.5, t2)]
    return mesh(name, V, F, mat, U, True, 80)


def leaf_mat(name, front, light):
    m, n, l, b = principled(name, front, .38); g = n.new("ShaderNodeObjectInfo"); tc = n.new("ShaderNodeTexCoord"); v = noise(n, l, 9, 4, tc.outputs["Object"], 0, 1); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*front, 1); mx.inputs["B"].default_value = (*light, 1); l.new(v, mx.inputs["Factor"]); l.new(mx.outputs["Result"], b.inputs["Base Color"])
    t = n.new("ShaderNodeBsdfTranslucent"); t.inputs["Color"].default_value = (light[0] * 1.6, light[1] * 1.7, light[2], 1); x = n.new("ShaderNodeMixShader"); x.inputs["Fac"].default_value = .35; o = n["Material Output"]; l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs["Surface"]); return m


def frond(base, tip, droop, mat, width=.34, n=46):
    """one palm leaf: a bowed rib, and leaflets that shorten towards both ends"""
    a, b = Vector(base), Vector(tip); up = Vector((0, 0, 1)); L = (b - a).length; side = (b - a).cross(up).normalized(); pts = [a.lerp(b, t) + up * droop * 4 * t * (1 - t) - up * droop * 1.2 * t ** 3 for t in np.linspace(0, 1, n)]; V, F = [], []
    for i in range(3, n - 1):
        t = i / n; d = (pts[i + 1] - pts[i - 1]).normalized(); ln = L * width * (math.sin(math.pi * min(1, t * .92 + .10)) ** .55) * rng.uniform(.88, 1.08)
        for s in (-1, 1):
            q = (side * s * .80 + d * .62 - up * rng.uniform(.10, .38)).normalized(); w = d * L * .0135; c = pts[i]; m1 = c + q * ln * .55 - up * ln * .03; e = c + q * ln - up * ln * .16; k = len(V); V += [c - w * .6, c + w * .6, m1 + w, m1 - w, e]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    mesh("frond", V, F, mat, None, False); tube("rib", pts, L * .006, mat)


def palm(at, h, r, mat, lean=0.0, count=22):
    top = Vector(at) + Vector((lean, 0, h)); P = [Vector(at) + Vector((lean * t * t, 0, h * t)) for t in np.linspace(0, 1, 24)]; tube("trunk", P, r * .055, mat); ball(top, r * .10, mat, 20)
    for i in range(count):
        a = i * 2.39996; e = rng.uniform(-.75, .95); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); frond(top, top + d * r * rng.uniform(.85, 1.1) - Vector((0, 0, r * .22)), r * .17, mat, .30, 38)


# ---------------------------------------------------------------- Celestial: the dome opens on their sky
def star_picture(W=3600, H=5000):
    im = np.zeros((H, W, 3), np.float32); im[:] = (.008, .016, .042); yy, xx = np.mgrid[0:H, 0:W]; band = np.exp(-(((xx - W * .5) * .80 + (yy - H * .5) * .45) / (W * .17)) ** 2); cl = np.clip(.5 + .5 * smooth_noise((H // 8, W // 8), 14, 3) + .28 * smooth_noise((H // 8, W // 8), 5, 5), 0, 1.6); cl = np.asarray(Image.fromarray(cl.astype(np.float32)).resize((W, H), Image.BICUBIC)); lane = np.clip(1 - 1.3 * np.exp(-(((xx - W * .53) * .80 + (yy - H * .5) * .45) / (W * .045)) ** 2) * cl, .15, 1)
    im += (band * cl * lane)[..., None] * np.array([.075, .078, .115]); n = 26000; x = rng.integers(3, W - 3, n); y = rng.integers(3, H - 3, n); keep = rng.random(n) < .30 + band[y, x]; x, y = x[keep], y[keep]; m = rng.pareto(1.5, len(x)) * .10 + .05; col = np.array([(1, .93, .82), (.82, .90, 1), (1, 1, 1), (1, .82, .62)])[rng.integers(0, 4, len(x))]; L = np.zeros_like(im); np.add.at(L, (y, x), col * np.minimum(m, 6)[:, None]); im += gaussian_filter(L, (.9, .9, 0)) * 5 + gaussian_filter(L * (L > .8), (4, 4, 0)) * 14
    t = Image.new("L", (W, H), 0); d = ImageDraw.Draw(t); centre(d, (W * .492, H * .5095), "Ana", font(F_ + "cormorant-garamond-300-normal.ttf", 415), 255); centre(d, (W * .492, H * .574), "&", font(C.CORM_I, 250), 255); centre(d, (W * .492, H * .6346), "Boris", font(F_ + "cormorant-garamond-300-normal.ttf", 415), 255); a = np.asarray(t, np.float32) / 255
    im += (a[..., None] * 1.0 + gaussian_filter(a, 14)[..., None] * .55 + gaussian_filter(a, 60)[..., None] * .40) * np.array([1.0, .80, .48]); return Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))


def observatory():
    world((.02, .035, .08), .10); R = 5.0; half = 1.32; m, n, l, b = principled("sky", (0, 0, 0), 1); t = n.new("ShaderNodeTexImage"); t.image = picture("stars", star_picture()); tc = n.new("ShaderNodeTexCoord"); l.new(tc.outputs["UV"], t.inputs["Vector"]); l.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.7
    eye = Vector((-.25, -4.1, 1.15)); aimv = Vector((.08, 1.6, 3.95)); d = (aimv - eye).normalized(); c = eye + d * 24; r = d.cross(Vector((0, 0, 1))).normalized(); u = r.cross(d); w, h = 12.2, 17.0; c += u * 6.1; mesh("skyplane", [c - r * w - u * h, c + r * w - u * h, c + r * w + u * h, c - r * w + u * h], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    wood = scanned("dome", "dark_planks", 1.9, (.50, .36, .27), .8, .8, 1.2, (.35, .6), .5, .004); iron = principled("iron", (.030, .032, .036), .42, .9)[0]; br = brass("br", (.86, .56, .24), .20); old = brass("old", (.62, .38, .15), .34)
    def sp(a, e, q=R): return (q * math.cos(e) * math.sin(a), q * math.cos(e) * math.cos(a), 1.6 + q * math.sin(e))
    def open_(x, y, z): return y > -2.6 and abs(x) < half and z > 2.1
    V, F, U = [], [], []; na, ne = 360, 130
    for j in range(ne + 1):
        for i in range(na): V.append(sp(i / na * 2 * math.pi, j / ne * math.pi / 2))
    for j in range(ne):
        for i in range(na):
            q = (j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i); o = np.mean([V[k] for k in q], 0)
            if not open_(*o): F.append(q)
    mesh("dome", V, F, wood, None, True, 80); lathe("wall", [(R, -.1), (R, 1.6)], wood, 200)
    for k in range(28):                                                          # the ribs, each with its rivets
        a = k / 28 * 2 * math.pi + .112; P = [sp(a, e, R - .05) for e in np.linspace(0, 1.45, 60)]; run = []
        for p in P + [None]:
            if p is not None and not (abs(p[0]) < half + .05 and p[1] > -2.6 and p[2] > 2): run.append(p)
            elif len(run) > 2: tube("rib", run, .035, iron); run = []
            else: run = []
    for s in (-1, 1):                                                            # the slit's two rails
        P = []
        for e in np.linspace(.06, math.pi * .68, 110): y = math.cos(e); q = math.sqrt(R * R - half * half); P.append((s * half, q * y, 1.6 + q * math.sin(e)))
        tube("rail", P, .075, old); tube("rail2", [(x + s * .16, y * .985, 1.6 + (z - 1.6) * .985) for x, y, z in P], .03, iron)
    for z, q in ((1.6, .09), (1.42, .05)): tube("ring", [((R - .08) * math.cos(a), (R - .08) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 200)][:-1], q, old, True)
    ax = Vector((-.50, .62, .74)).normalized(); piv = Vector((1.12, .15, 1.95)); prof = [(.0, -1.55), (.040, -1.55), (.046, -1.50), (.046, -1.34), (.070, -1.32), (.070, -1.18), (.118, -1.14), (.150, -1.12), (.165, -1.08), (.165, -1.0), (.150, -.97), (.150, -.30), (.172, -.28), (.172, -.12), (.150, -.10), (.150, .30), (.172, .32), (.172, .42), (.154, .44), (.160, 1.55), (.190, 1.58), (.190, 1.66), (.178, 1.70), (.205, 1.86), (.212, 1.88), (.205, 1.90), (.192, 1.88), (.170, 1.66), (.0, 1.66)]
    turned(lathe("tube", rounded(prof, .008), br, 200), piv, ax); sd = ax.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(ax)
    turned(lathe("finder", rounded([(.0, -.9), (.022, -.9), (.022, -.8), (.034, -.78), (.034, .55), (.046, .57), (.046, .70), (.040, .70), (.0, .60)], .003), old, 80), piv + up * .25 - ax * .35, ax)
    for q in (-.75, .0): tube("clamp", [piv + ax * (q - .10), piv + ax * (q - .10) + up * .23], .014, br)
    turned(lathe("circle", rounded([(.055, -.02), (.40, -.02), (.42, -.012), (.42, .012), (.40, .02), (.37, .02), (.36, .008), (.07, .008), (.055, .03)], .003), br, 260), piv - sd * .30, -sd)
    for k in range(120): a = k * math.pi / 60; e1 = up * math.cos(a) + ax * math.sin(a); tube("tick", [piv - sd * .322 + e1 * (.375 if k % 5 else .355), piv - sd * .322 + e1 * .398], .0016, iron)
    tube("axle", [piv - sd * .34, piv + sd * .55], .06, old); turned(lathe("weight", rounded([(0, 0), (.17, 0), (.17, .20), (0, .20)], .02), iron, 100), piv + sd * .55, sd)
    lathe("pier", rounded([(.52, 0), (.52, .10), (.40, .14), (.27, .30), (.20, .80), (.185, 1.55), (.26, 1.62), (.26, 1.74), (.12, 1.80), (.10, 2.0)], .02), iron, 120).location = (piv.x, piv.y, 0); lathe("collar", [(.265, 1.63), (.275, 1.64), (.275, 1.70), (.265, 1.71)], br, 120).location = (piv.x, piv.y, 0)
    for k in range(5): a = k * 1.2566 + .5; q = piv - ax * 1.02; e1 = up * math.cos(a) + sd * math.sin(a); tube("spoke", [q, q + e1 * .24], .010, br)
    q = piv - ax * 1.02; tube("wheel", [q + (up * math.cos(a) + sd * math.sin(a)) * .24 for a in np.linspace(0, 2 * math.pi, 80)][:-1], .014, br, True)
    ground(wood, 12); e, _ = load("wooden_lantern_01", (-1.25, -.5, 0), (0, 0, 40), 1.6); point((-1.25, -.5, .30), 60, (1, .55, .22), .05); point((3.0, -2.4, 1.6), 420, (1, .52, .22), .25); point((-3.6, .6, 1.0), 260, (1, .50, .20), .2)
    area("moon", (.0, 5.5, 9.5), (.3, 0, 1.6), (1.6, 3.4), 1500, (.50, .66, 1), 50); area("key", (-3.2, -3.4, 2.8), piv, (.8, 1.6), 420, (1, .72, .42)); camera(eye, aimv, 21, None)


# ---------------------------------------------------------------- Riviera: a suitcase opened on a terrace
def poster(W=1000, H=1400):
    """a travel poster of the 1960s, in flat inks"""
    im = Image.new("RGB", (W, H), (244, 232, 206)); d = ImageDraw.Draw(im); b = 46; d.rectangle((b, b, W - b, H - b), fill=(118, 190, 196)); d.ellipse((W * .56, H * .10, W * .84, H * .10 + W * .28), fill=(250, 204, 92))
    for k, (y, c, a, s) in enumerate(((.42, (92, 140, 150), 62, 1), (.46, (60, 112, 120), 80, 5))): d.polygon([(b, H * .62)] + [(b + (W - 2 * b) * t, H * (y + .05) - a * abs(math.sin(t * 5 + s)) - 26 * math.sin(t * 13 + s)) for t in np.linspace(0, 1, 80)] + [(W - b, H * .62)], fill=c)
    d.rectangle((b, H * .52, W - b, H * .78), fill=(20, 98, 122))
    for y, c in ((.56, (38, 122, 142)), (.62, (62, 146, 160)), (.70, (112, 182, 184))): d.polygon([(b, H * (y + .03))] + [(b + (W - 2 * b) * t, H * y + 9 * math.sin(t * 24 + y * 90)) for t in np.linspace(0, 1, 90)] + [(W - b, H * (y + .03))], fill=c)
    for i, (x, y, w, h) in enumerate(((.08, .40, .09, .16), (.16, .36, .10, .20), (.25, .41, .08, .15), (.32, .38, .09, .18), (.40, .43, .07, .13))):
        c = ((230, 128, 92), (246, 214, 160), (222, 96, 84), (250, 232, 200), (236, 160, 104))[i]; d.rectangle((W * x, H * y, W * (x + w), H * (y + h)), fill=c); d.polygon([(W * x - 8, H * y), (W * (x + w / 2), H * (y - .026)), (W * (x + w) + 8, H * y)], fill=(168, 66, 48))
        for r in range(3):
            for q in range(2): X, Y = W * (x + w * (.22 + .40 * q)), H * (y + .025 + .042 * r); d.rectangle((X, Y, X + 15, Y + 27), fill=(38, 94, 96))
    d.polygon([(W * .60, H * .655), (W * .86, H * .655), (W * .82, H * .685), (W * .64, H * .685)], fill=(250, 244, 230)); d.polygon([(W * .725, H * .645), (W * .725, H * .47), (W * .84, H * .645)], fill=(250, 244, 230)); d.polygon([(W * .715, H * .645), (W * .715, H * .50), (W * .635, H * .645)], fill=(226, 84, 66)); d.rectangle((b, H * .78, W - b, H - b), fill=(226, 84, 66)); centre(d, (W * .492, H * .845), "Ana & Boris", font(F_ + "gloock-400-normal.ttf", 142), (250, 238, 212)); centre(d, (W * .492, H * .915), "12 JUNE 2027", font(JOST, 54), (250, 238, 212)); return im


def suitcase():
    day(float(os.environ.get("TURN", 32)), .55); sun("sun", 208, 36, 5.2, .5, (1, .86, .66)); terrace(1.7, -.06, .10); st = scanned("stone", "Travertine009", 1.0, (1, .93, .82), .9, 1.0, 1.1, (.4, .65), .4, .002); box("table", (2.6, 1.9, .06), (0, .0, -.03), st, .012)
    e, g = load("vintage_suitcase", (0, 0, 0), (0, 0, 0), 1.0, ["suitcase_01"]); bt = next(o for k, o in g.items() if k.endswith("bottom")); tp = next(o for k, o in g.items() if k.endswith("top")); cx = .458; Z = Matrix_(180, "Z"); lay = Matrix_(-90, "X"); hinge = mathutils.Matrix.Translation((0, 0, 0)); base = mathutils.Matrix.Translation((0, .30, .131)) @ Z @ lay @ mathutils.Matrix.Translation((-cx, 0, 0))
    for k, o in g.items():
        w = o.matrix_world.copy(); o.parent = None
        o.matrix_world = base @ w if o is not tp else mathutils.Matrix.Translation((0, .30, .131)) @ Matrix_(-104, "X") @ Z @ lay @ mathutils.Matrix.Translation((-cx, 0, 0)) @ w
    lin = stripes((.90, .80, .60), (.74, .42, .26), 7.5); box("bed", (.655, .50, .02), (0, .025, .060), lin, .004); im = poster(); a = mathutils.Matrix.Translation((0, .30, .131)) @ Matrix_(-104, "X")
    lidp = box("lidlining", (.64, .50, .006), (0, 0, 0), lin, .003); lidp.matrix_world = a @ mathutils.Matrix.Translation((0, -.27, .028))
    pm = printed("poster", picture("poster", im), (.32, .448), None, (.5, .7), .12, .10, 1800); c = card("poster", .32, .448, .0008, pm, .0002); c.matrix_world = a @ mathutils.Matrix.Translation((-.10, -.262, .023)) @ Matrix_(180, "X") @ Matrix_(-2.5, "Z")
    cloth("shirt", (-.17, .10, .078), (.28, .30), .034, scanned("wl", "rough_linen", .28, (.98, .96, .90), .6, 1.15, 1, (.8, .95), .5, .0012), 3); cloth("stripe", (.17, .16, .078), (.29, .20), .040, stripes((.96, .93, .85), (.11, .29, .42)), 9)
    load("fishermans_hat", (.17, -.02, .150), (12, -8, 30), .92); load("Camera_01", (-.16, .05, .118), (0, 0, 205), 1.0); load("lemon", (.44, -.42, .036), (90, 0, 40), 1.0); load("lemon", (.50, -.33, .036), (80, 20, 160), .95)
    def tag(name, im2, w, h, m44, r=(.6, .8)): o = card(name, w, h, .0006, printed(name, picture(name, im2), (w, h), None, r, .2, .16, 1200), .0002); o.matrix_world = m44; return o
    t = Image.new("RGB", (1500, 760), (238, 220, 178)); d = ImageDraw.Draw(t); d.rectangle((40, 40, 1460, 720), outline=(30, 82, 96), width=8); d.rectangle((1130, 40, 1140, 720), fill=(30, 82, 96)); d.text((90, 90), "PREMIÈRE CLASSE", font=font(JOST, 62), fill=(196, 58, 48)); d.text((90, 210), "Ana & Boris", font=font(F_ + "gloock-400-normal.ttf", 165), fill=(24, 62, 74)); d.text((90, 480), "Villa Lago, Lenno", font=font(C.EBG, 92), fill=(24, 62, 74)); d.text((90, 600), "Samedi 12 Juin 2027, 16 h", font=font(C.EBG, 70), fill=(196, 58, 48)); q = Image.new("L", (700, 300), 0); centre(ImageDraw.Draw(q), (350, 150), "ALLER", font(JOST, 130), 255); q = q.rotate(90, expand=True); t.paste((196, 58, 48), (1150, 30), q)
    T = mathutils.Matrix.Translation; tag("ticket", t, .20, .101, T((-.05, -.47, .0012)) @ Matrix_(-13, "Z")); pc = im.crop((46, 480, 954, 1092)); tag("postcard", pc, .148, .10, T((.20, -.56, .0012)) @ Matrix_(17, "Z"), (.3, .5)); tag("pc2", ImageChops_(pc), .148, .10, T((-.29, -.36, .0012)) @ Matrix_(24, "Z"), (.3, .5))
    rail = principled("rail", (.86, .84, .78), .4)[0]; dust((-.8, .8, -.7, .1), 0, 160, (.0002, .0006)); area("bounce", (-.9, -1.2, .9), (0, 0, .15), (1, 1), 9, (1, .93, .84)); camera((.12, -1.78, .80), (0, .02, .215), 41, 4.0, 1.72).data.clip_end = 20000


def Matrix_(deg, axis): return mathutils.Matrix.Rotation(math.radians(deg), 4, axis)
def ImageChops_(im): return Image.fromarray((np.asarray(im.convert("RGB"), float)[:, ::-1] * (1.0, .92, .78)).astype(np.uint8))


def stripes(a, b, scale=26):
    m, n, l, bs = principled("stripes", a, .85); tc = n.new("ShaderNodeTexCoord"); w = n.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = scale; w.bands_direction = "X"; l.new(tc.outputs["Object"], w.inputs["Vector"]); r = n.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].position = .62; r.color_ramp.elements[1].color = (*b, 1); l.new(w.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs["Color"], bs.inputs["Base Color"]); z = noise(n, l, 900, 3, tc.outputs["Object"]); bump_from(n, l, bs, z, .3, .0006); return m


def cloth(name, at, size, thick, mat, seed):
    """a folded piece of clothing: a soft stack of layers"""
    k = 2
    for i in range(k):
        o = box(name + str(i), (size[0] - i * .004, size[1] - i * .003, thick / k * 1.05), (at[0] + rng.uniform(-.003, .003), at[1], at[2] + thick / k * (i + .5)), mat, thick / k * .5); s = o.modifiers.new("s", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.levels = s.render_levels = 5
        t = bpy.data.textures.new(name + str(i), "CLOUDS"); t.noise_scale = .07; dm = o.modifiers.new("d", "DISPLACE"); dm.texture = t; dm.strength = .017; dm.mid_level = .5; dm.texture_coords = "GLOBAL"


# ---------------------------------------------------------------- Amalfi: lunch under the lemons
def majolica(S_=2400):
    im = Image.new("RGB", (S_, S_), (246, 241, 226)); d = ImageDraw.Draw(im); c = S_ / 2; blue, deep, yel, org, gr, lg = (34, 84, 168), (18, 48, 118), (246, 190, 36), (222, 118, 26), (42, 108, 62), (104, 156, 70)
    def ring(r, w, col): d.ellipse((c - r, c - r, c + r, c + r), outline=col, width=w)
    ring(c * .985, 44, blue); ring(c * .935, 9, deep); ring(c * .575, 9, deep); ring(c * .555, 24, yel); ring(c * .525, 9, deep)
    def pt(a, r): return (c + r * math.cos(a), c + r * math.sin(a))
    def blob(a, r, L, w, turn, col, edge=None):
        x, y = pt(a, r); th = a + turn; P = []
        for t in np.linspace(0, 2 * math.pi, 60): u, v = math.cos(t) * L, math.sin(t) * w * (1 - .35 * abs(math.cos(t)) ** 3); P.append((x + u * math.cos(th) - v * math.sin(th), y + u * math.sin(th) + v * math.cos(th)))
        d.polygon(P, fill=col); d.line(P + P[:2], fill=edge or deep, width=6)
    n = 10
    for k in range(n):
        a = k * 2 * math.pi / n + rng.normal(0, .012)
        d.line([pt(a + t, c * (.755 + .075 * math.sin(t * n))) for t in np.linspace(0, 2 * math.pi / n, 40)], fill=gr, width=13)
        for q, r, tr, col in ((.13, .855, .9, gr), (.21, .665, -.7, lg), (.44, .69, 2.3, gr), (.50, .86, -2.2, lg), (.32, .875, .2, gr)): blob(a + q, c * r, c * .075, c * .030, tr + math.pi / 2, col)
        blob(a, c * .755, c * .098, c * .075, 1.05, yel, org); blob(a + .015, c * .775, c * .045, c * .018, 1.05, (255, 222, 116), (255, 222, 116)); X, Y = pt(a + .315, c * .765)
        for j in range(5): p = (X + 27 * math.cos(j * 1.2566), Y + 27 * math.sin(j * 1.2566)); d.ellipse((p[0] - 19, p[1] - 19, p[0] + 19, p[1] + 19), fill=(255, 255, 250), outline=blue, width=5)
        d.ellipse((X - 14, Y - 14, X + 14, Y + 14), fill=org)
        for j in range(3): x, y = pt(a + .10 + j * .17, c * .955); d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=yel)
    centre(d, (c, c * .80), "Ana", font(F_ + "marcellus-400-normal.ttf", 330), blue); centre(d, (c, c * 1.02), "&", font(C.CORM_I, 200), org); centre(d, (c, c * 1.24), "Boris", font(F_ + "marcellus-400-normal.ttf", 330), blue)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), np.float32); a *= (1 + .035 * smooth_noise((S_ // 6, S_ // 6), 6, 4).repeat(6, 0).repeat(6, 1))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def lemons():
    day(float(os.environ.get("TURN", 32)), .46, (1, .93, .84)); sun("sun", 122, 46, 9.5, .53, (1, .88, .68)); terrace(2.25, -.45, .42); lin = scanned("linen", "rough_linen", .42, (1, .96, .89), .6, 1.0, 1, (.8, .95), .55, .0014)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=260, size=2.2, location=(0, .15, 0)); tb = bpy.context.active_object; co = np.empty(len(tb.data.vertices) * 3); tb.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); k = 261; co[:, 2] += (.0016 * smooth_noise((k, k), 16, 2) + .0009 * smooth_noise((k, k), 5, 8)).ravel()[:len(co)]; tb.data.vertices.foreach_set("co", co.ravel()); tb.data.materials.append(lin); bpy.ops.object.shade_smooth()
    glz = printed("maj", picture("maj", majolica()), (.30, .30), None, (.10, .20), .02, .04, 300, 1.0); wh = principled("glaze", (.90, .86, .76), .14)[0]; wh.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .8
    prof = [(.0001, .010), (.078, .010), (.090, .0125), (.100, .0185), (.146, .0285), (.150, .0275), (.149, .025), (.100, .013), (.090, .007), (.070, .003), (.066, 0), (.0001, .003)]; pl = lathe("plate", rounded(prof, .003), glz, 220); pl.location = (0, 0, .006); pl.rotation_euler[2] = math.radians(-6)
    ch = lathe("charger", rounded([(.0001, .003), (.12, .003), (.168, .010), (.172, .009), (.168, .006), (.12, 0), (.0001, 0)], .002), scanned("ch", "Travertine009", .3, (.80, .62, .42), 1, .9, 1, (.5, .7), .4, .001), 200)
    g = glass("wineglass", (1, 1, 1), 1.48); w = principled("wine", (.78, .60, .20), .02)[0]; wb = w.node_tree.nodes["Principled BSDF"]; wb.inputs["Transmission Weight"].default_value = 1; wb.inputs["IOR"].default_value = 1.34; wb.inputs["Base Color"].default_value = (.98, .90, .55, 1)
    for x, y in ((.25, .20), (-.36, .52)):
        o = lathe("glass", rounded([(.0001, .002), (.030, .0015), (.034, .003), (.012, .006), (.0042, .014), (.0038, .080), (.008, .092), (.028, .112), (.036, .140), (.034, .180), (.029, .210), (.0281, .210), (.0329, .180), (.0347, .140), (.027, .1135), (.0001, .097)], .002), g, 130, 70); o.location = (x, y, .002); q = lathe("wine", [(.0001, .098), (.0265, .1140), (.0342, .140), (.0338, .158), (.0001, .158)], w, 120, 60); q.location = (x, y, .002)
    e, _ = load("metal_jug", (-.34, .50, 0), (0, 0, 28), .85); load("wine_bottles_01", (.44, .62, 0), (0, 0, 20), 1.0)
    lf = leaf_mat("lemonleaf", (.020, .085, .018), (.075, .20, .035)); L = [(.19, -.10, .034, 90, 10, 30), (.245, -.045, .036, 82, 30, 140), (-.225, -.055, .034, 95, 0, -50), (-.10, .235, .036, 88, 20, 80), (.02, .30, .036, 92, 0, 200), (-.02, .245, .078, 70, 0, 20), (.36, .02, .036, 90, 0, 110)]
    for x, y, z, a, b, c in L: load("lemon", (x, y, z), (a, b, c), 1.02)
    P, D = [], []
    for x, y, z, *_ in L[:5]:
        for k in range(3): a = rng.uniform(0, 6.3); P.append((x + .03 * math.cos(a), y + .03 * math.sin(a), .022)); D.append((math.cos(a), math.sin(a), rng.uniform(.0, .35)))
    leaves("loose", P, D, .085, lf); bark = principled("bark", (.16, .11, .07), .8)[0]; P, D = [], []                                    # the pergola: boughs along the top of the picture, and more behind the camera to dapple the light
    for i in range(46):
        near = i < 26; a = Vector((rng.uniform(-1.0, 1.0), rng.uniform(.45, 1.1), rng.uniform(.66, .86))) if near else Vector((rng.uniform(-1.6, .9), rng.uniform(-.2, 2.2), rng.uniform(1.25, 1.9))); dr = Vector((rng.normal(0, 1), rng.normal(0, .5), rng.uniform(-.9, -.05) if near else rng.normal(0, .3))).normalized(); ln = rng.uniform(.22, .48); pts = [a + dr * ln * t + Vector((0, 0, -.12 * t * t)) for t in np.linspace(0, 1, 12)]; tube("bough", pts, .0045, bark)
        for p in pts[1:]:
            for _k in range(3): P.append(p); D.append(dr * .5 + Vector(rng.normal(0, .8, 3)))
        if near and rng.random() < .8: load("lemon", pts[-1] - Vector((0, 0, .055)), (180 + rng.normal(0, 10), rng.normal(0, 10), rng.uniform(0, 360)), 1.05)
    leaves("pergola", P, D, .10, lf); area("bounce", (.3, -1.2, .8), (0, 0, .05), (1.2, .8), 7, (1, .95, .86)); camera((.04, -.92, .47), (.0, .16, .185), 37, 4.0, .98).data.clip_end = 20000


# ---------------------------------------------------------------- Palm Springs: a motel sign at blue hour
def thin(a):
    """a drawn word down to its single middle line (Zhang-Suen), the way a glass bender would draw it"""
    a = a.astype(np.uint8).copy()
    while True:
        done = True
        for step in (0, 1):
            p = np.pad(a, 1); P = [p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:], p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2]]; B = sum(q.astype(int) for q in P); T = sum(((P[i] == 0) & (P[(i + 1) % 8] == 1)).astype(int) for i in range(8)); c1 = P[0] * P[2] * (P[4] if step == 0 else P[6]); c2 = (P[2] if step == 0 else P[0]) * P[4] * P[6]; k = (a == 1) & (B >= 2) & (B <= 6) & (T == 1) & (c1 == 0) & (c2 == 0)
            if k.any(): a[k] = 0; done = False
        if done: return a


def neon(word, fnt, height, at, mat, r=.013, px=300):
    f = font(fnt, px); x0, y0, x1, y1 = f.getbbox(word); im = Image.new("L", (x1 - x0 + 40, y1 - y0 + 40), 0); ImageDraw.Draw(im).text((20 - x0, 20 - y0), word, font=f, fill=255); a = thin(np.asarray(im) > 110); y, x = np.nonzero(a); s = height / px; W = im.width * s
    pts = np.stack([x * s - W / 2, np.zeros(len(x)), (im.height - y) * s], 1); from scipy.spatial import cKDTree; t = cKDTree(pts); pts = np.array([pts[i].mean(0) for i in t.query_ball_point(pts, s * 4.5)]) + np.array(at); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r); b = bpy.context.active_object; v0 = np.array([v.co for v in b.data.vertices]); f0 = np.array([p.vertices for p in b.data.polygons]); bpy.data.objects.remove(b); n = len(pts); V = (pts[:, None] + v0[None]).reshape(-1, 3); F = (f0[None] + (np.arange(n) * len(v0))[:, None, None]).reshape(-1, 3); o = mesh("neon", V.tolist(), F.tolist(), mat, None, True, 180); return W


def curtain(k):
    """a lit window with its curtains drawn"""
    m = glow("win%d" % k, (1, .58, .24), 1); n, l = m.node_tree.nodes, m.node_tree.links; tc = n.new("ShaderNodeTexCoord"); w = n.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 2.3; w.inputs["Distortion"].default_value = 1.6; w.inputs["Detail Scale"].default_value = .5; l.new(tc.outputs["Object"], w.inputs["Vector"]); r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = .25 if k % 3 else .05; r.inputs["To Max"].default_value = 1.7 if k % 3 else .22; l.new(w.outputs["Fac"], r.inputs["Value"]); l.new(r.outputs[0], n["Principled BSDF"].inputs["Emission Strength"]); return m


def neon_():
    sky("qwantani_dusk_2_puresky", .11, glow_side("qwantani_dusk_2_puresky") + 24, True, (.86, .80, 1.0)); teal = scanned("teal", "white_stucco", 1.6, (.010, .075, .095), 1, 1, 1, (.5, .75), .25, .002); coral = principled("coral", (.72, .16, .10), .30)[0]; cream_ = principled("creamp", (.86, .78, .62), .35)[0]; wall = scanned("wall", "white_stucco", 2.2, (.94, .60, .50), 1, 1, 1, (.8, .95), .5, .004); chrome = principled("chrome", (.8, .8, .8), .12, 1)[0]
    pink, warm, blue = glow("pink", (1, .06, .20), 8.5), glow("warm", (1, .42, .10), 7), glow("blue", (.10, .70, 1), 6); sx, sy = 0, 0
    for x, h_ in ((-1.05, 5.0), (.95, 6.7)): box("post", (.16, .16, h_), (x, .15, h_ / 2), cream_, .03)
    P = [(-1.95, 3.0), (1.75, 2.75), (2.10, 5.55), (-1.60, 5.25)]; V = [(x, y, z) for y in (-.12, .26) for x, z in P]; mesh("panel", V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], teal, None, False); c = np.mean(P, 0); tube("edge", [(c[0] + (x - c[0]) * .965, -.16, c[1] + (z - c[1]) * .95) for x, z in P], .016, warm, True)
    script = next((F_ + q for q in ("yellowtail-400-normal.ttf", "newsreader-300-italic.ttf", "cormorant-garamond-400-italic.ttf") if os.path.exists(F_ + q)), C.CORM_I)
    neon("Ana", script, 1.35, (-.52, -.21, 4.16), pink, .017); neon("&", C.CORM_I, .80, (.72, -.21, 4.22), warm, .014); neon("Boris", script, 1.35, (.18, -.21, 3.14), pink, .017)
    box("vac", (2.1, .22, .50), (-.05, .10, 2.35), coral, .03); neon("JUST MARRIED", JOST, .27, (-.05, -.06, 2.22), blue, .0095, 220)
    q = Vector((.95, .1, 6.75))                                                    # the starburst every desert motel wore
    for i in range(16): a = i * math.pi / 8 + .1; L = 1.0 if i % 2 == 0 else .62; d = Vector((math.cos(a), 0, math.sin(a))); tube("ray", [q, q + d * L], .012, chrome); ball(q + d * L, .045, warm if i % 2 == 0 else blue, 20)
    ball(q, .13, coral, 40); dk = principled("dk", (.012, .016, .022), .8)[0]
    for x, y, h, r, l_ in ((-4.6, 9, 9.5, 2.9, .5), (4.9, 11, 11.5, 3.1, -.6), (7.6, 16, 10, 2.8, .4), (-9, 19, 11, 3.0, .3), (2.2, 24, 9.0, 2.8, .2)): palm((x, y, 0), h, r, dk, l_)
    box("motel", (16, 4, 3.0), (3.0, 6.6, 1.5), wall, .03); box("roof", (17.5, 5.6, .22), (3.0, 6.1, 3.15), cream_, .04)
    area("spill", (0, 1.2, 4.2), (0, 9, 3), (3, 2), 260, (1, .22, .34))
    for k in range(6):
        x = -3.4 + k * 2.6; box("door", (.95, .06, 2.1), (x, 4.58, 1.05), (coral, principled("mus", (.80, .48, .08), .4)[0], teal)[k % 3], .02); box("win", (1.1, .05, .95), (x + 1.25, 4.59, 1.45), curtain(k), .01); ball((x, 4.45, 2.55), .07, warm, 20); point((x, 4.25, 2.5), 34, (1, .58, .26), .06)
    ds = scanned("deck", "Travertine009", 1.6, (.92, .80, .68), .8, .8, 1, (.35, .6), .3, .003); mesh("deck", [(-20, .8 + 1.0, .0), (20, 1.8, .0), (20, 40, .0), (-20, 40, .0)], [(0, 1, 2, 3)], ds, None, False); box("coping", (40, .5, .12), (0, 1.62, -.0), ds, .03); mesh("side", [(-20, 1.4, .02), (20, 1.4, .02), (20, 1.4, -1.6), (-20, 1.4, -1.6)], [(0, 1, 2, 3)], principled("tile", (.05, .42, .48), .2)[0], None, False)
    m, n, l, b = principled("poolw", (.004, .10, .13), .015); b.inputs["IOR"].default_value = 1.33; b.inputs["Emission Color"].default_value = (.01, .30, .36, 1); b.inputs["Emission Strength"].default_value = .30; tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, .45, 1); l.new(tc.outputs["Object"], mp.inputs["Vector"]); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 2.6; z.inputs["Detail"].default_value = 2.5; z.inputs["Distortion"].default_value = .6; l.new(mp.outputs["Vector"], z.inputs["Vector"]); bump_from(n, l, b, z.outputs["Fac"], .16, .06); mesh("pool", [(-20, -14, -.18), (20, -14, -.18), (20, 1.4, -.18), (-20, 1.4, -.18)], [(0, 1, 2, 3)], m, None, False)
    for o in list(bpy.data.objects):                                              # the sign stands behind the pool's edge
        if o.name.split(".")[0] in ("post", "panel", "edge", "neon", "vac", "ray", "Sphere") and o.location.y < 3 and o.type in ("MESH", "CURVE") and not o.name.startswith("coping"): o.location.y += 2.3
    cam = camera((-1.2, -8.4, .55), (.15, 2, 3.05), 28, None); cam.data.clip_end = 500


# ---------------------------------------------------------------- The Tide: their names in the sand
def sand():
    sky("ivy_beach_dusk", .9, float(os.environ.get("TURN", 57.6)), True, (1.10, .82, .66)); nx, ny = (700, 1100) if TEST else (1100, 1750); X0, X1, Y0, Y1 = -1.15, 1.15, -.5, 3.1; W, H = nx, ny; t = Image.new("L", (W, H), 0); d = ImageDraw.Draw(t); s = nx / (X1 - X0); f = next((F_ + q for q in ("yellowtail-400-normal.ttf", "newsreader-300-italic.ttf") if os.path.exists(F_ + q)), C.CORM_I)
    def at(x, y): return ((x - X0) * s, (Y1 - y) * s)
    sq = (Y1 - Y0) / (ny / s); centre(d, at(0, 1.26), "Ana", font(C.CORM_I, .56 * s), 255); centre(d, at(0, .905), "&", font(C.CORM_I, .36 * s), 255); centre(d, at(0, .55), "Boris", font(C.CORM_I, .47 * s), 255); a = np.asarray(t) > 110; from scipy.ndimage import distance_transform_edt as edt; sk = thin(a); g = nx / 700; wob = smooth_noise((ny, nx), 9 * g, 3) * .0016; ds_ = edt(1 - sk) / s + wob; r = .0145
    groove = -.021 * np.clip(1 - (ds_ / r) ** 2, 0, 1) ** .7; rim = .0045 * np.exp(-((ds_ - r * 1.35) / (r * .42)) ** 2) * (1 + .35 * smooth_noise((ny, nx), 2.2 * g, 6)); yy, xx = np.mgrid[0:ny, 0:nx]; y = Y1 - (yy / (ny - 1)) * (Y1 - Y0); x = X0 + xx / (nx - 1) * (X1 - X0); slope = -.055 * np.clip(y - 1.5, 0, 9) ** 1.2; rip = .0022 * smooth_noise((ny, nx), 26 * g, 9) + .0010 * smooth_noise((ny, nx), 7 * g, 10) + .0006 * smooth_noise((ny, nx), 1.6, 12); z = groove + rim + rip + slope
    V = np.stack([x.ravel(), y.ravel(), z.ravel()], 1); i = np.arange(nx * ny).reshape(ny, nx); Fc = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4); m = scanned("sand", "coast_sand_01", .55, (1.0, .84, .66), 1.0, 1.25, 1.0, (.42, .75), .55, .0016); mesh("sand", V.tolist(), Fc.tolist(), m, None, True, 180)
    mesh("far", [(-30, -2, -.012), (-1.1, -2, -.012), (-1.1, 3.4, -.13), (-30, 3.4, -.13), (1.1, -2, -.012), (30, -2, -.012), (30, 3.4, -.13), (1.1, 3.4, -.13)], [(0, 1, 2, 3), (4, 5, 6, 7)], m, None, False)
    wm, n, l, b = principled("sea", (.02, .10, .12), .05); b.inputs["IOR"].default_value = 1.33; b.inputs["Transmission Weight"].default_value = .55; an = n.new("ShaderNodeVertexColor"); an.layer_name = "foam"; mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(an.outputs["Color"], mx.inputs["Factor"]); mx.inputs["A"].default_value = (.20, .34, .34, 1); mx.inputs["B"].default_value = (.95, .93, .90, 1); l.new(mx.outputs["Result"], b.inputs["Base Color"]); inv = n.new("ShaderNodeMath"); inv.operation = "MULTIPLY_ADD"; inv.inputs[1].default_value = -.85; inv.inputs[2].default_value = .85; l.new(an.outputs["Color"], inv.inputs[0]); l.new(inv.outputs[0], b.inputs["Transmission Weight"]); ro = n.new("ShaderNodeMath"); ro.operation = "MULTIPLY_ADD"; ro.inputs[1].default_value = .8; ro.inputs[2].default_value = .05; l.new(an.outputs["Color"], ro.inputs[0]); l.new(ro.outputs[0], b.inputs["Roughness"])
    kx, ky = (900, 700) if TEST else (1500, 1100); u = np.linspace(-1, 1, kx); vv = np.linspace(0, 1, ky); gx, gv = np.meshgrid(u, vv); gx = 14 * (.22 * gx + .78 * gx ** 3); edge = 1.62 + .10 * np.sin(gx * 1.7 + 1) + .05 * np.sin(gx * 4.3) + .02 * np.sin(gx * 11 + 2); gy = edge + gv ** 2.6 * 34; dist = gy - edge; nz = smooth_noise((ky, kx), 9, 21); nf = smooth_noise((ky, kx), 3, 22); fz = smooth_noise((ky, kx), 1.1, 23); lace = np.clip(1 - np.abs(nz + .4 * nf) * 2.4, 0, 1); front = np.exp(-(dist / .045) ** 2); foam = np.clip(front * 1.6 + lace ** 1.5 * np.exp(-dist / .8) * 1.6, 0, 1)
    br = np.exp(-((dist - 3.6 - .3 * np.sin(gx * .7)) / .32) ** 2); foam = np.clip(foam + br * np.clip(.25 + 1.1 * nz + 1.0 * nf + .8 * fz, 0, 1.2), 0, 1) * np.clip(.78 + .30 * fz, .3, 1); hz = -.055 * np.clip(gy - 1.5, 0, 1.6) ** 1.2 + .012 * np.clip(dist / .03, 0, 1) + .022 * np.clip(dist / .5, 0, 1) + .012 * foam * np.clip(nf * .5 + .7, 0, 1.5) + br * .22 + .02 * np.sin(gy * 2.6 + .6 * np.sin(gx)) * np.clip(dist / 2, 0, 1) + .008 * smooth_noise((ky, kx), 5, 30) * np.clip(dist, 0, 1)
    V = np.stack([gx.ravel(), gy.ravel(), hz.ravel()], 1); i = np.arange(kx * ky).reshape(ky, kx); Fc = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); o = mesh("sea", V.tolist(), Fc.tolist(), wm, None, True, 180); ca = o.data.color_attributes.new("foam", "FLOAT_COLOR", "POINT"); q = foam.ravel(); ca.data.foreach_set("color", np.stack([q, q, q, np.ones_like(q)], -1).astype(np.float32).ravel())
    load("lambis_shell", (.60, .33, .004), (8, -6, 130), 1.25); sm = principled("peb", (.62, .52, .44), .5)[0]
    for _ in range(40): p = (rng.uniform(-1, 1), rng.uniform(-.2, 1.5)); e = ball((*p, .001), rng.uniform(.002, .006), sm, 12); e.scale = (1, .75, .5)
    sun("sun", 90.5, 8, 5.5, .8, (1, .52, .26)).visible_glossy = False; area("fill", (0, -1.5, 2.2), (0, 1, 0), (2, 2), 16, (.72, .80, 1)); cam = camera((0, -1.02, .98), (0, .95, .06), 27, 8, 1.7); cam.data.clip_end = 2000


# ---------------------------------------------------------------- Palm Shadow: written by the sun
def spray(at):
    """olive cut from the garden, standing in the vase"""
    bark = principled("twig", (.14, .11, .08), .8)[0]; P, D = [], []
    for i in range(9):
        a = rng.uniform(0, 6.3); o = rng.uniform(.10, .42); h = rng.uniform(.45, .85); pts = [Vector(at) + Vector((math.cos(a) * o * t * t, math.sin(a) * o * .6 * t * t, h * t)) for t in np.linspace(0, 1, 16)]; tube("twig", pts, .0035, bark)
        for p in pts[4:]:
            for s in (-1, 1): P.append(p); D.append(Vector((s * math.sin(a) + rng.normal(0, .3), s * math.cos(a) + rng.normal(0, .3), .7)))
    leaves("olive", P, D, .075, leaf_mat("oliveleaf", (.055, .080, .035), (.16, .19, .10)), .12)


def sunlight():
    world((.42, .46, .56), .34); wl = scanned("lime", "white_plaster_02", 2.2, (1.0, .82, .60), .8, 1.0, 1.15, (.85, .97), .7, .006); fl = scanned("floor", "terracotta_floor_tiles", 1.7, (.90, .80, .68), .62, .8, 1, (.4, .7), .5, .004); mesh("wall", [(-4, 0, 0), (4, 0, 0), (4, 0, 5), (-4, 0, 5)], [(0, 1, 2, 3)], wl, None, False); mesh("floor", [(-4, -5, 0), (4, -5, 0), (4, 0, 0), (-4, 0, 0)], [(0, 1, 2, 3)], fl, None, False)
    az, el = 232, 27; D = sun_dir(az, el); sun("sun", az, el, 11, .42, (1, .70, .38)); k = 1.35; off = D * k                 # everything the sun writes stands k metres up its path, out of the picture
    W, H = 1800, 2700; w, h = 1.62, 2.43; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); m0 = 60; d.rectangle((m0, W / 2, W - m0, H - m0), fill=255); d.ellipse((m0, m0, W - m0, W - m0), fill=255); centre(d, (W * .492, H * .37), "Ana", font(C.CORM_I, 620), 0); centre(d, (W * .492, H * .515), "&", font(C.CORM_I, 330), 0); centre(d, (W * .492, H * .66), "Boris", font(C.CORM_I, 620), 0)
    m = bpy.data.materials.new("gobo"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"]); t = n.new("ShaderNodeTexImage"); t.image = picture("gobo", im, True); df = n.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (.3, .2, .12, 1); tr = n.new("ShaderNodeBsdfTransparent"); x = n.new("ShaderNodeMixShader"); l.new(t.outputs["Color"], x.inputs["Fac"]); l.new(df.outputs[0], x.inputs[1]); l.new(tr.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); q = Vector((-.02, 0, 1.72)) + off
    def quad(x0, x1, z0, z1, mat, uv): o = mesh("gobo", [(q.x + x0, q.y, q.z + z0), (q.x + x1, q.y, q.z + z0), (q.x + x1, q.y, q.z + z1), (q.x + x0, q.y, q.z + z1)], [(0, 1, 2, 3)], mat, uv, False); o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False
    B = principled("blk", (.2, .15, .1), 1)[0]; a, b = w / 2, h / 2; quad(-a, a, -b, b, m, [(0, 0), (1, 0), (1, 1), (0, 1)]); quad(-7, -a, -4, 6, B, None); quad(a, 7, -4, 6, B, None); quad(-a, a, b, 6, B, None); quad(-a, a, -4, -b, B, None); fb = mesh("gobo", [(-14, -6, -1), (6, -6, -1), (6, -6, 3.6), (-14, -6, 3.6)], [(0, 1, 2, 3)], B, None, False); fb.visible_camera = fb.visible_diffuse = fb.visible_glossy = False
    pm = principled("palmy", (.05, .08, .03), .6)[0]; old = set(bpy.data.objects); c = Vector((0, 0, 1.72)) + D * 3.1
    for tip, base, dr in (((-.95, .0, .95), (1.5, .4, 2.2), .25), ((.0, .0, -1.28), (1.75, .3, .05), .18), ((.45, .2, 1.05), (2.0, .4, .75), .15), ((-1.2, .1, -.1), (-1.9, .3, -1.9), .2)): frond(c + Vector(base), c + Vector(tip), dr, pm, .30, 40)
    for o in set(bpy.data.objects) - old: o.visible_camera = False; o.visible_diffuse = False
    load("antique_ceramic_vase_01", (.78, -.42, 0), (0, 0, 30), 1.75); spray((.78, -.42, .50)); ben = scanned("bench", "wood_table_worn", .9, (.75, .56, .40), 1, .9, 1.1, (.4, .7), .4, .001); box("bench", (1.0, .34, .05), (-.80, -.42, .42), ben, .008); [box("leg", (.05, .28, .40), (x, -.42, .20), ben, .006) for x in (-1.22, -.38)]; cloth("throw", (-.86, -.42, .445), (.44, .30), .06, scanned("wl", "rough_linen", .3, (1, .95, .86), .6, 1.1, 1, (.85, .95), .5, .0014), 3)
    area("sky", (-1.5, -4.5, 3.8), (0, 0, 1.2), (3, 3), 160, (.72, .80, 1)); area("bounce", (.4, -2.4, .1), (0, 0, 1.4), (2.5, 1.5), 55, (1, .62, .34)); camera((.10, -4.35, 1.42), (.0, 0, 1.52), 33, None)


if __name__ == "__main__":
    reset(540, 960, 64) if TEST else reset(1080, 1920, 512); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .03 if TEST else .008; sc.cycles.max_bounces = 12; sc.cycles.transparent_max_bounces = 16; sc.cycles.sample_clamp_indirect = 6
    {"observatory": observatory, "suitcase": suitcase, "lemons": lemons, "neon": neon_, "sand": sand, "sunlight": sunlight}[SCENE](); sc.view_settings.exposure = {"suitcase": .35, "lemons": .45, "sand": .55, "sunlight": .35}.get(SCENE, 0); F = os.path.join(OUT, SCENE + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, {"suitcase": .15, "lemons": .15, "sand": .5, "sunlight": .35, "neon": .8}.get(SCENE, 1.0))
