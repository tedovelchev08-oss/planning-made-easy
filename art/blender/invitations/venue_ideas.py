"""Three more venues, by day, to choose from (instead of the cliff in bold_ideas.py).
  blender -b --python-use-system-env -P venue_ideas.py -- balloons|chateau|pavilion <out dir> [test]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bold_ideas as B
from bold_ideas import *
from bold_ideas import I
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME, OUT = ARGS[:2]; TEST = "test" in ARGS
AFTER = I.AFTER; noon = lambda **k: (B.day(**k), globals().update({n: getattr(B, n) for n in ("scanned", "principled", "glow", "water", "grade")}))


def roses_():
    return [rose_mesh(a, o, 60 + a, .03) for a, o in ((22, .8), (30, 1.0))], [veined("b%d" % i, *c) for i, c in enumerate(PINKS)]


def balloon(loc, R, colours, seed=0, near=False, turn=0.0):
    """24 gores, each swelling between its seams; a skirt, a basket on ropes"""
    N, M, S = 24, 44, 6; P = []
    for j in range(M + 1):
        t = j / M; a = math.pi * t; r = math.sin(a); z = -math.cos(a); k = 1 if z > -.1 else 1 - .34 * ((-.1 - z) / .9) ** 1.2; P.append((r * k if t > .06 else None, z * (1.0 if z > 0 else 1.22)))
    P = [p for p in P if p[0] is not None]; mats = [m for m in colours]; W = N * S; V, F, idx = [], [], []
    for r, z in P:
        for i in range(W): a = 2 * math.pi * i / W + turn; b = 1 + .030 * abs(math.sin(i / S * math.pi)) * min(1, r * 1.6); V.append((R * r * b * math.cos(a), R * r * b * math.sin(a), R * z))
    for j in range(len(P) - 1):
        for i in range(W): F.append((j * W + i, j * W + (i + 1) % W, (j + 1) * W + (i + 1) % W, (j + 1) * W + i)); idx.append((i // S + (j // 9 if seed % 3 == 1 else 0)) % len(mats))
    o = mesh("balloon", V, F, mats[0], None, True, 60); [o.data.materials.append(m) for m in mats[1:]]; o.data.polygons.foreach_set("material_index", idx); o.location = loc; x, y, z = loc; zf = z + R * P[0][1]; rf = R * P[0][0]; h = R * .30; b = R * .115; wk = bpy.data.materials.get("wicker") or scanned("wicker", "wood_table_worn", .7, (1.5, 1.05, .62), .9, 1.2, 1, (.7, .9), 1.0, .01); ro = bpy.data.materials.get("ropes") or principled("ropes", (.55, .42, .26), .8)[0]
    box("basket", (2 * b, 2 * b, 1.7 * b), (x, y, zf - h - .85 * b), wk, .15 * b); box("rim", (2.2 * b, 2.2 * b, .22 * b), (x, y, zf - h), wk, .1 * b); [tube("rope", [(x + s * rf * .7, y + q_ * rf * .7, zf), (x + s * b, y + q_ * b, zf - h)], .006 * R if not near else .004 * R, ro) for s in (-1, 1) for q_ in (-1, 1)]; return Vector((x, y, zf - h)), b


def balloons():
    """rows of roses running to the horizon, and the guests' balloons going up over them"""
    noon(az=-50, el=38, k=5.2, tints={"wicker": (1.5, 1.05, .62)}, hillsides=((.40, .62, .82), (.24, .48, .40)), warm=(1, .91, .76), up=1.1, cloud=((-190, 700, 70, 330, 0, "d"), (190, 760, 60, 320, 1, "d"), (0, 900, 40, 700, 1, "d"))); q = np.random.default_rng(5); me, cs = roses_(); hills(900, 70, (0, 0, 0), 8, 900); hills(560, 34, (0, 0, 0), 14, 700)
    ea = scanned("earth", "coast_sand_01", 3, (.95, .66, .42), .6, 1, 1.2, (.9, 1), 1.0, .03); mesh("ground", [(-500, -10, 0), (500, -10, 0), (500, 560, 0), (-500, 560, 0)], [(0, 1, 2, 3)], ea, None, False); lm = leaf_mat("g", (.04, .16, .03), (.24, .44, .08)); P, D = [], []
    def bush(seed):
        r = np.random.default_rng(seed); pts, dirs, os_ = [], [], []
        for _ in range(420): d = r.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); p = Vector((d[0] * .46, d[1] * .62, .12 + d[2] * .62)) * float(r.uniform(.8, 1.0)); pts.append(p); dirs.append(Vector(d) + Vector(r.normal(0, .5, 3)))
        L = [leaves("green", pts, dirs, .13, lm)]
        for _ in range(38): d = r.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); L.append(put(me[int(r.integers(2))], cs[int(r.choice(4, p=[.40, .20, .22, .18]))], Vector((d[0] * .50, d[1] * .66, .14 + d[2] * .66)), d, r.uniform(.16, .24)))
        return joined(L)
    Bs = [bush(s) for s in range(3)]
    for row in range(-16, 17):
        for y in np.arange(-1.0, 60, .95):
            x = row * 1.75 + (.875)
            if abs(x) > 3 + y * .62: continue
            again(Bs[int(q.integers(3))], (x + q.normal(0, .04), y, 0), (0, 0, q.uniform(0, 6.28)), q.uniform(.85, 1.1))
    bl = principled("far", (.80, .24, .36), 1)[0]; gr = principled("farg", (.16, .34, .10), 1)[0]; [(box("row", (.9, 380, .8), (r * 1.75 + .875, 250, .3), gr, .1), box("row", (.7, 380, .3), (r * 1.75 + .875, 250, .72), bl, .1)) for r in range(-150, 151)]
    feathers("pet", [((q.normal(0, .5), q.uniform(-2, 16), .03), (*q.normal(0, 1, 2), 0), (0, 0, 1), .09, .04, .1) for _ in range(420)], translucent("lp", (.98, .42, .54), (1.0, .70, .76), .5, .3, 9), 5)
    silk = lambda n, c: translucent(n, c, tuple(min(1, v * 1.1 + .04) for v in c), .45, .30, 3); a, b, c, d, e, f = silk("s1", (.94, .16, .28)), silk("s2", (.98, .92, .82)), silk("s3", (1.0, .60, .16)), silk("s4", (.98, .52, .58)), silk("s5", (.10, .42, .72)), silk("s6", (.98, .80, .30))
    T = [(-3.4, 22, 11.8, 4.3, (d, b), 0), (6.2, 34, 16.5, 4.6, (a, b, c), 1), (-13, 60, 21, 5, (f, b), 0), (4, 74, 32, 5.2, (e, b), 0), (17, 84, 16, 5, (d, a), 2), (-26, 110, 38, 6, (a, c), 1), (-6, 130, 24, 6, (c, b), 0), (24, 150, 50, 6, (f, a, b), 1), (-34, 170, 22, 6, (e, f), 0), (10, 190, 20, 6, (b, d), 0), (44, 210, 34, 6, (a, b), 0), (-12, 230, 58, 6, (d, f, b), 1), (-60, 260, 52, 6, (b, a), 0), (30, 280, 18, 6, (c, f), 0)]
    for i, (x, y, z, R, k, s) in enumerate(T):
        p, w = balloon((x, y, z), R, k, s, i < 2, i * .7)
        if i < 2: [put(me[int(q.integers(2))], cs[int(q.integers(4))], p + Vector((w * 1.15 * math.cos(t) * (1.25 if abs(math.sin(2 * t)) > .7 else 1), w * 1.15 * math.sin(t), q.normal(0, .05))), (math.cos(t), math.sin(t), .4), q.uniform(.2, .32)) for t in np.linspace(0, 6.28, 46)]
    cam = camera((0, -3.6, 1.55), (0, 20, 7.4), 27); cam.data.clip_end = 9000; rich(1.2, 1.12)


