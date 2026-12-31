"""What a French castle is made of: swept mouldings, gilded scrolls, fluted columns, silk, balustrades, tall double doors.
A wall is a function f(a, b, d): a along it, b up it, d out into the room. Everything on a wall is drawn in (a, b) and stands out by d.
Used by chateau.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bold_ideas import *
from bold_ideas import I
V3 = Vector; M4 = mathutils.Matrix
left = lambda w: (lambda a, b, d: V3((-w + d, a, b))); right = lambda w: (lambda a, b, d: V3((w - d, a, b))); far = lambda y: (lambda a, b, d: V3((a, y - d, b))); back = lambda y: (lambda a, b, d: V3((a, y + d, b))); above = lambda z: (lambda a, b, d: V3((a, b, z - d)))
OGEE = [(0, 0), (0, .016), (.010, .028), (.026, .034), (.040, .024), (.052, .014), (.064, .017), (.076, .030), (.088, .024), (.094, .008), (.096, 0)]
BEAD = [(.040, .020), (.043, .031), (.052, .036), (.061, .031), (.064, .020)]
CORNICE = [(0, 0), (.02, 0), (.02, .06), (.06, .09), (.12, .10), (.13, .16), (.20, .17), (.21, .25), (.30, .28), (.38, .36), (.42, .46), (.50, .48), (.52, .54), (.58, .56), (.60, .56), (.60, 0)]


# ---------------------------------------------------------------- mouldings
def sweep(f, path, prof, m, closed=True, k=1.0, name="mould"):
    """a profile (inwards, out of the wall) run round a path, its corners mitred"""
    P = np.asarray(path, float); n = len(P); E = np.roll(P, -1, 0) - P; E /= np.linalg.norm(E, axis=1)[:, None] + 1e-9; N = np.stack([-E[:, 1], E[:, 0]], 1); A = np.roll(N, 1, 0)
    if not closed: A[0] = N[0]; N[-1] = A[-1]
    mi = A + N; mi /= np.maximum((mi * N).sum(1), .2)[:, None]; V = [tuple(f(*(P[i] + mi[i] * o * k), d * k)) for i in range(n) for o, d in prof]; q = len(prof); F = [(i * q + j, i * q + j + 1, (i + 1) % n * q + j + 1, (i + 1) % n * q + j) for i in range(n if closed else n - 1) for j in range(q - 1)]
    return mesh(name, V, F, m, None, True, 40)
def rect(a0, a1, b0, b1, arch=0.0, n=20):
    """counter-clockwise; arch: how high its head rises over the shoulders"""
    if not arch: return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    c, h = (a0 + a1) / 2, (a1 - a0) / 2; return [(a0, b0), (a1, b0)] + [(c + h * math.cos(t), b1 - arch + arch * math.sin(t)) for t in np.linspace(0, math.pi, n)]
def slab(f, path, d, m, name="field"): return mesh(name, [tuple(f(a, b, d)) for a, b in path], [tuple(range(len(path)))], m, None, False)
def panel(f, a0, a1, b0, b1, M, arch=0.0, k=1.0, fill=None, d=.003):
    p = rect(a0, a1, b0, b1, arch); sweep(f, p, OGEE, M.white, True, k); sweep(f, p, BEAD, M.gold, True, k)
    if fill: slab(f, [(a, b) for a, b in rect(a0 + .05 * k, a1 - .05 * k, b0 + .05 * k, b1 - .05 * k, max(0, arch - .02))], d, fill)
def block(f, a0, a1, b0, b1, d0, d1, m, bevel=.01):
    p, q = f(a0, b0, d0), f(a1, b1, d1); return box("block", tuple(max(1e-4, abs(q[i] - p[i])) for i in range(3)), tuple((p + q) / 2), m, bevel)
def cornice(f, a0, a1, z, M, k=1.0):
    """along the top of a wall, z its upper edge: egg-white, a gilded bead, a row of teeth"""
    o = sweep(f, [(a1, z), (a0, z)], CORNICE, M.white, False, k, "cornice"); sweep(f, [(a1, z - .235 * k), (a0, z - .235 * k)], [(-.02, .27), (-.02, .30), (0, .315), (.02, .30), (.02, .27)], M.gold, False, k)
    L = max(1, round((a1 - a0) / (.13 * k))); w = (a1 - a0) / L; V, F = [], []
    for i in range(L):
        c = a0 + (i + .5) * w; j = len(V)
        for d in (.08 * k, .27 * k):
            for a, b in ((-.3, -.34), (.3, -.34), (.3, -.255), (-.3, -.255)): V.append(tuple(f(c + a * w, z + b * k, d)))
        F += [(j + 4, j + 5, j + 6, j + 7), (j, j + 1, j + 5, j + 4), (j + 1, j + 2, j + 6, j + 5), (j + 3, j, j + 4, j + 7)]
    mesh("teeth", V, F, M.white, None, False); return o
def skirting(f, a0, a1, M, m=None): sweep(f, [(a0, 0), (a1, 0)], [(0, 0), (0, .050), (.16, .050), (.18, .040), (.20, .042), (.235, .018), (.25, .016), (.25, 0)], m or M.white, False)


# ---------------------------------------------------------------- gilding: scrolls, shells, leaves
def taper(name, pts, R, m, seg=10, flat=1.0):
    P = [V3(p) for p in pts]; V = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = V3((0, 1, 0)); w = t.cross(u).normalized(); r = R[i]; V += [tuple(p + w * r * math.cos(a) + u * r * flat * math.sin(a)) for a in np.linspace(0, 2 * math.pi, seg, False)]
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(P) - 1) for j in range(seg)]; return mesh(name, V, F, m, None, True, 60)
def spiral(c, r0, r1, a0, a1, n=44): return [(c[0] + r * math.cos(a), 0, c[1] + r * math.sin(a)) for a, r in ((a0 + (a1 - a0) * t, r0 * (r1 / r0) ** t) for t in np.linspace(0, 1, n))]
def acanthus(at, way, L, m, w=.34, curl=.5, lobes=4):
    """a cut leaf lying in the plane, its tip curling towards you"""
    n, k = 26, 9; d = np.array((math.cos(way), math.sin(way))); s = np.array((-d[1], d[0])); V = []
    for i in range(n):
        t = i / (n - 1); half = L * w * (math.sin(math.pi * min(1, t * .92 + .08)) ** .7) * (.72 + .28 * abs(math.cos(lobes * math.pi * t))) * (1 - .15 * t)
        for j in range(k): u = j / (k - 1) * 2 - 1; p = np.array(at) + d * L * (t - curl * .22 * t ** 3) + s * half * u; V.append((p[0], -(L * (.05 + .10 * (1 - u * u) + curl * .42 * t ** 3) - L * .035 * (abs(u) < .2)), p[1] + 0))
    return mesh("leaf", V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], m, None, True, 70)
def scrolls(M):
    """four kinds of gilded ornament, about a metre wide, standing out of the plane y = 0 towards -y: crest, corner, drop, rose"""
    m = M.gold; S = {}
    def both(L): R = []; [R.append(o) for o in L]; out = joined(R); a = again(out, (0, 0, 0)); b = again(out, (0, 0, 0), s=(-1, 1, 1)); return joined([a, b])
    c = [taper("s", spiral((.30, .06), .22, .035, math.pi * 1.05, -math.pi * 1.7), np.linspace(.030, .012, 44), m), taper("s", spiral((.62, .00), .17, .025, math.pi * .95, math.pi * 3.5), np.linspace(.024, .009, 44), m), ball((.30, -.01, .06), .035, m, 16), ball((.62, -.01, .0), .028, m, 16), acanthus((.10, .06), .9, .30, m), acanthus((.46, .02), 1.0, .24, m), acanthus((.44, -.02), -1.0, .20, m), acanthus((.76, .04), .35, .26, m), acanthus((.12, -.05), -1.2, .20, m)]
    c += [taper("rib", [(.30 * math.sin(a) * t, -.05 * math.sin(math.pi * t) - .01, .02 + .40 * math.cos(a) * t) for t in np.linspace(0, 1, 14)], np.linspace(.012, .036, 14), m, 8) for a in np.radians((0, 17, 34, 51))]; S["crest"] = both(c)
    c = [taper("s", spiral((.30, .30), .30, .03, math.pi * 1.5, -math.pi * .9), np.linspace(.026, .010, 44), m), taper("s", spiral((.30, .30), .30, .10, math.pi, math.pi * 2.6), np.linspace(.024, .010, 44), m), acanthus((.05, .05), math.pi / 4, .38, m), acanthus((.30, .02), .15, .34, m), acanthus((.02, .30), math.pi / 2 - .15, .34, m), acanthus((.52, .10), .0, .26, m), acanthus((.10, .52), math.pi / 2, .26, m), ball((.30, -.01, .30), .036, m, 16)]; S["corner"] = joined(c)
    c = [acanthus((0, .02), -math.pi / 2 + a, .30 - .06 * abs(a), m) for a in (-.7, 0, .7)] + [ball((0, -.02, -.32 - i * .085), .034 - i * .005, m, 16) for i in range(5)] + [taper("s", spiral((s * .16, .06), .12, .02, math.pi * (1 if s > 0 else 0), math.pi * (1 - 2.4 * s if s > 0 else 2.4)), np.linspace(.018, .008, 44), m) for s in (1, -1)]; S["drop"] = joined(c)
    c = [acanthus((.02 * math.cos(a), .02 * math.sin(a)), a, .50, m, .30, .7) for a in np.linspace(0, 2 * math.pi, 9)[:-1]] + [acanthus((0, 0), a + .39, .32, m, .36, 1.2) for a in np.linspace(0, 2 * math.pi, 9)[:-1]] + [ball((0, -.10, 0), .07, m, 24)]; S["rose"] = joined(c); return S
def fix(me, f, a, b, s=1.0, d=.0, flip=1, turn=0.0):
    """hang an ornament on a wall"""
    o = f(a, b, d); x = (f(a + 1, b, d) - o); z = (f(a, b + 1, d) - o); y = -(f(a, b, d + 1) - o); m = M4((x, y, z)).transposed().to_4x4(); e = again(me, (0, 0, 0)); e.matrix_world = M4.Translation(o) @ m @ M4.Rotation(turn, 4, "Y") @ M4.Diagonal((s * flip, s, s, 1)); return e


# ---------------------------------------------------------------- columns, balusters
def fluted(h, r, m, n=20):
    seg = n * 8; Z = np.linspace(0, 1, 14); V = []
    for z in Z:
        R = r * (1 - .15 * z ** 1.8)
        for k in range(seg): u = (k % 8) / 8; V.append((R * (1 - .085 * math.sin(math.pi * u) ** .8) * math.cos(2 * math.pi * k / seg), R * (1 - .085 * math.sin(math.pi * u) ** .8) * math.sin(2 * math.pi * k / seg), h * z))
    return mesh("shaft", V, [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(Z) - 1) for k in range(seg)], m, None, True, 50)
def column(h, r, M, shaft=None):
    """base, fluted shaft, and a gilded capital of two rows of leaves with four scrolls; returns its mesh"""
    R = r * .85; ch = r * 2.1; L = [lathe("base", rounded([(0, 0), (r * 1.5, 0), (r * 1.5, r * .22), (r * 1.42, r * .30), (r * 1.46, r * .42), (r * 1.18, r * .52), (r * 1.16, r * .60), (r * 1.28, r * .70), (r * 1.10, r * .84), (r, r * .90), (0, r * .90)], r * .05), M.white, 64)]
    s = fluted(h - ch - r * .9, r, shaft or M.white); s.location.z = r * .9; L.append(s); z0 = h - ch; L.append(lathe("bell", rounded([(R, 0), (R * 1.12, .03 * r), (R * 1.12, .13 * r), (R, .16 * r), (R * 1.02, ch * .5), (R * 1.35, ch * .9), (0, ch * .9)], r * .03), M.gold, 48)); L[-1].location.z = z0
    leaf = kept(acanthus((0, 0), math.pi / 2, ch * .56, M.gold, .42, 1.5))
    for row, (z, n, sc, ph) in enumerate(((.14, 8, 1.0, 0), (.36, 8, 1.05, math.pi / 8))):
        for k in range(n): a = 2 * math.pi * k / n + ph; e = again(leaf, (0, 0, 0)); e.matrix_world = M4.Translation((R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), z0 + ch * z)) @ M4.Rotation(a + math.pi / 2, 4, "Z") @ M4.Diagonal((sc, sc, sc, 1)); L.append(e)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; v = taper("vol", spiral((0, 0), r * .34, r * .06, math.pi * .9, -math.pi * 2.0, 30), np.linspace(r * .085, r * .04, 30), M.gold, 8); v.matrix_world = M4.Translation((R * 1.50 * math.cos(a), R * 1.50 * math.sin(a), h - r * .62)) @ M4.Rotation(a, 4, "Z"); L.append(v)
    L.append(box("abacus", (r * 2.7, r * 2.7, r * .26), (0, 0, h - r * .13), M.white, r * .05)); return joined(L)
def baluster(h, m): return kept(lathe("bal", rounded([(0, 0), (.075, 0), (.075, .05 * h), (.05, .09 * h), (.045, .13 * h), (.080, .28 * h), (.085, .36 * h), (.060, .52 * h), (.032, .66 * h), (.030, .78 * h), (.050, .84 * h), (.040, .88 * h), (.070, .94 * h), (.070, h), (0, h)], .008), m, 28))


# ---------------------------------------------------------------- floors, silk, windows
def tiles(x0, x1, y0, y1, s, A, B, z=0.0, slant=True):
    """marble in two colours, laid on the diagonal, with a hair of a joint"""
    V, F, ix = [], [], []; g = .0035; k = s / math.sqrt(2) if slant else s; nx = int((x1 - x0) / k) + 2; ny = int((y1 - y0) / k) + 2; cx = (x0 + x1) / 2
    for i in range(-nx, nx + 1):
        for j in range(-1, ny + 1):
            if slant:
                if (i + j) % 2: continue
                x, y = cx + i * k, y0 + j * k; P = [(x, y - k + g), (x + k - g, y), (x, y + k - g), (x - k + g, y)]; c = j % 2
            else: x, y = cx + i * k, y0 + (j + .5) * k; h = k / 2 - g; P = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]; c = (i + j) % 2
            P = [(min(max(a, x0), x1), min(max(b, y0), y1)) for a, b in P]
            if max(p[0] for p in P) - min(p[0] for p in P) < 1e-4 or max(p[1] for p in P) - min(p[1] for p in P) < 1e-4: continue
            n = len(V); V += [(a, b, z) for a, b in P]; F.append((n, n + 1, n + 2, n + 3)); ix.append(c)
    o = mesh("tiles", V, F, A, None, False); o.data.materials.append(B); o.data.polygons.foreach_set("material_index", ix); j = principled("joint", (.10, .09, .08), .9)[0]; mesh("under", [(x0, y0, z - .004), (x1, y0, z - .004), (x1, y1, z - .004), (x0, y1, z - .004)], [(0, 1, 2, 3)], j, None, False); return o
def drape(f, a0, a1, b0, b1, m, side=1, tie=.36, folds=9, d=.16, M=None):
    """a silk curtain, gathered to one side by a gold cord; side: which way it is drawn"""
    nu, nv = folds * 14, 60; V = []; W = a1 - a0
    for j in range(nv):
        v = j / (nv - 1); g = math.exp(-((v - tie) / .17) ** 2); wide = 1 - .66 * g - .22 * (1 if v < tie else 0) * (1 - g)
        for i in range(nu): u = i / (nu - 1); ph = u * folds * 2 * math.pi; dep = d * (.55 + .45 * math.sin(ph + .5 * math.sin(v * 5 + u * 9))) * (1 - .35 * g) + .02 * math.sin(v * 11 + u * 23); a = (a0 + W * u * wide) if side > 0 else (a1 - W * u * wide); V.append(tuple(f(a, b0 + (b1 - b0) * v, dep + .03)))
    o = mesh("silk", V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], m, None, True, 180)
    if M: z = b0 + (b1 - b0) * tie; e = a0 if side > 0 else a1; tube("cord", [tuple(f(e + side * W * .36 * t, z + .05 * math.sin(t * math.pi) * -1, .03 + (d + .06) * math.sin(t * math.pi) ** .6)) for t in np.linspace(0, 1, 16)], .018, M.gold)
    return o
def swag(f, a0, a1, b, drop, m, n=3, d=.18):
    """silk hung in bows along the head of a window"""
    for k in range(n):
        c0, c1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; nu, nv = 30, 26; V = []
        for j in range(nv):
            v = j / (nv - 1)
            for i in range(nu): u = i / (nu - 1); s = 4 * u * (1 - u); V.append(tuple(f(c0 + (c1 - c0) * u, b - drop * v * (.25 + .75 * s), .04 + d * (.35 + .65 * s) * (.6 + .4 * math.sin(v * 22)) * (.4 + .6 * v ** .5))))
        mesh("swag", V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], m, None, True, 180)
def window(f, a0, a1, b0, b1, M, arch=None, deep=.34, cols=2, rows=5):
    """a tall glazed door in its opening: a gilded surround, white bars; the glass is left out, light needs none"""
    arch = (a1 - a0) / 2 if arch is None else arch; p = rect(a0, a1, b0, b1, arch, 28); q = len(p); V = [tuple(f(a, b, d)) for d in (0, -deep) for a, b in p]; mesh("reveal", V, [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)], M.white, None, True, 40)
    out = [(a0 - .17, b0), (a1 + .17, b0)] + [((a0 + a1) / 2 + ((a1 - a0) / 2 + .17) * math.cos(t), b1 - arch + (arch + .17) * math.sin(t)) for t in np.linspace(0, math.pi, 28)] if arch else rect(a0 - .17, a1 + .17, b0, b1 + .17)
    sweep(f, out, [(x * 1.8, y * 1.8) for x, y in OGEE], M.white); sweep(f, out, [(x * 1.8, y * 1.8) for x, y in BEAD], M.gold); c = (a0 + a1) / 2; top = lambda a: b1 - arch + arch * math.sqrt(max(0, 1 - ((a - c) / ((a1 - a0) / 2)) ** 2)) if arch else b1; dd = -deep * .72
    for i in range(cols + 1): a = a0 + (a1 - a0) * i / cols; a = min(max(a, a0 + .035), a1 - .035); block(f, a - (.035 if i in (0, cols) or cols == 2 else .018), a + (.035 if i in (0, cols) or cols == 2 else .018), b0, top(a), dd - .03, dd + .03, M.white, .006)
    for i in range(1, 2 * cols, 2): a = a0 + (a1 - a0) * i / (2 * cols); block(f, a - .014, a + .014, b0, top(a), dd - .018, dd + .018, M.white, .004)
    for j in range(rows + 1): b = b0 + .04 + (b1 - arch - b0) * j / rows; block(f, a0, a1, b - (.03 if j in (0, rows) else .014), b + (.03 if j in (0, rows) else .014), dd - .02, dd + .02, M.white, .004)
def opened(f, a0, a1, h, holes, m, t=.34):
    """a wall from a0 to a1 with arched or square holes in it: (a0, a1, b0, b1, arch)"""
    x = a0
    for h0, h1, b0, b1, arch in sorted(holes) + [(a1, a1, 0, 0, 0)]:
        if h0 > x + 1e-4: mesh("wall", [tuple(f(*p)) for p in ((x, 0, 0), (h0, 0, 0), (h0, h, 0), (x, h, 0))], [(0, 1, 2, 3)], m, None, False)
        if h1 > h0:
            if b0 > 0: mesh("wall", [tuple(f(*p)) for p in ((h0, 0, 0), (h1, 0, 0), (h1, b0, 0), (h0, b0, 0))], [(0, 1, 2, 3)], m, None, False)
            c, r = (h0 + h1) / 2, (h1 - h0) / 2; T = np.linspace(math.pi, 0, 29) if arch else (math.pi, 0); A = [(c + r * math.cos(t_), b1 - arch + arch * math.sin(t_)) for t_ in T]; V = [tuple(f(a, b, 0)) for a, b in A] + [tuple(f(a, h, 0)) for a, b in A]; n = len(A); mesh("wall", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, None, False)
        x = h1


# ---------------------------------------------------------------- the great doors
DW, DH = 1.16, 4.05                                                        # one leaf
FIELD = (.10, 1.52, 3.42)                                                  # what is written stands here: from .10 off the hinge to the seam, between these heights
def doors(Y, M, face, S, stile=None):
    """a pair of doors in the wall at Y, seen from the near side; returns the two hinges to turn"""
    f = far(Y); H = []; stile = stile or M.white
    for p, k, m in ((OGEE, 2.6, stile), (BEAD, 2.6, M.gold)): sweep(f, [(-DW - .26, 0), (-DW - .26, DH + .26), (DW + .26, DH + .26), (DW + .26, 0)][::-1], p, m, False, k)
    for s in (-1, 1): block(f, s * (DW + .26), s * DW, 0, DH + .26, -.30, .0, stile, .004)
    block(f, -DW, DW, DH, DH + .26, -.30, 0, stile, .004); fix(S["crest"], f, 0, DH + .40, .95, .07)
    for s in (-1, 1):
        h = bpy.data.objects.new("hinge", None); col().objects.link(h); h.location = (s * DW, Y + .06, 0); before = set(bpy.data.objects); g = lambda a, b, d: V3((-s * a, -d, b)); g2 = lambda a, b, d: V3((-s * a, .07 + d, b)); W = DW - .003
        box("leaf", (W, .07, DH - .02), (-s * W / 2, .035, DH / 2), stile, .004)
        for q in (g, g2):
            for b0, b1, sm in ((.14, .92, 1), (3.56, DH - .12, 0)): sweep(q, rect(.10, W - .07, b0, b1), OGEE, stile, True, .8); sweep(q, rect(.10, W - .07, b0, b1), BEAD, M.gold, True, .8); slab(q, rect(.15, W - .12, b0 + .05, b1 - .05), .003, face)
            fix(S["rose"], q, W / 2 + .015, .53, .44, .012); fix(S["drop"], q, W / 2 + .015, 3.80, .32, .012, 1, math.pi / 2)
            # the field runs on across the seam: the two together are one great tablet
            p = [(W, FIELD[1]), (.10, FIELD[1]), (.10, FIELD[2]), (W, FIELD[2])][::-1]; sweep(q, p, OGEE, stile, False, 1.0); sweep(q, p, BEAD, M.gold, False, 1.0); slab(q, rect(.15, W, FIELD[1] + .05, FIELD[2] - .05), .003, face)
            fix(S["corner"], q, .19, FIELD[1] + .09, .26, .010); fix(S["corner"], q, .19, FIELD[2] - .09, .26, .010, 1, math.pi / 2)
            block(q, .12, W - .08, 1.02, 1.42, 0, .010, stile, .004); lv = tube("lever", [tuple(q(W - .10, 1.20, .0)), tuple(q(W - .10, 1.20, .055)), tuple(q(W - .14, 1.205, .07)), tuple(q(W - .25, 1.19, .07))], .012, M.gold); fix(S["drop"], q, W - .10, 1.24, .20, .006)
        for o in set(bpy.data.objects) - before: o.parent = h
        H.append((h, s))
    return H
def swing(H, k):
    """k: 0 shut to 1 wide open, away from you"""
    for h, s in H: h.rotation_euler = (0, 0, s * -math.radians(96) * k)


# ---------------------------------------------------------------- props, light
_P = {}
def prop(name, loc, turn=0.0, s=1.0, only=None, mat=None):
    """a scanned thing from the library, as many times as needed; turn in degrees"""
    key = (name, only)
    if key not in _P:
        with bpy.data.libraries.load(os.path.join(C.LIBRARY, "models", name, name + "_2k.blend")) as (a, b): b.objects = a.objects
        O_ = [o for o in b.objects if o and o.type == "MESH" and "stash" not in o.name.lower() and (only is None or only in o.name)]; [col().objects.link(o) for o in O_]; bpy.context.view_layer.update(); _P[key] = [(o.data, o.matrix_world.copy()) for o in O_]; [bpy.data.objects.remove(o) for o in b.objects if o]
    out = []
    for me, m in _P[key]: e = again(me, (0, 0, 0)); e.matrix_world = M4.Translation(loc) @ M4.Rotation(math.radians(turn), 4, "Z") @ (M4.Scale(s, 4) if np.isscalar(s) else M4.Diagonal((*s, 1))) @ m; out.append(e)
    return out
def unseen(o): o.visible_camera = o.visible_glossy = False; return o
def panes(loc, target, size, k, c): area("day", loc, target, size, k, c); return unseen(bpy.context.scene.collection.objects[-1])
def crystal(M, tiers=((.95, 0, 16), (.70, .42, 12), (.42, .80, 8)), drop=1.15):
    """a chandelier of cut glass: gilded hoops, strings of drops, a candle over every arm; returns (mesh, where its flames stand)"""
    L, F = [], []; oc = lambda r, h: mesh("cut", [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 7)[:-1]] + [(0, 0, h), (0, 0, -h * 1.5)], [(i, (i + 1) % 6, 6) for i in range(6)] + [((i + 1) % 6, i, 7) for i in range(6)], M.cut, None, False); bead, tear = kept(oc(.016, .016)), kept(oc(.024, .038))
    def string(a, b, sag, n): a, b = V3(a), V3(b); [L.append(again(bead, a.lerp(b, t) - V3((0, 0, sag * 4 * t * (1 - t))))) for t in np.linspace(0, 1, n)]
    L.append(lathe("stem", rounded([(0, -.35), (.05, -.33), (.09, -.22), (.04, -.12), (.06, 0), (.10, .10), (.05, .22), (.04, .55), (.09, .66), (.05, .78), (.03, 1.2), (.06, 1.28), (.02, 1.36), (.02, 1.9)], .01), M.gold, 40))
    for R, z, n in tiers:
        L.append(tube("hoop", [(R * math.cos(a), R * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 80)[:-1]], .016, M.gold, True)); L.append(tube("hoop", [(R * .97 * math.cos(a), R * .97 * math.sin(a), z - .07) for a in np.linspace(0, 2 * math.pi, 80)[:-1]], .009, M.gold, True))
        for k in range(n):
            a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); L.append(tube("arm", [(.05 * c, .05 * s, z + .05), (R * .45 * c, R * .45 * s, z - .10), (R * .85 * c, R * .85 * s, z - .06), (R * c, R * s, z + .03)], .010, M.gold)); L.append(lathe("cup", [(0, 0), (.05, .015), (.028, .03), (.026, .05), (0, .05)], M.gold, 16)); L[-1].location = (R * c, R * s, z + .02); L.append(lathe("wax", [(0, 0), (.013, 0), (.013, .13), (0, .132)], M.wax, 12)); L[-1].location = (R * c, R * s, z + .06); F.append((R * c, R * s, z + .225))
            b = 2 * math.pi * (k + 1) / n; string((R * c, R * s, z), (R * math.cos(b), R * math.sin(b), z), .10 * R + .03, 13)
        for k in range(n * 3): a = 2 * math.pi * k / (n * 3); L.append(again(tear, (R * math.cos(a), R * math.sin(a), z - .125), (0, 0, a)))
    top = 1.25
    for k in range(16): a = 2 * math.pi * k / 16; string((.03 * math.cos(a), .03 * math.sin(a), top), (tiers[-1][0] * math.cos(a), tiers[-1][0] * math.sin(a), tiers[-1][1]), .10, 26)
    for k in range(24): a = 2 * math.pi * k / 24; string((tiers[0][0] * .97 * math.cos(a), tiers[0][0] * .97 * math.sin(a), -.07), (.05 * math.cos(a), .05 * math.sin(a), -.42), .20, 30)
    L.append(again(tear, (0, 0, -.50), (0, 0, 0), 2.2)); return joined(L), F
def hang(ch, at, s, M, k=0):
    """a chandelier at its height, every flame lit; k: the watts of its glow"""
    me, F = ch; again(me, at, (0, 0, .2), s); fl = _P.get("flame") or kept(lathe("flame", [(0, -.012), (.006, 0), (.0075, .010), (.004, .030), (0, .045)], M.flame, 12)); _P["flame"] = fl; [again(fl, V3(at) + mathutils.Matrix.Rotation(.2, 3, "Z") @ V3(p) * s, (0, 0, 0), s * 1.25) for p in F]
    if k: R = max(math.hypot(p[0], p[1]) for p in F) * s * .7; [unseen(point((at[0] + R * math.cos(a), at[1] + R * math.sin(a), at[2] + .35 * s), k / 4, (1, .70, .40), .16 * s)) for a in (.8, 2.37, 3.94, 5.5)]
SILK = (.60, .80)                                                         # the scan: how rough its flowers are, and its ground
class Mats:
    def __init__(s):
        s.white = scanned("white", "white_plaster_02", 1.6, (.93, .89, .81), .25, 1.10, .35, (.30, .46), .12, .0006); s.gold = brass("gild", (1.0, .69, .29), .20, False); n, l = s.gold.node_tree.nodes, s.gold.node_tree.links; b = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord"); l.new(noise(n, l, 38, 4, tc.outputs["Object"], .12, .34), b.inputs["Roughness"])
        s.ceil = scanned("ceiling", "white_plaster_02", 1.6, (.97, .92, .82), .25, 1.10, .35, (.40, .6), .12, .0006); cb = s.ceil.node_tree.nodes["Principled BSDF"]; cb.inputs["Emission Color"].default_value = (1, .90, .76, 1); cb.inputs["Emission Strength"].default_value = .16
        s.marble = scanned("marble", "Marble012", 2.4, (1, .98, .94), .3, 1.05, 1, (.06, .14), .05, .0004); s.black = scanned("black", "Marble016", 2.0, (.30, .31, .34), .5, .55, 1.2, (.05, .12), .05, .0004); s.cut = glass("cut", (1, 1, 1), 1.55, 0); s.wax = principled("wax", (.95, .90, .78), .5)[0]; s.flame = glow("flame", (1, .56, .18), 26); s.iron = principled("iron", (.03, .03, .035), .4, .8)[0]
        s.satin = principled("satin", (.93, .90, .84), .38)[0]; s.crystal = glass("crystal", (1, 1, 1), 1.45, 0); s.wine, n, l, b = principled("wine", (1.0, .62, .16), .05); b.inputs["Transmission Weight"].default_value = .5; b.inputs["Emission Color"].default_value = (1, .60, .16, 1); b.inputs["Emission Strength"].default_value = .22; s.bark = principled("bark", (.16, .10, .06), .9)[0]; s.citrus = leaf_mat("citrus", (.02, .12, .025), (.14, .32, .05)); s.shade = principled("shade", (.008, .03, .008), 1)[0]; s.orange = principled("orange", (1.0, .26, .01), .42)[0]; s.paint = principled("tub", (.86, .88, .84), .4)[0]; s.panel = principled("tubin", (.42, .55, .47), .4)[0]
        s.walnut = scanned("walnut", "black_walnut_veneer_01", 1.3, (.185, .118, .080), .85, .95, 1.1, (.22, .38), .25, .0006); s.mirror = principled("mirror", (.93, .94, .95), .015, 1.0)[0]; s.pool = principled("pool", (.004, .05, .10), .02)[0]
    def night_ceiling(s):
        """deep blue, dusted with gold"""
        m, n, l, b = principled("vaultnight", (.02, .05, .20), .6); tc = n.new("ShaderNodeTexCoord"); r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (.016, .040, .19, 1); r.color_ramp.elements[1].color = (.040, .085, .30, 1); l.new(noise(n, l, .5, 3, tc.outputs["Object"], 0, 1), r.inputs[0])
        v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 2.6; l.new(tc.outputs["Object"], v.inputs["Vector"]); c = n.new("ShaderNodeMapRange"); c.inputs["From Min"].default_value, c.inputs["From Max"].default_value = .10, .07; l.new(v.outputs["Distance"], c.inputs["Value"]); x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; l.new(c.outputs["Result"], x.inputs["Factor"]); l.new(r.outputs[0], x.inputs["A"]); x.inputs["B"].default_value = (1, .70, .30, 1); l.new(x.outputs["Result"], b.inputs["Base Color"]); l.new(c.outputs["Result"], b.inputs["Metallic"]); e = n.new("ShaderNodeMath"); e.operation = "MULTIPLY"; e.inputs[1].default_value = .35; l.new(c.outputs["Result"], e.inputs[0]); b.inputs["Emission Color"].default_value = (1, .66, .28, 1); l.new(e.outputs[0], b.inputs["Emission Strength"]); return m
    def silk(s, name, c, tile=1.15, pattern="floral_jacquard", k=1.0):
        """woven silk: the scan's own colour is nearly black, its pattern lies in how it shines, so ground and flower are dyed apart"""
        m, n, l, b = principled(name, c, .5); tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile,) * 3; l.new(tc.outputs["Object"], mp.inputs["Vector"]); t = C.scan_tex(n, l, pattern, "rough", mp.outputs["Vector"]); r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = SILK; l.new(t.outputs["Color"], r.inputs["Value"])
        x = n.new("ShaderNodeValToRGB"); e = x.color_ramp.elements; e[0].color = (*[min(1, v * 1.25 * k + .012) for v in c], 1); e[1].color = (*[v * .42 * k for v in c], 1); l.new(r.outputs["Result"], x.inputs[0]); l.new(x.outputs[0], b.inputs["Base Color"]); q = n.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = .30, .62; l.new(r.outputs["Result"], q.inputs["Value"]); l.new(q.outputs["Result"], b.inputs["Roughness"]); b.inputs["Sheen Weight"].default_value = .10; b.inputs["Sheen Roughness"].default_value = .4; return m
    def lacquer(s, name, c, r=.22): m, n, l, b = principled(name, c, r); b.inputs["Coat Weight"].default_value = .5; b.inputs["Coat Roughness"].default_value = .12; return m


