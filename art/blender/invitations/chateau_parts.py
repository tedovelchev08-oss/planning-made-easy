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
class Mats:
    def __init__(s):
        s.white = scanned("white", "white_plaster_02", 1.6, (.93, .89, .81), .25, 1.10, .35, (.30, .46), .12, .0006); s.gold = brass("gild", (1.0, .69, .29), .20, False); n, l = s.gold.node_tree.nodes, s.gold.node_tree.links; b = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord"); l.new(noise(n, l, 38, 4, tc.outputs["Object"], .12, .34), b.inputs["Roughness"])
        s.marble = scanned("marble", "Marble012", 2.4, (1, .98, .94), .3, 1.05, 1, (.06, .14), .05, .0004); s.black = scanned("black", "Marble016", 2.0, (.30, .31, .34), .5, .55, 1.2, (.05, .12), .05, .0004); s.cut = glass("cut", (1, 1, 1), 1.55, 0); s.wax = principled("wax", (.95, .90, .78), .5)[0]; s.flame = glow("flame", (1, .56, .18), 26); s.iron = principled("iron", (.03, .03, .035), .4, .8)[0]
    def silk(s, name, c, tile=.62, pattern="floral_jacquard", k=1.0): return scanned(name, pattern, tile, c, 1.0, 1.0 * k, 1.5, (.30, .50), .5, .0015)
    def lacquer(s, name, c, r=.22): m, n, l, b = principled(name, c, r); b.inputs["Coat Weight"].default_value = .5; b.inputs["Coat Roughness"].default_value = .12; return m
