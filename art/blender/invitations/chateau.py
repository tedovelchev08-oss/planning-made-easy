"""Château: a walk through a French castle on the one straight line of its doors, from the gates at noon to fireworks at night.
  blender -b --python-use-system-env -P chateau.py -- <what> <out dir> [test] [frame] [from-to]
  look-<room>-<tall|wide>   one still from a few steps inside, to judge the room by
The rooms stand one behind the other along +y; the camera only ever walks that line. A room is built with the one after it, seen through its doors."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau_parts import *
from chateau_parts import I, _P
from chateau_attire import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT, OUT = ARGS[:2]; TEST = "test" in ARGS; NUMS = [int(a) for a in ARGS[2:] if a.isdigit()]
LATE = [(0, (1.0, .90, .72)), (.15, (.62, .80, .98)), (.4, (.22, .50, .92)), (.8, (.07, .22, .62))]
AMBER = [(0, (1.0, .55, .15)), (.20, (1.0, .62, .28)), (.40, (.96, .64, .46)), (.62, (.40, .62, .90)), (.90, (.12, .36, .80))]
DUSK = [(0, (1.0, .42, .26)), (.12, (.86, .30, .42)), (.35, (.26, .16, .52)), (.8, (.04, .06, .28))]
NIGHT = [(0, (.10, .12, .34)), (.15, (.05, .07, .26)), (.4, (.018, .030, .15)), (.8, (.006, .010, .06))]
NOON = [(0, (.80, .92, 1.0)), (.15, (.42, .72, 1.0)), (.4, (.14, .42, .92)), (.8, (.04, .18, .66))]
#        from, to, half its width, height
ROOMS = {"hall": (0, 15, 5.6, 9.6), "gallery": (15, 30, 2.7, 4.5), "chapel": (30, 47, 4.3, 6.2), "orangery": (47, 62, 4.3, 5.2), "banquet": (62, 80, 3.9, 6.2), "ballroom": (80, 98, 5.0, 8.4), "library": (98, 109, 2.9, 5.4), "suite": (0, 12.5, 3.9, 5.5)}; ORDER = list(ROOMS)


def shell(n, M, wall, holes={}, door=True, ceil=None):
    """four walls with their holes, and the ceiling"""
    y0, y1, w, h = ROOMS[n]; d = (-DW, DW, 0, DH, 0); opened(left(w), y0, y1, h, holes.get("left", []), wall); opened(right(w), y0, y1, h, holes.get("right", []), wall); fw = far(y1 - .3); up = holes.get("far", []); m_ = min([b[2] for b in up], default=h) - .3 if up else h; opened(fw, -w, w, m_, [d], wall)
    if up: opened(lambda a, b, d_: fw(a, b + m_, d_), -w, w, h - m_, [(a0, a1, b0 - m_, b1 - m_, ar) for a0, a1, b0, b1, ar in up], wall)
    opened(back(y0), -w, w, h, [d], wall)
    if ceil: mesh("ceiling", [(-w, y0, h), (w, y0, h), (w, y1, h), (-w, y1, h)], [(0, 1, 2, 3)], ceil, None, False)


def hall(M, S):
    """marble, a stair up either side, the sun coming in high over the far doors"""
    n = "hall"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; up = [(-3.9, -2.3, 5.9, 8.6, .8), (-.95, .95, 5.9, 9.0, .95), (2.3, 3.9, 5.9, 8.6, .8)]; st = scanned("stone", "white_plaster_02", 2.6, (.30, .47, .66), .5, 1.0, .5, (.38, .55), .10, .001); pale = scanned("pale", "white_plaster_02", 2.6, (.50, .64, .78), .5, 1.0, .5, (.38, .55), .10, .001); side = [(y - .8, y + .8, 5.2, 8.4, .8) for y in (3.2, 7.0, 10.8)]
    shell(n, M, st, {"far": up, "left": side}, ceil=M.white); tiles(-w, w, y0, y1, .92, M.marble, M.black); fw = far(Yf)
    for a0, a1, b0, b1, ar in up: window(fw, a0, a1, b0, b1, M, ar, .3, 2, 3)
    for a0, a1, b0, b1, ar in side: window(left(w), a0, a1, b0, b1, M, ar, .3, 2, 3)
    for s in (-1, 1): panel(fw, *sorted((s * 1.62, s * 1.92)), .55, 4.1, M, 0, .7, pale); panel(fw, *sorted((s * 2.25, s * 2.78)), .55, 4.1, M, 0, .8, pale); fix(S["drop"], fw, s * 2.515, 3.75, .55, .02); fix(S["rose"], fw, s * 2.515, 2.3, .50, .02)
    # the gallery over the doors, and the flights that lead to it
    Zb = 4.85; Yb = y1 - 2.3; rail = 1.02; bal = baluster(.80, M.marble); box("floor", (2 * w, Yf - Yb, .26), (0, (Yf + Yb) / 2, Zb - .13), M.marble, .02); sweep(far(Yb), [(w, Zb), (-w, Zb)], [(o * .7, d * .55) for o, d in CORNICE], M.white, False); sweep(far(Yb), [(w, Zb - .165), (-w, Zb - .165)], [(-.014, .15), (-.014, .17), (0, .18), (.014, .17), (.014, .15)], M.gold, False)
    run = w - 3.55; N = 26; Y0s = 4.4; Y1s = Yb; rise, tread = Zb / N, (Y1s - Y0s) / N; blue = scanned("runner", "velour_velvet", .9, (.03, .10, .36), 1.1, 1.0, 1, (.8, .95), .6, .003)
    for s in (-1, 1):
        for i in range(N): y = Y0s + i * tread; box("step", (run, tread + .04, rise * (i + 1)), (s * (w - run / 2), y + tread / 2, rise * (i + 1) / 2), M.marble, .012); box("runner", (run * .62, tread + .055, .012), (s * (w - run / 2 - .02), y + tread / 2 - .004, rise * (i + 1) + .006), blue, .004); box("runner", (run * .62, .012, rise), (s * (w - run / 2 - .02), y - .026, rise * (i + .5)), blue, .004)
        x = s * (3.55 + .10); L = lambda i, z: (x, Y0s + (i + .5) * tread, rise * (i + 1) + z); [again(bal, L(i + o, 0 if o == 0 else rise * .5)) for i in range(N) for o in (0,)]; tube("rail", [L(-.8, .84)] + [L(i, .84) for i in range(N)] + [(x, Yb + .1, Zb + .86)], .055, M.gold); newel = lathe("newel", rounded([(0, 0), (.17, 0), (.17, .10), (.12, .14), (.12, .92), (.17, .98), (.17, 1.06), (0, 1.06)], .012), M.marble, 48); newel.location = (x, Y0s - .25, 0); ball((x, Y0s - .25, 1.20), .15, M.gold, 40)
        side_ = left(3.55) if s > 0 else right(3.55); wallp = (lambda a, b, d, s=s: V3((s * (3.55 - d), a, b))); sweep(wallp, [(Y0s, .02), (Y1s, .02), (Y1s, Zb - .45), (Y0s + 1.1, .22)], OGEE, M.white, True, 1.0); sweep(wallp, [(Y0s, .02), (Y1s, .02), (Y1s, Zb - .45), (Y0s + 1.1, .22)], BEAD, M.gold, True, 1.0); fix(S["rose"], wallp, Y1s - 1.5, 1.45, .62, .01)
        # columns carry the gallery, and stand again above it
        c = column(Zb - .42, .21, M); [again(c, (s * a, Yb + .30, 0)) for a in (2.05, 2.95)]; c2 = column(h - Zb - .62, .19, M); [again(c2, (s * a, Yb + .34, Zb)) for a in (1.55, 4.6)]
        r = right(w) if s > 0 else left(w)
        for y in (1.3, 5.1, 8.9): c3 = _col3 if (_col3 := globals().get("_c3")) else globals().setdefault("_c3", column(h - .62, .26, M)); again(c3, (s * (w - .02), y, 0))
        for a0, a1 in ((1.75, 4.65), (5.55, 8.45), (9.35, 12.3)): panel(r, a0, a1, 5.0 if s > 0 else 8.55, 8.55 if s > 0 else 8.8, M) if s > 0 else None
        cornice(r, y0, Yf, h, M, 1.0); skirting(r, y0, 4.2, M, M.marble)
        if s > 0: [fix(S["crest"], r, y, 8.1, 1.1, .01) or fix(S["rose"], r, y, 6.6, 1.5, .01) for y in (3.2, 7.0, 10.8)]
    [again(bal, (x, Yb - .02, Zb)) for x in np.arange(-3.4, 3.41, .24)]; box("rail", (7.1, .19, .09), (0, Yb - .02, Zb + .85), M.marble, .02); tube("rail", [(-3.55, Yb - .02, Zb + .915), (3.55, Yb - .02, Zb + .915)], .028, M.gold); cornice(fw, -w, w, h, M, 1.0)
    # the ceiling: a painted sky in a gilded ring
    c = above(h); ring = [(2.9 * math.cos(a), 6.4 + 4.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)[:-1]]; sweep(c, ring, [(o * 3, d * 3) for o, d in OGEE], M.white); sweep(c, ring, [(o * 3, d * 3) for o, d in BEAD], M.gold); m, nd, l, b = principled("heaven", (.4, .6, .9), .8); tc = nd.new("ShaderNodeTexCoord"); r = nd.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (.10, .30, .72, 1); r.color_ramp.elements[1].color = (1, .84, .70, 1); r.color_ramp.elements[0].position = .25; r.color_ramp.elements[1].position = .75; l.new(noise(nd, l, .75, 9, tc.outputs["Object"], 0, 1), r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"]); slab(c, ring, .006, m)
    ch = crystal(M); hang(ch, (0, 6.4, 5.5), 1.7, M, 260); tube("chain", [(0, 6.4, 8.6), (0, 6.4, h)], .03, M.gold); fix(S["rose"], c, 0, 6.4, 1.8, .03)
    # flowers either side of the doors, on their marble
    q = np.random.default_rng(2); flowers(M, q, [(s * 1.72, 7.6, 1.42, .52) for s in (-1, 1)])
    for s in (-1, 1): lathe("ped", rounded([(0, 0), (.30, 0), (.30, .10), (.22, .16), (.20, .84), (.28, .92), (.28, 1.0), (0, 1.0)], .015), M.marble, 64).location = (s * 1.72, 7.6, 0); lathe("urn", rounded([(0, 0), (.12, 0), (.05, .08), (.06, .12), (.22, .26), (.24, .40), (.18, .44), (.22, .48), (0, .46)], .01), M.gold, 64).location = (s * 1.72, 7.6, 1.0)
    # light: the sun high over the gallery, the sky at every window
    C.sun("sun", 81, 40, 26.0, .35, (1, .86, .64)); [panes((a0 / 2 + a1 / 2, y1 + .6, 7.4), (0, 4, 0), (1.6, 2.8), 200, (.92, .95, 1)) for a0, a1, *_ in up]; [panes((-w - .5, a0 / 2 + a1 / 2, 6.8), (2, a0 / 2 + a1 / 2, 1), (1.5, 3), 260, (.80, .90, 1)) for a0, a1, *_ in side]; panes((0, -.2, 3.2), (0, 9, 2.6), (3, 4), 300, (1, .95, .88)); panes((0, Yb + .15, Zb - .5), (0, Yf, 1.7), (4.2, .25), 150, (1, .80, .56)); [panes((s * 3.2, Yb - 1.6, .5), (0, Yf, 2.4), (.5, .5), 60, (1, .84, .62)) for s in (-1, 1)]


def flowers(M, q, spots, kinds=None):
    """round bouquets: (x, y, z, radius)"""
    me = _P.get("roses") or [rose_mesh(a, o, 60 + a, .03) for a, o in ((22, .8), (30, 1.0), (16, .5))]; _P["roses"] = me; cs = _P.get("pinks") or [veined("bq%d" % i, *c) for i, c in enumerate(kinds or PINKS)]; _P["pinks"] = cs; P, D = [], []
    for x, y, z, r in spots:
        for _ in range(int(130 * (r / .5) ** 1.6)): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = d[2] * .8 + .25; p = V3((x + d[0] * r * .92, y + d[1] * r * .92, z + d[2] * r * .85)); put(me[int(q.integers(len(me)))], cs[int(q.choice(len(cs), p=[.34, .24, .26, .16] if len(cs) == 4 else None))], p, d, q.uniform(.15, .25) * (.7 + .5 * r)); [(P.append(p + V3(q.normal(0, .06, 3))), D.append(V3(d) + V3(q.normal(0, .6, 3)))) for _ in range(3)]
    leaves("green", P, D, min(.12, .045 + .19 * min(r for *_, r in spots)), _P.get("leaf") or _P.setdefault("leaf", leaf_mat("lf", (.03, .13, .03), (.18, .36, .08))))


def ground(n, m, z=0): y0, y1, w, h = ROOMS[n]; mesh("floor", [(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)], [(0, 1, 2, 3)], m, None, False)
def renders(*p): return os.path.join(os.path.dirname(os.path.abspath(OUT)), *p)


def gallery(M, S):
    """crimson silk under a gilded vault, and our own pictures as paintings"""
    n = "gallery"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; red = M.silk("crimson", (.36, .006, .018), .95); shell(n, M, red); ground(n, scanned("parquet", "herringbone_parquet", 1.8, (.58, .44, .32), .65, .95, 1.1, (.10, .22), .3, .001)); carpet(.95, y0 + .6, Yf - .7, scanned("runner", "velour_velvet", .9, (.42, .008, .020), 1.1, 1.0, 1, (.8, .95), .6, .003), M)
    A = vault(y0, Yf, w, h, 1.45, M.white); ribs(A, np.arange(y0 + .3, Yf, 2.4), M)
    for f in (left(w), right(w)):
        cornice(f, y0, Yf, h, M, .75); skirting(f, y0, Yf, M); sweep(f, [(y0, .95), (Yf, .95)], OGEE, M.white, False, 1.1); sweep(f, [(y0, .95), (Yf, .95)], BEAD, M.gold, False, 1.1); block(f, y0, Yf, .24, .95, 0, .012, M.white, .004); [panel(f, y + .12, y + 2.28, .34, .84, M, 0, .55) for y in np.arange(y0 + .3, Yf - 1, 2.4)]
    cornice(far(Yf), -w, w, h, M, .75); skirting(far(Yf), -w, -DW - .3, M); skirting(far(Yf), DW + .3, w, M)
    pics = [(renders("bold", k + ".jpg"), b) for k, b in (("meadow", (0, .30, 1, .95)), ("wisteria_day", (0, .40, 1, 1)), ("island_day", (0, .2, 1, .85)), ("lake", (0, .46, 1, 1)), ("balloons", (0, .22, 1, .75)), ("chateau", (0, .3, 1, .85)), ("pavilion", (0, .2, 1, .8)), ("cliff", (0, .2, 1, .85)))]; pics = [p for p in pics if os.path.exists(p[0])]; k = 0
    for i, y in enumerate(np.arange(y0 + 1.5, Yf - .8, 2.4)):
        for f in (left(w), right(w)): painting(f, y, 2.55, 1.30, 1.62, pics[k % len(pics)][0], M, S, pics[k % len(pics)][1]); k += 1
        if i: [sconce(f, y - 1.2, 2.35, M, S, 10) for f in (left(w), right(w))]
    for s in (-1, 1):
        lathe("plinth", rounded([(0, 0), (.24, 0), (.24, .10), (.17, .16), (.16, 1.0), (.23, 1.08), (.23, 1.16), (0, 1.16)], .012), M.marble, 64).location = (s * 1.98, Yf - .62, 0); prop("marble_bust_01", (s * 1.98, Yf - .62, 1.16), -s * 18, 1.45)
        [prop("ClassicConsole_01", (s * (w - .30), y0 + 1.5 + 2.4 * i, 0), -s * 90, .92) for i in (1, 3)]
    flowers(M, np.random.default_rng(4), [(s * (w - .34), y0 + 1.5 + 2.4 * i, 1.20, .30) for s in (-1, 1) for i in (1, 3)]); [lathe("vs", rounded([(0, 0), (.09, 0), (.06, .04), (.13, .15), (.10, .26), (.13, .30), (0, .28)], .006), M.gold, 48).__setattr__("location", (s * (w - .34), y0 + 1.5 + 2.4 * i, .875)) for s in (-1, 1) for i in (1, 3)]
    ch = crystal(M, ((.62, 0, 12), (.42, .36, 8))); [(hang(ch, (0, y, 4.35), .85, M, 60), tube("chain", [(0, y, 5.2), (0, y, h + 1.45)], .015, M.gold), fix(S["rose"], above(h + 1.42), 0, y, .7, .0)) for y in (y0 + 5.1, y0 + 9.9)]
    [panes((0, y, h + 1.2), (0, y, 0), (2.2, 2.2), 120, (1, .94, .84)) for y in np.arange(y0 + 1.5, Yf, 2.4)]; [panes((0, y, .10), (0, y, 3), (1.6, 2), 18, (1, .60, .45)) for y in np.arange(y0 + 2.5, Yf, 4.8)]


def chapel(M, S):
    """white and gold, afternoon sun through tall windows, an aisle of roses to an arch of them"""
    n = "chapel"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(8); lime = scanned("lime", "white_plaster_02", 2.6, (1.0, .955, .875), .3, 1.12, .4, (.40, .6), .10, .001); W = [(y - .75, y + .75, 1.1, 5.4, .75) for y in np.arange(y0 + 2.2, Yf - 1, 3.0)]; shell(n, M, lime, {"left": W, "right": W}); tiles(-w, w, y0, y1, .62, M.marble, scanned("rosy", "Marble001", 2.0, (.95, .70, .60), .6, 1.0, 1, (.07, .15), .05, .0004))
    sky_, nd, l, b = principled("heaven2", (.4, .6, .9), .8); tc = nd.new("ShaderNodeTexCoord"); rr = nd.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].color = (.20, .43, .78, 1); rr.color_ramp.elements[1].color = (1, .87, .78, 1); rr.color_ramp.elements[0].position = .30; rr.color_ramp.elements[1].position = .95; l.new(noise(nd, l, .42, 5, tc.outputs["Object"], 0, 1), rr.inputs[0]); l.new(rr.outputs[0], b.inputs["Base Color"]); A = vault(y0, Yf, w, h, 3.0, sky_); ribs(A, np.arange(y0 + .7, Yf, 3.0), M, 1.5)
    c = column(h - .50, .20, M)
    for s, f in ((-1, left(w)), (1, right(w))):
        cornice(f, y0, Yf, h, M, .85); skirting(f, y0, Yf, M, M.marble); [window(f, *z, M, .75, .34, 2, 5) if False else window(f, z[0], z[1], z[2], z[3], M, z[4], .34, 2, 5) for z in W]; [again(c, (s * (w - .30), y, 0)) for y in np.arange(y0 + .7, Yf, 3.0)]; [fix(S["crest"], f, (z[0] + z[1]) / 2, 5.72, .75, .03) for z in W]
    fw = far(Yf); cornice(fw, -w, w, h, M, .85); [panel(fw, *sorted((s * 1.75, s * 3.7)), .4, 5.1, M, .7, 1.0) for s in (-1, 1)]; [sconce(fw, s * 2.72, 2.5, M, S, 12) for s in (-1, 1)]; fix(S["rose"], fw, 0, h + 1.35, 1.6, .02); [taper("beam", [(1.0 * math.cos(a), Yf - .05, h + 1.35 + 1.0 * math.sin(a)), ((1.75 if i % 2 else 1.35) * math.cos(a), Yf - .04, h + 1.35 + (1.75 if i % 2 else 1.35) * math.sin(a))], [.05, .004], M.gold, 8) for i, a in enumerate(np.linspace(-.30, math.pi + .30, 27))]
    carpet(.78, y0 + .5, Yf - .5, principled("aisle", (.92, .89, .83), .85)[0], M); me = chair(M); rows = np.arange(y0 + 3.0, Yf - 4.6, 1.12); [again(me, (s * (1.32 + .56 * i), y, 0), (0, 0, q.normal(0, .02))) for s in (-1, 1) for i in range(4) for y in rows]
    flowers(M, q, [(s * .98, y + .05, .50, .24) for s in (-1, 1) for y in rows] + [(s * .98, y + .05, .20, .20) for s in (-1, 1) for y in rows])
    arch = [(1.72 * math.cos(a), 2.75 + 1.72 * math.sin(a)) for a in np.linspace(0, math.pi, 17)] + [(s * 1.72, z) for s in (-1, 1) for z in np.arange(.2, 2.7, .30)]; flowers(M, q, [(x + q.normal(0, .04), Yf - 1.6 + q.normal(0, .06), z, .33 + .06 * abs(q.normal())) for x, z in arch] + [(s * (1.95 + .3 * i), Yf - 1.75 - .2 * i, .22, .34 - .06 * i) for s in (-1, 1) for i in range(3)])
    pm = translucent("lp", (.98, .50, .58), (1.0, .78, .82), .5, .3, 9); feathers("pet", [((float(np.clip(q.normal(0, .5), -.95, .95)), q.uniform(y0 + .6, Yf - .6), .022), (*q.normal(0, 1, 2), 0), (0, 0, 1), .075, .034, .12) for _ in range(900)], pm, 5); feathers("fall", [((q.uniform(-1.8, 1.8), q.uniform(y0 + 4, Yf - 2), q.uniform(.6, 5.5)), tuple(q.normal(0, 1, 3)), tuple(q.normal(0, 1, 3)), .075, .034, .3) for _ in range(90)], pm, 5)
    C.sun("sun", 205, 37, 15, .5, (1, .84, .62)); [panes((-w - .5, (z[0] + z[1]) / 2, 3.4), (0, (z[0] + z[1]) / 2 + .6, 1.0), (1.4, 4), 120, (1, .94, .84)) for z in W]; [panes((w + .5, (z[0] + z[1]) / 2, 3.4), (0, (z[0] + z[1]) / 2 + .6, 1.0), (1.4, 4), 70, (.86, .93, 1)) for z in W]; panes((0, y0 + .4, 3.0), (0, Yf, 2.4), (3, 3), 260, (1, .88, .74)); panes((0, Yf - 4.5, 4.4), (0, Yf, 3.2), (4, .5), 230, (1, .86, .68)); [panes((0, y, 4.6), (s * w, y, 3.6), (2.5, 1), 70, (1, .88, .72)) for s in (-1, 1) for y in (y0 + 5, y0 + 11)]; [panes((s * 2.6, y, h - .3), (s * .4, y, h + 3), (.4, 3), 26, (1, .84, .62)) for s in (-1, 1) for y in np.arange(y0 + 2, Yf, 4)]


def orangery(M, S):
    """iron and glass, orange trees in white tubs, the low sun, and two towers of champagne"""
    n = "orangery"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(12); W = [(y - 1.02, y + 1.02, .35, 4.75, 1.02) for y in np.arange(y0 + 1.6, Yf - .8, 2.55)]; warm = scanned("sand", "Travertine009", 2.6, (1.0, .90, .72), .5, 1.12, .55, (.35, .6), .2, .002); shell(n, M, warm, {"left": W, "right": W}); tiles(-w, w, y0, y1, .60, scanned("cream", "Marble012", 2.4, (1, .93, .80), .4, 1.0, 1, (.10, .2), .05, .0004), scanned("green", "Marble016", 2, (.20, .42, .30), 1.0, 1.0, 1.1, (.07, .15), .05, .0004)); fw = far(Yf)
    for f in (left(w), right(w)): [window(f, z[0], z[1], z[2], z[3], M, z[4], .30, 2, 5) for z in W]; cornice(f, y0, Yf, h, M, .6)
    cornice(fw, -w, w, h, M, .6); [panel(fw, *sorted((s * 1.8, s * 3.7)), .4, 4.4, M, .8, 1.0, scanned("sage", "white_plaster_02", 2, (.40, .56, .44), .7, 1.0, .5, (.4, .6), .1, .001)) for s in (-1, 1)]; iron = principled("whiteiron", (.80, .86, .80), .35)[0]; A = [(w * math.cos(t), h + 2.0 * math.sin(t)) for t in np.linspace(0, math.pi, 33)]
    mesh("lunette", [tuple(fw(x, z, 0)) for x, z in A], [tuple(range(33))], warm, None, False); [tube("bow", [(x, y, z) for x, z in A], .045 if not i % 3 else .020, iron) for i, y in enumerate(np.arange(y0, Yf + .1, .85))]; [tube("bar", [(x, y0, z), (x, Yf, z)], .018, iron) for x, z in A[::4]]
    for y in np.arange(y0 + 1.7, Yf, 2.55): [taper("s", [V3((sx * (3.0 - p[0] * 1.2), y, h + .55 + p[2] * 1.2)) for p in spiral((0, 0), .34, .05, 0, 9)], np.linspace(.022, .010, 44), iron) for sx in (-1, 1)]; tube("tie", [(-w, y, h + .05), (w, y, h + .05)], .022, iron)
    fw_sun = [fix(S["rose"], fw, 0, h + .75, 1.1, .02)]; tr = [orange_tree(M, q, r_, st) for r_, st in ((.60, 1.0), (.52, .85))]
    for s in (-1, 1): [again(tr[i % 2], (s * (2.55 + .10 * (i % 2)), y, 0), (0, 0, q.uniform(0, 6)), 1.12) for i, y in enumerate(np.arange(y0 + 2.7, Yf - .6, 2.55))]
    # a round table either side of the way, and saucers stood on saucers
    cp = coupe(M); cl = scanned("linen", "rough_linen", .5, (1.0, .97, .90), .3, 1.15, .6, (.7, .9), .4, .001); G_ = .096
    for s in (-1, 1):
        X, Y = s * 1.42, y0 + 8.1; k = 120; V = [((.62 + (.0 if j == 0 else .035 * j + .030 * j * math.sin(i * 11 * 2 * math.pi / k + j * .3))) * math.cos(2 * math.pi * i / k), (.62 + (.0 if j == 0 else .035 * j + .030 * j * math.sin(i * 11 * 2 * math.pi / k + j * .3))) * math.sin(2 * math.pi * i / k), .86 - (j / 6) * .84 + (.0 if j else .0)) for j in range(7) for i in range(k)]; o = mesh("cloth", V, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(6) for i in range(k)] + [tuple(range(k))], cl, None, True, 40); o.location = (X, Y, 0)
        for L in range(7):
            m = 7 - L; row = G_ * math.sqrt(3) / 2; [again(cp, (X + (i - (m - 1 - j) / 2) * G_, Y + (j - (m - 1) / 3) * row, .865 + L * .1275), (0, 0, q.uniform(0, 6))) for j in range(m) for i in range(m - j)]
        flowers(M, q, [(X + .50 * math.cos(a), Y + .50 * math.sin(a), .92, .13) for a in np.linspace(0, 6.283, 13)[:-1]])
    for s in (-1, 1): prop("outdoor_table_chair_set_01", (s * 3.3, y0 + 12.4, 0), 40 * s, 1.0) if False else None
    feathers("pet", [((q.uniform(-1.6, 1.6), q.uniform(y0 + .6, Yf - .6), .006), (*q.normal(0, 1, 2), 0), (0, 0, 1), .06, .022, .12) for _ in range(260)], translucent("blossom", (1, .96, .88), (1, .90, .78), .5, .3, 9), 5)
    C.sun("sun", 196, 21, 17, .6, (1, .62, .28)); [panes((-w - .6, (z[0] + z[1]) / 2, 2.6), (0, (z[0] + z[1]) / 2, 1.2), (2, 4), 130, (1, .74, .42)) for z in W]; [panes((w + .6, (z[0] + z[1]) / 2, 2.6), (0, (z[0] + z[1]) / 2, 1.2), (2, 4), 60, (.80, .86, 1)) for z in W]; panes((0, y0 + 7, h + 2.6), (0, y0 + 7, 0), (6, 13), 420, (1, .86, .70)); panes((0, y0 + .3, 2.6), (0, Yf, 2), (3, 3), 90, (1, .84, .62)); mesh("grass", [(-90, y0 - 60, -.10), (90, y0 - 60, -.10), (90, y1 + 90, -.10), (-90, y1 + 90, -.10)], [(0, 1, 2, 3)], scanned("grass", "coast_sand_01", 2, (.16, .34, .07), .8, 1, 1.0, (.9, 1), 1.0, .03), None, False); box("ground", (2 * w + 1, y1 - y0, .02), (0, (y0 + y1) / 2, -.03), M.shade, .001)
    for s in (-1, 1): [again(tr[i % 2], (s * (x + q.normal(0, .5)), y + q.normal(0, .5), -.10 - .62 * k), (0, 0, q.uniform(0, 6)), k) for x, k, st in ((8.5, 1.5, 3.4), (14, 2.6, 5.0), (24, 4.5, 8)) for i, y in enumerate(np.arange(y0 - 4, y1 + 22, st))]; P = q.uniform(0, 1, (5200, 3)); leaves("hedge", [(s * (6.6 + .9 * a), y0 - 4 + 30 * b, 1.05 * c) for a, b, c in P], [tuple(v) for v in q.normal(0, 1, (5200, 3))], .16, M.citrus); box("hc", (.8, 30, .95), (s * 7.05, y0 + 11, .45), M.shade, .05)


def banquet(M, S):
    """one long table down the room at dusk; you pass over it, between the candles"""
    n = "banquet"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(16); teal = M.silk("teal", (.010, .115, .150), .75, k=1.1); W = [(y - .70, y + .70, .12, 4.7, .70) for y in np.arange(y0 + 2.4, Yf - 1, 3.6)]; shell(n, M, teal, {"left": W, "right": W}, ceil=M.white); ground(n, scanned("parquet", "diagonal_parquet", 2.0, (.46, .33, .24), .65, .9, 1.1, (.10, .22), .3, .001)); gs = M.silk("goldsilk", (.80, .45, .10), .8, k=1.0); fw = far(Yf)
    for f in (left(w), right(w)):
        cornice(f, y0, Yf, h, M, 1.0); skirting(f, y0, Yf, M)
        for z in W: window(f, z[0], z[1], z[2], z[3], M, z[4], .32, 2, 6); drape(f, z[0] - .52, z[0] + .42, .03, 5.2, gs, 1, .34, 7, .15, M); drape(f, z[1] - .42, z[1] + .52, .03, 5.2, gs, -1, .34, 7, .15, M); swag(f, z[0] - .5, z[1] + .5, 5.32, .62, gs, 2); block(f, z[0] - .62, z[1] + .62, 5.26, 5.44, 0, .26, M.gold, .03)
        for y in np.arange(y0 + 4.2, Yf - 1, 3.6): panel(f, y - .52, y + .52, 1.0, 5.0, M, .45, .9); sconce(f, y, 2.5, M, S, 12)
    cornice(fw, -w, w, h, M, 1.0); skirting(fw, -w, -DW - .3, M); skirting(fw, DW + .3, w, M); [(panel(fw, *sorted((s * 1.72, s * 3.45)), .5, 5.0, M, .75, 1.0, M.mirror), sconce(fw, s * 1.58, 2.5, M, S, 10)) for s in (-1, 1)]; c = above(h); [(sweep(c, rect(-w + 1.0, w - 1.0, a, b), [(o * 2, d * 2) for o, d in OGEE], M.white), sweep(c, rect(-w + 1.0, w - 1.0, a, b), [(o * 2, d * 2) for o, d in BEAD], M.gold), [fix(S["corner"], c, (sx * (w - 1.35)), a + .35 if sy else b - .35, .9, .01, 1, {(-1, 1): 0, (1, 1): math.pi / 2 * 3, (1, 0): math.pi, (-1, 0): math.pi / 2}[(sx, sy)]) for sx in (-1, 1) for sy in (0, 1)]) for a, b in ((y0 + .9, y0 + 8.6), (y0 + 9.4, Yf - .9))]
    T0, T1, Hx = y0 + 2.6, Yf - 4.4, .74; cl = scanned("linen", "rough_linen", .5, (1.0, .97, .90), .3, 1.15, .6, (.7, .9), .4, .001); box("top", (2 * Hx, T1 - T0, .03), (0, (T0 + T1) / 2, .765), cl, .012)
    for s in (-1, 1): N = 900; V = [(s * (Hx + .012 + .05 * j * (.6 + .4 * math.sin(i * .21)) + .018 * j * math.sin(i * .55)), T0 + (T1 - T0) * i / (N - 1), .775 - .70 * j / 5) for j in range(6) for i in range(N)]; mesh("fall", V, [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(5) for i in range(N - 1)], cl, None, True, 60)
    V = [(Hx * u, T0 - .012 - .05 * j, .775 - .70 * j / 5) for j in range(6) for u in np.linspace(-1, 1, 40)]; mesh("fall", V, [(j * 40 + i, j * 40 + i + 1, (j + 1) * 40 + i + 1, (j + 1) * 40 + i) for j in range(5) for i in range(39)], cl, None, True, 60)
    g = [lathe("charger", rounded([(0, 0), (.115, 0), (.165, .012), (.163, .016), (.115, .005), (0, .005)], .002), M.gold, 64), lathe("plate", rounded([(0, .006), (.08, .006), (.135, .022), (.133, .026), (.08, .012), (0, .012)], .002), M.satin, 64), box("nap", (.10, .20, .012), (0, 0, .022), M.silk("rosesilk", (.80, .16, .22), .3), .005)]; [g.append(box("fk", (.012, .19, .004), (x, 0, .004), M.gold, .001)) for x in (-.20, -.225, .20, .222)]; setting = joined(g); wine = kept(lathe("glass", rounded([(0, 0), (.034, 0), (.033, .003), (.005, .008), (.004, .09), (.012, .105), (.040, .14), (.043, .18), (.036, .225), (.0345, .225), (.041, .18), (.038, .142), (.010, .108), (0, .106)], .0008), M.crystal, 40)); sau = coupe(M, .15, .045); me = chair(M)
    for y in np.arange(T0 + .45, T1 - .2, .64):
        for s in (-1, 1): again(setting, (s * .50, y, .781), (0, 0, s * math.pi / 2)); again(wine, (s * .30, y + .17, .781)); again(sau, (s * .335, y - .15, .781)); again(me, (s * 1.02, y, 0), (0, 0, s * math.pi / 2 + q.normal(0, .03)))
    flowers(M, q, [(q.normal(0, .05), y, .82, .135 + .03 * q.random()) for y in np.arange(T0 + .3, T1 - .1, .24)]); cs = kept(joined_o([lathe("stick", rounded([(0, 0), (.05, 0), (.05, .008), (.015, .025), (.010, .06), (.018, .08), (.010, .10), (.010, .17), (.024, .185), (.024, .20), (0, .20)], .003), M.gold, 32)]))
    for i, y in enumerate(np.arange(T0 + .30, T1, .32)):
        for s in (-1, 1): hh = (0, .07, .13)[int(q.integers(3))]; x = s * (.215 + .02 * q.random()); again(cs, (x, y, .781), (0, 0, 0), (1, 1, 1 + hh * 3)); candle(x, y, .781 + .20 * (1 + hh * 3), .20, M, .010)
        if not i % 3: glow_at((0, y, 1.42), 16, (1, .74, .46), .08)
    ch = crystal(M); [(hang(ch, (0, y, 3.95), 1.15, M, 90), tube("chain", [(0, y, 6), (0, y, h)], .02, M.gold), fix(S["rose"], above(h), 0, y, 1.2, .01)) for y in (y0 + 5, y0 + 12.6)]
    [panes((s * (w + .5), (z[0] + z[1]) / 2, 2.8), (0, (z[0] + z[1]) / 2, 1.2), (1.4, 4), 34, (.62, .48, 1.0)) for z in W for s in (-1, 1)]; panes((0, Yf - 3.6, 5.6), (0, Yf, 2.4), (2.4, .4), 130, (1, .82, .60)); panes((0, y0 + .4, 3.4), (0, Yf, 1.6), (3, 2), 130, (1, .82, .62)); panes((0, y0 + 8, h - .2), (0, y0 + 8, 0), (4, 14), 260, (1, .88, .74)); [panes((0, y, 3.0), (s * w, y, 2.8), (3, 3), 60, (1, .80, .58)) for y in (y0 + 4, y0 + 9, y0 + 14) for s in (-1, 1)]


def ballroom(M, S):
    """mirrors facing windows, three rows of chandeliers, a floor like water"""
    n = "ballroom"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(20); W = [(y - .92, y + .92, .30, 5.7, .92) for y in np.arange(y0 + 2.0, Yf - 1, 2.95)]; iv = scanned("ivory", "white_plaster_02", 2.6, (1.0, .92, .78), .4, 1.10, .4, (.35, .5), .08, .001); shell(n, M, iv, {"left": W}); fl = scanned("parquet", "diagonal_parquet", 2.4, (.60, .50, .40), .55, .95, 1.1, (.035, .09), .10, .0005); ground(n, fl); fw = far(Yf); pil = scanned("rosso", "Marble001", 1.3, (.34, .035, .040), 1.0, .85, 1.2, (.08, .16), .05, .0004)
    A = vault(y0, Yf, w, h - 1.2 + 1.2, 1.9, M.night_ceiling()); ribs(A, np.arange(y0 + .52, Yf, 2.95), M, 1.6)
    for f, mir in ((left(w), 0), (right(w), 1)):
        cornice(f, y0, Yf, h, M, 1.15); skirting(f, y0, Yf, M, pil)
        for z in W:
            if mir: p = rect(z[0], z[1], z[2], z[3], z[4], 28); slab(f, p, .012, M.mirror); sweep(f, [(a, b) for a, b in rect(z[0] - .17, z[1] + .17, z[2] - .05, z[3] + .17, z[4] + .17, 28)], [(o * 1.8, d * 1.8) for o, d in OGEE], M.gold); [block(f, a - .012, a + .012, z[2], z[3] - .3, .012, .03, M.gold, .003) for a in ((2 * z[0] + z[1]) / 3, (z[0] + 2 * z[1]) / 3)]; [block(f, z[0], z[1], b - .012, b + .012, .012, .03, M.gold, .003) for b in np.arange(1.2, 5, .95)]
            else: window(f, z[0], z[1], z[2], z[3], M, z[4], .34, 2, 6)
            fix(S["crest"], f, (z[0] + z[1]) / 2, z[3] + .42, 1.0, .04)
        for y in np.arange(y0 + .52, Yf, 2.95): block(f, y - .27, y + .27, .25, h - .9, 0, .10, pil, .01); sweep(f, rect(y - .21, y + .21, .5, h - 1.6), [(o * .5, d * .5 + .10) for o, d in OGEE], M.gold); block(f, y - .33, y + .33, h - 1.45, h - .72, 0, .16, M.gold, .03); [fix(S["drop"], f, y, b, .8, .11) for b in (5.4, 3.0)]; fix(S["crest"], f, y, h - 1.15, .50, .17)
    cornice(fw, -w, w, h, M, 1.15); skirting(fw, -w, -DW - .3, M, pil); skirting(fw, DW + .3, w, M, pil)
    for s in (-1, 1): p = rect(*sorted((s * 1.95, s * 3.75)), .4, 5.6, .9, 28); slab(fw, p, .012, M.mirror); sweep(fw, p, [(-o * 1.8, d * 1.8) for o, d in OGEE], M.gold); fix(S["crest"], fw, s * 2.85, 6.0, 1.0, .04); block(fw, *sorted((s * 4.25, s * 4.8)), .25, h - .9, 0, .10, pil, .01)
    [block(fw, *sorted((s * 1.50, s * 1.74)), .25, h - .9, 0, .08, pil, .01) for s in (-1, 1)]; p = rect(-1.15, 1.15, 5.0, 7.3, .5); sweep(fw, p, [(o * 1.6, d * 1.6) for o, d in OGEE], M.gold); slab(fw, p, .01, M.silk("night", (.03, .08, .34), .6)); fix(S["rose"], fw, 0, 6.1, 1.35, .03)
    big = crystal(M); sm = crystal(M, ((.62, 0, 12), (.42, .36, 8))); [(hang(big, (0, y, 5.75), 1.45, M, 260), tube("chain", [(0, y, 7.9), (0, y, h + 1.9)], .025, M.gold)) for y in (y0 + 6.4, y0 + 11.2, y0 + 15.6)]; [(hang(sm, (s * 2.9, y, 4.7), 1.15, M, 46), tube("chain", [(s * 2.9, y, 6), (s * 2.9, y, h + 1.2)], .018, M.gold)) for s in (-1, 1) for y in (y0 + 3.4, y0 + 7.8, y0 + 12.6)]
    # gilded lights on the floor, between the windows
    st = kept(joined_o([lathe("tor", rounded([(0, 0), (.24, 0), (.24, .05), (.12, .14), (.06, .24), (.09, .40), (.05, .60), (.04, 1.05), (.08, 1.18), (.05, 1.30), (.16, 1.44), (.20, 1.52), (0, 1.52)], .008), M.gold, 48)] + [acanthus((0, .3), a, .34, M.gold) for a in (.9, 2.24)]))
    for s in (-1, 1):
        for y in np.arange(y0 + 3.47, Yf, 2.95):
            again(st, (s * (w - .62), y, 0)); [tube("arm", [(s * (w - .62), y, 1.50), (s * (w - .62) + .14 * math.cos(a), y + .14 * math.sin(a), 1.44), (s * (w - .62) + .24 * math.cos(a), y + .24 * math.sin(a), 1.58)], .010, M.gold) for a in np.linspace(0, 6.283, 7)[:-1]]; [candle(s * (w - .62) + .24 * math.cos(a), y + .24 * math.sin(a), 1.585, .20, M, .012) for a in np.linspace(0, 6.283, 7)[:-1]]; candle(s * (w - .62), y, 1.52, .32, M, .014); glow_at((s * (w - .62), y, 2.05), 12)
    [panes((-w - .5, (z[0] + z[1]) / 2, 3), (2, (z[0] + z[1]) / 2, .5), (1.8, 5), 50, (.22, .36, 1.0)) for z in W]; panes((0, y0 + .4, 3.4), (0, Yf, 2.4), (3, 3), 220, (1, .84, .64)); panes((0, Yf - 4, 4.6), (0, Yf, 2.4), (2.6, .5), 150, (1, .84, .64)); [panes((0, y, h - .3), (0, y, h + 3), (5, 3), 150, (1, .80, .58)) for y in (y0 + 5, y0 + 12)]


def library(M, S):
    """walnut to the ceiling, letters on the desk, a lamp, a fire"""
    n = "library"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(24); wd = M.walnut; shell(n, M, wd, ceil=wd); ground(n, scanned("parquet", "herringbone_parquet", 1.6, (.36, .25, .18), .7, .85, 1.1, (.12, .25), .3, .001)); fw = far(Yf); mw = type("m", (), dict(white=wd, gold=M.gold)); rug = M.silk("rug", (.15, .008, .014), 1.6); box("rug", (2.5, 7.2, .014), (0, y0 + 5.0, .007), rug, .004); [box("hem", (2.5 - .2 * k, 7.2 - .2 * k, .001 * k), (0, y0 + 5.0, .0145), (M.gold, principled("navy", (.012, .025, .08), .9)[0], rug)[k - 1], .0002) for k in (1, 2, 3)]
    def shelves(f, a0, a1, b0=.75, b1=4.75, step=.41):
        n_ = max(1, round((a1 - a0) / 1.15)); u = (a1 - a0) / n_; [(block(f, a0 + i * u - .035, a0 + i * u + .035, 0, b1 + .1, 0, .34, wd, .006), sweep(f, rect(a0 + i * u - .020, a0 + i * u + .020, b0, b1), [(0, .34), (0, .346), (.012, .346), (.012, .34)], M.gold)) for i in range(n_ + 1)]; [block(f, a0, a1, b - .016, b + .016, 0, .30, wd, .004) for b in np.arange(b0, b1 + .1, step)]; block(f, a0, a1, 0, b0 - .02, 0, .40, wd, .008); [panel(f, a0 + i * u + .08, a0 + (i + 1) * u - .08, .16, b0 - .12, mw, 0, .6) if False else sweep(lambda a, b, d: f(a, b, d + .40), rect(a0 + i * u + .09, a0 + (i + 1) * u - .09, .17, b0 - .12), BEAD, M.gold, True, .6) for i in range(n_)]
        [book_row(f, a0 + i * u + .045, a0 + (i + 1) * u - .045, b + .018, q, M, .345) for i in range(n_) for b in np.arange(b0, b1 - .1, step)]
    for f in (left(w), right(w)): shelves(f, y0 + .15, Yf - .1); cornice(f, y0, Yf, h, mw, 1.0)
    [shelves(fw, *sorted((s * 1.62, s * (w - .36)))) for s in (-1, 1)]; cornice(fw, -w, w, h, mw, 1.0); c = above(h); [(sweep(c, rect(x - .82, x + .82, y - .82, y + .82), [(o * 1.6, d * 1.6) for o, d in OGEE], wd), sweep(c, rect(x - .82, x + .82, y - .82, y + .82), [(o * 1.6, d * 1.6) for o, d in BEAD], M.gold), fix(S["rose"], c, x, y, .7, .01)) for x in (-1.75, 0, 1.75) for y in np.arange(y0 + 1.1, Yf - .5, 1.95)]
    # the ladder, the desk with its letters, a chair, a globe
    for a in (y0 + 5.1, y0 + 5.55): tube("lad", [(w - .95, a, 0), (w - .42, a, 4.1)], .022, M.gold)
    [tube("rung", [(w - .95 + .53 * t, y0 + 5.1, 4.1 * t), (w - .95 + .53 * t, y0 + 5.55, 4.1 * t)], .013, M.gold) for t in np.arange(.07, 1, .075)]; X, Y = -1.42, y0 + 6.3; box("desk", (.92, 1.75, .05), (X, Y, .775), wd, .012); box("hide", (.74, 1.5, .004), (X, Y, .802), M.lacquer("greenhide", (.012, .10, .05), .5), .001); [box("ped", (.74, .44, .70), (X, Y + s * .60, .38), wd, .01) for s in (-1, 1)]; [sweep(lambda a, b, d, s=s: V3((X + .37 + d, a, b)), rect(Y + s * .60 - .18, Y + s * .60 + .18, z, z + .18), BEAD, M.gold, True, .5) for s in (-1, 1) for z in (.08, .30, .52)]
    pp = scanned("paper", "Paper003", .5, (1.0, .93, .80), .7, 1.05, 1, (.7, .9), .3, .001); wax = M.lacquer("seal", (.42, .008, .015), .25); [(box("letter", (.21, .30, .0015), (X + q.normal(.05, .12), Y + q.uniform(-.55, .55), .806 + i * .0018), pp, .0004, (0, 0, q.uniform(-40, 40)))) for i in range(9)]; [lathe("seal", rounded([(0, 0), (.022, 0), (.021, .005), (.014, .004), (0, .004)], .001), wax, 24).__setattr__("location", (X + .14 + q.normal(0, .08), Y + q.uniform(-.5, .5), .823)) for _ in range(3)]
    prop("vintage_oil_lamp", (X - .22, Y + .55, .80), 0, 1.0); prop("mantel_clock_01", (X - .28, Y - .40, .80), 90, .55, "wdg") if False else None; prop("ArmChair_01", (1.55, y0 + 7.35, 0), 200, 1.02); prop("ArmChair_01", (X + .85, Y + 1.7, 0), 150, 1.0) if False else None; [prop("marble_bust_01", (s * (w - .55), Yf - .52, 2.0), -s * 20, .01) for s in ()]
    gl = _globe(M); o = ball((1.62, y0 + 9.0, 1.02), .30, gl, 64); o.rotation_euler = (.35, .2, .4); tube("mer", [(1.62 + .335 * math.cos(a), y0 + 9.0, 1.02 + .335 * math.sin(a)) for a in np.linspace(0, 6.283, 60)[:-1]], .010, M.gold, True); [tube("leg", [(1.62 + .30 * math.cos(a), y0 + 9.0 + .30 * math.sin(a), 0), (1.62 + .20 * math.cos(a), y0 + 9.0 + .20 * math.sin(a), .35), (1.62 + .36 * math.cos(a), y0 + 9.0 + .36 * math.sin(a), .92)], .018, wd) for a in (.5, 2.6, 4.7)]; tube("eq", [(1.62 + .37 * math.cos(a), y0 + 9.0 + .37 * math.sin(a), .95) for a in np.linspace(0, 6.283, 60)[:-1]], .022, wd, True)
    for x, y, z, k in ((X + .12, Y - .62, .80, .22), (X - .05, Y - .72, .80, .16), (X + .28, Y - .74, .80, .12)): lathe("st", rounded([(0, 0), (.045, 0), (.045, .008), (.012, .02), (.012, .06), (.022, .07), (0, .07)], .002), M.gold, 32).location = (x, y, z); candle(x, y, z + .07, k, M, .011)
    glow_at((X + .1, Y - .65, 1.22), 14, (1, .60, .28), .06); glow_at((X - .22, Y + .55, 1.12), 16, (1, .62, .30), .06); ch = crystal(M, ((.62, 0, 12), (.42, .36, 8))); hang(ch, (0, y0 + 5.0, 3.55), .95, M, 90); tube("chain", [(0, y0 + 5, 4.6), (0, y0 + 5, h)], .015, M.gold)
    [sconce(fw, s * 1.62, 2.3, M, S, 12) for s in (-1, 1)]; panes((0, y0 + .4, 3.0), (0, Yf, 1.6), (2.4, 2.4), 330, (1, .84, .64)); panes((0, y0 + 4.5, h - .3), (0, y0 + 4.5, 0), (2, 7), 330, (1, .84, .66)); [panes((0, y, 2.6), (s * w, y, 2.6), (.8, 2.4), 150, (1, .82, .60)) for y in (y0 + 3.2, y0 + 8.4) for s in (-1, 1)]; panes((0, Yf - 2.6, 4.6), (0, Yf, 2.2), (2, .4), 34, (1, .78, .52))


def suite(M, S):
    """the morning of it: her gown on its stand, the train across the carpet, his suit beside it, sun through long curtains"""
    n = "suite"; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(31); blush = M.silk("blush", (.72, .46, .40), 1.2, k=1.0); ivs = M.silk("ivorysilk", (.80, .72, .60), .9); W = [(y - .80, y + .80, .12, 4.4, .80) for y in (y0 + 2.6, y0 + 6.2, y0 + 9.8)]; shell(n, M, M.white, {"left": W, "right": W}, ceil=M.white); ground(n, scanned("parquet", "herringbone_parquet", 1.7, (.72, .58, .44), .55, 1.05, 1.0, (.14, .28), .3, .001)); fw = far(Yf); K = Cloths(M)
    for f in (left(w), right(w)):
        cornice(f, y0, Yf, h, M, .85); skirting(f, y0, Yf, M)
        for z in W: window(f, z[0], z[1], z[2], z[3], M, z[4], .32, 2, 6); drape(f, z[0] - .50, z[0] + .40, .03, 4.85, ivs, 1, .32, 7, .15, M); drape(f, z[1] - .40, z[1] + .50, .03, 4.85, ivs, -1, .32, 7, .15, M); swag(f, z[0] - .48, z[1] + .48, 4.95, .55, ivs, 2); block(f, z[0] - .58, z[1] + .58, 4.88, 5.04, 0, .24, M.gold, .03)
        for y in (y0 + 4.4, y0 + 8.0): panel(f, y - .62, y + .62, .95, 4.6, M, .5, .9, blush); fix(S["crest"], f, y, 4.72, .6, .02); sconce(f, y, 2.4, M, S, 6)
        for y in (y0 + .85, Yf - .75): panel(f, y - .45, y + .45, .95, 4.6, M, .4, .8, blush)
    cornice(fw, -w, w, h, M, .85); [(panel(fw, *sorted((s * 1.72, s * 3.5)), .45, 4.6, M, .7, 1.0, blush), skirting(fw, *sorted((s * (DW + .3), s * w)), M)) for s in (-1, 1)]
    m, nd, l, b = principled("morning", (.4, .6, .9), .8); tc = nd.new("ShaderNodeTexCoord"); rr = nd.new("ShaderNodeValToRGB"); e = rr.color_ramp.elements; e[0].color, e[1].color = (.36, .60, .86, 1), (1, .86, .78, 1); e[0].position, e[1].position = .25, .85; l.new(noise(nd, l, .5, 6, tc.outputs["Object"], 0, 1), rr.inputs[0]); l.new(rr.outputs[0], b.inputs["Base Color"]); b.inputs["Emission Strength"].default_value = .25; l.new(rr.outputs[0], b.inputs["Emission Color"])
    c = above(h); ring = [(2.6 * math.cos(a), y0 + 6.2 + 4.6 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 80)[:-1]]; [sweep(c, ring, [(o * 2, d * 2) for o, d in k], m) for k, m in ((OGEE, M.white), (BEAD, M.gold))]; slab(c, ring, .006, m); carpet(1.55, y0 + 1.0, Yf - .8, scanned("cream", "velour_velvet", .9, (.62, .50, .48), .35, 1.15, .9, (.85, .95), .6, .003), M)
    gown(M, K, CLOTH, (-.98, y0 + 7.3, .012), 158, "train", form=True); suit(M, K, (1.12, y0 + 7.4, .012), -14, form=True)
    # her table with its glass; his chair, shoes, and the rings
    f = left(w); prop("ClassicConsole_01", (-w + .34, y0 + 4.4, 0), 90, 1.0); prop("ornate_mirror_01", (-w + .10, y0 + 4.4, .98), 90, 1.9) if False else None; p = rect(y0 + 3.98, y0 + 4.82, 1.12, 2.45, .42, 28); slab(f, p, .05, M.mirror); sweep(f, p, [(-o * 1.5, d * 1.5 + .02) for o, d in OGEE], M.gold); fix(S["crest"], f, y0 + 4.4, 2.56, .55, .08)
    amber = [glass("scent%d" % i, t, 1.45, 0) for i, t in enumerate(((1, .80, .52), (1, .72, .76), (.86, .92, 1)))]
    for i, (x, y, k) in enumerate(((.42, 4.02, 1), (.30, 4.16, .8), (.46, 4.28, 1.2), (.36, 4.62, .9))): lathe("scent", rounded([(0, 0), (.030, 0), (.034, .02), (.034, .06), (.012, .075), (.012, .085), (0, .085)], .004), amber[i % 3], 32).location = (-w + x, y0 + y, .955); ball((-w + x, y0 + y, .955 + .100), .016, M.gold, 20)
    prop("ArmChair_01", (2.75, y0 + 5.3, 0), -68, 1.02); [prop("ClassicConsole_01", (w - .34, y0 + 8.0, 0), -90, 1.0)]
    flowers(M, q, [(-w + .36, y0 + 4.84, 1.22, .20), (w - .36, y0 + 8.0, 1.36, .30), (-2.9, y0 + 10.9, 1.45, .46), (2.9, y0 + 10.9, 1.45, .46)]); [lathe("vs", rounded([(0, 0), (.09, 0), (.06, .04), (.13, .15), (.10, .26), (.13, .30), (0, .28)], .006), M.gold, 48).__setattr__("location", p) for p in ((w - .36, y0 + 8.0, .95), (-w + .36, y0 + 4.84, .85))]; [(lathe("ped", rounded([(0, 0), (.24, 0), (.24, .09), (.17, .15), (.16, .94), (.23, 1.0), (.23, 1.06), (0, 1.06)], .012), M.marble, 64).__setattr__("location", (s * 2.9, y0 + 10.9, 0))) for s in (-1, 1)]
    ch = crystal(M, ((.62, 0, 12), (.42, .36, 8))); hang(ch, (0, y0 + 6.2, 4.15), 1.05, M, 40); tube("chain", [(0, y0 + 6.2, 5.0), (0, y0 + 6.2, h)], .015, M.gold); fix(S["rose"], c, 0, y0 + 6.2, .9, .01)
    C.sun("sun", 200, 33, 5.5, .6, (1, .85, .66)); [panes((s * (w + .5), (z[0] + z[1]) / 2, 2.6), (0, (z[0] + z[1]) / 2, 1.0), (1.5, 3.8), 80, (1, .93, .84) if s < 0 else (.90, .95, 1)) for z in W for s in (-1, 1)]; panes((0, y0 + .4, 3.2), (0, Yf, 1.6), (3, 2.6), 60, (1, .92, .82)); panes((0, Yf - 3.4, 4.6), (0, Yf, 2.5), (5, .5), 170, (1, .92, .82)); [panes((s * 1.2, y, 2.6), (s * w, y, 2.6), (1, 2.4), 26, (1, .90, .80)) for s in (-1, 1) for y in (y0 + 4.4, y0 + 8.0)]; panes((0, y0 + 5.4, h - .3), (0, y0 + 6.5, 0), (3.5, 8), 40, (1, .94, .86)); [panes((s * 2.4, y0 + 6, h - 1.0), (s * .6, y0 + 6, h + 2), (.6, 9), 60, (1, .86, .66)) for s in (-1, 1)]


def garden(M, S):
    """turned round to look back: every window lit, six fountains up, the sky full"""
    q = np.random.default_rng(28); _P["S"] = S; Y = 46; facade(Y, M, glow("lamplit", (1, .50, .14), 3.2)); lw = scanned("lawn", "coast_sand_01", 2, (.035, .13, .04), .9, 1, 1.0, (.9, 1), 1.0, .03); gv = scanned("gravel", "gravel_floor_02", 2.5, (.85, .74, .62), .4, 1, 1.0, (.9, 1), .8, .01); mesh("ground", [(-200, -12, 0), (200, -12, 0), (200, 400, 0), (-200, 400, 0)], [(0, 1, 2, 3)], gv, None, False); hw = 4.2; py0, py1 = 1.0, 33
    water("lake", (.003, .020, .06), .025, 2.0, 1, .16, .025, -40, -300, -301, 1); mesh("w", [(-hw, py0, .16), (hw, py0, .16), (hw, py1, .16), (-hw, py1, .16)], [(0, 1, 2, 3)], bpy.data.materials["lake"], None, False)
    for s in (-1, 1): box("rim", (.6, py1 - py0 + 1.2, .50), (s * (hw + .3), (py0 + py1) / 2, .20), M.marble, .08); box("lawn", (9, 33, .10), (s * 10.2, 17.5, .03), lw, .05); [lathe("urn", rounded([(0, 0), (.28, 0), (.28, .5), (.16, .56), (.10, .70), (.36, .98), (.40, 1.14), (0, 1.1)], .02), M.marble, 48).__setattr__("location", (s * (hw + .3), y, .45)) for y in np.arange(6, 33, 6.5)]
    box("rim", (2 * hw + 1.2, .6, .50), (0, py0 - .3, .20), M.marble, .08); flowers(M, q, [(s * (hw + .3), y, 1.72, .42) for s in (-1, 1) for y in np.arange(6, 33, 6.5)] + [(s * (hw + 1.15), y, .25, .34) for s in (-1, 1) for y in np.arange(2, 24, .75)])
    P, D = [], []
    for s in (-1, 1):
        for y in np.arange(6, 34, 4.5):
            for _ in range(2600): t = q.uniform(0, 1); r_ = 1.0 * (1 - t) + .05; a = q.uniform(0, 6.283); P.append((s * 8.2 + r_ * math.cos(a), y + r_ * math.sin(a), .4 + 4.0 * t)); D.append((math.cos(a), math.sin(a), .5))
            lathe("core", [(.85, .3), (.05, 4.2)], M.shade, 16).location = (s * 8.2, y, 0); glow_at((s * 6.9, y - .7, .4), 45, (1, .62, .32), .1)
        for _ in range(46): o = ball((s * q.uniform(32, 66), q.uniform(48, 90), q.uniform(5, 9)), q.uniform(5, 8), lw, 24); o.scale.z = 1.25
    leaves("green", P, D, .16, leaf_mat("yew", (.02, .10, .03), (.10, .26, .06)))
    X = []; b = basin(M); drop = principled("spray", (.94, .97, 1), .2)[0]; bs = drop.node_tree.nodes["Principled BSDF"]; bs.inputs["Emission Color"].default_value = (1, .86, .66, 1); bs.inputs["Emission Strength"].default_value = .55
    for i, (x, y, k) in enumerate(((-2.75, 6.6, 1), (2.75, 6.6, 1), (-2.7, 13.5, 1.2), (2.7, 13.5, 1.2), (-2.35, 23, 1.45), (2.35, 23, 1.45))):
        again(b, (x, y, .10), (0, 0, 0), k); plume(x, y, .10 + .9 * k, 2.6 * k, 1500, q, X, k); [jet(x, y, .10 + .92 * k, .82 * k * math.cos(a), .82 * k * math.sin(a), .75 * k, 90, q, X, k * .8, .05) for a in np.linspace(0, 6.283, 13)[:-1]]; glow_at((x, y - .25, .10 + 1.10 * k), 60 * k, (1, .74, .42), .06); glow_at((x, y - 1.35 * k, .32), 22, (.40, .62, 1), .10)
    for x, h_ in ((0, 11), (-1.6, 7), (1.6, 7)): plume(x, 29.5, .2, h_, 2600, q, X, 2.4 if not x else 1.8); glow_at((x, 28.2, .8), 170, (1, .78, .50), .3)
    drops(X, drop)
    # lamps along the foot of the castle, washing it gold
    [area("wash", (x, Y - 9.5, .4), (x * .96, Y - 1, 9), (3.2, .4), 420, (1, .58, .24)) for x in np.arange(-25, 26, 6.25)]; [area("roof", (x, Y - 13, 10), (x, Y + 2, 17), (4, 1), 900, (.34, .46, 1.0)) for x in (-18, 0, 18)]
    for cx, z, r_, colr, n_, sd in ((-3, 74, 21, (1, .60, .20), 230, 1), (-25, 56, 14, (1, .14, .32), 150, 2), (25, 58, 15, (.32, .54, 1), 150, 3), (-20, 90, 12, (1, .80, .52), 130, 4), (22, 88, 13, (1, .22, .62), 130, 5), (4, 48, 10, (1, .86, .60), 120, 6)): burst((cx, Y + 56, z), r_, colr, n_, sd)
    # roses at your feet, and small lamps among them
    flowers(M, q, [(x + q.normal(0, .05), .62 + q.normal(0, .06), .56, .30 + .05 * abs(q.normal())) for x in np.arange(-4.4, 4.5, .46)]); [glow_at((x, .05, 1.25), 12, (1, .80, .56), .12) for x in np.arange(-3.6, 3.7, 1.8)]


def joined_o(L): me = joined(L); return again(me, (0, 0, 0))
def _globe(M): m, n, l, b = principled("globe", (.05, .16, .22), .3); tc = n.new("ShaderNodeTexCoord"); r = n.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; r.color_ramp.elements[0].color = (.03, .13, .20, 1); r.color_ramp.elements[1].color = (.48, .30, .12, 1); r.color_ramp.elements[1].position = .52; l.new(noise(n, l, 1.4, 9, tc.outputs["Normal"], 0, 1), r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value = .8; return m


CLOTH = os.path.join(OUT, "cloth"); os.makedirs(CLOTH, exist_ok=True)
SKY_ = {"hall": (NOON, 1.3), "gallery": (NOON, 1.3), "chapel": (LATE, 1.2), "orangery": (AMBER, 1.0), "banquet": (DUSK, .55), "ballroom": (NIGHT, .9), "library": (NIGHT, .8), "suite": (NOON, 1.3), "garden": (NIGHT, 1.0)}
FACE = {"hall": (.012, .050, .24), "gallery": (.24, .006, .016), "chapel": (.80, .74, .64), "orangery": (.030, .15, .085), "banquet": (.006, .055, .080), "ballroom": (.018, .030, .15), "library": (.010, .070, .038), "suite": (.62, .27, .25)}
BUILD = {f.__name__: f for f in (hall, gallery, chapel, orangery, banquet, ballroom, library, suite, garden)}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); kind, room, shape = WHAT.split("-"); wide = shape == "wide"; size = (1216, 684) if wide else (684, 1216); reset(*((size[0] // 2, size[1] // 2, 40) if TEST else (*size, 96))); sc = bpy.context.scene; c_ = sc.cycles; c_.max_bounces = 7; c_.diffuse_bounces = 4; c_.glossy_bounces = 4; c_.transmission_bounces = 5; c_.transparent_max_bounces = 12; c_.adaptive_threshold = .05; c_.use_light_tree = True; c_.sample_clamp_indirect = 6; c_.caustics_reflective = c_.caustics_refractive = False
    grade(*SKY_[room]); M = Mats(); c_.transmission_bounces = c_.max_bounces = 16 if room == "orangery" else 7; S = scrolls(M); BUILD[room](M, S); PAIR = "pair" in ARGS
    if PAIR: K = Cloths(M); pair(M, K, CLOTH, *{"chapel": ((0, 44.3, .012), 180, "altar"), "ballroom": ((0, 87.2, 0), 25, "dance"), "garden": ((0, -.75, 0), 180, "altar")}[room])
    if PAIR and room == "garden": panes((-3.2, -5.6, 3.4), (.2, -.6, 1.0), (1.2, 1.2), 150, (1, .80, .60)); panes((3.4, -4.2, 2.6), (.2, -.8, .9), (1, 1.4), 70, (.62, .72, 1)); [glow_at((x, .15, .9), 30, (1, .72, .44), .1) for x in (-1.3, 1.5)]
    if room == "garden": cam = camera((0, -3.7 - 2.6 * PAIR, 2.05 - .25 * PAIR), (0, 40, 9.4 if not wide else 7.0), 25 if not wide else 21)
    else:
        y0, y1, w, h = ROOMS[room]; D = doors(y1 - .3, M, M.lacquer("face", FACE[room]), S, M.walnut if room == "library" else None); swing(D, 0); box("beyond", (4, .1, 5), (0, y1 + .2, 2.4), M.shade, .01)
        y = y0 + (NUMS[0] / 10 if NUMS else 1.0); cam = camera((0, y, 1.72), (0, y + 10, 1.72 + (1.55 if not wide else .9)), 20 if wide else 25); 
    cam.data.clip_end = 9000; shown(); f = os.path.join(OUT, WHAT + ("-%d" % NUMS[0] if NUMS else "") + ("-pair" if PAIR else "") + ("-test" if TEST else "")); render_still(f + ".png"); I.AFTER.clear(); rich(1.12, 1.10); im = Image.open(f + ".png")
    for g in I.AFTER + ([bloom()] if room in ("garden", "ballroom", "banquet", "library") else []): im = g(im)
    im.convert("RGB").save(f + ".jpg", quality=93)
