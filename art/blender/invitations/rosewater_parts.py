"""What the Rosewater page is made of: red | blush | send | petal | core | bud | water
  blender -b --python-use-system-env -P rosewater_parts.py -- <part[,part…]> <out dir> [test]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rose import *
from rose import I
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUT = ARGS[1]; TEST = "test" in ARGS


def ortho(scale, at=(0, 0, 0), d=(0, 0, 1)):
    cam = camera(Vector(at) + Vector(d) * 8, at, 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = scale
    if abs(d[2]) > .999: cam.rotation_euler = (0, 0, 0)
def even(k=1.0, c=(1, .97, .95)): w = bpy.context.scene.world; w.node_tree.nodes["Background"].inputs["Color"].default_value = (*c, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = k
def sun(d, k, c=(1, .94, .88), soft=.08): l = bpy.data.lights.new("s", "SUN"); l.energy = k; l.color = c; l.angle = soft; o = bpy.data.objects.new("s", l); col().objects.link(o); o.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
VELVET = {"red": ((.42, .008, .03), (.46, .006, .035), (.80, .05, .12)), "blush": ((1.0, .40, .20), (1.0, .22, .27), (1.0, .40, .42))}


def velvet(kind):
    m = veined("velvet-" + kind, *VELVET[kind], .10, .8 if kind == "red" else .5, 34); b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .7; b.inputs["Sheen Weight"].default_value = .4; b.inputs["Sheen Tint"].default_value = (1, .45, .50, 1); return m


def sheet(m, H, W=1.0, lip=.42, foot=1.15, cup=.34, ramp=None):
    """a petal as long as the words need: a rolled, notched lip, a foot that narrows, and between them nothing changes but the veins"""
    A, B = 260, 161; V, U = [], []; c = lambda x, p, k: 1 - max(0, 1 - abs(x) ** p) ** k
    for j in range(A):
        t = j / (A - 1); t = t ** 1.0
        for i in range(B):
            x = i / (B - 1) * 2 - 1; hi = H / 2 - lip * c(x, 2.9, .5) - .055 * W * math.exp(-(x / .16) ** 2) + W * (.022 * math.sin(4.2 * x + 1) + .012 * math.sin(11 * x + 2)); lo = -H / 2 + foot * c(x, 1.35, .72); y = hi + (lo - hi) * t; a = max(0, 1 - (hi - y) / (.30 * W)); b = max(0, 1 - (y + H / 2) / foot)
            z = W * (cup * abs(x) ** 2.6 - cup * .75 * max(0, abs(x) - .82) ** 1.3 * 6 - .26 * a ** 2.2 + .05 * a * math.sin(6 * x + 1) + .10 * b * (1 - x * x) + .008 * math.sin(x * 19) * (.4 + abs(x)) + .012 * math.sin(x * 8 + 1)); V.append((x * W, y, z)); U.append((x * .5 + .5, ramp(1 - t) if ramp else .62 + .38 * a ** 1.3 - .46 * b ** 1.5))
    F = [(j * B + i, (j + 1) * B + i, (j + 1) * B + i + 1, j * B + i + 1) for j in range(A - 1) for i in range(B - 1)]; o = mesh("sheet", V, F, m, [U[i] for f in F for i in f], True, 180); k = o.modifiers.new("t", "SOLIDIFY"); k.thickness = .010; even(.42, (1, .93, .95)); sun((-.9, .55, .75), 2.3)


def panel(kind): sheet(velvet(kind), 4.5); ortho(4.7)
def send(): sheet(velvet("red"), 1.0, 1.55, .40, .55, .10); ortho(3.3)
def loose():
    """one petal, from above, its foot at the bottom"""
    sheet(veined("petal", (1.0, .62, .34), (.62, .014, .06), (.90, .10, .18), .12, .9, 30), 1.16, .58, .36, .80, .42, lambda t: .60 * min(1, t / .20) if t < .20 else .60 + .40 * ((t - .20) / .80) ** 2); ortho(1.3)


def flower(n, u, at=(0, 0, 0), size=1.0, turn=0):
    me = rose_mesh(n, u, 5, .034, k=(26, 29)); a = rolled(me, n, u); me.vertices.foreach_set("co", a); me.update(); o = put(me, bpy.data.materials.get("petal") or skin(), Vector(at), Vector((0, 0, 1)), size, turn); s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = .0035; s.offset = 0; s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; return o


def core(): flower(60, .74); even(.35); sun((-.8, .6, .6), 2.4); ortho(1.02)


def bud(i):
    """the rose of the corner, one of twelve moments of its opening"""
    flower(52, .12 + .74 * i / 11); g = leaf_mat("sepal", (.012, .055, .018), (.06, .17, .035)); q = np.random.default_rng(2); [big_leaf(Vector((0, 0, .02)), (math.cos(a), math.sin(a), .10), .52, g, 4 + k) for k, a in enumerate((3.5, 5.9))]; even(.5); sun((-.8, -.3, .8), 2.4); ortho(1.12, (0, 0, .20), Vector((0, -1, .85)).normalized())


def pool():
    """the lake in the morning, looking down into it from a little above, the real sky lying in it"""
    bpy.context.scene.render.film_transparent = False; S = sky(); [setattr(b.inputs["Strength"], "default_value", 4.2 if k == 4 else 0) for k, b in enumerate(S)]; water("lake", (.004, .050, .120), .015, 1.3, .45, .22, .05, 0, -9, 900); camera((0, -5.2, 4.4), (0, 0, 0), 34)


if __name__ == "__main__":
    S = {"red": (1000, 2200, lambda: panel("red")), "blush": (1000, 2200, lambda: panel("blush")), "send": (1200, 440, send), "petal": (720, 720, loose), "core": (900, 900, core), "water": (900, 1600, pool)}; S.update({"bud%02d" % i: (320, 320, lambda i=i: bud(i)) for i in range(12)}); os.makedirs(OUT, exist_ok=True)
    for n in [x for a in ARGS[0].split(",") for x in ([k for k in S if k.startswith("bud")] if a == "bud" else [a])]: w, h, f = S[n]; reset(*((w // 2, h // 2, 32) if TEST else (w, h, 140))); bpy.context.scene.render.film_transparent = True; bpy.context.scene.cycles.adaptive_threshold = .03; f(); render_still(os.path.join(OUT, "part-%s%s.png" % (n, "-test" if TEST else "")))
