"""The seating room in pieces, by day: three empty floors, and every table, chair and thing on a clear ground, so the page (rooms_play/) can put them anywhere.
  blender -b --python-use-system-env -P room_pieces.py -- <lawn|barn|hall> day <out dir> <floor|set|things|dance> [test]     then pack_rooms.py
set = that room's tables and chair; things and dance are the same for all (say hall). Writes <room>-floor.png, or <name>.png with <name>.json: where each piece lies (metres from the
picture's middle). All pieces are lit alike and softly from above, without a shadow on the floor, so any goes with any floor and may be turned; the page lays the shadows."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from rooms import _P
WHAT = A_[3]; PX = 120 if TEST_ else 240; CELLS = {}
def cell(name, x, y, w, h): CELLS[name] = (x, y, w, h)
def each_side(n, side, place, gb, z, a, b):
    for s in (-1, 1): [(again(place, (s * a + q.normal(0, .006), y + q.normal(0, .008), z), (0, 0, s * math.pi / 2 + q.normal(0, .03))), again(gb, (s * b, y + s * .16, z)), again(gb, (s * (b + .05), y + s * .245, z), (0, 0, 0), .86)) for y in (np.arange(n) - (n - 1) / 2) * .75]
def around(n, r, place, gb, z):
    for i in range(n): t = TAU * i / n + math.pi / 2 + q.normal(0, .012); again(place, ((r - .20) * math.cos(t), (r - .20) * math.sin(t), z), (0, 0, t + math.pi / 2)); [again(gb, (k * math.cos(t + o), k * math.sin(t + o), z), (0, 0, 0), s) for k, o, s in ((r - .37, .24, 1), (r - .30, .33, .86))]
def two(place, gb, z):
    [again(place, (s * .46, .19, z), (0, 0, math.pi)) for s in (-1, 1)]; [again(gb, (s * .46 + .2, .04, z)) for s in (-1, 1)]; [again(gb, (s * .46 + .27, .10, z), (0, 0, 0), .86) for s in (-1, 1)]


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
            for y in np.linspace(-L / 2 + .8, L / 2 - .8, max(2, round(n / 2.4))): old = set(bpy.data.objects); posy(.17, .82, 6); [setattr(o, "location", o.location + Vector((0, y, 0))) for o in bpy.data.objects if o not in old]
        else: runner(L, .075 if room == "barn" else .10, .78, int(62 * L), int((2.6 if room == "barn" else 3.1) * L), .11 if room == "barn" else .125)
        ys = np.arange(-L / 2 + .45, L / 2 - .3, .85); tapers(M, [(q.uniform(-.13, .13), y + q.uniform(-.1, .1)) for y in ys], z, False); votives(M, [(q.uniform(-.2, .2), y) for y in q.uniform(-L / 2 + .2, L / 2 - .2, int(L * 1.6))], z, False); each_side(n, 1, place, gb, z, half - .165, half - .32)
    def round_(n, r):
        if room == "barn":
            k = 9; w = 2 * r / k
            for i in range(k):
                a, b = -r + w * i + .002, -r + w * (i + 1) - .002; f = lambda x: math.sqrt(max(0, r * r - x * x)); X = np.linspace(a, b, 9); dy = q.uniform(-3, 3); o = prism("plank", [(x, -f(x) - dy) for x in X] + [(x, f(x) - dy) for x in X[::-1]], .71, .76, top, .005); o.location.y = dy
            R_ = q.normal(.30, .045, 260); T = q.uniform(0, TAU, 260); leaves("wreath", [(a * math.cos(t), a * math.sin(t), .78 + q.uniform(0, .05)) for a, t in zip(R_, T)], [(-math.sin(t) + q.normal(0, .5), math.cos(t) + q.normal(0, .5), q.uniform(.05, .5)) for t in T], .105, _P["leaf"]); flowers(None, q, [(.30 * math.cos(t), .30 * math.sin(t), .83, .10 * q.uniform(.6, 1.2)) for t in q.uniform(0, TAU, 9)], green=3); tapers(M, [(.11 * math.cos(t), .11 * math.sin(t)) for t in RING(3)], z, False, .27); lathe("leg", [(.0, .7), (.1, .7), (.1, 0)], top, 30)
        else: drape([(r * math.cos(a), r * math.sin(a)) for a in RING(190)], .75, top, 3.4, .10, q.uniform(0, 9)); posy(.27 if room == "hall" else .24, .84 if room == "hall" else .80, 8); tapers(M, [(.38 * math.cos(a), .38 * math.sin(a)) for a in RING(3) + q.uniform(0, 2)], z, False)
        votives(M, [(k * math.cos(a), k * math.sin(a)) for a, k in zip(q.uniform(0, TAU, 5), q.uniform(.38, .47, 5))], z, False); around(n, r, place, gb, z)
    def sweet():
        if room == "barn": [box("plank", (2.3, .196, .05), (0, -.3 + .2 * k, .735), boards("walnutx", "brown_planks_09", 1.0, (.92, .76, .58), .70, 1.25, 1.1, turn=math.pi / 2), .006) for k in range(4)]
        else: drape(oblong(2.4, .86), .75, top, 5, .09, 2)
        flowers(M, q, [(q.uniform(-1.05, 1.05), -.30 + q.normal(0, .07), .78, .11 * q.uniform(.6, 1.3)) for _ in range(16)], green=5); tapers(M, [(x, -.14) for x in (-.8, -.1, .12, .75)], z, False); two(place, gb, z)
    return {"round8": lambda: round_(8, .90), "round10": lambda: round_(10, 1.05), "long8": lambda: long_(4), "long12": lambda: long_(6), "long16": lambda: long_(8), "sweet": sweet}, ch


def set_():
    """a room's own six tables and its chair, on one picture"""
    M = Mats(); common(M); T, ch = dressed(ROOM, M); y = 4.45
    for n, x, yy, w, h, turn in (("round8", -2.3, 2.95, 2.7, 2.9, 0), ("round10", .75, 2.95, 3.1, 2.9, 0), ("chair", 3.0, 2.95, 1.2, 1.4, 0), ("long16", 0, .55, 7.1, 1.7, 90), ("long12", 0, -1.25, 5.6, 1.7, 90), ("long8", -1.75, -3.05, 3.9, 1.7, 90), ("sweet", 1.95, -3.05, 3.0, 1.7, 0)):
        c = group(ch if n == "chair" else T[n]); stand(c, x, yy, turn); cell(n, x, yy, w, h)
    return 7.4, 8.8
