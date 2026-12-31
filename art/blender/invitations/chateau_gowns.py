"""Three gowns for the château's bride, cut from pleats instead of a fallen cloth: every pleat is drawn from the waist to the hem and out over the train.
  1 the Cathedral   silk satin in deep organ pleats, a corset with a pointed waist, a draped off-the-shoulder collar, lace climbing from the hem
  2 the Starfall    a cloud of tulle, crystals raining from the bodice down the skirt, a tulle cape from the shoulders
  3 the Royal Lace  long lace sleeves, a deep V, satin under lace from the neck to the end of the train
The lace itself is drawn by lace.py. a = 0 is the middle of her front; she faces -y."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau_attire import *
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, maximum_filter
HERS = np.array([(.90, .150, .118, 0), (.98, .126, .098, 0), (1.045, .113, .086, 0), (1.12, .124, .095, 0), (1.20, .144, .111, -.006), (1.27, .154, .118, -.010), (1.34, .160, .106, -.002), (1.39, .163, .088, .006), (1.425, .146, .074, .010), (1.450, .092, .062, .012), (1.475, .058, .054, .012), (1.51, .050, .050, .008), (1.54, .050, .050, .006)])
BODY = Form(HERS, 2.0, .030)
low = lambda a: 1.030 - .095 * np.exp(-np.abs(a / .50) ** 1.5) - .020 * np.exp(-((np.abs(a) - math.pi) / .5) ** 2)                     # the pointed waist, a in -pi..pi
wrap = lambda a: (np.asarray(a) + math.pi) % (2 * math.pi) - math.pi


def cloth(name, P, m, uv=None):
    """a sheet from a table of points, with its own uv; the seam column is there twice"""
    n, k = P.shape[:2]; me = bpy.data.meshes.new(name); i = (np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]).ravel(); F = np.stack([i, i + 1, i + k + 1, i + k], 1).astype(np.int32); me.vertices.add(n * k); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if uv is not None: me.uv_layers.new(name="uv").data.foreach_set("uv", uv.reshape(-1, 2)[F.ravel()].astype(np.float32).ravel())
    me.materials.append(m); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); col().objects.link(o); return o
def out(P):
    """normals pointing away from her"""
    a = np.gradient(P, axis=1); a[:, 0] = a[:, -1] = (P[:, 1] - P[:, -2]) / 2; n = np.cross(a, np.gradient(P, axis=0)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; c = np.array((0, .0, .1)); return n * np.sign((n * (P - c)).sum(-1).mean())


class Silks:
    def __init__(s, M, folder):
        d = os.path.join(folder, "lace")
        if not os.path.exists(os.path.join(d, "lace-edge.png")): import lace; os.makedirs(d, exist_ok=True); [getattr(lace, f)(os.path.join(d, "lace-%s.png" % n)) for f, n in (("hem", "hem"), ("allover", "all"), ("edge", "edge"))]
        def satin(name, c, r):
            m, n, l, b = principled(name, c, r); b.inputs["Sheen Weight"].default_value = .22; b.inputs["Sheen Roughness"].default_value = .4; b.inputs["Specular IOR Level"].default_value = .42; b.inputs["Subsurface Weight"].default_value = .10; b.inputs["Subsurface Radius"].default_value = (.02, .013, .009); tc = n.new("ShaderNodeTexCoord"); a = noise(n, l, 9, 5, tc.outputs["Object"], .3, .7); bump_from(n, l, b, a, .30, .006); return m
        s.satin = satin("bridalsatin", (.915, .845, .765), .30); s.satin.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .42; s.blush = satin("lining", (.86, .72, .64), .5)
        def lace_(name, f, hide=1.0):
            m, n, l, b = principled(name, (.99, .975, .95), .7); b.inputs["Sheen Weight"].default_value = .25; t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, "lace-%s.png" % f), check_existing=True); t.image.colorspace_settings.name = "Non-Color"; t.image.alpha_mode = "CHANNEL_PACKED"; t.interpolation = "Cubic"; l.new(t.outputs["Alpha"], b.inputs["Alpha"]); bump_from(n, l, b, t.outputs["Color"], .9, .0016); return m
        s.hem, s.all, s.edge = lace_("lacehem", "hem"), lace_("laceall", "all"), lace_("laceedge", "edge")
        def sheer(name, a, c, r=.7): m, n, l, b = principled(name, c, r); b.inputs["Alpha"].default_value = a; b.inputs["Sheen Weight"].default_value = .4; return m
        s.tulle = sheer("tulle", .20, (.95, .90, .87)); s.net = sheer("illusion", .10, (.93, .86, .80)); s.veil = sheer("veil", .13, (.96, .94, .92))
        s.pearl, n, l, b = principled("pearl", (.93, .88, .82), .14); b.inputs["Coat Weight"].default_value = .8; s.stone, n, l, b = principled("stone", (1, .98, .95), .04, .85); b.inputs["Emission Color"].default_value = (1, .95, .88, 1); b.inputs["Emission Strength"].default_value = .55; s.gold = M.gold
        s.linen, n, l, b = principled("form", (.66, .55, .45), .85); b.inputs["Sheen Weight"].default_value = .3


def skirt(pleats, seed, front=.80, train=(1.02, 1.95, 1.15), full=(1.75, 1.25), depth=.55, big=.25, off=0.0, res=(1920, 380), floor=.15, grow=1.0):
    """the points of a skirt, how far each lies from the hem, and its place round the hem (0-1). train: half its width, half its length, how far back its middle is"""
    q = np.random.default_rng(seed); J, I_ = res; A = np.linspace(-math.pi, math.pi, 1440); d = np.stack([np.sin(A), -np.cos(A)], -1)
    if train: w, l, c = train; a_, b_, c_ = (d[:, 0] / w) ** 2 + (d[:, 1] / l) ** 2, -2 * d[:, 1] * c / l ** 2, (c / l) ** 2 - 1; e = (-b_ + np.sqrt(np.maximum(0, b_ * b_ - 4 * a_ * c_))) / (2 * a_); R = (front ** 9 + e ** 9) ** (1 / 9)
    else: R = np.full(A.shape, front)
    H = np.cumsum(np.r_[0, np.linalg.norm(np.diff(d * R[:, None], axis=0), axis=1)]); girth = H[-1]; g = .72 * (A + math.pi) / (2 * math.pi) + .28 * H / girth; C = np.linspace(0, 1, J + 1); a = np.interp(C, g, A); R = np.interp(a, A, R); hemat = np.interp(a, A, H) / girth
    zw = low(a) + .012; W = BODY.round(a, zw, .002)[..., :2]; E = np.stack([np.sin(a), -np.cos(a)], -1) * R[:, None]; Lh = np.linalg.norm(E - W, axis=1); bk = (.5 - .5 * np.cos(a)) ** 2.2 * bool(train); Db = np.minimum(Lh * .985, (front - .13) * (1 + .95 * bk)); p, k = full; p = p + (1.12 - p) * bk; k = k + (.72 - k) * bk
    x = np.linspace(0, 1, 900) ** 1.25; D = x[:, None] * Lh; z = zw * np.maximum(0, 1 - np.minimum(1, D / Db) ** p) ** (1 / k); z = np.sqrt(z * z + .010 ** 2); s = np.vstack([np.zeros(J + 1), np.cumsum(np.hypot(np.diff(D, axis=0), np.diff(z, axis=0)), 0)]); T = np.linspace(0, 1, I_) ** 1.1; P = np.empty((I_, J + 1, 3)); S = np.empty((I_, J + 1))
    for j in range(J + 1): t = T * s[-1, j]; h = np.interp(t, s[:, j], D[:, j]); P[:, j, :2] = W[j] + (E[j] - W[j]) / Lh[j] * h[:, None]; P[:, j, 2] = np.interp(t, s[:, j], z[:, j]); S[:, j] = t
    N = out(P); per = np.linalg.norm(np.gradient(P[..., :2], axis=1), axis=-1) * J / pleats; per = gaussian_filter(per, (2, 12), mode=("nearest", "wrap")); down = S; flat = np.clip(1 - P[..., 2] / .16, 0, 1) ** 1.5
    w1 = gaussian_filter1d(q.normal(0, 1, J), J / pleats * 1.4, mode="wrap"); w1 = np.r_[w1, w1[0]] / w1.std(); wob = gaussian_filter(q.normal(0, 1, (I_, J)), (I_ / 7, J / pleats * 1.1), mode=("nearest", "wrap")); wob = np.c_[wob, wob[:, :1]] / wob.std()
    ph = pleats * C + .30 * w1 + .16 * wob * np.clip(down / .5, 0, 1); ph = ph + .11 * np.sin(2 * math.pi * ph); am = q.uniform(.55, 1.25, pleats * 3)[np.floor(ph).astype(int) % pleats] if False else q.uniform(.6, 1.2, pleats)[np.floor(ph).astype(int) % pleats]; soft = np.clip(down / .95, 0, 1); f = (np.abs(np.sin(math.pi * ph)) ** .85 * (1 - soft) + (.5 - .5 * np.cos(2 * math.pi * ph)) ** .9 * soft) * am
    b = gaussian_filter(q.normal(0, 1, (I_, J)), (I_ / 3.2, J / pleats * 1.9), mode=("nearest", "wrap")); b = np.c_[b, b[:, :1]] / b.std(); amp = np.minimum(per, .16) * (depth * (1 - flat) + floor * flat) * np.clip(down / .10, .25, 1) * grow
    cross = gaussian_filter(q.normal(0, 1, (I_, J)), (I_ / 60, J / pleats * 1.2), mode=("nearest", "wrap")); cross = np.c_[cross, cross[:, :1]] / cross.std(); P = P + N * (amp * f + big * np.minimum(per, .12) * b * np.clip(down / .4, 0, 1) * (1 - .6 * flat) + off + .006 * cross * flat)[..., None]; P[..., 2] = np.maximum(P[..., 2], .005 + .5 * (amp * f) * flat + off * .5); P[:, -1] = P[:, 0]
    return P, s[-1][None] - S, hemat, girth
def bodice(S, q, top, m, off=.004, n=70, lo=None, bones=True, name="bodice"):
    a = np.linspace(-math.pi, math.pi, 257); lo = low(a) - .012 if lo is None else lo; Z = lo + (top(a) - lo) * np.linspace(0, 1, n)[:, None]; P = BODY.round(np.broadcast_to(a, Z.shape), Z, off + .006 * np.clip((lo + .06 - Z) / .06, 0, 1)); uv = np.stack([np.broadcast_to(a * .16 / .36, Z.shape), Z / .36], -1); cloth(name, P, m, uv)
    if bones: [tube("bone", [tuple(BODY.round(x, z, off + .0012 + .006 * max(0, (float(low(x)) + .048 - z) / .06))) for z in np.linspace(float(low(x)) - .010, float(top(np.array(x))) - .003, 30)], .0016, m) for x in (.27, -.27, .78, -.78, 1.35, -1.35, 2.0, -2.0, 2.6, -2.6)]
    return P
def rim(f, off, r, m): a = np.linspace(-math.pi, math.pi, 200)[:-1]; tube("rim", [tuple(p) for p in BODY.round(a, f(a), off)], r, m, True)
sweet = lambda a: 1.298 + .030 * np.cos(2.3 * (np.abs(a) - .48)) * (np.abs(a) < 1.2) - .006 - .075 * np.clip((np.abs(a) - 1.2) / 1.6, 0, 1) - .030 * np.exp(-(a / .10) ** 2)
def stones(S, P, r, m=None): drops([(p, x) for p, x in zip(P, np.broadcast_to(r, len(P)))], m or S.stone)
def buttons(S, z0, z1, off=.009): [ball(tuple(BODY.round(math.pi, z, off)), .0055, S.pearl, 14) for z in np.arange(z0, z1, .017)]
def sleeve(S, k, pts, R, m, tile=.26, net=True):
    o, O = limb("sleeve", pts, R, S.net, 60, 120, 1, .0007, 5 + k); O = np.concatenate([O, O[:, :1]], 1); c = O.mean(1, keepdims=True); n = O - c; n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, 0], axis=0), axis=1))]; cloth("lacesleeve", O + n * .0015, m, np.stack(np.broadcast_arrays(np.linspace(0, 1, 61)[None] * round(2 * math.pi * .042 / tile + .001, 2), l[:, None] / tile), -1)); return O


def cathedral(S, q, pose="stand"):
    dance = pose == "dance"; P, up, hemat, girth = skirt(44, 11, .74, (.90, 1.10, .36), (1.42, 1.12), depth=.80, big=.55) if dance else skirt(44, 11, .68, (.98, 2.05, 1.36), (1.42, 1.12), depth=.80, big=.55)
    if dance:                                                              # it swings round, lifts off the floor, and folds back where he stands
        k = np.clip((1.03 - P[..., 2]) / 1.03, 0, 1); t = .62 * k ** 1.5; g = 1 + .10 * k ** 2; x, y = P[..., 0] * g, P[..., 1] * g; P = np.stack([x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t), P[..., 2] + .10 * k ** 3 * (1 + .8 * np.sin(np.arctan2(y, x) * 2 + 1))], -1)
        x, y = P[..., 0], P[..., 1]; lim = .15 + .55 * np.clip(np.abs(x) / .42, 0, 1) ** 2; over = np.maximum(0, -y - lim); y = -np.minimum(-y, lim) - .10 * np.tanh(over / .10) * np.clip(np.abs(x) / .3, .15, 1); P = np.stack([x + np.sign(x) * over * .35 * np.exp(-(np.abs(x) / .5) ** 2) * np.clip(np.abs(x) / .08, 0, 1), y, P[..., 2]], -1)
    cloth("skirt", P, S.satin); N = out(P); r = round(girth / .95); I_ = P.shape[0]; b = up.min(1).searchsorted if False else None; uv = np.stack([np.broadcast_to(hemat * r, up.shape), up / .95], -1); keep = int(I_ * .30); cloth("lace", (P + N * .0030)[keep:], S.hem, uv[keep:])
    bodice(S, q, sweet, S.satin); a = lambda x: sweet(x) + .012; bodice(S, q, a, S.all, .0065, bones=False); rim(sweet, .004, .0022, S.satin); rim(lambda a: low(a) - .010, .011, .0032, S.satin)
    T, U = np.linspace(-math.pi, math.pi, 420), np.linspace(0, 1, 60); c = np.cos(T); X = .222 * np.sign(np.sin(T)) * np.abs(np.sin(T)) ** .92; Y = -.128 * c + .004; mid = 1.342 - .040 * (np.cos(T) > 0) * np.cos(T) ** 2 - .030 * np.exp(-(T / .22) ** 2) - .035 * (np.cos(T) < 0) * np.cos(T) ** 2; O = []                 # the draped collar
    for u in U: h = .062 * (1 - 2 * u) * (1 - .45 * np.exp(-(T / .16) ** 2)); g = .019 * math.sin(math.pi * u) ** .5 + .0065 * np.sin(u * 6.5 * math.pi + 1.1 * np.sin(T * 1.5) + .8 * np.sin(T * 3 + 1)) * math.sin(math.pi * u) ** .4 * (1 - .4 * np.exp(-(T / .16) ** 2)); O.append(np.stack([X + g * np.sin(T), Y - g * c, mid + h], -1))
    O = np.array(O); O[:, -1] = O[:, 0]; cloth("collar", O, S.satin); I2 = O.copy(); I2[..., :2] *= .955; cloth("collarin", I2, S.satin); box("brooch", (.018, .008, .058), (0, -.150, 1.315), S.satin, .004); A = np.linspace(0, 2 * math.pi, 12, False); stones(S, [(.017 * math.sin(t), -.163, 1.312 + .023 * math.cos(t)) for t in A], .0042); ball((0, -.162, 1.312), .0095, S.pearl, 24)
    a_, z_ = q.uniform(-math.pi, math.pi, 900), q.uniform(.95, 1.32, 900); k = (z_ > low(a_)) & (z_ < sweet(a_)); stones(S, BODY.round(a_[k], z_[k], .009), .0019); buttons(S, 1.02, 1.21); bow(S, P, up)
    if pose == "stand": return
    A = np.linspace(-math.pi, math.pi, 129); L0 = BODY.round(A, sweet(A) - .006, .001); c0 = L0.mean(0) - np.array((0, 0, .05)); cloth("lid", np.array([L0 * (1 - u) + c0 * u for u in np.linspace(0, 1, 12)]), S.blush)
    arms = (((-.197, .0, 1.335), (-.35, -.06, 1.25), (-.55, -.12, 1.49)), ((.197, -.01, 1.335), (.29, -.24, 1.30), (.205, -.44, 1.50))) if dance else (((-.197, .0, 1.335), (-.275, .02, 1.13), (-.05, -.25, 1.10)), ((.197, .0, 1.335), (.33, .0, 1.15), (.52, -.17, 1.11)))
    for k, a in zip((-1, 1), arms): O = sleeve(S, k, a, (.044, .043, .039, .034, .029, .027), S.all, .24); d = O[-1].mean(0) - O[-6].mean(0); d /= np.linalg.norm(d); n = O[-1] - O[-1].mean(0); n /= np.linalg.norm(n, axis=1)[:, None]; cloth("cuff", np.array([O[-1] + d * .030 * (u - .3) + n * (.002 + .006 * u) for u in np.linspace(0, 1, 10)]), S.edge, np.stack(np.broadcast_arrays(np.linspace(0, 1, 61)[None], np.linspace(.4, 0, 10)[:, None]), -1))
    veil(S, P, dance)
def bow(S, P, up):
    """a satin bow at the back of the waist; its tails lie on the skirt and follow it down the train"""
    y = float(BODY.round(math.pi, 1.03, 0)[1]) + .034; U = np.linspace(-1, 1, 48)
    for k in (-1, 1):
        O = []
        for u in np.linspace(0, 1, 120): b = 2 * math.pi * u; f = (1 - math.cos(b)) / 2; w = .024 + .072 * f ** .55; pinch = (1 - f) ** .8; O.append([(k * (.010 + .185 * f - .016 * v * v * f), y + .024 + .052 * math.sin(b) * (1 - .35 * v * v) + .012 * f + .008 * math.cos(v * 10.5 + 1) * (.25 + pinch) * math.copysign(1, math.sin(b) + 1e-9), 1.030 - .080 * f ** 1.6 + w * v + .010 * math.sin(3 * f + v)) for v in U])
        cloth("loop", np.array(O), S.satin)
    m = P.shape[1] - 1; B = np.concatenate([P[:, m // 2:m], P[:, :m // 2 + 1]], 1); B = gaussian_filter(B, (6, 26, 0)); N = out(B); s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B[:, m // 2], axis=0), axis=1))]
    for k in (-1, 1):
        O = []; long = min(1.55, s0[-1] - .30)
        for u in np.linspace(0, 1, 170):
            row = []
            for v in U: e = long * u * (1 - .035 * (v + 1) * u ** 6); i = np.interp(e, s0, np.arange(len(s0))); w = .022 + .070 * u ** .7; x = k * (.012 + .150 * u ** .9) + w * v; row.append((e, i, x, v))
            i = row[0][1]; lo = int(i); w_ = np.linalg.norm(np.gradient(B[lo], axis=0), axis=1); a = np.r_[0, np.cumsum(w_[1:])]; a -= a[m // 2]; O.append([map_coordinates(B[..., c], [[q_[1] for q_ in row], [np.interp(q_[2], a, np.arange(len(a))) for q_ in row]], order=1) + map_coordinates(N[..., c], [[q_[1] for q_ in row], [np.interp(q_[2], a, np.arange(len(a))) for q_ in row]], order=1) * (.030 * min(1, .35 + u * 3) * (1 - .86 * u ** 1.5) + .0065 * np.sin(U * 6 + u * 9 + k) * min(1, u * 4) * (1 - .8 * u ** 2)) for c in range(3)])
        cloth("tail", np.array(O).transpose(0, 2, 1), S.satin)
    lathe("knot", rounded([(0, -.040), (.026, -.036), (.032, 0), (.026, .036), (0, .040)], .01), S.satin, 40).location = (0, y + .030, 1.030)
def veil(S, P, fly):
    """tulle from a small crown with a hand's width of lace round it; it lies on the skirt and ends round on the train, a hand inside its hem (past it, the lace lay on the ground like a rope), or is carried round in the dance"""
    q = np.random.default_rng(8); U = np.linspace(-1, 1, 260); ph = q.uniform(0, 6, 3); n = 320
    if fly: L = [(.02, 1.782, .055), (.095, 1.755, .10), (.16, 1.62, .15), (.30, 1.44, .23), (.55, 1.28, .32), (.88, 1.17, .40), (1.25, 1.14, .46), (1.55, 1.18, .48)]
    else: L = [(.02, 1.782, .055), (.095, 1.755, .10), (.160, 1.62, .16), (.205, 1.40, .24), (.27, 1.15, .32), (.42, .95, .42), (.75, .60, .56), (1.15, .25, .68), (1.6, .09, .76), (2.14, .06, .78)]
    L = np.array(L); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; V = PchipInterpolator(d, L)(np.linspace(0, d[-1], n)); t = np.linspace(0, 1, n)[:, None]; y, z, w = (V[:, i:i + 1] for i in range(3)); w = w * (1 - (.30 if fly else .10) * np.clip((t - .90) / .10, 0, 1) ** 2.4); f = (.003 + .026 * np.minimum(1, t * 2.4)) * (np.sin(U * 15 + ph[0] + t * 1.5) + .55 * np.sin(U * 27 + ph[1] - t * 2)); X = w * U; O = np.stack(np.broadcast_arrays(X, y, z), -1).copy()
    if fly: O[..., 0] += .42 * t * t; O[..., 1] += -w * .30 * U ** 2 + f; O[..., 2] += .07 * np.sin(U * 4 + t * 6) * t - .10 * U ** 2 * (t < .3) * w + .012 * f
    else:
        O[..., 1] -= .64 * np.clip((y - .95) / 1.19, 0, 1) * (.45 * U ** 2 + .55 * U ** 4)
        g = .035; xi, yi = np.round((P[..., 0] + 1.6) / g).astype(int).ravel(), np.round((P[..., 1] + 1.0) / g).astype(int).ravel(); H = np.zeros((int(3.2 / g) + 2, int(5.4 / g) + 2)); ok = (xi >= 0) & (yi >= 0) & (xi < H.shape[0]) & (yi < H.shape[1]); np.maximum.at(H, (xi[ok], yi[ok]), P[..., 2].ravel()[ok]); H = gaussian_filter(maximum_filter(H, 3), 1.3); on = np.clip((y - .24) / .12, 0, 1)
        O[..., 1] += -w * .55 * U ** 2 * (1 - on) + f * (1 - on); hz = map_coordinates(H, [(O[..., 0] + 1.6) / g, (O[..., 1] + 1.0) / g], order=1, mode="nearest") + .022 + .30 * np.abs(f); O[..., 2] = np.where(y > .24, O[..., 2] * (1 - on) + hz * on, np.maximum(O[..., 2], hz - .02 * (1 - on))) - (.02 * U ** 2 * (t < .06))
    cloth("veil", O, S.veil); N = out(O); rows = np.arange(26, n); W_ = .13; J = np.linspace(0, 1, 10)
    for k in (-1, 1): c = (1 - W_ * J[None] / np.maximum(w[rows], .2)) * k; c = (c + 1) / 2 * (len(U) - 1); I2 = np.broadcast_to(rows[:, None], c.shape); E = np.stack([map_coordinates(O[..., i], [I2, c], order=1) + map_coordinates(N[..., i], [I2, c], order=1) * .003 for i in range(3)], -1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E[:, 0], axis=0), axis=1))]; cloth("veillace", E, S.edge, np.stack(np.broadcast_arrays(l[:, None] / .52, J[None]), -1))
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O[:, 130], axis=0), axis=1))]; R = np.interp(s_[-1] - W_ * J, s_, np.arange(n)); C2 = np.broadcast_to(np.arange(len(U))[None], (10, len(U))); R2 = np.broadcast_to(R[:, None], C2.shape); E = np.stack([map_coordinates(O[..., i], [R2, C2], order=1) + map_coordinates(N[..., i], [R2, C2], order=1) * .0045 for i in range(3)], -1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E[0], axis=0), axis=1))]; cloth("veilhem", E, S.edge, np.stack(np.broadcast_arrays(l[None] / .52, J[:, None]), -1))
    for k in range(34): a = math.pi * k / 33; h = .012 + .030 * math.sin(a) ** 2 * (1 if k % 2 else .5); p = (.084 * math.cos(a), .012 - .034 * math.sin(a), 1.742 + .040 * math.sin(a)); e = (p[0] * 1.04, p[1] - .004, p[2] + h); ball(p, .0040, S.pearl, 12); tube("tine", [p, e], .0014, S.gold); stones(S, [e], .0058)


