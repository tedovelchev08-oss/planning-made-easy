"""Palm Springs: a motel at blue hour. The names are neon the page bends itself (tube.js), so the sign is rendered empty.
  blender -b --python-use-system-env -P neon_motel.py -- <scene> <out dir> [test] [f=a-b]
scenes: off-tall | off-wide      the sign dark            on-tall | on-wide   (film: lit, the pool moving, a loop; frame 0 = the still)
        door-coral | door-mustard | door-teal   one motel door, square on      inside   the lit room behind it
        rack   the key board, its hooks empty      key-coral | key-mustard | key-teal   a key on its fob      water   (film loop) the pool from above"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
from bpy_extras.object_utils import world_to_camera_view as wcv
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; FR = next((a[2:] for a in ARGS if a.startswith("f=")), None); LOOP = 60
COL = dict(coral=(.70, .13, .075), mustard=(.78, .42, .055), teal=(.035, .30, .31))


def paint(name, c, rough=.42):
    """gloss paint on wood, brushed on by hand"""
    m, n, l, b = principled(name, c, rough); tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (60, 60, 3); l.new(tc.outputs["Object"], mp.inputs["Vector"]); z = noise(n, l, 4, 5, mp.outputs["Vector"]); bump_from(n, l, b, z, .25, .0009); r = noise(n, l, 7, 5, tc.outputs["Object"], rough - .1, rough + .16); l.new(r, b.inputs["Roughness"]); return m


def ripple(m, scale=2.6, stretch=.45, strength=.16, dist=.06):
    """moving water that comes back to where it began: two of the noise's four axes go round a circle"""
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, stretch, 1); l.new(tc.outputs["Object"], mp.inputs["Vector"]); z = n.new("ShaderNodeTexNoise"); z.noise_dimensions = "4D"; z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = 2.5; z.inputs["Distortion"].default_value = .6; l.new(mp.outputs["Vector"], z.inputs["Vector"]); bump_from(n, l, b, z.outputs["Fac"], strength, dist)
    def at(t): mp.inputs["Location"].default_value[2] = .30 * math.cos(2 * math.pi * t) / scale; z.inputs["W"].default_value = .30 * math.sin(2 * math.pi * t)
    at(0); return at


def door(c, x, y, z=0, no=""):
    """a flush door in its frame, three small lights cut in it, a brass knob"""
    p = paint("door", c); fr = paint("frame", (.80, .72, .58), .5); br = brass("knob", (.85, .60, .28), .22); box("door", (.92, .045, 2.06), (x, y, z + 1.03), p, .004); [box("jamb", (.07, .10, 2.16), (x + s * .505, y + .01, z + 1.08), fr, .006) for s in (-1, 1)]; box("head", (1.08, .10, .07), (x, y + .01, z + 2.125), fr, .006)
    for k in range(3): box("lite", (.20, .012, .20), (x + .18, y - .022, z + 1.72 - k * .30), glow("lt%d" % k, (1, .46, .14), .75), .004); [tube("bead", [(x + .18 + a, y - .028, z + 1.72 - k * .30 + b_) for a, b_ in ((-.105, -.105), (.105, -.105), (.105, .105), (-.105, .105))], .008, p, True)]
    ball((x - .37, y - .075, z + 1.0), .032, br, 40); turned(lathe("rose", rounded([(0, 0), (.036, 0), (.036, .006), (.012, .012), (.012, .05), (0, .05)], .002), br, 60), (x - .37, y - .024, z + 1.0), (0, -1, 0)); box("kick", (.80, .004, .16), (x, y - .025, z + .12), br, .001)


