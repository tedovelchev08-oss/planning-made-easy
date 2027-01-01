"""The walk through the château: from its front door at noon, room after room, out to the garden at night.
  blender -b --python-use-system-env -P chateau_walk.py -- <room>-<tall|wide> <out dir> [test] [q1|half|q3] [every<n>] [frame ...]
  python chateau_walk.py join <tall|wide> <out dir> [test] [q1|half|q3]    the two layers laid together and graded: walk-<shape>/NNN.jpg, and walk.json
  ... film [test] [every<n>]    the ballroom as a real film instead: every one of its 30 pictures a second is a render, timed in seconds (REEL), into layers-film-<shape>
  ... front [test] [every<n>]   the same for the seven rooms before it (STOPS, legs()), from the front door to the ballroom's threshold, where film begins: layers-front-<shape>
  ... skip-<room>               a room left out, the one before it opening on the one after: "<before>-<shape> ... skip-<room>", then "<after>-<shape> ... skip-<room>"
  ... arrive                    the end of the opening film (chateau_opening.py): up to the front door, 60 pictures a second, into layers-arrive-<shape>
  ... p<width of a tall picture> s<samples>   a phone shows about 1400 across, so films are p1296 s32 (a third slower than 810 at 64, and much crisper): layers-...-p1296; join takes p1296 too
Every room keeps its own light and sky. While a pair of doors opens, the next room is taken from the same spot (layer b, only the doorway) and shows
through the hole that the first one (layer a) leaves there. Finished frames are skipped, so a run that stopped can simply be started again."""
import json, math, os, sys
import numpy as np
END = {"porch": (-9.0, 0), "hall": (0, 15), "gallery": (15, 30), "suite": (30, 42.5), "chapel": (42.5, 59.5), "orangery": (59.5, 74.5), "banquet": (74.5, 92.5), "ballroom": (92.5, 110.5), "garden": (110.5, 111.9)}; ORDER = list(END)
STEPS = {"porch": 16, "hall": 30, "gallery": 28, "suite": 28, "chapel": 34, "orangery": 28, "banquet": 34, "ballroom": 34, "garden": 16}; OFF = 116.8; DOOR = (5.4, 1.7)
smooth = lambda t: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(max(0.0, min(1.0, t)))
def knots(K, y): return next((a[1] + (b[1] - a[1]) * smooth((y - a[0]) / (b[0] - a[0])) for a, b in zip(K, K[1:]) if y < b[0]), K[-1][1]) if y > K[0][0] else K[0][1]
PART = {"q1": .25, "half": .5, "q3": .75}; part = lambda a: next((k for k in PART if k in a), "")
def way(at=0):
    """[(room, y)] for every picture; slower where there is something to read. at: pictures that far on the way from n to n + 1"""
    W = []
    for r in ORDER:
        a, b = END[r]; a, b = (a if r == "porch" else a - .3), (b if r == "garden" else b - .3); n = STEPS[r]; u = np.linspace(0, 1, 2001); v = 1 - .62 * np.exp(-((u - {"porch": .1, "ballroom": .40, "garden": 1}.get(r, .30)) / .15) ** 2); c = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; c /= c[-1]; W += [(r, float(a + (b - a) * np.interp(i / n, c, u) if False else a + (b - a) * np.interp(i / n, u, c))) for i in range(n)]
    W += [("garden", END["garden"][1])]; return [(r, y + (W[i + 1][1] - y) * at) for i, (r, y) in enumerate(W[:-1])] if at else W
def eye(y, wide):
    """where the camera stands (x, z), how far it turns to the left (degrees: after the dancing pair) and how far up it looks (metres over ten)"""
    x = knots([(93.6, 0), (100.2, 1.15), (102.6, 1.15), (107.0, 0)], y) if y > 60 else knots([(33, 0), (37, -.03), (41, 0)], y); z = knots([(75.0, 1.72), (81.2, 2.86), (84.4, 2.86), (90.4, 1.72)], y); p = knots([(74.8, 0), (79.0, 1), (84.5, 1), (90.4, 0)], y); w = knots([(93.4, 0), (100.6, 25), (102.0, 25), (106.4, 0)], y); g = knots([(106.6, 0), (111.2, 1)], y); return x, z, w, (1.55 - 1.45 * p + .22 * g) if not wide else (.9 - 1.15 * p + .65 * g)