# ---------------------------------------------------------------- what the rooms are furnished with
def vault(y0, y1, w, z0, rise, m, n=48, end=None):
    """a round ceiling over the room, springing from the top of its walls; returns the way over it, for ribs"""
    A = [(w * math.cos(t), z0 + rise * math.sin(t)) for t in np.linspace(0, math.pi, n)]; mesh("vault", [(x, y, z) for y in (y0, y1) for x, z in A], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, None, True, 180)
    for y, f in ((y0, back(y0)), (y1, far(y1))): mesh("lunette", [tuple(f(x, z, 0)) for x, z in A], [tuple(range(n))], end or m, None, False)
    return A
def ribs(A, Y, M, k=1.0):
    """gilded bands across a vault"""
    for y in Y:
        for d0, d1, wd, m in ((0, .06, .20, M.white), (.05, .085, .055, M.gold)):
            V = []; c = np.array((0, A[0][1])); [V.extend([(c[0] + (x - c[0]) * (1 - q), y + s * wd * k, c[1] + (z - c[1]) * (1 - q)) for s, q in ((-1, 0), (-1, d1 / 3), (1, d1 / 3), (1, 0))]) for x, z in A]; mesh("rib", V, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(len(A) - 1) for j in range(3)], m, None, True, 30)
def painting(f, a, b, w, h, src, M, S, box_=(0, 0, 1, 1)):
    """one of our own pictures, turned to oil, in a carved and gilded frame"""
    im = Image.open(src).convert("RGB"); W, H = im.size; im = im.crop((int(W * box_[0]), int(H * box_[1]), int(W * box_[2]), int(H * box_[3]))); W, H = im.size; r = w / h; c = (W, W / r) if W / H < r else (H * r, H); im = im.crop((int((W - c[0]) / 2), int((H - c[1]) / 2), int((W + c[0]) / 2), int((H + c[1]) / 2))).resize((700, int(700 / r)), Image.LANCZOS).filter(ImageFilter.MedianFilter(3)); g = np.asarray(im, np.float32) / 255; g = np.clip(g ** 1.35 * np.array((1.0, .93, .80)) * .92, 0, 1); nm = "oil%d" % len(_P); _P[nm] = 1
    m, n, l, bs = principled(nm, (1, 1, 1), .32); t = n.new("ShaderNodeTexImage"); t.image = picture(nm, Image.fromarray((g * 255).astype(np.uint8))); l.new(t.outputs["Color"], bs.inputs["Base Color"]); tc = n.new("ShaderNodeTexCoord"); bump_from(n, l, bs, noise(n, l, 90, 6, tc.outputs["Object"]), .25, .002); bs.inputs["Coat Weight"].default_value = .4
    P = [(a - w / 2, b - h / 2), (a + w / 2, b - h / 2), (a + w / 2, b + h / 2), (a - w / 2, b + h / 2)]; flip = (f(1, 0, 0) - f(0, 0, 0)).cross(f(0, 1, 0) - f(0, 0, 0)).dot(f(0, 0, 1) - f(0, 0, 0)) < 0; U = [(0, 0), (1, 0), (1, 1), (0, 1)]; U = [(1 - u, v) for u, v in U] if flip else U; mesh("canvas", [tuple(f(x, y, .035)) for x, y in P], [(0, 1, 2, 3)], m, U, False)
    o = .16; q = rect(a - w / 2 - o, a + w / 2 + o, b - h / 2 - o, b + h / 2 + o); sweep(f, q, [(0, 0), (0, .05), (.02, .085), (.05, .10), (.08, .085), (.095, .055), (.115, .05), (.13, .07), (.15, .065), (.165, .035), (.175, .03)], M.gold); sweep(f, q, [(0, .06), (-.02, .03), (-.02, 0)], M.gold)
    for sx, sy, tn in ((0, 0, 0), (1, 0, 1), (1, 1, 2), (0, 1, 3)): fix(S["corner"], f, q[0][0] + sx * (w + 2 * o) + (.03 if not sx else -.03), q[0][1] + sy * (h + 2 * o) + (.03 if not sy else -.03), .46, .085, 1, -tn * math.pi / 2)
    fix(S["crest"], f, a, b + h / 2 + o + .03, .52, .08); fix(S["crest"], f, a, b - h / 2 - o - .02, .36, .08, 1, math.pi)