def things():
    M = Mats(); common(M); wl = boards("walnutt", "brown_planks_09", 1.0, (.92, .76, .58), .70, 1.25, 1.1); cloth_ = linen("cloth", (.90, .87, .81))
    stand(group(piano, M), -4.0, 1.6, 0, .92); cell("piano", -4.0, 2.0, 2.2, 3.8)
    def bar():
        for x, t in ((-1.4, 10), (0, 80), (1.4, 30)): prop("wine_barrel_01", (x, .1, 0), t)
        [box("plank", (3.6, .19, .05), (0, -.1 + .195 * i, .90), boards("walnutx", "brown_planks_09", 1.0, (.92, .76, .58), .70, 1.25, 1.1, turn=math.pi / 2), .006, (0, 0, q.normal(0, .2))) for i in range(3)]; cp = coupe(M); [again(cp, (-1.55 + .125 * i, .02 + .12 * j, .925)) for i in range(7) for j in range(2)]; prop("wine_bottles_01", (.8, .05, .925), 15); votives(M, [(-.3, .0), (.1, .2)], .925, False)
    stand(group(bar), .2, 3.0); cell("bar", .2, 3.1, 4.2, 1.5)
    def cake():
        drape([(.55 * math.cos(a), .55 * math.sin(a)) for a in RING(120)], .745, cloth_, 4.5, .10, 2); ice = principled("icing", (.90, .87, .81), .5)[0]; z = .745
        for r_, h_ in ((.24, .15), (.17, .14), (.105, .13)): lathe("tier", rounded([(0, 0), (r_, 0), (r_, h_), (0, h_)], .008), ice, 96).location = (0, 0, z); z += h_
        flowers(M, q, [(.2 * math.cos(a), .2 * math.sin(a), .93 + .1 * i, .06) for i, a in enumerate((.3, .8, 1.3, 1.9))] + [(.03, -.02, z + .02, .06)], green=3)
    stand(group(cake), 3.5, 3.0); cell("cake", 3.5, 3.0, 1.7, 1.7)
    def lounge():
        wool = scanned("wool", "poly_wool_herringbone", .6, (.78, .73, .64), .3, 1.35, .9, (.9, 1), .6, .002); box("rug", (3.4, 2.0, .012), (0, 0, .004), wool, .004, (0, 0, .6)); prop("Sofa_01", (0, -.82, 0), 180, 1.1); prop("ArmChair_01", (-1.6, .2, 0), 100, .95); prop("ArmChair_01", (1.6, .2, 0), -98, .95); lathe("low", rounded([(0, .38), (.38, .38), (.38, .42), (0, .42)], .01), wl, 80).location = (0, .2, 0); votives(M, [(-.1, .25), (.1, .1)], .42, False)
    stand(group(lounge), .1, .15); cell("lounge", .1, 0, 4.6, 3.2)
    tr = group(olive, None); stand(tr, 3.9, -.3, 40); [stand(tr, 3.9, -.3, t, k) for t, k in ((130, .9), (220, .95), (310, .85))]; cell("olive", 3.9, -.3, 3.0, 3.4)
    return 11, 8