def chateau():
    """a white palace at the end of its water, with every fountain up"""
    noon(az=-55, el=44, k=5.0, tints={"wall": (1.08, .92, .72), "slate": (.085, .10, .135), "pane": (.012, .018, .026)}, hillsides=((.36, .56, .62), (.14, .36, .16)), sea=(.004, .16, .24), cloud=((-190, 700, 95, 330, 0, "a"), (210, 760, 130, 340, 1, "a"), (0, 900, 60, 760, 1, "d"))); q = np.random.default_rng(9); wl = scanned("wall", "Travertine009", 5, (.95, .89, .78), .4, 1.1, .6, (.6, .85), .4, .01); sl = principled("slate", (.10, .17, .30), .45)[0]; pn = principled("pane", (.05, .10, .18), .08)[0]; wh = principled("white", (.95, .93, .88), .7)[0]; gd = brass("gild", GOLD, .25, False); Y = 74; Qs, Fr = [], []
    def wing(x, w, h, roof, proud, bays, floors=3):
        y = Y - proud; box("wing", (w, 9 + proud, h), (x, y + (9 + proud) / 2, h / 2), wl, .05); [box("band", (w + .5, .5, .34), (x, y, z), wh, .05) for z in (h, h * .37, h * .69)]; a, b = w / 2 + .3, w / 2 - roof * .42; m = mesh("roof", [(x - a, y - .3, h), (x + a, y - .3, h), (x + a, y + 9 + proud, h), (x - a, y + 9 + proud, h), (x - b, y + roof * .42, h + roof), (x + b, y + roof * .42, h + roof), (x + b, y + 8 + proud - roof * .42, h + roof), (x - b, y + 8 + proud - roof * .42, h + roof)], [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)], sl, None, False); box("crest", (2 * b, .16, .3), (x, y + roof * .42, h + roof), gd, .03)
        for i in range(bays):
            xx = x + (i - (bays - 1) / 2) * w / bays; ww = min(1.15, w / bays * .48)
            for z, hh in ((h * .06, h * .25), (h * .42, h * .22), (h * .73, h * .16)): Qs.append((xx, y - .06, z, ww, hh)); Fr.append((xx, y - .03, z - .12, ww + .34, hh + .30))
            box("dorm", (ww + .4, 1.2, roof * .34), (xx, y + .35, h + roof * .20), wh, .05); Qs.append((xx, y - .27, h + roof * .09, ww * .8, roof * .22)); lathe("dc", [(0, .5), (.35 * ww, .4), (.75 * ww, 0)], sl, 24).location = (xx, y + .1, h + roof * .37)
            box("pil", (.22, .16, h), (xx + w / bays / 2, y - .05, h / 2), wh, .03)
    wing(0, 11, 13.5, 6.0, 3.0, 5); [wing(s * 12.6, 14.4, 10.6, 4.2, 0, 7) for s in (-1, 1)]; [wing(s * 23, 7, 12.4, 6.0, 2.4, 3) for s in (-1, 1)]
    for s in (-1, 1):
        for x in (6.1, 19.2, 26.8): lathe("tower", rounded([(0, 0), (1.55, 0), (1.55, 14.4), (1.85, 14.7), (1.85, 15.1), (0, 15.1)], .05), wl, 48).location = (s * x, Y - 2.8, 0); lathe("cone", [(1.95, 0), (1.35, 2.0), (.62, 4.8), (.10, 7.6), (0, 7.8)], sl, 48).location = (s * x, Y - 2.8, 15.1); ball((s * x, Y - 2.8, 23.0), .2, gd, 20); [Qs.append((s * x, Y - 2.8 - 1.57, z, .55, 1.7)) for z in (2.2, 6.4, 11)]
    quads("frames", Fr, wh); quads("panes", Qs, pn); mesh("ped", [(-4.4, Y - 3.4, 13.5), (4.4, Y - 3.4, 13.5), (0, Y - 3.4, 16.6), (-4.4, Y - 2.4, 13.5), (4.4, Y - 2.4, 13.5), (0, Y - 2.4, 16.6)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], wh, None, False); ball((0, Y - 3.45, 14.6), .62, gd, 40)
    gv = scanned("gravel", "coast_sand_01", 3, (1.25, 1.10, .86), .4, 1, 1.0, (.9, 1), .8, .01); lw = scanned("lawn", "coast_sand_01", 2, (.22, .50, .10), .9, 1, 1.0, (.9, 1), 1.0, .03); mesh("ground", [(-300, -12, 0), (300, -12, 0), (300, 500, 0), (-300, 500, 0)], [(0, 1, 2, 3)], gv, None, False); hw = 2.5; y0, y1 = -3.5, 58
    box("pool", (2 * hw, y1 - y0, .02), (0, (y0 + y1) / 2, .012), gv, .001); o = mesh("w", [(-hw, y0, .10), (hw, y0, .10), (hw, y1, .10), (-hw, y1, .10)], [(0, 1, 2, 3)], None, None, False); water("lake", (.004, .16, .24), .02, 2.4, 1, .22, .03, -40, 5000, 5001, 1); o.data.materials.append(bpy.data.materials["lake"]); mb = scanned("rim", "Marble012", 3, (1, .97, .92), .3, 1, 1, (.3, .5), .3, .002)
    for s in (-1, 1): box("rim", (.55, y1 - y0 + 1.1, .42), (s * (hw + .27), (y0 + y1) / 2, .15), mb, .06); box("lawn", (5.4, 58, .10), (s * 7.6, 27, .03), lw, .05); box("hedge", (.6, 58, .5), (s * 4.7, 27, .25), lw, .08)
    box("rim", (2 * hw + 1.1, .55, .42), (0, y1 + .27, .15), mb, .06); me, cs = roses_(); lm = leaf_mat("g", (.03, .13, .03), (.16, .36, .07)); P, D = [], []
    for s in (-1, 1):
        for y in np.arange(-2, 56, .24):
            for _ in range(5 if y < 18 else 2): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); p = Vector((s * (3.75 + d[0] * .40), y + q.normal(0, .1), .16 + d[2] * .40)); put(me[int(q.integers(2))], cs[int(q.choice(4, p=[.42, .14, .26, .18]))], p, d, q.uniform(.15, .25)); P.append(p); D.append(q.normal(0, 1, 3)); P.append(p + Vector((0, .05, -.05))); D.append(d)
        for y in np.arange(4, 60, 7.0):
            for _ in range(2600): t = q.uniform(0, 1); r = .95 * (1 - t) + .05; a = q.uniform(0, 6.283); P.append((s * 7.6 + r * math.cos(a), y + r * math.sin(a), .5 + 3.6 * t)); D.append((math.cos(a), math.sin(a), .5))
        for _ in range(60): x, y = s * q.uniform(30, 62), q.uniform(60, 100); o = ball((x, y, q.uniform(5, 9)), q.uniform(5, 8), bpy.data.materials["lawn"], 24); o.scale.z = 1.25
    leaves("green", P, D, .15, lm); drop = principled("spray", (.94, .97, 1), .2)[0]; drop.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.85, .93, 1, 1); drop.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .55; X = []
    def jet(x, y, vx, vy, h, n):
        for _ in range(n): t = q.uniform(0, 1) ** .9; z = h * 4 * t * (1 - t); sp = .015 + .10 * t * t; X.append(((x + vx * t + q.normal(0, sp), y + vy * t + q.normal(0, sp), .12 + z + q.normal(0, sp)), q.uniform(.008, .022) * (1 + .4 * (y > 20))))
    for y in np.arange(7, 56, 5.5): [jet(s * (hw - .1), y, -s * (hw - .35), 0, 2.5, 620) for s in (-1, 1)]
    for a in np.linspace(0, 6.283, 14)[:-1]: jet(0, 60, 2.0 * math.cos(a), 2.0 * math.sin(a), 6.5, 420)
    [X.append(((q.normal(0, .10), 60 + q.normal(0, .1), q.uniform(.1, 10.5)), q.uniform(.02, .05))) for _ in range(1600)]; d0 = kept(ball((0, 0, 0), 1, drop, 8)); [again(d0, p, (0, 0, 0), r) for p, r in X]; feathers("pet", [((q.uniform(-2.3, 2.3), q.uniform(-3, 26), .115), (*q.normal(0, 1, 2), 0), (0, 0, 1), .10, .045, .12) for _ in range(300)], translucent("lp", (.98, .42, .54), (1.0, .70, .76), .5, .3, 9), 5)
    cam = camera((0, -8.2, 2.25), (0, 40, 6.6), 32); cam.data.clip_end = 9000; rich(1.18, 1.12)