def candle(x, y, z, h, M, r=.014, flame=True):
    if "wax" not in _P: _P["wax"] = kept(lathe("wax", rounded([(0, 0), (1, 0), (1, 1), (.5, .985), (0, .97)], .04), M.wax, 24)); _P["flame"] = _P.get("flame") or kept(lathe("flame", [(0, -.012), (.006, 0), (.0075, .010), (.004, .030), (0, .045)], M.flame, 12))
    again(_P["wax"], (x, y, z), (0, 0, 0), (r, r, h)); flame and again(_P["flame"], (x, y, z + h + .008), (0, 0, 0), 1.0 + .3 * math.sin(x * 9 + y * 5))
def glow_at(p, k, c=(1, .74, .46), r=.05): return unseen(point(p, k, c, r))
def sconce(f, a, b, M, S, k=14, lamps=True):
    """a gilded bracket with three candles"""
    fix(S["drop"], f, a, b, .75, .01); fix(S["crest"], f, a, b + .02, .26, .02)
    for i, x in enumerate((-.17, 0, .17)):
        z = b + .10 + (.10 if not i - 1 else 0); d = .20 + (.05 if not i - 1 else 0); tube("arm", [tuple(f(a, b - .10, .03)), tuple(f(a + x * .5, b - .16, .12)), tuple(f(a + x, b - .06, d)), tuple(f(a + x, z, d))], .011, M.gold); o = lathe("pan", [(0, 0), (.045, .012), (.05, .025), (0, .02)], M.gold, 24); p = f(a + x, z, d); o.location = p; candle(p.x, p.y, p.z + .015, .16, M, .012, lamps)
    if lamps: glow_at(f(a, b + .42, .30), k)
