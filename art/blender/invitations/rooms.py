"""The seating room drawn with real things, seen from straight above: three places one could really book, each by day and in the evening.
  blender -b --python-use-system-env -P rooms.py -- <lawn|barn|hall> <day|evening> <out dir> [test]
Writes <room>-<when>.png and <room>.json: where every chair and table stands (metres, the picture is 24 x 16, its middle 0, 0), for the letters that
rooms_sheet.py lays over it. The first three (a marble star, a painted rose, a lit floor) were thrown out as
"candy crush": one plain floor, white and green, real scans, soft light, nothing exactly straight. In the planner each thing would be a picture of its own, so nothing here may depend on where the tables stand."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A_ = sys.argv[sys.argv.index("--") + 1:]; ROOM, WHEN, OUT_ = A_[:3]; TEST_ = "test" in A_
from chateau_rich import *
from chateau_rich import _P
from chateau_gowns import Silks
from PIL import ImageDraw, ImageFont
from six_scenes import sky
DAY = WHEN == "day"; q = np.random.default_rng(7); W_, H_ = 24, 16; SPOTS = {"tables": [], "seats": []}; TAU = 2 * math.pi
os.makedirs(OUT_, exist_ok=True); TEX = os.path.join(OUT_, "tex"); os.makedirs(TEX, exist_ok=True)


# ------------------------------------------------------------------ building once, standing many times
def group(build, *a):
    old = set(bpy.data.objects); build(*a); c = bpy.data.collections.new(build.__name__)
    for o in [o for o in bpy.data.objects if o not in old]:
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
    return c
def stand(c, x, y, turn=0, s=1.0, z=0):
    o = bpy.data.objects.new("here", None); o.instance_type = "COLLECTION"; o.instance_collection = c; o.location = (x, y, z); o.rotation_euler.z = math.radians(turn); o.scale = (s,) * 3; col().objects.link(o); return o
def velvet(name, c):
    m, n, l, b = principled(name, c, .62); b.inputs["Sheen Weight"].default_value = .55; b.inputs["Sheen Roughness"].default_value = .35; b.inputs["Sheen Tint"].default_value = (*[min(1, v * 1.3 + .12) for v in c], 1); tc = n.new("ShaderNodeTexCoord"); bump_from(n, l, b, noise(n, l, 60, 4, tc.outputs["Object"], 0, 1), .15, .004); return m
def prism(name, pts, z0, z1, mat, bevel=.01):
    n = len(pts); o = mesh(name, [(x, y, z) for z in (z0, z1) for x, y in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, None, False)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    return o
def cloth(r, h, mat, folds=14, seed=0):
    """a round cloth: flat to the table's edge, then falling to the floor in folds that open as they fall"""
    R = [(0, 0), (r * .5, 0), (r * .97, 0), (r, .01)] + [(None, t) for t in np.linspace(.05, 1, 12)]; N = 260; V = []
    for a0, t in R:
        for j in range(N):
            a = TAU * j / N; w = math.sin(folds * a + seed) + .35 * math.sin((folds * 2 + 1) * a + seed * 2); k = a0 if a0 is not None else r + .015 + t ** .8 * (.085 + .060 * w); z = h if a0 is not None else h - .02 - t * (h - .03); V.append((k * math.cos(a), k * math.sin(a), z))
    F = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(1, len(R) - 1) for j in range(N)] + [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in (0,) for j in range(N)]; return mesh("cloth", V, F, mat, None, True, 180)
# ------------------------------------------------------------------ light
def lamp(x, y, z, k, c=(1, .74, .46), r=.25): return unseen(point((x, y, z), k, c, r))
def over(k, c, z=13, size=(22, 14)): area("over", (0, 0, z), (0, 0, 0), size, k, c); return unseen(col().objects[-1])


def drawn(name, im, metal=None, rough=.18, coat=.0):
    p = os.path.join(TEX, name + ".png"); im.save(p); m, n, l, b = principled(name, (1, 1, 1), rough); t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p); l.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .06
    if metal is not None: pm = os.path.join(TEX, name + "-gold.png"); metal.save(pm); g = n.new("ShaderNodeTexImage"); g.image = bpy.data.images.load(pm); g.image.colorspace_settings.name = "Non-Color"; l.new(g.outputs["Color"], b.inputs["Metallic"])
    return m
