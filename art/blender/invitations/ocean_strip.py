"""Palm Springs: an ocean drive after the rain, every light in it twice. The names are neon the page bends itself (_shared/neon.js).
  blender -b --python-use-system-env -P ocean_strip.py -- <scene> <out dir> [test] [f=a-b] [still]
scenes: drive-tall | drive-wide   the film: down the strip to the arch; its last frame is the still, the arch still dark
        lit-tall | lit-wide       the same place with the arch alight        late-tall | late-wide   and long after midnight
        front-a | front-b | front-c   one hotel, square on, its sign dark    front-aon …   and alight
        car   the convertible from above      hat | hat2   what a guest leaves on a seat      side   the same car going by      tree   a palm to pass in front of it all
        plate   a licence plate to write on      starter   the button that starts the engine      road   wet asphalt, one repeat      bay-tall | bay-wide   the sun going into the bay at the end of the road"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
from options import grade
from mathutils import Matrix as Mx
from bpy_extras.object_utils import world_to_camera_view as wcv
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; FR = next((a[2:] for a in ARGS if a.startswith("f=")), None); N = 100; ONLY = "still" in ARGS
HOT = [(0, (1.0, .34, .07)), (.05, (1.0, .17, .10)), (.13, (.95, .06, .24)), (.27, (.46, .035, .40)), (.50, (.13, .028, .30)), (.85, (.035, .018, .13))]
LATE = [(0, (.34, .05, .26)), (.07, (.17, .03, .24)), (.22, (.05, .02, .16)), (.6, (.012, .010, .05)), (.9, (.006, .006, .03))]
PASTEL = ((.95, .46, .50), (.36, .72, .70), (.97, .76, .46), (.78, .52, .78), (.96, .88, .76)); NEON = (((1, .05, .28), 10), ((.05, .75, 1), 8), ((1, .42, .08), 9), ((.62, .14, 1), 10), ((.10, 1, .62), 6)); M = {}


def box(name, size, loc, m, bevel=.002, rot=(0, 0, 0)):
    """a chamfered box without bpy.ops: thousands of them stay quick to make"""
    b = min(bevel, min(size) * .24); V, F, U = [], [], []; h = [q / 2 for q in size]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): V += [(sx * h[0], sy * (h[1] - b), sz * (h[2] - b)), (sx * (h[0] - b), sy * h[1], sz * (h[2] - b)), (sx * (h[0] - b), sy * (h[1] - b), sz * h[2])]
    import bmesh
    B = bmesh.new(); vs = [B.verts.new(v) for v in V]; bmesh.ops.convex_hull(B, input=vs); bmesh.ops.dissolve_limit(B, angle_limit=.02, verts=B.verts[:], edges=B.edges[:]); me = bpy.data.meshes.new(name); B.to_mesh(me); B.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; bpy.context.scene.collection.objects.link(o); return o


def tube(name, P, rad, m, cyclic=False):
    from next_six import tube as T; o = T(name, P, rad, m, cyclic); o.data.bevel_resolution = 2; return o


PROTO = {}
def again(key, fn, at, turn):
    """make it once, in a collection of its own; after that every copy is only a pointer to it"""
    sc = bpy.context.scene.collection
    if key not in PROTO:
        old = set(sc.objects); fn(); c = bpy.data.collections.new(str(key)); PROTO[key] = c
        for o in [o for o in sc.objects if o not in old]: c.objects.link(o); sc.objects.unlink(o)
    e = bpy.data.objects.new("i", None); e.instance_type = "COLLECTION"; e.instance_collection = PROTO[key]; e.location = at; e.rotation_euler = (0, 0, math.radians(turn)); sc.objects.link(e); return e


def mat(k, f):
    if k not in M: M[k] = f()
    return M[k]
def stucco(i): return mat("st%d" % i, lambda: scanned("st%d" % i, "white_stucco", 2.2, PASTEL[i], 1, 1.05, 1, (.65, .9), .5, .004))
def gas(i, on=True): return mat("n%d%d" % (i, on), lambda: glow("n%d" % i, *NEON[i]) if on else principled("dead%d" % i, (.62, .56, .60), .2)[0])
def plain(k, c, r=.5, m=0): return mat(k, lambda: principled(k, c, r, m)[0])
def drawn(k):
    """a lit window behind a thin curtain: soft folds, some rooms dimmer"""
    m = curtain(k)
    for q in m.node_tree.nodes:
        if q.type == "MAP_RANGE": hi = 1.35 if k % 3 else .42; q.inputs["To Min"].default_value = hi * .62; q.inputs["To Max"].default_value = hi
        if q.type == "TEX_WAVE": q.inputs["Scale"].default_value = 1.7; q.inputs["Distortion"].default_value = 3.2
    return m
def white(): return plain("white", (.90, .86, .80), .45)


def icon(kind, at, s, g, r=.028):
    """a little neon picture, bent in a flat plane that faces the street"""
    x, y, z = at; T = lambda P, c=False: tube("ic", [(x + a * s, y, z + b * s) for a, b in P], r, g, c); arc = lambda cx, cy, q, a0, a1, n=24: [(cx + q * math.cos(a), cy + q * math.sin(a)) for a in np.linspace(math.radians(a0), math.radians(a1), n)]
    if kind == "palm": T([(.0, -1), (.05, -.4), (.16, .15)]); [T([(.16, .15), (.16 + .5 * math.cos(a), .2 + .42 * math.sin(a) + .1), (.16 + .85 * math.cos(a), .05 + .45 * math.sin(a))]) for a in (.2, .9, 2.2, 2.95)]
    elif kind == "sun": T(arc(0, -.2, .5, 0, 180)); T([(-.95, -.2), (.95, -.2)]); [T([(.68 * math.cos(a), -.2 + .68 * math.sin(a)), (.98 * math.cos(a), -.2 + .98 * math.sin(a))]) for a in np.linspace(.35, 2.79, 6)]
    elif kind == "glass": T([(-.6, .7), (.6, .7), (0, 0), (-.6, .7)]); T([(0, 0), (0, -.8)]); T([(-.4, -.8), (.4, -.8)]); T(arc(.22, .52, .12, 0, 360), True)
    elif kind == "bird": T([(-.55, -.05), (-.2, .25), (.25, .15), (.35, -.1), (0, -.25), (-.55, -.05)]); T([(.3, .1), (.5, .35), (.32, .62), (.42, .88), (.62, .82), (.60, .62)]); T([(.05, -.25), (.02, -.95)]); T([(.12, -.22), (.30, -.55), (.05, -.62)])
    else: [T([(-.9 + i * .075, k * .32 + .13 * math.sin(i * .75)) for i in range(25)]) for k in (-1, 0, 1)]


def hotel(w, floors, col, a, b, sign="palm", style=0, on=True, seed=1, near=True):
    """a small Deco hotel in its own frame: x along the street, the street at y < 0, the pavement at z = 0"""
    q = np.random.default_rng(seed); C_, W_ = stucco(col), white(); ga, gb = gas(a, on), gas(b, on); fh, g0 = 2.9, 3.5; h = g0 + floors * fh + .5; dk = plain("dk", (.02, .02, .03), .4); wm = mat("warm", lambda: glow("warm", (1, .56, .24), 1.6))
    box("body", (w, 9, h), (0, 4.5, h / 2), C_, .55); tw = w * (.30 if style != 1 else .22); tx = 0 if style != 2 else w * .30; th = h + (1.5, 2.3, 1.0)[style]
    box("tower", (tw, .9, th - g0 + .1), (tx, -.05, (th + g0 - .1) / 2), C_ if style else W_, .22)
    for i in range(3): box("step", (tw + 1.5 + i * 1.7, .7, .42), (tx, .25, h + .85 - i * .36), W_, .08)
    for s in (-1, 0, 1): box("rib", (.13, .12, th - g0 - .5), (tx + s * tw * .28, -.55, g0 + (th - g0) / 2), W_ if style else C_, .04)
    for s in (-1, 1): tube("fin", [(tx + s * tw * .44, -.58, g0 + .4), (tx + s * tw * .44, -.58, th - .25), (tx + s * tw * .30, -.58, th + .12)], .038, ga)
    lo, hi = (-w / 2 + .5, tx - tw / 2 - .15), (tx + tw / 2 + .15, w / 2 - .5)
    for f in range(floors):
        z = g0 + f * fh
        for x0, x1 in (lo, hi):
            L = x1 - x0
            if L < 1.2: continue
            c = (x0 + x1) / 2; box("brow", (L + .3, .85, .13), (c, -.35, z + 2.42), W_, .05); tube("browneon", [(x0 - .05, -.79, z + 2.42), (x1 + .05, -.79, z + 2.42)], .032, gb if f % 2 else ga); n = max(1, int(L / 1.55)); sp = L / n
            for j in range(n):
                xx = x0 + sp * (j + .5); k = int(q.integers(9)); box("win", (sp * .74, .06, 1.42), (xx, -.02, z + 1.42), mat("win%d" % k, lambda: drawn(k)), .01)
                for s in (-1, 0, 1): box("mull", (.045, .09, 1.5), (xx + s * sp * .37, -.05, z + 1.42), W_, .008)
                for s in (-1, 0, 1): box("rail", (sp * .78, .09, .045), (xx, -.05, z + 1.42 + s * .72), W_, .008)
            if near and f == 0:                                                      # a balcony along the first floor
                box("slab", (L + .2, 1.1, .12), (c, -.55, z + .28), W_, .04); [tube("rl", [(x0 - .05, -1.06, z + zz), (x1 + .05, -1.06, z + zz)], .022, W_) for zz in (.62, .84, 1.06)]; [tube("bar", [(x, -1.06, z + .34), (x, -1.06, z + 1.06)], .018, W_) for x in np.arange(x0, x1 + .01, .8)]
    # the veranda: columns, a lit ceiling, glass doors, tables
    box("canopy", (w + .3, 2.6, .26), (0, -1.2, g0 - .22), W_, .1); [tube("cn", [(-w / 2 - .1, -2.53, g0 - .22 + dz), (w / 2 + .1, -2.53, g0 - .22 + dz)], .034, g) for dz, g in ((.05, ga), (-.07, gb))]; box("floor", (w + .2, 2.6, .22), (0, -1.2, .11), mat("terr", lambda: scanned("terr", "Travertine009", 1.6, (.92, .80, .70), .8, .8, 1, (.3, .55), .3, .003)), .04)
    for x in np.linspace(-w / 2 + .35, w / 2 - .35, 5 if w > 8 else 4): lathe("col", rounded([(0, .2), (.20, .2), (.20, .34), (.13, .42), (.13, g0 - .55), (.20, g0 - .42), (.20, g0 - .34), (0, g0 - .34)], .02), W_, 32).location = (x, -2.25, 0)
    n = max(3, int(w / 1.7)); sp = (w - .8) / n
    for j in range(n):
        xx = -w / 2 + .4 + sp * (j + .5); door = abs(xx - tx) < sp * .6; box("shop", (sp * .82, .05, 2.35), (xx, -.03, 1.45), wm if door else mat("win%d" % (j % 9), lambda: drawn(j % 9)), .01); [box("mull", (.05, .1, 2.45), (xx + s * sp * .42, -.06, 1.45), W_, .01) for s in (-1, 1)]; box("mull", (sp * .86, .1, .05), (xx, -.06, 2.05), W_, .01)
    o = area("ver", (0, -1.5, g0 - .5), (0, -1.3, 0), (w * .85, 1.2), 150, (1, .55, .26)); o.visible_camera = o.visible_glossy = False
    if near:
        for x in np.arange(-w / 2 + 1.0, w / 2 - .6, 1.7):
            if abs(x - tx) < .8: continue
            lathe("tab", rounded([(0, .22), (.20, .22), (.20, .25), (.03, .27), (.03, .92), (.36, .93), (.36, .96), (0, .96)], .006), W_, 40).location = (x, -1.55, 0); ball((x, -1.55, 1.03), .045, wm, 16)
            for s in (-1, 1): box("ch", (.38, .38, .05), (x + s * .55, -1.55, .66), dk if style else C_, .02); box("chb", (.05, .38, .46), (x + s * .75, -1.55, .92), dk if style else C_, .02); [tube("leg", [(x + s * .55 + a, -1.55 + b_, .22), (x + s * .55 + a, -1.55 + b_, .66)], .012, W_) for a in (-.16, .16) for b_ in (-.16, .16)]
        for s in (-1, 1):                                                           # clipped bushes in their boxes
            box("pl", (.95, .5, .5), (s * (w / 2 - .7), -2.75, .25), W_, .05); gr = plain("green", (.03, .10, .04), .9)
            for k in range(7): e = ball((s * (w / 2 - .7) + (k - 3) * .13, -2.75 + .08 * (-1) ** k, .62 + .05 * (k % 3)), .19, gr, 14)
    if sign: icon(sign, (tx, -.62, th - (1.35 if style != 2 else 1.1)), min(.62, tw * .36), gb)
    if on:
        for s, g in ((0, a), (1, b)): o = area("wash", (tx, -1.7, h * (.55 + .3 * s)), (tx, 0, h * (.55 + .3 * s)), (w * .9, 1.6), 70 * w / 9, NEON[g][0]); o.visible_camera = o.visible_glossy = False
    return tx, th, h


def place(fn, at, turn):
    """build something in its own frame, then set it down in the street"""
    old = set(bpy.data.objects); r = fn(); bpy.context.view_layer.update(); K = Mx.Translation(at) @ Mx.Rotation(math.radians(turn), 4, "Z")
    for o in set(bpy.data.objects) - old: o.matrix_world = K @ o.matrix_world
    return r


# ---------------------------------------------------------------- the car
def car(colour=(.86, .045, .22), full=True, lamps=True):
    """a big open car, nose towards +y, white benches for six"""
    pt, n, l, b = principled("paint" + str(colour[0]), colour, .28, .25); b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .03; ch = plain("chrome", (.86, .86, .88), .08, 1); le = mat("leather", lambda: scanned("leather", "leather_white", .5, (1.0, .97, .93), .5, 1.75, 1, (.35, .55), .5, .0012)); dk = plain("rubber", (.015, .015, .018), .7); red = mat("tail", lambda: glow("tail", (1, .03, .04), 5)); hl = mat("head", lambda: glow("head", (1, .86, .62), 12))
    W = lambda y: 1.0 * (1 - abs(y / 2.80) ** 9) ** .30 * (1 - .05 * np.clip(-y - .8, 0, 2) ** 1.3); top = lambda y: .90 + .07 * np.exp(-((y - .8) / 1.0) ** 2) - .10 * np.clip((y - 1.6) / 1.2, 0, 1) ** 2 - .10 * np.clip((-y - 1.7) / 1.1, 0, 1) ** 2; ny, nx = (900, 420) if full else (220, 90); y = np.linspace(-2.797, 2.797, ny); u = np.cos(np.linspace(math.pi, 0, nx)); u = np.sign(u) * abs(u) ** (2 / 7); Y, U = np.meshgrid(y, u, indexing="ij"); X = U * W(Y); z0 = .30; Z = z0 + (top(Y) - z0) * (1 - abs(U) ** 7) ** (1 / 3.2)
    sm = lambda a, b_, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b_ - a), 0, 1)); side = abs(X) / np.maximum(W(Y), .01); fade = 1 - sm(.93, 1.0, side)
    Z += fade * (.055 * np.exp(-((side - .84) / .10) ** 2) + sm(1.0, 2.4, -Y) * .17 * np.exp(-((side - .88) / .045) ** 2) + sm(.95, 1.3, Y) * (.030 * np.exp(-(X / .30) ** 4) + .018 * np.exp(-(X / .025) ** 2)) - sm(1.35, 1.6, -Y) * .012 * np.exp(-((abs(X) - .62) / .008) ** 2))
    d = np.maximum(abs(X) - .80, np.maximum(Y - .72, -1.42 - Y)); r_ = .16; ax, ay = np.maximum(abs(X) - (.80 - r_), 0), np.maximum(np.maximum(Y - (.72 - r_), (-1.42 + r_) - Y), 0); d = np.where((ax > 0) & (ay > 0), np.hypot(ax, ay) - r_, d); cut = sm(.008, -.022, d) if False else 1 - sm(-.022, .008, d); Z = Z * (1 - cut) + .42 * cut; Z += .02 * np.exp(-((d - .02) / .022) ** 2)
    i = np.arange(nx * ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); o = mesh("body", np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).tolist(), F.tolist(), pt, None, True, 60); o.data.materials.append(plain("carpet", (.30, .035, .08), .95)); mid = d.ravel()[F].mean(1); o.data.polygons.foreach_set("material_index", (mid < -.012).astype(np.int32)); o.data.update()
    import bmesh
    B = bmesh.new(); B.from_mesh(o.data); gone = [f for f in B.faces for c in (f.calc_center_median(),) if abs(c.x) > .72 and c.z < .80 and min(math.hypot(c.y - 1.72, c.z - .36), math.hypot(c.y + 1.62, c.z - .36)) < .43]; bmesh.ops.delete(B, geom=gone, context="FACES"); B.to_mesh(o.data); B.free()
    for y_ in (1.72, -1.62):
        box("well", (1.70, .92, .55), (0, y_, .52), dk, .01)
        for sx in (-1, 1): A = [a for a in np.linspace(-.12, math.pi + .12, 40)]; tube("lip", [(sx * float(W(y_ + .43 * math.cos(a))) * 1.003, y_ + .43 * math.cos(a), .36 + .43 * math.sin(a)) for a in A], .013, ch)
    P = [(s * float(W(t)) * 1.006 + s * .006, float(t), .66) for s, ts in ((1, np.linspace(-2.6, 2.6, 60)), (-1, np.linspace(2.6, -2.6, 60))) for t in ts]; tube("belt", P[:60], .016, ch); tube("belt", P[60:], .016, ch); tube("rim", [(x, y_, float(top(np.array(y_))) + .022) for x, y_ in [((.80 - r_) * sx + r_ * math.cos(a) * 1.02, cy + r_ * math.sin(a) * 1.02) for sx, cy, a0 in ((1, .72 - r_, 0), (-1, .72 - r_, 90), (-1, -1.42 + r_, 180), (1, -1.42 + r_, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 12))]], .013, ch, True)
    for s in (1, -1): tube("bumper", [(x, s * (2.82 - .52 * abs(x / .99) ** 6), .46) for x in np.linspace(-.99, .99, 60)], .075, ch); [ball((x, s * 2.88, .50), .085, ch, 32) for x in (-.48, .48)]
    for s in (-1, 1): e = ball((s * .72, 2.70, .72), .11, hl if lamps else ch, 32); tube("bez", [(s * .72 + .135 * math.cos(a), 2.70 + .02, .72 + .135 * math.sin(a)) for a in np.linspace(0, 6.1, 30)], .022, ch, True); e = ball((s * .86, -2.72, .92), .055, red, 24); e.scale = (.8, 1.8, 1)
    for x, y_ in ((-.88, 1.72), (.88, 1.72), (-.88, -1.62), (.88, -1.62)): lathe("tyre", rounded([(0, -.11), (.33, -.11), (.36, -.07), (.36, .07), (.33, .11), (0, .11)], .02), dk, 60).matrix_world = Mx.Translation((x, y_, .36)) @ Mx.Rotation(math.radians(90), 4, "Y"); lathe("hub", rounded([(0, .10), (.21, .10), (.19, .125), (.05, .15), (0, .15)], .01), ch, 50).matrix_world = Mx.Translation((x, y_, .36)) @ Mx.Rotation(math.radians(90 if x > 0 else -90), 4, "Y")
    if not full: box("seat", (1.5, .3, .5), (0, -.35, .75), le, .1); box("seat", (1.5, .3, .5), (0, -1.15, .75), le, .1)
    else:
        def cushion(x0, x1, y0, y1, z, h, pleats=10, lean=0):
            a, c = np.meshgrid(np.linspace(-1, 1, 260), np.linspace(-1, 1, 90)); q = (np.maximum(0, 1 - abs(a) ** 9) * np.maximum(0, 1 - abs(c) ** 5)) ** .36; zz = z + h * q * (1 - .06 * (1 - abs(np.sin(a * math.pi * pleats / 2 * (x1 - x0)))) ** 4 * (abs(c) < .80) - .10 * np.exp(-((abs(c) - .80) / .035) ** 2)) + lean * c; j = np.arange(a.size).reshape(a.shape); mesh("cushion", np.stack([((x0 + x1) / 2 + a * (x1 - x0) / 2).ravel(), ((y0 + y1) / 2 + c * (y1 - y0) / 2).ravel(), zz.ravel()], 1).tolist(), np.stack([j[:-1, :-1], j[:-1, 1:], j[1:, 1:], j[1:, :-1]], -1).reshape(-1, 4).tolist(), le, None, True, 180)
        for k, (yf, yb) in enumerate(((.20, -.30), (-.72, -1.14))):
            for t in (-1, 0, 1): cushion(t * .51 - .252, t * .51 + .252, yb, yf, .44, .24)
            cushion(-.765, .765, yb - .20, yb + .03, .46, .50, 10, -.015)
        [cushion(s * .775 - .035, s * .775 + .035, -1.36, .55, .5, .42, 2) for s in (-1, 1)]
        dash = box("dash", (1.52, .22, .20), (0, .60, .84), pt, .07); tube("dashl", [(-.74, .485, .86), (.74, .485, .86)], .008, ch); [turned(lathe("dial", rounded([(0, 0), (.06, 0), (.065, .012), (.05, .02), (0, .02)], .003), ch, 40), (-.40 + dx, .49, .86), (0, -1, .25)) for dx in (-.08, .08)]
        c = Vector((-.40, .36, .88)); D = Vector((0, -.62, .78)).normalized(); A = Vector((1, 0, 0)); B = D.cross(A); ring = lambda r0: [c + A * r0 * math.cos(a) + B * r0 * math.sin(a) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)]; tube("wheel", ring(.19), .013, plain("ivory", (.90, .82, .68), .3), True); tube("horn", ring(.11), .006, ch, True); [tube("spoke", [c - D * .03, c + A * .19 * math.cos(a) + B * .19 * math.sin(a)], .008, ch) for a in (.3, 2.84, 4.71)]; tube("colm", [c - D * .03, c - D * .3], .02, ch)
    fr = [(x, .98 - .16 * abs(x / .86) ** 2.4, .97) for x in np.linspace(-.84, .84, 30)]; tp = [(x * .93, y_ - .25, 1.36) for x, y_, z in fr]; tube("ws", tp, .016, ch); [tube("wsp", [fr[k], tp[k]], .016, ch) for k in (0, 29)]; gl, n, l, b = principled("shield", (.9, 1, 1), .0); b.inputs["Alpha"].default_value = .10; mesh("shield", fr + tp, [(k, k + 1, k + 31, k + 30) for k in range(29)], gl, None, True)


# ---------------------------------------------------------------- the street
def asphalt(shine=.55):
    """wet: black mirrors where the water lies, dark grain where it has run off"""
    m, n, l, b = principled("road", (.016, .015, .020), .12); tc = n.new("ShaderNodeTexCoord"); l.new(noise(n, l, .55, 8, tc.outputs["Object"], .02, .40, shine - .10, shine + .10), b.inputs["Roughness"]); bump_from(n, l, b, noise(n, l, 150, 3, tc.outputs["Object"]), .10, .004); return m


def arch(on):
    """steel across the road for a name to hang in: two lattice beams on two masts"""
    st, g, g2 = plain("steel", (.05, .035, .06), .35, .6), gas(0, on), gas(1, on); y = 0; X, z0, z1 = 4.45, 3.55, 7.35
    for s in (-1, 1): box("mast", (.24, .24, 8.0), (s * X, y, 4.0), st, .03); tube("mastn", [(s * (X - .02), y - .16, .5), (s * (X - .02), y - .16, 7.9)], .034, g2); ball((s * X, y, 8.12), .17, g, 24); box("foot", (.6, .6, .5), (s * X, y, .25), white(), .06)
    for z in (z0, z1):
        [tube("chord", [(-X, y + d, z + e), (X, y + d, z + e)], .035, st) for d in (-.12, .12) for e in (-.16, .16)]; k = 26
        tube("lace", [(-X + 2 * X * i / k, y - .12, z + (.16 if i % 2 else -.16)) for i in range(k + 1)], .018, st); tube("beam", [(-X + .1, y - .19, z), (X - .1, y - .19, z)], .036, g)
    box("strip", (3.9, .16, .62), (0, y - .10, z0 - .62), plain("panel", (.05, .012, .06), .4), .03); tube("se", [(sx * 1.93, y - .20, z0 - .62 + sz * .29) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .020, gas(2, on), True); [tube("hang", [(x, y, z0 - .15), (x, y, z0 - .35)], .015, st) for x in (-1.5, 1.5)]
    if on: o = area("names", (0, y - .9, 5.4), (0, y + 6, 5.4), (7, 2.6), 520, (1, .08, .30)); o.visible_camera = o.visible_glossy = False; o = area("names2", (0, y - .4, 5.2), (0, y - .6, 0), (7, 1), 420, (1, .08, .30)); o.visible_camera = o.visible_glossy = False
    return (-X + .35, X - .35, z0 + .32, z1 - .28, z0 - .62)


def street(kind, on, late=False):
    grade(LATE if late else HOT, .75 if not late else .9); mesh("road", [(-60, -80, 0), (60, -80, 0), (60, 400, 0), (-60, 400, 0)], [(0, 1, 2, 3)], asphalt(), None, False); ln = plain("line", (.85, .50, .08), .5); wl = plain("wline", (.75, .72, .70), .5); pv = mat("pave", lambda: scanned("pave", "Travertine009", 1.8, (.80, .66, .62), .7, .62, 1, (.18, .5), .3, .003))
    for i in range(-12, 40): box("dash", (.13, 2.2, .004), (0, i * 5, .002), ln, .001)
    for s in (-1, 1): box("pave", (3.6, 260, .16), (s * 7.2, 60, .08), pv, .03); box("edge", (.10, 260, .004), (s * 5.15, 60, .002), wl, .001)
    rows = {-1: [(9, 3, 0, 0, 1, "palm", 0), (8, 2, 2, 2, 0, "wave", 1), (10, 3, 1, 1, 0, "bird", 2), (8, 4, 3, 3, 1, "sun", 0), (9, 2, 4, 0, 2, "glass", 1), (9, 3, 0, 1, 0, "sun", 2), (9, 3, 1, 2, 3, "palm", 0), (9, 4, 2, 0, 1, "wave", 1), (9, 3, 3, 1, 0, "bird", 0)], 1: [(8, 2, 1, 1, 0, "sun", 1), (10, 3, 3, 0, 3, "bird", 0), (8, 3, 4, 2, 1, "glass", 2), (9, 2, 0, 0, 1, "palm", 1), (9, 4, 2, 1, 0, "wave", 0), (9, 3, 1, 3, 0, "palm", 2), (9, 2, 3, 0, 1, "sun", 1), (9, 3, 0, 2, 0, "glass", 0), (9, 4, 4, 1, 3, "bird", 1)]}
    for s in (-1, 1):
        y = -33 + (s > 0) * 2
        for i, (w, fl, c, a, b, ic, st) in enumerate(rows[s]): v = (w, fl, c, a, b, ic, st); again(v, lambda: hotel(w, fl, c, a, b, ic, st, True, i + 20 * (s > 0)), (s * 11.6, y + w / 2, .16), -90 if s > 0 else 90); y += w + 1.6
    tr = plain("trunkk", (.05, .025, .03), .8); lf = plain("leaf", (.012, .035, .03), .55)
    for i in range(12):
        for s in (-1, 1): k = (i + (s > 0)) % 3; again("palm%d" % k, lambda: palm((0, 0, 0), 8.4 + .9 * k, 2.4, lf, .30 + .25 * k, 20), (s * (5.75 + .3 * (i % 2)), -30 + i * 9.5 + (s > 0) * 4.4, .1), (180 if s > 0 else 0) + (i * 37) % 50 - 25)
    gb = mat("globe", lambda: glow("globe", (1, .66, .38), 7)); st_ = plain("steel", (.05, .035, .06), .35, .6)
    for i in range(9):
        for s in (-1, 1): p = (s * 5.62, -25 + i * 12 + (s > 0) * 6, .16); tube("lamp", [p, (p[0], p[1], 3.3)], .045, st_); ball((p[0], p[1], 3.5), .20, gb, 24); (point((p[0] - s * .4, p[1], 3.4), 60, (1, .58, .30), .2) if i < 5 else None)
    for s, y, c in ((-1, -22, (.03, .40, .42)), (1, -13, (.90, .82, .70)), (-1, -4, (.80, .30, .05)), (1, 8.5, (.03, .30, .42)), (-1, 21, (.90, .80, .66)), (1, 30, (.72, .05, .10)), (-1, 42, (.05, .30, .32))): again("car" + str(c), lambda: car(c, False, False), (s * 4.0, y, 0), 0 if s > 0 else 180)
    if not late: ball((0, 390, 24), 25, mat("sunball", lambda: glow("sunball", (1, .27, .06), 2.6)), 60); mesh("sea", [(-900, 190, .3), (900, 190, .3), (900, 1400, .3), (-900, 1400, .3)], [(0, 1, 2, 3)], plain("seaa", (.02, .01, .04), .18), None, False)
    AY = 11.5; ar = {}; place(lambda: ar.update(a=arch(on)), (0, AY, 0), 0); r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990); L, tz = 25, 3.55
    else: L, tz = 24, 4.0
    cam = camera((0, 0, .95), (0, 10, tz), L, None); cam.data.clip_end = 2500; bpy.context.view_layer.update(); x0, x1, z0, z1, zb = ar["a"]; k = 1 if kind == "tall" else 1
    def f(x, z): v = wcv(bpy.context.scene, cam, Vector((x, AY - .22, z))); return [round(v.x, 5), round(1 - v.y, 5)]
    quad = lambda a, b, c, d, s=1: [f(a, s * d), f(b, s * d), f(b, s * c), f(a, s * c)]; json.dump(dict(at=quad(x0, x1, z0, z1), board=quad(-1.86, 1.86, zb - .26, zb + .26), wet=quad(x0, x1, z0, z1, -1)), open(os.path.join(OUT, NAME + ".json"), "w"))
    aim = cam.matrix_world.copy()
    def at(i):
        t = i / (N - 1); e = 1 - (1 - t) ** 2.1; cam.location = (0, -31 * (1 - e), .95 + .25 * (1 - e)); cam.keyframe_delete if False else None
    return at


def drive(kind):
    at = street(kind, False); sc = bpy.context.scene; still = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png")
    if TEST:
        for i in (0, 35, N - 1): at(i); p = still.replace(".png", "-%02d.png" % i); render_still(p); soften(p, 1.1)
        return
    if not os.path.exists(still.replace(".png", ".jpg")): at(N - 1); render_still(still); soften(still, 1.1)
    if ONLY: return
    d = os.path.join(OUT, NAME); os.makedirs(d, exist_ok=True); a, b = map(int, FR.split("-")) if FR else (0, N - 1); sc.cycles.samples = 48; sc.cycles.adaptive_threshold = .04
    for i in range(a, b + 1):
        p = os.path.join(d, "%03d.png" % i)
        if os.path.exists(p.replace(".png", ".jpg")): continue
        at(i); render_still(p); soften(p, 1.1); os.remove(p)


def shot(kind, late=False): street(kind, True, late)(N - 1); p = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(p); soften(p, 1.1)


def front(which, on):
    """one hotel from across the road, with a sign on its roof for an hour of the day; they stand side by side on the page"""
    grade(HOT, .62); r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (400, 675) if TEST else (1180, 1990); w, c, a, b, st = dict(a=(10.6, 0, 0, 1, 0), b=(10.6, 1, 2, 0, 1), c=(10.6, 3, 1, 0, 2))[which]; hotel(w, 1, c, a, b, None, st, on, ord(which)); ga, gb = gas(a, on), gas(b, on); Z, W2, H2 = 9.75, 3.95, 1.72; stl = plain("steel", (.05, .035, .06), .35, .6)
    box("board", (W2 * 2, .26, H2 * 2), (0, -.55, Z), plain("panel", (.040, .010, .055), .35), .12); [tube("legs", [(x, -.35, 6.6), (x, -.35, Z)], .07, stl) for x in (-3, -1, 1, 3)]; [tube("brace", [(x, -.35, 6.7), (x + 2, -.35, 8.1)], .035, stl) for x in (-3, -1, 1)]
    P = lambda k: [(sx * (W2 - k - .34) + .34 * math.cos(t), -.72, Z + sz * (H2 - k - .34) + .34 * math.sin(t)) for sx, sz, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(t0, t0 + 90, 8))]; tube("bn", P(.06), .045, ga, True); tube("bn2", P(.21), .030, gb, True)
    if on: o = area("bw", (0, -2.0, Z), (0, 0, Z), (7, 2.4), 190, NEON[a][0]); o.visible_camera = o.visible_glossy = False
    mesh("road", [(-40, -60, -.16), (40, -60, -.16), (40, -3.4, -.16), (-40, -3.4, -.16)], [(0, 1, 2, 3)], asphalt(.60), None, False); box("pave", (60, 1.9, .16), (0, -3.3, -.08), mat("pave", lambda: scanned("pave", "Travertine009", 1.8, (.80, .66, .62), .7, .62, 1, (.18, .5), .3, .003)), .03); mesh("lines", [(-40, -8.6, -.155), (40, -8.6, -.155), (40, -8.45, -.155), (-40, -8.45, -.155)], [(0, 1, 2, 3)], plain("line", (.85, .50, .08), .5), None, False); box("alley", (60, 1, 5.2), (0, 2.4, 2.6), plain("alley", (.10, .03, .12), .8), .05)
    cam = camera((0, -26, 3.4), (0, 0, 4.9), 36 * 26 / 18.9, None); cam.data.clip_end = 900; bpy.context.view_layer.update(); f = lambda x, z: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(wcv(bpy.context.scene, cam, Vector((x, -.74, z)))); x, z = W2 - .36, H2 - .32; json.dump([f(-x, Z + z), f(x, Z + z), f(x, Z - z), f(-x, Z - z)], open(os.path.join(OUT, "front.json"), "w")); p = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(p); soften(p, .8)


def side():
    """going by, left to right, lit by the hotels it passes"""
    r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (700, 260) if TEST else (1700, 630); world((.42, .14, .36), .55); place(lambda: car(), (0, 0, 0), -90); catcher(); area("hotels", (0, -9, 5), (0, 0, .6), (14, 3), 1100, (1, .55, .55)); area("above", (0, 1, 6), (0, 0, 0), (8, 3), 380, (.62, .48, 1)); area("line", (0, -6, 1.6), (0, 0, .7), (12, .3), 160, (.3, .85, 1)); camera((0, -26, 3.0), (0, 0, .78), 36 * 26 / 7.0, None).data.clip_end = 100; save_()


def tree():
    r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (400, 700) if TEST else (900, 1580); world((.6, .16, .4), .5); palm((0, 0, 0), 9.2, 2.5, plain("leaf", (.012, .035, .03), .55), .5, 24); area("l", (-6, -6, 6), (0, 0, 7), (4, 6), 700, (1, .25, .45)); area("l2", (6, -5, 5), (0, 0, 7), (4, 6), 420, (.2, .7, 1)); camera((.2, -30, 5), (.2, 0, 6.0), 36 * 30 / 12.2, None).data.clip_end = 100; save_()


def starter():
    """a chrome bezel and a lit red knob"""
    evening(); over(620, 620, .15); ch = plain("chrome", (.86, .86, .88), .07, 1); lathe("bezel", rounded([(.031, .004), (.034, .016), (.046, .019), (.056, .013), (.060, 0)], .003), ch, 200); lathe("ridge", rounded([(.0605, 0), (.0605, .004), (.064, .004), (.066, 0)], .001), plain("rubber", (.015, .015, .018), .7), 120); m, n, l, b = principled("knob", (.75, .02, .06), .16); b.inputs["Coat Weight"].default_value = 1; b.inputs["Emission Color"].default_value = (1, .03, .10, 1); b.inputs["Emission Strength"].default_value = .55; lathe("knob", rounded([(0, .0165), (.014, .0170), (.026, .0215), (.0302, .018), (.0305, .004)], .003), m, 200); save_()


def bay(kind):
    """where the road ends: a great sun going down into the bay, and nothing else to look at"""
    from options import water
    grade(HOT, .85); water("bayw", (.02, .012, .05), .03, 1.6, .22, .22, .07); m, n, l, b = principled("sunm", (0, 0, 0), 1); tc = n.new("ShaderNodeTexCoord"); q = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], q.inputs[0]); ra = n.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; e[0].color = (1, .05, .17, 1); e[0].position = .30; e[1].color = (1, .50, .08, 1); e[1].position = .92; l.new(q.outputs["Z"], ra.inputs["Fac"]); l.new(ra.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.7; ball((0, 900, 95), 175 if kind == "tall" else 190, m, 120); dk = plain("shade", (.006, .006, .012), .9)
    for x, y, h, q_, le in (((-3.3, 9, 8.6, 2.4, .8), (3.7, 11, 10.4, 2.6, -1.0), (-5.2, 17, 10.5, 2.6, .5), (5.4, 19, 8.4, 2.4, -.4)) if kind == "tall" else ((-7.4, 10, 7.6, 2.5, 1.0), (7.8, 11, 8.6, 2.7, -1.2), (-11, 16, 9, 2.6, .6), (11.6, 17, 7.6, 2.5, -.4))): palm((x, y, -.2), h, q_, dk, le, 24); g = ball((x * 1.12, y, -.45), 1, dk, 40); g.scale = (2.6, 4, .75)
    r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990)
    cam = camera((0, -3.4, .9), (0, 6, 2.6 if kind == "tall" else 2.0), 27, None); cam.data.clip_end = 3000; p = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(p); soften(p, 1.0)


def over(w, h, H): r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h); d = 40; camera((0, -.001, d), (0, 0, 0), 36 * d / H, None).data.clip_end = 100
def evening(): world((.50, .34, .42), .6); area("sky", (-4.5, 3, 5), (0, 0, 0), (6, 6), 520, (1, .80, .72)); area("sky2", (4, -2, 5), (0, 0, 0), (3, 6), 240, (.66, .68, 1)); area("strip", (-1.6, 0, 7), (0, 0, 0), (.35, 9), 90, (1, .86, .80))
def catcher(): g = mesh("catch", [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], principled("c", (.02, .02, .025), .5)[0], None, False); g.is_shadow_catcher = True
def save_(): render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))


def hat(k):
    sys.argv[sys.argv.index("--") + 1] = "x"; from suitcase import boater
    evening(); over(600, 600, .46)
    if k == 1: boater((0, 0, .02), (0, 0, 30))
    else: T_ = principled("straw", (.90, .34, .27), .8)[0]; prof = [(0, .125), (.05, .124), (.082, .108), (.092, .07), (.096, .02), (.125, .012), (.17, .016), (.205, .006), (.206, .003), (.17, .012), (.12, .008), (.09, .014)]; pr = np.array(rounded(prof, .006)); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; t_ = np.linspace(0, d_[-1], 700); pr = np.stack([np.interp(t_, d_, pr[:, 0]), np.interp(t_, d_, pr[:, 1]) + .0009 * abs(np.sin(t_ * math.pi / .0062))], 1); o = lathe("sunhat", pr.tolist(), T_, 240, 180); [setattr(v, "co", (v.co.x, v.co.y, v.co.z + .018 * max(0, math.hypot(v.co.x, v.co.y) - .10) / .1 * math.sin(3 * math.atan2(v.co.y, v.co.x)))) for v in o.data.vertices]; tube("band", [(.0975 * math.cos(a), .0975 * math.sin(a), .030) for a in np.linspace(0, 6.2, 80)], .010, principled("rib", (.92, .88, .82), .5)[0], True)
    save_()


def plate():
    """pressed tin with a sunset printed on it; the page stamps the word"""
    W, H = 1600, 800; yy, xx = np.mgrid[0:H, 0:W] / H; im = np.zeros((H, W, 3)); st = [(0, (255, 96, 150)), (.45, (255, 140, 120)), (.78, (255, 196, 120)), (1, (255, 214, 150))]
    for i in range(3): im[..., i] = np.interp(yy, [s[0] for s in st], [s[1][i] for s in st])
    d = np.hypot(xx - 1.0, yy - .80); im = np.where((d < .30)[..., None], im * .35 + np.array([255, 236, 190]) * .65, im); im = Image.fromarray(im.astype(np.uint8)); dr = ImageDraw.Draw(im)
    for x, h, s in ((170, 430, 1), (290, 300, .75), (1420, 460, 1), (1310, 320, .78)):
        c = (214, 44, 104); b_ = H - 60; dr.line([(x, b_), (x + 14 * s, b_ - h * .5), (x + 34 * s, b_ - h)], fill=c, width=int(13 * s))
        for a in np.linspace(-.5, math.pi + .5, 9): t = (x + 34 * s, b_ - h); m_ = (t[0] + 70 * s * math.cos(a), t[1] - 62 * s * math.sin(a) - 12); e = (t[0] + 125 * s * math.cos(a), t[1] - 62 * s * math.sin(a) + 34 * s); dr.line([t, m_, e], fill=c, width=int(11 * s), joint="curve")
    evening(); over(1200, 620, .34); m, n, l, b = principled("tin", (1, 1, 1), .32); t = n.new("ShaderNodeTexImage"); t.image = picture("plate", im); l.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value = .7; w, h = .305, .1525; nx, ny = 420, 210; x, y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)); X, Y = x * w / 2, y * h / 2; r_ = .014; ax, ay = np.maximum(abs(X) - (w / 2 - r_), 0), np.maximum(abs(Y) - (h / 2 - r_), 0); dd = np.minimum(np.where((ax > 0) & (ay > 0), r_ - np.hypot(ax, ay), 9), np.minimum(w / 2 - abs(X), h / 2 - abs(Y))); sc = np.where((ax > 0) & (ay > 0) & (np.hypot(ax, ay) > r_), r_ / np.maximum(np.hypot(ax, ay), 1e-6), 1); X = np.sign(X) * (np.minimum(abs(X), w / 2 - r_) + ax * sc); Y = np.sign(Y) * (np.minimum(abs(Y), h / 2 - r_) + ay * sc); Z = .004 + .0030 * np.exp(-((np.maximum(dd, 0) - .0065) / .0028) ** 2); i = np.arange(nx * ny).reshape(ny, nx); mesh("plate", np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), m, np.stack([(x + 1) / 2, (y + 1) / 2], -1).reshape(-1, 2).tolist() if False else None, True, 180)
    o = bpy.data.objects["plate"]; uv = o.data.uv_layers.new(name="uv"); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi); UV = np.stack([(x.ravel() + 1) / 2, (y.ravel() + 1) / 2], 1)[vi]; uv.data.foreach_set("uv", UV.astype(np.float32).ravel()); ch = plain("chrome", (.86, .86, .88), .12, 1)
    for s in (-1, 1): lathe("bolt", rounded([(0, .004), (.0055, .004), (.005, .0075), (0, .0085)], .0005), ch, 40).location = (s * .092, .058, 0)
    save_()


def wetroad():
    evening(); over(1100, 1100, 6); bpy.context.scene.render.film_transparent = False; mesh("r", [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], asphalt(.5), None, False); save_()


if __name__ == "__main__":
    reset(540, 960, 48) if TEST else reset(1080, 1920, 256); bpy.context.scene.cycles.adaptive_threshold = .05 if TEST else .012; k, _, v = NAME.partition("-")
    {"drive": lambda: drive(v), "lit": lambda: shot(v), "late": lambda: shot(v, True), "front": lambda: front(v[0], v.endswith("on")), "car": lambda: (evening(), over(1000, 1900, 6.2), catcher(), car(), save_()), "hat": lambda: hat(1), "hat2": lambda: hat(2), "plate": plate, "road": wetroad, "side": side, "tree": tree, "starter": starter, "bay": lambda: bay(v)}[k]()