def chair(M):
    """a small gilded chair with a white cushion, its back to -y"""
    if "chair" in _P: return _P["chair"]
    g, L = M.gold, []; t = lambda *P, r=.0125: L.append(tube("t", [tuple(p) for p in P], r, g))
    for s in (-1, 1): t((s * .19, .18, 0), (s * .185, .175, .45)); t((s * .185, -.21, 0), (s * .18, -.18, .45), (s * .175, -.21, .92)); t((s * .188, .175, .16), (s * .182, -.19, .16), r=.008); L.append(ball((s * .175, -.211, .935), .018, g, 14))
    for z, r in ((.90, .013), (.80, .009), (.56, .010)): t((-.178, -.207 + (.92 - z) * .06, z), (.178, -.207 + (.92 - z) * .06, z), r=r)
    for x in np.linspace(-.13, .13, 6): t((x, -.186, .56), (x, -.20, .80), r=.0065)
    for y in (.176, -.18): t((-.185, y, .16), (.185, y, .16), r=.008)
    L.append(box("seat", (.40, .39, .03), (0, 0, .455), g, .01)); L.append(box("cushion", (.375, .365, .055), (0, 0, .497), M.satin, .026)); _P["chair"] = joined(L); return _P["chair"]
def coupe(M, h=.13, r=.047, full=True):
    """a champagne saucer, with what is in it"""
    L = [lathe("c", rounded([(0, 0), (r * .72, 0), (r * .70, .003), (.005, .008), (.0035, .02), (.0035, h * .60), (.008, h * .64), (r * .8, h * .76), (r, h), (r * .965, h), (r * .77, h * .785), (.006, h * .665), (0, h * .66)], .0008), M.crystal, 40)]
    if full: L.append(lathe("w", [(0, h * .672), (.006, h * .675), (r * .755, h * .79), (r * .90, h * .905), (0, h * .905)], M.wine, 40))
    return joined(L)
