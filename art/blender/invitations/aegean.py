"""Aegean: a whitewashed village the page walks down, from the chapel at noon to the harbour by moonlight.
  blender -b --python-use-system-env -P aegean.py -- <what[,what…]> <out dir> [test]
  house-<roof>-<hour>    a house seen straight on, a little from above, everything over its roof cut out;
                         under its roof the wall goes on unchanged, so the page can draw it out as long as the words need
      roofs: dome table vault mill lights bells      hours: noon gold dusk night
  edge-<hour>            the terrace's edge with its flowers spilling over: where a house ends and the sea begins again
  sails-<hour> | boat    the mill's sails, for the page to turn; a small white boat far out
  sign | tag             enamel street signs to write on
  bell | cupola          one bronze bell, to be hung in each arch of the bell wall; the little dome of the corner
  sea-<shape>-<hour>     what lies behind the houses
  open-<shape>           the opening: a bell rings, and we draw back until the whole village is there (112 frames)
  home-<shape>           the same village from the water, by moonlight"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bold_ideas import *
from bold_ideas import I
import rose
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUT = ARGS[1]; TEST = "test" in ARGS; TILT = 13; NIGHT = {"noon": 0, "gold": 0, "dusk": .8, "night": 1}
#        sky's light: colour, strength;  sun or moon: direction, strength, colour, softness
HOUR = {"noon": ((.62, .80, 1.0), .66, (-.80, -.46, 1.0), 3.9, (1, .95, .86), .012), "gold": ((.80, .62, .66), .52, (-1.0, -.62, .36), 5.4, (1, .53, .20), .02),
        "dusk": ((.36, .36, .92), .62, (-1.0, -.5, .16), .75, (1, .34, .42), .3), "night": ((.10, .17, .58), .50, (.8, -.6, .9), .85, (.52, .68, 1), .05)}


def far(d, k, c, soft): l = bpy.data.lights.new("sun", "SUN"); l.energy = k; l.color = c; l.angle = soft; o = bpy.data.objects.new("sun", l); col().objects.link(o); o.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
def hour(h): c, k, d, e, sc_, soft = HOUR[h]; b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs["Color"].default_value = (*c, 1); b.inputs["Strength"].default_value = k; far(d, e, sc_, soft)


class Mats:
    def __init__(s, h):
        k = NIGHT[h]; s.k = k; s.white = scanned("lime", "white_stucco", 1.5, (.98, .975, .96), .25, 1.25, .8, (.85, .98), 1.0, .012); s.blue = scanned("blue", "white_stucco", .8, (.030, .135, .50), 1, 1.1, .7, (.35, .6), .4, .002); s.wood = scanned("wood", "wood_table_worn", .6, (.95, .80, .62), .6, 1.4, 1, (.5, .8), .8, .002); s.paint = scanned("paint", "wood_table_worn", .5, (.05, .22, .66), .9, 1.6, .8, (.35, .6), .7, .002)
        s.pot = scanned("pot", "terracotta_floor_tiles", .5, (1.0, .62, .42), 1, 1.1, 1, (.6, .9), .5, .002); s.thatch = scanned("thatch", "dry" if False else "wood_table_worn", .25, (1.0, .82, .55), .7, 1.3, 1.4, (.8, 1), 1, .01); s.stone = scanned("stone", "Travertine009", .8, (.86, .80, .72), .6, 1.0, 1.2, (.6, .9), 1, .004)
        s.leaf = leaf_mat("leaf", (.030, .120, .025), (.20, .36, .07)); s.olive = leaf_mat("olive", (.12, .18, .10), (.40, .46, .32)); s.pink = [translucent("b%d" % i, *c, .6, .45, 7) for i, c in enumerate((((.92, .03, .30), (1.0, .16, .48)), ((.80, .02, .36), (.98, .10, .46)), ((1.0, .28, .46), (1.0, .46, .58))))]; s.sail = translucent("sail", (.92, .89, .82), (.98, .96, .92), .85, .35); s.cloth = principled("cloth", (.93, .90, .84), .9)[0]; s.sea = principled("cushion", (.03, .22, .55), .9)[0]
        s.pane = glow("pane", (1, .58, .22), 5.5 * k) if k else principled("pane", (.02, .05, .09), .12)[0]; s.lamp = glow("lamp", (1, .62, .28), 22 * k + .25); s.iron = principled("iron", (.03, .03, .04), .45, .8)[0]; s.gold = brass("bell", (.88, .58, .26), .30, False)
    def light(s, at, w, c=(1, .56, .24), r=.05):
        if s.k: point(at, w * s.k, c, r)


def wall(x0, x1, y0, y1, z1, m, z0=-7.5, bevel=.055): return box("wall", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel)
def roof(x0, x1, y0, y1, z, M, h=.24, t=.15):
    """a house up to its roof, and the low soft wall that runs round it"""
    wall(x0, x1, y0, y1, z, M.white)
    for a, b, c, d in ((x0 + .004, x1 - .004, y0 + .004, y0 + t), (x0 + .004, x1 - .004, y1 - t, y1), (x0 + .012, x0 + t, y0 + .06, y1 - .06), (x1 - t, x1 - .012, y0 + .06, y1 - .06)): wall(a, b, c, d, z + h - (.004 if b - a < 1 else 0), M.white, z - .1, .05)
def dome(x, y, z, r, M, cross=True, drum=.30):
    if drum: lathe("drum", rounded([(0, 0), (r * 1.06, 0), (r * 1.06, drum - .05), (r * 1.12, drum - .04), (r * 1.12, drum), (0, drum)], .02), M.white, 72).location = (x, y, z)
    lathe("dome", [(r * math.cos(b), r * 1.02 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 28)], M.blue, 90).location = (x, y, z + drum); lathe("knob", rounded([(0, 0), (r * .13, 0), (r * .13, r * .10), (r * .05, r * .16), (0, r * .16)], .01), M.white, 32).location = (x, y, z + drum + r * 1.01)
    if cross: q = z + drum + r * 1.15; [box("cross", s_, p, M.white, .006) for s_, p in (((.04, .04, r * .62), (x, y, q + r * .31)), ((r * .36, .04, .04), (x, y, q + r * .40)))]
def window(x, y, z, w, h, M, open_=1.35, sill=True):
    """a pane set in the wall, blue frame, two shutters folded back"""
    box("pane", (w, .02, h), (x, y - .004, z), M.pane, .002); [box("frame", s_, p, M.paint, .006) for s_, p in (((.035, .05, h + .06), (x - w / 2, y - .01, z)), ((.035, .05, h + .06), (x + w / 2, y - .01, z)), ((w + .06, .05, .035), (x, y - .01, z + h / 2)), ((w + .06, .05, .035), (x, y - .01, z - h / 2)), ((.022, .04, h), (x, y - .012, z)), ((w, .04, .02), (x, y - .012, z + h * .12)))]
    for s_ in (-1, 1):
        a = open_ * s_; o = box("shutter", (w / 2, .028, h), (0, 0, 0), M.paint, .006); L = [o] + [box("slat", (w / 2 - .07, .034, .018), (0, 0, k), M.paint, .004) for k in np.arange(-h / 2 + .06, h / 2 - .03, .05)]
        for q in L: z_ = q.location.z; q.rotation_euler = (0, 0, s_ * 2.72); q.location = (x + s_ * (w / 2 + .02 + w / 4 * .91), y - .06 - w * .045, z + z_)
    if sill: box("sill", (w + .16, .12, .045), (x, y - .03, z - h / 2 - .045), M.white, .015)
    M.light((x, y - .18, z), 3.2 * w * h * 8, r=.12)
def door(x, y, z, w, h, M, steps=3):
    box("door", (w, .04, h), (x, y - .005, z + h / 2), M.paint, .01); [box("plank", (.012, .05, h - .06), (x + u, y - .008, z + h / 2), M.iron, .002) for u in np.linspace(-w / 2, w / 2, 7)[1:-1]]; [box("jamb", (.10, .08, h + .10), (x + s_ * (w / 2 + .05), y - .02, z + h / 2 + .05), M.white, .025) for s_ in (-1, 1)]; box("lintel", (w + .24, .10, .11), (x, y - .03, z + h + .06), M.white, .03); ball((x + w * .34, y - .04, z + h * .45), .022, M.gold, 16); [box("step", (w + .4 + .22 * j, .22 + .20 * j, .13), (x, y - .10 - .10 * j, z - .065 - .13 * j), M.white, .035) for j in range(steps)]
def lantern(x, y, z, M, k=1.0):
    """on an arm from the wall"""
    tube("arm", [(x, y, z + .20), (x, y - .06, z + .235), (x, y - .13, z + .20)], .009, M.iron); lathe("cap", [(.062, 0), (.02, .05), (0, .07)], M.iron, 20).location = (x, y - .13, z + .10); [tube("rib", [(x + .045 * a, y - .13 + .045 * b, z - .05), (x + .045 * a, y - .13 + .045 * b, z + .10)], .004, M.iron) for a in (-1, 1) for b in (-1, 1)]; box("base", (.11, .11, .015), (x, y - .13, z - .055), M.iron, .003); ball((x, y - .13, z + .015), .034, M.lamp, 20); M.light((x, y - .17, z + .01), 11 * k)
def pot(x, y, z, r, M, q, kind="olive"):
    lathe("pot", rounded([(0, 0), (r * .62, 0), (r * .95, r * 1.1), (r * 1.06, r * 1.12), (r * 1.06, r * 1.35), (r * .9, r * 1.35), (r * .86, r * 1.1), (0, r * 1.1)], .008), M.white if q.random() < .5 else M.pot, 40).location = (x, y, z); P, D = [], []
    if kind == "olive": T = r * 5.5; tube("stem", [(x, y, z + r), (x + r * .3, y, z + r * 2.6), (x + r * .1, y, z + r * 4)], r * .12, M.wood); [(P.append((x + r * .1 + T * .42 * a, y + T * .42 * b, z + r * 5 + T * .42 * c)), D.append((a, b, c + .2))) for a, b, c in q.normal(0, .55, (520, 3))]; leaves("ol", P, D, r * .62, M.olive)
    else: [(P.append((x + r * 1.1 * a, y + r * 1.1 * b, z + r * 1.6 + r * abs(c))), D.append((a, b, abs(c) + .3))) for a, b, c in q.normal(0, .8, (150, 3))]; leaves("ge", P, D, r * .5, M.leaf); blooms([(x + r * 1.2 * a, y + r * 1.2 * b - .02, z + r * 2.0 + r * .9 * abs(c)) for a, b, c in q.normal(0, .75, (60, 3))], M, q, r * .33)
def blooms(P, M, q, s=.040):
    """bougainvillea: three paper bracts to a flower"""
    F = [[], [], []]
    for p in P:
        d = q.normal(0, 1, 3) + np.array((0, -.9, .3)); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d, a); k = int(q.choice(3, p=(.5, .28, .22))); t = q.uniform(0, 6.28); z = s * q.uniform(.75, 1.25)
        for i in range(3): u = t + i * 2.094; e = a * math.cos(u) + b * math.sin(u); F[k].append((tuple(np.array(p) + e * z * .05), tuple(e + d * .55), tuple(d), z, z * .40, .25))
    [feathers("bloom", f, M.pink[i], 5) for i, f in enumerate(F) if f]
def vine(path, M, q, n=900, thick=.16, s=.040, green=.5):
    """a bougainvillea hanging along a path [(x, y, z, thickness)…]"""
    A = np.array([(*p[:3], p[3] if len(p) > 3 else 1) for p in path], float); t = q.uniform(0, len(A) - 1, n); i = np.minimum(t.astype(int), len(A) - 2); f = (t - i)[:, None]; C_ = A[i] * (1 - f) + A[i + 1] * f; o = q.normal(0, 1, (n, 3)); o /= np.linalg.norm(o, axis=1, keepdims=True); o *= (q.random((n, 1)) ** .4); P = C_[:, :3] + o * thick * C_[:, 3:4] * np.array((1, .55, 1)); P[:, 1] -= .02
    m = int(n * green); leaves("bl", [tuple(p) for p in P[:m] + q.normal(0, .02, (m, 3))], [tuple(v) for v in o[:m] + np.array((0, -.3, 0))], s * 1.7, M.leaf); blooms([tuple(p) for p in P], M, q, s); tube("trunk", [tuple(a[:3] + np.array((0, .03, 0))) for a in A], .014, M.wood)


def sides(M, q, left, right):
    """the houses next door: (set back, roof height, what is on it)"""
    for s_, (back, z, what) in ((-1, left), (1, right)):
        x0, x1 = (-3.55, -1.33) if s_ < 0 else (1.33, 3.55); xc = (x0 + x1) / 2; y = back; roof(x0, x1, y, y + 2.4, z, M); window(xc - s_ * .42, y, z - .75, .42, .62, M); window(xc + s_ * .55, y, z - .75, .42, .62, M); door(xc + s_ * .1, y, z - 2.62, .62, 1.18, M); lantern(xc - s_ * .52, y, z - 1.62, M, .7); pot(xc + s_ * .85, y - .22, z - 2.75, .13, M, q, "ge")
        if what == "dome": dome(xc, y + 1.2, z, .72, M)
        elif what == "chimney": box("ch", (.34, .34, .62), (xc + s_ * .5, y + 1.2, z + .3), M.white, .04); box("cap", (.42, .42, .06), (xc + s_ * .5, y + 1.2, z + .68), M.white, .02); pot(xc - s_ * .45, y + .5, z, .16, M, q)
        elif what == "vault": arch(xc, y + .15, z, .86, 2.1, M)
        else: pot(xc - s_ * .5, y + .5, z, .17, M, q); pot(xc + s_ * .3, y + .5, z, .13, M, q, "ge")
        for a_, b_, y_, top in ((1.15, 1.45, y + .07, min(0, z) - .22), (3.45, 3.80, y + .07, min(z, z - .75 - .3 * s_) - .22)): wall(min(s_ * a_, s_ * b_), max(s_ * a_, s_ * b_), y_, y_ + .14, top, M.white)      # houses share a wall: a slit between two is black, however far back its wall stands
        X0, X1 = (-6.4, -3.7) if s_ < 0 else (3.7, 6.4); roof(X0, X1, y + .5, y + 3, z - .75 - .3 * s_, M); window((X0 + X1) / 2 - s_ * .8, y + .5, z - 1.6 - .3 * s_, .42, .62, M)
def arch(x, y, z, r, L, M):
    """a barrel vault with a round-headed front"""
    A = [(r, -.05), (r, .34)] + [(r * math.cos(a), .34 + r * .86 * math.sin(a)) for a in np.linspace(0, math.pi, 40)] + [(-r, -.05)]; n = len(A); V = [(x + a, y_, z + b) for y_ in (y, y + L) for a, b in A]; o = mesh("vault", V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M.white, None, True, 40); b = o.modifiers.new("b", "BEVEL"); b.width = .05; b.segments = 4; b.limit_method = "ANGLE"; b.angle_limit = .9
def bulbs_on(a, b, sag, M, n=13): a, b = Vector(a), Vector(b); P = [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, n)]; tube("wire", [tuple(p) for p in P], .005, M.iron); [ball(tuple(p - Vector((0, 0, .035))), .026, M.lamp, 16) for p in P[1:-1]]; [M.light(tuple(p - Vector((0, .05, .08))), 5) for p in P[2:-1:3]]


def house(kind, h):
    M = Mats(h); hour(h); q = np.random.default_rng(7); W = 1.25; roof(-W, W, 0, 2.5, 0, M); [lantern(s_ * 1.02, 0, -.62, M, .42) for s_ in (-1, 1)]
    if kind == "dome": sides(M, q, (.55, .62, "pots"), (.35, -.35, "chimney")); dome(-.28, 1.35, 0, .78, M); vine([(1.18, .0, -1.9, .35), (1.16, 0, -1.2, .7), (1.05, .05, -.35, 1), (.92, .10, .18, 1.5), (.55, .12, .30, 1.2), (.15, .10, .24, .5)], M, q, 1500)
    if kind == "table":
        sides(M, q, (.35, -.30, "dome"), (.60, .55, "vault")); [box("post", (.13, .13, 1.45), (x, y, .72), M.white, .03) for x in (-1.08, 1.08) for y in (.22, 2.1)]; [box("beam", (2.45, .08, .09), (0, y, 1.47), M.wood, .01) for y in (.22, 2.1)]; [box("rafter", (.055, 2.2, .06), (x, 1.15, 1.55), M.wood, .008) for x in np.linspace(-1.1, 1.1, 10)]; vine([(-1.2, .1, -.5, .4), (-1.15, .1, .7, .8), (-1.05, .15, 1.55, 1.4), (-.3, .3, 1.68, 1.5), (.5, .25, 1.66, 1.2), (1.15, .2, 1.58, 1.0), (1.2, .12, 1.1, .5)], M, q, 2100, .19)
        box("top", (1.30, .72, .05), (0, 1.0, .62), M.wood, .01); mesh("run", [(-.72, .82, .652), (.72, .82, .652), (.72, 1.18, .652), (-.72, 1.18, .652)], [(0, 1, 2, 3)], M.cloth, None, False); [box("leg", (.05, .05, .6), (x, y, .3), M.wood, .005) for x in (-.58, .58) for y in (.72, 1.28)]
        for x in (-.95, .95): [box("seat", s_, (x + a, .95 + b, z), M.paint, .012) for s_, a, b, z in (((.34, .36, .04), 0, 0, .40), ((.04, .36, .50), math.copysign(.16, x), 0, .66), ((.04, .04, .4), -.13, -.14, .2), ((.04, .04, .4), .13, -.14, .2), ((.04, .04, .4), -.13, .14, .2), ((.04, .04, .4), .13, .14, .2))]
        for x in (-.42, 0, .42): lathe("candle", rounded([(0, 0), (.022, 0), (.022, .15), (0, .15)], .004), M.cloth, 16).location = (x, 1.0, .65); ball((x, 1.0, .835), .016, M.lamp, 12)
        M.light((0, .85, 1.0), 14); pot(0, .30, 0, .13, M, q, "ge")
    if kind == "vault": sides(M, q, (.30, .30, "chimney"), (.50, -.45, "dome")); arch(-.10, .45, 0, .92, 1.9, M); window(-.10, .45, .52, .40, .56, M, sill=False); pot(-1.02, .30, 0, .14, M, q); pot(1.0, .32, 0, .16, M, q, "ge"); vine([(-1.2, -.02, -1.3, .4), (-1.15, 0, -.4, .8), (-.95, .06, .22, 1.2), (-.62, .08, .27, .6)], M, q, 900)
    if kind == "mill":
        sides(M, q, (.55, -.35, "vault"), (.40, .40, "pots")); x, y = .15, 1.35; lathe("mill", rounded([(0, 0), (.80, 0), (.64, 1.55), (.68, 1.57), (.68, 1.64), (0, 1.64)], .03), M.white, 80).location = (x, y, 0); q2 = np.random.default_rng(3); lathe("cone", [(.78, 0), (.80, .03), (.40, .42), (.04, .80), (0, .82)], M.thatch, 60).location = (x, y, 1.62); feathers("straw", [((x + .06 * math.cos(a), y + .06 * math.sin(a), 2.42), (math.cos(a) * .74, math.sin(a) * .74, -.80 + q2.normal(0, .02)), (math.cos(a), math.sin(a), 1), 1.07 + q2.uniform(0, .06), .012, .02) for a in q2.uniform(0, 6.28, 900)], M.thatch, 4)
        c = Vector((x, y - .92, 1.72)); tube("axle", [tuple(c), (x, y, 1.80)], .035, M.wood)
        window(.15, .665, .62, .26, .36, M, sill=False); pot(-.95, .35, 0, .16, M, q, "ge"); vine([(1.18, 0, -1.1, .4), (1.14, .02, -.2, .9), (.98, .08, .22, 1.2), (.7, .1, .26, .5)], M, q, 800)
    if kind == "lights":
        sides(M, q, (.40, .50, "dome"), (.30, -.30, "pots")); [tube("pole", [(x, y, 0), (x, y, 1.62)], .022, M.wood) for x, y in ((-1.12, .2), (1.12, .2), (-1.12, 2.2), (1.12, 2.2))]; bulbs_on((-1.12, .2, 1.6), (1.12, .2, 1.6), .22, M); bulbs_on((-1.12, 2.2, 1.6), (1.12, 2.2, 1.6), .26, M); bulbs_on((-1.12, .2, 1.6), (1.12, 2.2, 1.6), .28, M); bulbs_on((-1.12, 2.2, 1.6), (1.12, .2, 1.6), .28, M)
        box("bench", (1.5, .5, .30), (-.2, 1.9, .15), M.white, .05); box("cush", (1.44, .46, .10), (-.2, 1.88, .35), M.sea, .04); [box("pillow", (.32, .12, .30), (-.2 + x, 2.04, .52), m, .05, (18, 0, 0)) for x, m in ((-.5, M.cloth), (-.12, M.sea), (.30, M.cloth))]; pot(.98, .45, 0, .16, M, q); pot(-.98, .40, 0, .13, M, q, "ge"); vine([(-1.2, 0, -.9, .4), (-1.15, .02, -.1, .9), (-.95, .08, .24, 1.1), (-.55, .1, .27, .5)], M, q, 800)


PITCH, RISE = .80, 1.04                                                    # of the bell wall's arches: three, two and one
def belfry(M):
    out = [(-1.22, -.05)]; [out.extend([(-k, z + RISE + (.02 if j < 2 else -.18)), (-k + .02, z + RISE + (.02 if j < 2 else -.18))] if False else [(-k, z), (-k, z + RISE - (.16 if j == 2 else 0))]) for j, (k, z) in enumerate(((1.22, 0), (.82, RISE), (.42, 2 * RISE)))]; out = out[1:]; out += [(.42 * math.cos(a), 3 * RISE - .16 + .34 * math.sin(a)) for a in np.linspace(math.pi, 0, 24)[1:-1]] + [(-x, z) for x, z in reversed(out)]; n = len(out); y0, y1 = .30, .72
    V = [(x, y, z) for y in (y0, y1) for x, z in out]; o = mesh("belfry", V, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], M.white, None, True, 40); cut = []
    for j, c in enumerate((3, 2, 1)):
        for i in range(c): x = (i - (c - 1) / 2) * PITCH; z = j * RISE + .30; A = [(-.27, 0), (.27, 0)] + [(.27 * math.cos(a), .40 + .27 * math.sin(a)) for a in np.linspace(0, math.pi, 24)]; m = len(A); cut.append(mesh("cut", [(x + a, y, z + b) for y in (0, 1) for a, b in A], [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [(k, m + k, m + (k + 1) % m, (k + 1) % m) for k in range(m)], M.white, None, False)); tube("beam", [(x - .29, .5, z + .575), (x + .29, .5, z + .575)], .022, M.wood)
    for c in cut: b = o.modifiers.new("c", "BOOLEAN"); b.operation = "DIFFERENCE"; b.solver = "EXACT"; b.object = c; c.hide_render = True; c.display_type = "WIRE"
    b = o.modifiers.new("v", "BEVEL"); b.width = .03; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = .9; [box("cross", s_, (0, .5, 3 * RISE + .18 + z), M.white, .008) for s_, z in (((.05, .05, .46), .23), ((.27, .05, .05), .30))]
def bell(at, M, s=1.0, swing=0, clap=0):
    """hung from its beam at `at`; swing and clapper in radians"""
    e = bpy.data.objects.new("hang", None); col().objects.link(e); L = [lathe("bell", rounded([(0, -.055), (.05, -.06), (.078, -.09), (.088, -.16), (.100, -.24), (.128, -.315), (.158, -.352), (.150, -.362), (.118, -.325), (.092, -.25), (0, -.10)], .006), M.gold, 96)] + [tube("ring", [(rr * math.cos(a), rr * math.sin(a), z) for a in np.linspace(0, 6.283, 60)[:-1]], .0035, M.gold, True) for rr, z in ((.0925, -.19), (.0955, -.205), (.131, -.312))] + [box("yoke", (.085, .05, .07), (0, 0, -.025), M.wood, .01)]; c = [tube("clapper", [(0, 0, -.10), (0, 0, -.36)], .007, M.iron), ball((0, 0, -.37), .026, M.iron, 24)]
    for o in L + c: o.parent = e
    for o in c: o.location.x += math.sin(clap) * (-.27); o.rotation_euler.y = 0
    e.location = at; e.scale = (s,) * 3; e.rotation_euler = (0, swing, 0); return e


def kept(f):
    """what f() makes, put away as one thing that can stand in many places"""
    had = set(bpy.data.objects); f(); c = bpy.data.collections.new("kind"); new = [o for o in bpy.data.objects if o not in had]; [(col().objects.unlink(o), c.objects.link(o)) for o in new]; return c
def stand(c, at, turn=0, s=(1, 1, 1)): e = bpy.data.objects.new("at", None); e.instance_type = "COLLECTION"; e.instance_collection = c; e.location = at; e.rotation_euler = (0, 0, turn); e.scale = s; col().objects.link(e); return e
def one(kind, M, q):
    """a house of the village, its front at y = 0, its roof at z = 0"""
    W = 1.35; roof(-W, W, 0, 2.6, 0, M); window(-.62, 0, -.85, .42, .62, M); window(.62, 0, -.85, .42, .62, M); door(-.45, 0, -2.75, .62, 1.18, M); lantern(.18, 0, -1.75, M, .8); pot(.75, -.25, -2.95, .15, M, q, "ge")
    if kind == "dome": dome(0, 1.3, 0, .92, M)
    if kind == "vault": arch(0, .2, 0, 1.0, 2.1, M); window(0, .2, .52, .36, .5, M, sill=False)
    if kind == "vine": vine([(1.32, 0, -2.3, .4), (1.28, 0, -1.2, .9), (1.1, .05, .1, 1.5), (.5, .1, .32, 1.4), (-.3, .1, .28, .8)], M, q, 1300, .20, .055); pot(-.7, .6, 0, .18, M, q)
    if kind == "pots": pot(-.75, .5, 0, .19, M, q); pot(.65, .45, 0, .16, M, q, "ge"); box("ch", (.36, .36, .7), (.8, 1.7, .3), M.white, .04)
    if kind == "table": [box("post", (.12, .12, 1.4), (x, y, .7), M.white, .03) for x in (-1.1, 1.1) for y in (.25, 2.2)]; [box("rafter", (.06, 2.3, .07), (x, 1.2, 1.45), M.wood, .008) for x in np.linspace(-1.15, 1.15, 9)]; [box("beam", (2.5, .08, .09), (0, y, 1.38), M.wood, .01) for y in (.25, 2.2)]; vine([(-1.2, .1, .1, .6), (-1.1, .2, 1.4, 1.2), (0, .4, 1.6, 1.4), (1.1, .3, 1.5, 1.1)], M, q, 1200, .18, .055); box("top", (1.3, .7, .05), (0, 1.1, .62), M.wood, .01)
def village(h, M):
    """six rows of houses from the chapel down to the water; returns the bell that rings"""
    q = np.random.default_rng(14); K = {k: kept(lambda k=k: one(k, M, q)) for k in ("dome", "vault", "vine", "pots", "table")}; roof(-2.1, 2.1, 0, 4.2, 0, M); wall(-1.7, 1.7, .5, 4.0, 1.5, M.white, -.2, .08); dome(0, 2.3, 1.45, 1.42, M, drum=.42); door(0, .48, 0, .82, 1.32, M, 0); window(-1.15, .48, .82, .32, .55, M, sill=False); window(1.15, .48, .82, .32, .55, M, sill=False); vine([(2.1, .0, -2.0, .5), (2.05, 0, -.8, 1), (1.8, .1, .25, 1.6), (1.2, .12, .36, 1.4), (.75, .12, .32, .6)], M, q, 2400, .22, .055); pot(-1.75, .25, 0, .17, M, q, "ge"); lantern(-.62, .48, 1.0, M); lantern(.62, .48, 1.0, M)
    X = -3.0; wall(X - .85, X + .85, .57, 1.28, 2.55, M.white, -8, .06)                   # the bell tower, its arch open to the sky
    for s_ in (-1, 1): wall(X + s_ * .82 - (.30 if s_ > 0 else 0), X + s_ * .82 + (.30 if s_ < 0 else 0), .6, 1.25, 3.80, M.white, 2.4, .05)
    arc = [(.85 * math.cos(a), .52 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(-.85, -.12)] + [(-.52 * math.cos(a), .20 * math.sin(a) - .12) for a in np.linspace(0, math.pi, 24)] + [(.85, -.12)]; n = len(arc); o = mesh("arch", [(X + a, y, 3.85 + b) for y in (.575, 1.275) for a, b in arc], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M.white, None, True, 40); [box("cross", s_, (X, .92, 4.36 + z), M.white, .01) for s_, z in (((.07, .07, .7), .35), ((.40, .07, .07), .46))]; tube("beam", [(X - .6, .92, 3.80), (X + .6, .92, 3.80)], .035, M.wood)
    for j in range(1, 7):
        y = -3.3 * j; z = -2.05 * j - .1; x = -13.5 - 1.2 * j + q.uniform(-.6, .6) + j * .4
        while x < 13.5 + 1.0 * j:
            w = q.uniform(.86, 1.22); x += 1.35 * w + .08; k = str(q.choice(["dome", "vault", "vine", "pots", "table"], p=(.32, .16, .22, .16, .14))); k = "pots" if j == 1 and abs(x) < 2.6 else k; e = z - .10 * (abs(x) / 3) ** 1.5 + q.uniform(-.45, .35)
            if not (j == 1 and abs(x + 3) < 1.4 and False): stand(K[k], (x, y + q.uniform(-.4, .4), e), 0, (w, 1, 1))
            x += 1.35 * w + .08
    for s_ in (-1, 1): [stand(K[str(q.choice(["dome", "vine", "pots"]))], (s_ * (5.2 + 3.1 * i), .6 + q.uniform(-.3, .3), -.9 - .75 * i + q.uniform(-.2, .2)), 0) for i in range(5)]
    return Vector((X, .92, 3.79))


def back(h, S, k=1.0):
    i = {"noon": 4, "gold": 2, "dusk": 1, "night": 0}[h]; [setattr(b.inputs["Strength"], "default_value", {4: 1.15, 2: 1.0, 1: .75, 0: .85}[i] * k if j == i else 0) for j, b in enumerate(S)]
def sea(h, z): return water("sea", {"noon": (.002, .20, .36), "gold": (.02, .09, .20), "dusk": (.02, .05, .16), "night": (.004, .016, .06)}[h], .03, .55, 2.0, .34, .10, z, -200, 6000)
def isles(h, z):
    c = {"noon": (.20, .42, .66), "gold": (.20, .07, .16), "dusk": (.13, .06, .20), "night": (.018, .03, .11)}[h]; g = glow("isle", c, 1); X = np.linspace(-1, 1, 200)
    for x, y, w, hh, s in ((-330, 900, 260, 40, 3), (380, 1000, 300, 52, 5), (60, 1500, 320, 30, 8)): n = smooth_noise((1, 200), (0, 9), s)[0]; n = (n - n.min()) / np.ptp(n); t = hh * (1 - X ** 2) ** .8 * (.55 + .45 * n); mesh("isle", [(x + w * a, y, z - 2) for a in X] + [(x + w * a, y, z + b) for a, b in zip(X, t)], [(k, k + 1, 201 + k, 200 + k) for k in range(199)], g, None, True)
def moon(at, r): m, n, l, b = principled("moon", (0, 0, 0), 1); tc = n.new("ShaderNodeTexCoord"); v = noise(n, l, 1.9, 9, tc.outputs["Normal"], .30, 1.0, .38, .60); r_ = n.new("ShaderNodeValToRGB"); r_.color_ramp.elements[0].color = (.42, .38, .40, 1); r_.color_ramp.elements[1].color = (1, .90, .74, 1); l.new(v, r_.inputs[0]); l.new(r_.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.3; o = ball(at, r, m, 96); o.visible_diffuse = False


def sails(M):
    c = Vector((0, 0, 0)); ball((0, -.03, 0), .06, M.wood, 24)
    for k in range(10):
        a = k * math.pi / 5 + .16; e = c + Vector((math.cos(a), 0, math.sin(a))) * 1.02; tube("spoke", [tuple(c), tuple(e)], .016, M.wood); a2 = a + .42; f = c + Vector((math.cos(a2), 0, math.sin(a2))) * .84; A, B = c + (e - c) * .20, e - (e - c) * .03; n = 9; V, F = [], []
        for i in range(n):
            for j in range(n): u, v = i / (n - 1), j / (n - 1); p = A.lerp(B, u).lerp(A.lerp(f, u), v); V.append(tuple(p + Vector((0, -.02 - .10 * math.sin(math.pi * v) * u - .06 * v, 0))))
        F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]; mesh("sail", V, F, M.sail, None, True)
    tube("rim", [tuple(c + Vector((math.cos(a), 0, math.sin(a))) * 1.02) for a in np.linspace(0, 6.283, 90)[:-1]], .008, M.wood, True)
def edge(M):
    q = np.random.default_rng(21); box("kerb", (9, .5, .30), (0, .05, -.15), M.white, .07); box("under", (9, .34, .5), (0, .2, -.45), M.white, .08); P = [(x, -.16 + .05 * math.sin(x * 3), .02 + .07 * math.sin(x * 2.3 + 1), .75 + .45 * math.sin(x * 1.7) ** 2) for x in np.linspace(-4.4, 4.4, 60)]; vine(P, M, q, 5200, .24, .046, .55)
    for x in np.r_[np.linspace(-4.2, 4.2, 15) + q.uniform(-.25, .25, 15)]: L = q.uniform(.45, 1.35); d = q.uniform(-.25, .25); vine([(x, -.22, .02, 1.3), (x + d * .4, -.26, -L * .4, 1.1), (x + d * .8, -.24, -L * .75, .8), (x + d, -.22, -L, .35)], M, q, int(620 * L), .19, .044, .6)
def boat(M):
    n, m = 30, 9; V = []
    for i in range(n):
        t = i / (n - 1) * 2 - 1; w = .34 * (1 - abs(t) ** 2.4) ** .8; k = .16 * abs(t) ** 2.2
        for j in range(m): a = math.pi * j / (m - 1); V.append((t * 1.25, -w * math.cos(a), .22 + k - (.34 + k * .6) * math.sin(a) ** .8 * (1 - abs(t) ** 6)))
    mesh("hull", V, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], M.paint, None, True); tube("mast", [(.1, 0, 0), (.1, 0, 2.75)], .022, M.wood)
    for A, B, C_ in (((.06, 0, .42), (-1.12, 0, .50), (.06, 0, 2.68)), ((.18, 0, .42), (1.2, 0, .44), (.14, 0, 2.45))):
        A, B, C_ = map(Vector, (A, B, C_)); n = 14; V = [tuple(A.lerp(B, u).lerp(C_.lerp(C_, 0), v) + Vector((0, -.22 * math.sin(math.pi * v) * math.sin(math.pi * min(1, u * .9 + .1)), 0))) for u in np.linspace(0, 1, n) for v in np.linspace(0, 1, n)]; mesh("sail", V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], M.sail, None, True)


def front(w=8.0, z=.05, hgt=6.0):
    a = math.radians(TILT); d = Vector((0, -math.cos(a), math.sin(a))); cam = camera(Vector((0, 0, z)) + d * 30, (0, 0, z), 50); cam.data.type = "ORTHO"; R = bpy.context.scene.render; cam.data.ortho_scale = w * max(1, R.resolution_y / R.resolution_x); cam.data.clip_end = 200


def sized(w, h, spp, test, film_=False): reset(*((w // 2, h // 2, 20) if test else (w, h, spp))); sc = bpy.context.scene; sc.render.film_transparent = not film_; sc.cycles.adaptive_threshold = .04; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 10; sc.render.use_persistent_data = film_; return sc
def jpg(name):
    render_still(name + ".png"); im = Image.open(name + ".png")
    for f in I.AFTER: im = f(im)
    im.convert("RGB").save(name + ".jpg", quality=94); os.remove(name + ".png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); end = "-test" if TEST else ""
    for n in ARGS[0].split(","):
        P = n.split("-"); f = os.path.join(OUT, n + end)
        if not TEST and P[0] != "open" and any(os.path.exists(f + x) for x in (".png", ".jpg")): continue
        wide = "wide" in P; ease = rose.ease
        if P[0] == "house":
            tall = P[1] == "bells"; sc = sized(1800, 2002 if tall else 1732, 110, TEST); sc.cycles.use_light_tree = NIGHT[P[2]] > 0; M = Mats(P[2])
            if tall: hour(P[2]); q = np.random.default_rng(7); roof(-1.25, 1.25, 0, 2.5, 0, M); belfry(M); sides(M, q, (.45, .35, "vault"), (.45, .20, "dome")); [lantern(s_ * 1.02, 0, -.62, M, .42) for s_ in (-1, 1)]; [M.light((s_ * 1.0, -.7, 1.5), 60, r=.3) for s_ in (-1, 1)]; vine([(-1.22, 0, -1.2, .4), (-1.18, .02, -.2, .9), (-1.05, .1, .26, 1.1), (-.7, .12, .26, .5)], M, q, 900)
            else: house(P[1], P[2])
            front(8.0, -.257 if tall else -.872); render_still(f + ".png")                  # 225 px to the metre; the top of the picture is 4.2 (3.0) above the roof
        if P[0] == "edge": sized(1800, 540, 110, TEST).cycles.use_light_tree = False; M = Mats(P[1]); hour(P[1]); edge(M); front(8.0, -.60); render_still(f + ".png")
        if P[0] == "sails": sized(620, 620, 110, TEST); M = Mats(P[1]); hour(P[1]); sails(M); front(2.3, 0); render_still(f + ".png")
        if n == "boat": sized(420, 480, 110, TEST); M = Mats("noon"); hour("noon"); boat(M); front(2.9, 1.25); render_still(f + ".png")
        if n in ("sign", "tag"):                                                           # a street sign in blue enamel, and a small one for a name
            w, h, r = (3.4, 1.0, .10) if n == "sign" else (1.5, .62, .10); sized(*((1100, 340) if n == "sign" else (480, 210)), 140, TEST); M = Mats("noon"); hour("noon"); b = principled("enamel", (.012, .075, .36), .13)[0]; b.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .8; wh = principled("line", (.90, .90, .86), .2)[0]
            def plate(nm, x, z, k, y, m): P = [(sx * (x - k) + k * math.cos(t), sz * (z - k) + k * math.sin(t)) for sx, sz, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(t0, t0 + 90, 14))]; n_ = len(P); o = mesh(nm, [(a, y_, c) for y_ in (y, y + .05) for a, c in P], [tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))] + [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)], m, None, True, 40); v = o.modifiers.new("b", "BEVEL"); v.width = .014; v.segments = 4; v.limit_method = "ANGLE"; v.angle_limit = .9
            plate("plate", w / 2, h / 2, r, 0, b); e = .085; plate("rim", w / 2 - e, h / 2 - e, r * .7, -.004, wh); plate("in", w / 2 - e - .028, h / 2 - e - .028, r * .6, -.008, b)
            for x in (-1, 1): o = ball((x * (w / 2 - e - .11), -.012, 0), .030, M.gold, 24); o.scale.y = .5
            area("sheen", (-1.4, -2.2, 1.8), (0, 0, 0), (2.6, .5), 60, (1, 1, 1)); front(w * 1.03, 0); render_still(f + ".png")
        if n == "bell": sized(420, 520, 140, TEST); M = Mats("dusk"); even = bpy.context.scene.world.node_tree.nodes["Background"]; even.inputs["Color"].default_value = (.7, .72, 1, 1); even.inputs["Strength"].default_value = .30; bell((0, 0, 0), M); far((-.8, -.7, .7), 3.0, (1, .72, .46), .06); area("strip", (.9, -.8, .1), (0, 0, -.2), (.1, .9), 14, (.8, .86, 1)); front(.52, -.20); render_still(f + ".png")
        if n == "cupola": sized(420, 420, 140, TEST); M = Mats("noon"); hour("noon"); dome(0, 0, 0, .8, M); wall(-1.0, 1.0, -.95, 1, 0, M.white, -.5); front(2.75, .72); render_still(f + ".png")
        if P[0] == "sea": sized(*((1600, 900) if wide else (900, 1600)), 110, TEST, True); S = rose.sky(); back(P[2], S); sea(P[2], 0); isles(P[2], 0); hour_ = HOUR[P[2]]; far(hour_[2], hour_[3] * .6, hour_[4], hour_[5]); cam = camera((0, 0, 26), (0, 100, 26 + (4 if wide else 9)), 30); cam.data.clip_end = 9000; I.AFTER.clear(); rich(1.12, 1.08); jpg(f)
        if P[0] == "home": sized(*((1600, 900) if wide else (900, 1600)), 160, TEST, True); M = Mats("night"); S = rose.sky(); back("night", S); village("night", M); sea("night", -15.2); isles("night", -15.2); far(HOUR["night"][2], .9, HOUR["night"][4], .05); rk = scanned("rock", "rough_plaster_03", 3.0, (.30, .29, .32), .4, .7, 1.4, (.8, .95), 1.0, .05); box("quay", (60, 6, 3), (0, -23, -15.6), M.stone, .1); [(ball((x, -25.6, -12.9), .11, M.lamp, 16), tube("lp", [(x, -25.6, -14.1), (x, -25.6, -13.0)], .035, M.iron), point((x, -25.8, -12.9), 60, (1, .56, .24), .1)) for x in np.arange(-22, 23, 4.0)]; moon((60, 900, 330), 74); cam = camera((0, -62, -12.6), (0, 0, 3.0 if not wide else -3.0), 34 if not wide else 36); cam.data.clip_end = 9000; I.AFTER.clear(); rich(1.15, 1.12); jpg(f)
        if P[0] == "open":
            sized(*((1280, 720) if wide else (720, 1280)), 32, TEST, True); bpy.context.scene.cycles.use_light_tree = False; M = Mats("noon"); S = rose.sky(); back("noon", S, 1.2); hour_ = HOUR["noon"]; far((-.80, -.60, 1.0), 4.4, hour_[4], .012); at = village("noon", M); sea("noon", -34); isles("noon", -34); B = bell(at, M, 2.0); A = [o for o in B.children if o.name.startswith(("clapper", "Sphere"))]; cam = camera((0, -26, 4), (0, 0, 2), 34 if not wide else 36); cam.data.clip_end = 9000; cam.data.dof.use_dof = False; I.AFTER.clear(); rich(1.10, 1.08); SP = rose.SPAN
            for k in range(*(SP or (0, 112))):
                g = f + "-%03d" % k
                if TEST and not SP and k % 16 and k != 111 or not TEST and os.path.exists(g + ".jpg"): continue
                t = k / 25; w = .40 * math.exp(-t * .28) * math.sin(t * 3.9 + .4); B.rotation_euler = (0, w, 0); u = ease((t - .35) / 4.0) ** .9; p0, p1 = Vector((-3.55, -1.35, 2.95)), Vector((0, -26 if not wide else -23, 6.2 if not wide else 5.6)); l0, l1 = Vector((-2.95, .9, 3.30)), Vector((0, 0, 4.2 if not wide else 2.4)); e = p0.lerp(p1, u ** 1.5) + Vector((-1.6 * math.sin(math.pi * u), 0, 1.2 * math.sin(math.pi * u))); a = l0.lerp(l1, u); cam.location = e; cam.rotation_euler = (a - e).to_track_quat("-Z", "Y").to_euler(); jpg(g); print("FRAME", k, flush=True)
        print("DONE", n, flush=True)