def doork(y, r): return 0.0 if r == "garden" else smooth((DOOR[0] - (END[r][1] - .3 - y)) / (DOOR[0] - DOOR[1]))
def turn(y): return 165 * smooth((y - 93.0) / 14)


FPS = 30
# the film's legs, from one stop to the next: (from y, to y, how fast we go at each second, when the doors begin and end to swing)
REEL = [(92.2, 99.69, [(0, 0), (1.3, 1), (2.9, 1), (4.4, 0)], None), (99.69, 111.9, [(0, 0), (1.4, 1.7), (3.4, .48), (5.6, .58), (7.0, 1.7), (9.4, 0)], (3.0, 5.6))]
# where the way to the ballroom comes to rest: one place in every room, each with the room's best view
STOPS = [-9.0, 1.9, 16.5, 31.6, 48.5, 60.8, 78.0, 92.2]
def skipped(r):
    """a room left out: the one before it opens on the one after it. Returns (before, after, how far the way is shortened)"""
    i = ORDER.index(r); return ORDER[i - 1], ORDER[i + 1], END[r][1] - END[r][0]
def leg(a, b, d):
    P = d - 5.7 - a; Q = b - d + 3.7; v = 2.54 if P > 4.83 else max(.9, 2.54 * P / 4.83); h = max(0, (P - 4.83) / v); w = 2.54 if Q > 5.43 else (Q - .61) / 1.9; g = max(0, (Q - 5.43) / w)
    T = np.cumsum([0, 1.4, h, 2.0, 2.2, 1.4, g, 2.4]); T[-1] = math.ceil(T[-1] * FPS) / FPS; V = [0, v, v, .72, .87, w, w, 0]; K = [(float(t), q) for i, (t, q) in enumerate(zip(T, V)) if i == 0 or t > T[i - 1]]; return a, b, K, (float(T[3]) - .4, float(T[4]))
def legs():
    """the front film's legs, paced like the ballroom's: up to 2.5 m/s, then slowly (.7 to .9) while the doors swing, from 5.7 m to 3.7 m before them, and on"""
    return [leg(a, b, END[r][1] - .3) for r, a, b in zip(ORDER, STOPS, STOPS[1:])]
ARRIVE = (-14.6, 2.5, 60)  # the last of the opening film: out of the spray and up to the front door, where the walk begins (from y, seconds, pictures a second)
def arrive(): n = round(ARRIVE[1] * ARRIVE[2]); return [float(END["porch"][0] + (ARRIVE[0] - END["porch"][0]) * (1 - i / n) ** 2.4) for i in range(n + 1)]
def mode(A): return next((a for a in A if a == "arrive" or a.startswith("skip-")), "front" in A)
def reel(front=False):
    """[(room, y, how far the doors stand open, how far the fireworks are)] for every picture of the film; the legs meet in one shared picture"""
    F = []
    if str(front).startswith("skip-"):
        r0, r1, cut = skipped(front[5:]); d = END[r0][1] - .3; a, b, V, door = leg(STOPS[ORDER.index(r0)], STOPS[ORDER.index(r1)] - cut, d); T = V[-1][0]; n = round(T * FPS)
        def went(V, n, far): t = np.linspace(0, n / FPS, n * 20 + 1); v = np.array([knots(V, q) for q in t]); c = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; return (a + (far - a) * c / c[-1])[::20]
        V0 = leg(a, STOPS[ORDER.index(front[5:])], d)[2]; old = went(V0, round(V0[-1][0] * FPS), STOPS[ORDER.index(front[5:])]); c = went(V, n, b); k = int(door[1] * FPS); c = np.r_[old[:k], old[k] + (b - old[k]) * (c[k:] - c[k]) / (b - c[k])]   # until the doors stand open, step for step as in the whole walk: those pictures exist
        return [(r0, float(y), smooth((k / FPS - door[0]) / (door[1] - door[0])), 0.0) if y < d else (r1, float(y) + cut, 0.0, 0.0) for k, y in enumerate(c)]
    if front == "arrive": return [("porch", y, 0.0, 0.0) for y in arrive()]
    for a, b, V, door in (legs() if front else REEL):
        T = V[-1][0]; n = round(T * FPS); t = np.linspace(0, T, n * 20 + 1); v = np.array([knots(V, q) for q in t]); c = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; c = (a + (b - a) * c / c[-1])[::20]
        here = next(r for r in ORDER if a < END[r][1] - .3)
        for k in range(1 if F else 0, n + 1):
            if front: y = float(c[k]); r = next(r for r in ORDER if y < END[r][1] - .3); F.append((r, y, smooth((k / FPS - door[0]) / (door[1] - door[0])) if r == here else 0.0, 0.0)); continue
            q = k / FPS; o = smooth((q - door[0]) / (door[1] - door[0])) if door else 0.0; y = float(c[k]); F.append(("ballroom" if y < END["ballroom"][1] - .3 else "garden", y, o, max(0.0, (q - door[0]) / (T - .5 - door[0])) if door else 0.0))
    return F