def orange_tree(M, q, r=.58, stem=1.05):
    L = [tube("trunk", [(0, 0, .5), (.02, 0, .9), (-.01, .01, .6 + stem)], .035, M.bark)]; P, D = [], []
    for _ in range(1500): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); k = r * q.uniform(.72, 1.0) * (1 + .06 * math.sin(d[0] * 7 + d[2] * 5)); P.append((d[0] * k, d[1] * k, .62 + stem + r * .8 + d[2] * k)); D.append(tuple(d + q.normal(0, .5, 3)))
    L.append(leaves("lv", P, D, .115, M.citrus)); L.append(ball((0, 0, .62 + stem + r * .8), r * .72, M.shade, 24))
    for _ in range(26): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); L.append(ball(tuple(d * r * .97 + np.array((0, 0, .62 + stem + r * .8))), .043, M.orange, 18))
    s = .29; L.append(box("tub", (2 * s, 2 * s, .50), (0, 0, .33), M.paint, .012)); [L.append(box("post", (.07, .07, .62), (x * s, y * s, .35), M.paint, .012)) or L.append(ball((x * s, y * s, .70), .045, M.gold, 20)) or L.append(ball((x * s, y * s, .035), .04, M.gold, 16)) for x in (-1, 1) for y in (-1, 1)]; [L.append(box("in", (.40, .012, .32) if not a else (.012, .40, .32), (0, sg * (s + .004), .34) if not a else (sg * (s + .004), 0, .34), M.panel, .006)) for a in (0, 1) for sg in (-1, 1)]; return joined(L)
