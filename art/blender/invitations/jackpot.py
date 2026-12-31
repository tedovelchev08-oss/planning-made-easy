"""Jackpot: one great slot machine in a room of velvet. The page turns its three reels, and the room changes colour at every stop.
  blender -b --python-use-system-env -P jackpot.py -- <what[,what…]> <out dir> [test] [from-to]
  room-<tall|wide>-<ruby|amber|emerald|sapphire|fuchsia>   the machine face on, its reels blank: the page prints on them
  open-<tall|wide>       the opening: the heart lights, the bulbs run round, we draw back, the reels fly (112 frames)
  sym-<name>             what is on the reels when nothing is written there
  coin-a | coin-b | spin00…11 | pile | lever00…11 | ticket | panel | link      the paper, the velvet, the ground of the shared link
The camera looks straight ahead: where a reel is in the picture is the same at every hour (WINDOWS, printed as fractions)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bold_ideas import *
from bold_ideas import I
import rose
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUT = ARGS[1]; TEST = "test" in ARGS; SPAN = next((tuple(map(int, a.split("-"))) for a in ARGS[2:] if a.replace("-", "").isdigit()), None)
HUE = {"ruby": ((.46, .006, .022), (.62, .010, .045)), "amber": ((.88, .30, .008), (.86, .30, .015)), "emerald": ((.002, .24, .10), (.004, .34, .16)), "sapphire": ((.008, .075, .52), (.015, .13, .74)), "fuchsia": ((.70, .010, .25), (.84, .030, .36))}
SYMS = ("heart", "seven", "cherry", "bell", "gem", "ring", "clover"); ROWS = (5.12, 3.86, 2.60); HW, HH = 1.58, .52; DIST, TALL, MID = 12.0, 8.89, 4.18; PHONE, PMID = 10.1, 4.10   # a phone sees more above and below, so that the lever is in its picture too


def enamel(nm, c, r=.10): m = principled(nm, c, r)[0]; m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1; return m
def gold(nm="gold", r=.17): return brass(nm, (1, .66, .25), r, False)
def plate(nm, w, h, r, y0, y1, m, at=(0, 0), bevel=.02): P = [(at[0] + sx * (w - r) + r * math.cos(t), at[1] + sz * (h - r) + r * math.sin(t)) for sx, sz, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(a, a + 90, 10))]; return prism(nm, P[::-1], y0, y1, m, bevel)
def frame(nm, w, h, r, t, y0, y1, m, at=(0, 0), bevel=.02):
    """a rounded frame with a real hole in it, t wide"""
    out = lambda w, h, r: [(at[0] + sx * (w - r) + r * math.cos(a), at[1] + sz * (h - r) + r * math.sin(a)) for sx, sz, d in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(d, d + 90, 10))]
    A, B = out(w, h, r), out(w - t, h - t, max(.02, r - t)); n = len(A); V = [(x, y0, z) for x, z in A + B] + [(x, y1, z) for x, z in A + B]; F = []
    for i in range(n): j = (i + 1) % n; F += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    o = mesh(nm, V, F, m, None, True, 32); b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 4; b.limit_method = "ANGLE"; b.angle_limit = .8; return o
def arched(w, z0, z1, n=70): return [(w * math.cos(a), z1 + w * math.sin(a)) for a in np.linspace(math.pi, 0, n)] + [(w, z0), (-w, z0)]
def dark(k=.5): grade([(0, (.10, .05, .08)), (1, (.05, .03, .06))], k)


def symbol(n, s=1.0):
    """about 2 high, round the origin, facing the camera"""
    G = gold("sg", .14); red = enamel("sr", (.72, .004, .020), .06)
    if n == "heart": [prism("h", [(x, z + .12) for x, _, z in heart(k, (0, 0, 0), 90)][::-1], y0, y1, m, b) for k, y0, y1, m, b in ((1.0, .05, .30, G, .06), (.84, -.16, .1, red, .15))]
    if n == "seven":
        P = [(-.62, .95), (.68, .95), (.68, .62), (.12, -.10), (-.02, -.95), (-.50, -.95), (-.36, -.18), (.14, .50), (-.32, .50), (-.36, .32), (-.62, .32)]; prism("7", P[::1], -.14, .12, red, .05)
        c = np.array((0, .05)); o = mesh("7g", [(x, y, z) for y in (0, .28) for x, z in P], [tuple(range(11)), tuple(range(21, 10, -1))] + [(i, 11 + i, 11 + (i + 1) % 11, (i + 1) % 11) for i in range(11)], G, None, True, 30); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .20; so.offset = 1; so.use_even_offset = True; b = o.modifiers.new("b", "BEVEL"); b.width = .04; b.segments = 4; b.limit_method = "ANGLE"
    if n == "cherry":
        for x, z in ((-.44, -.48), (.42, -.58)): o = ball((x, 0, z), .43, red, 64); tube("st", [(x, -.05, z + .36), (x * .75, -.02, z + .8), (.12, 0, .78)], .035, principled("stem", (.10, .26, .03), .4)[0])
        gr = enamel("lf", (.02, .34, .05), .2)
        for a, L in ((.35, .95), (2.75, .62)): d = Vector((math.cos(a), 0, math.sin(a))); u = Vector((-d.z, 0, d.x)); n_ = 16; V = [tuple(Vector((.12, 0, .78)) + d * L * t + u * w * L * .30 * math.sin(math.pi * t) ** .8 + Vector((0, -.10 * math.sin(math.pi * t) + .07 * abs(w), 0))) for t in np.linspace(0, 1, n_) for w in (-1, -.5, 0, .5, 1)]; mesh("lf", V, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n_ - 1) for j in range(4)], gr, None, True)
    if n == "bell": lathe("bell", rounded([(0, .82), (.18, .80), (.42, .56), (.50, .12), (.62, -.30), (.88, -.58), (.86, -.68), (.40, -.60), (0, -.55)], .05), G, 120); ball((0, -.02, -.70), .19, red, 40); ball((0, 0, .90), .13, G, 32); tube("r", [(.565 * math.cos(a), .565 * math.sin(a), -.12) for a in np.linspace(0, 6.283, 80)[:-1]], .035, G, True)
    if n == "gem":
        bl = enamel("gem", (.01, .22, .85), .03); bl.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .55; R = [(0, .56, 0), (.62, .56, 0), (.98, .22, .5), (.55, -.30, 0), (0, -.92, 0)]; k = 10; V = [(0, 0, .56)] + [(r * math.cos((i + o) * 6.2832 / k), r * math.sin((i + o) * 6.2832 / k) * .8, z) for r, z, o in R[1:4] for i in range(k)] + [(0, 0, -.92)]; F = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]
        F += [t for i in range(k) for t in ((1 + i, 1 + k + i, 1 + (i + 1) % k), (1 + (i + 1) % k, 1 + k + i, 1 + k + (i + 1) % k))] + [t for i in range(k) for t in ((1 + k + i, 1 + 2 * k + (i + 1) % k, 1 + k + (i + 1) % k), (1 + k + i, 1 + 2 * k + i, 1 + 2 * k + (i + 1) % k))] + [(1 + 2 * k + i, 1 + 3 * k, 1 + 2 * k + (i + 1) % k) for i in range(k)]; o = mesh("gem", V, F, bl, None, False); o.rotation_euler = (.30, 0, .2)
    if n == "ring":
        for x, r, t in ((-.36, .60, .35), (.36, .60, -.35)): o = tube("ring", [(r * math.cos(a), 0, r * math.sin(a)) for a in np.linspace(0, 6.283, 120)[:-1]], .105, G, True); o.location = (x, 0, -.08); o.rotation_euler = (0, 0, t)
        o = lathe("st", [(0, .26), (.17, .26), (.27, .10), (0, -.28)], principled("dia", (.80, .92, 1), .02, .6)[0], 8); o.location = (.36, 0, .74)
    if n == "clover":
        gr = enamel("cl", (.01, .36, .08), .10)
        for a in (0, 90, 180, 270): t = math.radians(a + 45); P = [(x, z + .50) for x, _, z in heart(.50, (0, 0, 0), 60)]; P = [(x * math.cos(t) - z * math.sin(t), x * math.sin(t) + z * math.cos(t) + .12) for x, z in P]; prism("lf", P[::-1], -.12, .10, gr, .07)
        tube("st", [(0, 0, 0), (.10, .02, -.5), (.34, 0, -.95)], .07, gr); ball((0, -.10, .12), .10, G, 24)


def coin_face(side):
    """a great gold coin face on: a heart on one side, a smooth field for a name on the other"""
    G = gold("c", .20); lathe("coin", rounded([(0, .100), (.30, .094), (.55, .078), (.80, .05), (.86, .11), (1.0, .11), (1.0, -.05), (0, -.05)], .02), G, 160).rotation_euler = (math.pi / 2, 0, 0); [ball((.93 * math.cos(a), -.115, .93 * math.sin(a)), .022, G, 12) for a in np.linspace(0, 6.283, 73)[:-1]]
    if side == "a": prism("h", [(x, z + .05) for x, _, z in heart(.50, (0, 0, 0), 90)][::-1], -.20, 0, G, .09); [prism("s", [(.70 * math.cos(a) + .035 * math.cos(a + b * 1.2566 + 1.57) * (1 if b % 1 == 0 else .42), .70 * math.sin(a) + .035 * math.sin(a + b * 1.2566 + 1.57) * (1 if b % 1 == 0 else .42)) for b in np.arange(0, 5, .5)][::-1], -.075, 0, G, .004) for a in np.linspace(0, 6.283, 13)[:-1]]
    else: tube("in", [(.70 * math.cos(a), -.052, .70 * math.sin(a)) for a in np.linspace(0, 6.283, 120)[:-1]], .012, G, True)


def lights(k=1.0):
    area("key", (-4.6, -6.5, 9.5), (0, 0, 4.4), (3.2, 3.2), 980 * k, (1, .90, .78)); area("fill", (5.6, -7, 5), (0, 0, 4), (2.4, 5), 420 * k, (1, .86, .80)); area("low", (0, -5, -.6), (0, 0, 2), (4, .6), 120 * k, (1, .60, .30))
    area("wash", (0, 1.0, 11.5), (0, 5.2, 4), (16, 1.6), 760 * k, (1, .90, .80)); area("foot", (0, 1.6, -.8), (0, 5.2, 4), (16, .8), 900 * k, (1, .74, .56))
def stack(c): S = Image.new("RGB", (c[0].width, c[0].height * len(c))); [S.paste(x, (0, i * x.height)) for i, x in enumerate(c)]; return S
def machine(hue, turn=None, tex=None, wide=True):
    """returns the groups of bulbs in the order they light, and the neon"""
    case, cloth = HUE[hue]; E = enamel("case", case); G = gold(); D = principled("dk", (.02, .008, .01), .5)[0]; q = np.random.default_rng(5)
    prism("rim", arched(2.06, -.6, 6.1), .30, 2.0, G, .06); prism("case", arched(1.95, -.6, 6.1), .06, 1.6, E, .07)
    # the three reels in their window
    top, bot = ROWS[0] + HH, ROWS[2] - HH; plate("in", HW + .02, (top - bot) / 2 + .02, .04, .90, 1.0, D, (0, (top + bot) / 2), .004)
    frame("frame", HW + .20, (top - bot) / 2 + .20, .12, .20, -.05, .20, G, (0, (top + bot) / 2), .03)
    for z in ((ROWS[0] + ROWS[1]) / 2, (ROWS[1] + ROWS[2]) / 2): box("bar", (2 * HW + .1, .22, ROWS[0] - ROWS[1] - 2 * HH), (0, .04, z), G, .03)
    drums = []
    for i, z in enumerate(ROWS):
        n = 48; A = np.linspace(.26, -.26, n); V = [(x, 2.18 - 2.2 * math.cos(a), z + 2.2 * math.sin(a)) for a in A for x in (-HW - .02, HW + .02)]; F = [(2 * k + 1, 2 * k, 2 * k + 2, 2 * k + 3) for k in range(n - 1)]
        if tex:
            pm, nd, l, b = principled("R%d" % i, (1, 1, 1), .42); tx = nd.new("ShaderNodeTexImage"); tx.image = picture("R%d" % i, stack(tex[i:] + tex[:i])); l.new(tx.outputs["Color"], b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value = .25; v = [.5 / len(tex) + a * 2.2 / 1.06 / len(tex) for a in A]
            drums.append(mesh("drum", V, F, pm, [(u, v[q // 2]) for f in F for q in f for u in (q % 2,)], True))
        else: pm = principled("ivory", (.90, .84, .72), .42)[0]; pm.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .25; mesh("drum", V, F, pm, None, True)
        area("in", (0, -.02, z + HH - .03), (0, .1, z), (2.9, .05), 9, (1, .88, .70))
    # rays, heart, trims
    c = (0, 6.55); [tube("ray", [(c[0] + r0 * math.cos(a), .03, c[1] + r0 * math.sin(a)), (c[0] + r1 * math.cos(a), .03, c[1] + r1 * math.sin(a))], .024, G) for i, a in enumerate(np.linspace(.0, math.pi, 25)) for r0, r1 in ((.82, 1.30 if i % 2 else 1.42),)]
    N = glow("neon", (1, .05, .16), 16); [tube("neon", [(x, y, z + .12) for x, y, z in heart(s, (0, -.10, 6.72))], r, N, True) for s, r in ((.62, .036), (.47, .024))]
    for x in (-1, 1): [tube("flute", [(x * (1.83 - .0), .0, .3), (x * 1.83, .0, 1.70)], .02, G)]
    plate("panel", 1.62, .36, .10, -.02, .1, G, (0, 1.42), .02); plate("panel2", 1.55, .29, .07, -.05, .06, E, (0, 1.42), .02); [prism("d", [(x - .10, 1.42), (x, 1.56), (x + .10, 1.42), (x, 1.28)], -.09, .0, G, .02) for x in (-1.2, -.8, .8, 1.2)]; plate("slot", .30, .055, .05, -.075, 0, G, (0, 1.42), .02); plate("slot2", .22, .014, .01, -.085, 0, D, (0, 1.42), .002)
    # the tray, and what has already been won
    n = 60; V = []; prof = [(0, .10), (.7, .12), (1.0, .34), (1.05, .62), (.98, .62), (.92, .36), (.6, .24), (0, .22)]
    for a in np.linspace(math.pi, 2 * math.pi, n): V += [(1.75 * r * math.cos(a), .05 + .95 * r * math.sin(a), z + .06) for r, z in prof]
    m = len(prof); mesh("tray", V, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], G, None, True, 40); me = I.coin((1, .68, .26)); S = 9.5
    for _ in range(420): a = q.uniform(math.pi, 2 * math.pi); r = q.random() ** .5 * .95; again(me, (1.62 * r * math.cos(a), .05 + .86 * r * math.sin(a), .42 + .55 * (1 - r) * q.random() ** .5 + q.uniform(0, .10)), tuple(q.normal(0, .5, 2)) + (q.uniform(0, 6),), S)
    # bulbs, from the foot of the arch round to the other foot
    R = 1.80; P = [(-R, z) for z in np.arange(2.05, 6.1, .235)] + [(R * math.cos(a), 6.1 + R * math.sin(a)) for a in np.linspace(math.pi, 0, 25)] + [(R, z) for z in np.arange(2.05, 6.1, .235)[::-1]]; g = [glow("bulb%d" % k, (1, .70, .36), 15) for k in range(12)]
    [ball((x, -.02, z), .052, g[min(11, int(12 * abs(2 * i / (len(P) - 1) - 1)))], 16) for i, (x, z) in enumerate(P)]; print("BULBS", json.dumps([[round(x, 3), round(z, 3)] for x, z in P]))
    # velvet, columns, floor
    cl = principled("velvet", cloth, .85)[0]; b = cl.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .8; b.inputs["Sheen Tint"].default_value = (*[min(1, .3 + v) for v in cloth], 1); nx, nz = 1400, 30; X = np.linspace(-12, 12, nx); f = np.zeros(nx)
    for k, w in ((1.0, .30), (2.3, .10), (.43, .16)): f += w * np.sin(X * 6.6 * k + 1.3 * np.sin(X * .9 * k))
    V = [(x, 4.2 + a * (1.15 - .25 * t) + .5 * t * 0, -1.5 + 13 * t) for t in np.linspace(0, 1, nz) for x, a in zip(X, f)]; mesh("curtain", V, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)], cl, None, True)
    for x in (-6.3, -3.9, 3.9, 6.3): lathe("col", rounded([(0, -1), (.50, -1), (.50, .30), (.36, .46), (.30, .62), (.27, 6.6), (.38, 6.85), (.50, 7.0), (.50, 7.25), (0, 7.25)], .05), G, 60).location = (x, 2.4, 0); [tube("fl", [(x + .285 * math.cos(a), 2.4 + .285 * math.sin(a), .7), (x + .27 * math.cos(a), 2.4 + .27 * math.sin(a), 6.5)], .03, G) for a in np.linspace(math.pi, 2 * math.pi, 9)]; ball((x, 2.4, 7.72), .46, glow("globe", (1, .78, .52), 3.4), 48)
    # the lever: out at the side on a wide screen; on a phone folded in before the edge of the case, whole
    H = Vector((2.06, .9 if wide else .3, 3.4)); hub = lathe("hub", rounded([(0, 0), (.30, 0), (.30, .16), (.16, .26), (0, .26)], .04), G, 60); hub.matrix_world = mathutils.Matrix.Translation(H) @ mathutils.Matrix.Rotation(math.pi / 2, 4, "Y") @ mathutils.Matrix.Diagonal((1, 1, 1 if wide else .5, 1)); arm = ((.12, 0, 0), (.13, -.1, .7), (.10, -.2, 1.7), (.10, -.22, 1.86)) if wide else ((.08, 0, 0), (.06, -.45, .7), (-.04, -.6, 1.7), (-.04, -.62, 1.86))
    tube("arm", [tuple(H + Vector(v)) for v in arm[:3]], .065, G); ball(tuple(H + Vector(arm[3])), .21 if wide else .19, enamel("knob", (.75, .004, .02), .05), 64)
    fl = enamel("floor", tuple(v * .35 for v in cloth), .08); mesh("fl", [(-30, -6, -.62), (30, -6, -.62), (30, 6, -.62), (-30, 6, -.62)], [(0, 1, 2, 3)], fl, None, False)
    return g, N, drums


def setup(w, h, spp, clear=False): reset(*((w // 2, h // 2, 24) if TEST else (w, h, spp))); sc = bpy.context.scene; sc.render.film_transparent = clear; sc.cycles.adaptive_threshold = .04; sc.cycles.max_bounces = 6; sc.cycles.use_light_tree = False; sc.render.use_persistent_data = not clear; return sc
def level(wide, at=None, focus=None): z = MID if wide else PMID; cam = camera((0, -DIST, z), (0, 0, z), 36 * DIST / (TALL * 16 / 9 if wide else PHONE)); cam.data.clip_end = 200; return cam
def ortho(w, at=(0, 0, 0), up=0, aim=(0, 0, 0)): cam = camera((at[0], -20, at[2] + up), aim, 50); cam.data.type = "ORTHO"; R = bpy.context.scene.render; cam.data.ortho_scale = w * max(1, R.resolution_y / R.resolution_x); cam.data.clip_end = 100; return cam
def studio(k=1.0): grade([(0, (.95, .80, .62)), (.45, (.30, .21, .15)), (.62, (.55, .42, .32)), (1, (1, .92, .82))], .42); area("key", (-3, -5, 4.5), (0, 0, 0), (2, 2), 420 * k, (1, .95, .88)); area("side", (4, -4, 1), (0, 0, 0), (1, 4), 220 * k, (.92, .94, 1)); area("rim", (0, 3, 4), (0, 0, 0), (4, 1), 300 * k, (1, .9, .8)); area("front", (0, -8, -1.5), (0, 0, 0), (4, .5), 70 * k, (1, .9, .8))
def jpg(name):
    render_still(name + ".png"); im = Image.open(name + ".png")
    for f in I.AFTER: im = f(im)
    im.convert("RGB").save(name + ".jpg", quality=94); os.remove(name + ".png")
def cells():
    """the reels' own print for the film: three signs to a row"""
    T = [("heart", "seven", "bell"), ("gem", "cherry", "clover"), ("seven", "seven", "seven"), ("ring", "heart", "ring"), ("cherry", "bell", "gem"), ("clover", "seven", "heart")]; out = []
    for a in T:
        im = Image.new("RGB", (1680, 560), (244, 232, 206))
        for i, n in enumerate(a): s = Image.open(os.path.join(OUT, "sym-%s.png" % n)).convert("RGBA").resize((430, 430), Image.LANCZOS); im.paste(s, (280 + i * 560 - 215, 65), s)
        out.append(im)
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); end = "-test" if TEST else ""
    for n in ARGS[0].split(","):
        f = os.path.join(OUT, n + end); P = n.split("-"); wide = "wide" in P
        if not TEST and P[0] != "open" and any(os.path.exists(f + e) for e in (".png", ".jpg")): continue
        if P[0] == "sym": setup(480, 480, 140, True); studio(.8); symbol(P[1]); ortho(2.65 if P[1] == "cherry" else 2.35, (0, 0, .5), 0, (0, 0, .16 if P[1] == "cherry" else 0)); render_still(f + ".png")
        if P[0] == "room":
            setup(*((1920, 1080) if wide else (1080, 1920)), 130); dark(); machine(P[2], wide=wide); lights(); level(wide); I.AFTER.clear(); halo(.5, .16 if not wide else .16, .10, (1, .16, .24), .22); rich(1.10, 1.08); jpg(f); A_, mid = (TALL, MID) if wide else (PHONE, PMID); W = A_ * (16 / 9 if wide else 9 / 16); print("WINDOWS", json.dumps([[round(.5 - HW / W, 4), round(.5 - (z + HH - mid) / A_, 4), round(.5 + HW / W, 4), round(.5 - (z - HH - mid) / A_, 4)] for z in ROWS]))
        if P[0] == "open":
            setup(*((1280, 720) if wide else (720, 1280)), 28); C_ = cells(); dark()
            g, N, drums = machine("ruby", None, C_, wide); lights(); L = [(l, l.data.energy) for l in bpy.data.objects if l.type == "LIGHT"]; cam = level(wide); end_ = cam.location.copy(); I.AFTER.clear(); rich(1.10, 1.08); base = [np.array([d.uv[:] for d in o.data.uv_layers.active.data]) for o in drums]; em = lambda m, v: setattr(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", v)
            for k in range(*(SPAN or (0, 112))):
                h = f + "-%03d" % k
                if TEST and not SPAN and k % 16 and k != 111 or not TEST and os.path.exists(h + ".jpg"): continue
                t = k / 25; on = lambda a, d=.25: rose.ease((t - a) / d); fl = 0 if t < .12 else (1 if t < .20 else .15 if t < .34 else 1 if t < .42 else .3 if t < .5 else 1); em(N, 16 * fl + .15); [em(m, 15 * on(1.0 + (11 - i) * .085, .10) + .05) for i, m in enumerate(g)]; up = .05 + .95 * rose.ease((t - .9) / 1.5)
                for l, e in L: l.data.energy = e * up
                u = rose.ease((t - .55) / 3.0); p0 = Vector((-.55, -3.1, 6.35)); cam.location = p0.lerp(end_, u) + Vector((-.5 * math.sin(math.pi * u), 0, 0)); a = Vector((0, 0, 6.72)).lerp(Vector((0, 0, end_.z)), u); cam.rotation_euler = (a - cam.location).to_track_quat("-Z", "Y").to_euler()
                for i, (o, b) in enumerate(zip(drums, base)): v = b.copy(); v[:, 1] += (max(0, t - 1.25 - i * .12) ** 1.35) * .62; o.data.uv_layers.active.data.foreach_set("uv", v.astype(np.float32).ravel()); o.data.update()
                jpg(h); print("FRAME", k, flush=True)
        if P[0] in ("coin",): setup(520, 520, 160, True); studio(.9); coin_face(P[1]); ortho(2.12); render_still(f + ".png")
        if n[:4] == "spin": setup(200, 200, 100, True); studio(.9); me = I.coin((1, .68, .26)); a = int(n[4:]) * math.pi / 12; again(me, (0, 0, 0), (math.pi / 2, 0, a), 60).rotation_euler = mathutils.Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4().to_euler() if a == 0 else (mathutils.Matrix.Rotation(a, 4, "Z") @ mathutils.Matrix.Rotation(math.pi / 2, 4, "X")).to_euler(); ortho(2.1); render_still(f + ".png")
        if n == "pile":
            setup(1500, 620, 140, True); studio(1.4); me = I.coin((1, .68, .26)); q = np.random.default_rng(3)
            for _ in range(1500): x = q.uniform(-4.2, 4.2); hh = .5 + .55 * math.cos(x * .9) ** 2 + .25 * math.sin(x * 2.1 + 1); y = q.uniform(-1.2, 1.2); again(me, (x, y, -1.5 + hh * q.random() ** .7 * (1 - .35 * abs(y))), tuple(q.normal(0, .55, 2)) + (q.uniform(0, 6),), 15)
            ortho(7.6, (0, 0, 0), 5, (0, 0, -.55)); render_still(f + ".png")
        if n[:5] == "lever":
            setup(420, 900, 110, True); studio(1.0); a = -1.40 * rose.ease(int(n[5:]) / 11); G = gold(); lathe("hub", rounded([(0, 0), (.62, 0), (.62, .14), (.44, .24), (.40, .40), (0, .46)], .05), G, 90).rotation_euler = (math.pi / 2, 0, 0); lathe("hub2", rounded([(0, .40), (.20, .40), (.20, .58), (0, .60)], .04), enamel("r", (.7, .004, .02), .08), 60).rotation_euler = (math.pi / 2, 0, 0)
            R_ = mathutils.Matrix.Rotation(-a, 4, "X"); tip = R_ @ Vector((0, -.35, 2.5)); mid = R_ @ Vector((0, -.42, 1.2)); tube("arm", [(0, -.35, 0), tuple(mid), tuple(tip)], .105, G); ball(tuple(R_ @ Vector((0, -.35, 2.78))), .42, enamel("k", (.75, .004, .02), .05), 80); lathe("col", rounded([(0, 0), (.17, 0), (.17, .12), (0, .12)], .03), G, 40).matrix_world = mathutils.Matrix.Translation(tuple(tip)) @ R_ @ mathutils.Matrix.Translation((0, 0, -.12)); ortho(2.1, (0, 0, 1.05), 2.0, (0, 0, 1.05)); render_still(f + ".png")
        if n == "ticket":
            setup(1000, 1300, 130, True); studio(1.1); W, H = 1.92, 2.5; tooth = lambda s: [(x, s * (H - .05 * (k % 2))) for k, x in enumerate(np.linspace(-W, W, 61))]; P_ = tooth(1) + tooth(-1)[::-1]; pp = scanned("paper", "Paper003", .9, (1.0, .93, .80), .7, 1.10, 1, (.8, .95), .5, .003); prism("t", P_, 0, .02, pp, .002); G = gold("foil", .25)
            for d, w in ((.16, .022), (.235, .008)): p = [(-W + d, -H + d + .05), (W - d, -H + d + .05), (W - d, H - d - .05), (-W + d, H - d - .05)]; [box("ln", ((abs(b[0] - a[0]) + w * 2 if a[1] == b[1] else 2 * w), .01, (abs(b[1] - a[1]) + 2 * w if a[0] == b[0] else 2 * w)), ((a[0] + b[0]) / 2, -.004, (a[1] + b[1]) / 2), G, .003) for a, b in zip(p, p[1:] + p[:1])]
            prism("ht", [(x, z + H - .62) for x, _, z in heart(.17, (0, 0, 0), 60)][::-1], -.012, .01, enamel("red", (.66, .005, .02), .2), .006); [box("l", (1.0, .01, .014), (s * .86, -.004, H - .62), G, .002) for s in (-1, 1)]; ortho(3.95); render_still(f + ".png")
        if n == "panel":
            setup(1000, 1300, 130, True); studio(1.0); W, H = 1.92, 2.5; G = gold(); frame("f", W, H, .22, .20, -.10, .10, G, (0, 0), .05)
            vv = scanned("velvet", "velour_velvet", .8, (.55, .008, .035), 1.1, 1.0, 1, (.8, .92), .5, .004); plate("v", W - .1, H - .1, .1, .04, .08, vv, (0, 0), .002); bl = glow("b", (1, .72, .38), 10); [ball((x, -.13, s * (H - .10)), .042, bl, 20) for x in np.linspace(-W + .26, W - .26, 16) for s in (-1, 1)]; ortho(3.95); render_still(f + ".png")
        if n == "link":                                         # the shared link: one window, close to, for the names
            setup(1200, 630, 130); grade([(0, (.10, .05, .08)), (1, (.05, .03, .06))], .5); box("case", (9, .2, 5), (0, .62, 0), enamel("case", HUE["ruby"][0]), .01); frame("f", 2.52, 1.20, .16, .17, -.10, .25, gold(), (0, 0), .04); iv = principled("ivory", (.90, .84, .72), .42)[0]; A = np.linspace(.40, -.40, 40); mesh("d", [(x, 2.95 - 2.9 * math.cos(a), 2.9 * math.sin(a)) for a in A for x in (-2.4, 2.4)], [(2 * k + 1, 2 * k, 2 * k + 2, 2 * k + 3) for k in range(39)], iv, None, True)
            bm = glow("b", (1, .70, .36), 15); [ball(q_, .058, bm, 20) for q_ in [(x, .50, s * 1.36) for x in np.linspace(-2.7, 2.7, 23) for s in (-1, 1)] + [(s * 2.7, .50, z) for z in np.linspace(-1.12, 1.12, 10) for s in (-1, 1)]]; area("key", (-3, -5, 5), (0, 0, 0), (3, 2), 420, (1, .92, .82)); area("fill", (1.5, -7, -4), (0, 0, 0), (4, 2), 160, (1, .88, .80)); area("in", (0, -.05, 1.0), (0, .1, 0), (4.4, .06), 14, (1, .88, .70)); ortho(5.66); I.AFTER.clear(); halo(.5, .5, .3, (1, .2, .2), .06); rich(1.08, 1.06); jpg(f)
        print("DONE", n, flush=True)
