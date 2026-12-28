"""What makes the castle a palace: gilded arabesques, painted skies, woven carpets, garlands of roses, and the things of the day itself
(luggage and golden keys, her shoes, rings, the cake, candelabra, lanterns). Used by chateau.py; the drawn ornament comes from ornament.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau_parts import *
from chateau_parts import I, _P
from PIL import Image, ImageFilter
SKIES = r"C:\Users\tedov\Desktop\Work\blender-library\skies"; whole = lambda L: (lambda m: (lambda me: (me.transform(m), me)[1])(joined(L)))((bpy.context.view_layer.update(), L[0].matrix_world.copy())[1])
RING = lambda n: np.linspace(0, 2 * math.pi, n + 1)[:-1]


class Riches:
    def __init__(s, M, folder):
        s.M = M; s.d = os.path.join(folder, "lace"); s.at = lambda n: os.path.join(s.d, n)
        if not os.path.exists(s.at("orn-carpet-midnight.jpg")): import ornament; ornament.draw(s.d)
        s.panel, s.frieze = s.gilt("orn-panel"), s.gilt("orn-frieze"); s.walnut = scanned("mahogany", "rosewood_veneer1", 1.1, (.42, .20, .13), 1.0, .95, 1.1, (.12, .24), .15, .0004)
        s.hide = scanned("hide", "Leather037", .7, (.42, .17, .075), 1.0, 1.0, 1.1, (.30, .48), .5, .0012); s.cream = scanned("creamhide", "leather_white", .7, (.92, .82, .66), .8, 1.0, 1.1, (.30, .48), .5, .0012); s.navy = scanned("navyhide", "leather_white", .7, (.030, .055, .17), 1.0, 1.0, 1.0, (.28, .45), .5, .0012); s.ribbon = principled("ribbon", (.50, .025, .055), .34)[0]
    def gilt(s, f):
        m, n, l, b = principled(f, (1.0, .69, .29), .24, 1.0); t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(s.at(f + ".png"), check_existing=True); t.image.colorspace_settings.name = "Non-Color"; t.image.alpha_mode = "CHANNEL_PACKED"; t.interpolation = "Cubic"; l.new(t.outputs["Alpha"], b.inputs["Alpha"]); bump_from(n, l, b, t.outputs["Color"], 1.0, .012); return m
    def gild(s, f, a0, a1, b0, b1, m=None, d=.010, rep=1, up=True):
        """gold drawn on a wall: the arabesque stands up it (its foot narrow), the frieze runs along it, rep times"""
        U = [(0, 0), (rep, 0), (rep, 1), (0, 1)]; U = U if up else [(u, 1 - v) for u, v in U]; mesh("gilt", [tuple(f(a, b, d)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], [(0, 1, 2, 3)], m or s.panel, U, False)
    def arabesque(s, f, a, b0, b1, w=9, up=True, d=.010): h = b1 - b0; w = min(w, h / 3 * 1.25); s.gild(f, a - w / 2, a + w / 2, b0, b1, None, d, 1, up)
    def border(s, f, a0, a1, b0, b1, d=.010): s.gild(f, a0, a1, b0, b1, s.frieze, d, max(1, round((a1 - a0) / (b1 - b0) / 4)))
    def woven(s, tone):
        k = "carpet-" + tone
        if k in _P: return _P[k]
        m, n, l, b = principled(k, (1, 1, 1), .9); t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(s.at("orn-%s.jpg" % k), check_existing=True); l.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Sheen Weight"].default_value = .18; b.inputs["Sheen Roughness"].default_value = .5; tc = n.new("ShaderNodeTexCoord"); x = noise(n, l, 420, 2, tc.outputs["Object"], 0, 1); bump_from(n, l, b, x, .5, .003); _P[k] = m; return m
    def rug(s, x, y0, y1, tone, z=.014, cx=0):
        """a runner x either side of the middle, its pattern running on; a fringe of gold at either end"""
        L = (y1 - y0) / (3 * x); L = max(1, round(L)) if L > 1.5 else L; box("pile", (2 * x, y1 - y0, z), (cx, (y0 + y1) / 2, z / 2 - .001), s.M.gold, .003); mesh("rug", [(cx - x, y0, z), (cx + x, y0, z), (cx + x, y1, z), (cx - x, y1, z)], [(0, 1, 2, 3)], s.woven(tone), [(0, 0), (1, 0), (1, L), (0, L)], False)
    def climb(s, cx, x, steps, tone, d=.010):
        """the same carpet up a stair: steps are its corners (y, z), from the foot; brass rods hold it"""
        D = np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(steps, steps[1:])])] / (3 * x); V, F, U = [], [], []
        for (y, z), t in zip(steps, D): V += [(cx - x, y, z), (cx + x, y, z)]
        for i in range(len(steps) - 1): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)); U += [(0, D[i]), (1, D[i]), (1, D[i + 1]), (0, D[i + 1])]
        mesh("climb", V, F, s.woven(tone), U, False); rod = kept(tube("rod", [(-x - .05, 0, 0), (x + .05, 0, 0)], .009, s.M.gold)); [again(rod, (cx, steps[i][0] - .004, steps[i][1] + .012)) for i in range(0, len(steps), 2)]
    def heaven(s, name="heaven", warm=1.0, crop=(0, .10, .36, .47), span=9.0, at=(0, 0), glow_=.10, tones=((.20, .42, .70), (.80, .70, .74), (1.0, .93, .82))):
        """a painted ceiling: real clouds, toned like an old fresco, rose where they turn to the light"""
        f = s.at("sky-%s.jpg" % name)
        if not os.path.exists(f):
            im = Image.open(os.path.join(SKIES, "kloofendal_48d_partly_cloudy_puresky.jpg")).convert("RGB"); W, H = im.size; im = im.crop((int(W * crop[0]), int(H * crop[1]), int(W * crop[2]), int(H * crop[3]))).resize((1800, int(1800 * (crop[3] - crop[1]) * H / ((crop[2] - crop[0]) * W))), Image.LANCZOS).filter(ImageFilter.MedianFilter(7)); a = np.asarray(im, np.float32) / 255; g = a.mean(-1, keepdims=True); g = np.clip((g - .22) / .62, 0, 1)
            lo, mid, hi = (np.array(c) for c in tones); mid = mid * (1 - .25 * warm) + np.array((1.0, .70, .60)) * .25 * warm; t = np.clip(g * 2, 0, 1); u = np.clip(g * 2 - 1, 0, 1); o = (lo * (1 - t) + mid * t) * (1 - u) + hi * u; o *= 1 + .05 * np.random.default_rng(3).normal(0, 1, g.shape); Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(f, quality=95)
        m, n, l, b = principled("fresco-" + name, (1, 1, 1), .8); t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f, check_existing=True); t.extension = "MIRROR"; tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); W, H = t.image.size; mp.inputs["Scale"].default_value = (1 / span, W / H / span, 1); mp.inputs["Location"].default_value = (.5 - at[0] / span, .5 - at[1] * W / H / span, 0); l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], t.inputs["Vector"]); l.new(t.outputs["Color"], b.inputs["Base Color"]); l.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow_; return m


    def overhead(s, z, tones, name, y, span=70, k=1.0, crop=(0, .08, .36, .47)):
        """a sky to look up into through glass: seen, but it neither lights the room nor keeps the sun out"""
        m = s.heaven(name, 0, crop, span, (0, y), k, tones); m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1); [m.node_tree.links.remove(l) for l in list(m.node_tree.links) if l.to_socket.name == "Base Color"]; o = mesh("overhead", [(-240, y - 240, z), (240, y - 240, z), (240, y + 240, z), (-240, y + 240, z)], [(0, 1, 2, 3)], m, None, False); o.visible_diffuse = o.visible_shadow = False


# ---------------------------------------------------------------- flowers
def flowers(M, q, spots, kinds=None, key="pinks", green=3):
    """round bouquets: (x, y, z, radius)"""
    me = _P.get("roses") or [rose_mesh(a, o, 60 + a, .03) for a, o in ((22, .8), (30, 1.0), (16, .5))]; _P["roses"] = me; cs = _P.get(key) or [veined("bq%s%d" % (key, i), *c) for i, c in enumerate(kinds or PINKS)]; _P[key] = cs; P, D = [], []
    for x, y, z, r in spots:
        for _ in range(int(130 * (r / .5) ** 1.6)): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = d[2] * .8 + .25; p = V3((x + d[0] * r * .92, y + d[1] * r * .92, z + d[2] * r * .85)); put(me[int(q.integers(len(me)))], cs[int(q.choice(len(cs), p=[.34, .24, .26, .16] if len(cs) == 4 else None))], p, d, q.uniform(.15, .25) * (.7 + .5 * r)); [(P.append(p + V3(q.normal(0, .06, 3))), D.append(V3(d) + V3(q.normal(0, .6, 3)))) for _ in range(green)]
    leaves("green", P, D, min(.12, .045 + .19 * min(r for *_, r in spots)), _P.get("leaf") or _P.setdefault("leaf", leaf_mat("lf", (.03, .13, .03), (.18, .36, .08))))
def along(a, b, sag, n):
    """where the flowers of a garland go: thick in its middle, thin at its ends"""
    a, b = V3(a), V3(b); return [(*(a.lerp(b, t) - V3((0, 0, sag * 4 * t * (1 - t)))), .070 + .055 * math.sin(math.pi * t)) for t in np.linspace(0, 1, n)]
def climber(M, q, path, thick=.16, step=.17, wander=.10, **k):
    """roses that have climbed along something for years"""
    P = [V3(p) for p in path]; S = []
    for a, b in zip(P, P[1:]): n = max(1, int((b - a).length / step)); S += [(*(a.lerp(b, (i + q.random()) / n) + V3(q.normal(0, wander, 3) * (1, .8, .6))), thick * q.uniform(.55, 1.15)) for i in range(n)]
    flowers(M, q, S, green=7, **k)
def garland(M, q, a, b, sag=.32, ends=True, **k):
    L = (V3(b) - V3(a)).length; S = along(a, b, sag, max(6, int(L / .13))); flowers(M, q, S + ([(*a, .115), (*b, .115)] if ends else []), **k)


# ---------------------------------------------------------------- light on a stand
def candelabrum(M, at, s=1.0, n=6, k=12, bloom_=None, q=None):
    """a gilded stand as tall as a man, seven candles; with flowers at its neck if a radius is given"""
    if "stand" not in _P: _P["stand"] = joined([lathe("tor", rounded([(0, 0), (.24, 0), (.24, .05), (.12, .14), (.06, .24), (.09, .40), (.05, .60), (.04, 1.05), (.08, 1.18), (.05, 1.30), (.16, 1.44), (.20, 1.52), (0, 1.52)], .008), M.gold, 48)] + [acanthus((0, .3), a, .34, M.gold) for a in (.9, 2.24)])
    x, y, z = at; again(_P["stand"], at, (0, 0, 0), s)
    for a in RING(n): c, d = math.cos(a), math.sin(a); tube("arm", [(x + r * s * c, y + r * s * d, z + h * s) for r, h in ((0, 1.50), (.14, 1.44), (.24, 1.58))], .010 * s, M.gold); candle(x + .24 * s * c, y + .24 * s * d, z + 1.585 * s, .20, M, .012)
    candle(x, y, z + 1.52 * s, .32, M, .014); k and glow_at((x, y, z + 2.05 * s), k); bloom_ and flowers(M, q, [(x, y, z + 1.36 * s, bloom_)])
def lantern(M, at, s=1.0, k=8):
    """brass and air, a candle inside"""
    if "lantern" not in _P:
        g = M.gold; L = [box("b", (.24, .24, .025), (0, 0, .012), g, .004), box("t", (.24, .24, .02), (0, 0, .40), g, .004)] + [box("p", (.014, .014, .38), (a * .105, b * .105, .21), g, .002) for a in (-1, 1) for b in (-1, 1)] + [box("m", (.007, .007, .38), (a, b, .21), g, .001) for a, b in ((0, .105), (0, -.105), (.105, 0), (-.105, 0))]
        r = lathe("roof", [(.165, .41), (.13, .45), (.07, .52), (.045, .53), (.045, .57), (0, .59)], g, 4); r.rotation_euler.z = math.pi / 4; L += [r, tube("ring", [(.045 * math.cos(a), 0, .63 + .045 * math.sin(a)) for a in RING(28)], .006, g, True)]; _P["lantern"] = joined(L)
    x, y, z = at; again(_P["lantern"], at, (0, 0, x * 3 + y), s); candle(x, y, z + .025 * s, .19 * s, M, .032 * s); k and glow_at((x, y, z + .30 * s), k, r=.03)


# ---------------------------------------------------------------- arriving
def trunk(R, at, size, m, turn=0):
    """a leather trunk: brass at its corners, two straps, a lock"""
    w, d, h = size; g = R.M.gold; L = [box("case", (w, d, h), (0, 0, h / 2), m, .018), box("lid", (w + .008, d + .008, .012), (0, 0, h * .66), g, .003)] + [box("strap", (.045, d + .012, h + .010), (s * w * .27, 0, h / 2), R.hide if m is not R.hide else R.navy, .008) for s in (-1, 1)] + [box("buckle", (.055, .010, .042), (s * w * .27, -d / 2 - .009, h * .56), g, .003) for s in (-1, 1)] + [box("corner", (.06, .06, .06), (a * (w / 2 - .024), b * (d / 2 - .024), (h - .024 if c else .024)), g, .012) for a in (-1, 1) for b in (-1, 1) for c in (0, 1)] + [box("lock", (.07, .012, .06), (0, -d / 2 - .006, h * .66), g, .004), tube("grip", [(-.07, -d / 2, h * .40), (-.06, -d / 2 - .035, h * .38), (.06, -d / 2 - .035, h * .38), (.07, -d / 2, h * .40)], .010, R.hide)]
    return again(whole(L), at, (0, 0, math.radians(turn)))
def hatbox(R, at, r, h, silk, tie=None):
    x, y, z = at; g = R.M.gold; lathe("hb", rounded([(0, 0), (r, 0), (r, h * .74), (r * 1.035, h * .74), (r * 1.035, h), (0, h)], .006), silk, 72).location = at; [tube("trim", [(x + r * k * math.cos(a), y + r * k * math.sin(a), z + b) for a in RING(60)], .004, g, True) for k, b in ((1.035, h * .745), (1.035, h * .985), (1.0, .012))]; t = tie or R.ribbon
    for a in (.3, .3 + math.pi / 2): P = [(math.cos(a) * u, math.sin(a) * u) for u in (-1, 1)]; [box("band", (.030, .004, h), (x + p[0] * r * 1.045, y + p[1] * r * 1.045, z + h / 2), t, .001).__setattr__("rotation_euler", (0, 0, a + math.pi / 2)) for p in P]; box("over", (2.09 * r, .030, .004), (x, y, z + h + .003), t, .001).rotation_euler = (0, 0, a)
    for s in (-1, 1): tube("loop", [(x + s * .085 * math.sin(math.pi * u) * (1 if u < .5 else 1), y - .02 + .05 * math.sin(2 * math.pi * u), z + h + .012 + .045 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 18)], .010, t)
def trolley(R, at, turn=0, q=None):
    """the porter's gilded cart, piled with what a weekend needs"""
    M, g = R.M, R.M.gold; had = set(bpy.data.objects); box("bed", (1.20, .64, .06), (0, 0, .235), g, .02); box("felt", (1.12, .56, .012), (0, 0, .270), scanned("felt", "velour_velvet", .9, (.34, .012, .028), 1.1, 1.0, 1, (.8, .95), .6, .003), .004)
    for x in (-1, 1):
        for y in (-1, 1): w = lathe("wheel", rounded([(0, -.02), (.085, -.02), (.095, -.012), (.095, .012), (.085, .02), (0, .02)], .006), M.black, 40); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (x * .48, y * .25, .096); tube("fork", [(x * .48, y * .25, .10), (x * .48, y * .25, .21)], .018, g)
        tube("bow", [(x * .55, -.27, .26)] + [(x * (.55 - .02 * math.sin(a)), -.27 * math.cos(a), 1.50 + .30 * math.sin(a)) for a in np.linspace(0, math.pi, 24)] + [(x * .55, .27, .26)], .019, g); [ball((x * .55, y * .27, .30), .034, g, 20) for y in (-1, 1)]
    tube("beam", [(-.53, 0, 1.80), (.53, 0, 1.80)], .017, g); ball((0, 0, 1.86), .055, g, 28); tube("rail", [(x * .57, y * .29, .36) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .010, g, True)
    trunk(R, (-.06, .0, .277), (.94, .50, .40), R.hide); trunk(R, (-.20, .02, .69), (.58, .38, .22), R.cream, 4); trunk(R, (-.24, .02, .922), (.44, .30, .17), R.navy, -5); silk = _P.get("hatsilk") or _P.setdefault("hatsilk", M.silk("hatsilk", (.80, .40, .40), .35)); hatbox(R, (.27, .0, .69), .165, .20, silk); hatbox(R, (.27, .0, .90), .125, .15, M.satin); hatbox(R, (-.24, .02, 1.105), .115, .13, silk, M.satin)
    q is not None and flowers(M, q, [(.56, -.27, 1.52, .11), (-.56, -.27, 1.52, .11)]); e = bpy.data.objects.new("cart", None); col().objects.link(e); e.location = at; e.rotation_euler = (0, 0, math.radians(turn)); [o.__setattr__("parent", e) for o in set(bpy.data.objects) - had if o is not e and o.parent is None]
def key(M):
    """an old key, its bow a heart of scrolls"""
    if "key" in _P: return _P["key"]
    g = M.gold; L = [tube("bow", [(.026 * math.cos(a) * (1.15 if k else 1) + k * .021, 0, -.012 + .026 * math.sin(a)) for a in RING(26)], .0052, g, True) for k in (-1, 1)] + [tube("top", [(.018 * math.cos(a), 0, .026 + .018 * math.sin(a)) for a in RING(20)], .0046, g, True), tube("shaft", [(0, 0, -.036), (0, 0, -.175)], .0066, g), ball((0, 0, -.042), .013, g, 14), ball((0, 0, -.058), .010, g, 14), box("bit", (.036, .006, .014), (.018, 0, -.158), g, .001), box("bit", (.028, .006, .012), (.014, 0, -.136), g, .001), box("bit", (.010, .006, .034), (.033, 0, -.147), g, .001)]; _P["key"] = joined(L); return _P["key"]
def keyboard(R, at, turn=0):
    """the porter's desk: a marble top, a bell, the guest book open, and behind them a board where every room has its golden key"""
    M, g = R.M, R.M.gold; had = set(bpy.data.objects); w, d, h = 1.34, .50, .98; f = far(-d / 2); box("desk", (w, d, h), (0, 0, h / 2), R.walnut, .012); box("top", (w + .10, d + .10, .045), (0, 0, h + .022), M.marble, .012); box("foot", (w + .05, d + .05, .09), (0, 0, .045), R.walnut, .012)
    for a, b in ((-.62, -.24), (-.20, .20), (.24, .62)): p = rect(a, b, .16, .90); sweep(f, p, [(o * .7, k * .8) for o, k in OGEE], R.walnut); sweep(f, p, [(o * .7, k * .8) for o, k in BEAD], g)
    R.gild(f, -.17, .17, .20, .86, None, .012, 1, True); [R.gild(f, a, b, .24, .82, None, .012) for a, b in ((-.56, -.30), (.30, .56))]
    bx = 1.02; z0, z1 = h + .10, h + 1.12; fb = far(.17); box("board", (1.20, .05, z1 - z0), (0, .20, (z0 + z1) / 2), R.walnut, .01); p = rect(-.60, .60, z0, z1 + .16, .22, 30); slab(fb, p, .0, M.silk("keysilk", (.30, .008, .022), .55)); sweep(fb, p, [(-o * .9, k * 1.2) for o, k in OGEE], g); fix(_P["S"]["crest"], fb, 0, z1 + .20, .42, .04); ky = key(M); hook = kept(tube("hook", [(0, 0, 0), (0, -.030, -.006), (0, -.034, .012)], .0032, g)); tas = whole([ball((0, 0, -.205), .013, R.ribbon, 14), lathe("fringe", [(0, -.21), (.012, -.212), (.018, -.27), (0, -.27)], R.ribbon, 14), tube("cord", [(0, 0, -.175), (0, 0, -.20)], .002, R.ribbon)])
    for j in range(4):
        for i in range(6): x = (i - 2.5) * .178; z = z1 - .02 - j * .265; again(hook, (x, .168, z)); (i + j * 5) % 11 != 4 and (again(ky, (x, .138, z - .036), (0, .05 * math.sin(i * 7 + j * 3), .25 * math.sin(i * 3 + j * 5)), 1.0), again(tas, (x, .138, z - .036), (0, .05 * math.sin(i * 7 + j * 3), 0)))
    b = lathe("bell", rounded([(0, 0), (.062, 0), (.062, .012), (.050, .016), (.048, .034), (.034, .056), (.010, .064), (.010, .076), (0, .080)], .002), g, 48); b.location = (.46, -.12, h + .045); gb = scanned("page", "Paper001", .5, (1, .96, .88), .5, 1.1, .7, (.7, .9), .3, .0005)
    for s in (-1, 1): V = [(-.10 + s * .20 * u, -.24 + .26 * v, h + .052 + .022 * math.sin(math.pi * u ** .6) * (1 if u < 1 else 0)) for v in (0, 1) for u in np.linspace(0, 1, 16)]; mesh("page", V, [(i, i + 1, 17 + i, 16 + i) for i in range(15)], gb, None, True, 90)
    box("cover", (.43, .29, .010), (-.10, -.11, h + .049), R.ribbon, .003); tube("quill", [(-.02, -.10, h + .075), (.10, -.03, h + .20), (.17, .02, h + .30)], .0022, M.satin); feathers("plume", [((.04, -.065, h + .135), (.13, .09, .16), (0, -1, .3), .24, .030, .25)], translucent("plume", (.95, .93, .88), (1, 1, 1), .5, .3, 9), 14)
    e = bpy.data.objects.new("desk", None); col().objects.link(e); e.location = at; e.rotation_euler = (0, 0, math.radians(turn)); [o.__setattr__("parent", e) for o in set(bpy.data.objects) - had if o is not e and o.parent is None]


# ---------------------------------------------------------------- hers, theirs
def shoe(M, S, at, turn=0, side=1, lay=0):
    """a satin court shoe on a slender heel, a crystal at its toe"""
    if "shoe" not in _P:
        n, k = 46, 33; V = []; L = .245
        for i in range(n):
            t = i / (n - 1); y = t * L; lift = .088 * (.5 + .5 * math.cos(math.pi * min(1, max(0, (t - .10) / .58)))); w = (.027 + .013 * math.exp(-((t - .70) / .20) ** 2)) * (1 - max(0, (t - .80) / .2) ** 2.6) ** .5 * min(1, (t / .035 + .12)) ** .5 + .0004; H = (.052 * (1 - t) ** .7 + .024) * (1 - max(0, (t - .86) / .14) ** 2.4) ** .5 * (1 if t > .02 else .9) + .001; A = math.radians(118 + 62 / (1 + math.exp(-(t - .74) * 46))); bend = .007 * math.sin(math.pi * t) 
            for j in range(k): a = -A + 2 * A * j / (k - 1); s_, c_ = math.sin(a), -math.cos(a); V.append((w * math.copysign(abs(s_) ** .75, s_) + bend, y, lift + H * .5 * (1 + math.copysign(abs(c_) ** .62, c_))))
        o = mesh("pump", V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], S.satin, None, True, 180); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = .0022; md.offset = -1; heel = taper("heel", [(0, .018, .092), (0, .017, .060), (0, .012, .030), (0, .012, .0)], [.020, .011, .0058, .0052], M.gold, 20); st = [ball((.012 * math.cos(a) * r + .001, .208 - .018 * math.sin(a) * r, .0355 - .006 * (math.sin(a) * r) * -1), .0042 if r else .007, S.stone, 10) for r, m_ in ((0, 1), (1, 9)) for a in RING(m_)]; _P["shoe"] = joined([o, heel] + st)
    return again(_P["shoe"], at, (0, lay, math.radians(turn)), (side, 1, 1))
