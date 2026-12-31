"""Three gates in the clouds: Starlight (night), Sunrise (dawn) and Paradise (roses).
  blender -b --python-use-system-env -P gates.py -- <scene> <renders/gates> [test] [frame]
Clouds first: cloud-<a|b|c|d>  (each lit three times over, white: from the front, from behind, from everywhere; every gate tints them its own way)
Then:  <night|dawn|bloom>-<tall|wide>   112 frames, and -end the last one large; with `test` and a frame number, that one frame, small.   python pack_gates.py after."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS; ONE = next((int(a) for a in ARGS[2:] if a.isdigit()), None)
import new_ideas as I, options as O
from new_ideas import *
from bpy_extras.object_utils import world_to_camera_view as seen_at
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS; FRAMES = 112
ease = lambda t: t * t * (3 - 2 * t); ramp = lambda s, a, b: ease(min(1.0, max(0.0, (s - a) / (b - a))))
lin = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))


# ---------------------------------------------------------------- clouds, once and for all
SHAPE = {"a": (4.6, 5.4, [(-.5, 0, 1.0, 1.25), (.6, .2, 1.3, 1.1), (.1, 0, 2.4, 1.05), (-.3, .1, 3.4, .75), (.9, 0, .5, .9), (-1.2, 0, .5, .8)]), "b": (6.4, 3.8, [(-1.6, 0, .7, .95), (-.4, .1, 1.2, 1.15), (.9, 0, .9, 1.05), (2.0, 0, .4, .75), (.3, .2, 1.9, .7), (-2.4, 0, .3, .55)]), "c": (3.4, 2.4, [(-.4, 0, .5, .65), (.35, 0, .6, .75), (.95, 0, .3, .45), (-1.0, 0, .25, .4)]),
         "d": (15, 5.2, [(x + .3 * math.sin(x * 5), .5 * math.sin(x * 2.1), .3 + h, r) for x, h, r in ((-5.9, 0, .7), (-5.0, .4, .95), (-3.9, 1.0, 1.15), (-3.3, 2.0, .8), (-2.4, .3, 1.0), (-1.2, .1, .9), (-.1, .5, 1.05), (.9, 1.3, 1.2), (1.5, 2.4, .85), (2.3, .4, 1.1), (3.4, .2, .9), (4.3, .8, 1.0), (5.2, .3, .85), (6.0, 0, .6))])}


def cloud(k):
    w, h, blobs = SHAPE[k]; sc = bpy.context.scene; o = cumulus(blobs, "abcd".index(k) * 7 + 3, 13, 150 if TEST else 330, "cu"); sc.cycles.volume_bounces = 24; sc.cycles.max_bounces = 24; sc.cycles.volume_step_rate = 1.0; m = o.data.materials[0]; n, l = m.node_tree.nodes, m.node_tree.links; v = next(x for x in n if x.type == "PRINCIPLED_VOLUME"); D = v.inputs["Density"].default_value; v.inputs["Anisotropy"].default_value = .25
    tc = n.new("ShaderNodeTexCoord"); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 3.4 if k != "d" else 2.4; z.inputs["Detail"].default_value = 8; z.inputs["Roughness"].default_value = .62; l.new(tc.outputs["Object"], z.inputs["Vector"]); r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .38; r.inputs["From Max"].default_value = .60; r.inputs["To Min"].default_value = D * .05; r.inputs["To Max"].default_value = D * 1.7; l.new(z.outputs["Fac"], r.inputs["Value"]); l.new(r.outputs[0], v.inputs["Density"])
    sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; W = 1500 if k == "d" else 1000; W = W // 3 if TEST else W; sc.render.resolution_x, sc.render.resolution_y = W, round(W * h / w); cam = camera((0, -40, h / 2 - 1.0), (0, 0, h / 2 - 1.0), 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = max(w, h)
    for p in ("front", "back", "all"):
        for x in [x for x in sc.objects if x.type == "LIGHT"]: bpy.data.objects.remove(x)
        world((1, 1, 1), .75 if p == "all" else 0)
        if p == "front": sun("s", -128, 40, 4.2, 3, (1, 1, 1))
        if p == "back": sun("s", 74, 34, 5.5, 3, (1, 1, 1))
        render_still(os.path.join(OUT, "cloud-%s-%s.png" % (k, p)))


CARDS = []
def card(k, x, y, z, w, flip=False, drift=0.0, near=1.0):
    """a cloud standing in the scene. near: how much of the light behind the gate reaches it"""
    W, H, _ = SHAPE[k]; h = w * H / W; m = bpy.data.materials.new("card"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"]); tot = None; tint = {}; al = None
    for p in ("front", "back", "all"):
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(OUT, "cloud-%s-%s.png" % (k, p)), check_existing=True); t.extension = "CLIP"; al = t; mu = n.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; l.new(t.outputs["Color"], mu.inputs[0]); tint[p] = mu.inputs[1]
        if tot is None: tot = mu.outputs[0]
        else: a = n.new("ShaderNodeVectorMath"); a.operation = "ADD"; l.new(tot, a.inputs[0]); l.new(mu.outputs[0], a.inputs[1]); tot = a.outputs[0]
    e = n.new("ShaderNodeEmission"); l.new(tot, e.inputs["Color"]); tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader"); fade = n.new("ShaderNodeMath"); fade.operation = "MULTIPLY"; fade.inputs[1].default_value = 1; l.new(al.outputs["Alpha"], fade.inputs[0]); l.new(fade.outputs[0], mx.inputs["Fac"]); l.new(tr.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n["Material Output"].inputs["Surface"])
    u = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)]; o = mesh("card", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, u, False); o.location = (x, y, z); o.visible_shadow = o.visible_glossy = o.visible_diffuse = False; CARDS.append((o, tint, x, drift, near, fade.inputs[1], y))


def bank(wide):
    """the clouds round the gate"""
    X = 1.75 if wide else 1.0
    for x, y, z, w, f in ((-10, 30, 9.0, 25, 0), (11, 34, 10.2, 29, 1), (-1, 40, 10.6, 32, 0), (1, 27, 6.2, 26, 1)): card("d", x, y, z, w, f, .10 * np.sign(x), .9)
    for s in (-1, 1):
        f = s > 0; card("a", s * 5.4 * (1.25 if wide else 1), 15, 6.0 + .5 * s, 7.2, f, s * .16, 1); card("b", s * 5.6 * X, 10.5, 2.9 - .3 * s, 7.6, not f, s * .22, .9); card("a" if s < 0 or not wide else "b", s * 4.15 * X, 6.2, 2.2 + .3 * s, 4.7 if s < 0 or not wide else 6.6, not f, s * .26, .7); card("b", s * 3.9 * X, 2.6, .1 - .2 * s, 4.6, f, s * .30, .5); card("c", s * 2.95 * X, -.6, -1.0 + .2 * s, 2.8, not f, s * .34, .35); card("b", s * 3.1 * X, -3.0, -2.6, 4.2, f, s * .38, .25)
        if wide: card("b" if s > 0 else "a", s * 11.4, 12, 4.4 + .8 * s, 8.4, not f, s * .2, .7); card("b", s * 9.6, 4, .3 - .5 * s, 7.6, f, s * .3, .4)
    card("d", 1.5, 8, -.5, 27, False, .1, .75); card("d", -2, 3, -2.5, 26, True, -.12, .45); card("d", 2, -2, -4.7, 24, False, .12, .25)
    card("c", -.9, -7.0, -.7, 3.0, False, -1.1, .2); card("b", 1.2, -6.4, -1.2, 3.6, True, 1.2, .2)


def light_cards(front, back, all_, t):
    for o, tint, x, drift, near, fade, y in CARDS:
        o.location.x = x + drift * t; tint["front"].default_value = front; tint["back"].default_value = tuple(c * (.35 + .65 * near) for c in back); tint["all"].default_value = all_
        d = y - bpy.context.scene.camera.location.y; fade.default_value = min(1, max(0, (d - .5) / 1.6))


# ---------------------------------------------------------------- the gate itself
STEPS = 19; Y, Z = STEPS * .40 + .2, STEPS * .165
def stand():
    """steps, pillars, arch; the two leaves hang on empties so they can swing"""
    ma = scanned("marble", "Marble012", 1.6, (1, .97, .93), .5, 1.15, 1, (.16, .38), .2, .001); go = brass("gold", (1.0, .68, .27), .19, False); col = bpy.context.scene.collection
    for i in range(-20, STEPS): box("step", (3.3, .46, .17), (0, i * .40, i * .165), ma, .022)
    y, z = Y, Z; box("landing", (4.6, 3, .2), (0, y + 1.2, z - .02), ma, .03); L = []
    for s in (-1, 1):
        x = s * 1.55; box("base", (.90, .90, .34), (x, y, z + .17), ma, .03); box("base", (.78, .78, .16), (x, y, z + .42), ma, .03); box("shaft", (.60, .60, 2.9), (x, y, z + 1.95), ma, .03); box("panel", (.38, .02, 2.3), (x, y - .305, z + 1.95), ma, .012); box("cap", (.76, .76, .09), (x, y, z + 3.42), ma, .02); box("cap", (.96, .96, .13), (x, y, z + 3.54), ma, .03); [tube("band", [(x + a * .32, y + b * .32, z + q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .022, go) for q in (.55, 3.33)]
        lathe("urn", rounded([(0, 0), (.20, 0), (.18, .06), (.07, .12), (.09, .18), (.27, .40), (.31, .62), (.24, .68), (.27, .73), (.10, .86), (.05, .98), (0, 1.02)], .02), go, 80).location = (x, y, z + 3.6)
        e = bpy.data.objects.new("hinge", None); col.objects.link(e); had = set(col.objects); d = Vector((-s, 0, 0)); w = 1.19; top = lambda t: 2.42 + .95 * t ** 1.6; at = lambda t, q: d * w * t + Vector((0, 0, q))
        for i in range(11):
            t = i / 10; r = .032 if i in (0, 10) else .0165; tube("bar", [at(t, .06), at(t, top(t))], r, go); lathe("tip", [(0, -.05), (.036, 0), (.012, .05), (.032, .10), (0, .25)], go, 20).location = at(t, top(t)); lathe("knob", rounded([(0, -.05), (.03, -.03), (.036, 0), (.03, .03), (0, .05)], .004), go, 20).location = at(t, 1.0)
        for q, r in ((.10, .034), (.62, .020), (.90, .024), (1.10, .024)): tube("rail", [at(0, q), at(1, q)], r, go)
        for o_ in (.0, -.16): tube("rail", [at(t, top(t) - .10 + o_) for t in np.linspace(0, 1, 24)], .024, go)
        for i in range(10): tube("ring", [at((i + .5) / 10, .76) + Vector((.055 * math.cos(a), 0, .10 * math.sin(a))) for a in np.linspace(0, 6.283, 20)], .009, go)
        for c, zc, r in ((.27, 1.85, .27), (.73, 1.85, .27), (.27, 1.38, .19), (.73, 1.38, .19), (.5, 2.24, .20)):                                   # scrolls, both ways round
            for v in (1, -1): tube("scroll", [at(c, zc) + Vector((v * r * (1 - k / 46) * math.cos(k * .27) * -s, -.012, r * (1 - k / 46) * math.sin(k * .27) * v)) for k in range(45)], .015, go)
        for q in list(col.objects):
            if q not in had: q.parent = e
        e.location = (s * 1.215, y - .12, z); L.append((e, s))
    arc = lambda r, q: [(r * math.cos(a), y, z + 3.62 + q * math.sin(a)) for a in np.linspace(.10, math.pi - .10, 70)]; tube("arch", arc(1.52, 1.30), .040, go); tube("arch", arc(1.26, 1.04), .026, go); tube("arch", arc(1.39, 1.17), .012, go)
    for i, a in enumerate(np.linspace(.2, math.pi - .2, 23)): tube("ray", [(1.26 * math.cos(a), y, z + 3.62 + 1.04 * math.sin(a)), (1.52 * math.cos(a), y, z + 3.62 + 1.30 * math.sin(a))], .013, go)
    lathe("crown", [(0, -.06), (.07, 0), (.03, .09), (.085, .18), (0, .52)], go, 32).location = (0, y, z + 4.92)
    return L


def swing(L, a):
    for e, s in L: e.rotation_euler = (0, 0, math.radians(-s * a))


def sky_stops():
    r = next(x for x in bpy.context.scene.world.node_tree.nodes if x.type == "VALTORGB"); return r.color_ramp.elements


# ---------------------------------------------------------------- night
def night(wide):
    sc = bpy.context.scene; sc.render.film_transparent = True; grade([(0, (.05, .10, .34)), (.25, (.022, .045, .20)), (.7, (.006, .012, .07))], .9); L = stand(); bank(wide); q = np.random.default_rng(8)
    door = area("door", (0, Y + 2.4, Z + 2.4), (0, -4, 0), (2.2, 3.6), 1, (1, .56, .20)); inn = point((0, Y + 1.4, Z + 2.0), 1, (1, .60, .24), .5); area("moon", (-9, -6, 13), (0, 6, 3), (4, 4), 1100, (.34, .48, 1)); urn = [point((s * 1.55, Y - .7, Z + 4.3), 1, (1, .55, .2), .1) for s in (-1, 1)]; lamps = []
    for i in range(-8, STEPS, 2):
        for s in (-1, 1): g = glow("lamp", (1, .58, .22), 0); x = (s * 1.45, i * .40 - .02, i * .165 + .17); ball(x, .038, g, 16); lamps.append((i, g.node_tree.nodes, point((x[0], x[1] - .05, x[2] + .12), 0, (1, .54, .20), .04)))
    gl = glow("spark", (1, .66, .28), 30); D = [(ball((0, 0, 0), q.uniform(.006, .017), gl, 8), Vector((q.normal(0, 1.4), q.uniform(-3, 9), q.uniform(.4, 9))), Vector((q.normal(0, .16), q.normal(-.1, .1), q.uniform(.05, .30)))) for _ in range(110)]
    cache = O.sky_of_stars()
    def at(t):
        k = .035 * ramp(t, .1, .8) + .965 * ramp(t, 1.0, 3.3); swing(L, 72 * ramp(t, .95, 3.7)); door.data.energy = 1050 * k; inn.data.energy = 620 * k
        for u in urn: u.data.energy = 160 * ramp(t, 2.0, 2.8)
        for i, n, p in lamps: v = ramp(t, 2.1 + (STEPS - i) * .075, 2.35 + (STEPS - i) * .075); p.data.energy = 6.5 * v; next(i for x in n for i in x.inputs if i.name in ("Strength", "Emission Strength")).default_value = .02 + 15 * v
        for o, a, v in D: o.location = a + v * t; o.hide_render = t < 1.4
        light_cards(lin((.05, .085, .23), (.075, .12, .32), k), lin((.05, .08, .22), (1.0, .52, .20), k), (.022, .036, .11), t); return k
    def starry(im):
        W, H = im.size; a = np.asarray(im.convert("RGBA"), np.float32) / 255; w = max(round(H * .8), W); st = np.asarray(cache.resize((w, round(w * 1.375)), Image.LANCZOS), np.float32)[:H, :W] / 255 * 1.5; y = np.clip(np.mgrid[0:H, 0:W][0] / (H * .84), 0, 1)[..., None] ** 3; st = st * (1 - .55 * y) + y * np.array([.05, .07, .16]); return Image.fromarray((np.clip(a[..., :3] * a[..., 3:] + st * (1 - a[..., 3:]), 0, 1) * 255).astype(np.uint8))
    def after(im, t, c): k = at.k; im = starry(im); return through(im, c, k, (1, .68, .32), .80, .66, .10, .11, 1.30, .72, 1.12)
    return at, after


def through(im, c, k, col, hal, ray, wash, r, con, cut=.72, sat=1.24):
    """light coming through the gate at c, then the grade"""
    AFTER.clear()
    if k > .002: halo(c[0], c[1], r * 1.0, col, hal * k); halo(c[0], c[1], r * 3.2, col, wash * k); rays(c[0], c[1], ray * k, col, .62, cut)
    rich(sat, con)
    for f in AFTER: im = f(im)
    return im


# ---------------------------------------------------------------- dawn
def bird(at, m, dark, gold, lift, s=1.0):
    """a white dove, wings raised by `lift` (radians): body, head, eye, bill, two wings of three rows, a fanned tail"""
    B = bpy.data.objects.new("bird", None); bpy.context.scene.collection.objects.link(B); P = []; K = []
    for k in (-1, 1):
        for n_, L0, L1, w, y0 in ((13, .30, .60, .050, 0), (13, .19, .30, .044, -.010), (12, .11, .16, .036, -.018), (10, .06, .09, .030, -.024)):
            for i in range(n_):
                t = i / (n_ - 1); a = math.radians(6 + 72 * t ** 1.25); r = .07 + .52 * t; bend = lift * (1 - .30 * t) ; P.append(((k * r * math.cos(bend), .11 + .05 * math.sin(t * 3.1) - .05 * t, r * math.sin(bend) - y0 + .03), (k * math.sin(a) * math.cos(bend * .8), -math.cos(a), math.sin(a) * math.sin(bend * .8)), (0, 0, 1), L0 + (L1 - L0) * t, w, -k * .10))
    for i in range(11): a = (i - 5) * .10; P.append(((0, -.20, .004 * abs(i - 5)), (math.sin(a), -math.cos(a), -.05), (0, 0, 1), .33 - .012 * abs(i - 5), .042, 0))
    K.append(feathers("w", P, m, 8)); b = lathe("b", [(0, -.34), (.035, -.27), (.075, -.16), (.108, -.02), (.112, .08), (.088, .18), (.062, .25), (.058, .30), (.062, .345), (.052, .395), (.022, .425), (0, .43)], m, 32); b.rotation_euler = (-math.pi / 2, 0, 0); K.append(b); c = lathe("bill", [(.017, 0), (.012, .03), (0, .062)], gold, 12); c.rotation_euler = (-math.pi / 2 - .15, 0, 0); c.location = (0, .42, -.006); K.append(c); K += [ball((x * .052, .365, .014), .0085, dark, 12) for x in (-1, 1)]
    for x in K: x.parent = B
    B.location = at; B.scale = (s,) * 3; B.rotation_mode = "QUATERNION"; return B, K


def dove_mats(): return translucent("dove", (.96, .94, .90), (.88, .86, .86), .6, .30, 9), principled("eye", (.02, .01, .01), .15)[0], principled("bill", (.80, .38, .30), .4)[0]
def flap(p): return .30 + .80 * math.sin(p)


def dawn(wide):
    EARLY = [(0, (.62, .20, .16)), (.30, (.34, .10, .22)), (.42, (.16, .06, .22)), (.56, (.055, .035, .16)), (.82, (.012, .014, .07))]; LATE = [(0, (1.0, .42, .14)), (.30, (1.0, .42, .11)), (.42, (1.0, .27, .09)), (.56, (.70, .10, .18)), (.82, (.13, .04, .22))]
    grade(EARLY, .62); L = stand(); bank(wide); el = sky_stops(); m = bpy.data.materials.new("sun"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"]); lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .32; r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (1, .50, .10, 1); r.color_ramp.elements[1].color = (1, .17, .02, 1); r.color_ramp.elements[1].position = .9; l.new(lw.outputs["Facing"], r.inputs[0]); e = n.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = 2.4; l.new(r.outputs[0], e.inputs["Color"]); l.new(e.outputs[0], n["Material Output"].inputs["Surface"]); S = ball((0, 420, 0), 36, m, 96); S.visible_diffuse = S.visible_shadow = S.visible_glossy = False
    key = sun("s", 90, 20, 1, 1.2, (1, .50, .20)); gold = area("gold", (0, Y + 3.2, Z + 2.6), (0, 0, 0), (2.4, 3.6), 1, (1, .58, .22)); front = area("front", (-5, -6, 7), (0, 6, 3), (4, 4), 1, (1, .80, .76)); M = dove_mats(); q = np.random.default_rng(3); FL = []
    #      where from, where to, seconds it sets off, how long, size, beats a second
    for a, b, t0, d, s, f in (((-.5, 9, 4.6), (-1.75, 1.0, 6.2), 1.9, 3.1, .95, 3.2), ((.4, 9, 4.4), (1.25, .2, 4.9), 2.1, 2.9, .85, 3.5), ((.1, 9.5, 5.2), (.75, 3.5, 9.9), 2.2, 2.8, .9, 3.0), ((-.2, 9, 5.0), (-2.6, 4.4, 9.6), 2.0, 3.0, .8, 3.3), ((.6, 9, 4.2), (2.5, 3.6, 7.6), 2.4, 2.6, .85, 3.6), ((-.6, 9, 4.0), (-1.35, -1.6, 2.9), 2.3, 2.7, .8, 3.7), ((0, 9.5, 5.0), (-.9, 6.2, 11.2), 2.5, 2.5, .75, 3.1)) + ((((.3, 9, 4.8), (4.6, 2.2, 7.4), 2.2, 2.8, .9, 3.2), ((-.3, 9, 4.8), (-5.0, 3.2, 8.4), 2.0, 3.0, .9, 3.3)) if wide else ()):
        FL.append((Vector(a), Vector(b), t0, d, f, q.uniform(0, 6), [bird(a, *M, flap(p / 10 * 6.283), s) for p in range(10)]))
    def at(t):
        k = ramp(t, .2, 4.2); [setattr(x, "color", (*lin(a[1], b[1], k), 1)) for x, a, b in zip(el, EARLY, LATE)]; bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .42 + .22 * k; swing(L, 72 * ramp(t, 1.3, 3.8)); S.location.z = 62 + 104 * ramp(t, -.6, 4.6); key.data.energy = 15 * k; gold.data.energy = 60 + 1500 * ramp(t, .9, 3.8); front.data.energy = 60 + 430 * k; light_cards(lin((.13, .06, .13), (.50, .17, .15), k), lin((.42, .12, .10), (1.25, .56, .18), k), lin((.05, .025, .07), (.24, .075, .09), k), t)
        for a, b, t0, d, f, ph, P in FL:
            u = (t - t0) / (d * .78); on = 0 <= u <= 1; u = max(0, min(1.0, u)); v = 2.3 * u ** 1.25; w = lambda v: a.lerp(b, v) + Vector((0, 0, .5 * math.sin(min(1, v) * math.pi))); p = int((t * f + ph) * 10) % 10; g = (w(v + .02) - w(v - .02)).normalized()
            for i, (B, K) in enumerate(P):
                for x in K: x.hide_render = not (on and i == p)
                B.location = w(v); B.rotation_quaternion = (g + Vector((0, 0, .12))).to_track_quat("Y", "Z")
        at.sun = S.location.copy(); return .10 + .90 * ramp(t, .6, 4.0)
    def after(im, t, c): c = place(at.sun); return through(im, c, at.k, (1, .52, .18), .20, .55, .16, .155, 1.26, .80)
    return at, after


# ---------------------------------------------------------------- roses
def bloom(wide):
    grade([(0, (1.0, .36, .32)), (.30, (1.0, .37, .30)), (.44, (1.0, .28, .36)), (.60, (.72, .24, .52)), (.90, (.10, .10, .48))], .62); L = stand(); bank(wide); q = np.random.default_rng(12); me = [rose_mesh(a, o, 80 + a, .03) for a, o in ((24, .8), (32, 1.0), (28, .9))]
    cs = [veined("r%d" % i, *c) for i, c in enumerate((((.90, .40, .20), (.86, .12, .22), (.96, .42, .44)), ((.93, .60, .30), (.94, .36, .36), (.98, .66, .58)), CREAM, ((.55, .02, .06), (.62, .015, .08), (.85, .08, .18))))]; S = []; GP, GD, GT = [], [], []
    #   each flower: where, which way, and when along the climb (0 at the lowest step, 1 at the crown)
    for s in (-1, 1):
        for i in range(-12, STEPS):
            for _ in range(15): d = q.normal(0, .11, 3); S.append(((s * (1.42 + abs(d[0])), i * .40 + d[1], i * .165 + .13 + abs(d[2])), (d[0], -.1, .15), .62 * (i + 12) / (STEPS + 12)))
        for _ in range(250): h = q.uniform(0, 1) ** 1.3; d = q.normal(0, .12, 3); S.append(((s * (1.55 + .22 * math.sin(h * 8.1 + s)) + d[0], Y - .40 + d[1] * .5, Z + h * 3.7), d, .62 + .20 * h))
        for _ in range(270): a = q.uniform(.02, math.pi / 2); d = q.normal(0, .15, 3); S.append(((s * 1.42 * math.cos(a) + d[0], Y - .15 + d[1], Z + 3.62 + 1.18 * math.sin(a) + d[2]), d, .82 + .18 * a / 1.571))
    R = []
    for i, (p, d, w) in enumerate(S):
        z = q.uniform(.15, .31); R.append((put(me[i % 3], cs[int(q.choice(4, p=[.36, .30, .16, .18]))], p, (d[0] * 4, -1, d[2] * 4 + .4), z), z, w + q.uniform(0, .05)))
        for _ in range(5): GP.append(Vector(p) + Vector(q.normal(0, .09, 3))); GD.append(q.normal(0, 1, 3) + (0, -.4, 0)); GT.append(w + q.uniform(-.03, .02))
    G = leaves("green", GP, GD, .15, leaf_mat("g", (.025, .085, .030), (.12, .24, .06))); k_ = len(G.data.vertices) // len(GP); co = np.empty(len(G.data.vertices) * 3, np.float32); G.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); root = np.repeat(np.array(GP, np.float32), k_, 0); when = np.repeat(np.array(GT, np.float32), k_)
    lp = translucent("lp", (.92, .22, .30), (.97, .55, .52), .5, .4, 9); PT = [(Vector((q.normal(0, 1.7), q.uniform(-5, 7), q.uniform(-1, 9))), Vector((q.uniform(.1, .5), q.uniform(-.5, 0), q.uniform(-.75, -.3))), q.normal(0, 1, 3), q.normal(0, 1, 3), q.uniform(1, 3.4)) for _ in range(230)]; rest = feathers("rest", [((q.uniform(-1.4, 1.4), i * .40 + q.uniform(-.2, .15), i * .165 + .10), (*q.normal(0, 1, 2), 0), (0, 0, 1), .10, .042, .1) for i in range(-8, STEPS) for _ in range(9)], lp, 6)
    m = glow("sun", (1, .46, .20), 2.4); sunb = ball((0, 420, 168), 25, m, 96); sunb.visible_diffuse = sunb.visible_shadow = False; sun("s", 92, 20, 11, 1.2, (1, .58, .32)); gold = area("gold", (0, Y + 3.2, Z + 2.6), (0, 0, 0), (2.4, 3.6), 900, (1, .62, .34)); area("front", (-4, -7, 7), (0, 6, 3), (4, 4), 1000, (1, .74, .70)); state = {"p": None}
    def at(t):
        front = -.06 + 1.22 * min(1, max(0, (t - .15) / 3.7)) ** 1.15; g = lambda w, d: np.clip((front - w) / d, 0, 1)
        for o, z, w in R: k = float(g(w, .10)); k = k * k * (3 - 2 * k) * (1 + .18 * math.sin(k * math.pi)); o.scale = (z * max(.001, k),) * 3; o.hide_render = k < .01
        k = g(when - .05, .09)[:, None]; k = k * k * (3 - 2 * k); G.data.vertices.foreach_set("co", (root + (co - root) * k).ravel().astype(np.float32)); G.data.update(); swing(L, 72 * ramp(t, 1.7, 4.2))
        if state["p"]: bpy.data.objects.remove(state["p"])
        F = []
        for a, v, d, f, w in PT:
            p = a + v * t; p.x += .25 * math.sin(t * w + a.y); p.z = (p.z + 2) % 11 - 2; ro = mathutils.Euler((t * w, t * w * .7, 0)).to_matrix(); F.append((p, ro @ Vector(d), ro @ Vector(f), .10, .045, .2))
        state["p"] = feathers("pet", F, lp, 6); light_cards((.52, .25, .30), (1.15, .56, .36), (.25, .11, .19), t); k = ramp(t, 1.2, 4.0); gold.data.energy = 300 + 700 * k; return .35 + .65 * k
    def after(im, t, c): return through(im, place(Vector((0, 420, 168))), at.k, (1, .60, .34), .22, .45, .14, .15, 1.28, .80)
    return at, after


def place(p): c = seen_at(bpy.context.scene, bpy.context.scene.camera, p); return c.x, 1 - c.y


def film(kind, shape):
    wide = shape == "wide"; sc = bpy.context.scene; W, H = (1440, 810) if wide else (810, 1440)
    if TEST: W, H = W // 2, H // 2
    sc.render.resolution_x, sc.render.resolution_y = W, H; cam = camera((0, -4.9, 1.35), (0, 7, 4.35), 22 if wide else 32); cam.data.clip_end = 9000; at, after = globals()[kind](wide); d = os.path.join(OUT, "%s-%s" % (kind, shape)); os.makedirs(d, exist_ok=True); sc.cycles.adaptive_threshold = .05; sc.cycles.transparent_max_bounces = 96; mid = Vector((0, Y, Z + 2.25))
    for f in ([ONE] if ONE is not None else [FRAMES - 1] if "end" in ARGS or "near" in ARGS else range(FRAMES)):
        if "end" in ARGS or "near" in ARGS: sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if wide else (1080, 1920); sc.cycles.samples = 160; sc.cycles.adaptive_threshold = .02
        p = os.path.join(d, "%03d%s.png" % (f, "-test" if TEST else "-end" if "end" in ARGS else "-near" if "near" in ARGS else "")); j = p[:-4] + ".jpg"
        if os.path.exists(j) and not TEST: continue
        t = f / 24; u = min(1, t / 4.75); u = 1 - (1 - u) ** 2.4; back = 4.4 * (1 - u); cam.location = (0, -4.9 - back, 1.35 - back * .40); aim(cam, (0, 7, 4.35 - .5 * (1 - u))); 
        if "near" in ARGS: cam.location = (0, Y - 3.5, Z + .55); cam.data.lens = 20 if wide else 26; aim(cam, (0, Y, Z + (2.6 if wide else 3.0)))        # from the top step, looking up through it
        bpy.context.view_layer.update(); at.k = at(t); bpy.context.view_layer.update(); render_still(p); im = after(Image.open(p), t, place(mid)).convert("RGB"); im.save(j, quality=95)
        os.remove(p); print("FRAME", f, flush=True)
    if "near" in ARGS: return
    c = place(Vector((0, Y, Z + 4.92))); json.dump({"crown": c, "door": place(mid)}, open(os.path.join(OUT, "%s-%s.json" % (kind, shape)), "w"))


if __name__ == "__main__":
    k, _, v = NAME.partition("-"); reset(*((450, 800, 40) if TEST else (810, 1440, 48)))
    if k == "cloud": bpy.context.scene.cycles.samples = 40 if TEST else 160; bpy.context.scene.cycles.adaptive_threshold = .02; cloud(v)
    else: film(k, v)