def pavilion():
    """a glass house on a lake between snow mountains, with a jetty of flowers out to it"""
    noon(az=-62, el=42, k=5.4, tints={}, hillsides=(), sea=(.002, .26, .27), up=1.15, cloud=((-900, 2900, 950, 900, 0, "d"), (900, 3000, 1000, 1000, 1, "a"))); q = np.random.default_rng(12); K_ = 420
    def mountains(y0, depth, top, wid, seed, floor):
        X, T = np.meshgrid(np.linspace(-wid, wid, K_), np.linspace(0, 1, K_ // 2)); N = sum(np.abs(smooth_noise((K_ // 2, K_), s, seed + i)) * 0 + (1 - np.abs(smooth_noise((K_ // 2, K_), s, seed + i) / np.abs(smooth_noise((K_ // 2, K_), s, seed + i)).max())) * w for i, (s, w) in enumerate(((26, .55), (12, .26), (5, .12), (2.2, .05)))); N = (N - N.min()) / np.ptp(N); Z = top * np.clip(T * 1.5, 0, 1) ** 1.1 * (.25 + .75 * N) * (.55 + .6 * np.abs(X / wid) ** .8) - floor; i = np.arange(X.size).reshape(X.shape); return mesh("mountain", np.stack([X.ravel(), (y0 + depth * T).ravel(), Z.ravel()], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), None, None, True, 180)
    def rock(snow, haze_):
        m, n, l, b = principled("rock%d" % snow, (.3, .3, .32), .95); g = n.new("ShaderNodeNewGeometry"); p = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Position"], p.inputs[0]); nz = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], nz.inputs[0]); no = noise(n, l, .02, 8, g.outputs["Position"], -90, 90); ad = n.new("ShaderNodeMath"); l.new(p.outputs["Z"], ad.inputs[0]); l.new(no, ad.inputs[1]); mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = snow - 40; mr.inputs["From Max"].default_value = snow + 60; l.new(ad.outputs[0], mr.inputs["Value"]); st = n.new("ShaderNodeMapRange"); st.inputs["From Min"].default_value = .32; st.inputs["From Max"].default_value = .50; l.new(nz.outputs["Z"], st.inputs["Value"]); mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; l.new(mr.outputs[0], mu.inputs[0]); l.new(st.outputs[0], mu.inputs[1])
        w = n.new("ShaderNodeMapRange"); w.inputs["From Min"].default_value = snow * .25; w.inputs["From Max"].default_value = snow * .62; l.new(ad.outputs[0], w.inputs["Value"]); mix = lambda a, bb, f: (lambda x: (x.__setattr__("data_type", "RGBA"), l.new(f, x.inputs["Factor"]), [(l.new(v, x.inputs[k]) if not isinstance(v, tuple) else setattr(x.inputs[k], "default_value", (*v, 1))) for k, v in (("A", a), ("B", bb))], x.outputs["Result"])[-1])(n.new("ShaderNodeMix")); c = mix((.014, .050, .024), (.20, .21, .25), w.outputs[0]); c = mix(c, (.93, .95, 1.0), mu.outputs[0]); hz = n.new("ShaderNodeValue"); hz.outputs[0].default_value = haze_; c = mix(c, (.42, .62, .86), hz.outputs[0]); l.new(c, b.inputs["Base Color"]); return m
    mountains(1500, 1300, 1250, 1900, 4, 20).data.materials.append(rock(300, .16)); a = mountains(480, 460, 400, 950, 11, 14); a.data.materials.append(rock(215, .05)); fir = leaf_mat("fir", (.02, .09, .05), (.05, .20, .08))
    water("sea", (.002, .26, .27), .02, .9, 1.6, .16, .05, 0, -30, 540, 1500); st = principled("steel", (.95, .95, .93), .35)[0]; gl = glass("panes", (.92, .98, .97), 1.45, 0); wd = scanned("deck", "wood_table_worn", 1.4, (2.6, 2.0, 1.45), .35, 1.2, .9, (.6, .8), .6, .003); Y = 26; W, H, D_ = 3.6, 4.2, 5.4
    [box("board", (2.1, .19, .05), (q.normal(0, .008), y, .34), wd, .008) for y in np.arange(-6, Y - D_ - .8, .205)]; [box("beam", (.12, Y, .2), (s * .85, Y / 2 - 6, .2), wd, .01) for s in (-1, 1)]; [lathe("pile", [(0, -1), (.10, -1), (.10, .34), (0, .34)], wd, 20).__setattr__("location", (s * 1.0, y, 0)) for s in (-1, 1) for y in np.arange(-4, Y - 6, 2.6)]; box("base", (2 * W + 2.4, 2 * D_ + 2.4, .30), (0, Y, .22), wd, .03)
    roof = lambda x: H + 2.6 * (1 - abs(x) / W) ** .75 if abs(x) < W else H; xs = np.linspace(-W, W, 25); T = .045
    for y in np.linspace(Y - D_, Y + D_, 8): tube("arch", [(-W, y, .35)] + [(x, y, roof(x)) for x in xs] + [(W, y, .35)], T, st)
    for x in np.linspace(-W, W, 9): [tube("mull", [(x, y, .35), (x, y, roof(x))], .028, st) for y in (Y - D_, Y + D_) if not (abs(x) < 1.0 and y < Y)]; tube("purlin", [(x, Y - D_, roof(x)), (x, Y + D_, roof(x))], .028, st)
    for z in (1.5, 2.85, H): [tube("rail", [(s * W, Y - D_, z), (s * W, Y + D_, z)], .025, st) for s in (-1, 1)]; [tube("rail", [(a_, Y - D_, z), (b_, Y - D_, z)], .025, st) for a_, b_ in ((-W, -.9), (.9, W))]
    mesh("skin", [(x, y, roof(x)) for y in (Y - D_, Y + D_) for x in xs], [(i, i + 1, i + 26, i + 25) for i in range(24)], gl, None, False); [mesh("side", [(s * W, Y - D_, .35), (s * W, Y + D_, .35), (s * W, Y + D_, H), (s * W, Y - D_, H)], [(0, 1, 2, 3)], gl, None, False) for s in (-1, 1)]; tube("finial", [(0, Y - D_, H + 2.6), (0, Y - D_, H + 3.5)], .03, st); ball((0, Y - D_, H + 3.5), .10, brass("g", GOLD, .25, False), 24)
    me, cs = roses_(); P, G_ = [], []
    def flower(p, d, z): d = Vector(d); put(me[int(q.integers(2))], cs[int(q.choice(4, p=[.36, .18, .32, .14]))], Vector(p), d, z); [(P.append(Vector(p) + Vector(q.normal(0, .10, 3))), G_.append(d + Vector(q.normal(0, .7, 3)))) for _ in range(2)]
    for _ in range(900): x = q.uniform(-W, W); d = q.normal(0, 1, 3); d /= np.linalg.norm(d); flower((x + d[0] * .24, Y - D_ - .1 + d[1] * .2, roof(x) + d[2] * .26), (d[0], d[1] - .6, d[2]), q.uniform(.20, .36))
    for s in (-1, 1):
        for _ in range(520): z = 4.3 * q.random() ** 1.3; d = q.normal(0, 1, 3); d /= np.linalg.norm(d); flower((s * W + d[0] * .30, Y - D_ - .1 + d[1] * .25, .4 + z), (d[0], d[1] - .6, d[2]), q.uniform(.20, .36))
        for y in np.arange(-3.6, Y - 6, 1.55):
            for _ in range(46): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); flower((s * 1.02 + d[0] * .25, y + d[1] * .42, .38 + d[2] * .34), d, q.uniform(.14, .23))
    for _ in range(420): x, y = q.uniform(-W * .8, W * .8), q.uniform(Y - D_ * .8, Y + D_ * .8); flower((x, y, roof(x) - .25 - q.uniform(0, 1.0)), (*q.normal(0, 1, 2), -.8), q.uniform(.20, .32))
    leaves("green", P, G_, .13, leaf_mat("g", (.04, .16, .03), (.24, .42, .08))); pm = translucent("lp", (.98, .42, .54), (1.0, .70, .76), .5, .3, 9); feathers("pet", [((q.normal(0, .4), q.uniform(-5, Y - 6), .375), (*q.normal(0, 1, 2), 0), (0, 0, 1), .085, .038, .1) for _ in range(380)], pm, 5); feathers("afloat", [((q.normal(0, 3.4), q.uniform(-3, 22), .012), (*q.normal(0, 1, 2), 0), (0, 0, 1), .09, .04, .1) for _ in range(300)], pm, 5)
    cam = camera((0, -7.6, 2.05), (0, 26, 6.3), 33); cam.data.clip_end = 9000; rich(1.16, 1.10)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); reset(*((360, 640, 48) if TEST else (900, 1600, 200))); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .06 if TEST else .025; sc.cycles.transparent_max_bounces = 24; globals()[NAME](); shown()
    F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F); im = Image.open(F)
    for f in AFTER: im = f(im)
    im.convert("RGB").save(F[:-4] + ".jpg", quality=93)