def motel(kind, lit):
    sky("qwantani_dusk_2_puresky", .11, glow_side("qwantani_dusk_2_puresky") + 24, True, (.86, .80, 1.0)); teal = scanned("teal", "white_stucco", 1.6, (.012, .085, .105), 1, 1, 1, (.5, .75), .25, .002); coral = paint("coral", (.60, .10, .06), .3); cream = paint("creamp", (.86, .78, .62), .38); wall_ = scanned("wall", "white_stucco", 1.5, (.94, .60, .50), 1, 1, 1.1, (.8, .95), .9, .007); chrome = principled("chrome", (.8, .8, .8), .12, 1)[0]; k = 1 if lit else 0; dead = principled("tubeoff", (.55, .50, .48), .25)[0]
    pink, warm, blue = [glow(a, c, s) if lit else dead for a, c, s in (("pink", (1, .06, .20), 8.5), ("warm", (1, .42, .10), 7), ("blue", (.10, .70, 1), 6))]; dy = 2.3
    for x, h in ((-1.05, 5.0), (.95, 6.7)): box("post", (.16, .16, h), (x, .15 + dy, h / 2), cream, .02)
    P = [(-1.95, 3.0), (1.75, 2.75), (2.10, 5.55), (-1.60, 5.25)]; mesh("panel", [(x, y + dy, z) for y in (-.12, .26) for x, z in P], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], teal, None, False); c = np.mean(P, 0); e = [(c[0] + (x - c[0]) * .965, c[1] + (z - c[1]) * .95) for x, z in P]; tube("edge", [(x, dy - .16, z) for x, z in e], .016, warm, True); tube("trim", [(x, dy - .125, z) for x, z in P], .03, chrome, True)
    for x0, x1, z in ((-1.35, .75, 4.65), (-.55, 1.35, 3.62)):                                # what the page's neon would throw on the board
        if lit: o = area("spill", ((x0 + x1) / 2, dy - .62, z), ((x0 + x1) / 2, dy, z), (x1 - x0, .5), 42, (1, .06, .22)); o.visible_camera = o.visible_glossy = False
    box("vac", (2.1, .22, .50), (-.05, .10 + dy, 2.35), coral, .02)
    if lit: o = area("spillb", (-.05, dy - .35, 2.35), (-.05, dy, 2.35), (1.7, .2), 9, (.14, .72, 1)); o.visible_camera = o.visible_glossy = False
    q = Vector((.95, .1 + dy, 6.75))
    for i in range(16): a = i * math.pi / 8 + .1; L = 1.0 if i % 2 == 0 else .62; d = Vector((math.cos(a), 0, math.sin(a))); tube("ray", [q, q + d * L], .012, chrome); ball(q + d * L, .045, warm if i % 2 == 0 else blue, 20)
    ball(q, .13, coral, 40); dk = principled("dk", (.012, .016, .022), .8)[0]
    for x, y, h, r, l_ in ((-4.6, 9, 9.5, 2.9, .5), (4.9, 11, 11.5, 3.1, -.6), (7.6, 16, 10, 2.8, .4), (-9, 19, 11, 3.0, .3), (2.2, 24, 9.0, 2.8, .2), (-13, 14, 10.5, 3, -.4), (13, 13, 9.6, 3, .5)): palm((x, y, 0), h, r, dk, l_)
    box("motel", (34, 4, 3.0), (3.0, 6.6, 1.5), wall_, .03); box("roof", (35.5, 5.6, .22), (3.0, 6.1, 3.15), cream, .04); box("skirt", (34, .03, .22), (3, 4.585, .11), teal, .01); wn = principled("cap", (.30, .28, .26), .4)[0]
    for i in range(-3, 10):
        x = -3.4 + i * 2.6; door(COL[("coral", "mustard", "teal")[i % 3]], x, 4.57); fr = paint("wf", (.80, .72, .58), .5); w0 = x + 1.28; box("glass", (1.10, .02, .95), (w0, 4.60, 1.45), curtain(i), .002); [box("wfr", (1.22, .08, .06), (w0, 4.56, 1.45 + s * .505), fr, .006) for s in (-1, 1)]; [box("wfr", (.06, .08, 1.07), (w0 + s * .58, 4.56, 1.45), fr, .006) for s in (-1, 0, 1)]; lathe("shade", rounded([(.035, .12), (.085, 0), (.08, 0), (.03, .115)], .003), wn, 60).location = (x, 4.42, 2.46); ball((x, 4.42, 2.45), .045, glow("bulb", (1, .55, .22), 60), 20); point((x, 4.36, 2.36), 34, (1, .58, .26), .06)
    if lit: area("spill2", (0, 1.2, 4.2), (0, 9, 3), (3, 2), 260, (1, .22, .34))
    ds = scanned("deck", "Travertine009", 1.6, (.92, .80, .68), .8, .8, 1, (.35, .6), .3, .003); mesh("deck", [(-24, 1.8, .0), (24, 1.8, .0), (24, 40, .0), (-24, 40, .0)], [(0, 1, 2, 3)], ds, None, False); box("coping", (48, .5, .12), (0, 1.62, -.0), ds, .03); mesh("side", [(-24, 1.4, .02), (24, 1.4, .02), (24, 1.4, -1.6), (-24, 1.4, -1.6)], [(0, 1, 2, 3)], principled("tile", (.05, .42, .48), .2)[0], None, False)
    m, n, l, b = principled("poolw", (.004, .10, .13), .015); b.inputs["IOR"].default_value = 1.33; b.inputs["Emission Color"].default_value = (.01, .30, .36, 1); b.inputs["Emission Strength"].default_value = .30; at = ripple(m); mesh("pool", [(-24, -14, -.18), (24, -14, -.18), (24, 1.4, -.18), (-24, 1.4, -.18)], [(0, 1, 2, 3)], m, None, False)
    r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1920, 1080); cam = camera((-1.2, -8.4, .55), (.15, 2, 2.95), 30, None)
    else: cam = camera((-1.2, -8.4, .55), (.15, 2, 3.05), 28, None)
    cam.data.clip_end = 500; bpy.context.view_layer.update(); f = lambda p: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(wcv(bpy.context.scene, cam, Vector(p))); e = [(c[0] + (x - c[0]) * .88, dy - .20, c[1] + (z - c[1]) * .84) for x, z in P]
    json.dump(dict(sign=[f(e[i]) for i in (3, 2, 1, 0)], board=[f((x, dy - .05, z)) for x, z in ((-1.02, 2.55), (.92, 2.55), (.92, 2.15), (-1.02, 2.15))]), open(os.path.join(OUT, "sign-" + kind + ".json"), "w")); return at