def laid(name, x0, x1, y0, y1, z, m): return mesh(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
def piano(M):
    """a small grand with its lid off: straight on the bass side, its long curve on the other"""
    bk = M.lacquer("ebony", (.006, .006, .008), .10); w = .76; T_ = np.linspace(0, 1, 30); B = lambda a, b, c, d: [tuple((1 - t) ** 3 * np.array(a) + 3 * (1 - t) ** 2 * t * np.array(b) + 3 * (1 - t) * t * t * np.array(c) + t ** 3 * np.array(d)) for t in T_]
    out = [(-w, -.35), (w, -.35)] + B((w, .62), (w, 1.20), (.16, 1.02), (.06, 1.62)) + B((.06, 1.62), (.0, 2.02), (-.66, 2.08), (-w, 1.72))[1:]; prism("case", out, .58, 1.0, bk, .015); inn = [(-w, .02), (w, .02)] + out[2:]; P = np.array(inn); d = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]; P = P + N * .065; wood = scanned("board", "walnut_veneer_02", .8, (.80, .56, .34), .8, 1.2, 1, (.3, .45), .1, .0003); prism("sound", [tuple(x) for x in P], .95, 1.002, wood, 0)
    def deep(x): return max([a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(P, np.roll(P, -1, 0)) if (a[0] - x) * (b[0] - x) <= 0 and abs(a[0] - b[0]) > 1e-6], default=.3)
    st = principled("st", (.62, .55, .44), .25, 1)[0]; X = np.linspace(-w * .88, w * .88, 44); [tube("s", [(x, .10, 1.012), (x, deep(x) - .07, 1.012)], .0022, st) for x in X]; rim = [(x, deep(x) - .05) for x in X]; tube("bridge", [(x, y - .10, 1.008) for x, y in rim], .012, M.old); [box("rib", (.028, deep(x) - .16, .022), (x, (deep(x) + .10) / 2, 1.012), M.old, .005) for x in (-.44, -.12, .22)]; box("damp", (w * 1.68, .05, .03), (0, .30, 1.02), bk, .004)
    box("lip", (w * 1.84, .03, .05), (0, -.345, .99), bk, .01); box("keys", (1.24, .15, .03), (0, -.23, 1.0), principled("ivory", (.93, .90, .82), .25)[0], .003); [box("bk", (.011, .092, .016), (-.60 + .0238 * (i + .97), -.20, 1.021), bk, .002) for i in range(51) if i % 7 not in (2, 6)]; [box("gap", (.0016, .15, .002), (-.62 + .0238 * i, -.23, 1.0155), bk, 0) for i in range(53)]; box("stand", (.70, .05, .16), (0, .06, 1.08), bk, .01, (-50, 0, 0)); [box("sheet", (.21, .005, .28), (s * .115, .05, 1.10), principled("paper", (.93, .90, .84), .8)[0], .001, (-50, 0, 0)) for s in (-1, 1)]; box("bench", (.78, .34, .09), (0, -.85, .48), principled("benchv", (.035, .028, .022), .45)[0], .03)
def sofa(M, m, w=2.1, d=.92):
    box("base", (w, d, .40), (0, 0, .24), m, .09); [box("cush", (w / 2 - .17, d - .28, .17), (s * (w / 4 - .07), -.10, .48), m, .075) for s in (-1, 1)]; box("bk", (w, .24, .78), (0, d / 2 - .12, .42), m, .10); [box("arm", (.22, d, .60), (s * (w / 2 - .11), 0, .32), m, .09) for s in (-1, 1)]
def curtain(x, y, L, m, along_y=True, amp=.07, z=2.2):
    n = int(L * 46); P = [(amp * math.sin(i * .62) + .02 * math.sin(i * .21), -L / 2 + L * i / n) for i in range(n + 1)]; V = [((x + a, y + b, h) if along_y else (x + b, y + a, h)) for a, b in P for h in (.02, z)]; o = mesh("curtain", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m, None, True, 180); s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = .035; return o


# ------------------------------------------------------------------ things as they are in a real place: worn, uneven, quiet
IVORY = (((.78, .76, .58), (.93, .90, .80), (.97, .96, .91)), ((.80, .78, .62), (.95, .93, .86), (.98, .97, .94)), ((.86, .70, .58), (.94, .84, .76), (.97, .92, .87)))
def quiet():
    """grey-green leaves and ivory roses, used everywhere"""
    _P["leaf"] = leaf_mat("sage", (.055, .085, .045), (.20, .26, .13)); _P["pinks"] = [veined("iv%d" % i, *c) for i, c in enumerate(IVORY)]
def linen(name, c, tile=.35): return scanned(name, "rough_linen", tile, c, .25, 1.75, .8, (.8, .95), .5, .0012)
def boards(name, asset, tile, tint, sat, val, con=1.0, rough=(.35, .6), turn=0): return scanned(name, asset, tile, tint, sat, val, con, rough, .5, .002, rot=(0, 0, turn))
def strips(x0, x1, y0, y1, w, m):
    """a boarded floor in widths, each cut from another place of the scan, so nothing repeats across the room (boards run along y)"""
    for i in range(int(math.ceil((x1 - x0) / w))): a, b = x0 + i * w, min(x1, x0 + (i + 1) * w); dx, dy = w * int(q.integers(-9, 9)) * 1.618, q.uniform(-20, 20); o = laid("strip", a + dx, b + dx, y0 + dy, y1 + dy, 0, m); o.location = (-dx, -dy, 0)
def uneven(m, scale=.35, lo=.78, hi=1.06):
    """no floor is one colour all over: wide soft patches of wear"""
    n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); src = b.inputs["Base Color"].links[0].from_socket; tc = n.new("ShaderNodeNewGeometry"); v = noise(n, l, scale, 6, tc.outputs["Position"], lo, hi); x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs["Factor"].default_value = 1; l.new(src, x.inputs["A"]); l.new(v, x.inputs["B"]); l.new(x.outputs["Result"], b.inputs["Base Color"]); return m
def drape(P, h, mat, folds=5.5, out=.10, seed=0):
    """a cloth on any shape of table: P runs round its edge; the cloth hangs to the floor in uneven folds"""
    P = np.array(P); n = len(P); d = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; S = s[-1] + np.linalg.norm(P[0] - P[-1]); f = lambda k: TAU / S * max(1, round(k * S / TAU)); w = (np.sin(s * f(folds * 2) + seed + 2.1 * np.sin(s * f(1.1) + seed)) + .5 * np.sin(s * f(folds * 3.4) + seed * 3)) * (.55 + .45 * np.sin(s * f(.9) + seed * 5)); V = []; T = [0, .03] + list(np.linspace(.1, 1, 10))
    for t in T:
        k = .012 + t ** .8 * out * (.45 + .32 * w); Q = P + N * k[:, None]; V += [(x, y, h - .004 - t * (h - .01) if t else h) for x, y in (Q if t else P)]
    mesh("drape", V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(T) - 1) for j in range(n)], mat, None, True, 180); mesh("top", [(x, y, h) for x, y in P], [tuple(range(n))], mat, None, False)