def dance():
    M = Mats(); common(M); Z = 2400; im = np.ones((Z, Z, 3)) * np.array((226, 222, 213)); u = Image.fromarray((np.clip(smooth_noise((300, 300), 30, 4) * .5 + .5, 0, 1) * 255).astype(np.uint8)).resize((Z, Z), Image.BICUBIC); im *= (.955 + .06 * np.asarray(u, np.float32)[..., None] / 255); sc_ = Image.new("L", (Z, Z)); d = ImageDraw.Draw(sc_)
    for _ in range(300): a, x, y, L = q.uniform(0, 3.1), q.uniform(0, Z), q.uniform(0, Z), q.uniform(20, 170); d.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=int(q.uniform(10, 30)), width=2)
    for k in range(1, 5): d.line((Z * k / 5, 0, Z * k / 5, Z), fill=70, width=2); d.line((0, Z * k / 5, Z, Z * k / 5), fill=70, width=2)
    im *= 1 - np.asarray(sc_.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255 * .55; G = Image.new("L", (Z, Z)); ImageDraw.Draw(G).ellipse((60, 60, Z - 60, Z - 60), outline=255, width=6); k = np.asarray(G, np.float32)[..., None] / 255; im = im * (1 - k) + np.array((176, 138, 78)) * k; m = drawn("white-plain", Image.fromarray(im.astype(np.uint8)), G, .34, .1); r = 2.75
    def white(): lathe("disc", rounded([(0, 0), (r, 0), (r, .045), (0, .045)], .01), principled("edge", (.80, .78, .74), .5)[0], 180); mesh("floor", [(r * .998 * math.cos(a), r * .998 * math.sin(a), .0465) for a in RING(200)], [tuple(range(200))], m, [(.5 + .5 * math.cos(a), .5 + .5 * math.sin(a)) for a in RING(200)], False)
    def oak():
        dark = scanned("bent", "black_walnut_veneer_01", .6, (.62, .42, .28), .8, 1.15, 1, (.35, .5), .2, .0006); dk = boards("dance", "herringbone_parquet", 2.6, (1, .88, .70), .58, 1.15, .8, (.22, .42)); box("deck", (5.3, 5.3, .035), (0, 0, .012), dk, .004); [box("trim", (5.44 if a else .07, .07 if a else 5.44, .04), (0 if a else s * 2.69, s * 2.69 if a else 0, .012), dark, .006) for a in (0, 1) for s in (-1, 1)]
    def marble(): mw = scanned("honedw", "Marble012", 1.7, (.93, .91, .87), .2, 1.0, .9, (.16, .30), .05, .0004); mg = scanned("honedg", "Marble016", 1.9, (.46, .455, .44), .15, 1.15, .6, (.16, .30), .05, .0004); tiles(-2.45, 2.45, -2.45, 2.45, .7, mw, mg, .030, False); box("bed", (5.02, 5.02, .024), (0, 0, .012), M.old, .004)
    for i, f in enumerate((white, oak, marble)): stand(group(f), (i - 1) * 5.9, 0); cell("dance-" + f.__name__, (i - 1) * 5.9, 0, 5.8, 5.8)
    return 17.8, 6


if WHAT == "floor":
    sc = reset(*((1080, 720, 24) if TEST_ else (3840, 2560, 64))); w, name = W_, ROOM + "-floor"; M = Mats(); common(M); {"lawn": lawn_ground, "barn": barn_ground, "hall": hall_ground}[ROOM](M); sc.view_settings.exposure = {"lawn": .72, "barn": .62, "hall": .10}[ROOM]
else:
    sc = reset(100, 100, 32 if TEST_ else 128); w, h = {"set": set_, "things": things, "dance": dance}[WHAT](); k = PX if WHAT != "dance" else PX * .75; sc.render.resolution_x, sc.render.resolution_y = int(w * k), int(h * k); name = ROOM + "-set" if WHAT == "set" else WHAT; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    g = laid("ground", -60, 60, -60, 60, -.02, principled("g", (.35, .33, .29), .9)[0]); g.visible_camera = False; world((.86, .88, .92), .42); over(900, (1, .97, .93), 11, (20, 16)); area("side", (-9, 9, 11), (0, 0, 0), (7, 7), 800, (1, .96, .90)); unseen(col().objects[-1]); sc.view_settings.exposure = .1; json.dump({"w": w, "h": h, "cells": CELLS}, open(os.path.join(OUT_, name + ".json"), "w"))
c = sc.cycles; c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 16; c.adaptive_threshold = .04; c.use_light_tree = True; c.sample_clamp_indirect = 6; sc.view_settings.look = "AgX - Base Contrast"
cam = bpy.data.cameras.new("top"); cam.clip_end = 200; cam.sensor_width = 36; o = bpy.data.objects.new("top", cam); o.location = (0, 0, 36); col().objects.link(o); sc.camera = o
if WHAT == "floor": cam.lens = 36 * 36 / w
else: cam.type = "ORTHO"; cam.ortho_scale = max(w, h)
F_ = os.path.join(OUT_, name + ".png"); render_still(F_); WHAT == "floor" and develop(F_)
