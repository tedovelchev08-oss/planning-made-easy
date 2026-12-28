"""The groom's suit, worn by nobody: on its stand in the morning suite, then walking through the castle beside her gown (chateau_gowns.py).
A figure stands at the origin, faces -y, and is about life size, drawn round a table of cross-sections. Used by chateau.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau_parts import *
from chateau_parts import I, _P
from scipy.interpolate import PchipInterpolator, CubicSpline
HIM = np.array([(.84, .184, .128, .004), (.95, .172, .118, .002), (1.03, .158, .106, 0), (1.12, .154, .102, 0), (1.22, .172, .114, 0), (1.32, .194, .126, -.002), (1.39, .206, .122, .002), (1.435, .212, .106, .008), (1.462, .204, .090, .012), (1.488, .152, .078, .014), (1.512, .098, .069, .014), (1.535, .069, .064, .012), (1.60, .061, .060, .008)])
class Form:
    """round(a, z, off): a point on the body; a = 0 is the middle of the front, going towards +x"""
    def __init__(s, T, p=2.0, bust=0.0): s.f = [PchipInterpolator(T[:, 0], T[:, i]) for i in (1, 2, 3)]; s.p, s.bust = p, bust
    def round(s, a, z, off=0.0):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); rx, ry, cy = (f(z) for f in s.f); S, K = np.sin(a), np.cos(a); k = (np.abs(S) ** s.p + np.abs(K) ** s.p) ** (-1 / s.p); b = s.bust * np.exp(-((z - 1.255) / .055) ** 2) * (np.exp(-((a - .50) / .34) ** 2) + np.exp(-((a + .50) / .34) ** 2)); return np.stack([(rx * k + off + b * .35) * S, cy - (ry * k + off + b) * K, z], -1)
def grid(name, P, m, closed=False, smooth=True, sub=0):
    n, k = P.shape[:2]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]; o = mesh(name, P.reshape(-1, 3).tolist(), F, m, None, smooth, 180)
    if sub: d = o.modifiers.new("s", "SUBSURF"); d.levels = d.render_levels = sub
    return o
def normals(P, closed=True):
    a = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if closed else np.gradient(P, axis=1); n = np.cross(a, np.gradient(P, axis=0)); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)
def limb(name, pts, R, m, seg=40, n=44, flat=1.0, folds=0.0, seed=1, crease=0.0, cap=False):
    """a sleeve or a trouser leg along a bent line; folds gather where it bends"""
    q = np.random.default_rng(seed); pts = np.asarray(pts, float); u = np.linspace(0, 1, len(pts)); c = CubicSpline(u, pts) if len(pts) > 2 else (lambda t: pts[0] + (pts[1] - pts[0]) * np.asarray(t)[..., None]); t = np.linspace(0, 1, n); P = c(t); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; r = PchipInterpolator(np.linspace(0, 1, len(R)), R)(t); A = np.linspace(0, 2 * math.pi, seg, False); w = np.array((1.0, 0, 0)); O = []; ph = q.uniform(0, 6, 4); bend = np.linalg.norm(np.gradient(D, axis=0), axis=1); bend = .35 + bend / (bend.max() + 1e-6)
    for i in range(n):
        w = w - D[i] * w.dot(D[i]); w /= np.linalg.norm(w); v = np.cross(D[i], w); f = folds * bend[i] * (np.sin(t[i] * 46 + 1.6 * np.sin(A + ph[0]) + ph[1]) * .6 + np.sin(t[i] * 27 - 2.2 * np.cos(A * 1 + ph[2]) + ph[3]) * .5); k = 1 + crease * np.abs(np.sin(A)) ** 40; O.append(P[i] + (r[i] * k + f)[:, None] * (np.cos(A)[:, None] * w + np.sin(A)[:, None] * v * flat))
    return grid(name, np.array(O), m, True), np.array(O)


# ---------------------------------------------------------------- the skirt, sewn once


class Cloths:
    def __init__(s, M):
        s.satin, n, l, b = principled("gownsatin", (.70, .63, .545), .28); b.inputs["Sheen Weight"].default_value = .25; b.inputs["Sheen Roughness"].default_value = .35; b.inputs["Subsurface Weight"].default_value = .08; b.inputs["Subsurface Radius"].default_value = (.02, .012, .008)
        s.lace, n, l, b = principled("lace", (.97, .95, .91), .7); b.inputs["Sheen Weight"].default_value = .3
        def sheer(name, a, c=(.95, .93, .90)): m, n, l, b = principled(name, c, .6); b.inputs["Alpha"].default_value = a; return m
        s.net = sheer("net", .34); s.tulle = sheer("tulle", .13); s.pearl, n, l, b = principled("pearl", (.93, .88, .82), .16); b.inputs["Coat Weight"].default_value = .8
        s.seam = principled('seam', (.002, .002, .004), .9)[0]; s.wool, n, l, b = principled("wool", (.0065, .008, .016), .62); b.inputs["Sheen Weight"].default_value = .30; b.inputs["Sheen Roughness"].default_value = .45; b.inputs["Sheen Tint"].default_value = (.35, .42, .62, 1); tc = n.new("ShaderNodeTexCoord"); bump_from(n, l, b, noise(n, l, 900, 2, tc.outputs["Object"]), .25, .0004)
        s.silk = principled("lapel", (.010, .011, .016), .20)[0]; s.shirt = principled("shirt", (.86, .86, .85), .6)[0]; s.shoe, n, l, b = principled("patent", (.006, .006, .007), .10); b.inputs["Coat Weight"].default_value = 1; s.linen = scanned("form", "rough_linen", .4, (.95, .84, .68), .5, 1.1, .8, (.7, .9), .5, .001); s.gold = M.gold
def figure(build, at, turn, s=1.0):
    before = set(bpy.data.objects); build(); h = bpy.data.objects.new("figure", None); col().objects.link(h); h.location = at; h.rotation_euler = (0, 0, math.radians(turn)); h.scale = (s, s, s)
    for o in set(bpy.data.objects) - before - {h}:
        if not o.parent: o.parent = h
    return h


NECK = lambda a: np.interp(a, (.3, .5, 1.57, 3.142), (1.494, 1.506, 1.546, 1.560))               # how high the jacket comes round the neck
REST = tuple(((k * .200, .010, 1.392), (k * .236, .026, 1.17), (k * .222, -.040, .925)) for k in (-1, 1))
def form_(M, K, B, z, r, arms=False):
    """the padded linen body it hangs on: a neck with a turned gilded cap"""
    A = np.linspace(-math.pi, math.pi, 72, False); grid("pad", np.array([B.round(A, np.full(72, u), -.004) for u in np.linspace(1.0, z, 50)]), K.linen, True); lathe("cap", rounded([(0, 0), (r * 1.12, 0), (r * 1.15, .012), (r * .8, .022), (r * .35, .034), (r * .28, .055), (r * .52, .075), (r * .48, .10), (r * .16, .125), (0, .128)], .003), M.gold, 48).location = (0, .006, z)


def suit(M, K, at, turn, arms=None, form=False, stride=0.0, seed=7, s=1.06):
    """a dinner suit cut close: square shoulders, a waist, satin peak lapels to one button, long narrow trousers with a crease"""
    B = Form(HIM, 2.25); arms = arms or REST; q = np.random.default_rng(seed); Zb, Hem, Top = 1.095, .845, 1.532
    def build():
        rx = lambda z: float(B.f[0](z)); edge = lambda z: math.asin(min(.95, (.058 * ((z - Zb) / (1.50 - Zb)) ** .92 + .002 if z > Zb else .002 + .085 * ((Zb - z) / (Zb - Hem)) ** 2.1) / rx(z))); Z = np.linspace(Hem, Top, 110); J = []
        for z in Z: e = edge(z); a = np.linspace(e, 2 * math.pi - e, 150); wst = math.exp(-((z - Zb) / .05) ** 2); J.append(B.round(a, np.minimum(z, NECK(np.minimum(a, 2 * math.pi - a)) - .006), .011 + .0016 * wst * np.sin(z * 95 + 3 * np.abs(np.sin(a))) * np.exp(-((np.minimum(a, 2 * math.pi - a) - .5) / .45) ** 2) + .004 * max(0, (.93 - z) / .09)))
        o = grid("jacket", np.array(J), K.wool); d = o.modifiers.new("t", "SOLIDIFY"); d.thickness = .0045
        seam = lambda a, z0, z1, r=.0009, off=.0118: tube("seam", [tuple(B.round(a, z, off)) for z in np.linspace(z0, z1, 24)], r, K.seam); [seam(x, Hem + .004, 1.36) for x in (1.32, -1.32, 2.35, -2.35)]; [seam(x, 1.0, 1.26) for x in (.62, -.62)]; seam(math.pi, Hem + .004, 1.50); [seam(x, Hem, .985, .0018) for x in (2.36, -2.36)]
        for sg in (-1, 1):
            t, S_ = np.linspace(0, 1, 70), np.linspace(0, 1, 22); R = []   # the lapel: narrow at the button, a point at the shoulder
            for u in t: z = Zb + .002 + (1.418 - Zb) * u; e = edge(z); w = .010 + .088 * math.sin(math.pi / 2 * u) ** .80 + .012 * max(0, (u - .86) / .14) ** 2; zz = z + S_ * .052 * u ** 5 + S_ * .010 * u; aa = np.array([edge(v) if False else e for v in zz]) + S_ * w / max(.12, rx(z) * .92) - .012; R.append(B.round(sg * aa, zz, .0150 + .0065 * np.sin(np.pi * np.clip(S_ * 1.02, 0, 1)) ** .5))
            e_ = grid("lapel", np.array(R), K.silk); d = e_.modifiers.new("t", "SOLIDIFY"); d.thickness = .003
            block_ = [B.round(sg * a, z, .0125) for a, z in ((.72, .985), (1.12, .970), (1.12, .960), (.72, .975))]; mesh("jet", [tuple(p) for p in block_], [(0, 1, 2, 3)], K.silk, None, False)
        for sg in (-1, 1):                                                 # its collar, one piece: from the notch up the edge and round the back of the neck
            z = np.linspace(1.424, 1.496, 26); a = np.array([edge(v) for v in z]); a_in = np.r_[a, np.linspace(a[-1], math.pi, 60)[1:]]; z_in = np.r_[z, NECK(np.linspace(a[-1], math.pi, 60)[1:])]; f = np.clip(np.arange(len(z)) / 25, 0, 1); a_out = np.r_[a + .058 / .195 * (1 - .15 * f), np.linspace(a[-1] + .058 / .195 * .85, math.pi, 60)[1:]]; z_out = np.r_[z + .036 * (1 - f) + (1.474 - 1.496) * f, np.interp(np.linspace(a[-1], math.pi, 60)[1:], (.4, 1.0, 1.57, 3.142), (1.474, 1.488, 1.499, 1.506))]; S_ = np.linspace(0, 1, 14); R = np.array([B.round(sg * (ai + (ao - ai) * S_), zi + (zo - zi) * S_, .0140 + .0070 * np.sin(np.pi * np.clip(S_ * 1.02, 0, 1)) ** .5) for ai, zi, ao, zo in zip(a_in, z_in, a_out, z_out)]); e_ = grid("jacketcollar", R, K.silk); d = e_.modifiers.new("t", "SOLIDIFY"); d.thickness = .003
        A = np.linspace(-math.pi, math.pi, 90, False); grid("shirt", np.array([B.round(A, np.full(90, z), .001) for z in np.linspace(.95, 1.55, 60)]), K.shirt, True); [tube("pleat", [tuple(B.round(x, z, .0022)) for z in np.linspace(1.10, 1.505, 14)], .0011, K.shirt) for x in np.arange(-.33, .34, .055) if abs(x) > .05]; [ball(tuple(B.round(0, z, .004)), .0048, K.silk, 14) for z in (1.17, 1.255, 1.34, 1.425)]
        grid("collar", np.array([[(x * r_, .010 + y * r_, z) for x, y in zip(np.sin(A), -np.cos(A))] for z, r_ in ((1.528, .068), (1.550, .0655), (1.588, .0635), (1.590, .061), (1.550, .061))]), K.shirt, True)
        for sg in (-1, 1): L = [(0, .0095, .010), (.010, .012, .012), (.026, .021, .014), (.046, .030, .012), (.060, .0325, .008), (.063, .0315, .003)]; grid("bow", np.array([[(sg * x, -.0665 - th * math.sin(a) + x * x * 2.2, 1.555 + h * math.copysign(abs(math.cos(a)) ** .75, math.cos(a))) for a in np.linspace(0, 2 * math.pi, 26, False)] for x, h, th in L]), K.silk, True)
        box("knot", (.020, .020, .024), (0, -.072, 1.555), K.silk, .006); o = lathe("button", rounded([(0, 0), (.0105, 0), (.0105, .003), (.007, .0035), (0, .003)], .001), K.silk, 28); o.location = B.round(.0, Zb - .012, .0165); o.rotation_euler = (math.pi / 2, 0, 0)
        mesh("square", [tuple(B.round(a, z, .0150)) for a, z in ((.74, 1.302), (1.06, 1.312), (1.06, 1.327), (.74, 1.317))], [(0, 1, 2, 3)], K.shirt, None, False)
        me = _P.get("roses") or [rose_mesh(22, .8, 60, .03)]; put(me[0], K.lace, B.round(.88, 1.392, .022), B.round(.88, 1.392, .1) - B.round(.88, 1.392, 0), .10)
        for i, a in enumerate(arms):
            k = math.copysign(1, a[0][0]); a = [(k * .112, .012, 1.412), (k * .170, .011, 1.408), (k * .206, a[0][1], 1.372)] + [tuple(p) for p in a[1:]]; limb("sleeve", a, (.038, .054, .0625, .0560, .0500, .0455, .0430), K.wool, 48, 84, 1.06, .0016, 11 + i); d = np.array(a[-1]) - np.array(a[-2]); d /= np.linalg.norm(d); e = np.array(a[-1]); limb("cuff", [e - d * .03, e + d * .006, e + d * .010], (.0345, .0345, .0345), K.shirt, 36, 8); u_ = np.cross(d, (0, 1, 0)); u_ /= np.linalg.norm(u_); v_ = np.cross(d, u_); mesh("dark", [tuple(e + d * .002 + .034 * (math.cos(t) * u_ + math.sin(t) * v_)) for t in np.linspace(0, 2 * math.pi, 32)[:-1]], [tuple(range(31))], K.seam, None, False); [ball(tuple(e - d * (.012 + .013 * b_) + np.array((k * .046, .010, 0))), .0042, K.silk, 12) for b_ in range(4)]
        for sg in (-1, 1):
            y = sg * stride; o, S = limb("leg", [(sg * .074, .008, .925), (sg * .082, y * .15, .74), (sg * .086, y * .55 - .012, .45), (sg * .089, y + .014, .032)], (.074, .084, .071, .062, .0555, .0525, .0530, .0555), K.wool, 96, 90, 1.10, .0008, 21 + sg, .16); e = np.array([w[np.argmax(w[:, 0] * sg)] for w in S]); tube("braid", [(x_ + sg * .0002, y_, z_) for x_, y_, z_ in e[8:-1:4]], .0042, K.silk); shoe(K, sg * .091, y - .004, 7 * sg)
            for a_ in (math.pi / 2, -math.pi / 2): k = int(round((a_ % (2 * math.pi)) / (2 * math.pi) * 96)) % 96; tube("crease", [tuple(p) for p in S[6:, k][::3]], .0011, K.wool)
        if not form: slab(lambda a, b, d: V3((a, .010 + b, 1.574)), [(.060 * math.cos(t), .060 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)[:-1]], 0, K.seam)
        if form: form_(M, K, B, 1.60, .060)
    return figure(build, at, turn, s)
def shoe(K, x, y, turn):
    L = np.linspace(0, 1, 34); O = []
    for t in L: w = .043 * (math.sin(math.pi * min(1, t * .90 + .10)) ** .45) * (1 - .22 * math.exp(-((t - .38) / .13) ** 2)); h = .020 + .070 * (1 - t) ** 1.3 * (.9 if t < .1 else 1) + .018 * math.sin(math.pi * t); e = min(1, (t * 9) ** .5, ((1 - t) * 9) ** .5) if 0 < t < 1 else .02; O.append([(w * e * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), .085 - .30 * t, .008 + max(0, math.sin(a)) ** .8 * h * e) for a in np.linspace(0, 2 * math.pi, 28, False)])
    o = grid("shoe", np.array(O), K.shoe, True); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(turn)); return o
