"""The Tide: what the guest meets on the way down the beach, each seen from above with its own shadow and nothing else.
  blender -b --python-use-system-env -P beach_life.py -- <boat|camp|star|star2|frond> <out dir> [test]
camp = a parasol, two towels, a hat and a basket: the place kept for them."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tide_sand as T
from next_six import *
from suitcase import boater
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; Q = np.random.default_rng(4)


def catch(z=0): g = mesh("catch", [(-9, -9, z), (9, -9, z), (9, 9, z), (-9, 9, z)], [(0, 1, 2, 3)], principled("c", (.6, .45, .33), .9)[0], None, False); g.is_shadow_catcher = True
def size(w, h): r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h)
def eye(H, at=(0, 0, 0), sensor_w=1.0): x, y, z = at; d = 2.46 * H / .5; k = d / 2.46; camera((x, y - 1.1 * k, z + 2.2 * k), at, 36 * 2.46 / .5 * sensor_w, None).data.clip_end = 200


def boat():
    """a clinker rowing boat, floating a metre above the sand it throws its shadow on"""
    T.light(52); size(900, 1500); catch(-.62); L, B, D = 1.75, .64, .46
    out = principled("paint", (.90, .87, .80), .32)[0]; ins = scanned("strakes", "wood_table_worn", .8, (1.15, .84, .60), .8, 1.35, 1.0, (.25, .45), .5, .002); trim = scanned("trim", "walnut_veneer_02", .6, (.86, .50, .28), .7, .85, 1, (.14, .28), .3, .001); br = brass("br", (.86, .58, .26), .22)
    half = lambda t: B * (1 - max(0, t) ** 2.3) ** .82 * (1 - .22 * max(0, -t) ** 2.2); keel = lambda t: -D * (1 - .55 * max(0, t) ** 3); sheer = lambda t: .10 * t * t + .05 * max(0, t) ** 2; ns, nk = 90, 8
    def pt(t, u, inset=0):                                                          # u: 0 at the keel, 1 at the rail
        w = max(.004, half(t) - inset); a = u * math.pi / 2; return Vector((w * math.sin(a) ** .8, t * L, keel(t) + inset + (sheer(t) - keel(t)) * (1 - math.cos(a)) ** .9))
    T_ = np.linspace(-1, .995, ns)
    for s in (-1, 1):
        for k in range(nk):                                                       # each strake laps over the one below
            for mat, inn in ((ins, .018), (out, 0)):
                V = []
                for t in T_:
                    for u, e in ((k / nk, .0 if inn else -.004), ((k + 1.08) / nk, .010 if inn else .004)): p = pt(t, min(1, u), inn + e); V.append((p.x * s, p.y, p.z))
                F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(ns - 1)]; mesh("strake", V, F if s < 0 else [f[::-1] for f in F], mat, None, True)
        tube("rail", [Vector((s * (half(t) + .006), t * L, sheer(t) + .008)) for t in T_], .021, trim); tube("inwale", [Vector((s * max(.004, half(t) - .035), t * L, sheer(t))) for t in T_[:-3]], .012, trim)
        for t in np.linspace(-.86, .84, 15): tube("rib", [Vector((s * pt(t, u, .024).x, t * L, pt(t, u, .024).z)) for u in np.linspace(.04, .98, 16)], .0085, trim)
    V = [(half(-1) * math.sin(a), -L, keel(-1) + (sheer(-1) - keel(-1)) * (1 - math.cos(a)) ** .9) for a in np.linspace(-math.pi / 2, math.pi / 2, 40)]; mesh("transom", V + [(0, -L, sheer(-1))], [(i, i + 1, 40) for i in range(39)], trim, None, False)
    for i in range(5): box("floor", (.082, 2.3, .012), ((i - 2) * .092, -.05, -D + .070), ins, .003)
    for t, w in ((-.72, .30), (-.10, .20), (.42, .18)): box("thwart", (2 * half(t) - .05, w, .026), (0, t * L, -.105), trim, .006)
    box("bow", (.16, .20, .024), (0, .86 * L, .055), trim, .01); tube("stem", [(0, L * .985, -D * .3), (0, L * 1.0, .16)], .022, trim)
    for s in (-1, 1):                                                               # the oars, shipped
        p, q = Vector((s * .17, -.78 * L, -.055)), Vector((s * .25, .60 * L, -.045)); d = (q - p).normalized(); tube("oar", [p + (q - p) * k for k in np.linspace(0, .80, 20)], .0165, ins); b = box("blade", (.115, .56, .012), p + (q - p) * .90, out, .006); b.rotation_euler = (0, 0, -math.atan2(d.x, d.y)); tube("lock", [(s * half(-.02) + .03 * math.cos(a) * s, -.05 + .03 * math.sin(a), sheer(0) + .035) for a in np.linspace(0, 6.2, 20)], .005, br)
    cloth("cushion", (0, -.72 * L, -.088), (.74, .25), .07, stripes((.92, .88, .78), (.10, .34, .38), 9), 4); tube("rope", [(.075 * (1 + i / 90) * math.cos(i * .22) * (.6 + i / 260), .70 * L + .07 * (1 + i / 90) * math.sin(i * .22) * (.6 + i / 260), .0 - D * .55 + .0002 * i) for i in range(170)], .010, principled("rope", (.74, .60, .40), .9)[0])
    from mathutils import Matrix as Mx
    bpy.context.view_layer.update(); turn = Mx.Rotation(math.radians(-80), 4, "Z")                    # under way, from left to right
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE") and o.name != "catch": o.matrix_world = turn @ o.matrix_world
    size(1600, 900); eye(4.6, (.0, -.16, -.2), 1.0)


def camp():
    T.light(50); size(1500, 1500); catch(); R, H, K = 1.18, 1.75, 8; a_, b_ = scanned("canvas1", "rough_linen", .5, (1.0, .93, .80), .5, 1.25, 1, (.8, .95), .4, .001), scanned("canvas2", "rough_linen", .5, (.86, .13, .07), 1.0, .95, 1, (.8, .95), .4, .001)
    N_ = 14; top = Vector((-.25, .30, H + .30))
    for m in (a_, b_):                                                               # sixteen stripes over eight ribs, the cloth sagging between them
        if m.node_tree: m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .15
    for k in range(16):
        V = []
        for i in range(13):
            for j in range(N_ + 1):
                a = (k + i / 12) / 16 * 2 * math.pi; g = ((k + i / 12) / 2) % 1; r = R * j / N_ * (1 - .055 * math.sin(math.pi * g) * (j / N_)); sag = .06 * math.sin(math.pi * g) * math.sin(math.pi * min(1, j / N_ * 1.1)); V.append(top + Vector((r * math.cos(a), r * math.sin(a), -.36 * (j / N_) ** 1.35 - sag)))
        nv = len(V)
        for i in range(13):                                                          # the valance, scalloped
            p = V[i * (N_ + 1) + N_]; V.append(p + Vector((0, 0, -.075 - .035 * math.sin(math.pi * i / 12))))
        F = [(i * (N_ + 1) + j, i * (N_ + 1) + j + 1, (i + 1) * (N_ + 1) + j + 1, (i + 1) * (N_ + 1) + j) for i in range(12) for j in range(N_)] + [(i * (N_ + 1) + N_, nv + i, nv + i + 1, (i + 1) * (N_ + 1) + N_) for i in range(12)]; mesh("panel", V, F, (a_, b_)[k % 2], None, True, 60)
    wd = scanned("pole", "walnut_veneer_02", .5, (1, .62, .36), .8, 1, 1, (.2, .4), .2, .001); tube("pole", [(top.x, top.y, 0), (top.x, top.y, top.z + .06)], .022, wd); ball((top.x, top.y, top.z + .08), .045, wd, 40)
    for x, y, t, c in ((.55, -.62, -8, (.80, .13, .07)), (1.22, -.42, -13, (.06, .36, .42))):
        nx, ny = 160, 330; gx, gy = np.meshgrid(np.linspace(-.29, .29, nx), np.linspace(-.66, .66, ny)); gz = .034 + .007 * smooth_noise((ny, nx), 22, int(x * 100)) + .004 * smooth_noise((ny, nx), 7, 9) + .012 * np.exp(-((gy + .25 + gx * .5) / .03) ** 2); i = np.arange(nx * ny).reshape(ny, nx); o = mesh("towel", np.stack([gx.ravel(), gy.ravel(), np.maximum(gz, .016).ravel()], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), stripes((.95, .90, .80), c, 3.4), None, True, 180); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .012; o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(t))
        fr = principled("fringe", (.93, .87, .76), .95)[0]
        for e in (-.66, .66):
            for k in range(46): px = -.285 + k * .0127; P = [Vector((px, e, .014)), Vector((px + Q.normal(0, .004), e + math.copysign(.025, e), .010)), Vector((px + Q.normal(0, .008), e + math.copysign(.055, e), .004))]; f = tube("fr", P, .0022, fr); f.location = (x, y, 0); f.rotation_euler = (0, 0, math.radians(t))
    boater((.60, -.95, .062), (4, 3, 30)); bpy.context.view_layer.update(); eye(4.6, (.12, -.22, .2), 1.0)


def star(big):
    T.light(44); size(800, 800); catch(); q = np.random.default_rng(3 if big else 8); n = 620; R = .105; gx, gy = np.meshgrid(np.linspace(-.13, .13, n), np.linspace(-.13, .13, n)); r = np.hypot(gx, gy); a = np.arctan2(gy, gx) + .22 * r / .1 * (1 if big else -1); k = np.round(a / (2 * np.pi / 5)); da = np.abs(a - k * 2 * np.pi / 5); L = R * np.array([1, .94, 1.04, .90, .98])[k.astype(int) % 5]; along = r * np.cos(da); off = r * np.sin(np.minimum(da, np.pi / 2)); w = np.clip(.033 * (1 - along / L) ** .62 * (along < L) + .004 * (along < L), 0, 1); w = np.maximum(w, np.sqrt(np.clip(.034 ** 2 - along ** 2, 0, 1))); d = np.clip(1 - (off / np.maximum(w, 1e-5)) ** 2, 0, 1) * (w > .0005); z = .020 * np.sqrt(d) * np.clip(1.15 - along / L * .75, .25, 1)
    bumps = np.zeros((n, n))
    for _ in range(1500):
        i, j = q.integers(8, n - 8, 2)
        if d[i, j] > .15: bumps[i, j] = q.uniform(.5, 1)
    ridge = np.exp(-(off / .0022) ** 2) * (np.sin(along * 900) > .2); z = z + (gaussian_filter(bumps, 3.0) * 52 * .0016 + ridge * .0020) * (d > .1); m, nn, l, b = principled("starfish", (.78, .22, .07) if big else (.86, .52, .26), .62); vc = nn.new("ShaderNodeVertexColor"); vc.layer_name = "c"; l.new(vc.outputs["Color"], b.inputs["Base Color"]); b.inputs["Subsurface Weight"].default_value = .12; tc = nn.new("ShaderNodeTexCoord"); bump_from(nn, l, b, noise(nn, l, 420, 5, tc.outputs["Object"]), .5, .0008)
    keep = z > .0004; i = np.arange(n * n).reshape(n, n); ok = keep[:-1, :-1] & keep[:-1, 1:] & keep[1:, 1:] & keep[1:, :-1]; F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[ok]; use = np.unique(F); new = -np.ones(n * n, int); new[use] = np.arange(len(use)); V = np.stack([gx.ravel(), gy.ravel(), z.ravel()], 1)[use]; o = mesh("star", V.tolist(), new[F].tolist(), m, None, True, 180); base = np.array((.80, .20, .055) if big else (.88, .50, .22)); pale = np.array((.98, .62, .34) if big else (.98, .80, .54)); t = np.clip(gaussian_filter(bumps, 2.6) * 45 + ridge * .8 + (1 - d) * .3, 0, 1).ravel()[use][:, None]; C_ = np.concatenate([base * (1 - t) + pale * t, np.ones((len(use), 1))], 1); o.data.color_attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", C_.astype(np.float32).ravel()); eye(.30)


def fronds():
    """only the shadow: two palm leaves reaching in from the right"""
    world((1, 1, 1), 1); size(1200, 1200); bpy.context.scene.view_settings.view_transform = "Standard"; m = principled("k", (0, 0, 0), 1)[0]
    for a, b, d in (((1.25, .20, 0), (-.60, -.12, .02), .02), ((1.25, .62, 0), (-.20, .55, .02), .03), ((1.20, -.05, 0), (.10, -.66, .02), .02)): frond(Vector(a), Vector(b), d, m, .30, 46)
    c = camera((0, 0, 6), (0, .0001, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = 2.0; c.constraints.clear(); c.rotation_euler = (0, 0, 0)


if __name__ == "__main__":
    reset(540, 960, 64) if TEST else reset(1080, 1920, 320); bpy.context.scene.cycles.adaptive_threshold = .03 if TEST else .01; T.TEST = TEST; {"boat": boat, "camp": camp, "star": lambda: star(True), "star2": lambda: star(False), "frond": fronds}[NAME](); render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))