def render():
    from bpy_extras.object_utils import world_to_camera_view as seen
    import chateau as H
    from chateau import bpy, scanned, grade, scrolls, Mats, Riches, doors, swing, camera, mesh, box, glow, principled, column, baluster, window, far, left, right, back, sweep, OGEE, BEAD, CORNICE, cornice, fix, garland, climber, orange_tree, again, lantern, panes, C, V3, _P, DW, DH, FIELD, Cloths, Silks, wedded, suit, bridal, glow_at, reset, shown, block, panel, flowers, rect, opened, quads
    P = next((int(a[1:]) for a in H.ARGS if a[0] == "p" and a[1:].isdigit()), 0); N_ = next((int(a[1:]) for a in H.ARGS if a[0] == "s" and a[1:].isdigit()), 64); room, shape = H.WHAT.split("-"); wide = shape == "wide"; TEST = "test" in H.ARGS; SUB = part(H.ARGS); AT = PART.get(SUB, 0); FRONT = mode(H.ARGS); FILM = FRONT or "film" in H.ARGS; every = next((int(a[5:]) for a in H.ARGS if a.startswith("every")), 1); F = reel(FRONT) if FILM else []; W = [f[:2] for f in F] or way(AT); K = [f[2] if f[0] != "garden" else 0.0 for f in F] or [doork(y, r) for r, y in W]; base = os.path.join(H.OUT, "layers-" + (FRONT + "-" if isinstance(FRONT, str) else "front-" if FRONT else "film-" if FILM else "") + shape + ("-" + SUB if SUB else "") + ("-p%d" % P if P else "") + ("-s%d" % N_ if "try" in H.ARGS else "") + ("-test" if TEST else "")); os.makedirs(base, exist_ok=True); prev = ORDER[ORDER.index(room) - 1] if room != "porch" else None; cut = 0
    if str(FRONT).startswith("skip-"): r0, r1, cut = skipped(FRONT[5:]); prev = r0 if room == r1 else None
    jobs = [(i, "b", y) for i, (r, y) in enumerate(W) if r == prev and K[i] > .002] + [(i, "a", y) for i, (r, y) in enumerate(W) if r == room]; jobs = [j for j in jobs if (j[0] in H.NUMS if H.NUMS else j[0] % every == 0)]; f_ = lambda i, l: os.path.join(base, ("%04d%s.png" if FRONT else "%03d%s.png") % (i, l)); jobs = [j for j in jobs if TEST or not os.path.exists(f_(*j[:2]))]
    if not jobs: return print("nothing left", room, shape)
    size = ((P * 16 // 9, P) if wide else (P, P * 16 // 9)) if P else (1536, 864) if wide else (810, 1440); reset(*((size[0] // 2, size[1] // 2, 24) if TEST else (*size, N_))); sc = bpy.context.scene; c_ = sc.cycles; c_.max_bounces = 10 if room == "orangery" else 6; c_.diffuse_bounces = 3; c_.glossy_bounces = 4; c_.transmission_bounces = 10 if room == "orangery" else 5; c_.adaptive_threshold = .045; c_.use_light_tree = True; c_.sample_clamp_indirect = 6; c_.caustics_reflective = c_.caustics_refractive = False
    grade(*(H.SKY_[room] if room != "porch" else (H.NOON, 1.2))); M = Mats(); S = scrolls(M); _P["S"] = S; _P["St"] = principled("stone_", (1, .98, .95), .04, .85)[0]; R = _P["R"] = Riches(M, H.OUT); H.BUILD.get(room, porch_(locals()))(M, S); c_.transparent_max_bounces = 40 if room in ("suite", "chapel", "ballroom", "garden") else 16; spin = None
    if room == "hall": [glow_at((s * 3.7, 12.9, 3.0), 55, (1, .86, .66), .25) for s in (-1, 1)]
    if room == "chapel": L = Silks(M, H.OUT); bridal(M, L, 1, (1.10, 55.9, .012), -78, False, 1.0, "altar"); suit(M, Cloths(M), (-.98, 55.95, .012), 72)
    if room == "ballroom":
        had = set(bpy.data.objects); wedded(M, Cloths(M), Silks(M, H.OUT), (0, 0, 0), 215, "dance"); spin = bpy.data.objects.new("spin", None); sc.collection.objects.link(spin); spin.location = (-1.20, 103.0, 0); [setattr(o, "parent", spin) for o in set(bpy.data.objects) - had if o is not spin and o.parent is None]; panes((-2.4, 97.9, 3.6), (-1.0, 102.9, 1.0), (1.4, 1.4), 95, (.96, .95, 1.0))
    if room == "garden": wedded(M, Cloths(M), Silks(M, H.OUT), (-.36, -.75, 0), 180, "altar"); panes((-3.2, -5.6, 3.4), (.2, -.6, 1.0), (1.2, 1.2), 150, (1, .80, .60)); panes((3.4, -4.2, 2.6), (.2, -.8, .9), (1, 1.4), 70, (.62, .72, 1)); [glow_at((x, .15, .9), 30, (1, .72, .44), .1) for x in (-1.3, 1.5)]
    D = None; Yd = END[room][1]
    if room != "garden":
        D = doors(Yd - .3, M, M.lacquer("face", H.FACE.get(room, (.008, .030, .15))), S); hold = bpy.data.materials.new("hold"); hold.use_nodes = True; n, l = hold.node_tree.nodes, hold.node_tree.links; ho = n.new("ShaderNodeHoldout"); l.new(ho.outputs[0], n["Material Output"].inputs["Surface"])
        tunnel = lambda name, w, h, d, m: mesh(name, [(-w, Yd + .001, -.03), (w, Yd + .001, -.03), (w, Yd + d, -.03), (-w, Yd + d, -.03), (-w, Yd + .001, h), (w, Yd + .001, h), (w, Yd + d, h), (-w, Yd + d, h)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (3, 2, 6, 7)], m, None, False)
        a = tunnel("holdout", DW + .28, DH + .22, 1.5, hold); a.visible_diffuse = a.visible_glossy = a.visible_transmission = a.visible_shadow = False; NEXT = {"porch": (.75, .72, .68), "hall": (.75, .30, .26), "gallery": (.72, .60, .54), "suite": (.75, .64, .52), "chapel": (.80, .52, .36), "orangery": (.45, .32, .20), "banquet": (.50, .30, .16), "ballroom": (.05, .07, .20)}; b = tunnel("spill", 2.2, 4.6, 1.45, glow("spill", NEXT[room], .55)); b.visible_camera = False
    cam = camera((0, 0, 1.72), (0, 10, 3), 20 if wide else 25); cam.data.clip_end = 9000; shown(); sc.render.image_settings.color_mode = "RGBA"; sc.render.use_crop_to_border = False; info = os.path.join(base, "cam-%s.json" % room); J = json.load(open(info)) if os.path.exists(info) else {}
    import time
    for i, layer, y in jobs:
        t = time.time(); x, z, w, p = eye(y, wide); o = OFF if room == "garden" else -cut if layer == "b" else 0; cam.location = (x, y - o, z); cam.rotation_euler = (math.pi / 2 + math.atan2(p, 10), 0, math.radians(w)); sc.render.use_border = False
        if D: swing(D, K[i] if layer == "a" else 0)
        if spin: spin.rotation_euler = (0, 0, math.radians(turn(y)))
        if room == "garden": bursts(F[i][3] if FILM else unfold(i + AT, way()))
        bpy.context.view_layer.update(); uv = lambda q: (lambda s: (round(s.x, 5), round(1 - s.y, 5), round(s.z, 3)))(seen(sc, cam, V3(q)))
        if layer == "b":
            yw = END[prev][1] - .3 - o; c = [uv((a, yw, b)) for a in (-DW - .1, DW + .1) for b in (-.1, DH + .1)]; sc.render.use_border = min(q[2] for q in c) > .3;  # in the doorway itself its corners fall behind the camera: take the whole picture
            sc.render.border_min_x, sc.render.border_max_x = max(0, min(q[0] for q in c)), min(1, max(q[0] for q in c)); sc.render.border_min_y, sc.render.border_max_y = max(0, 1 - max(q[1] for q in c)), min(1, 1 - min(q[1] for q in c))
        elif D: J["%03d" % i] = {"room": room, "y": round(y, 3), "open": round(K[i], 4), "leaves": [[uv(h.matrix_world @ V3((-s * a, -.004, b))) for a, b in ((.15, FIELD[2] - .05), (DW - .003, FIELD[2] - .05), (DW - .003, FIELD[1] + .05), (.15, FIELD[1] + .05))] for h, s in D]}
        else: J["%03d" % i] = {"room": room, "y": round(y, 3), "open": 0, "fountains": [uv(q) for q in ((-2.75, 6.6, 1.0), (2.75, 6.6, 1.0), (-2.7, 13.5, 1.2), (2.7, 13.5, 1.2), (-2.35, 23, 1.4), (2.35, 23, 1.4), (0, 29.5, .2))]}
        tmp = f_(i, layer)[:-4] + ".part.png"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, f_(i, layer)); json.dump(J, open(info, "w")); print("FRAME %d%s %.1f s" % (i, layer, time.time() - t), flush=True)


def unfold(i, W): f0 = next(j for j, (r, y) in enumerate(W) if r == "ballroom" and doork(y, r) > .002); return (i - f0) / (len(W) - 1 - f0)
def bursts(u):
    """the fireworks open one after another from the moment the doors do (u 0); all are full a little before the last picture (u 1)"""
    import bpy; from mathutils import Matrix, Vector; A = {}
    for o in bpy.data.objects:
        if "burst" in o: A.setdefault(tuple(round(v, 2) for v in o["burst"]), []).append(o)
    for n, c in enumerate(sorted(A, key=lambda c: (c[0] * 7.3) % 5.1)):
        t = max(0.0, min(1.0, (u + .10 - n * .62 / max(1, len(A) - 1)) / .32)); s = .34 + .66 * (1 - (1 - t) ** 3); v = Vector(c)
        for o in A[c]: o.matrix_world = Matrix.Translation(v) @ Matrix.Scale(s, 4) @ Matrix.Translation(-v); o.hide_render = t <= 0


def porch_(k):
    """the front door, noon: warm stone, four columns, roses, the hall's own carpet run out to meet you"""
    g = dict(k)
    def porch(M, S):
        for n_ in ("scanned", "mesh", "box", "column", "baluster", "window", "far", "sweep", "OGEE", "BEAD", "CORNICE", "cornice", "fix", "garland", "climber", "orange_tree", "again", "lantern", "panes", "C", "V3", "_P", "DW", "DH", "block", "opened", "quads", "principled", "flowers"): globals()[n_] = g[n_]
        R = _P["R"]; q = np.random.default_rng(3); Yf = -.3; f = far(Yf); st = scanned("ashlar", "Travertine009", 3, (1.0, .82, .60), .5, 1.10, .6, (.6, .85), .4, .006); T = 8.4; W = [(s * 5.0 - .72, s * 5.0 + .72, .9, 4.5, .72) for s in (-1, 1)] + [(x - .62, x + .62, 5.9, 7.5, .3) for x in (-5.0, 0, 5.0)]
        opened(f, -14, 14, 5.4, [(-DW, DW, 0, DH, 0)] + W[:2], st); opened(lambda a, b, d: f(a, b + 5.4, d), -14, 14, T - 5.4, [(a0, a1, b0 - 5.4, b1 - 5.4, ar) for a0, a1, b0, b1, ar in W[2:]], st); [window(f, *z[:4], M, z[4], .30, 2, 5 if z[2] < 3 else 3) for z in W]
        Jn = [(s * 7.7, Yf - .006, z, 12.6, .022) for s in (-1, 1) for z in np.arange(.5, 5.2, .47)]; hid = lambda x, z: any(a0 - .2 < x < a1 + .2 and b0 - .2 < z < b1 + .2 for a0, a1, b0, b1, _ in W) or abs(x) < 1.6; quads("joints", [(x, Yf - .006, z, .022, .47) for k_, z in enumerate(np.arange(.5, 5.0, .47)) for x in np.arange(-13.5 + .5 * (k_ % 2), 13.6, 1.0) if not hid(x, z + .2)] + [(x, Yf - .006, z, .5, .022) for z in np.arange(.5, 5.2, .47) for x in np.arange(-13.5, 13.6, .5) if not hid(x, z)], principled("mortar", (.42, .33, .22), .9)[0])
        for z, k_ in ((5.55, .9), (T + .1, 1.3)): sweep(f, [(14, z), (-14, z)], [(o * k_, d * k_) for o, d in CORNICE], M.white, False)
        bal = baluster(.80, M.white); [again(bal, (x, Yf - .25, T + .1)) for x in np.arange(-13.8, 13.9, .26)]; box("rail", (28, .24, .10), (0, Yf - .25, T + .95), M.white, .02); box("foot", (28, .26, .14), (0, Yf - .25, T + .09), M.white, .015); box("foot", (28, .72, .60), (0, Yf - .30, T - .26), M.white, .02);  # what the posts stand on: without it they hang in the air and the sky shows under them
        [lathe_urn(M, g, (x, Yf - .25, T + 1.0), q) for x in (-5.0, -1.9, 1.9, 5.0)]
        c = column(5.0, .27, M); [again(c, (s * x, Yf - 1.05, 0)) for s in (-1, 1) for x in (1.95, 2.85)]; box("balcony", (6.8, 1.55, .30), (0, Yf - .75, 5.15), M.white, .04); sweep(far(Yf - 1.52), [(3.4, 5.30), (-3.4, 5.30)], [(o * .5, d * .5) for o, d in CORNICE], M.white, False); [again(bal, (x, Yf - 1.42, 5.30)) for x in np.arange(-3.25, 3.3, .24)]; box("rail", (6.7, .20, .09), (0, Yf - 1.42, 6.14), M.white, .02); [garland(M, q, (x, Yf - 1.58, 6.06), (x + 1.3, Yf - 1.58, 6.06), .34) for x in np.arange(-3.25, 2.5, 1.3)]
        climber(M, q, [(-1.62, Yf - .16, .1), (-1.62, Yf - .16, 4.35)], .17, .20, .07); climber(M, q, [(1.62, Yf - .16, .1), (1.62, Yf - .16, 4.35)], .17, .20, .07); fix(S["crest"], f, 0, 4.72, 1.15, .06); [climber(M, q, [(s * 7.4, Yf - .1, 0), (s * 7.0, Yf - .1, 3.0), (s * 6.4, Yf - .1, 5.0), (s * 5.4, Yf - .1, 5.4)], .24, .2, .22) for s in (-1, 1)]
        mesh("gravel", [(-60, -60, -.03), (60, -60, -.03), (60, 0, -.03), (-60, 0, -.03)], [(0, 1, 2, 3)], scanned("gravel", "gravel_floor_02", 2.5, (1.0, .90, .74), .4, 1.15, 1.0, (.9, 1), .8, .01), None, False); box("land", (7.6, 2.9, .06), (0, Yf - 1.15, -.03), M.marble, .015); box("land", (9.0, 3.7, .06), (0, Yf - 1.5, -.045), M.marble, .015); box("sill", (2.4, .35, .02), (0, -.15, -.010), M.marble, .004); R.rug(.86, -4.6, -.36, "midnight")
        tr = [orange_tree(M, q, r_, 1.0) for r_ in (.60, .56)]; [again(tr[i % 2], (s * x, y, 0), (0, 0, i * 1.3), 1.15) for s in (-1, 1) for i, (x, y) in enumerate(((3.9, -2.2), (2.35, -4.6)))]; [lantern(M, (s * x, y, .015), k_, 0) for s in (-1, 1) for x, y, k_ in ((1.25, -2.4, 1.3), (1.42, -2.95, .95))]; [box("hedge", (.9, 9, .7), (s * 4.6, -9.6, .33), M.shade, .08) for s in (-1, 1)]; P = q.uniform(0, 1, (5200, 3)); from chateau import leaves; [leaves("hv", [(s * (4.10 + 1.0 * a), -14.2 + 9.2 * b, .05 + .72 * c_) for a, b, c_ in P], [tuple(v) for v in q.normal(0, 1, (5200, 3))], .12, M.citrus) for s in (-1, 1)]
        C.sun("sun", -112, 29, 6.2, .5, (1, .84, .62)); panes((0, .5, 3.0), (0, -4, 1), (2, 3), 1, (1, 1, 1))
    return porch
def lathe_urn(M, g, at, q):
    from chateau import lathe, rounded, flowers; lathe("urn", rounded([(0, 0), (.20, 0), (.20, .08), (.09, .14), (.12, .20), (.32, .42), (.35, .56), (0, .54)], .012), M.white, 48).location = at; flowers(M, q, [(at[0], at[1], at[2] + .72, .34)])


def join(shape, out, test, sub="", film=False, front=False, wide_="", lane=(0, 1)):
    from PIL import Image, ImageFilter
    tail = ("-" + sub if sub else "") + ("-" + wide_ if wide_ else "") + ("-test" if test else ""); shape = front + "-" + shape if isinstance(front, str) else "front-" + shape if front else "film-" + shape if film else shape; base = os.path.join(out, "layers-" + shape + tail); to = os.path.join(out, "walk-" + shape + tail); os.makedirs(to, exist_ok=True); F = reel(front) if film or front else []; W = [f[:2] for f in F] or way(PART.get(sub, 0)); K = [f[2] if f[0] != "garden" else 0.0 for f in F] or [doork(y, r) for r, y in W]; J = {}; lack = []; GL = {"garden": 1.0, "ballroom": 1.0, "banquet": 1.0}; O_ = [r for r in ORDER if r != str(front)[5:]]
    for f in os.listdir(base):
        if f.startswith("cam-"): J.update(json.load(open(os.path.join(base, f))))
    def bloom(a, k, lo=.72, r=.012):
        b = np.clip((a - lo) / (1 - lo), 0, 1) * a; w = a.shape[1]; s = np.zeros_like(a); im = Image.fromarray((b * 255).astype(np.uint8))
        for m, v in ((1, .5), (3, .3), (9, .2)): s += v * np.asarray(im.filter(ImageFilter.GaussianBlur(w * r * m)), np.float32) / 255 * (1 + m * .35)
        return 1 - (1 - a) * (1 - np.clip(s * k, 0, 1))
    for i, (r, y) in enumerate(W):
        if i % lane[1] != lane[0]: continue
        pa, pb = (os.path.join(base, ("%04d%s.png" if front else "%03d%s.png") % (i, l)) for l in "ab")
        if not os.path.exists(pa) or (K[i] > .002 and not os.path.exists(pb)): lack.append(i); continue
        fo = os.path.join(to, ("%04d.jpg" if front else "%03d.jpg") % i)
        if os.path.exists(fo) and os.path.getmtime(fo) > max(os.path.getmtime(p) for p in (pa, pb) if os.path.exists(p)): continue
        A = np.asarray(Image.open(pa).convert("RGBA"), np.float32) / 255; a, c = A[..., 3:], A[..., :3]
        if K[i] > .002: B = np.asarray(Image.open(pb).convert("RGBA"), np.float32) / 255; c = c * a + B[..., :3] * (1 - a)
        nx = O_[min(len(O_) - 1, O_.index(r) + 1)]; pv = O_[max(0, O_.index(r) - 1)]; e0, e1 = END[r]; k = GL.get(r, 0); k = k + (GL.get(nx, 0) - k) * .5 * smooth(1 - (e1 - .3 - y) / 3) + (GL.get(pv, 0) - k) * .5 * smooth(1 - (y - e0 + .3) / 3); g = c.mean(-1, keepdims=True); c = np.clip(g + (c - g) * 1.12, 0, 1); q = c * c * (3 - 2 * c); c = np.clip(c + (q - c) * .24, 0, 1); c = bloom(c, .55 * k) if k > .01 else c; Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)).save(fo, quality=95)
    json.dump({"rooms": {r: [i for i, w in enumerate(W) if w[0] == r][0] for r in ORDER if any(w[0] == r for w in W)}, "frames": J}, open(os.path.join(out, "walk-%s%s.json" % (shape, tail)), "w")); print("lane", lane, "missing", lack[:40])


if __name__ == "__main__":
    if sys.argv[1:2] == ["join"]: join(sys.argv[2], sys.argv[3], "test" in sys.argv, part(sys.argv), "film" in sys.argv, mode(sys.argv), next((a for a in sys.argv if a[0] == "p" and a[1:].isdigit()), ""), next((tuple(map(int, a[4:].split("/"))) for a in sys.argv if a.startswith("lane")), (0, 1)))
    else: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); render()