def starfall(S, q):
    P, up, hemat, girth = skirt(40, 5, .66, (.94, 1.85, 1.22), (1.45, 1.15), depth=.35, big=.2, res=(1500, 300)); cloth("lining", P, S.blush); Ls = []
    for i in range(6): L = skirt((46, 58, 50, 66, 54, 62)[i], 30 + i, .68 + .016 * i, (.96 + .018 * i, 1.87 + .025 * i, 1.22), (1.50, 1.15), depth=.62, big=.5, off=.006 + .007 * i, res=(1700, 260), floor=.35)[0]; cloth("tulle", L, S.tulle); Ls.append(L)
    P = Ls[-1]; N = out(P); d = P.shape; dn = np.linspace(0, 1, d[0])[:, None]; h = P[..., 2]; area_ = np.linalg.norm(np.gradient(P, axis=1), axis=-1) * np.linalg.norm(np.gradient(P, axis=0), axis=-1); rain = gaussian_filter1d(q.normal(0, 1, d[1]), 5, mode="wrap"); rain = np.exp(.9 * rain / rain.std()); den = (9000 * np.exp(-((1.0 - h) / .17) ** 1.4) + 1500 * np.exp(-((1.0 - h) / .5) ** 2) + 130) * rain[None] / 1.4
    K_ = np.argwhere(q.random(d[:2]) < area_ * den); X = P[K_[:, 0], K_[:, 1]] + N[K_[:, 0], K_[:, 1]] * .002; stones(S, X, q.choice((.0018, .0027, .0040), len(X), p=(.5, .38, .12)))
    bodice(S, q, sweet, S.blush); bodice(S, q, lambda x: sweet(x) + .004, S.all, .0060, bones=False); rim(sweet, .006, .0020, S.stone); a_, z_ = q.uniform(-math.pi, math.pi, 9000), q.uniform(.92, 1.34, 9000); k = (z_ > low(a_) - .012) & (z_ < sweet(a_)); stones(S, BODY.round(a_[k], z_[k], .0085), q.choice((.0018, .0027, .0040), int(k.sum()), p=(.45, .4, .15))); buttons(S, 1.02, 1.21)
    for lay in range(3):                                                    # soft tulle off the shoulder
        T, U = np.linspace(-math.pi, math.pi, 600), np.linspace(0, 1, 50); c = np.cos(T); f = np.sin(T * (30 + 7 * lay) + 2 * np.sin(T * 5 + lay)); O = []
        for u in U: r = 1 + (.10 + .03 * lay) * u; s_ = np.abs(np.sin(T)) ** 1.6; O.append(np.stack([.190 * np.sin(T) * r + .012 * u * f * np.sin(T), -.124 * c * r - .012 * u * f * c + .004, 1.352 - .034 * (c > 0) * c ** 2 - .040 * (c < 0) * c ** 2 - .030 * s_ - (.060 + .055 * s_ + .020 * lay) * u + .006 * f * u], -1))
        cloth("flutter", np.array(O), S.tulle)
    T, U = np.linspace(-1, 1, 700), np.linspace(0, 1, 260)                  # the cape, from both shoulders out over the train
    for lay in range(2):
        f = np.sin(T * (34 + 9 * lay) + 1.7 * np.sin(T * 6 + lay)) + .4 * np.sin(T * 71 + lay); O = []
        for u in U: y = .085 + .30 * u ** .6 + 2.65 * u ** 1.9; z = 1.352 * (1 - u) ** 1.55 + .055 + .02 * lay; half = .150 + .74 * u ** 1.05; a = 1 - T ** 2; O.append(np.stack([half * T, y - (.13 * T ** 2) * (1 - u) + f * .020 * min(1, .25 + u * 2.4), z + .012 * f * min(1, u * 2) - .11 * a * (1 - u) ** 6], -1))
        cloth("cape", np.array(O), S.veil)


