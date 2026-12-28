"""The things along the way in the three gate invitations, cut out for the page.
  blender -b --python-use-system-env -P gate_parts.py -- <scene> <renders/gates> [test]
Starlight: step-dark, step-lit (a marble step with a lantern on it), lantern-dark, lantern-lit, leaf (of the gate), starsky    Sunrise: fly (10 wing beats), sit, rail, medal
Paradise: rose-<blush|cream|red> (20 frames from bud to bloom), wreath, vine"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gates as G
from gates import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS


def size(w, h):
    r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h)
def save(n=None): render_still(os.path.join(OUT, (n or NAME) + ".png"))
def marble(tile=1.0): return scanned("marble", "Marble012", tile, (1, .97, .93), .5, 1.15, 1, (.14, .34), .2, .0006)


def step(lit, alone=False):
    """seen from just above: the tread with a lantern standing on it, the riser below for the words"""
    size(1500, 1110); ma = marble(1.3)
    if not alone: box("step", (2.10, .70, .56), (0, .35, -.28), ma, .02); box("lip", (2.14, .74, .06), (0, .33, -.03), ma, .022)
    br = brass("br", (.95, .62, .26), .24, False); gl = principled("gl", (1, 1, 1), .03)[0]; gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1
    L = Vector((.66, .26, 0)); W, H = .125, .30
    for q, w, h in ((0, .150, .022), (.024, .134, .014), (H + .02, .150, .018), (H + .038, .120, .02)): box("plate", (w * 2 - .02, w * 2 - .02, h), L + Vector((0, 0, q + h / 2)), br, .005)
    for a in (-1, 1):
        for b in (-1, 1): tube("post", [L + Vector((a * W * .92, b * W * .92, .03)), L + Vector((a * W * .92, b * W * .92, H + .02))], .0075, br)
        box("pane", (.004, W * 1.75, H - .02), L + Vector((a * W * .92, 0, H / 2 + .025)), gl, 0); box("pane", (W * 1.75, .004, H - .02), L + Vector((0, a * W * .92, H / 2 + .025)), gl, 0)
    r = lathe("roof", rounded([(.150, 0), (.110, .035), (.055, .075), (.050, .11), (.066, .118), (.02, .150), (0, .155)], .004), br, 4, 35); r.location = L + Vector((0, 0, H + .055)); r.rotation_euler = (0, 0, math.pi / 4); tube("ring", [L + Vector((.045 * math.cos(a), 0, H + .25 + .045 * math.sin(a))) for a in np.linspace(0, 6.283, 40)], .006, br, True)
    wx = principled("wax", (.95, .86, .70), .5)[0]; wx.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .45, .14, 1); wx.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .7 if lit else 0
    lathe("candle", rounded([(0, 0), (.040, 0), (.040, .13), (.034, .135), (0, .125)], .003), wx, 40).location = L + Vector((0, 0, .03)); area("moon", (-2.2, -2.0, 3.0), (0, 0, -.1), (1.6, 1.6), 62, (.40, .55, 1)); area("rim", (1.5, 2.6, 1.6), (0, .2, 0), (2, .5), 40, (.30, .42, 1)); world((.12, .17, .40), .30)
    if lit:
        f = lathe("flame", [(.0001, 0), (.010, .008), (.0135, .022), (.009, .046), (.0001, .078)], glow("fl", (1, .62, .24), 34), 24); f.location = L + Vector((0, 0, .168)); point(L + Vector((0, -.0, .22)), 15, (1, .53, .19), .014); point(L + Vector((-.12, -.42, .20)), 9, (1, .53, .20), .05); point(L + Vector((-.9, -.75, .05)), 5, (1, .55, .24), .25)
    if alone: size(480, 880); camera((.66, -4.4, .62), (.66, .26, .285), 118); return save()
    camera((0, -4.4, 1.02), (0, .2, -.07), 73); save()


def birds(kind):
    M = dove_mats(); world((1, .86, .84), .55); area("key", (-2.6, -1.8, 3), (0, 0, 0), (2, 2), 190, (1, .93, .86)); area("rim", (2.4, 1.8, 1.4), (0, 0, 0), (1.4, 1.4), 210, (1, .60, .30)); area("under", (0, -2, -2.4), (0, 0, 0), (2, 2), 50, (1, .62, .62)); size(640, 640)
    if kind == "fly":
        camera((.9, -4.6, -.9), (0, .02, .02), 66)
        for p in range(10):
            B, K = bird((0, 0, 0), *M, flap(p / 10 * 6.283)); B.rotation_quaternion = Vector((-1, -.34, .30)).to_track_quat("Y", "Z") @ mathutils.Quaternion((0, 1, 0), math.radians(34)); save("fly-%02d" % p)
            for o in K + [B]: bpy.data.objects.remove(o)
        return
    # at rest: the same bird, wings laid along its back
    P = []; col = bpy.context.scene.collection
    for k in (-1, 1):
        for n_, L0, x0, z0, y1 in ((9, .40, .050, .070, -.08), (11, .27, .072, .062, .03), (12, .16, .084, .050, .10), (12, .10, .086, .040, .15)):
            for i in range(n_): t = i / (n_ - 1); a = (t - .35) * 1.75; P.append(((k * (x0 + .020 * math.cos(a)), y1 - .07 * t, z0 - .085 * t + .012), (-k * (.16 - .04 * t), -1, -.06 - .16 * t), (k * .92, 0, .40 - .5 * t), L0 * (1.05 - .25 * t), .034, 0))
    for i in range(9): a = (i - 4) * .035; P.append(((0, -.24, .012), (math.sin(a), -math.cos(a), -.10), (0, 0, 1), .30, .036, 0))
    w = feathers("w", P, M[0], 8); b = lathe("b", [(0, -.34), (.040, -.27), (.082, -.16), (.112, -.03), (.114, .07), (.092, .17), (.066, .235), (.058, .28), (.060, .325), (.050, .37), (.022, .40), (0, .405)], M[0], 48); b.rotation_euler = (-math.pi / 2, 0, 0)
    me = b.data                                                                                             # the neck bends up, the head looks ahead
    for v in me.vertices:
        z = v.co.z
        if z > .06: u = min(1, (z - .06) / .20); a = u * 1.12; r = z - .06; v.co.y -= 0; dz = r * math.cos(a * .62); up = r * math.sin(a * .62) * 1.12; x, y = v.co.x, v.co.y; v.co.z = .06 + dz * .72; v.co.y = y - up
    c = lathe("bill", [(.016, 0), (.011, .028), (0, .056)], M[2], 12); c.rotation_euler = (-math.pi / 2 - .30, 0, 0); c.location = (0, .262, .232); eyes = [ball((x * .047, .228, .246), .0085, M[1], 12) for x in (-1, 1)]; legs = [tube("leg", [(x * .035, .0, -.09), (x * .035, .02, -.165)], .0075, M[2]) for x in (-1, 1)] + [tube("toe", [(x * .035, .02, -.165), (x * .035 + q * .02, .062, -.168)], .0065, M[2]) for x in (-1, 1) for q in (-1, 0, 1)]
    e = bpy.data.objects.new("e", None); col.objects.link(e)
    for o in [w, b, c] + eyes + [l for l in legs if l]: o.parent = e
    e.rotation_euler = (math.radians(20), 0, math.radians(62)); camera((0, -4.6, .5), (0, 0, .05), 128); save("sit")


def rail():
    """a marble balustrade against the sky"""
    size(1800, 560); ma = marble(1.0); box("top", (5.4, .34, .10), (0, 0, .92), ma, .02); box("top", (5.4, .26, .05), (0, 0, .85), ma, .012); box("foot", (5.4, .32, .12), (0, 0, .06), ma, .02)
    for i in range(-11, 12):
        if i % 6 == 0: box("pier", (.30, .30, .74), (i * .225, 0, .48), ma, .015); continue
        lathe("bal", rounded([(0, 0), (.075, 0), (.075, .05), (.045, .07), (.040, .11), (.085, .24), (.088, .30), (.05, .50), (.036, .58), (.052, .61), (.040, .64), (.070, .67), (.070, .72), (0, .72)], .008), ma, 60).location = (i * .225, 0, .115)
    world((1, .72, .66), .5); area("key", (-3, -3, 3), (0, 0, .5), (2, 2), 330, (1, .84, .74)); area("sun", (3.2, 3.4, 2.6), (0, 0, .5), (1.6, 1.6), 900, (1, .55, .24)); cam = camera((0, -12, 1.10), (0, 0, .50), 36 * 12 / 4.5); save()


def medal():
    """a sun of beaten gold, its face left plain for the number"""
    size(1100, 1100); go = brass("g", (1, .66, .24), .20, False); go2 = brass("g2", (1, .70, .30), .34, True); lathe("face", rounded([(0, .03), (.44, .028), (.47, .045), (.50, .050), (.53, .040), (.55, 0)], .006), go2, 200); lathe("rim", rounded([(.50, .045), (.515, .062), (.535, .045)], .004), go, 200)
    for i in range(48):
        a = i / 48 * 6.283; L, w = ((.40, .046), (.23, .030), (.31, .036), (.23, .030))[i % 4]; r0 = .53; d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); mesh("ray", [d * r0 - s * w, d * r0 + s * w, d * (r0 + L), d * r0 + Vector((0, 0, .045)), d * (r0 + L * .5) + Vector((0, 0, .022))], [(0, 3, 4), (0, 4, 2), (3, 1, 4), (1, 2, 4)], go, None, False)
    world((1, .60, .42), .55); area("key", (-1.6, 1.8, 2.6), (0, 0, 0), (1.4, 1.4), 105, (1, .88, .70)); area("bar", (1.8, -.6, 1.5), (0, 0, 0), (.25, 2.4), 60, (1, .52, .24)); area("low", (0, -2.4, 1.2), (0, 0, 0), (2.4, .3), 40, (1, .40, .34)); camera((0, -1.2, 7), (0, 0, 0), 36 * 7.1 / 2.0); save()


def leaf():
    """one leaf of the gate, seen straight on"""
    size(720, 2100); L = stand(); keep = [c for c in L[0][0].children_recursive]
    for o in list(bpy.context.scene.objects):
        if o not in keep and o != L[0][0]: bpy.data.objects.remove(o)
    e = L[0][0]; e.location = (0, 0, 0); e.rotation_euler = (0, 0, 0); world((.75, .55, .40), .55); area("key", (-1.5, -4, 4.5), (.6, 0, 1.8), (2, 2), 420, (1, .82, .56)); area("bar", (3.2, -3, 1.5), (.6, 0, 1.6), (.4, 4), 260, (1, .62, .30)); area("cool", (-3, -2, .5), (.6, 0, 1.4), (.6, 3), 110, (.45, .55, 1)); c = camera((.595, -10, 1.83), (.595, 0, 1.83), 50); c.data.type = "ORTHO"; c.data.ortho_scale = 3.76; save()


def starsky():
    im = O.sky_of_stars().convert("RGB"); im.resize((1400, 1925), Image.LANCZOS).save(os.path.join(OUT, "starsky.png"))


TONES = {"blush": ((.93, .60, .30), (.94, .36, .36), (.98, .66, .58)), "coral": ((.90, .40, .20), (.86, .12, .22), (.96, .42, .44)), "cream": CREAM, "red": ((.55, .02, .06), (.62, .015, .08), (.85, .08, .18))}
def garden(): world((1, .78, .80), .5); area("key", (-1.8, 1.6, 3), (0, 0, 0), (1.6, 1.6), 100, (1, .92, .84)); area("sun", (2.2, -.8, 1.4), (0, 0, 0), (.8, 1.2), 55, (1, .56, .34)); area("fill", (0, -2.4, 1.6), (0, 0, 0), (2, 1), 24, (.86, .72, 1))
def green(): return leaf_mat("g", (.030, .10, .034), (.13, .26, .07))


def rose(tone):
    """one flower, twenty times, from a shut bud to full bloom: same seed, so every petal moves from where it was"""
    size(420, 420); garden(); m = veined("p", *TONES[tone]); lf = green(); D = [(math.cos(a), math.sin(a), .05) for a in np.linspace(0, 6.283, 8)[:-1] + .3]; leaves("lv", [Vector(d) * .10 + Vector((0, 0, -.16)) for d in D], D, .46, lf, .5); camera((0, -.9, 4.4), (0, 0, .10), 36 * 4.5 / 1.32); sep = [Vector((math.cos(a), math.sin(a), 0)) for a in np.linspace(0, 6.283, 6)[:-1]]
    for f in range(20):
        k = f / 19; me = rose_mesh(34, .44 + .56 * ease(k), 7, .012 + .02 * k); o = put(me, m, (0, 0, -.12), (0, -.02, 1), .46 + .60 * ease(k), .4); s = leaves("sep", [d * .05 + Vector((0, 0, -.12)) for d in sep], [d * (.25 + .9 * k) + Vector((0, 0, 1 - 1.1 * k)) for d in sep], .30, lf, .2) if k < .6 else None; save("rose-%s-%02d" % (tone, f)); bpy.data.objects.remove(o)
        if s: bpy.data.objects.remove(s)


def flowers(S, z0, z1, n=6, lf=.15):
    q = np.random.default_rng(5); me = [rose_mesh(a, o, 80 + a, .03) for a, o in ((24, .8), (32, 1.0), (28, .9))]; cs = [veined("r%d" % i, *TONES[t]) for i, t in enumerate(("coral", "blush", "cream", "red"))]; P, D = [], []
    for i, (p, d) in enumerate(S):
        put(me[i % 3], cs[int(q.choice(4, p=[.34, .32, .20, .14]))], p, d, q.uniform(z0, z1))
        for _ in range(n): P.append(Vector(p) + Vector(q.normal(0, lf * .55, 3)) - Vector((0, 0, .02))); D.append(q.normal(0, 1, 3) * (1, 1, .5) + (0, 0, .35))
    leaves("lv", P, D, lf, green())


def wreath():
    size(1200, 1200); garden(); q = np.random.default_rng(3); flowers([((1.0 * math.cos(a) * r, 1.0 * math.sin(a) * r, q.uniform(0, .12)), (q.normal(0, .35) + .3 * math.cos(a) * (r - 1) * 6, q.normal(0, .35) + .3 * math.sin(a) * (r - 1) * 6, 1)) for a in np.linspace(0, 6.283, 86)[:-1] for r in (q.uniform(.89, 1.13),)], .20, .40, 6, .20); camera((0, -.01, 9), (0, 0, 0), 36 * 9 / 2.86); save()


def vine():
    """grows up the side of the page"""
    size(520, 1800); garden(); q = np.random.default_rng(9); S = []; x = lambda y: .20 * math.sin(y * 2.0) + .08 * math.sin(y * 4.7); tube("stem", [(x(y), y, -.05) for y in np.linspace(-3.0, 3.0, 90)], .022, principled("st", (.10, .13, .05), .7)[0])
    for y in np.linspace(-2.9, 2.75, 84): k = 1 - .55 * max(0, y / 3) ** 1.5; S.append(((x(y) + q.normal(0, .15 * k), y, q.uniform(0, .10)), (q.normal(0, .35), q.normal(0, .3), 1)))
    flowers(S, .17, .42, 7, .22); camera((0, -.01, 14), (0, 0, 0), 36 * 14 / 6.4); save()


if __name__ == "__main__":
    k, _, v = NAME.partition("-"); reset(640, 640, 40 if TEST else 160); bpy.context.scene.cycles.adaptive_threshold = .05 if TEST else .015; bpy.context.scene.cycles.transparent_max_bounces = 32
    {"step": lambda: step(v == "lit"), "lantern": lambda: step(v == "lit", True), "fly": lambda: birds("fly"), "sit": lambda: birds("sit"), "rail": rail, "medal": medal, "rose": lambda: rose(v), "leaf": leaf, "starsky": starsky, "wreath": wreath, "vine": vine}[k]()