def oblong(w, d, n=40, r=.03):
    L = []
    for cx, cy, a0 in ((w / 2 - r, -d / 2 + r, -90), (w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180)): L += [(cx + r * math.cos(math.radians(a0 + 18 * i)), cy + r * math.sin(math.radians(a0 + 18 * i))) for i in range(6)]
    out = []
    for a, b in zip(L, L[1:] + L[:1]): k = max(1, int(math.dist(a, b) / .03)); out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return out
def crossback(wood, pad, x_=True):
    """a bentwood chair with a cross in its back (or a padded back), its back to -y"""
    f, b = .225, .185; seat = [(-f, .17), (-f + .05, .215), (f - .05, .215), (f, .17), (b, -.19), (b - .04, -.215), (-b + .04, -.215), (-b, -.19)]; prism("seat", seat, .43, .462, wood, .012); prism("pad", [(x * .90, y * .90) for x, y in seat], .455, .492, pad, .018)
    for s in (-1, 1): tube("leg", [(s * .20, .19, 0), (s * .195, .18, .44)], .016, wood); tube("post", [(s * .185, -.27, 0), (s * .18, -.20, .44), (s * .185, -.25, .70), (s * .175, -.30, .90)], .016, wood)
    top = [(.185 * math.sin(t) / math.sin(1), -.30 - .045 * math.cos(t * 1.4) + .008, .90 + .018 * math.cos(t * 1.5)) for t in np.linspace(-1, 1, 20)]; [tube("rail", [(x, y, z + k) for x, y, z in top], .016, wood) for k in (0, -.022)]
    if x_: [tube("x", [(s * .175, -.215, .50), (0, -.285, .70), (-s * .17, -.305, .885)], .010, wood) for s in (-1, 1)]
    else: box("bk", (.33, .045, .36), (0, -.262, .70), pad, .02, (8, 0, 0))
def place_(china, rim, napkin, steel):
    L = [lathe("pl", rounded([(0, 0), (.090, 0), (.138, .014), (.138, .017), (.088, .005), (0, .005)], .001), china, 72), lathe("sm", rounded([(0, .008), (.060, .008), (.100, .018), (.100, .021), (.058, .012), (0, .012)], .001), china, 60), tube("rim", [(.137 * math.cos(a), .137 * math.sin(a), .0165) for a in RING(60)], .0014, rim, True), box("nap", (.085, .20, .012), (.004, -.01, .024), napkin, .005, (0, 0, 5)), box("card", (.055, .085, .001), (.004, .0, .0315), china, 0, (0, 0, 7))]
    L += [box("k", (.010, .195, .003), (x, .0, .003), steel, .0015) for x in (-.185, -.165, .165, .185)]; return joined(L)
def goblet(M): return joined([lathe("g", rounded([(0, 0), (.034, 0), (.034, .002), (.004, .006), (.004, .09), (.034, .125), (.040, .17), (.034, .215), (.0325, .215), (.038, .17), (.032, .128), (0, .095)], .0008), M.crystal, 40)])
def runner(L, w, z, n, clumps, r=.085, gap=()):
    """leaves laid down a table with flowers pushed into them, thick here and thin there"""
    P, D = [], []; c = np.sort(q.uniform(-L / 2 + .2, L / 2 - .2, clumps)) if clumps else []
    for y in q.uniform(-L / 2 + .1, L / 2 - .1, n): a = q.uniform(0, TAU); P.append((q.normal(0, w), y, z + q.uniform(0, .05))); D.append((math.cos(a), math.sin(a) * 1.4, q.uniform(.05, .5)))
    leaves("runner", P, D, .105, _P["leaf"]); flowers(None, q, [(q.normal(0, w * .7), y, z + .045, r * q.uniform(.6, 1.35)) for y in c], green=3)
def posy(r, z, n=7):
    flowers(None, q, [(q.normal(0, r * .55), q.normal(0, r * .55), z + q.uniform(0, .10), r * q.uniform(.4, .75)) for _ in range(n)], green=5); P = [(q.normal(0, r * .5), q.normal(0, r * .5), z) for _ in range(90)]; leaves("sprays", P, [(p[0] + q.normal(0, .1), p[1] + q.normal(0, .1), .10) for p in P], r * .75, _P["leaf"])
def tapers(M, P, z, lit, h=.24):
    for x, y in P: lathe("stick", rounded([(0, 0), (.032, 0), (.030, .008), (.007, .018), (.006, .06), (.015, .075), (0, .075)], .001), M.old, 30).location = (x, y, z); candle(x, y, z + .07, h * q.uniform(.7, 1.1), M, .010, lit)
def votives(M, P, z, lit):
    for x, y in P: lathe("vo", rounded([(0, 0), (.030, 0), (.034, .065), (.031, .065), (.027, .005), (0, .005)], .001), M.smoke, 30).location = (x, y, z); candle(x, y, z + .004, .030, M, .022, lit)
def olive(pot, s=.56):
    for o in prop("tree_small_02", (0, 0, .42), q.uniform(0, 360), s, "tree_small_02_LOD1"): pass
    o = prop("planter_pot_clay", (0, 0, 0), 0, 2.3)[0]; lathe("earth", [(0, .42), (.25, .42)], principled("earth", (.05, .035, .025), 1)[0], 40)
def shade_tree(x, y, s, turn): return prop("tree_small_02", (x, y, 0), turn, s, "tree_small_02_LOD1")
def sit(c, x, y, a, name, k, s=1.0):
    """a chair where somebody left it"""
    stand(c, x + q.normal(0, .012), y + q.normal(0, .012), a + q.normal(0, 3.2), s); SPOTS["seats"].append((x, y, name, k))