def royal(S, q):
    P, up, hemat, girth = skirt(34, 21, .60, (.92, 2.1, 1.50), (1.18, .98), depth=.50, big=.8); cloth("skirt", P, S.satin); N = out(P); r = round(girth / 1.3); cloth("lace", P + N * .0032, S.hem, np.stack([np.broadcast_to(hemat * r, up.shape), np.minimum(up / 1.3, .985)], -1)); k = int(P.shape[0] * .62); top = P[:k] + N[:k] * .0036; a = np.linspace(-math.pi, math.pi, P.shape[1]); cloth("lacehip", top, S.all, np.stack([np.broadcast_to(hemat * round(girth / .55), top.shape[:2]), up[:k] / .36], -1)) if False else None
    vee = lambda a: np.interp(np.abs(a), (0, .22, .55, .95, 1.4, 2.0, 2.5, 2.85, 3.142), (1.235, 1.300, 1.392, 1.437, 1.438, 1.436, 1.36, 1.27, 1.215)); bodice(S, q, sweet, S.satin); bodice(S, q, vee, S.net, .0045, bones=False); bodice(S, q, vee, S.all, .0062, bones=False)
    a = np.linspace(-math.pi, math.pi, 500); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(BODY.round(a, vee(a), 0), axis=0), axis=1))]; g = np.gradient(vee(a), a); E = []                            # a scalloped edge round the V
    for u in np.linspace(0, 1, 16): w = .034 * (u - .55); nx = -g / np.hypot(g, .16); nz = .16 / np.hypot(g, .16); E.append(BODY.round(a + w * nx / .16, np.minimum(vee(a) + w * nz, 1.448), .0085))
    E = np.array(E); E[:, -1] = E[:, 0]; cloth("neckedge", E, S.edge, np.stack(np.broadcast_arrays((l / l[-1] * round(l[-1] / .20))[None], np.linspace(.62, .0, 16)[:, None]), -1))
    for k in (-1, 1): O = sleeve(S, k, [(k * .100, .010, 1.402), (k * .150, .007, 1.392), (k * .182, .010, 1.345), (k * .222, .030, 1.15), (k * .226, -.045, .915)], (.030, .046, .0475, .041, .036, .031, .028, .030), S.all, .24); n = O[-1] - O[-1].mean(0); n /= np.linalg.norm(n, axis=1)[:, None]; d = O[-1].mean(0) - O[-6].mean(0); d /= np.linalg.norm(d); cloth("cuff", np.array([O[-1] + d * .030 * (u - .3) + n * (.002 + .007 * u) for u in np.linspace(0, 1, 10)]), S.edge, np.stack(np.broadcast_arrays(np.linspace(0, 1, 61)[None], np.linspace(.4, 0, 10)[:, None]), -1)); [ball(tuple(O[-1 - i][np.argmax(O[-1][:, 1])] + np.array((0, .003, 0))), .0038, S.pearl, 12) for i in range(2, 26, 3)]
    rim(lambda a: low(a) - .010, .011, .0055, S.satin); buttons(S, 1.02, 1.215); a_, z_ = q.uniform(-math.pi, math.pi, 1100), q.uniform(.95, 1.42, 1100); k = (z_ > low(a_)) & (z_ < vee(a_) - .01); stones(S, BODY.round(a_[k], z_[k], .0085), .0015, S.pearl)