def frames(at, name, n=LOOP):
    sc = bpy.context.scene; still = os.path.join(OUT, name + ("-test" if TEST else "") + ".png"); at(0)
    if TEST or not os.path.exists(still.replace(".png", ".jpg")): render_still(still); soften(still, .8)
    if TEST: return
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); a, b = map(int, FR.split("-")) if FR else (0, n - 1); sc.cycles.samples = 72; sc.cycles.adaptive_threshold = .02
    for i in range(a, b + 1):
        f = os.path.join(d, "%03d.jpg" % i)
        if os.path.exists(f): continue
        at(i / n); p = f.replace(".jpg", ".png"); render_still(p); soften(p, .8); os.remove(p)


def one(F): F = os.path.join(OUT, F + ("-test" if TEST else "") + ".png"); render_still(F); return F
def frame(w, h): r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h)


def door_(c):
    frame(700, 1500); bpy.context.scene.render.film_transparent = True; world((.4, .4, .5), .25); door(COL[c], 0, 0); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.split(".")[0] in ("jamb", "head")]; point((-.1, -.42, 2.75), 26, (1, .62, .32), .06); area("dusk", (1.5, -3, 1.2), (0, 0, 1), (2, 2), 24, (.72, .60, 1)); cam = camera((0, -12, 1.03), (0, 0, 1.03), 36 * 12 / 2.10, None); one(NAME)


def inside():
    frame(700, 1500); wl = scanned("in", "white_stucco", 1.2, (1, .80, .58), .9, 1, 1, (.8, .9), .4, .003); fl = scanned("fl", "terracotta_floor_tiles", 1.2, (.9, .7, .5), .8, .9, 1, (.4, .7), .4, .003); world((.3, .2, .1), .2); mesh("back", [(-3, 1.6, 0), (3, 1.6, 0), (3, 1.6, 4), (-3, 1.6, 4)], [(0, 1, 2, 3)], wl, None, False); mesh("fl", [(-3, -1, 0), (3, -1, 0), (3, 1.6, 0), (-3, 1.6, 0)], [(0, 1, 2, 3)], fl, None, False); point((-.1, .5, 2.6), 75, (1, .66, .34), .2); camera((0, -5, 1.05), (0, 0, 1.03), 36 * 5 / 2.10, None); F = one("inside"); soften(F, .6)