def carpet(x, y0, y1, m, M, z=.004): box("carpet", (2 * x, y1 - y0, .012), (0, (y0 + y1) / 2, z), m, .004); [box("hem", (.045, y1 - y0 - .1, .004), (s * (x - .10), (y0 + y1) / 2, z + .0075), M.gold, .001) for s in (-1, 1)]


# ---------------------------------------------------------------- outside: the castle's front, and water that leaps
def facade(Y, M, pane, warm=None):
    """the whole front, facing -y; pane: what its windows are made of"""
    wl = scanned("ashlar", "Travertine009", 4, (1.0, .92, .78), .4, 1.12, .6, (.6, .85), .4, .008); sl = scanned("slate", "Marble016", 3, (.20, .24, .34), .6, .7, .7, (.35, .55), .4, .006); wh = M.white; gd = M.gold; Qs, Fr, Bars, Jn = [], [], [], []
    def hole(x, y, z, w, h): Qs.append((x, y - .02, z, w, h)); Fr.append((x, y - .005, z - .12, w + .36, h + .32)); Bars.append((x, y - .035, z, .06, h)); Bars.extend([(x, y - .035, z + h * t, w, .05) for t in (.25, .5, .75)])
    def wing(x, w, h, roof, proud, bays, ends=True):
        y = Y - proud; f = far(y); box("wing", (w, 9 + proud, h), (x, y + (9 + proud) / 2, h / 2), wl, .05); [sweep(f, [(x + w / 2 + .02, z), (x - w / 2 - .02, z)], [(o * k, d * k) for o, d in CORNICE], wh, False) for z, k in ((h, 1.3), (h * .37, .6), (h * .69, .5))]; Jn.extend([(x, y - .012, z, w, .05) for z in np.arange(1.1, h * .985, .46)]); Jn.extend([(x + u, y - .012, z + (.23 if int(round((u + w) / .9)) % 2 else 0) * 0, .030, .46) for k_, z in enumerate(np.arange(1.1, h * .95, .46)) for u in np.arange(-w / 2 + .5 + .45 * (k_ % 2), w / 2 - .3, .9)]); box("plinth", (w + .3, .3, .9), (x, y - .05, .45), wl, .04)
        a, b = w / 2 + .3, w / 2 - roof * .42; mesh("roof", [(x - a, y - .3, h), (x + a, y - .3, h), (x + a, y + 9 + proud, h), (x - a, y + 9 + proud, h), (x - b, y + roof * .42, h + roof), (x + b, y + roof * .42, h + roof), (x + b, y + 8 + proud - roof * .42, h + roof), (x - b, y + 8 + proud - roof * .42, h + roof)], [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)], sl, None, False); box("crest", (2 * b, .16, .3), (x, y + roof * .42, h + roof), gd, .03)
        for s in (-1, 1): [box("quoin", (.62 if i % 2 else .42, .12, h / 24 - .05), (x + s * (w / 2 - (.31 if i % 2 else .21)), y - .03, (i + .5) * h / 24), wh, .02) for i in range(22)]
        for i in range(bays):
            xx = x + (i - (bays - 1) / 2) * w / bays; ww = min(1.25, w / bays * .50)
            for k, (z, hh) in enumerate(((h * .08, h * .25), (h * .43, h * .21), (h * .74, h * .15))):
                if k == 0 and abs(xx) < .5 and proud > 2.5: continue
                hole(xx, y, z, ww, hh)
                if k == 1: box("hood", (ww + .7, .34, .14), (xx, y - .12, z + hh + .34), wh, .03); box("sill", (ww + .8, .55, .12), (xx, y - .22, z - .10), wh, .03)
            box("dorm", (ww + .5, 1.4, roof * .36), (xx, y + .45, h + roof * .20), wh, .05); hole(xx, y - .26, h + roof * .07, ww * .8, roof * .24); o = lathe("dc", [(0, .55), (.35, .44), (.62, .16), (.80, 0)], sl, 24); o.location = (xx, y + .3, h + roof * .38); o.scale = (ww, .9, 1.2)
        for i in range(bays + 1): xx = x + (i - bays / 2) * w / bays; box("pil", (.30, .20, h), (xx, y - .05, h / 2), wh, .03)
    wing(0, 11, 13.5, 6.0, 3.0, 5); [wing(s * 12.6, 14.4, 10.6, 4.2, 0, 7) for s in (-1, 1)]; [wing(s * 23, 7, 12.4, 6.0, 2.4, 3) for s in (-1, 1)]
    for s in (-1, 1):
        for x in (6.1, 19.2, 26.8):
            lathe("tower", rounded([(0, 0), (1.7, 0), (1.7, .9), (1.55, 1.0), (1.55, 5.0), (1.66, 5.1), (1.66, 5.3), (1.55, 5.4), (1.55, 9.6), (1.66, 9.7), (1.66, 9.9), (1.55, 10), (1.55, 14.2), (1.72, 14.4), (1.92, 14.7), (1.92, 15.1), (0, 15.1)], .05), wl, 64).location = (s * x, Y - 2.8, 0); lathe("cone", [(2.02, 0), (1.40, 2.0), (.64, 4.8), (.10, 7.6), (0, 7.8)], sl, 64).location = (s * x, Y - 2.8, 15.1); ball((s * x, Y - 2.8, 23.0), .2, gd, 20); tube("vane", [(s * x, Y - 2.8, 23), (s * x, Y - 2.8, 24.3)], .035, gd); [hole(s * x, Y - 2.8 - 1.57, z, .60, 1.8) for z in (2.0, 6.4, 11)]
    for x, y in ((-3.4, 4), (3.4, 4), (-9, 3.5), (9, 3.5), (-16, 3.5), (16, 3.5)): box("stack", (1.3, .9, 5.4 if abs(x) < 5 else 4.6), (x, Y + y, (18 if abs(x) < 5 else 14.2)), wl, .05); box("cap", (1.5, 1.1, .3), (x, Y + y, (20.7 if abs(x) < 5 else 16.5)), wh, .04)
    quads("courses", Jn, principled("mortar", (.20, .15, .10), .9)[0]); quads("frames", Fr, wh); quads("panes", Qs, pane); quads("bars", Bars, wh); yf = Y - 3.0; f = far(yf)
    # the great door, its columns, a balcony, a pediment with the sun in it; steps down
    col_ = column(4.9, .27, M); [again(col_, (s * x, yf - 1.0, .9)) for s in (-1, 1) for x in (1.75, 2.6)]; box("balcony", (6.4, 1.9, .34), (0, yf - .75, 5.95), wh, .05); bal = baluster(.8, wh); [again(bal, (x, yf - 1.55, 6.12)) for x in np.arange(-3.0, 3.01, .25)]; box("rail", (6.3, .22, .10), (0, yf - 1.55, 6.98), wh, .02)
    mesh("ped", [(-4.6, yf - .5, 13.6), (4.6, yf - .5, 13.6), (0, yf - .5, 16.7), (-4.6, yf + .4, 13.6), (4.6, yf + .4, 13.6), (0, yf + .4, 16.7)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], wh, None, False); sweep(far(yf - .5), [(-4.6, 13.6), (4.6, 13.6), (0, 16.7)], [(o * 1.4, d * 1.4) for o, d in OGEE], wh); fix(_P["S"]["rose"], far(yf - .55), 0, 14.65, 1.7, .02); [box("stp", (7.4 + i * .8, .42 + 0, .15), (0, yf - 1.95 - i * .40, .9 - .075 - i * .15), wh, .015) for i in range(6)]; box("land", (7.4, 1.9, .9), (0, yf - .85, .45), wh, .02)
