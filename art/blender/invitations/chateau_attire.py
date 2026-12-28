"""The bride's gown and the groom's suit, worn by nobody: on their stands in the morning suite, then walking through the castle.
A figure stands at the origin, faces -y, and is about life size. The skirt is real cloth: `sew` drops a round of satin over a petticoat
and keeps how it fell (cloth-<cut>.npz); everything above the waist is drawn round a table of cross-sections. Used by chateau.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau_parts import *
from chateau_parts import I, _P
from scipy.interpolate import PchipInterpolator, CubicSpline
WAIST = 1.04; NU, NV = 300, 92
HER = np.array([(.98, .132, .104, 0), (1.05, .122, .092, 0), (1.12, .130, .100, 0), (1.20, .148, .114, -.006), (1.27, .156, .120, -.010), (1.34, .160, .108, -.002), (1.40, .160, .084, .008), (1.435, .122, .070, .012), (1.462, .064, .058, .012), (1.50, .052, .052, .008), (1.53, .053, .053, .006)])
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
def applique(P, N, s, q, m):
    """little sewn flowers, five petals each, lying on the cloth"""
    n = len(P); r = q.normal(0, 1, (n, 3)); u = np.cross(N, r); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; v = np.cross(N, u); s = np.broadcast_to(s, n)[:, None]; V, F = [], []
    for k in range(5):
        a = 2 * math.pi * k / 5; d = lambda b, l, h: P + s * l * (math.cos(a + b) * u + math.sin(a + b) * v) + N * (s * h + .0012); V += [d(0, .10, .05), d(-.42, .72, .22), d(0, 1.0, .34), d(.42, .72, .22)]; F.append(k * 4)
    V = np.stack(V, 1).reshape(-1, 3); F = (np.arange(n)[:, None] * 20 + np.array(F)[None]).reshape(-1, 1) + np.arange(4)[None]; me = bpy.data.meshes.new("applique"); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(m); e = bpy.data.objects.new("applique", me); col().objects.link(e); return e


# ---------------------------------------------------------------- the skirt, sewn once
def sew(cut, folder):
    """cut: 'train' (three metres of it behind her) or 'dance' (short all round)"""
    f = os.path.join(folder, "cloth-%s.npz" % cut)
    if os.path.exists(f): return np.load(f)["P"]
    sc = bpy.context.scene; T_ = np.linspace(0, 2 * math.pi, NU, False); back = ((1 + np.sin(T_)) / 2) ** 5; far_ = 1.14 + (1.95 if cut == "train" else .16) * back; v = np.linspace(0, 1, NV) ** .92; R = .126 + v[:, None] * far_[None]; P = np.stack([R * np.cos(T_) , R * np.sin(T_) * (.80 + .20 * np.minimum(1, v[:, None] * 5)), np.full(R.shape, WAIST) + .02 * np.sin(T_ * 9) * v[:, None]], -1)
    o = grid("cloth", P, principled("c", (1, 1, 1), .5)[0], True); g = o.vertex_groups.new(name="pin"); g.add(list(range(NU * 2)), 1.0, "REPLACE")
    hips = lathe("hips", rounded([(0, 0), (.66, 0), (.62, .16), (.52, .42), (.38, .68), (.24, .86), (.145, .96), (.112, 1.02), (0, 1.02)], .03), None, 96); ground_ = mesh("floor", [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], None, None, False)
    for c in (hips, ground_): c.modifiers.new("hit", "COLLISION"); c.collision.thickness_outer = .012; c.collision.cloth_friction = 6
    d = o.modifiers.new("cloth", "CLOTH"); s = d.settings; s.quality = 8; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = 1.6; s.air_damping = 1.2; s.vertex_group_mass = "pin"; d.collision_settings.distance_min = .010; d.collision_settings.collision_quality = 3; sc.frame_start, sc.frame_end = 1, 96; d.point_cache.frame_start, d.point_cache.frame_end = 1, 96
    for i in range(1, 97): sc.frame_set(i)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); A = np.empty(NU * NV * 3, np.float32); e.data.vertices.foreach_get("co", A); P = A.reshape(NV, NU, 3); np.savez_compressed(f, P=P); sc.frame_set(1); [bpy.data.objects.remove(x) for x in (o, hips, ground_)]; return P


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
DOWN = lambda k: ((k * .148, .004, 1.392), (k * .205, .030, 1.15), (k * .215, -.045, .925))


def gown(M, K, folder, at, turn, cut="train", arms=None, veil=None, form=False, twist=0.0, seed=3, s=1.0):
    q = np.random.default_rng(seed); P = sew(cut, folder).astype(float).copy(); B = Form(HER, 2.0, .026); arms = arms or (DOWN(-1), DOWN(1))
    if twist: k = np.clip((WAIST - P[..., 2]) / WAIST, 0, 1); a = twist * k ** 1.4; g = 1 + .22 * k ** 2; x, y = P[..., 0] * g, P[..., 1] * g; P = np.stack([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), P[..., 2] + .11 * k ** 3 * (1 + .8 * np.sin(np.arctan2(y, x) * 2 + 1))], -1)
    if cut == "dance":                                                     # it folds back where he stands
        x, y = P[..., 0], P[..., 1]; lim = .15 + .55 * np.clip(np.abs(x) / .42, 0, 1) ** 2; over = np.maximum(0, -y - lim); y = -np.minimum(-y, lim) - .10 * np.tanh(over / .10) * np.clip(np.abs(x) / .3, .15, 1); P = np.stack([x + np.sign(x) * over * .35 * np.exp(-(np.abs(x) / .5) ** 2) * np.clip(np.abs(x) / .08, 0, 1), y, P[..., 2]], -1)
    def build():
        grid("skirt", P, K.satin, True, True, 1); N = normals(P); N *= np.sign((N * (P - np.array((0, 0, .2)))).sum(-1, keepdims=True) + 1e-9); v = np.linspace(0, 1, NV)[:, None]; area_ = np.linalg.norm(np.roll(P, -1, 1) - P, axis=-1) * np.linalg.norm(np.gradient(P, axis=0), axis=-1); den = 1500 * np.exp(-((1 - v) / .10) ** 2) + 260 * np.exp(-((1 - v) / .30) ** 2) + 900 * np.exp(-(v / .09) ** 2) + 12; I_ = np.argwhere(q.random(P.shape[:2]) < np.clip(area_ * den, 0, .95)); p_, n_ = P[I_[:, 0], I_[:, 1]], N[I_[:, 0], I_[:, 1]]; applique(p_, n_, q.uniform(.010, .021, len(p_)), q, K.lace); [M_p.append(x) for M_p, x in ()]
        A = np.linspace(-math.pi, math.pi, 128, False); g = lambda z0, top, off, m, n=46: grid("bodice", np.array([B.round(A, z0 + (top - z0) * t, off) for t in np.linspace(0, 1, n)]), m, True)
        sweet = 1.292 + .028 * np.cos(2 * (np.abs(A) - .50)) * (np.abs(A) < 1.3) - .10 * np.clip((np.abs(A) - 1.3) / 1.5, 0, 1); g(1.0, sweet, .0035, K.satin); g(1.02, np.full(128, 1.528), .0055, K.net, 60)
        for _ in range(1):                                                 # lace up to the throat, thicker over the satin's edge
            a, z = q.uniform(-math.pi, math.pi, 5200), q.uniform(1.03, 1.525, 5200); keep = q.random(5200) < .42 + .5 * np.exp(-((z - 1.25) / .10) ** 2) + .4 * (z > 1.47); a, z = a[keep], z[keep]; p = B.round(a, z, .006); d = B.round(a, z, .05) - p; d /= np.linalg.norm(d, axis=1)[:, None]; applique(p, d, q.uniform(.006, .011, len(p)), q, K.lace)
        for z, r_, m in ((1.045, .013, K.satin), (1.527, .0045, K.lace)): tube("band", [tuple(p) for p in B.round(np.linspace(0, 2 * math.pi, 60)[:-1], np.full(59, z), .004)], r_, m, True)
        for z in np.arange(1.075, 1.51, .021): ball(tuple(B.round(math.pi, z, .010)), .0062, K.pearl, 14)
        for i, a in enumerate(arms):
            a = [(a[0][0] * .55, a[0][1], 1.392), (a[0][0] * .94, a[0][1], 1.372)] + list(a[1:]); o, S = limb("sleeve", a, (.022, .047, .046, .040, .034, .029), K.net, 36, 44, 1, .0022, 5 + i); n = S - S.mean(1, keepdims=True); n /= np.linalg.norm(n, axis=-1, keepdims=True); J = q.random(S.shape[:2]) < .42; applique(S[J], n[J], q.uniform(.005, .009, int(J.sum())), q, K.lace); w = S[-1]; tube("cuff", [tuple(x) for x in w[::3]], .004, K.lace, True)
        if form: form_(M, K, B, 1.53, .053)
        if veil: veil_(M, K, veil, q)
    return figure(build, at, turn, s)
def form_(M, K, B, z, r, arms=False):
    """the padded linen body it hangs on: a neck with a turned gilded cap"""
    A = np.linspace(-math.pi, math.pi, 72, False); grid("pad", np.array([B.round(A, np.full(72, u), -.004) for u in np.linspace(1.0, z, 50)]), K.linen, True); lathe("cap", rounded([(0, 0), (r * 1.12, 0), (r * 1.15, .012), (r * .8, .022), (r * .35, .034), (r * .28, .055), (r * .52, .075), (r * .48, .10), (r * .16, .125), (0, .128)], .003), M.gold, 48).location = (0, .006, z)
def veil_(M, K, kind, q):
    """tulle from a small crown; kind: 'long' lies over the train, 'fly' is carried round in the dance"""
    L = {"long": [(.02, 1.782, .055), (.095, 1.755, .10), (.150, 1.62, .15), (.20, 1.40, .23), (.34, 1.02, .34), (.60, .62, .46), (.86, .25, .58), (1.20, .085, .68), (2.05, .055, .84), (3.05, .045, .95)], "fly": [(.02, 1.782, .055), (.095, 1.755, .10), (.16, 1.62, .14), (.30, 1.43, .20), (.52, 1.26, .27), (.80, 1.14, .33), (1.08, 1.10, .37)]}[kind]
    L = np.array(L); u = np.linspace(0, 1, len(L)); c = PchipInterpolator(u, L); V = c(np.linspace(0, 1, 150)); U = np.linspace(-1, 1, 160); ph = q.uniform(0, 6, 3); O = []
    for i, (y, z, w) in enumerate(V): t = i / 149; f = (.004 + .030 * min(1, t * 2.2)) * (np.sin(U * 13 + ph[0] + t * 1.5) + .6 * np.sin(U * 23 + ph[1] - t * 2)); low = np.clip((z - .15) / .5, 0, 1); x = w * U; O.append(np.stack([x + (.35 * t * t if kind == "fly" else 0) , y - (w * .75 * U ** 2) * (low if kind == "long" else .4 + .3 * math.sin(t * 7)) + f * low, z + f * (1 - low) * .5 + (.05 * np.sin(U * 4 + t * 6) * t if kind == "fly" else 0) - (.02 * U ** 2 if t < .1 else 0)], -1))
    O = np.array(O); O[..., 2] = np.maximum(O[..., 2], .03); grid("veil", O, K.tulle, False); N = normals(O, False); e = np.concatenate([O[8:, 0], O[8:, 1], O[8:, -1], O[8:, -2], O[-1], O[-2]]); n = np.concatenate([N[8:, 0], N[8:, 1], N[8:, -1], N[8:, -2], N[-1], N[-2]]); applique(e, n, q.uniform(.010, .018, len(e)), q, K.lace)
    for k in range(30): a = math.pi * (k / 29) ; h = .010 + .022 * math.sin(a) ** 2 * (1 if k % 2 else .55); p = (.082 * math.cos(a), .012 - .030 * math.sin(a), 1.742 + .040 * math.sin(a)); ball(p, .0042, K.pearl, 12); tube("tine", [p, (p[0] * 1.03, p[1] - .004, p[2] + h)], .0014, M.gold); ball((p[0] * 1.03, p[1] - .004, p[2] + h), .0040, M.cut, 10)


NECK = lambda a: np.interp(a, (.3, .5, 1.57, 3.142), (1.494, 1.506, 1.546, 1.560))               # how high the jacket comes round the neck
REST = tuple(((k * .200, .010, 1.392), (k * .236, .026, 1.17), (k * .222, -.040, .925)) for k in (-1, 1))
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
def pair(M, K, folder, at, turn, how):
    """how: 'altar' side by side, her hand on his arm; 'dance' in hold"""
    R = lambda x, y: (at[0] + x * math.cos(math.radians(turn)) - y * math.sin(math.radians(turn)), at[1] + x * math.sin(math.radians(turn)) + y * math.cos(math.radians(turn)), at[2])
    if how == "dance": gown(M, K, folder, R(.29, 0), turn - 90, "dance", (((-.148, .004, 1.392), (-.36, -.03, 1.30), (-.55, -.11, 1.50)), ((.148, .004, 1.392), (.27, -.22, 1.37), (.205, -.43, 1.52))), "fly", False, .95); suit(M, K, R(-.27, 0), turn + 90, (((-.200, -.010, 1.392), (-.315, -.25, 1.25), (-.15, -.56, 1.15)), ((.200, .0, 1.392), (.41, -.16, 1.25), (.50, -.33, 1.43))), False, .07)
    else: gown(M, K, folder, R(-.36, 0), turn, "train", (DOWN(-1), ((.148, .004, 1.392), (.230, .010, 1.17), (.36, -.16, 1.12))), "long"); suit(M, K, R(.40, 0), turn, (((-.200, .010, 1.392), (-.262, .02, 1.17), (-.10, -.20, 1.12)), REST[1]))