def rack():
    frame(1200, 1000); world((.4, .4, .5), .18); wl = scanned("wall", "white_stucco", 1.1, (.94, .56, .45), 1, .9, 1.1, (.8, .95), .8, .004); mesh("wall", [(-2, .03, -2), (2, .03, -2), (2, .03, 2), (-2, .03, 2)], [(0, 1, 2, 3)], wl, None, False); wd = scanned("board", "wood_table_001", .6, (1, .80, .60), 1, 1.25, 1.1, (.35, .55), .3, .0008); br = brass("hook", (.86, .60, .26), .2); W, H = .66, .50; box("board", (W, .022, H), (0, .011, 0), wd, .006); [box("lip", (W + .03, .034, .018), (0, .010, s * (H / 2)), wd, .005) for s in (-1, 1)]; [box("lip", (.018, .034, H + .018), (s * (W / 2 + .006), .010, 0), wd, .005) for s in (-1, 1)]
    for i in range(6):
        x, z = (i % 3 - 1) * .205, .150 - (i // 3) * .235; turned(lathe("plate", rounded([(0, 0), (.017, 0), (.017, .003), (0, .004)], .001), br, 60), (x, 0, z), (0, -1, 0)); tube("hook", [(x, -.002, z), (x, -.018, z - .004), (x, -.026, z - .014), (x, -.034, z - .018), (x, -.042, z - .012), (x, -.046, z + .002)], .0036, br); ball((x, -.046, z + .003), .0055, br, 24)
    lamp("lamp", (-.45, -.75, .75), (0, 0, 0), 60, (1, .76, .50), .05, 80, .9); area("pink", (.9, -.8, .2), (0, 0, 0), (.4, .4), 3.0, (1, .22, .40)); camera((0, -1.7, .0), (0, 0, 0), 36 * 1.7 / .76, None); soften(one("rack"), .4)


def key_(c):
    """a cut brass key on a moulded fob, the way motels wore them"""
    frame(860, 1080); bpy.context.scene.render.film_transparent = True; world((.45, .42, .5), .30); br = brass("key", (.84, .62, .30), .24); m, n, l, b = principled("fob", COL[c], .22); b.inputs["Coat Weight"].default_value = .7; b.inputs["Coat Roughness"].default_value = .08; b.inputs["Subsurface Weight"].default_value = .12; tc = n.new("ShaderNodeTexCoord"); z = noise(n, l, 40, 5, tc.outputs["Object"]); bump_from(n, l, b, z, .10, .0006)
    tube("ring", [(.013 * math.cos(a), -.004 + .003 * math.sin(a), -.013 + .013 * math.sin(a)) for a in np.linspace(0, 6.2832, 50)][:-1], .0011, br, True)
    P = [(0, -.022), (.031, -.062), (.031, -.098), (0, -.150), (-.031, -.098), (-.031, -.062)]; P = [Vector((x, 0, z)) for x, z in P]; bm = [];                              # a long lozenge
    for i, p in enumerate(P):
        a, q = P[i - 1], P[(i + 1) % 6]; u, v = (a - p).normalized(), (q - p).normalized(); r = .008; bm += [((1 - t) ** 2) * (p + u * r) + 2 * t * (1 - t) * p + t * t * (p + v * r) for t in [i / 7 for i in range(8)]]
    k = len(bm); V, F = [], []; cz = Vector((0, 0, -.086))
    for y, s in ((-.0042, .93), (-.0030, .985), (0, 1.0), (.003, .985)): V += [cz + (p - cz) * s + Vector((0, y, 0)) for p in bm]
    for j in range(3): F += [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for i in range(k)]
    F += [tuple(range(k))[::-1]]; mesh("fob", V, F, m, None, True, 50); wh = principled("line", (.92, .84, .66), .5)[0]; tube("line", [cz + (p - cz) * .86 + Vector((0, -.0044, 0)) for p in bm], .00045, wh, True)
    y, t = .0065, math.radians(35); pv = Vector((0, 0, -.024)); R = lambda x, z: pv + Vector((x * math.cos(t) - z * math.sin(t), y, x * math.sin(t) + z * math.cos(t)))      # the key swings out from behind the fob
    tube("bow", [R(.0135 * math.cos(a), -.012 + .0115 * math.sin(a)) for a in np.linspace(0, 6.2832, 49)[:-1]], .0024, br, True); tube("neck", [R(0, -.023), R(0, -.030)], .0042, br); tube("shaft", [R(0, -.028), R(0, -.096)], .0030, br)
    for k_, w_ in ((-.072, .008), (-.079, .011), (-.085, .007), (-.092, .010)): tube("bit", [R(0, k_), R(w_, k_)], .0021, br)
    lamp("lamp", (-.25, -.45, .30), (0, 0, -.07), 3.6, (1, .76, .50), .03, 70, .9); area("pink", (.35, -.25, -.05), (0, 0, -.08), (.12, .25), .7, (1, .30, .45)); area("rim", (-.10, .10, .10), (0, 0, -.07), (.2, .05), .5, (1, .9, .8)); camera((0, -1.4, -.076), (0, 0, -.076), 36 * 1.4 / .165, None); one(NAME)


def inset(P, d):
    """the same outline, d further in all the way round"""
    P = [Vector(p) for p in P]; n = len(P); turn = 1 if sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(n)) > 0 else -1; out = []
    for i, p in enumerate(P):
        a, b = (p - P[i - 1]).normalized(), (P[(i + 1) % n] - p).normalized(); u, v = Vector((-a.y, a.x)) * turn, Vector((-b.y, b.x)) * turn; m = (u + v).normalized(); out.append(p + m * (d / max(.3, m.dot(u))))
    return out