def rings(R, at, s=1.0, turn=.2):
    """two gold rings lying on a silk cushion, one leaning on the other, a stone on hers; a gilded cord round its edge"""
    x, y, z = at; n = 44; c, d = math.cos(turn), math.sin(turn); W = lambda px, py, pz: V3((x + s * (px * c - py * d), y + s * (px * d + py * c), z + s * pz)); edge = lambda u, v: (u * (.14 - .022 * (1 - v * v) * abs(u) ** 3), v * (.14 - .022 * (1 - u * u) * abs(v) ** 3)); V = []; q = np.linspace(-1, 1, n)
    for sg in (1, -1):
        for u in q:
            for v in q: e = max(0, (1 - u ** 4) * (1 - v ** 4)) ** .5; cr = .0035 * math.sin(9 * math.atan2(v, u)) * (max(abs(u), abs(v)) ** 5) * e; dn = .012 * math.exp(-(u * u + v * v) / .22) if sg > 0 else 0; V.append(tuple(W(*edge(u, v), .050 + sg * .046 * e - dn + cr)))
    mesh("cushion", V, [((k * n + i) * n + j, (k * n + i) * n + j + 1, (k * n + i + 1) * n + j + 1, (k * n + i + 1) * n + j) for k in (0, 1) for i in range(n - 1) for j in range(n - 1)], R.M.silk("cushionsilk", (.86, .66, .60), .22), None, True, 180); E = [(u, -1) for u in q[:-1]] + [(1, v) for v in q[:-1]] + [(u, 1) for u in q[::-1][:-1]] + [(-1, v) for v in q[::-1][:-1]]
    for ph in (0, math.pi): P = [W(*edge(u, v), .050) + V3((0, 0, 1)) * s * .0032 * math.sin(i * 1.3 + ph) + V3((math.cos(i), math.sin(i), 0)) * s * .0008 for i, (u, v) in enumerate(E)]; tube("cord", [tuple(p) for p in P], .0036 * s, R.M.gold, True)
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = W(u * .15, v * .15, .046); ball(tuple(p), .012 * s, R.M.gold, 20); lathe("tassel", [(0, 0), (.008 * s, -.003 * s), (.010 * s, -.012 * s), (.007 * s, -.016 * s), (.016 * s, -.050 * s), (0, -.050 * s)], R.M.gold, 24).location = p
    g = brass("ringgold", (1.0, .72, .32), .07, False); st = glass("diamond", (1, 1, 1), 2.4, 0)
    for r, k, off, tilt, ax in ((.0225, .0026, (-.012, -.004, .0905), .10, .3), (.0190, .0020, (.018, .004, .0985), .50, 2.9)):
        m = M4.Translation(W(*off)) @ M4.Rotation(turn, 4, "Z") @ M4.Rotation(tilt, 4, V3((math.cos(ax), math.sin(ax), 0))); prof = [(r * s + k * s * math.cos(a) * .7, k * s * 1.25 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]; lathe("ring", prof, g, 120).matrix_world = m
        if r < .02: o = mesh("diamond", [(.0042 * s * math.cos(a), .0042 * s * math.sin(a), 0) for a in RING(10)] + [(.0025 * s * math.cos(a), .0025 * s * math.sin(a), .0016 * s) for a in RING(10)] + [(0, 0, -.0034 * s)], [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [((i + 1) % 10, i, 20) for i in range(10)] + [tuple(range(10, 20))], st, None, False); o.matrix_world = m @ M4.Translation((0, -(r + .0045) * s, 0)) @ M4.Rotation(math.pi / 2, 4, "X"); [ball(tuple((m @ M4.Translation(((r + .001) * s * math.sin(b), -(r + .001) * s * math.cos(b), 0))).translation), .0017 * s, _P["St"], 10) for b in (-.42, -.30, .30, .42)]
def cake(R, S, at, q, s=1.0):
    """six tiers of sugar on a gilded stand: piped pearls, gold leaf, lace, and roses falling round it from top to foot"""
    M, g = R.M, R.M.gold; x, y, z = at; ice = principled("icing", (.90, .79, .69), .45)[0]; ice.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .25; ice.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (.02, .014, .01); lathe("stand", rounded([(0, 0), (.30 * s, 0), (.30 * s, .02), (.10 * s, .05), (.08 * s, .10), (.46 * s, .13), (.47 * s, .155), (0, .155)], .006), g, 96).location = at; z += .155; pearl = kept(ball((0, 0, 0), .0085 * s, S.pearl, 12)); Ps = []; T = ((.40, .19), (.325, .20), (.255, .20), (.19, .19), (.13, .17), (.078, .14))
    for i, (r, h) in enumerate(T):
        r, h = r * s, h * s; o = lathe("tier", rounded([(0, 0), (r, 0), (r, h), (0, h)], .010 * s), ice, 128); o.location = (x, y, z); m = int(2 * math.pi * r / (.0165 * s)); [again(pearl, (x + (r + .004) * math.cos(a), y + (r + .004) * math.sin(a), z + .007 * s)) for a in RING(m)]
        cyl = lambda a, b, d, r=r, z=z: V3((x + (r + d) * math.sin(a / r), y - (r + d) * math.cos(a / r), z + b)); N = 120; c = 2 * math.pi * r
        def wrap(b0, b1, mt, rep, d=.0022): mesh("wrap", [tuple(cyl(c * j / N, b, d)) for j in range(N + 1) for b in (b0, b1)], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(N)], mt, [w for j in range(N) for w in ((rep * j / N, 0), (rep * (j + 1) / N, 0), (rep * (j + 1) / N, 1), (rep * j / N, 1))], True, 180)
        if i % 2: wrap(h * .14, h * .92, R.frieze, max(1, round(c / h / 3.4)))
        else: wrap(.022 * s, h * .96, S.all, max(1, round(c / h / 1.0)), .0016); wrap(h * .97, h * .995, g, 1, .002)
        n = 26
        for t in np.linspace(0, 1, n)[: int(n * (h / (.19 * s)) * .5) + 3]: a = -.15 - (i + t) * .40; Ps.append((x + (r + .012 * s) * math.sin(-a + 0), y - (r + .012 * s) * math.cos(a), z + h * (t * .9 + .06), .044 * s + .026 * s * (1 - i / 6)))
        z += h
    sm = _P.get("sugar") or [veined("sugar%d" % i, *c) for i, c in enumerate(PINKS[:3])]; _P["sugar"] = sm; me = _P["roses"]; P, D = [], []
    for px, py, pz, r in Ps + [(x, y, z + .02 * s, .07 * s)] * 3:
        for _ in range(5): d = q.normal(0, 1, 3); o_ = np.array((px - x, py - y, .3 * r)); o_ /= np.linalg.norm(o_) + 1e-6; d = d * .55 + o_; d /= np.linalg.norm(d); p = V3((px, py, pz)) + V3(d) * r * .7 + V3(q.normal(0, r * .5, 3)); put(me[int(q.integers(3))], sm[int(q.integers(3))], p, d, r * q.uniform(1.6, 2.6)); P.append(p); D.append(V3(d) + V3(q.normal(0, .6, 3)))
    leaves("sugarleaf", P, D, .045 * s, _P["leaf"]); return z
def frond_pot(M, at, q, h=2.0, n=15, s=1.0):
    """a palm in a gilded urn"""
    x, y, z = at; lathe("urn", rounded([(0, 0), (.17, 0), (.17, .05), (.08, .10), (.10, .16), (.27, .34), (.30, .50), (.26, .54), (.29, .58), (0, .54)], .01), M.gold, 64).location = at; lf = _P.get("palm") or _P.setdefault("palm", leaf_mat("palm", (.02, .12, .03), (.16, .36, .07)))
    for i in range(n): a = i * 2.399; e = .35 + .65 * (i / n); r = h * (.35 + .5 * e) * s; frond((x, y, z + .55), (x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), z + .6 + h * s * (1.0 - .55 * e)), .28 * r, lf, .20, 34)
