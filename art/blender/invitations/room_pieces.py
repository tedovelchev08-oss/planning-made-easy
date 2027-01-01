"""The seating room in pieces, by day: three empty floors, and every table, chair and thing on a clear ground, so the page (rooms_play/) can put them anywhere.
  blender -b --python-use-system-env -P room_pieces.py -- <lawn|barn|hall> day <out dir> <floor|set|more|things|surfaces> [test]     then pack_rooms.py
set = that room's tables in every size (round-8 seats eight) and its chair, more = its round tables for 14 and 16; things and surfaces (floors to dance on, stage, rugs: cut to size by the page) are the same for all (say hall). Writes <room>-floor.png, or <name>.png with <name>.json: where each piece lies (metres from the
picture's middle). All pieces are lit alike and softly from above, without a shadow on the floor, so any goes with any floor and may be turned; the page lays the shadows."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from rooms import _P
WHAT = A_[3]; PX = 100 if TEST_ else 200; CELLS = {}
def laid_out(items, W):
    """items = (name, width, depth, what builds it, turn): set down in rows on a sheet W metres wide, .4 m apart. Returns the sheet's size"""
    rows, x, y, h = [], 0, 0, 0
    for it in sorted(items, key=lambda t: -t[2]):
        w, d = it[1] + .4, it[2] + .4
        if x + w > W: x, y, h = 0, y + h, 0
        rows.append((it, x + w / 2, y + d / 2)); x += w; h = max(h, d)
    H = y + h
    for (n, w, d, f, turn), cx, cy in rows: X, Y = cx - W / 2, H / 2 - cy; t0 = __import__("time").time(); stand(group(f), X, Y, turn); print("made", n, round(__import__("time").time() - t0, 1), flush=True); CELLS[n] = (X, Y, w + .1, d + .1)
    return W, H
def each_side(n, side, place, gb, z, a, b):
    for s in (-1, 1): [(again(place, (s * a + q.normal(0, .006), y + q.normal(0, .008), z), (0, 0, s * math.pi / 2 + q.normal(0, .03))), again(gb, (s * b, y + s * .16, z)), again(gb, (s * (b + .05), y + s * .245, z), (0, 0, 0), .86)) for y in (np.arange(n) - (n - 1) / 2) * .75]
def around(n, r, place, gb, z):
    for i in range(n): t = TAU * i / n + math.pi / 2 + q.normal(0, .012); again(place, ((r - .20) * math.cos(t), (r - .20) * math.sin(t), z), (0, 0, t + math.pi / 2)); [again(gb, (k * math.cos(t + o), k * math.sin(t + o), z), (0, 0, 0), s) for k, o, s in ((r - .37, .24, 1), (r - .30, .33, .86))]