def sign_(kind):
    """arrow: a roadside arrow with a blank enamel board and bulbs round it      tab: the little neon arrow that stays at the top of the page"""
    bpy.context.scene.render.film_transparent = True; world((.32, .30, .46), .5); chrome = principled("chrome", (.8, .8, .8), .14, 1)[0]
    def slab(P, y0, y1, m, r=.02): o = mesh("slab", [(x, y, z) for y in (y0, y1) for x, z in P], [tuple(range(len(P)))] + [tuple(range(2 * len(P) - 1, len(P) - 1, -1))] + [(i, i + len(P), (i + 1) % len(P) + len(P), (i + 1) % len(P)) for i in range(len(P))], m, None, False); b = o.modifiers.new("b", "BEVEL"); b.width = r; b.segments = 4; b.limit_method = "ANGLE"; return o
    def along(P, gap):
        out = []
        for i, p in enumerate(P):
            a, b_ = Vector(p), Vector(P[(i + 1) % len(P)]); n_ = max(1, round((b_ - a).length / gap)); out += [a.lerp(b_, j / n_) for j in range(n_)]
        return out
    if kind == "arrow":
        frame(1100, 1100); board = scanned("enamel", "white_stucco", 2.2, (1.0, .90, .70), .5, .55, 1, (.25, .5), .06, .0008); coral = paint("coral", (.62, .10, .055), .3); teal = paint("teal", (.02, .17, .19), .32)
        A = [(-.98, .80), (.98, .80), (.98, -.28), (.32, -.28), (.32, -.46), (.60, -.46), (0, -1.0), (-.60, -.46), (-.32, -.46), (-.32, -.28), (-.98, -.28)]; slab(A, -.02, .16, coral); slab([(-.875, .695), (.875, .695), (.875, -.175), (-.875, -.175)], -.05, .0, board, .008)
        bulb = glow("bulb", (1, .52, .18), 26)
        for p in along(inset(A, .05), .108): ball((p.x, -.045, p.y), .020, bulb, 20); turned(lathe("cup", rounded([(.017, 0), (.026, 0), (.026, .012), (.017, .012)], .002), chrome, 40), (p.x, -.021, p.y), (0, -1, 0))
        lamp("key", (-1.6, -2.6, 2.2), (0, 0, .1), 1000, (1, .88, .74), .3, 80, .9); area("pink", (2.2, -1.6, -.4), (0, 0, 0), (.6, 1.6), 24, (1, .20, .40)); camera((0, -7, -.10), (0, 0, -.10), 36 * 7 / 2.12, None)
    else:
        frame(900, 300); teal = paint("teal", (.012, .10, .125), .3); A = [(-1.38, .30), (.98, .30), (.98, .43), (1.42, 0), (.98, -.43), (.98, -.30), (-1.38, -.30)]; slab(A, 0, .16, teal, .015); tube("edge", [(p.x, -.010, p.y) for p in inset(A, .012)], .012, chrome, True); tube("neon", [(p.x, -.045, p.y) for p in inset(A, .062)], .013, glow("pink", (1, .10, .24), 9), True); area("spill", (0, -.6, .05), (0, 0, 0), (2.4, .4), 6, (1, .2, .35)); lamp("key", (-1.5, -2.4, 1.8), (0, 0, 0), 40, (1, .85, .7), .3, 80, .9); camera((0, -7, 0), (0, 0, 0), 36 * 7 / 3.02, None)
    one(NAME)


