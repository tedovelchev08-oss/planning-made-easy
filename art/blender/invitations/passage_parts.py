"""What hangs and floats in Passage: lantern-off | lantern-on | board | linen | boat | oar | water
  blender -b --python-use-system-env -P passage_parts.py -- <part[,part…]> <out dir> [test]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bold_ideas import *
from bold_ideas import I
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUT = ARGS[1]; TEST = "test" in ARGS


def top(scale, at=(0, 0), z=6):
    cam = camera((at[0], at[1], z), (at[0], at[1], 0), 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = scale; cam.rotation_euler = (0, 0, 0)
def front(scale, z=0): cam = camera((0, -6, z), (0, 0, z), 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = scale
def even(k=1.0, col_=(1, .97, .93)): w = bpy.context.scene.world; w.node_tree.nodes["Background"].inputs["Color"].default_value = (*col_, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = k
OAK = lambda n="oak", v=1.35: scanned(n, "black_walnut_veneer_01", .9, (.95, .72, .52), .75, v, 1, (.3, .5), .4, .001)


def lantern(on):
    even(.16 if on else .75, (.86, .84, 1) if on else (1, .98, .95)); pa, n, l, b = principled("paper", (.96, .92, .84), .8); no = noise(n, l, 26, 6, None, .84, 1.04); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (.84, .78, .68, 1); mx.inputs["B"].default_value = (.98, .95, .88, 1); l.new(no, mx.inputs["Factor"]); l.new(mx.outputs["Result"], b.inputs["Base Color"]); R, H = 1.0, .90; k = 26; P = []
    for j in range(k * 6 + 1): a = -1.34 + 2.68 * j / (k * 6); P.append((R * math.cos(a) * (1 - .013 * abs(math.sin(j / 6 * math.pi))), H * math.sin(a) / math.sin(1.34) * .97))
    lathe("shade", P, pa, 160)
    if on: g = n.new("ShaderNodeNewGeometry"); s = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Position"], s.inputs[0]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e.new(.5); [(setattr(x, "position", p), setattr(x, "color", (*c, 1))) for x, p, c in zip(e, (0, .42, 1), ((1, .30, .06), (1, .62, .24), (1, .36, .10)))]; m = n.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = -.9; m.inputs["From Max"].default_value = .9; l.new(s.outputs["Z"], m.inputs["Value"]); l.new(m.outputs[0], r.inputs["Fac"]); l.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.7
    w = OAK(); [lathe("cap", rounded([(0, z - .035), (.25, z - .035), (.25, z + .035), (0, z + .035)], .012), w, 64) for z in (.90, -.90)]; tube("cord", [(0, 0, .92), (0, 0, 1.9)], .012, principled("cord", (.62, .52, .38), .9)[0]); tube("loop", [(.05 * math.cos(a), 0, 1.0 + .06 * math.sin(a)) for a in np.linspace(0, 6.28, 24)][:-1], .010, brass("b", GOLD, .3, False), True)
    t = principled("tassel", (.58, .40, .80), .8)[0]; [tube("t", [(0, 0, -.93), (.012 * math.cos(a) * k_, .012 * math.sin(a) * k_, -1.02), (.030 * math.cos(a) * k_, .030 * math.sin(a) * k_, -1.42 + .03 * math.sin(a * 5))], .006, t) for k_ in (1, 2) for a in np.linspace(0, 6.28, 16)]; ball((0, 0, -1.0), .045, t); area("key", (-2.6, -4, 3.2), (0, 0, 0), (2, 2), 150 if not on else 26, (1, .95, .88)); front(3.4, .22)


def board():
    """three planks on two ropes, a groove cut round the edge"""
    even(.8); m = scanned("wood", "wood_table_worn", 1.3, (1.25, 1.12, .98), .45, 1.5, 1.0, (.5, .75), .9, .003); q = np.random.default_rng(4)
    for i in range(3): box("plank", (2.0 + q.uniform(-.02, .02), .07, .352), (q.uniform(-.01, .01), q.uniform(-.004, .004), .36 - .36 * i), m, .016)
    [box("batten", (.09, .05, 1.0), (x, .055, 0), m, .01) for x in (-.74, .74)]; ro = scanned("rope", "wood_table_worn", .1, (2.0, 1.7, 1.25), .5, 1.6, 1, (.9, 1), .6, .002); ir = brass("nail", (.8, .62, .38), .35, False)
    for x in (-.74, .74):
        [tube("rope", [(x + .013 * math.cos(z * 55 + p), -.045 + .013 * math.sin(z * 55 + p), z) for z in np.arange(.44, 1.9, .012)], .0125, ro) for p in (0, 2.09, 4.19)]; ball((x, -.055, .43), .04, ro); [ball((x, -.034, .36 - .36 * i - .06), .016, ir, 16) for i in (1, 2)]
    area("key", (-2.4, -4, 3), (0, 0, 0), (1.2, 1.2), 230, (1, .94, .86)); front(2.6, .52)


def linen():
    """a length of linen on a rod: its folds run straight down, so the middle can be drawn out as long as the words need"""
    even(.72); m, n, l, b = principled("linen", (.95, .925, .88), .9); tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (240, 1, 4); l.new(tc.outputs["Object"], mp.inputs["Vector"]); v = noise(n, l, 1, 2, mp.outputs["Vector"], 0, 1); bump_from(n, l, b, v, .10, .002); b.inputs["Sheen Weight"].default_value = .3
    N, M = 60, 260; Z0, Z1 = -2.35, 1.6; fold = lambda x: .045 * math.sin(x * 9.5 + .6) * (.25 + abs(x) ** 2.2) + .03 * math.sin(x * 21) * abs(x) ** 3
    V = [(x * (.985 + .015 * min(1, v_ * 6)), fold(x), Z1 + (Z0 - Z1) * v_ + (.012 * math.sin(x * 9.5 + .6) if j == N - 1 else 0)) for j, v_ in enumerate(np.linspace(0, 1, N)) for x in np.linspace(-1, 1, M)]; mesh("linen", V, [(j * M + i, j * M + i + 1, (j + 1) * M + i + 1, (j + 1) * M + i) for j in range(N - 1) for i in range(M - 1)], m, None, True, 180); tube("hem", [(x, fold(x) - .004, Z0 + .10) for x in np.linspace(-1, 1, 200)], .0035, principled("thread", (.66, .54, .80), .8)[0]); tube("hem", [(x, fold(x) - .004, Z0 + .135) for x in np.linspace(-1, 1, 200)], .0022, principled("thread", (.66, .54, .80), .8)[0])
    w = OAK("oak", 1.5); ro = scanned("rope", "wood_table_worn", .1, (2.0, 1.7, 1.25), .5, 1.6, 1, (.9, 1), .6, .002); tube("rod", [(-1.1, 0, Z1), (1.1, 0, Z1)], .045, w); [ball((s * 1.12, 0, Z1), .062, w) for s in (-1, 1)]; [tube("rope", [(x + .012 * math.cos(z * 60 + p), -.02 + .012 * math.sin(z * 60 + p), z) for z in np.arange(Z1 - .05, 2.6, .012)], .0115, ro) for x in (-.82, .82) for p in (0, 2.09, 4.19)]
    area("key", (-4.5, -5, .4), (0, 0, -.4), (.8, 5), 260, (1, .95, .88)); front(5.0, 0)


def rowing():
    """the whole boat from straight above, its bow at the top"""
    even(.62); ins = scanned("inside", "wood_table_worn", .8, (1.0, .86, .68), .42, 1.35, 1, (.35, .6), .5, .002); w = OAK(); wd = lambda t: .64 * max(0, 1 - abs(t) ** (2.6 if t < 0 else 2.2)) ** .62; H = lambda t: .42 + .10 * t * t; T = np.linspace(-.9999, .9999, 120)
    for s in (-1, 1):
        for k in range(8): V = [(s * (wd(t) * math.sin(u * math.pi / 2) ** .62 + e), 1.7 * t, H(t) * u ** 1.5) for t in T for u, e in ((k / 8, .008), ((k + 1) / 8 + .012, 0))]; mesh("plank", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(T) - 1)], ins, None, True, 25)
        tube("rail", [(s * (wd(t) + .006), 1.7 * t, H(t) + .012) for t in T], .026, w); [tube("rib", [(s * wd(t) * math.sin(u * math.pi / 2) ** .62 * .985, 1.7 * t, H(t) * u ** 1.5 + .008) for u in np.linspace(.02, 1, 14)], .010, ins) for t in np.linspace(-.86, .86, 17)]
        for t in (-.52, -.02, .46): x = s * (wd(t) + .01); ball((x, 1.7 * t, H(t) + .045), .028, brass("b", GOLD, .25, False)); box("pad", (.05, .17, .03), (x, 1.7 * t, H(t) + .02), w, .008)
    tube("keel", [(0, 1.7 * t, .012) for t in T[4:-4]], .022, ins)
    for t in (-.40, .08, .54): box("bench", (2 * wd(t) - .02, .24, .03), (0, 1.7 * t - .10, .30), w, .008)
    for t0, t1 in ((-1, -.80), (.80, 1)): Tt = np.linspace(t0 * .9999, t1 * .9999, 24); V = []; [V.extend([(-wd(t), 1.7 * t, H(t)), (wd(t), 1.7 * t, H(t))]) for t in Tt]; mesh("deck", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Tt) - 1)], w, None, False)
    q = np.random.default_rng(8); me = [rose_mesh(a, b, 30 + a, .03) for a, b in ((24, .85), (32, 1.0))]; cs = [veined("b%d" % i, *c) for i, c in enumerate((I.CREAM, ((.98, .60, .64), (.96, .42, .54), (1.0, .72, .76)), ((.74, .52, .92), (.62, .38, .86), (.84, .70, .98))))]; P, D = [], []
    for _ in range(40): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); p = Vector((d[0] * .17, 1.47 + d[1] * .09, .52 + d[2] * .08)); put(me[int(q.integers(2))], cs[int(q.integers(3))], p, d, q.uniform(.09, .14)); [(P.append(p), D.append((d[0], d[1], .3))) for _ in range(2)]
    leaves("green", P, D, .09, leaf_mat("bg", (.04, .13, .04), (.20, .36, .08))); area("key", (-3, 2.2, 5), (0, 0, 0), (1, 1), 330, (1, .93, .86)); top(3.7)


def oar():
    """lying along x, the grip at the left, the blade at the right; it turns on the leather at x = -.35"""
    even(.7); w = OAK("oak", 1.7); tube("shaft", [(-.80, 0, 0), (.62, 0, 0)], .020, w); tube("grip", [(-.84, 0, 0), (-.68, 0, 0)], .026, w); le = scanned("leather", "Leather037", .3, (.40, .22, .16), .8, 1, 1, (.4, .6), .6, .002); tube("leather", [(-.42, 0, 0), (-.28, 0, 0)], .028, le)
    q = [(.52, .020), (.62, .055), (.74, .086), (1.02, .096), (1.10, .086), (1.125, .05), (1.13, 0)]; out = [(x, y) for x, y in q] + [(x, -y) for x, y in reversed(q[:-1])]; pa = principled("paint", (.60, .46, .86), .4)[0]; o = mesh("blade", [(x, y, z) for z in (.010, -.010) for x, y in out], [tuple(range(len(out)))[::-1], tuple(range(len(out), 2 * len(out)))] + [(i, (i + 1) % len(out), len(out) + (i + 1) % len(out), len(out) + i) for i in range(len(out))], w, None, True, 30); b = o.modifiers.new("b", "BEVEL"); b.width = .006; b.segments = 3
    box("band", (.10, .186, .024), (.95, 0, 0), pa, .003); area("key", (-1.4, 2.4, 3), (0, 0, 0), (.8, .8), 90, (1, .94, .88)); top(2.1, (.145, 0))


def pool():
    """the lake from above in the evening, petals on it"""
    sc = bpy.context.scene; sc.render.film_transparent = False; grade([(0, (1.0, .52, .34)), (.4, (.72, .28, .52)), (1, (.36, .20, .58))], .9); water("w", (.050, .030, .095), .03, 1.5, 1, .55, .10, 0, -9, 9, 9); q = np.random.default_rng(2); ms = [translucent("p%d" % i, *c, .5, .4, 9) for i, c in enumerate((((.74, .54, .94), (.90, .78, 1)), ((.94, .60, .72), (1, .80, .86)), ((.96, .90, .94), (1, .96, 1))))]
    for m in ms: feathers("pet", [((q.uniform(-1.3, 1.3), q.uniform(-2.2, 2.2), .012), (*q.normal(0, 1, 2), 0), (0, 0, 1), q.uniform(.05, .075), .026, .12) for _ in range(30)], m, 6)
    area("key", (-2, 3, 5), (0, 0, 0), (1, 1), 200, (1, .74, .56)); [setattr(o, "visible_glossy", False) for o in bpy.data.objects if o.type == "LIGHT"]; top(4.0)


if __name__ == "__main__":
    S = {"lantern-off": (900, 1000, lambda: lantern(False)), "lantern-on": (900, 1000, lambda: lantern(True)), "board": (1300, 960, board), "linen": (1000, 2200, linen), "boat": (620, 1500, rowing), "oar": (1400, 260, oar), "water": (900, 1600, pool)}
    os.makedirs(OUT, exist_ok=True)
    for n in ARGS[0].split(","): w, h, f = S[n]; reset(*((w // 2, h // 2, 32) if TEST else (w, h, 140))); bpy.context.scene.render.film_transparent = True; bpy.context.scene.cycles.adaptive_threshold = .03; f(); render_still(os.path.join(OUT, "part-%s%s.png" % (n, "-test" if TEST else "")))