GOWNS = {1: cathedral, 2: starfall, 3: royal}
def wedded(M, K, S, at, turn, how):
    """how: 'altar' side by side, her hand on his arm; 'dance' in hold"""
    c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn)); R = lambda x, y: (at[0] + x * c - y * n, at[1] + x * n + y * c, at[2])
    if how == "dance": bridal(M, S, 1, R(.29, 0), turn - 90, False, .97, "dance"); suit(M, K, R(-.27, 0), turn + 90, (((-.200, -.010, 1.392), (-.315, -.25, 1.25), (-.15, -.56, 1.15)), ((.200, .0, 1.392), (.41, -.16, 1.25), (.50, -.33, 1.43))), False, .07)
    else: bridal(M, S, 1, R(-.46, 0), turn, False, 1.0, "altar"); suit(M, K, R(.47, 0), turn, (((-.200, .010, 1.392), (-.262, .02, 1.17), (-.10, -.20, 1.12)), REST[1]))
def bridal(M, S, which, at, turn, form=True, s=1.06, pose="stand"):
    def build():
        GOWNS[which](S, np.random.default_rng(3), *([pose] if which == 1 else []))
        if form: A = np.linspace(-math.pi, math.pi, 97); cloth("pad", BODY.round(np.broadcast_to(A, (70, 97)), np.broadcast_to(np.linspace(.98, 1.54, 70)[:, None], (70, 97)), -.0035), S.linen); lathe("cap", rounded([(0, 0), (.056, 0), (.058, .012), (.04, .022), (.018, .034), (.014, .055), (.026, .075), (.024, .10), (.008, .125), (0, .128)], .003), M.gold, 48).location = (0, .006, 1.54)
    return figure(build, at, turn, s)