def bell():
    """the bell on the counter"""
    frame(720, 560); bpy.context.scene.render.film_transparent = True; world((.36, .32, .44), .6); br = brass("dome", (.90, .66, .34), .13); dk = principled("base", (.02, .018, .02), .35)[0]
    lathe("dome", rounded([(0, .062), (.004, .062)] + [(.052 * math.sin(a), .020 + .042 * math.cos(a)) for a in np.linspace(.09, 1.5, 24)] + [(.056, .0225), (.056, .0205), (.051, .0205)], .0008), br, 160); lathe("base", rounded([(0, .013), (.046, .013), (.054, .006), (.058, .004), (.058, 0), (0, 0)], .0015), dk, 160); lathe("stem", rounded([(0, .078), (.0035, .078), (.0035, .060), (0, .060)], .0004), br, 60); lathe("cap", rounded([(0, .0835), (.007, .0828), (.0098, .0800), (.0098, .0785), (.0070, .0770), (0, .0770)], .0008), br, 80)
    lamp("key", (-.35, -.45, .55), (0, 0, .03), 9, (1, .80, .58), .05, 70, .9); area("pink", (.30, -.18, .10), (0, 0, .03), (.10, .22), 1.1, (1, .18, .36)); area("strip", (-.22, -.20, .06), (0, 0, .03), (.04, .20), .8, (1, .9, .8)); area("top", (0, .1, .4), (0, 0, .03), (.2, .1), 1.2, (.8, .8, 1)); camera((0, -.62, .165), (0, 0, .040), 36 * .63 / .136, None); one("bell")


def water():
    frame(1080, 1080); world((.02, .03, .06), 1); t = scanned("tiles", "patio_tiles" if os.path.isdir(os.path.join(C.LIBRARY, "textures", "patio_tiles")) else "white_stucco", 1.4, (.10, .62, .68), 1, 1, 1, (.3, .5), .3, .002); mesh("floor", [(-4, -4, -1.2), (4, -4, -1.2), (4, 4, -1.2), (-4, 4, -1.2)], [(0, 1, 2, 3)], t, None, False); n, l = t.node_tree.nodes, t.node_tree.links; b = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord")
    v = n.new("ShaderNodeTexVoronoi"); v.voronoi_dimensions = "4D"; v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 1.7; z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 1.1; ad = n.new("ShaderNodeVectorMath"); ad.operation = "MULTIPLY_ADD"; l.new(tc.outputs["Object"], z.inputs["Vector"]); l.new(z.outputs["Color"], ad.inputs[0]); ad.inputs[1].default_value = (.7,) * 3; mp = n.new("ShaderNodeMapping"); l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], ad.inputs[2]); l.new(ad.outputs[0], v.inputs["Vector"]); r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .0; r.inputs["From Max"].default_value = .085; r.inputs["To Max"].default_value = .24; r.inputs["To Min"].default_value = 1.35; r.interpolation_type = "SMOOTHERSTEP"; l.new(v.outputs["Distance"], r.inputs["Value"]); b.inputs["Emission Color"].default_value = (.05, .50, .60, 1); l.new(r.outputs[0], b.inputs["Emission Strength"])
    w, nn, ll, bb = principled("w", (.9, 1, 1), .01); bb.inputs["Transmission Weight"].default_value = 1; bb.inputs["IOR"].default_value = 1.33; go = ripple(w, 2.2, 1, .35, .10); mesh("top", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 1, 2, 3)], w, None, False); area("pink", (1.2, 2.6, 2.4), (0, 0, 0), (1.6, .10), 60, (1, .10, .28)); camera((0, -.8, 5), (0, .1, 0), 60, None)
    def at(t): go(t); mp.inputs["Location"].default_value[2] = .22 * math.cos(2 * math.pi * t); v.inputs["W"].default_value = .22 * math.sin(2 * math.pi * t)
    frames(at, "water")


if __name__ == "__main__":
    reset(540, 960, 64) if TEST else reset(1080, 1920, 512); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .03 if TEST else .008; sc.cycles.max_bounces = 10; sc.cycles.sample_clamp_indirect = 6; k, _, v = NAME.partition("-")
    if k == "off": at = motel(v, False); F = one(NAME); soften(F, .8)
    elif k == "on": frames(motel(v, True), NAME)
    else: {"door": lambda: door_(v), "inside": inside, "rack": rack, "key": lambda: key_(v), "water": water, "bell": bell, "sign": lambda: sign_(v)}[k]()