def beside(x, y, n, step, name, c, d, along_y=True):
    for s in (-1, 1):
        for i in range(n): t = (i - (n - 1) / 2) * step; sit(c, *((x + s * d, y - t, 90 if s > 0 else -90) if along_y else (x + t, y + s * d, 180 if s > 0 else 0)), name, i + (n if s > 0 else 0))
def table_(x, y, name, n, kind): SPOTS["tables"].append((x, y, name, n, kind))
def strings(lines, r=.022, k=26, sag=.5, z=4.2):
    wire = principled("wire", (.05, .045, .04), .7)[0]; b = principled("bulb", (.95, .90, .80), .2)[0] if DAY else glow("bulb", (1, .58, .24), k * .45); me = kept(ball((0, 0, 0), r, b, 10))
    for (x0, y0), (x1, y1) in lines:
        P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z - sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 46)]; tube("wire", P, .0035, wire); [again(me, (p[0], p[1], p[2] - .03)) for p in P[1:-1]]
def common(M):
    quiet(); M.old = brass("old", (.52, .36, .17), .34, False); M.smoke = glass("smoke", (.86, .82, .74), 1.45, .05); M.steel_ = principled("steel", (.60, .57, .52), .28, 1)[0]; M.china = principled("china", (.90, .88, .83), .22)[0]; M.seat = linen("seat", (.78, .72, .62))


# ------------------------------------------------------------------ 1 · the lawn of a country house
def lawn_ground(M):
    g = scanned("turf", "leafy_grass", 2.0, (.42, .58, .24), .9, .80, .8, (.85, 1), .6, .004); uneven(g, .22, .62, 1.15); laid("turf", -14, 14, -10, 10, -.01, g); bl = [leaf_mat("bl%d" % i, a, b) for i, (a, b) in enumerate((((.055, .105, .022), (.17, .25, .065)), ((.075, .115, .030), (.24, .29, .10)), ((.040, .085, .020), (.13, .21, .055))))]; patch = []
    for v in range(3): P = [(q.normal(0, .62), q.normal(0, .62), -.008) for _ in range(1900 if TEST_ else 2600)]; D = [(q.normal(0, .55), .42 + q.normal(0, .5), q.uniform(.5, 1.0)) for _ in P]; patch.append(kept(leaves("blades", P, D, .046, bl[v], .5)))
    for i in range(25):
        for j in range(3, 17): again(patch[int(q.integers(3))], (-13.2 + 1.1 * i + q.normal(0, .25), -8.8 + 1.1 * j + q.normal(0, .25), 0), (0, 0, q.uniform(0, TAU)), (1, 1, q.uniform(.7, 1.1)))
    laid("walk", -14, 14, -8.9, -6.95, -.004, uneven(scanned("gravel", "gravel_floor_02", 1.5, (1, .95, .86), .45, 1.5, .9, (.85, 1), .9, .006), .5)); st = scanned("kerb", "Travertine009", 1.4, (.86, .82, .74), .4, 1.05, 1, (.6, .8), .5, .003); [box("kerb", (.82, .14, .07), (-13.6 + .84 * i, -6.93 + q.normal(0, .006), .0), st, .012, (0, 0, q.normal(0, .5))) for i in range(33)]
    for x, y, s, t in ((-10.9, 7.3, 1.25, 20), (-11.9, 4.9, 1.1, 130), (-9.6, 8.3, 1.1, 200), (11.0, 7.4, 1.3, 220), (11.9, 4.8, 1.05, 90), (11.5, -6.6, 1.2, 300), (-11.5, -6.7, 1.2, 60), (10.3, -7.7, 1.0, 10)): shade_tree(x, y, s, t)
    if DAY: sky("kloofendal_48d_partly_cloudy_puresky", .34, 0, False); C.sun("sun", -128, 38, 3.6, 1.6, (1, .88, .72))
    else: world((.17, .23, .38), .50); [lamp(x, y, 3.7, 70, (1, .70, .42), .6) for x in (-8.6, -4, 0, 4, 8.6) for y in (4.2, 0, -4.2)]
