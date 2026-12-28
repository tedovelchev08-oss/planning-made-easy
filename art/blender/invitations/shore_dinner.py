"""Dinner on the shore: a long table by the sea, rendered one light at a time.
  blender -b --python-use-system-env -P shore_dinner.py -- <scene> <out dir> [test]
scenes: end-tall | end-wide (the table)   sea-tall | sea-wide   place-tall | place-wide (a menu on a plate)   seats   taper | stick | lantern
Every scene but the cut-outs is saved as passes, linear light in plain sRGB: the sky alone (dusk, blue, night) and each group of
flames alone (a, b, c ... lamp). Light adds up, so the page (lamps.js) can light, flicker and dim every candle by itself.
<scene>.json holds each pass's exposure, where the flames stand and where words go."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tide_sand as T
from next_six import *
import options as O
plate = O.plate
from bpy_extras.object_utils import world_to_camera_view as wcv
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME, OUT = ARGS[0], ARGS[1]; TEST = T.TEST = len(ARGS) > 2 and ARGS[2] == "test"
SC = reset(900, 900, 40 if TEST else 200); k = .42; LIGHTS, FLAMES = {}, []
DUSK = [(0, (1.0, .42, .20)), (.05, (1.0, .30, .26)), (.14, (.80, .22, .36)), (.34, (.26, .14, .40)), (.80, (.06, .06, .22))]
BLUE = [(0, (.42, .24, .34)), (.06, (.26, .19, .40)), (.20, (.09, .13, .36)), (.50, (.03, .06, .22)), (.9, (.015, .03, .12))]
NIGHT = [(0, (.050, .085, .17)), (.10, (.030, .055, .13)), (.35, (.012, .024, .075)), (.9, (.005, .010, .036))]
SKIES = dict(dusk=(DUSK, .80), blue=(BLUE, .95), night=(NIGHT, 1.0))


def size(w, h): SC.render.resolution_x, SC.render.resolution_y = (w // 2, h // 2) if TEST else (w, h)
def shape(kind): size(*((1080, 1920) if kind == "tall" else (1800, 1012)))
def group(g, *obs):
    for o in obs: LIGHTS.setdefault(g, []).append(o)
FL = glow("flame", (1, .52, .17), 26); WX = principled("wax", (.93, .86, .72), .45)[0]; BR = brass("br", (.80, .55, .26), .24); WXN = WX.node_tree.nodes["Principled BSDF"].inputs; WXN["Subsurface Weight"].default_value = .55; WXN["Subsurface Radius"].default_value = (.020, .010, .005); WXN["Subsurface Scale"].default_value = .5
def flame(x, y, z, g, s=1.0, watts=1.7):
    f = lathe("flame", [(.0001, 0), (.0036, .003), (.0050, .009), (.0038, .019), (.0016, .028), (.0001, .036)], FL, 24); f.scale = (s,) * 3; f.location = (x, y, z); f.visible_diffuse = f.visible_glossy = False
    p = point((x, y, z + .018 * s), watts, (1, .50, .19), .006 * s); group(g, f, p); FLAMES.append(((x, y, z + .016 * s), g, .036 * s))
def candle(x, y, z, h, g, s=1.0, watts=1.7):
    lathe("stick", rounded([(0, 0), (.035 * s, 0), (.032 * s, .010 * s), (.011 * s, .022 * s), (.009 * s, .050 * s), (.015 * s, .056 * s), (.009 * s, .062 * s), (.010 * s, .085 * s), (.020 * s, .092 * s), (.018 * s, .104 * s), (0, .104 * s)], .0012 * s), BR, 48).location = (x, y, z)
    lathe("candle", rounded([(0, 0), (.0115 * s, 0), (.0108 * s, h), (.006 * s, h + .0005), (0, h - .002 * s)], .001 * s), WX, 32).location = (x, y, z + .10 * s); flame(x, y, z + .10 * s + h + .003 * s, g, s, watts)


def ground_and_sea(reach=(1.66, 2.3, .12), breaker=True):
    m, wet = T.damp(); wet(1.2, .9); T.ground(-1.9, 1.9, -.6, 3.1, 700 if TEST else 1300, 640 if TEST else 1200, m); mesh("far", [(-30, -2, -.012), (-1.85, -2, -.012), (-1.85, 3.4, -.13), (-30, 3.4, -.13), (1.85, -2, -.012), (30, -2, -.012), (30, 3.4, -.13), (1.85, 3.4, -.13), (-1.9, -2, -.004), (1.9, -2, -.004), (1.9, -.58, -.004), (-1.9, -.58, -.004)], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], m, None, False)
    T.sea(700 if TEST else 1200, 560 if TEST else 900, 34, 14, breaker)(*reach)
    O.water("ocean", (.010, .035, .055), .06, 1.1, .35, .30, .12, -.10, 26, 3000, 3000)


def drape(name, x0, x1, y, z, drop, mat, turn=False, folds=5, deep=.016, seed=1):
    """a side of the cloth: it falls straight from the edge and gathers into folds as it goes down"""
    n, q = 220, 26; r = np.random.default_rng(seed); ph = r.uniform(0, 6, 3); V = []
    for i in range(n):
        u = i / (n - 1)
        for j in range(q):
            v = j / (q - 1); a = deep * v ** 1.3 * (math.sin(u * folds * 6.283 + ph[0]) + .45 * math.sin(u * folds * 13.1 + ph[1])) * .6 + .010 * min(1, v * 6); X = x0 + (x1 - x0) * u; Z = z - drop * v + .004 * math.sin(u * folds * 6.283 + ph[0] + 1) * v; V.append((y + a, X, Z) if turn == 1 else (y - a, X, Z) if turn == -1 else (X, y - a, Z))
    mesh(name, V, [(q * i + j, q * i + j + 1, q * (i + 1) + j + 1, q * (i + 1) + j) for i in range(n - 1) for j in range(q - 1)], mat, None, True, 180)


def chair(x, y, s, wd):
    [box("leg", (.035 * k, .035 * k, .46 * k), (x + a * .19 * k, y + b * .19 * k, .23 * k), wd, .002) for a in (-1, 1) for b in (-1, 1)]; box("seat", (.44 * k, .44 * k, .035 * k), (x, y, .46 * k), wd, .005); [box("post", (.034 * k, .034 * k, .52 * k), (x + s * .20 * k, y + b * .19 * k, .71 * k), wd, .003) for b in (-1, 1)]; [box("rail", (.018 * k, .36 * k, .065 * k), (x + s * .20 * k, y, h * k), wd, .003) for h in (.66, .79, .92)]


def cover(rows, gap, half, y0, tops, linen=True):
    """the table itself: cloth, plates, glasses, chairs; returns the height of its top and the middle of each row"""
    ln = scanned("linen", "rough_linen", .16, (1, .955, .89), .5, 1.1, 1, (.8, .95), .5, .0008); top = .76 * k; L = rows * gap; y1 = y0 + L; box("cloth", (2 * half, L, .012), (0, (y0 + y1) / 2, top), ln, .005)
    for s in (-1, 1): drape("fall", y0, y1, s * (half - .002), top + .003, .30 * k * 1.35, ln, s, rows * 3, .014, 3 + s)
    drape("front", -half, half, y0 + .002, top + .003, .30 * k * 1.62, ln, False, 5, .012, 8)
    ch = principled("china", (.90, .88, .84), .16)[0]; wd = scanned("wood", "wood_table_worn", .5, (.70, .50, .34), .8, .9, 1, (.5, .7), .5, .001); gl = principled("gl", (1, 1, 1), .02)[0]; gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1; Y = [y0 + gap * (i + .5) for i in range(rows)]
    for y in Y:
        for s in (-1, 1):
            plate(s * (half - .16 * k), y + .02 * k, top + .007, .135 * k, ch); g = lathe("glass", rounded([(0, 0), (.032, 0), (.032, .003), (.005, .008), (.005, .085), (.030, .110), (.038, .150), (.032, .205), (.030, .205), (.036, .150), (.028, .113), (0, .092)], .001), gl, 60); g.scale = (k,) * 3; g.location = (s * (half - .34 * k), y + .15 * k, top + .007); chair(s * (half + .26 * k), y, s, wd)
    return top + .006, Y


def greens(P0, n, spread, size_=.030):
    ge = leaf_mat("sprig", (.055, .095, .045), (.16, .22, .10)); P, D = [], []
    for x, y, z in P0:
        for _ in range(n): P.append((x + rng.normal(0, spread[0]), y + rng.uniform(-spread[1], spread[1]), z)); D.append((rng.normal(0, 1), rng.normal(0, 1), rng.uniform(.1, .6)))
    leaves("sprig", P, D, size_, ge)
def lantern(x, y, t, s, g, watts=5): load("wooden_lantern_01", (x, y, .002), (0, 0, t), s); p = point((x, y, .115 * s), watts, (1, .48, .17), .02); f = lathe("flame", [(.0001, 0), (.0050, .004), (.0068, .012), (.0050, .026), (.0001, .048)], FL, 20); f.scale = (s * 1.6,) * 3; f.location = (x, y, .055 * s); group(g, p, f); FLAMES.append(((x, y, .09 * s), g, .05 * s))


def shoot(skies, cam, words=None, expo=None):
    """every light by itself, in plain linear sRGB"""
    SC.view_settings.view_transform = "Standard"; SC.view_settings.look = "None"; expo = expo or {}; out = {}; bpy.context.view_layer.update()
    at = lambda p: [round(c, 5) for c in (lambda q: (q.x, 1 - q.y))(wcv(SC, cam, Vector(p)))]
    allg = list(LIGHTS); only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
    for g in list(skies) + allg:
        if only and g not in only: continue
        for h in allg:
            for o in LIGHTS[h]: o.hide_render = h != g
        for o in LIGHTS.get("sky", []): o.hide_render = True
        for h, o in MOON: o.hide_render = h != g
        if g in SKIES: O.grade(*SKIES[g])
        else: SC.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0
        SC.view_settings.exposure = out[g] = expo.get(g, 0); render_still(os.path.join(OUT, f"{NAME}-{g}{'-test' if TEST else ''}.png"))
    r = SC.render; hgt = lambda p, s: abs(wcv(SC, cam, Vector(p) + Vector((0, 0, s))).y - wcv(SC, cam, Vector(p)).y)
    json.dump(dict(ratio=r.resolution_x / r.resolution_y, expo=out, flames=[at(p) + [round(hgt(p, s), 5), g] for p, g, s in FLAMES], words={n: [at(p) for p in q] for n, q in (words or {}).items()}), open(os.path.join(OUT, NAME + ".json"), "w"))
MOON = []


def end(kind):
    half = .46 * k; y0 = -.19; rows, gap = 5, .58 * k; ground_and_sea(); top, Y = cover(rows, gap, half, y0, 5)
    for i in range(9): candle((i % 2 - .5) * .10 * k, y0 + .15 * k + i * .325 * k, top, (.20, .28, .24)[i % 3] * k, "abc"[min(2, i // 3)], k, 1.5)
    greens([((i % 2 - .5) * .10 * k, y0 + .15 * k + i * .325 * k, top + .006) for i in range(9)], 24, (.030, .07), .030)
    for x, y, t in (((-.275, -.40, 20), (.285, -.46, -30)) if kind == "tall" else ((-.74, -.10, 20), (.80, -.02, -30))) + ( (-.66, .62, 50), (.68, .78, 10)): lantern(x, y, t, .5, "lamp", 2.6)
    s = sun("moon", 88, 17, .25, 1, (.60, .74, 1)); MOON.append(("night", s))
    zt = top - .004; f = lambda x, z: (x, y0 - .010, z); q = {"names": [f(-half * .92, zt - .010), f(half * .92, zt - .010), f(half * .92, zt - .30 * k * 1.40), f(-half * .92, zt - .30 * k * 1.40)]}; shape(kind)
    cam = camera((.0, -1.02, .60), (0, .40, .305), 32, 5.6, 1.0) if kind == "tall" else camera((.0, -1.16, .56), (0, .40, .285), 31, 5.6, 1.1); cam.data.clip_end = 9000; shoot(("dusk", "night"), cam, q, dict(a=.2, b=.2, c=.2, lamp=.5, night=1.2))


def sea(kind):
    ground_and_sea((1.25, 1.1, .05), False); s = sun("moon", 88, 19, .5, 1.2, (.66, .78, 1)); MOON.append(("night", s)); shape(kind)
    cam = camera((0, -1.3, .52), (0, 3.4, .62 if kind == "tall" else .50), 26 if kind == "tall" else 24, None); cam.data.clip_end = 9000; shoot(("dusk", "blue", "night"), cam, None, dict(night=1.2, blue=.4))


def seats():
    half = .52 * k; rows, gap = 3, .80 * k; y0 = 0; m, wet = T.damp(); wet(9, 0); T.ground(-1.6, 1.6, -1.2, 2.4, 700 if TEST else 1300, 700 if TEST else 1300, m); top, Y = cover(rows, gap, half, y0, 3); pp = scanned("strip", "Paper001", .3, (1, .95, .85), .6, 1.05, 1, (.8, .95), .3, .0003); q = {}; n = 0
    for y in Y[::-1]:
        for s in (-1, 1):
            x, yy, w, h = s * (half - .20 * k), y - .20 * k, .175 * k, .048 * k; box("name", (2 * w, 2 * h, .0012), (x, yy, top + .0018), pp, .0004); q["n%d" % n] = [(x - w, yy + h, top + .003), (x + w, yy + h, top + .003), (x + w, yy - h, top + .003), (x - w, yy - h, top + .003)]
            candle(s * .075 * k, y + .08 * k, top, .15 * k, "s%d" % n, k * 1.05, 1.15); n += 1
    greens([(0, y0 + gap * rows * (i + .5) / 9, top + .006) for i in range(9)], 16, (.012, .06), .028); size(1080, 1440); mid = y0 + rows * gap / 2; cam = camera((0, mid - 1.42, 1.72), (0, mid - .03, .30), 66, None)
    s = sun("moon", 60, 40, .10, 4, (.60, .74, 1)); MOON.append(("night", s)); shoot(("night",), cam, q, dict(night=1.6))


def place(kind):
    global k
    ln = scanned("linen", "rough_linen", .16, (1, .955, .89), .5, 1.1, 1, (.8, .95), .5, .0014); N_ = 300; gx, gy = np.meshgrid(np.linspace(-1.2, 1.2, N_), np.linspace(-.8, 1.6, N_)); gz = .0035 * smooth_noise((N_, N_), 16, 4) + .0016 * smooth_noise((N_, N_), 5, 5); i = np.arange(N_ * N_).reshape(N_, N_); mesh("cloth", np.stack([gx.ravel(), gy.ravel(), gz.ravel() - .006], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), ln, None, True, 180)
    ch = principled("china", (.90, .88, .84), .14)[0]; plate(0, 0, .0, .165, ch); plate(0, 0, .010, .128, ch); pp = scanned("card", "Paper001", .3, (1, .95, .86), .6, 1.05, 1, (.8, .95), .35, .0004); w, h = .094, .138; box("menu", (2 * w, 2 * h, .0016), (0, 0, .041), pp, .0005, (3, 0, 0)); z = lambda y: .0420 + y * math.sin(math.radians(3))
    gl = principled("gl", (1, 1, 1), .02)[0]; gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1; pro = rounded([(0, 0), (.036, 0), (.036, .003), (.005, .008), (.005, .095), (.034, .125), (.043, .165), (.036, .225), (.034, .225), (.041, .165), (.032, .128), (0, .104)], .001)
    for x, y in ((.20, .20), (.285, .13)): lathe("glass", pro, gl, 72).location = (x, y, 0)
    for x, y, h_, g in ((-.17, .27, .16, "a"), (.03, .36, .22, "a"), (-.34, .44, .19, "b"), (.36, .48, .24, "b"), (.62, .30, .17, "b"), (-.62, .28, .21, "b")): candle(x, y, 0, h_, g, 1.0, 3.6)
    greens([(-.22, .10, .004), (-.25, -.02, .004), (-.24, -.12, .004), (.26, -.06, .004), (.24, -.14, .004), (-.10, .30, .004), (.12, .33, .004), (.40, .36, .004), (-.44, .36, .004)], 12, (.022, .045), .050)
    shape(kind); cam = camera((0, -.50, .72), (0, .075, .03), 52, 5.6, .84) if kind == "tall" else camera((0, -.46, .62), (0, .085, .03), 38, 5.6, .75)
    q = {"menu": [(-w, h, z(h)), (w, h, z(h)), (w, -h, z(-h)), (-w, -h, z(-h))]}; shoot(("dusk",), cam, q, dict(a=-.3, b=-.2))


def cut(w, h, H, at=0):
    """a thing by itself on nothing, seen straight on; H = how tall the frame is"""
    SC.render.film_transparent = True; size(w, h); c = camera((0, -4, at), (0, 0, at), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = max(H, H * w / h); return c
def alone(): SC.view_settings.view_transform = "Standard"; SC.view_settings.look = "None"; render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))
def dim(): SC.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.10, .12, .22, 1); SC.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .5
def taper():
    dim(); V = rounded([(0, -1.2), (.0125, -1.2), (.0115, -.004), (.0098, 0), (.0060, -.0022), (0, -.0034)], .0006); lathe("candle", V, WX, 64); tube("wick", [(0, 0, -.004), (.0004, 0, .004), (.0016, 0, .0085)], .0006, principled("wick", (.02, .015, .01), .9)[0])
    for a, L, r in ((-.5, .050, .0021), (.35, .028, .0017), (1.0, .075, .0023), (-1.1, .018, .0016)): x, y = .0113 * math.sin(a), -.0113 * math.cos(a); tube("run", [(x, y, -.002), (x * 1.04, y * 1.04, -L * .5), (x * 1.05, y * 1.05, -L)], r, WX); b = lathe("drop", [(0, -r * 1.7), (r * 1.1, -r * .9), (r * 1.35, 0), (r, r * 1.4), (0, r * 2)], WX, 20); b.location = (x * 1.05, y * 1.05, -L)
    point((0, 0, .020), .50, (1, .52, .20), .004); point((0, -.03, .020), .10, (1, .55, .25), .01); cut(200, 2200, .33, -.155); alone()
def stick():
    dim(); s = 1.0; lathe("stick", rounded([(0, 0), (.046, 0), (.044, .008), (.016, .020), (.011, .040), (.010, .075), (.018, .084), (.010, .093), (.011, .130), (.024, .140), (.025, .160), (.0128, .161), (.0128, .150), (0, .150)], .0012), BR, 96); area("k", (-.4, -.5, .5), (0, 0, .08), (.3, .3), 6, (1, .62, .32)); area("r", (.5, -.1, .3), (0, 0, .08), (.1, .5), 4, (1, .55, .28)); cut(640, 1000, .175, .083); alone()
def lamp_():
    dim(); load("wooden_lantern_01", (0, 0, 0), (0, 0, 24), 1); o = [x for x in bpy.context.scene.objects if x.type == "MESH"]; bpy.context.view_layer.update(); B = [x.matrix_world @ Vector(c) for x in o for c in x.bound_box]; z1 = max(b.z for b in B); print("LANTERN", z1, min(b.x for b in B), max(b.x for b in B)); flame(0, 0, .075, "x", 2.4, 22); point((0, 0, .15), 16, (1, .48, .17), .03); area("k", (-.6, -.9, .7), (0, 0, .15), (.5, .5), 5, (.8, .75, 1)); cut(700, 1000, z1 * 1.06, z1 * .5); alone()
{"end": lambda t: end(t), "sea": lambda t: sea(t), "place": lambda t: place(t), "seats": lambda t: seats(), "taper": lambda t: taper(), "stick": lambda t: stick(), "lantern": lambda t: lamp_()}[NAME.split("-")[0]](NAME.split("-")[-1])