def dressed(room, M):
    """how a room dresses its tables: {shape: what builds it}, and its chair"""
    if room == "lawn": top, place, half, z = linen("cloth", (.93, .91, .87)), place_(principled("stone", (.52, .53, .45), .35)[0], M.old, linen("nap", (.80, .76, .66)), M.old), .53, .753; ch = lambda: crossback(boards("limed", "brown_planks_09", .8, (1, .96, .90), .25, 2.3, .8), linen("pad", (.90, .87, .80)))
    elif room == "barn": top, place, half, z = boards("walnutt", "brown_planks_09", 1.0, (.92, .76, .58), .70, 1.25, 1.1), place_(M.china, M.china, linen("nap", (.55, .53, .47)), M.old), .50, .762; ln = linen("gauze", (.84, .80, .71)); ch = lambda: crossback(scanned("bent", "black_walnut_veneer_01", .6, (.62, .42, .28), .8, 1.15, 1, (.35, .5), .2, .0006), linen("pad", (.86, .80, .69)))
    else: top, place, half, z = linen("cloth", (.90, .87, .81)), place_(principled("stone", (.56, .50, .42), .35)[0], M.old, linen("nap", (.84, .81, .74)), M.old), .53, .753; ch = lambda: crossback(boards("limed", "brown_planks_09", .8, (1, .80, .58), .75, 1.15, .9), linen("pad", (.82, .77, .68)), False)
    gb = goblet(M)
    def planks(L, w, n):
        for i in range(n): box("plank", (w / n - .004, L + q.uniform(-.02, .02), .05), (-w / 2 + w / n * (i + .5), q.normal(0, .006), .735 + q.normal(0, .0012)), top, .006)
    def gauze(L):
        n = int(L * 27); W = [(.17 + .02 * math.sin(i * .21) + .012 * math.sin(i * .57)) for i in range(n)]; V = [(s * W[i] + .035 * math.sin(i * .08) + .006 * math.sin(i * .9 + s), -L / 2 - .02 + (L + .04) * i / (n - 1), .765 + .006 * abs(math.sin(i * .33 + s * u))) for i in range(n) for s, u in ((-1, 0), (-.5, 1), (0, 2), (.5, 1), (1, 0))]; mesh("gauze", V, [(5 * i + j, 5 * i + j + 1, 5 * i + j + 6, 5 * i + j + 5) for i in range(n - 1) for j in range(4)], ln, None, True, 180)
    def long_(n):
        L = .75 * n + .24
        if room == "barn": planks(L, 1.0, 5); gauze(L)
        else: drape(oblong(1.06, L), .75, top, 4.0, .065, q.uniform(0, 9))
        if room == "hall":
            for y in np.linspace(-L / 2 + .8, L / 2 - .8, max(2, round(n / 2.4))): old = set(bpy.data.objects); posy(.125, .82, 6); [setattr(o, "location", o.location + Vector((0, y, 0))) for o in bpy.data.objects if o not in old]
        else: runner(L, .075 if room == "barn" else .10, .78, int(62 * L), int((2.6 if room == "barn" else 3.1) * L), .11 if room == "barn" else .125)
        ys = np.arange(-L / 2 + .45, L / 2 - .3, .85); tapers(M, [(q.uniform(-.13, .13), y + q.uniform(-.1, .1)) for y in ys], z, False); votives(M, [(q.uniform(-.2, .2), y) for y in q.uniform(-L / 2 + .2, L / 2 - .2, int(L * 1.6))], z, False); each_side(n, 1, place, gb, z, half - .165, half - .32)
    def round_(n, r):
        if room == "barn":
            k = 9; w = 2 * r / k
            for i in range(k):
                a, b = -r + w * i + .002, -r + w * (i + 1) - .002; f = lambda x: math.sqrt(max(0, r * r - x * x)); X = np.linspace(a, b, 9); dy = q.uniform(-3, 3); o = prism("plank", [(x, -f(x) - dy) for x in X] + [(x, f(x) - dy) for x in X[::-1]], .71, .76, top, .005); o.location.y = dy
            ring = .20 if n == 6 else .30; R_ = q.normal(ring, .045, 260); T = q.uniform(0, TAU, 260); leaves("wreath", [(a * math.cos(t), a * math.sin(t), .78 + q.uniform(0, .05)) for a, t in zip(R_, T)], [(-math.sin(t) + q.normal(0, .5), math.cos(t) + q.normal(0, .5), q.uniform(.05, .5)) for t in T], .105, _P["leaf"]); flowers(None, q, [(ring * math.cos(t), ring * math.sin(t), .83, .10 * q.uniform(.6, 1.2)) for t in q.uniform(0, TAU, 9)], green=3); tapers(M, [(.11 * math.cos(t), .11 * math.sin(t)) for t in RING(3)], z, False, .27); lathe("leg", [(.0, .7), (.1, .7), (.1, 0)], top, 30)
        else: drape([(r * math.cos(a), r * math.sin(a)) for a in RING(190)], .75, top, 3.4, .10, q.uniform(0, 9)); posy((.24 if room == "hall" else .21) * (.55 if n == 6 else .85 if n == 8 else 1), .82, 8); tapers(M, [(.38 * math.cos(a), .38 * math.sin(a)) for a in RING(3) + q.uniform(0, 2)], z, False)
        votives(M, [(k * math.cos(a), k * math.sin(a)) for a, k in zip(q.uniform(0, TAU, 5), q.uniform(.38, .47, 5))], z, False); around(n, r, place, gb, z)
    def square(n):
        k = n // 4; S = (1.0, 1.85, 2.60)[k - 1]
        if room == "barn": planks(S, S, round(S / .2))
        else: drape(oblong(S, S), .75, top, 4.0, .07, n)
        posy((.085, .17, .24)[k - 1], .81, 4 + 2 * k); tapers(M, [(s * (.02 + .17 * k), 0) for s in (-1, 1)], z, False)
        for side in range(4):
            a = side * math.pi / 2; c, e = math.cos(a), math.sin(a)
            for i in range(k): u, v = (i - (k - 1) / 2) * .72, -(S / 2 - .165); again(place, (u * c - v * e, u * e + v * c, z), (0, 0, a)); u += .18; v += .15; again(gb, (u * c - v * e, u * e + v * c, z))
    def head(n):
        L = .8 * n + .7
        if room == "barn": [box("plank", (.196, L, .05), (0, -.3 + .2 * k, .735), top, .006, (0, 0, 90)) for k in range(4)]
        else: drape(oblong(L, .86), .75, top, 5, .07, 2)
        flowers(M, q, [(q.uniform(-L / 2 + .1, L / 2 - .1), -.30 + q.normal(0, .07), .78, .11 * q.uniform(.6, 1.3)) for _ in range(int(7 * L))], green=5); tapers(M, [(x + q.uniform(-.1, .1), -.14) for x in np.arange(-L / 2 + .35, L / 2 - .2, .55)], z, False)
        for i in range(n): x = (i - (n - 1) / 2) * .8; again(place, (x, .19, z), (0, 0, math.pi)); again(gb, (x + .2, .04, z)); again(gb, (x + .27, .10, z), (0, 0, 0), .86)
    R_ = {14: 1.45, 16: 1.65} if WHAT == "more" else {6: .75, 8: .90, 10: 1.05, 12: 1.25}; T = [("round-%d" % n, 2 * r + .3, 2 * r + .3, lambda n=n, r=r: round_(n, r), 0) for n, r in R_.items()]
    if WHAT != "more": T += [("long-%d" % n, .375 * n + .5, 1.3, lambda n=n: long_(n // 2), 90) for n in range(6, 21, 2)] + [("head-%d" % n, .8 * n + 1.0, 1.25, lambda n=n: head(n), 0) for n in (2, 4, 6, 8, 10)] + [("square-%d" % n, S + .25, S + .25, lambda n=n: square(n), 0) for n, S in ((4, 1.0), (8, 1.85), (12, 2.6))]
    return T + [("chair", .6, .75, ch, 0)]


def set_():
    """a room's own tables in every size, and its chair"""
    M = Mats(); common(M); return laid_out(dressed(ROOM, M), 10.0)
def things():
    M = Mats(); common(M); wl = boards("walnutt", "brown_planks_09", 1.0, (.92, .76, .58), .70, 1.25, 1.1); wx = boards("walnutx", "brown_planks_09", 1.0, (.92, .76, .58), .70, 1.25, 1.1, turn=math.pi / 2); cloth_ = linen("cloth", (.90, .87, .81)); blk = principled("blk", (.022, .022, .024), .5)[0]; grey = principled("grey", (.10, .10, .105), .45)[0]; cer = principled("cer", (.62, .58, .50), .35)[0]; white = M.china; cp = coupe(M)
    skirt = lambda w, d, h=.75: drape(oblong(w, d), h, cloth_, 4.5, .06, w * 3); disc = lambda r, h, m, at, k=60: setattr(lathe("disc", rounded([(0, 0), (r, 0), (r, h), (0, h)], min(r, h) * .2), m, k), "location", at)
    def dj():
        skirt(1.9, .75, .95); [(box("deck", (.42, .36, .07), (s * .52, 0, .99), grey, .01), disc(.155, .012, blk, (s * .52 - .03, 0, 1.025)), disc(.05, .004, cer, (s * .52 - .03, 0, 1.037)), tube("arm", [(s * .52 + .16, .13, 1.05), (s * .52 + .16, -.02, 1.05), (s * .52 + .08, -.09, 1.045)], .006, M.steel_)) for s in (-1, 1)]; box("mix", (.32, .36, .08), (0, 0, .99), blk, .01); [disc(.014, .018, M.steel_, (x, y, 1.03), 20) for x in (-.11, -.04, .04, .11) for y in (.02, .07, .12)]; [box("fader", (.012, .09, .006), (x, -.09, 1.033), M.steel_, .001) for x in (-.11, -.04, .04, .11)]; box("lap", (.34, .24, .015), (0, .30, 1.03), M.steel_, .006); flowers(None, q, [(x, -.40, .90, .10) for x in (-.7, -.5, .1, .6)], green=6)
        for s in (-1, 1): box("spk", (.38, .36, 1.3), (s * 1.42, .05, .75), blk, .03, (0, 0, s * 12)); box("top", (.30, .28, .006), (s * 1.42, .05, 1.403), grey, .01, (0, 0, s * 12))
    def band():
        drum = lambda x, y, r, h, z=.75: (disc(r, h, wl, (x, y, z - h)), disc(r * .95, .006, white, (x, y, z)), setattr(tube("hoop", [(r * math.cos(a), r * math.sin(a), 0) for a in RING(50)], .010, M.steel_, True), "location", (x, y, z + .002)))
        box("rug", (3.0, 2.2, .012), (0, 0, .006), scanned("bandrug", "dirty_carpet", 1.6, (.62, .48, .38), .6, 1.0, .9, (.9, 1), .6, .002), .004); o = lathe("kick", rounded([(0, 0), (.28, 0), (.28, .42), (0, .42)], .01), wl, 80); o.rotation_euler.x = math.pi / 2; o.location = (0, .1, .30); drum(-.17, .02, .15, .2, .82); drum(.17, .02, .165, .22, .82); drum(.48, .42, .21, .38, .66); drum(-.40, .42, .18, .14, .68); disc(.17, .08, blk, (0, .72, .5)); brs = brass("cym", (.72, .50, .20), .30, False)
        for x, y, r, z_ in ((-.62, -.02, .23, 1.15), (.64, -.02, .25, 1.15), (-.72, .46, .17, .95)): setattr(lathe("cym", [(0, .03), (r * .2, .022), (r, 0)], brs, 90), "location", (x, y, z_))
        for x, t in ((-1.15, 25), (1.15, -25)): box("amp", (.55, .30, .5), (x, .78, .26), blk, .02, (0, 0, -t)); box("handle", (.2, .03, .02), (x, .78, .52), M.old, .005, (0, 0, -t))
        for x, y in ((-.95, -.55), (.95, -.55), (0, -.85)): disc(.13, .02, blk, (x, y, .01)); tube("mic", [(x, y, .02), (x, y, 1.45), (x, y + .28, 1.55)], .010, blk); ball((x, y + .30, 1.56), .032, M.steel_, 20)
    def speaker(): box("spk", (.42, .40, 1.4), (0, 0, .7), blk, .03); box("top", (.34, .32, .006), (0, 0, 1.403), grey, .01)
    def bar(L):
        def f():
            n = max(2, round(L / 1.3)); [prop("wine_barrel_01", (-L / 2 + .42 + (L - .84) * i / (n - 1), .1, 0), 37 * i) for i in range(n)]; [box("plank", (.19, L, .05), (0, -.1 + .195 * i, .90), wl, .006, (0, 0, 90 + q.normal(0, .15))) for i in range(3)]
            for c in range(int(L // 1.9) + (L < 1.9)): [again(cp, (-L / 2 + .25 + c * 2.1 + .125 * i, .02 + .12 * j, .925)) for i in range(6) for j in range(2)]
            prop("wine_bottles_01", (L / 2 - .80, .05, .925), 15); votives(M, [(x, q.uniform(0, .2)) for x in np.arange(-L / 2 + 1.2, L / 2 - .8, .7)], .925, False)
        return f
    food = [principled("f%d" % i, c, .6)[0] for i, c in enumerate(((.42, .24, .10), (.55, .42, .20), (.16, .22, .07), (.45, .13, .09), (.72, .62, .42)))]; slab = scanned("slab", "walnut_veneer_02", .5, (.8, .56, .34), .8, 1.1, 1, (.4, .6), .2, .0004)
    bite = [kept(ball((0, 0, 0), 1, m, 14)) for m in food]; loaf = kept(lathe("loaf", [(0, .05), (.03, .047), (.05, .03), (.055, 0)], food[0], 30))
    def buffet(L):
        def f():
            skirt(L, .9)
            for i, x in enumerate(np.arange(-L / 2 + .36, L / 2 - .2, .56)):
                k = i % 4; m = food[(i * 2 + 1) % 5]
                if k == 0: disc(.20, .03, cer, (x, .05, .752)); [again(bite[(i * 2 + 1) % 5], (x + a * math.cos(t), .05 + a * math.sin(t), .80), (0, 0, 0), .034) for a, t in zip(q.uniform(0, .14, 26), q.uniform(0, TAU, 26))]
                elif k == 1: box("slab", (.44, .30, .025), (x, .06, .765), slab, .01, (0, 0, 4)); [again(loaf, (x + dx, .06 + dy, .778)) for dx in (-.14, 0, .14) for dy in (-.07, .07)]
                elif k == 2: setattr(lathe("bowl", [(0, .01), (.10, .01), (.19, .09), (.20, .09), (.11, 0), (0, 0)], white, 60), "location", (x, .03, .752)); P = [(x + q.normal(0, .07), .03 + q.normal(0, .07), .80 + q.uniform(0, .05)) for _ in range(150)]; leaves("salad", P, [(q.normal(0, 1), q.normal(0, 1), .5) for _ in P], .05, _P["leaf"]); [again(bite[3], (x + q.normal(0, .07), .03 + q.normal(0, .07), .85), (0, 0, 0), .013) for _ in range(12)]
                else: disc(.21, .02, M.steel_, (x, .05, .752)); setattr(lathe("dome", [(0, .20), (.07, .19), (.14, .14), (.18, .05), (.185, 0)], M.steel_, 70), "location", (x, .05, .772)); ball((x, .05, .985), .018, M.old, 16)
            flowers(None, q, [(x, .34, .80, .08) for x in np.arange(-L / 2 + .2, L / 2 - .1, .5)], green=6)
            [again(place, (x, -.33, .752 + .010 * j)) for x in (-L / 2 + .2,) for j in range(5)]
        return f
    place = kept(lathe("plate", rounded([(0, 0), (.09, 0), (.13, .012), (.13, .015), (.088, .005), (0, .005)], .001), white, 60))
    def sweets():
        skirt(1.9, .8); cols = [principled("mac%d" % i, c, .7)[0] for i, c in enumerate(((.62, .46, .26), (.30, .36, .17), (.55, .27, .22)))]
        for x, r_, n in ((-.68, .16, 2), (0, .22, 3), (.66, .17, 2)):
            for t in range(n): k = r_ * (1 - .28 * t); z_ = .76 + .12 * t; disc(k, .012, white, (x, .02, z_)); m = cols[(t + int(x > 0)) % 3]; [setattr(lathe("mac", rounded([(0, 0), (.021, 0), (.021, .022), (0, .022)], .006), m, 20), "location", (x + (k - .03) * math.cos(a), .02 + (k - .03) * math.sin(a), z_ + .013)) for a in RING(int(k * 105))]
        for x, c in ((-.34, cols[0]), (.33, cols[2])): disc(.11, .09, c, (x, -.10, .76)); flowers(None, q, [(x, -.10, .86, .05)], green=2)
        votives(M, [(-.45, .25), (.42, .25)], .753, False)
    def tower():
        drape([(.52 * math.cos(a), .52 * math.sin(a)) for a in RING(110)], .75, cloth_, 4.5, .08, 1); z_ = .753
        for ring in (3, 2, 1, 0):
            for a in range(-ring, ring + 1):
                for b in range(-ring, ring + 1):
                    if abs(a + b) <= ring: again(cp, ((a + b / 2) * .098, b * .085, z_))
            z_ += .132
        flowers(None, q, [(.42 * math.cos(a), .42 * math.sin(a), .79, .06) for a in RING(9)], green=4)
    def cake():
        drape([(.55 * math.cos(a), .55 * math.sin(a)) for a in RING(120)], .745, cloth_, 4.5, .10, 2); ice = principled("icing", (.90, .87, .81), .5)[0]; z_ = .745
        for r_, h_ in ((.24, .15), (.17, .14), (.105, .13)): lathe("tier", rounded([(0, 0), (r_, 0), (r_, h_), (0, h_)], .008), ice, 96).location = (0, 0, z_); z_ += h_
        flowers(M, q, [(.2 * math.cos(a), .2 * math.sin(a), .93 + .1 * i, .06) for i, a in enumerate((.3, .8, 1.3, 1.9))] + [(.03, -.02, z_ + .02, .06)], green=3)
        P = [(.33 * math.cos(a) + q.normal(0, .03), .33 * math.sin(a) + q.normal(0, .03), .76) for a in q.uniform(0, TAU, 130)]; leaves("foot", P, [(q.normal(0, 1), q.normal(0, 1), .2) for _ in P], .08, _P["leaf"])
    def icecream():
        st = [linen("awn%d" % i, c) for i, c in enumerate(((.90, .87, .80), (.50, .52, .42)))]; w, d = 1.5, 1.0
        for i in range(10): x0 = -w / 2 + w * i / 10; mesh("awn", [(x0, -d / 2, 1.95), (x0 + w / 10, -d / 2, 1.95), (x0 + w / 10, 0, 2.2), (x0, 0, 2.2), (x0, d / 2, 1.95), (x0 + w / 10, d / 2, 1.95)], [(0, 1, 2, 3), (3, 2, 5, 4)], st[i % 2], None, False)
        box("body", (1.3, .7, .8), (0, 0, .6), wx, .02)
        for s in (-1, 1): o = lathe("wheel", rounded([(.30, 0), (.36, 0), (.36, .05), (.30, .05)], .01), wl, 60); o.rotation_euler.x = math.pi / 2; o.location = (.35, s * .52 + .02, .36)
        [tube("bar", [(-.65, s * .28, .85), (-1.0, s * .28, .95)], .018, M.old) for s in (-1, 1)]; tube("bar", [(-1.0, -.28, .95), (-1.0, .28, .95)], .018, M.old)
    def high(): drape([(.38 * math.cos(a), .38 * math.sin(a)) for a in RING(90)], 1.08, cloth_, 3.4, .05, 3); posy(.10, 1.12, 4); [again(cp, (.25 * math.cos(a), .25 * math.sin(a), 1.083)) for a in (.4, 2.5, 4.4)]
    def arch():
        T_ = np.linspace(0, math.pi, 1500); P = [(1.25 * math.cos(t) + q.normal(0, .07), q.normal(0, .15), .3 + 2.0 * math.sin(t) ** .6 + q.normal(0, .08)) for t in T_]; leaves("arch", P, [(q.normal(0, 1), q.normal(0, 1), q.uniform(0, .7)) for _ in P], .15, _P["leaf"]); flowers(None, q, [(1.25 * math.cos(t) + q.normal(0, .05), q.normal(0, .11), .42 + 2.0 * math.sin(t) ** .6, .12 * q.uniform(.6, 1.4)) for t in q.uniform(0, math.pi, 46)], green=3)
        flowers(None, q, [(s * 1.28 + q.normal(0, .12), q.normal(0, .18), .3 + q.uniform(0, .4), .13 * q.uniform(.7, 1.3)) for s in (-1, 1) for _ in range(12)], green=5)
    def pedestal(): disc(.17, 1.0, principled("plinth", (.84, .81, .75), .6)[0], (0, 0, 0)); posy(.36, 1.15, 16); P = [(q.normal(0, .17), q.normal(0, .17), 1.1) for _ in range(160)]; leaves("sp", P, [(p[0] * 4 + q.normal(0, .3), p[1] * 4 + q.normal(0, .3), .2) for p in P], .22, _P["leaf"])
    def gifts():
        skirt(1.5, .8); pap = [principled("pap%d" % i, c, .7)[0] for i, c in enumerate(((.52, .44, .32), (.17, .21, .14), (.40, .22, .17), (.70, .66, .58)))]; rb = principled("ribbon", (.82, .74, .58), .4)[0]; rw = principled("ribw", (.90, .88, .83), .5)[0]
        for x, y, w, d, h, t, c, zz in ((-.46, .05, .36, .30, .2, 8, 0, 0), (-.05, .14, .30, .30, .26, -10, 1, 0), (.40, .10, .42, .28, .14, 5, 3, 0), (.38, .11, .22, .20, .14, -14, 2, .14), (-.08, -.22, .24, .16, .10, 12, 2, 0), (-.47, .05, .20, .18, .12, 24, 3, .2)):
            z_ = .753 + zz; box("gift", (w, d, h), (x, y, z_ + h / 2), pap[c], .004, (0, 0, t)); m = rw if c in (1, 2) else rb; box("rb", (.022, d + .004, h + .004), (x, y, z_ + h / 2), m, .001, (0, 0, t)); box("rb", (w + .004, .022, h + .004), (x, y, z_ + h / 2), m, .001, (0, 0, t))
            for a in (.5, 2.2, 3.7, 5.3): tube("bow", [(x, y, z_ + h), (x + .05 * math.cos(a - .35), y + .05 * math.sin(a - .35), z_ + h + .03), (x + .055 * math.cos(a + .35), y + .055 * math.sin(a + .35), z_ + h + .03), (x, y, z_ + h)], .006, m)
        [box("env", (.15, .105, .003), (.42 + .05 * i, -.24 + .02 * i, .756 + .004 * i), pap[3], .001, (0, 0, 20 * i - 14)) for i in range(3)]
    def book():
        skirt(1.2, .65); pg = principled("page", (.90, .87, .80), .8)[0]; lt = scanned("lt", "brown_leather", .4, (.42, .30, .20), .8, 1.0, 1, (.5, .7), .3, .0005); box("cov", (.50, .34, .02), (0, -.02, .765), lt, .006); [box("pg", (.225, .31, .022), (s * .118, -.02, .782), pg, .008, (0, s * 3, 0)) for s in (-1, 1)]; tube("pen", [(.06, -.10, .80), (.17, -.01, .803)], .006, M.old); [(box("fr", (.15, .11, .02), (x, .17, .78), M.old, .004, (0, 0, t)), box("ph", (.12, .08, .004), (x, .17, .791), grey, .001, (0, 0, t))) for x, t in ((-.42, 12), (.43, -10))]; flowers(None, q, [(0, .24, .84, .09), (-.10, .23, .82, .07), (.1, .24, .82, .07)], green=6); votives(M, [(-.3, -.15), (.36, -.16)], .753, False)
    def photo():
        P = [(q.uniform(-1.35, 1.35), .75 + q.normal(0, .09), q.uniform(.2, 2.2)) for _ in range(1100)]; leaves("wall", P, [(q.normal(0, .7), q.normal(0, 1), .4) for _ in P], .15, _P["leaf"]); flowers(None, q, [(q.uniform(-1.3, 1.3), .74 + q.normal(0, .08), q.uniform(1.6, 2.3), .13 * q.uniform(.6, 1.3)) for _ in range(34)], green=3); sofa(M, linen("so", (.78, .73, .64)), 1.5, .7)
        for a in (.5, 2.6, 4.7): tube("leg", [(0, -1.25, 1.3), (.33 * math.cos(a), -1.25 + .33 * math.sin(a), 0)], .014, blk)
        box("cam", (.17, .11, .12), (0, -1.25, 1.38), blk, .015); o = lathe("lens", [(0, 0), (.045, 0), (.05, .12), (0, .12)], grey, 40); o.rotation_euler.x = -math.pi / 2; o.location = (0, -1.20, 1.38)
    def lounge():
        wool = scanned("wool", "poly_wool_herringbone", .6, (.78, .73, .64), .3, 1.35, .9, (.9, 1), .6, .002); box("rug", (3.4, 2.0, .012), (0, 0, .004), wool, .004, (0, 0, .6)); prop("Sofa_01", (0, -.82, 0), 180, 1.1); prop("ArmChair_01", (-1.6, .2, 0), 100, .95); prop("ArmChair_01", (1.6, .2, 0), -98, .95); low(.0, .2); votives(M, [(-.1, .25), (.1, .1)], .42, False)
    def low(x, y, r_=.38): lathe("low", rounded([(0, .38), (r_, .38), (r_, .42), (0, .42)], .01), wl, 80).location = (x, y, 0)
    def pair(): prop("ArmChair_01", (-.85, 0, 0), 105, .95); prop("ArmChair_01", (.85, 0, 0), -105, .95); low(0, 0, .26); votives(M, [(.0, .05)], .42, False)
    def bench(): [box("slat", (.095, 1.7, .035), (0, -.19 + .105 * i, .44), wl, .006, (0, 0, 90)) for i in range(4)]; [box("leg", (.07, .42, .42), (s * .65, -.03, .21), blk, .01) for s in (-1, 1)]
    def parasol():
        c_ = linen("canvas", (.88, .84, .75)); n = 8; R0 = 1.5; V = [(0, 0, 2.75)]; F = []
        for i in range(n * 8):
            a = TAU * i / (n * 8); u = (i % 8) / 8; k = math.cos(math.pi / n) / math.cos((u - .5) * TAU / n) * (1 - .035 * math.sin(math.pi * u)); V += [(R0 * t * k * math.cos(a), R0 * t * k * math.sin(a), 2.75 - .55 * t ** 1.25 - .05 * math.sin(math.pi * u) * t) for t in (.33, .66, 1)]
        for i in range(n * 8):
            j = (i + 1) % (n * 8); a, b = 1 + 3 * i, 1 + 3 * j; F += [(0, a, b), (a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1)]
        mesh("canopy", V, F, c_, None, True, 20); [tube("rib", [(0, 0, 2.765), (R0 * .66 * math.cos(a), R0 * .66 * math.sin(a), 2.765 - .55 * .66 ** 1.25), (R0 * .995 * math.cos(a), R0 * .995 * math.sin(a), 2.215)], .010, c_) for a in TAU * np.arange(n) / n]; ball((0, 0, 2.78), .045, wl, 20)
    tr = group(olive, None); pi = group(piano, M)
    def tree(): [stand(tr, 0, 0, t, k) for t, k in ((20, .80), (58, .70), (101, .84), (149, .74), (187, .80), (226, .72), (268, .82), (313, .72), (341, .66))]
    def ball_():
        prop("planter_pot_clay", (0, 0, 0), 0, 1.9); N = 2600; V = np.random.default_rng(3).standard_normal((N, 3)); V /= np.linalg.norm(V, axis=1)[:, None]; P = [(.40 * v[0], .40 * v[1], .78 + .40 * v[2]) for v in V]; ball((0, 0, .78), .37, principled("in", (.03, .05, .02), 1)[0], 40); leaves("box", P, [tuple(v + q.normal(0, .5, 3)) for v in V], .055, _P["leaf"])
    def hedge(L, rose=False):
        def f():
            h = .55 if rose else .8; box("trough" if rose else "in", (L, .42, h - .18 if rose else h - .05), (0, 0, (h - .18 if rose else h - .05) / 2), wx if rose else principled("in", (.03, .05, .02), 1)[0], .02); n = int(L * (700 if rose else 1900)); P = [(q.uniform(-L / 2, L / 2), q.uniform(-.24, .24) * (.8 if rose else 1), h + q.normal(0, .02) - (.18 if rose else 0)) for _ in range(n)]; leaves("hedge", P, [(q.normal(0, .8), q.normal(0, .8), q.uniform(.2, 1)) for _ in P], .11 if rose else .06, _P["leaf"])
            if rose: flowers(None, q, [(q.uniform(-L / 2 + .08, L / 2 - .08), q.normal(0, .08), h + q.uniform(-.05, .08), .10 * q.uniform(.6, 1.3)) for _ in range(int(L * 15))], green=4)
        return f
    def lanterns(): [lantern(M, (x, y, 0), k, 0) for x, y, k in ((0, .12, 1.0), (.30, -.05, .75), (-.28, -.08, .8), (.05, -.28, .6))]
    def column(): st = scanned("col", "Marble012", 1.2, (.92, .90, .86), .2, 1.0, .9, (.3, .5), .1, .0005); box("base", (.72, .72, .12), (0, 0, .06), st, .01); disc(.27, 2.6, st, (0, 0, .1), 90); box("cap", (.64, .64, .10), (0, 0, 2.72), st, .01)
    N = lambda L: str(round(L * 10)); I_ = [("piano", 2.0, 3.6, lambda: stand(pi, 0, -.38, 0, .92), 0), ("dj", 3.4, 1.3, dj, 0), ("band", 3.2, 2.5, band, 0), ("speaker", .55, .55, speaker, 0), ("sweets", 2.1, 1.0, sweets, 0), ("tower", 1.35, 1.35, tower, 0), ("cake", 1.5, 1.5, cake, 0), ("icecream", 1.9, 1.3, icecream, 0), ("high", 1.0, 1.0, high, 0), ("arch", 3.3, 1.2, arch, 0), ("pedestal", 1.3, 1.3, pedestal, 0), ("gifts", 1.7, 1.0, gifts, 0), ("book", 1.4, .9, book, 0), ("photo", 3.1, 2.9, photo, 0), ("lounge", 4.1, 2.9, lounge, 0), ("pair", 2.7, 1.2, pair, 0), ("bench", 1.8, .6, bench, 0), ("parasol", 3.1, 3.1, parasol, 0), ("olive", 3.1, 3.1, tree, 0), ("topiary", 1.1, 1.1, ball_, 0), ("lanterns", 1.1, 1.0, lanterns, 0), ("column", .8, .8, column, 0)]
    I_ += [("bar-" + N(L), L + .15, .95, bar(L), 0) for L in (2.4, 3.6, 4.8, 6.0)] + [("buffet-" + N(L), L + .2, 1.1, buffet(L), 0) for L in (2.2, 3.4, 4.6, 5.8)] + [("hedge-" + N(L), L + .15, .7, hedge(L), 0) for L in (1.2, 2.4, 3.6, 4.8)] + [("roses-" + N(L), L + .2, .8, hedge(L, True), 0) for L in (1.2, 2.4, 3.6)]
    return laid_out(I_, 15.0)
def surfaces():
    """floors without an edge, 8.4 m square, to be cut to any size; and the round white one"""
    M = Mats(); common(M); Z = 2400; im = np.ones((Z, Z, 3)) * np.array((226, 222, 213)); u = Image.fromarray((np.clip(smooth_noise((300, 300), 30, 4) * .5 + .5, 0, 1) * 255).astype(np.uint8)).resize((Z, Z), Image.BICUBIC); im *= (.955 + .06 * np.asarray(u, np.float32)[..., None] / 255); sc_ = Image.new("L", (Z, Z)); d = ImageDraw.Draw(sc_)
    for _ in range(300): a, x, y, L = q.uniform(0, 3.1), q.uniform(0, Z), q.uniform(0, Z), q.uniform(20, 170); d.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=int(q.uniform(10, 30)), width=2)
    for k in range(1, 5): d.line((Z * k / 5, 0, Z * k / 5, Z), fill=70, width=2); d.line((0, Z * k / 5, Z, Z * k / 5), fill=70, width=2)
    im *= 1 - np.asarray(sc_.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255 * .55; G = Image.new("L", (Z, Z)); ImageDraw.Draw(G).ellipse((60, 60, Z - 60, Z - 60), outline=255, width=6); k = np.asarray(G, np.float32)[..., None] / 255; im = im * (1 - k) + np.array((176, 138, 78)) * k; m = drawn("white-plain", Image.fromarray(im.astype(np.uint8)), G, .34, .1); r = 2.75
    def white(): lathe("disc", rounded([(0, 0), (r, 0), (r, .045), (0, .045)], .01), principled("edge", (.80, .78, .74), .5)[0], 180); mesh("floor", [(r * .998 * math.cos(a), r * .998 * math.sin(a), .0465) for a in RING(200)], [tuple(range(200))], m, [(.5 + .5 * math.cos(a), .5 + .5 * math.sin(a)) for a in RING(200)], False)
    def marble(): mw = scanned("honedw", "Marble012", 1.7, (.93, .91, .87), .2, 1.0, .9, (.16, .30), .05, .0004); mg = scanned("honedg", "Marble016", 1.9, (.46, .455, .44), .15, 1.15, .6, (.16, .30), .05, .0004); tiles(-4.2, 4.2, -4.2, 4.2, .7, mw, mg, .030, False)
    flat = lambda mat: (lambda: laid("flat", -4.2, 4.2, -4.2, 4.2, .02, mat()))
    oak = flat(lambda: uneven(boards("dance", "herringbone_parquet", 2.6, (1, .88, .70), .58, 1.15, .8, (.22, .42)), .5, .85, 1.05)); stage = flat(lambda: uneven(scanned("stg", "old_wooden_floor_02", 2.9, (.80, .66, .54), .55, 1.0, .9, (.4, .6), .4, .001), .5, .8, 1.05)); rug = flat(lambda: uneven(scanned("rugw", "poly_wool_herringbone", .7, (.80, .74, .63), .35, 1.3, .9, (.9, 1), .6, .002), .8, .92, 1.03)); aisle = flat(lambda: uneven(linen("aislel", (.90, .87, .80), .5), .9, .92, 1.03))
    return laid_out([("white", 5.6, 5.6, white, 0)] + [(n, 8.4, 8.4, f, 0) for n, f in (("marble", marble), ("oak", oak), ("stage", stage), ("rug", rug), ("aisle", aisle))], 26.5)

if WHAT == "floor":
    sc = reset(*((1080, 720, 24) if TEST_ else (3840, 2560, 64))); w, name = W_, ROOM + "-floor"; M = Mats(); common(M); {"lawn": lawn_ground, "barn": barn_ground, "hall": hall_ground}[ROOM](M); sc.view_settings.exposure = {"lawn": .72, "barn": .62, "hall": .10}[ROOM]
else:
    sc = reset(100, 100, 32 if TEST_ else 128); w, h = {"set": set_, "more": set_, "things": things, "surfaces": surfaces}[WHAT](); k = PX if WHAT != "surfaces" else PX * .75; sc.render.resolution_x, sc.render.resolution_y = int(w * k), int(h * k); name = ROOM + "-" + WHAT if WHAT in ("set", "more") else WHAT; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    g = laid("ground", -60, 60, -60, 60, -.02, principled("g", (.35, .33, .29), .9)[0]); g.visible_camera = False; world((.86, .88, .92), .42); over(900 * 50 * 50 / 320, (1, .97, .93), 11, (50, 50)); C.sun("side", -135, 48, 1.1, 50, (1, .96, .90)); sc.view_settings.exposure = .1; json.dump({"w": w, "h": h, "cells": CELLS}, open(os.path.join(OUT_, name + ".json"), "w"))
c = sc.cycles; c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 16; c.adaptive_threshold = .04; c.use_light_tree = True; c.sample_clamp_indirect = 6; sc.view_settings.look = "AgX - Base Contrast"
cam = bpy.data.cameras.new("top"); cam.clip_end = 200; cam.sensor_width = 36; o = bpy.data.objects.new("top", cam); o.location = (0, 0, 36); col().objects.link(o); sc.camera = o
if WHAT == "floor": cam.lens = 36 * 36 / w
else: cam.type = "ORTHO"; cam.ortho_scale = max(w, h)
F_ = os.path.join(OUT_, name + ".png"); render_still(F_); WHAT == "floor" and develop(F_)