def lawn():
    M = Mats(); common(M); lawn_ground(M)
    # a white floor with their letters, thin and gold
    Z = 2400; im = np.ones((Z, Z, 3)) * np.array((226, 222, 213)); u = Image.fromarray((np.clip(smooth_noise((300, 300), 30, 4) * .5 + .5, 0, 1) * 255).astype(np.uint8)).resize((Z, Z), Image.BICUBIC); im *= (.955 + .06 * np.asarray(u, np.float32)[..., None] / 255); sc_ = Image.new("L", (Z, Z)); d = ImageDraw.Draw(sc_)
    for _ in range(420): a, x, y, L = q.uniform(0, 3.1), q.uniform(0, Z), q.uniform(0, Z), q.uniform(20, 170); d.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=int(q.uniform(10, 38)), width=2)
    for k in range(1, 5): d.line((Z * k / 5, 0, Z * k / 5, Z), fill=70, width=2); d.line((0, Z * k / 5, Z, Z * k / 5), fill=70, width=2)
    im *= 1 - np.asarray(sc_.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255 * .55; G = Image.new("L", (Z, Z)); d = ImageDraw.Draw(G); F_ = lambda n, s: ImageFont.truetype(os.path.join(os.path.dirname(CORM), n + ".ttf"), s); d.text((Z * .5, Z * .49), "M", font=F_("cormorant-garamond-300-normal", 620), fill=255, anchor="rm"); d.text((Z * .535, Z * .56), "T", font=F_("cormorant-garamond-300-normal", 620), fill=255, anchor="lm"); d.line((Z * .40, Z * .69, Z * .60, Z * .38), fill=255, width=4); d.ellipse((60, 60, Z - 60, Z - 60), outline=255, width=5)
    k = np.asarray(G, np.float32)[..., None] / 255; im = im * (1 - k) + np.array((176, 138, 78)) * k; m = drawn("white-floor", Image.fromarray(im.astype(np.uint8)), G, .34, .1); r = 2.75; lathe("disc", rounded([(0, 0), (r, 0), (r, .045), (0, .045)], .01), principled("edge", (.80, .78, .74), .5)[0], 180); mesh("floor", [(r * .998 * math.cos(a), r * .998 * math.sin(a), .0465) for a in RING(200)], [tuple(range(200))], m, [(.5 + .5 * math.cos(a), .5 + .5 * math.sin(a)) for a in RING(200)], False)
    white = linen("cloth", (.93, .91, .87)); pale = boards("limed", "brown_planks_09", .8, (1, .96, .90), .25, 2.3, .8); pad = linen("pad", (.90, .87, .80)); place = place_(M.china, M.old, linen("nap", (.62, .60, .50)), M.old); gb = goblet(M); L = 8.4; ch = group(lambda: crossback(pale, pad))
    def long_():
        drape(oblong(1.06, L), .75, white, 5.0, .09, q.uniform(0, 9)); runner(L, .10, .765, 620, 26, .125); tapers(M, [(q.uniform(-.13, .13), y + q.uniform(-.1, .1)) for y in np.linspace(-L / 2 + .5, L / 2 - .5, 9)], .755, not DAY); votives(M, [(q.uniform(-.22, .22), y) for y in q.uniform(-L / 2 + .2, L / 2 - .2, 14)], .755, not DAY)
        for s in (-1, 1): [(again(place, (s * .36 + q.normal(0, .006), y + q.normal(0, .008), .753), (0, 0, s * math.pi / 2 + q.normal(0, .03))), again(gb, (s * .17, y + s * .16, .753)), again(gb, (s * .22, y + s * .245, .753), (0, 0, 0), .86)) for y in (np.arange(11) - 5) * .745]
        if not DAY: [lamp(0, y, 1.25, 7, (1, .64, .32), .05) for y in (-3, -1, 1, 3)]
    for i, x in enumerate((-8.6, -5.0, 5.0, 8.6)): tb = group(long_); stand(tb, x, -.35, 180 * (i % 2)); beside(x, -.35, 11, .745, "Table %d" % (i + 1), ch, .84); table_(x, -.35, "Table %d" % (i + 1), 22, "long")
    drape([(x, y + 5.35) for x, y in oblong(2.5, .86)], .75, white, 5, .09, 2); [again(place, (s * .46, 5.52, .753), (0, 0, math.pi)) for s in (-1, 1)]; [again(gb, (s * .46 + .2, 5.36, .753)) for s in (-1, 1)]; [sit(ch, s * .46, 6.12, 180, "Sweetheart", (s + 1) // 2, 1.05) for s in (-1, 1)]; table_(0, 5.3, "Sweetheart", 2, "sweet"); flowers(M, q, [(s * (1.0 + q.normal(0, .18)), 5.05 + q.normal(0, .10), .78 - .55 * q.random(), .15 * q.uniform(.6, 1.2)) for s in (-1, 1) for _ in range(10)], green=5); tapers(M, [(-.2, 5.15), (.05, 5.1), (.22, 5.18)], .755, not DAY)
    # the gravel walk, the bar under the tree, two chairs to sit away from it all
    for o in (prop("wine_barrel_01", (x, 6.0, 0), t) for x, t in ((-8.2, 10), (-6.3, 70))): pass
    oak = boards("bartop", "brown_planks_09", 1.0, (.95, .84, .68), .6, 1.45); [box("plank", (2.9, .19, .045), (-7.25, 5.81 + .195 * i, .91), oak, .006, (0, 0, q.normal(0, .25))) for i in range(3)]; cp = coupe(M); [again(cp, (-8.3 + .125 * i, 6.10 + .12 * j, .935)) for i in range(7) for j in range(2)]; [prop("wine_bottles_01", (-6.4, 5.95, .935), 20, 1.0)]; votives(M, [(-7.1, 5.85), (-6.9, 6.12)], .935, not DAY)
    pi = group(piano, M); stand(pi, 7.7, 6.35, 100, .92)
    strings([((-13, 7.6 - 1.9 * i), (13, 7.2 - 1.9 * i)) for i in range(8)])


# ------------------------------------------------------------------ 2 · a stone barn
def barn_ground(M):
    f = uneven(boards("oldfloor", "old_wooden_floor_02", 2.9, (.96, .84, .70), .62, 1.55, 1.0, (.30, .62)), .3, .70, 1.10); strips(-12, 12, -8, 8, 1.16, f); stone_ = scanned("rubble", "rough_plaster_03", 1.5, (.80, .74, .64), .5, 1.05, 1.1, (.85, 1), 1, .012)
    for y in (-8, 8):
        x = -12.6
        while x < 12.6: w = q.uniform(.28, .62); box("stone", (w - .02, q.uniform(.40, .48), 2.4 + q.uniform(-.03, .03)), (x + w / 2, y + math.copysign(.02, y) * q.uniform(-1, 1), 1.2), stone_, .03, (0, 0, q.normal(0, .7))); x += w
    for x in (-12, 12):
        y = -8.3
        while y < 8.3: w = q.uniform(.28, .62); box("stone", (q.uniform(.40, .48), w - .02, 2.4 + q.uniform(-.03, .03)), (x + .02 * q.uniform(-1, 1), y + w / 2, 1.2), stone_, .03, (0, 0, q.normal(0, .7))); y += w
    if DAY:
        world((.62, .70, .82), .30); over(520, (1, .95, .88)); [(area("win", (-11.6, y, 3.4), (-2, y, 0), (1.9, 3.2), 620, (.96, .97, 1.0)), unseen(col().objects[-1])) for y in (-5.4, 0, 5.4)]; [(area("win", (11.6, y, 3.4), (4, y, 0), (1.9, 3.2), 260, (1, .93, .82)), unseen(col().objects[-1])) for y in (-5.4, 0, 5.4)]
    else: world((.20, .26, .42), .10); over(70, (1, .72, .46)); [lamp(x, y, 4.2, 120, (1, .68, .38), .5) for x in (-7.3, 0, 7.3) for y in (3.6, -2.2)]; strings([((-12, 7 - 2.3 * i), (12, 6.6 - 2.3 * i)) for i in range(7)], .020, 30, .3, 4.6)
def barn():
    M = Mats(); common(M); barn_ground(M)
    wl = boards("walnutt", "brown_planks_09", 1.0, (.92, .76, .58), .70, 1.25, 1.1); dark = scanned("bent", "black_walnut_veneer_01", .6, (.62, .42, .28), .8, 1.15, 1, (.35, .5), .2, .0006); pad = linen("pad", (.86, .80, .69)); ln = linen("gauze", (.84, .80, .71)); place = place_(M.china, M.china, linen("nap", (.55, .53, .47)), M.old); gb = goblet(M); ch = group(lambda: crossback(dark, pad)); L = 5.6
    dk = uneven(boards("dance", "herringbone_parquet", 2.6, (1, .88, .70), .58, 1.15, 1.2, (.22, .42)), .5); box("deck", (5.3, 5.3, .035), (0, -.25, .012), dk, .004); [box("trim", (5.44 if a else .07, .07 if a else 5.44, .04), (0 if a else s * 2.69, -.25 + (s * 2.69 if a else 0), .012), dark, .006) for a in (0, 1) for s in (-1, 1)]
    def long_():
        y = -.5
        for i in range(5): w = .2; box("plank", (w - .004, L + q.uniform(-.02, .02), .05), (-.4 + .2 * i, q.normal(0, .008), .735 + q.normal(0, .0012)), wl, .006)
        [box("end", (.98, .11, .7), (0, s * (L / 2 - .7), .35), wl, .01) for s in (-1, 1)]; n = 150; W = [(.17 + .02 * math.sin(i * .21) + .012 * math.sin(i * .57)) for i in range(n)]; V = [(s * W[i] + .035 * math.sin(i * .08) + .006 * math.sin(i * .9 + s), -L / 2 - .02 + (L + .04) * i / (n - 1), .765 + .006 * abs(math.sin(i * .33 + s * u))) for i in range(n) for s, u in ((-1, 0), (-.5, 1), (0, 2), (.5, 1), (1, 0))]; mesh("gauze", V, [(5 * i + j, 5 * i + j + 1, 5 * i + j + 6, 5 * i + j + 5) for i in range(n - 1) for j in range(4)], ln, None, True, 180)
        runner(L, .07, .78, 330, 14, .11); tapers(M, [(q.uniform(-.12, .12), y + q.uniform(-.1, .1)) for y in np.linspace(-L / 2 + .4, L / 2 - .4, 8)], .765, not DAY, .27); votives(M, [(q.uniform(-.2, .2), y) for y in q.uniform(-L / 2 + .2, L / 2 - .2, 9)], .765, not DAY)
        for s in (-1, 1): [(again(place, (s * .345 + q.normal(0, .006), y + q.normal(0, .008), .762), (0, 0, s * math.pi / 2 + q.normal(0, .03))), again(gb, (s * .20, y + s * .17, .762)), again(gb, (s * .25, y + s * .25, .762), (0, 0, 0), .86)) for y in (np.arange(7) - 3) * .76]
        if not DAY: [lamp(0, y, 1.25, 12, (1, .62, .30), .05) for y in (-2, 0, 2)]
    i = 0
    for y in (4.35, .15, -4.05):
        for x in (-7.3, 7.3): i += 1; tb = group(long_); stand(tb, x, y, 90); beside(x, y, 7, .76, "Table %d" % i, ch, .80, False); table_(x, y, "Table %d" % i, 14, "long")
    [box("plank", (2.3, .196, .05), (0, 4.95 + .2 * k, .735), wl, .006) for k in range(4)]; [again(place, (s * .46, 5.42, .762), (0, 0, math.pi)) for s in (-1, 1)]; [again(gb, (s * .46 + .2, 5.28, .762)) for s in (-1, 1)]; [sit(ch, s * .46, 6.05, 180, "Sweetheart", (s + 1) // 2, 1.05) for s in (-1, 1)]; table_(0, 5.2, "Sweetheart", 2, "sweet"); flowers(M, q, [(q.uniform(-1.05, 1.05), 4.92 + q.normal(0, .07), .78, .10 * q.uniform(.6, 1.3)) for _ in range(15)], green=6); tapers(M, [(x, 5.08) for x in (-.75, -.1, .15, .7)], .762, not DAY)
    P = [(x, 7.35 + q.normal(0, .12), .3 + q.uniform(0, 1.2)) for x in q.uniform(-1.9, 1.9, 900)]; leaves("back", P, [(q.normal(0, 1), q.normal(0, .7), q.uniform(-.1, .8)) for _ in P], .17, _P["leaf"]); flowers(M, q, [(q.normal(0, .9), 7.25 + q.normal(0, .12), q.uniform(.7, 1.5), .12 * q.uniform(.6, 1.3)) for _ in range(22)], green=4)
    wool = scanned("wool", "poly_wool_herringbone", .6, (.70, .64, .55), .4, 1.3, .9, (.9, 1), .6, .002); box("rug", (3.0, 1.9, .012), (-.1, -6.25, .004), wool, .004, (0, 0, 1)); prop("Sofa_01", (-.1, -7.05, 0), 180, 1.1); prop("ArmChair_01", (-1.75, -6.0, 0), 100, .95); prop("ArmChair_01", (1.55, -6.0, 0), -98, .95); lathe("low", rounded([(0, .38), (.38, .38), (.38, .42), (0, .42)], .01), wl, 80).location = (-.1, -6.0, 0); votives(M, [(-.2, -5.95), (.0, -6.1)], .42, not DAY)
    for x, t in ((6.1, 10), (7.5, 80), (8.9, 30)): prop("wine_barrel_01", (x, -6.9, 0), t)
    [box("plank", (3.6, .19, .05), (7.5, -7.1 + .195 * i, .90), wl, .006, (0, 0, q.normal(0, .2))) for i in range(3)]; cp = coupe(M); [again(cp, (5.95 + .125 * i, -6.98 + .12 * j, .925)) for i in range(7) for j in range(2)]; prop("wine_bottles_01", (8.3, -6.95, .925), 15); ol = [group(olive, None) for _ in range(2)]
    [stand(ol[k % 2], x, y, 77 * k, .95) for k, (x, y) in enumerate(((-11.1, 7.0), (11.1, 7.0), (-11.1, -7.0), (-2.7, 7.05), (2.7, 7.05)))]; pi = group(piano, M); stand(pi, -6.6, -6.75, 90, .92)
    if DAY: strings([((-12, 7 - 2.3 * i), (12, 6.6 - 2.3 * i)) for i in range(7)], .020, 1, .3, 4.6)


# ------------------------------------------------------------------ 3 · the bright hall of a manor
def hall_ground(M):
    strips(-12, 12, -8, 8, 1.02, uneven(boards("paleoak", "laminate_floor_02", 2.55, (1, .91, .78), .62, 1.10, 1.25, (.24, .42)), .25, .86, 1.05)); wall = principled("wall", (.84, .82, .77), .8)[0]
    for s in (-1, 1): box("wall", (25, .5, 2.6), (0, s * 8.02, 1.3), wall, .01); box("wall", (.5, 17, 2.6), (s * 12.02, 0, 1.3), wall, .01); box("skirt", (23.5, .04, .16), (0, s * 7.75, .08), wall, .008); box("skirt", (.04, 15.5, .16), (s * 11.75, 0, .08), wall, .008)
    sheer, n_, l_, bs = principled("sheer", (.93, .91, .87), .9); bs.inputs["Alpha"].default_value = .82; [curtain(-11.62, y + d, .8, sheer, True, .05, 2.6) for y in (-5.4, 0, 5.4) for d in (-1.35, 1.35)]; [curtain(11.62, y + d, .8, sheer, True, .05, 2.6) for y in (-5.4, 0, 5.4) for d in (-1.35, 1.35)]
    if DAY: world((.78, .84, .92), .42); over(330, (1, .97, .93)); [(area("win", (-11.4, y, 3.2), (-1, y, 0), (2.3, 3.6), 1150, (1, .97, .92)), unseen(col().objects[-1])) for y in (-5.4, 0, 5.4)]; [(area("win", (11.4, y, 3.2), (3, y, 0), (2.3, 3.6), 300, (.92, .96, 1)), unseen(col().objects[-1])) for y in (-5.4, 0, 5.4)]
    else: world((.22, .29, .46), .16); over(110, (1, .76, .52)); [lamp(x, y, 4.0, 120, (1, .72, .44), .5) for x in (-7.3, 0, 7.3) for y in (2.1, -2.1)]
def hall():
    M = Mats(); common(M); hall_ground(M)
    mw = scanned("honedw", "Marble012", 1.7, (.93, .91, .87), .2, 1.0, .9, (.16, .30), .05, .0004); mg = scanned("honedg", "Marble016", 1.9, (.46, .455, .44), .15, 1.15, .6, (.16, .30), .05, .0004); tiles(-2.45, 2.45, -2.65, 2.25, .7, mw, mg, .030, False); box("bed", (5.02, 5.02, .024), (0, -.2, .012), M.old, .004)
    cloth_ = linen("cloth", (.90, .87, .81)); frame_ = boards("limed", "brown_planks_09", .8, (1, .80, .58), .75, 1.15, .9); pad = linen("pad", (.82, .77, .68)); ch = group(lambda: crossback(frame_, pad, False)); place = place_(M.china, M.old, linen("nap", (.66, .68, .62)), M.old); gb = goblet(M)
    def round_():
        drape([(.90 * math.cos(a), .90 * math.sin(a)) for a in RING(190)], .75, cloth_, 4.0, .12, q.uniform(0, 9)); posy(.27, .84, 8); tapers(M, [(.36 * math.cos(a), .36 * math.sin(a)) for a in RING(3) + q.uniform(0, 2)], .753, not DAY); votives(M, [(r_ * math.cos(a), r_ * math.sin(a)) for a, r_ in zip(q.uniform(0, TAU, 5), q.uniform(.34, .46, 5))], .753, not DAY)
        for i in range(8): a = TAU * i / 8 + math.pi / 2 + q.normal(0, .012); again(place, (.70 * math.cos(a), .70 * math.sin(a), .753), (0, 0, a + math.pi / 2)); [again(gb, (r_ * math.cos(a + o), r_ * math.sin(a + o), .753), (0, 0, 0), k) for r_, o, k in ((.53, .26, 1), (.60, .36, .86))]
        DAY or lamp(0, 0, 1.3, 13, (1, .66, .36), .07)
    T = [group(round_) for _ in range(4)]; k = 0
    for y in (4.1, .0, -4.1):
        for x in (-9.3, -5.45, 5.45, 9.3):
            k += 1; n = "Table %d" % k; stand(T[int(q.integers(4))], x, y, 45 * int(q.integers(8))); table_(x, y, n, 8, "round")
            for i in range(8): a = TAU * i / 8 + math.pi / 2; sit(ch, x + 1.27 * math.cos(a), y + 1.27 * math.sin(a), math.degrees(a) + 90, n, i, 1.04)
    drape([(x, y + 5.3) for x, y in oblong(2.4, .86)], .75, cloth_, 5, .09, 2); [again(place, (s * .46, 5.47, .753), (0, 0, math.pi)) for s in (-1, 1)]; [again(gb, (s * .46 + .2, 5.32, .753)) for s in (-1, 1)]; [sit(ch, s * .46, 6.08, 180, "Sweetheart", (s + 1) // 2, 1.08) for s in (-1, 1)]; table_(0, 5.25, "Sweetheart", 2, "sweet"); flowers(M, q, [(q.uniform(-1.1, 1.1), 4.95 + q.normal(0, .06), .77, .11 * q.uniform(.6, 1.3)) for _ in range(16)], green=5); tapers(M, [(x, 5.12) for x in (-.8, -.1, .12, .75)], .753, not DAY)
    ol = [group(olive, None) for _ in range(2)]; [stand(ol[k % 2], x, y, 63 * k, 1.0) for k, (x, y) in enumerate(((-11.0, 7.1), (11.0, 7.1), (-11.0, -7.1), (11.0, -7.1), (-2.3, 6.9), (2.3, 6.9)))]; pi = group(piano, M); stand(pi, -2.2, -6.7, 90, .92)
    so = linen("sofa", (.80, .76, .68)); wool = scanned("wool", "poly_wool_herringbone", .6, (.78, .73, .64), .3, 1.35, .9, (.9, 1), .6, .002); box("rug", (3.3, 1.6, .012), (4.2, -6.92, .004), wool, .004); s_ = group(sofa, M, so, 1.9, .86); stand(s_, 4.2, -7.25, 180); lathe("low", rounded([(0, .36), (.36, .36), (.36, .40), (0, .40)], .01), mw, 80).location = (4.2, -6.42, 0); votives(M, [(4.15, -6.37), (4.32, -6.5)], .40, not DAY)
    drape([(1.75 + .55 * math.cos(a), -6.75 + .55 * math.sin(a)) for a in RING(120)], .745, cloth_, 4.5, .10, 2); ice = principled("icing", (.90, .87, .81), .5)[0]; z = .745
    for r_, h_ in ((.24, .15), (.17, .14), (.105, .13)): lathe("tier", rounded([(0, 0), (r_, 0), (r_, h_), (0, h_)], .008), ice, 96).location = (1.75, -6.75, z); z += h_
    flowers(M, q, [(1.75 + .2 * math.cos(a), -6.75 + .2 * math.sin(a), .93 + .1 * i, .055) for i, a in enumerate((.3, .8, 1.3, 1.9))], green=2)


CH = r"C:\Users\tedov\Desktop\Work\renders\chateau"; CORM = os.path.join(HERE, "..", "..", "..", "public", "og", "fonts", "cormorant-garamond-300-normal.ttf")
smooth = lambda t: t * t * (3 - 2 * t)
def develop(F):
    """the picture as a camera gives it: a little faded, a little grain, the corners darker"""
    im = np.asarray(Image.open(F).convert("RGB"), np.float32) / 255; H, W = im.shape[:2]; g = im @ np.array([.30, .59, .11], np.float32); im = g[..., None] + (im - g[..., None]) * .90; hi = np.clip(im - .80, 0, 1); im = im + gaussian_filter(hi, (W * .006, W * .006, 0)) * .35; y, x = np.mgrid[0:H, 0:W]; im *= (1 - .16 * np.clip(((x / W - .5) ** 2 + (y / H - .5) ** 2) * 2, 0, 1) ** 1.2)[..., None]; im = .018 + im * .975; im += gaussian_filter(np.random.default_rng(1).standard_normal((H, W)), .6)[..., None] * .008; Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(F)
if __name__ == "__main__":
    sc = reset(*((1080, 720, 32) if TEST_ else (2880, 1920, 96))); c = sc.cycles; c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 16; c.adaptive_threshold = .04; c.use_light_tree = True; c.sample_clamp_indirect = 6; sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = {"lawn": (.72, 1.05), "barn": (.50, 1.15), "hall": (.10, .8)}[ROOM][0 if DAY else 1]
    {"lawn": lawn, "barn": barn, "hall": hall}[ROOM](); cam = bpy.data.cameras.new("top"); cam.sensor_width = 36; cam.lens = 36 * 36 / W_; cam.clip_end = 200; o = bpy.data.objects.new("top", cam); o.location = (0, 0, 36); col().objects.link(o); sc.camera = o
    json.dump(SPOTS, open(os.path.join(OUT_, ROOM + ".json"), "w")); F_ = os.path.join(OUT_, "%s-%s%s.png" % (ROOM, WHEN, "-test" if TEST_ else "")); render_still(F_); develop(F_)