def jet(x, y, z, vx, vy, h, n, q, X, r=1.0, wide=.10):
    """drops along a leaping arc: a clean rope as it leaves, breaking up as it falls"""
    for _ in range(n): t = q.uniform(0, 1) ** .9; s = (.012 + wide * t * t) * r; X.append(((x + vx * t + q.normal(0, s), y + vy * t + q.normal(0, s), z + h * 4 * t * (1 - t) + q.normal(0, s)), q.uniform(.007, .020) * r))
def plume(x, y, z, h, n, q, X, r=1.0):
    """a jet straight up: a white rope that opens at its crown and rains back"""
    for _ in range(n):
        t = q.uniform(0, 1); s = (.02 + .05 * t) * r; X.append(((x + q.normal(0, s), y + q.normal(0, s), z + h * t), q.uniform(.012, .030) * r))
    for _ in range(int(n * 1.1)): t = q.uniform(0, 1) ** .7; a = q.uniform(0, 6.283); w = .42 * r * t * q.uniform(.4, 1.0); X.append(((x + w * math.cos(a), y + w * math.sin(a), z + h * (1.02 - t * t * .98)), q.uniform(.006, .020) * r))
def drops(X, m):
    """every drop of the fountains, as one mesh"""
    P = np.array([p for p, _ in X]); R = np.array([r for _, r in X]); o = np.array(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.35), (0, 0, -1.35))); V = (P[:, None] + o[None] * R[:, None, None]).reshape(-1, 3); f = np.array(((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))); F = (np.arange(len(P))[:, None, None] * 6 + f[None]).reshape(-1, 3); me = bpy.data.meshes.new("spray"); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(m); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); e = bpy.data.objects.new("spray", me); col().objects.link(e); return e
