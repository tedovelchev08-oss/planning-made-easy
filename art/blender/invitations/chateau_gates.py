"""Three gates to choose from for the château's opening film, all by day, the same castle standing behind each.
  blender -b --python-use-system-env -P chateau_gates.py -- royal|roses|sun <out dir, next to renders/gates> [test] [open<degrees>]
royal: golden gates on the drive; roses: a round gate in a wall of climbing roses; sun: gates of rays standing in the lake, whose reflection makes the sun whole"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bold_ideas as B
from chateau_parts import *
from chateau_parts import I, _P
from chateau_rich import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME, OUT = ARGS[:2]; TEST = "test" in ARGS; OPEN = next((float(a[4:]) for a in ARGS if a.startswith("open")), None)
LACE = r"C:\Users\tedov\Desktop\Work\renders\chateau"
MORNING = [(0, (1.0, .72, .50)), (.12, (1.0, .74, .66)), (.26, (.80, .72, .92)), (.44, (.30, .58, 1.0)), (.85, (.05, .24, .78))]
GOLDEN = [(0, (1.0, .66, .26)), (.12, (1.0, .70, .36)), (.24, (1.0, .70, .54)), (.36, (.74, .74, .92)), (.52, (.22, .56, 1.0)), (.85, (.04, .24, .76))]
CLOUDS = ((-190, 700, 95, 330, 0, "a"), (210, 760, 130, 340, 1, "a"), (0, 900, 60, 760, 1, "d"))
F0 = far(0); ring = lambda x, z, r, t, m, y=0, n=64: tube("ring", [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in RING(n)], t, m, True)
def line(x0, z0, x1, z1, r, m): return tube("bar", [(x0, 0, z0), (x1, 0, z1)], r, m)
LEAVES = []  # the two golden leaves and which way each turns, for the film (chateau_opening.py)
def paving(y0, y1, q, M):
    """pale slabs down the middle of the drive"""
    m = M.marble.copy(); m.name = "flags"; b = m.node_tree.nodes["Principled BSDF"]   # matt and flat, or every slab mirrors a small castle upside down
    for n_, v in (("Roughness", .85), ("Specular IOR Level", .12), ("Coat Weight", 0)): [m.node_tree.links.remove(l) for l in list(b.inputs[n_].links)]; b.inputs[n_].default_value = v
    b.inputs["Emission Color"].default_value = (1, .82, .60, 1); b.inputs["Emission Strength"].default_value = .13
    L = [box("flag", (w_ - .016, .824, .08), (x, y, .025 + q.uniform(-.002, .002)), m, .010) for j, y in enumerate(np.arange(y0, y1, .84)) for x, w_ in (((-1.14, 1.14), (0, 1.14), (1.14, 1.14)) if j % 2 else ((-.57, 1.14), (.57, 1.14), (-1.425, .57), (1.425, .57)))]
    for o in L: o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
def spear(x, z, m, s=1.0): o = lathe("spear", [(0, -.02), (.030, -.02), (.016, .02), (.030, .05), (.046, .10), (.030, .17), (.010, .27), (0, .30)], m, 14); o.location = (x, 0, z); o.scale = (s, s * .6, s); return o
def volute(x, z, r, s, m, t=.022, up=1): return taper("v", [(x + s * p[0], 0, z + up * p[2]) for p in spiral((0, 0), r, r * .14, -math.pi / 2, math.pi * 2.7)], np.linspace(t, t * .45, 44), m)
def hung(L, x, y, z, deg, s): """a leaf drawn from its hinge (x = 0) towards the middle; s: which side""" ; me = joined(L); return again(me, (x, y, z), (0, 0, math.radians(deg) * (1 if s < 0 else -1)), 1) if s < 0 else again(me, (x, y, z), (0, 0, -math.radians(deg)), (-1, 1, 1))


def castle(M, Y, water_=True, hw=4.2, y0=6, leap=1.0):
    """what the gates open on: the long water with its fountains, yews, lawns, the white front"""
    q = np.random.default_rng(28); facade(Y, M, principled("pane", (.05, .11, .20), .06)[0]); lw = scanned("lawn", "coast_sand_01", 2, (.20, .46, .09), .9, 1, 1.0, (.9, 1), 1.0, .03); y1 = Y - 12; X, P, D = [], [], []
    if water_:
        water("lake", (.004, .15, .22), .02, 2.2, 1, .20, .03, -40, -300, -301, 1); mesh("w", [(-hw, y0, .16), (hw, y0, .16), (hw, y1, .16), (-hw, y1, .16)], [(0, 1, 2, 3)], bpy.data.materials["lake"], None, False); box("rim", (2 * hw + 1.2, .6, .5), (0, y0 - .3, .2), M.marble, .08)
        for s in (-1, 1): box("rim", (.6, y1 - y0 + 1.2, .5), (s * (hw + .3), (y0 + y1) / 2, .2), M.marble, .08); box("lawn", (11, y1 - y0, .10), (s * 11.4, (y0 + y1) / 2, .03), lw, .05)
        b = basin(M); [(again(b, (x, y, .1), (0, 0, 0), k), plume(x, y, .1 + .9 * k, 3.2 * k, 1500, q, X, k)) for s in (-1, 1) for x, y, k in ((s * 2.6, y0 + 7, 1), (s * 2.6, y0 + 17, 1.25), (s * 2.4, y0 + 29, 1.5))]
    for x, h in ((0, 13 * leap), (-1.7, 8 * leap), (1.7, 8 * leap)): plume(x, y1 - 4, .2, h, 2800, q, X, 2.5 if not x else 1.9)
    drop = principled("spray", (.94, .97, 1), .2)[0]; bs = drop.node_tree.nodes["Principled BSDF"]; bs.inputs["Emission Color"].default_value = (.88, .94, 1, 1); bs.inputs["Emission Strength"].default_value = .55; drops(X, drop)
    for s in (-1, 1):
        for y in np.arange(y0 + 3, y1, 5.0):
            x = s * (hw + 4.6); lathe("core", [(.85, .3), (.05, 4.4)], M.shade, 16).location = (x, y, 0)
            for _ in range(2400): t = q.uniform(0, 1); r = 1.0 * (1 - t) + .05; a = q.uniform(0, 6.283); P.append((x + r * math.cos(a), y + r * math.sin(a), .4 + 4.2 * t)); D.append((math.cos(a), math.sin(a), .5))
        for _ in range(50): o = ball((s * q.uniform(32, 74), q.uniform(Y - 2, Y + 40), q.uniform(5, 9)), q.uniform(5, 8), lw, 24); o.scale.z = 1.25
    leaves("green", P, D, .17, leaf_mat("yew", (.02, .12, .03), (.12, .32, .07))); return q


def pier(M, R, q, x, y, w, h, roses_=True):
    """a square post of pale stone: plinth, sunk panels with gilding, a cornice, an urn of roses on top"""
    st = scanned("ashlar2", "Travertine009", 2.2, (1.0, .93, .82), .4, 1.1, .6, (.5, .8), .35, .004); box("post", (w, w, h), (x, y, h / 2), st, .02); box("plinth", (w + .24, w + .24, .55), (x, y, .27), M.white, .03); box("plinth", (w + .12, w + .12, .12), (x, y, .60), M.white, .03)
    f = lambda a, b, d: V3((x + a, y - w / 2 - d, b)); panel(f, -w / 2 + .14, w / 2 - .14, .95, h - .75, M); R.arabesque(f, 0, 1.10, 1.10 + (w - .50) * 3.0, w - .50); fix(_P["S"]["rose"], f, 0, h - .42, .36, .02)
    for i, (o, z, t) in enumerate(((.10, h - .10, .10), (.24, h + .0, .12), (.40, h + .11, .12), (.30, h + .21, .09))): box("cap", (w + o, w + o, t), (x, y, z), M.white, .02)
    box("bead", (w + .27, w + .27, .035), (x, y, h + .055), M.gold, .01); z = h + .25; lathe("urn", rounded([(0, 0), (.26, 0), (.26, .07), (.12, .14), (.09, .26), (.18, .34), (.40, .60), (.44, .84), (.50, .90), (.50, .95), (0, .92)], .015), M.marble, 64).location = (x, y, z); lathe("band", [(.415, .70), (.45, .72), (.45, .76), (.43, .78)], M.gold, 64).location = (x, y, z); roses_ and flowers(M, q, [(x, y, z + 1.10, .50), (x, y - .05, z + 1.42, .34)])


def railing(M, x0, x1, y, h, base, m):
    box("base", (abs(x1 - x0), .5, base), ((x0 + x1) / 2, y, base / 2), M.marble, .03); n = int(abs(x1 - x0) / .17); L = [line(x, base, x, h, .016, m) for x in np.linspace(x0, x1, n)] + [spear(x, h, m, .9) for x in np.linspace(x0, x1, n)] + [line(x0, z, x1, z, .026, m) for z in (base + .12, h - .28, h - .06)] + [ring((a + b) / 2, h - .17, .075, .010, m, 0, 24) for a, b in zip(np.linspace(x0, x1, n), np.linspace(x0, x1, n)[1:])]; again(joined(L), (0, y, 0))


# ---------------------------------------------------------------- A
def royal_leaf(M, R, w, h0, h1):
    """bars ending in spears under a sweeping top, a gilded panel below, a great wreath of scrolls in the middle"""
    g = M.gold; top = lambda x: h0 + (h1 - h0) * (.5 - .5 * math.cos(math.pi * min(1, x / w))); X = np.linspace(.045, w - .03, 15); L = [box("stile", (.10, .09, h0 + .1), (.05, 0, h0 / 2), g, .015), box("stile", (.07, .08, h1 + .05), (w - .035, 0, h1 / 2), g, .015)]
    L += [box("rail", (w, .08, .09), (w / 2, 0, z), g, .015) for z in (.10, 1.22, 1.58)] + [tube("top", [(x, 0, top(x) + d) for x in np.linspace(0, w, 40)], r, g) for d, r in ((0, .040), (-.34, .026))]
    for i, x in enumerate(X[1:-1]): L += [line(x, 1.6, x, top(x) + .12, .019, g), spear(x, top(x) + .10, g, 1.25 if i % 2 else 1.0)] + ([line(x, .12, x, 1.2, .014, g)] if i % 2 == 0 else [])
    xs = np.linspace(.10, w - .07, 10); L += [ring((a + b) / 2, 1.40, .105, .014, g, 0, 32) for a, b in zip(xs, xs[1:])] + [ring((a + b) / 2, top((a + b) / 2) - .17, .10, .012, g, 0, 32) for a, b in zip(xs, xs[1:])]
    c, z = w / 2, 3.05; L += [ring(c, z, .62, .034, g), ring(c, z, .50, .016, g), fix(_P["S"]["rose"], F0, c, z, 1.0, .03)]
    for s in (-1, 1): L += [volute(c + s * .42, z + u * 1.02, .27, s, g, .026, u) for u in (-1, 1)] + [volute(c + s * .50, .66, .30, s, g, .026), acanthus((c + s * .10, .42), math.pi / 2 - s * .7, .46, g)]
    L += [fix(_P["S"]["crest"], F0, c, z + .80, .62, .03), fix(_P["S"]["drop"], F0, c, z - .74, .9, .03), fix(_P["S"]["rose"], F0, c, .66, .5, .03)]; return L


def royal(M, R):
    """noon on the drive, golden gates twice as tall as a door, just opening"""
    B.day(az=-52, el=42, k=5.0, cloud=CLOUDS); Y = 74; q = castle(M, Y, y0=9); gv = scanned("gravel", "gravel_floor_02", 2.5, (1.26, 1.02, .74), .6, 1, 1.0, (.9, 1), .8, .01); mesh("ground", [(-300, -60, 0), (300, -60, 0), (300, 500, 0), (-300, 500, 0)], [(0, 1, 2, 3)], gv, None, False); W = 2.3; a = 24 if OPEN is None else OPEN; g = M.gold
    me = whole(royal_leaf(M, R, W, 4.9, 6.0)); LEAVES[:] = [(again(me, (-W, 0, .04), (0, 0, math.radians(a))), 1), (again(me, (W, 0, .04), (0, 0, -math.radians(a)), (-1, 1, 1)), -1)]; paving(-14, 8.5, q, M)
    panes((-3, -15, 9), (0, 0, 3.5), (16, 7), 900, (1, .74, .40))  # something warm for the gold to mirror, or it goes green with the hedges
    for s in (-1, 1): pier(M, R, q, s * 2.95, 0, 1.15, 6.1); railing(M, s * 3.6, s * 9, 0, 3.4, .7, g); pier(M, R, q, s * 6.3, 0, .9, 4.0)
    # over the gates: an arch of scrolls carrying two linked rings under a crown
    A = [(x, 0, 6.30 + 1.15 * math.cos(x / 2.42 * math.pi / 2) ** .8) for x in np.linspace(-2.42, 2.42, 60)]; tube("arch", A, .050, g); tube("arch", [(x * .94, 0, z - .30) for x, _, z in A], .028, g)
    for s in (-1, 1): [volute(s * x, z, r, s, g, .030, u) for x, z, r, u in ((1.55, 7.25, .30, 1), (.95, 7.72, .26, 1), (1.95, 6.45, .24, -1))]; [ring(s * x, z, .10, .013, g, 0, 28) for x, z in ((.35, 7.29), (.72, 7.22), (1.08, 7.05), (1.42, 6.83))]; [acanthus((s * x, z), math.pi / 2 - s * t, l, g) for x, z, t, l in ((1.35, 7.10, .9, .55), (.72, 7.48, .7, .50), (2.05, 6.75, 1.1, .50))]
    fix(_P["S"]["crest"], F0, 0, 7.45, 1.15, .06); ring(-.20, 8.28, .36, .050, g, -.05); ring(.20, 8.28, .36, .050, g, .05); cr = 8.86; tube("crown", [(.30 * math.cos(a_), .30 * math.sin(a_), cr) for a_ in RING(48)], .035, g, True)
    for a_ in RING(8): tube("hoop", [(.30 * math.cos(a_) * k, .30 * math.sin(a_) * k, cr + z) for k, z in ((1, 0), (1.22, .18), (.95, .36), (.35, .42), (0, .36))], .020, g); ball((.31 * math.cos(a_), .31 * math.sin(a_), cr + .05), .035, g, 12)
    ball((0, 0, cr + .47), .075, g, 20); spear(0, cr + .52, g, .9)
    flowers(M, q, [(s * (3.75 + .42 * i), -.55 + q.normal(0, .06), .26, .36) for s in (-1, 1) for i in range(9)]); [(box("hedge", (.55, 9.4, .34), (s * 3.15, -6.1, .17), bpy.data.materials["lawn"], .06), flowers(M, q, [(s * (3.15 + q.normal(0, .05)), y, .46, .34) for y in np.arange(-10.6, -1.4, .42)], green=5)) for s in (-1, 1)]; pm = translucent("lp", (.98, .42, .54), (1.0, .70, .76), .5, .3, 9); feathers("pet", [((q.normal(0, 1.5), q.uniform(-10, 6), .078), (*q.normal(0, 1, 2), 0), (0, 0, 1), .075, .034, .4) for _ in range(360)], pm, 5)
    return camera((0, -12.0, 1.45), (0, 0, 5.9), 25)


# ---------------------------------------------------------------- B
def roses(M, R):
    """morning: a round gate in a wall that roses have taken over, white iron half open on the avenue"""
    B.SKY = MORNING; B.day(az=-46, el=24, k=5.2, warm=(1, .84, .64), up=1.05, cloud=((-190, 700, 70, 330, 0, "d"), (190, 760, 90, 340, 1, "a"))); Y = 66; q = castle(M, Y, y0=10, hw=3.4); lw = bpy.data.materials["lawn"]; mesh("ground", [(-300, -60, 0), (300, -60, 0), (300, 500, 0), (-300, 500, 0)], [(0, 1, 2, 3)], lw, None, False); Rr, cz = 2.55, 2.75; g = iron = M.gold
    st = scanned("flag", "Travertine009", 1.6, (1.0, .92, .80), .5, 1.1, 1, (.5, .8), .4, .004); [box("flag", (w_ - .035, .805, .08), (x, y, .025 + q.uniform(-.004, .004)), st, .018) for j, y in enumerate(np.arange(-9, 9.6, .84)) for x, w_ in (((-1.14, 1.14), (0, 1.14), (1.14, 1.14)) if j % 2 else ((-.57, 1.14), (.57, 1.14), (-1.425, .57), (1.425, .57)))]
    # the wall, its round hole, a marble ring round it
    wl = scanned("ashlar2", "Travertine009", 2.2, (1.0, .90, .76), .4, 1.1, .6, (.5, .8), .35, .004); H = 5.95; A = [(-Rr * math.sin(t), cz - Rr * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 97)]
    for s in (-1, 1):
        ts = np.linspace(0, math.pi, 49); I_ = [(s * Rr * math.sin(t), cz - Rr * math.cos(t)) for t in ts]; O_ = [(s * 9.0, H * i / 48) for i in range(49)]; O_ = [(0, 0)] + O_[1:-1] + [(0, H)]
        for y in (-.3, .3): mesh("wall", [(x, y, max(0, z)) for p in zip(I_, O_) for x, z in p], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(48)], wl, None, False)
    mesh("reveal", [(x, y, max(.0, z)) for x, z in A for y in (-.3, .3)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(96)], M.marble, None, True); box("coping", (18, .9, .18), (0, 0, H + .05), M.white, .04); up = [(x, z) for x, z in A if z > .05]
    [tube("torus", [(x * k, -.34, cz + (z - cz) * k) for x, z in up], r, m) for k, r, m in ((1.03, .11, M.marble), (1.12, .035, g))]
    # leaves: half a disc each, rays and scrolls, hung on its tallest side... the hinge stands at the widest point
    hx = 1.9; zl = lambda x: math.sqrt(max(0, (Rr - .12) ** 2 - x * x)); L = []; xs = np.linspace(.03, 2.40, 14); lo = lambda x: max(.10, cz - zl(x)); hi = lambda x: cz + zl(x)
    rim = [(x, hi(x)) for x in Rr * np.sin(np.linspace(0, 1.30, 30)) * .952] + [(x, lo(x)) for x in Rr * np.sin(np.linspace(1.30, 0, 30)) * .952]; L += [tube("rim", [(x, 0, z) for x, z in rim], .036, iron, True)]
    L += [line(x, lo(x), x, hi(x), .017, iron) for x in xs[1:-1]] + [line(0, z, zl(0) * math.sqrt(max(0, 1 - ((z - cz) / zl(0)) ** 2)), z, .028, iron) for z in (1.15, 1.45, 4.25)]
    L += [ring(x + .09, 1.30, .09, .011, g, 0, 28) for x in np.arange(.05, 1.75, .182)] + [ring(1.05, 2.85, .56, .028, iron), ring(1.05, 2.85, .44, .014, g), fix(_P["S"]["rose"], F0, 1.05, 2.85, .85, .03)] + [volute(1.05 + s * .36, 2.85 + u * .92, .25, s, g, .024, u) for s in (-1, 1) for u in (-1, 1)] + [fix(_P["S"]["crest"], F0, 1.05, 3.62, .55, .03)]
    me = joined(L); a = 40 if OPEN is None else OPEN
    for s in (-1, 1):
        o = again(me, (0, 0, 0), (0, 0, 0), (s, 1, 1)); bpy.context.view_layer.update(); p = V3((s * 2.36, .0, 0)); o.matrix_world = M4.Translation(p) @ M4.Rotation(math.radians(a) * -s, 4, "Z") @ M4.Translation(-p) @ o.matrix_world
    # roses: thick over the ring, wandering over the wall, hanging from the coping
    arc = [(x * 1.185, -.50, cz + (z - cz) * 1.185) for x, z in A if cz + (z - cz) * 1.185 > .25]; climber(M, q, [(x * .96, y, cz + (z - cz) * .965) for x, y, z in arc if z > 3.2], .17, .13, .05); climber(M, q, arc, .34, .15, .13); climber(M, q, [(x * 1.09, y + .05, cz + (z - cz) * 1.09) for x, y, z in arc if z > 2.2], .26, .15, .08); climber(M, q, [(x * 1.02, y, z + .55) for x, y, z in arc if z > 3.6], .30, .2, .18)
    for s in (-1, 1): climber(M, q, [(s * 2.9, -.5, .2), (s * 3.3, -.5, 2.0), (s * 3.1, -.5, 3.6), (s * 3.5, -.5, 5.9)], .34, .2, .22); climber(M, q, [(0, -.45, 6.15), (s * 1.6, -.5, 6.05), (s * 3.2, -.5, 5.95), (s * 5.5, -.5, 5.95)], .34, .18, .18); climber(M, q, [(s * 4.1, -.45, .3), (s * 4.0, -.45, 2.6), (s * 4.5, -.45, 5.6)], .28, .2, .25); flowers(M, q, [(s * (2.3 + .42 * i), -1.0 - .25 * (i % 2), .25, .42) for i in range(7)], green=5); flowers(M, q, [(s * (2.02 + q.normal(0, .06)), y, .16, .30) for y in np.arange(-9, -2.6, .42)], green=5); [lantern(M, (s * 1.95, y, .06), 1.5, 0) for y in (-2.0,)]
    ivy = [(float(s * q.uniform(2.4, 7)), -.34 - q.random() * .08, float(q.uniform(.1, 6.0))) for s in (-1, 1) for _ in range(9000)]; ivy = [p for p in ivy if math.hypot(p[0], p[2] - cz) > Rr + .12]; leaves("ivy", ivy, [(*q.normal(0, .5, 2) - (0, .9), -.4) for _ in ivy], .11, leaf_mat("ivy", (.03, .14, .03), (.20, .40, .08)))
    pm = translucent("lp", (.98, .42, .54), (1.0, .70, .76), .5, .3, 9); feathers("pet", [((q.normal(0, 1.0), q.uniform(-9, 7), .075), (*q.normal(0, 1, 2), 0), (0, 0, 1), .07, .032, .4) for _ in range(420)], pm, 5); feathers("air", [((q.normal(0, 1.6), q.uniform(-6, 1), q.uniform(.4, 5.5)), tuple(q.normal(0, 1, 3)), tuple(q.normal(0, 1, 3)), .07, .032, .5) for _ in range(46)], pm, 5)
    return camera((0, -10.4, 1.6), (0, 0, 4.5), 25)


# ---------------------------------------------------------------- C
def sun(M, R):
    """the gates stand in the lake: half a sun of golden rays, and the still water draws the other half"""
    B.SKY = GOLDEN; B.day(az=-38, el=20, k=5.4, warm=(1, .80, .56), up=1.05, cloud=((-190, 700, 60, 330, 0, "a"), (210, 760, 80, 340, 1, "a"))); Y = 76; q = castle(M, Y, False, hw=8.4, y0=8, leap=.62); g = M.gold; lw = bpy.data.materials["lawn"]
    water("lake", (.006, .13, .19), .012, 1.3, 1, .05, .02, 0, -60, Y - 7, 9.6); mesh("ground", [(-300, Y - 7.2, .55), (300, Y - 7.2, .55), (300, 500, .55), (-300, 500, .55)], [(0, 1, 2, 3)], scanned("gravel", "gravel_floor_02", 2.5, (1.10, .97, .80), .4, 1, 1.0, (.9, 1), .8, .01), None, False); box("quay", (19.6, .6, 1.2), (0, Y - 7.2, .05), M.marble, .06)
    for s in (-1, 1): box("bank", (90, Y + 50, .9), (s * 54.9, Y / 2 - 30, .05), lw, .1); box("quay", (.7, Y + 50, 1.2), (s * 9.7, Y / 2 - 30, .05), M.marble, .06); flowers(M, q, [(s * 10.3, y, .75, .40) for y in np.arange(-6, 34, .8)])
    Rr = 4.0; L = []; ang = lambda a, r: (Rr - r * math.cos(a), r * math.sin(a))   # drawn from the hinge at x = 0; the sun's middle is at x = Rr, on the water
    L += [tube("arc", [(x, 0, z) for x, z in (ang(a, r) for a in np.linspace(.02, math.pi / 2, 50))], t, g) for r, t in ((Rr, .060), (Rr * .90, .030), (1.28, .050), (1.12, .024))]
    for i, a in enumerate(np.linspace(.0, math.pi / 2, 17)):
        big = i % 2 == 0; (x0, z0), (x1, z1) = ang(a, 1.28), ang(a, Rr + (.75 if i % 4 == 0 else .42) * (i > 0)); L.append(taper("ray", [(x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 12)], np.r_[np.linspace(.050 if big else .026, .036 if big else .020, 10), .024, .003], g, 8)) if big or True else None
        if i < 16: m_ = a + math.pi / 64; x, z = ang(m_, Rr * .95); L.append(ring(x, z, .115, .014, g, 0, 28)); x, z = ang(m_, 2.35); L.append(acanthus((x + .0, z), math.pi - m_, .62, g, .30))
    L += [box("stile", (.10, .10, Rr + .4), (Rr - .05, 0, (Rr + .4) / 2 - .1), g, .015), box("stile", (.12, .12, 1.7), (-.02, 0, .8), g, .015), line(-.05, .18, Rr, .18, .035, g)]
    for z in (.5, 1.5): L.append(line(-.3, z, Rr - math.sqrt(Rr * Rr - z * z) + .05, z, .035, g))
    L += [acanthus((Rr - .15 - .02, .12), math.pi - a, .88, g, .36) for a in np.linspace(.15, 1.45, 5)]; me = joined(L); a = 20 if OPEN is None else OPEN
    again(me, (-Rr, 0, 0), (0, 0, math.radians(a))); again(me, (Rr, 0, 0), (0, 0, -math.radians(a)), (-1, 1, 1))
    for s in (-1, 1): pier(M, R, q, s * 4.85, 0, 1.2, 4.3); box("foot", (1.9, 1.9, .5), (s * 4.85, 0, .02), M.marble, .05); railing(M, s * 5.5, s * 9.5, 0, 2.6, .5, g); climber(M, q, [(s * 4.35, -.75, .4), (s * 4.5, -.75, 2.0), (s * 4.95, -.75, 3.4), (s * 5.2, -.7, 4.3)], .26, .16, .14)
    X = []; [(plume(s * 5.6, y, .1, 3.2 + .03 * y, 1500, q, X, 1.2), [jet(s * 5.6, y, .1, -s * 2.2, 0, 1.9, 420, q, X, .9, .06)]) for s in (-1, 1) for y in np.arange(38, 66, 9)]; drops(X, bpy.data.materials["spray"])
    pm = translucent("lp", (.98, .42, .54), (1.0, .70, .76), .5, .3, 9); feathers("afloat", [((q.normal(0, 2.6), q.uniform(-13, 10), .012), (*q.normal(0, 1, 2), 0), (0, 0, 1), .085, .038, .1) for _ in range(330)], pm, 5)
    return camera((0, -14.6, 1.25), (0, 0, 3.1), 25)


def names(im, y=.085):
    """where the couple's names would stand, to judge the sky by"""
    from PIL import ImageDraw, ImageFont
    W, H = im.size; f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../public/og/fonts/pinyon-script-400-normal.ttf"), int(W * .135)); g = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../public/og/fonts", LIGHT), int(W * .036)); lay = Image.new("L", im.size); d = ImageDraw.Draw(lay); d.text((W / 2, H * y), "Ana & Boris", 255, f, "mm"); d.text((W / 2, H * y + W * .115), "J U N E   1 2 ,   2 0 2 7", 235, g, "mm")
    sh = lay.filter(ImageFilter.GaussianBlur(W * .012)).point(lambda v: int(v * .45)); im = im.convert("RGB"); im.paste((10, 30, 70), (0, 0), sh); im.paste((255, 252, 244), (0, 0), lay); return im


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); reset(*((360, 640, 40) if TEST else (1080, 1920, 160))); sc = bpy.context.scene; c_ = sc.cycles; c_.max_bounces = 7; c_.transparent_max_bounces = 24; c_.adaptive_threshold = .06 if TEST else .025; c_.sample_clamp_indirect = 6; c_.caustics_reflective = c_.caustics_refractive = False
    M = Mats(); _P["S"] = scrolls(M); R = _P["R"] = Riches(M, LACE); cam = globals()[NAME](M, R); cam.data.clip_end = 9000; shown(); f = os.path.join(OUT, NAME + ("-test" if TEST else "")); render_still(f + ".png"); rich(1.16, 1.12); im = Image.open(f + ".png")
    for g in I.AFTER: im = g(im)
    im = bloom(.30, .010, .84)(im); im.convert("RGB").save(f + "-plain.jpg", quality=94); names(im).save(f + ".jpg", quality=94)
