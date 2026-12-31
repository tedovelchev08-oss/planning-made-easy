"""The objects of Wildflower: stem-<kind>-<1..3> | jar | ledge | sheet | packet | clock (dandelion, nine states)
  blender -b --python-use-system-env -P meadow_parts.py -- <part[,part…]> <out dir> [test]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meadow import *
from meadow import I
from passage_parts import top, front, even
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUT = ARGS[1]; TEST = "test" in ARGS


def noonlight(k=.9): even(k, (.80, .90, 1.0)); lamp("mixed"); o = bpy.data.objects["sun"]; o.data.energy = 5.5; d = Vector((-.55, -.75, .95)).normalized(); o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


def stem(kind, i):
    """one plant to be cut out: seen a little from above, turned to the guest"""
    noonlight(); M = materials(); h = {"poppy": .45, "gold": .42, "cosmos": .47, "daisy": .38, "corn": .40}[kind]; me = plant(kind, M, {"poppy": 60, "gold": 70, "cosmos": 82, "daisy": 90, "corn": 44}[kind] + i * 3, True, h); o = again(me, (0, 0, 0), (math.radians(16 if kind != "corn" else 8), 0, 0)); cam = camera((0, -3.2, 1.35), (0, 0, .245), 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = .60


def jar():
    """a jam jar two thirds full of water, twine round its neck; what is behind shows through"""
    bpy.context.scene.cycles.film_transparent_glass = True; bpy.context.scene.cycles.transmission_bounces = 12; bpy.context.scene.cycles.max_bounces = 16; noonlight(1.1); g = principled("glass", (.93, .99, .97), .02)[0]; b = g.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.46; w = principled("water", (.80, .93, .92), .0)[0]; b = w.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.33
    P = [(0, .006), (.040, .004), (.050, .0), (.056, .006), (.058, .020), (.058, .128), (.054, .142), (.045, .151), (.043, .156), (.043, .160), (.0465, .162), (.0465, .167), (.043, .169), (.043, .174), (.0465, .176), (.0465, .181), (.043, .183), (.0425, .190), (.0405, .192), (.0385, .190), (.0385, .154), (.041, .147), (.050, .138), (.0535, .126), (.0535, .024), (.050, .012), (0, .011)]; lathe("jar", rounded(P, .0012), g, 160); lathe("w", [(0, .0125), (.049, .0135), (.0532, .026), (.0532, .104), (.0525, .1045), (0, .1035)], w, 160)
    ro = scanned("rope", "wood_table_worn", .1, (2.0, 1.7, 1.25), .5, 1.6, 1, (.9, 1), .6, .002); [tube("twine", [(.0455 * math.cos(a), .0455 * math.sin(a), .1495 + .0030 * k + .0006 * math.sin(a * 40)) for a in np.linspace(0, 6.28, 120)][:-1], .0017, ro, True) for k in range(3)]; bow = lambda s, w_, h: [(s * w_ * math.sin(t) * (1 - .1 * math.cos(t)), -.049 - .004 * math.sin(t), .1525 + h * math.sin(2 * t) * .5 - .004 * t) for t in np.linspace(0, 3.14, 40)]; [tube("bow", bow(s, .030, .020), .0015, ro) for s in (-1, 1)]; [tube("end", [(0, -.05, .1525), (s * .008, -.053, .138), (s * .015, -.056, .118 - .004 * s)], .0014, principled("end", (.52, .36, .22), .9)[0]) for s in (-1, 1)]; ball((0, -.0505, .1525), .0036, ro)
    cam = camera((0, -1.4, .30), (0, 0, .096), 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = .215


def ledge():
    """an old plank to stand it on, seen from the height of a chair"""
    noonlight(.9); m = scanned("wood", "wood_table_worn", 1.0, (1.5, 1.42, 1.28), .30, 1.6, 1.0, (.6, .85), .9, .003); box("plank", (4, .34, .045), (0, 0, -.0225), m, .004); cam = camera((0, -1.4, .30), (0, 0, .0), 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.3


def paper(name, tint, w, h, deckle, seed):
    pa, n, l, b = principled(name, tint, .92); v = noise(n, l, 7, 6, None, 0, 1); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*[c * .90 for c in tint], 1); mx.inputs["B"].default_value = (*tint, 1); l.new(v, mx.inputs["Factor"]); l.new(mx.outputs["Result"], b.inputs["Base Color"]); f = noise(n, l, 240, 3, None, 0, 1); bump_from(n, l, b, f, .22, .0012); q = np.random.default_rng(seed); N = 500; r = q.normal(0, 1, (4, N)); k = np.ones(5) / 5; e = [np.convolve(a, k, "same") * deckle for a in r]
    B = [(-w + 2 * w * i / N, -h + e[0][i]) for i in range(N)] + [(w + e[1][i], -h + 2 * h * i / N) for i in range(N)] + [(w - 2 * w * i / N, h + e[2][i]) for i in range(N)] + [(-w + e[3][i], h - 2 * h * i / N) for i in range(N)]; o = mesh("sheet", [(x, y, 0) for x, y in B], [tuple(range(len(B)))], pa, None, False); o.modifiers.new("s", "SOLIDIFY").thickness = .004; return pa


def sheet(): even(.75); paper("rag", (.95, .92, .84), 1.0, 1.5, .0045, 3); area("key", (-3.4, 1.6, 1.6), (0, 0, 0), (1.2, 1.2), 150, (1, .95, .87)); top(3.2)


def packet():
    """a seed packet: a paper envelope, its top folded over and pinked"""
    even(.70); pa = paper("kraft", (.93, .86, .70), 1.0, 1.5, .0008, 5); V = []; n = 40
    for i in range(n * 2 + 1): V.append((-1.012 + 2.024 * i / (n * 2), 1.18 + (.022 if i % 2 else -.022), .020))
    V += [(1.012, 1.505, .012), (-1.012, 1.505, .012)]; o = mesh("flap", V, [tuple(range(len(V)))], pa, None, False); o.modifiers.new("s", "SOLIDIFY").thickness = .006; [mesh("seam", [(s * .965, -1.5, .001), (s * 1.0, -1.5, .001), (s * 1.0, 1.4, .001), (s * .965, 1.4, .001)], [(0, 1, 2, 3)], pa, None, False).modifiers.new("s", "SOLIDIFY") for s in (-1, 1)]; area("key", (-3.0, 3.6, 1.7), (0, 0, 0), (.8, .8), 190, (1, .95, .87)); top(3.2)


def clock(left):
    """a dandelion clock; `left`: how much of it the wind has not taken yet"""
    noonlight(1.0); w = principled("silk", (.97, .97, .98), .6)[0]; w.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25; w.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1); br = principled("seed", (.30, .19, .09), .7)[0]; gr = materials()["stem"]; q = np.random.default_rng(3); tube("stalk", [(.02 * math.sin(z * 2.4), 0, z) for z in np.linspace(-1.25, 0, 16)], .020, gr); ball((0, 0, 0), .052, principled("heart", (.62, .60, .42), .8)[0]); S, H_ = [], []
    for i in range(170):
        z = 1 - 2 * (i + .5) / 170; a = i * 2.39996; s = math.sqrt(1 - z * z); d = Vector((s * math.cos(a), s * math.sin(a), z)); go = .5 - .5 * (d.x * .72 + d.z * .52 + q.normal(0, .10))
        if z < -.90 or go > left * 1.12: continue
        S.append((d * .05, d, (0, 0, 1), .10, .008, 0)); H_.append((d * .13, d, (0, 1, .1), .27, .0022, 0)); c = d * .40; u = d.cross(Vector((0, .3, 1))).normalized(); v = d.cross(u)
        for b in np.linspace(0, 6.28, 24)[:-1]: e = (u * math.cos(b) + v * math.sin(b)) + d * .34; H_.append((c, e, d, .145 * q.uniform(.85, 1.1), .0020, .05))
    if S: feathers("seeds", S, br, 3); feathers("silk", H_, w, 2)
    front(2.0, -.32)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); L = []
    for n in ARGS[0].split(","):
        if n == "stems": L += [("stem-%s-%d" % (k, i), 520, 1100, lambda k=k, i=i: stem(k, i)) for k in ("poppy", "gold", "cosmos", "corn", "daisy") for i in (1, 2, 3)]
        elif n == "clock": L += [("clock-%d" % i, 300, 460, lambda i=i: clock(1 - i / 8)) for i in range(9)]
        else: L.append((n, *{"jar": (900, 1000), "ledge": (1800, 560), "sheet": (1000, 1500), "packet": (1000, 1500)}[n], globals()[n]))
    for n, w, h, f in L: reset(*((w // 2, h // 2, 32) if TEST else (w, h, 120))); bpy.context.scene.render.film_transparent = True; bpy.context.scene.cycles.adaptive_threshold = .03; bpy.context.scene.cycles.transparent_max_bounces = 24; f(); render_still(os.path.join(OUT, "part-%s%s.png" % (n, "-test" if TEST else "")))