def burst(c, r, colour, n, seed, k=5, fall=.20):
    """a firework at its fullest: every spark a string of embers, close and bright at its tip, thinning to nothing inwards"""
    q = np.random.default_rng(seed); X = []; Y = []; had = set(bpy.data.objects)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; e = math.sqrt(1 - z * z); d = np.array((e * math.cos(a), e * math.sin(a), z)) + q.normal(0, .03, 3); L = r * q.uniform(.80, 1.05)
        for t in 1 - q.uniform(0, 1, 34) ** 1.9 * .72: p = np.array(c) + d * L * t + q.normal(0, .05, 3) - np.array((0, 0, r * fall * t * t)); X.append((p, .035 + .10 * max(0, t - .35)))
        Y.append((np.array(c) + d * L - np.array((0, 0, r * fall)), .19))
    drops(X, glow("ember", colour, k)); drops(Y, glow("tip", tuple(.45 + .55 * x for x in colour), k * 2.2))
    for o in set(bpy.data.objects) - had: o["burst"] = tuple(float(v) for v in c)
def bloom(k=.55, r=.012, lo=.72):
    """what is bright spills a little light round itself"""
    def g(im):
        a = np.asarray(im.convert("RGB"), np.float32) / 255; b = np.clip((a - lo) / (1 - lo), 0, 1) * a; W = im.size[0]; s = np.zeros_like(a)
        for m, w in ((1, .5), (3, .3), (9, .2)): s += w * np.asarray(Image.fromarray((b * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W * r * m)), np.float32) / 255 * (1 + m * .35)
        return Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(s * k, 0, 1)), 0, 1) * 255).astype(np.uint8))
    return g
def basin(M, r=1.0):
    """a marble tazza on a turned foot, water to its brim"""
    L = [lathe("bowl", rounded([(0, 0), (.48, 0), (.48, .10), (.34, .16), (.20, .30), (.17, .46), (.30, .58), (.70, .68), (.98, .84), (1.04, .92), (1.0, .96), (.94, .92), (.60, .80), (0, .78)], .02), M.marble, 96), lathe("ring", [(.985, .855), (1.03, .885), (1.06, .92), (1.03, .955), (1.0, .965)], M.gold, 96), lathe("wt", [(0, .905), (.93, .905)], M.pool, 64)]; return joined(L)
