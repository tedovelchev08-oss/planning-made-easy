"""Château: a walk through a French castle on the one straight line of its doors, from the gates at noon to fireworks at night.
  blender -b --python-use-system-env -P chateau.py -- <what> <out dir> [test] [frame] [from-to]
  look-<room>-<tall|wide>   one still from a few steps inside, to judge the room by
The rooms stand one behind the other along +y; the camera only ever walks that line. A room is built with the one after it, seen through its doors."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau_parts import *
from chateau_parts import I, _P
from chateau_attire import *
from chateau_gowns import Silks, bridal, wedded
from chateau_rich import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT, OUT = ARGS[:2]; TEST = "test" in ARGS; NUMS = [int(a) for a in ARGS[2:] if a.isdigit()]
LATE = [(0, (1.0, .90, .72)), (.15, (.62, .80, .98)), (.4, (.22, .50, .92)), (.8, (.07, .22, .62))]
AMBER = [(0, (1.0, .48, .08)), (.20, (1.0, .54, .16)), (.42, (1.0, .56, .30)), (.66, (.86, .52, .56)), (.92, (.34, .42, .80))]
DUSK = [(0, (1.0, .42, .26)), (.12, (.86, .30, .42)), (.35, (.26, .16, .52)), (.8, (.04, .06, .28))]
NIGHT = [(0, (.10, .12, .34)), (.15, (.05, .07, .26)), (.4, (.018, .030, .15)), (.8, (.006, .010, .06))]
NOON = [(0, (.80, .92, 1.0)), (.15, (.42, .72, 1.0)), (.4, (.14, .42, .92)), (.8, (.04, .18, .66))]
#        from, to, half its width, height
ROOMS = {"hall": (0, 15, 5.6, 9.6), "gallery": (15, 30, 2.7, 4.5), "suite": (30, 42.5, 3.9, 5.5), "chapel": (42.5, 59.5, 4.3, 6.2), "orangery": (59.5, 74.5, 4.3, 5.2), "banquet": (74.5, 92.5, 3.9, 6.2), "ballroom": (92.5, 110.5, 5.0, 8.4)}; ORDER = list(ROOMS)


def shell(n, M, wall, holes={}, door=True, ceil=None):
    """four walls with their holes, and the ceiling"""
    y0, y1, w, h = ROOMS[n]; d = (-DW, DW, 0, DH, 0); opened(left(w), y0, y1, h, holes.get("left", []), wall); opened(right(w), y0, y1, h, holes.get("right", []), wall); fw = far(y1 - .3); up = holes.get("far", []); m_ = min([b[2] for b in up], default=h) - .3 if up else h; opened(fw, -w, w, m_, [d], wall)
    if up: opened(lambda a, b, d_: fw(a, b + m_, d_), -w, w, h - m_, [(a0, a1, b0 - m_, b1 - m_, ar) for a0, a1, b0, b1, ar in up], wall)
    opened(back(y0), -w, w, h, [d], wall)
    if ceil: mesh("ceiling", [(-w, y0, h), (w, y0, h), (w, y1, h), (-w, y1, h)], [(0, 1, 2, 3)], ceil, None, False)


def hall(M, S):
    """marble, a stair up either side, the sun coming in high over the far doors"""
    n = "hall"; R = _P["R"]; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; up = [(-3.9, -2.3, 5.9, 8.6, .8), (-.95, .95, 5.9, 9.0, .95), (2.3, 3.9, 5.9, 8.6, .8)]; st = scanned("stone", "white_plaster_02", 2.6, (.215, .385, .62), .5, 1.0, .5, (.38, .55), .10, .001); pale = scanned("pale", "white_plaster_02", 2.6, (.42, .59, .78), .5, 1.0, .5, (.38, .55), .10, .001); side = [(y - .8, y + .8, 5.2, 8.4, .8) for y in (3.2, 7.0, 10.8)]
    shell(n, M, st, {"far": up, "left": side}, ceil=M.ceil); tiles(-w, w, y0, y1, .92, M.marble, M.black); fw = far(Yf)
    for a0, a1, b0, b1, ar in up: window(fw, a0, a1, b0, b1, M, ar, .3, 2, 3)
    for a0, a1, b0, b1, ar in side: window(left(w), a0, a1, b0, b1, M, ar, .3, 2, 3)
    for s in (-1, 1): panel(fw, *sorted((s * 1.62, s * 1.92)), .55, 4.1, M, 0, .7, pale); panel(fw, *sorted((s * 2.25, s * 2.78)), .55, 4.1, M, 0, .8, pale); R.arabesque(fw, s * 2.515, .75, 3.9)
    # the gallery over the doors, and the flights that lead to it
    Zb = 4.85; Yb = y1 - 2.3; rail = 1.02; bal = baluster(.80, M.marble); box("floor", (2 * w, Yf - Yb, .26), (0, (Yf + Yb) / 2, Zb - .13), M.marble, .02); sweep(far(Yb), [(w, Zb), (-w, Zb)], [(o * .7, d * .55) for o, d in CORNICE], M.white, False); sweep(far(Yb), [(w, Zb - .165), (-w, Zb - .165)], [(-.014, .15), (-.014, .17), (0, .18), (.014, .17), (.014, .15)], M.gold, False)
    run = w - 3.55; N = 26; Y0s = 4.4; Y1s = Yb; rise, tread = Zb / N, (Y1s - Y0s) / N; q = np.random.default_rng(2)
    for s in (-1, 1):
        for i in range(N): y = Y0s + i * tread; box("step", (run, tread + .04, rise * (i + 1)), (s * (w - run / 2), y + tread / 2, rise * (i + 1) / 2), M.marble, .012)
        R.climb(s * (w - run / 2 - .02), run * .31, [(Y0s - .5, .012)] + [p for i in range(N) for p in ((Y0s + i * tread - .032, rise * i + .012), (Y0s + i * tread - .032, rise * (i + 1) + .012))] + [(Yb + 1.2, Zb + .012)], "midnight")
        x = s * (3.55 + .10); L = lambda i, z, o=0: (x - s * o, Y0s + (i + .5) * tread, rise * (i + 1) + z); [again(bal, L(i, 0)) for i in range(N)]; tube("rail", [L(-.8, .84)] + [L(i, .84) for i in range(N)] + [(x, Yb + .1, Zb + .86)], .055, M.gold); newel = lathe("newel", rounded([(0, 0), (.17, 0), (.17, .10), (.12, .14), (.12, .92), (.17, .98), (.17, 1.06), (0, 1.06)], .012), M.marble, 48); newel.location = (x, Y0s - .25, 0); ball((x, Y0s - .25, 1.20), .15, M.gold, 40)
        for i in range(0, 25, 5): garland(M, q, L(i, .76, .12), L(i + 5, .76, .12), .20)
        candelabrum(M, (s * 3.15, Y0s - .55, 0), 1.0, 6, 14)
        wallp = (lambda a, b, d, s=s: V3((s * (3.55 - d), a, b))); [sweep(wallp, [(Y0s, .02), (Y1s, .02), (Y1s, Zb - .45), (Y0s + 1.1, .22)], p, m, True, 1.0) for p, m in ((OGEE, M.white), (BEAD, M.gold))]; [R.arabesque(wallp, Y1s - o, .32, t) for o, t in ((.95, 3.75), (2.35, 2.95), (3.65, 2.20), (4.75, 1.55), (5.65, 1.05))]
        # columns carry the gallery, and stand again above it
        c = column(Zb - .42, .21, M); [again(c, (s * a, Yb + .30, 0)) for a in (2.05, 2.95)]; c2 = column(h - Zb - .62, .19, M); [again(c2, (s * a, Yb + .34, Zb)) for a in (1.55, 4.6)]
        r = right(w) if s > 0 else left(w)
        for y in (1.3, 5.1, 8.9): c3 = _col3 if (_col3 := globals().get("_c3")) else globals().setdefault("_c3", column(h - .62, .26, M)); again(c3, (s * (w - .02), y, 0))
        for a0, a1 in ((1.75, 4.65), (5.55, 8.45), (9.35, 12.3)): (panel(r, a0, a1, 5.0, 8.55, M, 0, 1, pale), [R.arabesque(r, (a0 + a1) / 2 + o, 5.2, 8.35) for o in (-.9, 0, .9)]) if s > 0 else None
        cornice(r, y0, Yf, h, M, 1.0); skirting(r, y0, 4.2, M, M.marble)
        R.arabesque(fw, s * 4.95, 5.3, 8.7); R.border(r, y0, Yf, h - 1.02, h - .62)
    [again(bal, (x, Yb - .02, Zb)) for x in np.arange(-3.4, 3.41, .24)]; box("rail", (7.1, .19, .09), (0, Yb - .02, Zb + .85), M.marble, .02); tube("rail", [(-3.55, Yb - .02, Zb + .915), (3.55, Yb - .02, Zb + .915)], .028, M.gold); cornice(fw, -w, w, h, M, 1.0); [garland(M, q, (x, Yb - .16, Zb + .76), (x + 1.16, Yb - .16, Zb + .76), .30) for x in np.arange(-3.48, 2.4, 1.16)]
    # the ceiling: a painted sky in a gilded ring
    c = above(h); ring = [(2.9 * math.cos(a), 6.4 + 4.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)[:-1]]; sweep(c, ring, [(o * 3, d * 3) for o, d in OGEE], M.white); sweep(c, ring, [(o * 3, d * 3) for o, d in BEAD], M.gold); m = R.heaven("heaven", 1.0, span=8.6, at=(0, 6.4)); slab(c, ring, .006, m)
    ch = crystal(M); hang(ch, (0, 7.6, 6.2), 1.35, M, 260); tube("chain", [(0, 7.6, 8.7), (0, 7.6, h)], .03, M.gold); fix(S["rose"], c, 0, 7.6, 1.8, .03); [fix(S["corner"], c, sx * 4.7, (1.0 if sy else 13.6), 1.5, .02, 1, {(-1, 1): 0, (1, 1): -math.pi / 2, (1, 0): math.pi, (-1, 0): math.pi / 2}[(sx, sy)]) for sx in (-1, 1) for sy in (0, 1)]; [R.border(c, sx * 4.15 - .3, sx * 4.15 + .3, 3, 10) if False else R.gild(lambda a, b, d, sx=sx: V3((sx * (3.75 + b), a, h - d)), 2.4, 10.8, 0, .7, R.frieze, .01, 3) for sx in (-1, 1)]
    # flowers either side of the doors, on their marble
    flowers(M, q, [(s * 1.62, 11.7, 1.46, .50) for s in (-1, 1)]); R.rug(.86, y0 + .5, Yf - .9, "midnight"); trolley(R, (-1.86, 8.5, 0), 22, q); keyboard(R, (1.92, 8.6, 0), -22)
    for s in (-1, 1): lathe("ped", rounded([(0, 0), (.30, 0), (.30, .10), (.22, .16), (.20, .84), (.28, .92), (.28, 1.0), (0, 1.0)], .015), M.marble, 64).location = (s * 1.62, 11.7, 0); lathe("urn", rounded([(0, 0), (.12, 0), (.05, .08), (.06, .12), (.22, .26), (.24, .40), (.18, .44), (.22, .48), (0, .46)], .01), M.gold, 64).location = (s * 1.62, 11.7, 1.0)
    # light: the sun high over the gallery, the sky at every window
    C.sun("sun", 81, 40, 26.0, .35, (1, .86, .64)); [panes((a0 / 2 + a1 / 2, y1 + .6, 7.4), (0, 4, 0), (1.6, 2.8), 200, (.92, .95, 1)) for a0, a1, *_ in up]; [panes((-w - .5, a0 / 2 + a1 / 2, 6.8), (2, a0 / 2 + a1 / 2, 1), (1.5, 3), 260, (.80, .90, 1)) for a0, a1, *_ in side]; panes((0, -.2, 3.2), (0, 9, 2.6), (3, 4), 300, (1, .95, .88)); panes((0, Yb + .15, Zb - .5), (0, Yf, 1.7), (4.2, .25), 150, (1, .80, .56)); [panes((s * 3.2, Yb - 1.6, .5), (0, Yf, 2.4), (.5, .5), 60, (1, .84, .62)) for s in (-1, 1)]; [panes((s * 4.4, y, 7.4), (s * 1.2, y, h), (1, 5), 210, (1, .88, .70)) for s in (-1, 1) for y in (4, 9)]; panes((-3.0, 2.2, 3.4), (.4, 7.0, .8), (1.2, 1.2), 90, (1, .92, .82)); panes((0, 5.0, 4.0), (2.4, 6.8, 1.3), (.8, .8), 45, (1, .84, .64))


def ground(n, m, z=0): y0, y1, w, h = ROOMS[n]; mesh("floor", [(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)], [(0, 1, 2, 3)], m, None, False)


def gallery(M, S):
    """crimson silk under a gilded vault, and our own pictures as paintings"""
    n = "gallery"; R = _P["R"]; q = np.random.default_rng(4); y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; red = M.silk("crimson", (.30, .004, .014), 1.05, k=1.0); shell(n, M, red); ground(n, scanned("parquet", "herringbone_parquet", 1.8, (.58, .44, .32), .65, .95, 1.1, (.10, .22), .3, .001)); R.rug(.98, y0 + .6, Yf - .7, "crimson")
    A = vault(y0, Yf, w, h, 1.45, R.heaven("heaven", 1.0, span=7.5, at=(0, y0 + 6)), end=red); ribs(A, np.arange(y0 + .3, Yf, 2.4), M)
    for f in (left(w), right(w)):
        cornice(f, y0, Yf, h, M, .75); skirting(f, y0, Yf, M); sweep(f, [(y0, .95), (Yf, .95)], OGEE, M.white, False, 1.1); sweep(f, [(y0, .95), (Yf, .95)], BEAD, M.gold, False, 1.1); block(f, y0, Yf, .24, .95, 0, .012, M.white, .004); [(panel(f, y + .12, y + 2.28, .34, .84, M, 0, .55), R.border(f, y + .25, y + 2.15, .42, .76, .016)) for y in np.arange(y0 + .3, Yf - 1, 2.4)]; R.border(f, y0, Yf, h - .84, h - .46); [garland(M, q, f(y, h - .52, .34), f(y + 2.4, h - .52, .34), .30) for y in np.arange(y0 + .3, Yf - 1.5, 2.4)]
    cornice(far(Yf), -w, w, h, M, .75); skirting(far(Yf), -w, -DW - .3, M); skirting(far(Yf), DW + .3, w, M)
    D_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../public/designs"); pics = [(os.path.join(D_, a, "assets", b + ".webp"), (0, 0, 1, 1)) for a, b in (("paradise", "end-tall"), ("aegean", "first-tall"), ("rosewater", "tall-35"), ("passage", "start-tall"), ("amalfi", "lunch-tall"), ("passage", "tall-71"), ("aegean", "home-tall"), ("paradise", "near-tall"))]; k = 0
    for i, y in enumerate(np.arange(y0 + 1.5, Yf - .8, 2.4)):
        for f in (left(w), right(w)): painting(f, y, 2.55, 1.30, 1.62, pics[k % len(pics)][0], M, S, pics[k % len(pics)][1]); k += 1
        if i: [(sconce(f, y - 1.2, 2.55, M, S, 13), R.arabesque(f, y - 1.2, 1.05, 2.35)) for f in (left(w), right(w))]
    for s in (-1, 1):
        lathe("plinth", rounded([(0, 0), (.24, 0), (.24, .10), (.17, .16), (.16, 1.0), (.23, 1.08), (.23, 1.16), (0, 1.16)], .012), M.marble, 64).location = (s * 1.98, Yf - .62, 0); prop("marble_bust_01", (s * 1.98, Yf - .62, 1.16), -s * 18, 1.45)
        [prop("ClassicConsole_01", (s * (w - .30), y0 + 1.5 + 2.4 * i, 0), -s * 90, .92) for i in (1, 3)]
    flowers(M, q, [(s * (w - .34), y0 + 1.5 + 2.4 * i, 1.20, .30) for s in (-1, 1) for i in (1, 3)]); [lathe("vs", rounded([(0, 0), (.09, 0), (.06, .04), (.13, .15), (.10, .26), (.13, .30), (0, .28)], .006), M.gold, 48).__setattr__("location", (s * (w - .34), y0 + 1.5 + 2.4 * i, .875)) for s in (-1, 1) for i in (1, 3)]
    ch = crystal(M, ((.62, 0, 12), (.42, .36, 8))); [(hang(ch, (0, y, 4.35), .85, M, 60), tube("chain", [(0, y, 5.2), (0, y, h + 1.45)], .015, M.gold), fix(S["rose"], above(h + 1.42), 0, y, .7, .0)) for y in (y0 + 5.1, y0 + 9.9)]
    [panes((0, y, h + 1.2), (0, y, 0), (2.2, 2.2), 95, (1, .94, .84)) for y in np.arange(y0 + 1.5, Yf, 2.4)]; [panes((s * 1.2, y, h - .2), (s * .2, y, h + 1.4), (.4, 2), 34, (1, .90, .76)) for s in (-1, 1) for y in np.arange(y0 + 1.5, Yf, 2.4)]; [panes((-s * .5, y, 3.9), (s * w, y, 2.4), (.5, .8), 20, (1, .90, .76)) for s in (-1, 1) for y in np.arange(y0 + 1.5, Yf - .8, 2.4)]; panes((0, Yf - 3.2, 3.9), (0, Yf, 2.4), (2.4, .4), 70, (1, .86, .70)); panes((0, y0 + .4, 2.6), (0, Yf, 1.4), (2, 2), 60, (1, .90, .78))


def chapel(M, S):
    """white and gold, afternoon sun through tall windows, an aisle of roses to an arch of them"""
    n = "chapel"; R = _P["R"]; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(8); lime = scanned("lime", "white_plaster_02", 2.6, (1.0, .885, .745), .45, 1.12, .4, (.40, .6), .10, .001); W = [(y - .75, y + .75, 1.1, 5.4, .75) for y in np.arange(y0 + 2.2, Yf - 1, 3.0)]; shell(n, M, lime, {"left": W, "right": W}); tiles(-w, w, y0, y1, .62, M.marble, scanned("rosy", "Marble001", 2.0, (.95, .70, .60), .6, 1.0, 1, (.07, .15), .05, .0004))
    sky_, nd, l, b = principled("heaven2", (.4, .6, .9), .8); tc = nd.new("ShaderNodeTexCoord"); rr = nd.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].color = (.20, .43, .78, 1); rr.color_ramp.elements[1].color = (1, .87, .78, 1); rr.color_ramp.elements[0].position = .30; rr.color_ramp.elements[1].position = .95; l.new(noise(nd, l, .42, 5, tc.outputs["Object"], 0, 1), rr.inputs[0]); l.new(rr.outputs[0], b.inputs["Base Color"]); A = vault(y0, Yf, w, h, 3.0, R.heaven("heaven", 1.0, span=10, at=(0, y0 + 11), glow_=.16), end=scanned("lunette", "white_plaster_02", 2.6, (.36, .52, .66), .4, 1.1, .4, (.4, .6), .1, .001)); ribs(A, np.arange(y0 + .7, Yf, 3.0), M, 1.5)
    c = column(h - .50, .20, M)
    for s, f in ((-1, left(w)), (1, right(w))):
        cornice(f, y0, Yf, h, M, .85); skirting(f, y0, Yf, M, M.marble); [window(f, *z, M, .75, .34, 2, 5) if False else window(f, z[0], z[1], z[2], z[3], M, z[4], .34, 2, 5) for z in W]; [again(c, (s * (w - .30), y, 0)) for y in np.arange(y0 + .7, Yf, 3.0)]; [garland(M, q, (s * (w - .62), y, h - .95), (s * (w - .62), y + 3.0, h - .95), .42) for y in np.arange(y0 + .7, Yf - 3, 3.0)]; [fix(S["crest"], f, (z[0] + z[1]) / 2, 5.72, .75, .03) for z in W]
    fw = far(Yf); cornice(fw, -w, w, h, M, .85); [panel(fw, *sorted((s * 1.75, s * 3.7)), .4, 5.1, M, .7, 1.0) for s in (-1, 1)]; [R.arabesque(fw, s * 2.72, .8, 4.7) for s in (-1, 1)]; [candelabrum(M, (s * 2.55, Yf - 1.5, 0), 1.15, 6, 26, .26, q) for s in (-1, 1)]; [candelabrum(M, (s * 1.0, y0 + 2.1, 0), 1.0, 6, 14, .22, q) for s in (-1, 1)]; lathe("ped", rounded([(0, 0), (.19, 0), (.19, .08), (.13, .13), (.12, .86), (.20, .92), (.20, .97), (0, .97)], .012), M.marble, 64).location = (-1.25, Yf - 3.95, 0); rings(R, (-1.25, Yf - 3.95, .97), 1.35, .3); fix(S["rose"], fw, 0, h + 1.35, 1.6, .02); [taper("beam", [(1.0 * math.cos(a), Yf - .05, h + 1.35 + 1.0 * math.sin(a)), ((1.75 if i % 2 else 1.35) * math.cos(a), Yf - .04, h + 1.35 + (1.75 if i % 2 else 1.35) * math.sin(a))], [.05, .004], M.gold, 8) for i, a in enumerate(np.linspace(-.30, math.pi + .30, 27))]
    R.rug(.80, y0 + .5, Yf - .5, "ivory"); me = chair(M); rows = np.arange(y0 + 3.0, Yf - 4.6, 1.12); [again(me, (s * (1.32 + .56 * i), y, 0), (0, 0, q.normal(0, .02))) for s in (-1, 1) for i in range(4) for y in rows]
    flowers(M, q, [(s * .98, y + .05, .50, .24) for s in (-1, 1) for y in rows] + [(s * .98, y + .05, .20, .20) for s in (-1, 1) for y in rows])
    arch = [(1.72 * math.cos(a), 2.75 + 1.72 * math.sin(a)) for a in np.linspace(0, math.pi, 17)] + [(s * 1.72, z) for s in (-1, 1) for z in np.arange(.2, 2.7, .30)]; flowers(M, q, [(x + q.normal(0, .04), Yf - 1.6 + q.normal(0, .06), z, .33 + .06 * abs(q.normal())) for x, z in arch] + [(s * (1.95 + .3 * i), Yf - 1.75 - .2 * i, .22, .34 - .06 * i) for s in (-1, 1) for i in range(3)])
    pm = translucent("lp", (.98, .50, .58), (1.0, .78, .82), .5, .3, 9); feathers("pet", [((float(np.clip(q.normal(0, .5), -.95, .95)), q.uniform(y0 + .6, Yf - .6), .022), (*q.normal(0, 1, 2), 0), (0, 0, 1), .075, .034, .12) for _ in range(900)], pm, 5); F = [((q.uniform(-1.8, 1.8), q.uniform(y0 + 4, Yf - 2), q.uniform(.6, 5.5)), tuple(q.normal(0, 1, 3)), tuple(q.normal(0, 1, 3)), .075, .034, .3) for _ in range(90)]; near = [p for p in F if abs(p[0][0]) < .34 and 1.25 < p[0][2] < 2.25]; print("petals in the walker's face, left out:", [[round(float(v), 2) for v in p[0]] for p in near], flush=True); feathers("fall", [p for p in F if p not in near], pm, 5)
    C.sun("sun", 205, 37, 8.5, .5, (1, .82, .60)); ch = crystal(M, ((.62, 0, 12), (.42, .36, 8))); [(hang(ch, (0, y, 5.9), 1.25, M, 60), tube("chain", [(0, y, 7.2), (0, y, h + 3.0)], .016, M.gold)) for y in (y0 + 6.2, y0 + 11.4)]; [panes((-w - .5, (z[0] + z[1]) / 2, 3.4), (0, (z[0] + z[1]) / 2 + .6, 1.0), (1.4, 4), 120, (1, .94, .84)) for z in W]; [panes((w + .5, (z[0] + z[1]) / 2, 3.4), (0, (z[0] + z[1]) / 2 + .6, 1.0), (1.4, 4), 70, (.86, .93, 1)) for z in W]; panes((0, y0 + .4, 3.0), (0, Yf, 2.4), (3, 3), 260, (1, .88, .74)); panes((0, Yf - 4.5, 4.4), (0, Yf, 3.2), (4, .5), 230, (1, .86, .68)); [panes((0, y, 4.6), (s * w, y, 3.6), (2.5, 1), 70, (1, .88, .72)) for s in (-1, 1) for y in (y0 + 5, y0 + 11)]; [panes((s * 2.6, y, h - .3), (s * .4, y, h + 3), (.4, 3), 26, (1, .84, .62)) for s in (-1, 1) for y in np.arange(y0 + 2, Yf, 4)]


def orangery(M, S):
    """iron and glass, orange trees in white tubs, the low sun, and two towers of champagne"""
    n = "orangery"; R = _P["R"]; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(12); W = [(y - 1.02, y + 1.02, .35, 4.75, 1.02) for y in np.arange(y0 + 1.6, Yf - .8, 2.55)]; warm = scanned("sand", "Travertine009", 2.6, (1.0, .90, .72), .5, 1.12, .55, (.35, .6), .2, .002); shell(n, M, warm, {"left": W, "right": W}); tiles(-w, w, y0, y1, .60, scanned("cream", "Marble012", 2.4, (1, .93, .80), .4, 1.0, 1, (.10, .2), .05, .0004), scanned("green", "Marble016", 2, (.20, .42, .30), 1.0, 1.0, 1.1, (.07, .15), .05, .0004)); fw = far(Yf)
    for f in (left(w), right(w)): [window(f, z[0], z[1], z[2], z[3], M, z[4], .30, 2, 5) for z in W]; cornice(f, y0, Yf, h, M, .6)
    cornice(fw, -w, w, h, M, .6); [panel(fw, *sorted((s * 1.8, s * 3.7)), .4, 4.4, M, .8, 1.0, scanned("sage", "white_plaster_02", 2, (.40, .56, .44), .7, 1.0, .5, (.4, .6), .1, .001)) for s in (-1, 1)]; iron = principled("whiteiron", (.80, .86, .80), .35)[0]; A = [(w * math.cos(t), h + 2.0 * math.sin(t)) for t in np.linspace(0, math.pi, 33)]
    mesh("lunette", [tuple(fw(x, z, 0)) for x, z in A], [tuple(range(33))], warm, None, False); [tube("bow", [(x, y, z) for x, z in A], .045 if not i % 3 else .020, iron) for i, y in enumerate(np.arange(y0, Yf + .1, .85))]; [tube("bar", [(x, y0, z), (x, Yf, z)], .018, iron) for x, z in A[::4]]
    for y in np.arange(y0 + 1.7, Yf, 2.55): [taper("s", [V3((sx * (3.0 - p[0] * 1.2), y, h + .55 + p[2] * 1.2)) for p in spiral((0, 0), .34, .05, 0, 9)], np.linspace(.022, .010, 44), iron) for sx in (-1, 1)]; tube("tie", [(-w, y, h + .05), (w, y, h + .05)], .022, iron)
    fw_sun = [fix(S["rose"], fw, 0, h + .75, 1.1, .02)]; tr = [orange_tree(M, q, r_, st) for r_, st in ((.60, 1.0), (.52, .85))]
    for s in (-1, 1): [again(tr[i % 2], (s * (2.55 + .10 * (i % 2)), y, 0), (0, 0, q.uniform(0, 6)), 1.12) for i, y in enumerate(np.arange(y0 + 2.7, Yf - .6, 2.55))]
    R.overhead(60, ((.24, .42, .80), (1.0, .56, .44), (1.0, .86, .60)), "sunset", y0 + 40, 90, 1.25)
    for i, y in enumerate(np.arange(y0 + 1.7, Yf + .1, 2.55)):
        for s in (-1, 1): climber(M, q, [(s * (w - .10), y, .3), (s * (w - .12), y, 2.4), (s * (w - .12), y, h - .2)] + [(s * w * math.cos(t) * .975, y, h + 2.0 * .97 * math.sin(t)) for t in np.linspace(.12, .75 + .5 * q.random(), 6)], .17, .19)
        lantern(M, (-1.25, y, h - 1.25), 1.15, 10); lantern(M, (1.25, y, h - 1.25), 1.15, 10); [tube("cord", [(s * 1.25, y, h - .53), (s * 1.25, y, h + .05)], .005, M.gold) for s in (-1, 1)]
    a = [(1.62 * math.cos(t), Yf - .16, 3.10 + 1.62 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]; climber(M, q, [(1.62, Yf - .16, .2)] + a + [(-1.62, Yf - .16, .2)], .22, .20, .08); [frond_pot(M, (s * 3.3, Yf - 1.0, 0), q, 2.1) for s in (-1, 1)]
    # a round table either side of the way, and saucers stood on saucers
    cp = coupe(M); cl = scanned("linen", "rough_linen", .5, (1.0, .97, .90), .3, 1.15, .6, (.7, .9), .4, .001); G_ = .096
    for s in (-1, 1):
        X, Y = s * 1.42, y0 + 8.1; k = 120; V = [((.62 + (.0 if j == 0 else .035 * j + .030 * j * math.sin(i * 11 * 2 * math.pi / k + j * .3))) * math.cos(2 * math.pi * i / k), (.62 + (.0 if j == 0 else .035 * j + .030 * j * math.sin(i * 11 * 2 * math.pi / k + j * .3))) * math.sin(2 * math.pi * i / k), .86 - (j / 6) * .84 + (.0 if j else .0)) for j in range(7) for i in range(k)]; o = mesh("cloth", V, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(6) for i in range(k)] + [tuple(range(k))], cl, None, True, 40); o.location = (X, Y, 0)
        for L in range(7):
            m = 7 - L; row = G_ * math.sqrt(3) / 2; [again(cp, (X + (i - (m - 1 - j) / 2) * G_, Y + (j - (m - 1) / 3) * row, .865 + L * .1275), (0, 0, q.uniform(0, 6))) for j in range(m) for i in range(m - j)]
        flowers(M, q, [(X + .50 * math.cos(a), Y + .50 * math.sin(a), .92, .13) for a in np.linspace(0, 6.283, 13)[:-1]])
    for s in (-1, 1): prop("outdoor_table_chair_set_01", (s * 3.3, y0 + 12.4, 0), 40 * s, 1.0) if False else None
    feathers("pet", [((q.uniform(-1.6, 1.6), q.uniform(y0 + .6, Yf - .6), .006), (*q.normal(0, 1, 2), 0), (0, 0, 1), .050, .019, .5) for _ in range(150)], translucent("blossom", (1, .62, .60), (1, .74, .70), .5, .3, 9), 5)
    C.sun("sun", 196, 21, 17, .6, (1, .62, .28)); [panes((-w - .6, (z[0] + z[1]) / 2, 2.6), (0, (z[0] + z[1]) / 2, 1.2), (2, 4), 130, (1, .74, .42)) for z in W]; [panes((w + .6, (z[0] + z[1]) / 2, 2.6), (0, (z[0] + z[1]) / 2, 1.2), (2, 4), 60, (.80, .86, 1)) for z in W]; panes((0, y0 + 7, h + 2.6), (0, y0 + 7, 0), (6, 13), 420, (1, .86, .70)); panes((0, y0 + .3, 2.6), (0, Yf, 2), (3, 3), 90, (1, .84, .62)); mesh("grass", [(-90, y0 - 60, -.10), (90, y0 - 60, -.10), (90, y1 + 90, -.10), (-90, y1 + 90, -.10)], [(0, 1, 2, 3)], scanned("grass", "coast_sand_01", 2, (.16, .34, .07), .8, 1, 1.0, (.9, 1), 1.0, .03), None, False); box("ground", (2 * w + 1, y1 - y0, .02), (0, (y0 + y1) / 2, -.03), M.shade, .001)
    for s in (-1, 1): [again(tr[i % 2], (s * (x + q.normal(0, .5)), y + q.normal(0, .5), -.10 - .62 * k), (0, 0, q.uniform(0, 6)), k) for x, k, st in ((8.5, 1.5, 3.4), (14, 2.6, 5.0), (24, 4.5, 8)) for i, y in enumerate(np.arange(y0 - 4, y1 + 22, st))]; P = q.uniform(0, 1, (5200, 3)); leaves("hedge", [(s * (6.6 + .9 * a), y0 - 4 + 30 * b, 1.05 * c) for a, b, c in P], [tuple(v) for v in q.normal(0, 1, (5200, 3))], .16, M.citrus); box("hc", (.8, 30, .95), (s * 7.05, y0 + 11, .45), M.shade, .05)


def banquet(M, S):
    """one long table down the room at dusk; you pass over it, between the candles"""
    n = "banquet"; R = _P["R"]; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(16); teal = M.silk("teal", (.010, .115, .150), .75, k=1.1); W = [(y - .70, y + .70, .12, 4.7, .70) for y in np.arange(y0 + 2.4, Yf - 1, 3.6)]; shell(n, M, teal, {"left": W, "right": W}, ceil=M.ceil); ground(n, scanned("parquet", "diagonal_parquet", 2.0, (.46, .33, .24), .65, .9, 1.1, (.10, .22), .3, .001)); gs = M.silk("goldsilk", (.50, .30, .115), .8, k=1.0); fw = far(Yf)
    for f in (left(w), right(w)):
        cornice(f, y0, Yf, h, M, 1.0); skirting(f, y0, Yf, M)
        for z in W: window(f, z[0], z[1], z[2], z[3], M, z[4], .32, 2, 6); drape(f, z[0] - .52, z[0] + .42, .03, 5.2, gs, 1, .34, 7, .15, M); drape(f, z[1] - .42, z[1] + .52, .03, 5.2, gs, -1, .34, 7, .15, M); swag(f, z[0] - .5, z[1] + .5, 5.32, .62, gs, 2); block(f, z[0] - .62, z[1] + .62, 5.26, 5.44, 0, .26, M.gold, .03)
        for y in np.arange(y0 + 4.2, Yf - 1, 3.6): (panel(f, y - .52, y + .52, 1.0, 5.0, M, .45, .9), R.arabesque(f, y, 2.95, 4.75), R.border(f, y - .52, y + .52, .40, .78), sconce(f, y, 2.35, M, S, 14))
    cornice(fw, -w, w, h, M, 1.0); skirting(fw, -w, -DW - .3, M); skirting(fw, DW + .3, w, M); [(panel(fw, *sorted((s * 1.72, s * 3.45)), .5, 5.0, M, .75, 1.0, M.mirror), sconce(fw, s * 1.58, 2.5, M, S, 10)) for s in (-1, 1)]; c = above(h); [(sweep(c, rect(-w + 1.0, w - 1.0, a, b), [(o * 2, d * 2) for o, d in OGEE], M.white), sweep(c, rect(-w + 1.0, w - 1.0, a, b), [(o * 2, d * 2) for o, d in BEAD], M.gold), [fix(S["corner"], c, (sx * (w - 1.35)), a + .35 if sy else b - .35, .9, .01, 1, {(-1, 1): 0, (1, 1): math.pi / 2 * 3, (1, 0): math.pi, (-1, 0): math.pi / 2}[(sx, sy)]) for sx in (-1, 1) for sy in (0, 1)]) for a, b in ((y0 + .9, y0 + 8.6), (y0 + 9.4, Yf - .9))]
    [slab(c, rect(-w + 1.2, w - 1.2, a + .2, b - .2), .004, R.heaven("dusk", 0, span=6.5, at=(0, y0 + 8), glow_=.13, tones=((.16, .25, .50), (.78, .54, .60), (1.0, .86, .68)))) for a, b in ((y0 + .9, y0 + 8.6), (y0 + 9.4, Yf - .9))]
    T0, T1, Hx = y0 + 2.6, Yf - 4.4, .74; cl = scanned("linen", "rough_linen", .5, (1.0, .97, .90), .3, 1.15, .6, (.7, .9), .4, .001); box("top", (2 * Hx, T1 - T0, .03), (0, (T0 + T1) / 2, .765), cl, .012)
    for s in (-1, 1): N = 900; V = [(s * (Hx + .012 + .05 * j * (.6 + .4 * math.sin(i * .21)) + .018 * j * math.sin(i * .55)), T0 + (T1 - T0) * i / (N - 1), .775 - .70 * j / 5) for j in range(6) for i in range(N)]; mesh("fall", V, [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(5) for i in range(N - 1)], cl, None, True, 60)
    V = [(Hx * u, T0 - .012 - .05 * j, .775 - .70 * j / 5) for j in range(6) for u in np.linspace(-1, 1, 40)]; mesh("fall", V, [(j * 40 + i, j * 40 + i + 1, (j + 1) * 40 + i + 1, (j + 1) * 40 + i) for j in range(5) for i in range(39)], cl, None, True, 60)
    g = [lathe("charger", rounded([(0, 0), (.115, 0), (.165, .012), (.163, .016), (.115, .005), (0, .005)], .002), M.gold, 64), lathe("plate", rounded([(0, .006), (.08, .006), (.135, .022), (.133, .026), (.08, .012), (0, .012)], .002), M.satin, 64), box("nap", (.10, .20, .012), (0, 0, .022), M.silk("rosesilk", (.80, .16, .22), .3), .005)]; [g.append(box("fk", (.012, .19, .004), (x, 0, .004), M.gold, .001)) for x in (-.20, -.225, .20, .222)]; setting = joined(g); wine = kept(lathe("glass", rounded([(0, 0), (.034, 0), (.033, .003), (.005, .008), (.004, .09), (.012, .105), (.040, .14), (.043, .18), (.036, .225), (.0345, .225), (.041, .18), (.038, .142), (.010, .108), (0, .106)], .0008), M.crystal, 40)); sau = coupe(M, .15, .045); me = chair(M)
    for y in np.arange(T0 + .45, T1 - .2, .64):
        for s in (-1, 1): again(setting, (s * .50, y, .781), (0, 0, s * math.pi / 2)); again(wine, (s * .30, y + .17, .781)); again(sau, (s * .335, y - .15, .781)); again(me, (s * 1.02, y, 0), (0, 0, s * math.pi / 2 + q.normal(0, .03)))
    flowers(M, q, [(q.normal(0, .05), y, .82, .135 + .03 * q.random()) for y in np.arange(T0 + .3, T1 - .1, .24) if abs(y - y0 - 8.4) > .75]); cs = kept(joined_o([lathe("stick", rounded([(0, 0), (.05, 0), (.05, .008), (.015, .025), (.010, .06), (.018, .08), (.010, .10), (.010, .17), (.024, .185), (.024, .20), (0, .20)], .003), M.gold, 32)]))
    for i, y in enumerate(np.arange(T0 + .30, T1, .32)):
        for s in (-1, 1): hh = (0, .07, .13)[int(q.integers(3))]; x = s * (.215 + .02 * q.random()); again(cs, (x, y, .781), (0, 0, 0), (1, 1, 1 + hh * 3)); candle(x, y, .781 + .20 * (1 + hh * 3), .20, M, .010)
        if not i % 3: glow_at((0, y, 1.42), 16, (1, .74, .46), .08)
    CY = y0 + 8.4; cake(R, Silks(M, OUT), (0, CY, .781), q, 1.0); [candelabrum(M, (s * 1.75, Yf - .55, 0), 1.1, 6, 20, .24, q) for s in (-1, 1)]; [panes((s * 1.6, CY - 1.8, 3.1), (0, CY, 1.5), (.5, .5), 5, (1, .88, .74)) for s in (-1, 1)]
    ch = crystal(M); [(hang(ch, (0, y, 4.15), 1.0, M, 90), tube("chain", [(0, y, 6), (0, y, h)], .02, M.gold), fix(S["rose"], above(h), 0, y, 1.2, .01)) for y in (y0 + 5, y0 + 12.6)]
    [panes((s * (w + .5), (z[0] + z[1]) / 2, 2.8), (0, (z[0] + z[1]) / 2, 1.2), (1.4, 4), 34, (.62, .48, 1.0)) for z in W for s in (-1, 1)]; panes((0, Yf - 3.6, 5.6), (0, Yf, 2.4), (2.4, .4), 130, (1, .82, .60)); panes((0, y0 + .4, 3.4), (0, Yf, 1.6), (3, 2), 130, (1, .82, .62)); panes((0, y0 + 8, h - .2), (0, y0 + 8, 0), (4, 14), 260, (1, .88, .74)); [panes((0, y, 3.0), (s * w, y, 2.8), (3, 3), 60, (1, .80, .58)) for y in (y0 + 4, y0 + 9, y0 + 14) for s in (-1, 1)]


def ballroom(M, S):
    """mirrors facing windows, three rows of chandeliers, a floor like water"""
    n = "ballroom"; R = _P["R"]; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(20); W = [(y - .92, y + .92, .30, 5.7, .92) for y in np.arange(y0 + 2.0, Yf - 1, 2.95)]; iv = scanned("ivory", "white_plaster_02", 2.6, (1.0, .92, .78), .4, 1.10, .4, (.35, .5), .08, .001); shell(n, M, iv, {"left": W}); fl = scanned("parquet", "diagonal_parquet", 2.4, (.60, .50, .40), .55, .95, 1.1, (.035, .09), .10, .0005); ground(n, fl); fw = far(Yf); pil = scanned("rosso", "Marble001", 1.3, (.34, .035, .040), 1.0, .85, 1.2, (.08, .16), .05, .0004)
    A = vault(y0, Yf, w, h - 1.2 + 1.2, 1.9, M.night_ceiling()); ribs(A, np.arange(y0 + .52, Yf, 2.95), M, 1.6)
    for f, mir in ((left(w), 0), (right(w), 1)):
        cornice(f, y0, Yf, h, M, 1.15); skirting(f, y0, Yf, M, pil)
        for z in W:
            if mir: p = rect(z[0], z[1], z[2], z[3], z[4], 28); slab(f, p, .012, M.mirror); sweep(f, [(a, b) for a, b in rect(z[0] - .17, z[1] + .17, z[2] - .05, z[3] + .17, z[4] + .17, 28)], [(o * 1.8, d * 1.8) for o, d in OGEE], M.gold); [block(f, a - .012, a + .012, z[2], z[3] - .3, .012, .03, M.gold, .003) for a in ((2 * z[0] + z[1]) / 3, (z[0] + 2 * z[1]) / 3)]; [block(f, z[0], z[1], b - .012, b + .012, .012, .03, M.gold, .003) for b in np.arange(1.2, 5, .95)]
            else: window(f, z[0], z[1], z[2], z[3], M, z[4], .34, 2, 6)
            fix(S["crest"], f, (z[0] + z[1]) / 2, z[3] + .42, 1.0, .04)
        for y in np.arange(y0 + .52, Yf, 2.95): block(f, y - .27, y + .27, .25, h - .9, 0, .10, pil, .01); sweep(f, rect(y - .21, y + .21, .5, h - 1.6), [(o * .5, d * .5 + .10) for o, d in OGEE], M.gold); block(f, y - .33, y + .33, h - 1.45, h - .72, 0, .16, M.gold, .03); R.gild(f, y - .19, y + .19, .7, h - 1.8, R.panel, .112); fix(S["crest"], f, y, h - 1.15, .50, .17)
    cornice(fw, -w, w, h, M, 1.15); skirting(fw, -w, -DW - .3, M, pil); skirting(fw, DW + .3, w, M, pil)
    for s in (-1, 1): p = rect(*sorted((s * 1.95, s * 3.75)), .4, 5.6, .9, 28); slab(fw, p, .012, M.mirror); sweep(fw, p, [(-o * 1.8, d * 1.8) for o, d in OGEE], M.gold); fix(S["crest"], fw, s * 2.85, 6.0, 1.0, .04); block(fw, *sorted((s * 4.25, s * 4.8)), .25, h - .9, 0, .10, pil, .01)
    [block(fw, *sorted((s * 1.50, s * 1.74)), .25, h - .9, 0, .08, pil, .01) for s in (-1, 1)]; p = rect(-1.15, 1.15, 5.0, 7.3, .5); sweep(fw, p, [(o * 1.6, d * 1.6) for o, d in OGEE], M.gold); slab(fw, p, .01, M.silk("night", (.03, .08, .34), .6)); fix(S["rose"], fw, 0, 6.1, 1.35, .03)
    big = crystal(M); sm = crystal(M, ((.62, 0, 12), (.42, .36, 8))); [(hang(big, (0, y, z), s, M, k), tube("chain", [(0, y, z + 1.8 * s), (0, y, h + 1.9)], .025, M.gold)) for y, z, s, k in ((y0 + 8.4, 5.75, 1.45, 420), (y0 + 14.6, 4.75, .85, 260))]; [(hang(sm, (s * 2.9, y, 4.7), 1.15, M, 46), tube("chain", [(s * 2.9, y, 6), (s * 2.9, y, h + 1.2)], .018, M.gold)) for s in (-1, 1) for y in (y0 + 6.2, y0 + 10.2, y0 + 14.2)]
    # gilded lights on the floor, between the windows
    st = kept(joined_o([lathe("tor", rounded([(0, 0), (.24, 0), (.24, .05), (.12, .14), (.06, .24), (.09, .40), (.05, .60), (.04, 1.05), (.08, 1.18), (.05, 1.30), (.16, 1.44), (.20, 1.52), (0, 1.52)], .008), M.gold, 48)] + [acanthus((0, .3), a, .34, M.gold) for a in (.9, 2.24)]))
    for s in (-1, 1):
        for y in np.arange(y0 + 3.47, Yf, 2.95):
            again(st, (s * (w - .62), y, 0)); [tube("arm", [(s * (w - .62), y, 1.50), (s * (w - .62) + .14 * math.cos(a), y + .14 * math.sin(a), 1.44), (s * (w - .62) + .24 * math.cos(a), y + .24 * math.sin(a), 1.58)], .010, M.gold) for a in np.linspace(0, 6.283, 7)[:-1]]; [candle(s * (w - .62) + .24 * math.cos(a), y + .24 * math.sin(a), 1.585, .20, M, .012) for a in np.linspace(0, 6.283, 7)[:-1]]; candle(s * (w - .62), y, 1.52, .32, M, .014); glow_at((s * (w - .62), y, 2.05), 12)
    [garland(M, q, f(y, h - 1.0, .40), f(y + 2.95, h - 1.0, .40), .46) for f in (left(w), right(w)) for y in np.arange(y0 + .52, Yf - 2.8, 2.95)]; [R.border(f, y0, Yf, h - .70 - .30, h - .70) for f in ()]
    pm = translucent("rosepet", (.90, .16, .26), (1.0, .34, .40), .5, .3, 9); feathers("pet", [((float(q.normal(0, 1.9)), q.uniform(y0 + .6, Yf - .5), .008), (*q.normal(0, 1, 2), 0), (0, 0, 1), .060, .028, .4) for _ in range(620)], pm, 5); feathers("fall", [((q.uniform(-3.6, 3.6), q.uniform(y0 + 3, Yf - 1), q.uniform(.5, 6.5)), tuple(q.normal(0, 1, 3)), tuple(q.normal(0, 1, 3)), .060, .028, .4) for _ in range(150)], pm, 5)
    [panes((-w - .5, (z[0] + z[1]) / 2, 3), (2, (z[0] + z[1]) / 2, .5), (1.8, 5), 50, (.22, .36, 1.0)) for z in W]; panes((0, y0 + .4, 3.4), (0, Yf, 2.4), (3, 3), 220, (1, .84, .64)); panes((0, Yf - 4, 4.6), (0, Yf, 2.4), (2.6, .5), 150, (1, .84, .64)); [panes((0, y, h - .3), (0, y, h + 3), (5, 3), 150, (1, .80, .58)) for y in (y0 + 5, y0 + 12)]


def suite(M, S):
    """the morning of it: her gown on its stand, the train across the carpet, his suit beside it, sun through long curtains"""
    n = "suite"; R = _P["R"]; y0, y1, w, h = ROOMS[n]; Yf = y1 - .3; q = np.random.default_rng(31); blush = M.silk("blush", (.72, .46, .40), 1.2, k=1.0); ivs = M.silk("ivorysilk", (.80, .72, .60), .9); W = [(y - .80, y + .80, .12, 4.4, .80) for y in (y0 + 2.6, y0 + 6.2, y0 + 9.8)]; shell(n, M, M.white, {"left": W, "right": W}, ceil=M.ceil); ground(n, scanned("parquet", "herringbone_parquet", 1.7, (.72, .58, .44), .55, 1.05, 1.0, (.14, .28), .3, .001)); fw = far(Yf); K = Cloths(M)
    for f in (left(w), right(w)):
        cornice(f, y0, Yf, h, M, .85); skirting(f, y0, Yf, M)
        for z in W: window(f, z[0], z[1], z[2], z[3], M, z[4], .32, 2, 6); drape(f, z[0] - .50, z[0] + .40, .03, 4.85, ivs, 1, .32, 7, .15, M); drape(f, z[1] - .40, z[1] + .50, .03, 4.85, ivs, -1, .32, 7, .15, M); swag(f, z[0] - .48, z[1] + .48, 4.95, .55, ivs, 2); block(f, z[0] - .58, z[1] + .58, 4.88, 5.04, 0, .24, M.gold, .03)
        for y in (y0 + 4.4, y0 + 8.0): panel(f, y - .62, y + .62, .95, 4.6, M, .5, .9, blush); R.border(f, y - .58, y + .58, .38, .70); fix(S["crest"], f, y, 4.72, .6, .02); sconce(f, y, 2.4, M, S, 6)
        for y in (y0 + .85, Yf - .75): (panel(f, y - .45, y + .45, .95, 4.6, M, .4, .8, blush), R.arabesque(f, y, 1.2, 4.2))
    cornice(fw, -w, w, h, M, .85); [(panel(fw, *sorted((s * 1.72, s * 3.5)), .45, 4.6, M, .7, 1.0, blush), R.arabesque(fw, s * 2.61, .75, 4.2), skirting(fw, *sorted((s * (DW + .3), s * w)), M)) for s in (-1, 1)]
    m, nd, l, b = principled("morning", (.4, .6, .9), .8); tc = nd.new("ShaderNodeTexCoord"); rr = nd.new("ShaderNodeValToRGB"); e = rr.color_ramp.elements; e[0].color, e[1].color = (.36, .60, .86, 1), (1, .86, .78, 1); e[0].position, e[1].position = .25, .85; l.new(noise(nd, l, .5, 6, tc.outputs["Object"], 0, 1), rr.inputs[0]); l.new(rr.outputs[0], b.inputs["Base Color"]); b.inputs["Emission Strength"].default_value = .25; l.new(rr.outputs[0], b.inputs["Emission Color"])
    c = above(h); ring = [(2.6 * math.cos(a), y0 + 6.2 + 4.6 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 80)[:-1]]; [sweep(c, ring, [(o * 2, d * 2) for o, d in k], m) for k, m in ((OGEE, M.white), (BEAD, M.gold))]; slab(c, ring, .006, R.heaven("morning", 1.5, span=7.5, at=(0, y0 + 6.2))); R.rug(1.62, y0 + .9, Yf - .8, "rose"); [R.border(f, y0, Yf, h - .92, h - .56) for f in (left(w), right(w), fw)] if False else None; garland(M, q, (-1.52, Yf - .14, 4.60), (0, Yf - .14, 4.92), .22); garland(M, q, (0, Yf - .14, 4.92), (1.52, Yf - .14, 4.60), .22)
    WHO = next((int(a[1:]) for a in ARGS if a[0] == "g" and a[1:].isdigit()), 1); bridal(M, Silks(M, OUT), WHO, (-1.14, y0 + 7.0, .012), 26); bpy.context.scene.cycles.transparent_max_bounces = 40; suit(M, K, (1.22, y0 + 7.3, .012), -16, form=True); L_ = Silks(M, OUT); shoe(M, L_, (.46, y0 + 6.95, .014), 188); shoe(M, L_, (.61, y0 + 6.89, .014), 214, -1); hs = M.silk("hatsilk", (.80, .40, .40), .35); hatbox(R, (2.42, y0 + 7.1, .014), .20, .24, hs); hatbox(R, (2.42, y0 + 7.1, .262), .155, .18, M.satin); [candelabrum(M, (s * 1.62, Yf - .42, 0), .95, 6, 10) for s in (-1, 1)]
    # on a silk stool between them: the bouquet and the rings
    X, Y = .80, y0 + 8.55; lathe("pouf", rounded([(0, .30), (.27, .30), (.31, .34), (.31, .44), (.27, .49), (0, .50)], .02), ivs, 72).location = (X, Y, 0); [lathe("leg", rounded([(0, 0), (.018, 0), (.024, .03), (.016, .10), (.030, .24), (.030, .31), (0, .31)], .004), M.gold, 24).__setattr__("location", (X + .22 * math.cos(a), Y + .22 * math.sin(a), .012)) for a in (.8, 2.37, 3.94, 5.5)]; tube("braid", [(X + .312 * math.cos(a), Y + .312 * math.sin(a), .34) for a in np.linspace(0, 6.283, 60)[:-1]], .008, M.gold, True); flowers(M, q, [(X - .07, Y + .06, .62, .15)])
    vel = principled("ringbox", (.045, .10, .16), .85)[0]; bx, by = X + .15, Y - .13; box("rb", (.085, .075, .035), (bx, by, .515), vel, .006); box("rl", (.085, .012, .070), (bx, by + .042, .565), vel, .005); [tube("ring", [(bx + k * .016 + .0105 * math.cos(a), by, .542 + .0105 * math.sin(a)) for a in np.linspace(0, 6.283, 30)[:-1]], .0016, M.gold, True) for k in (-1, 1)]
    # her table with its glass; his chair, shoes, and the rings
    f = left(w); prop("ClassicConsole_01", (-w + .34, y0 + 4.4, 0), 90, 1.0); prop("ornate_mirror_01", (-w + .10, y0 + 4.4, .98), 90, 1.9) if False else None; p = rect(y0 + 3.98, y0 + 4.82, 1.12, 2.45, .42, 28); slab(f, p, .05, M.mirror); sweep(f, p, [(-o * 1.5, d * 1.5 + .02) for o, d in OGEE], M.gold); fix(S["crest"], f, y0 + 4.4, 2.56, .55, .08)
    amber = [glass("scent%d" % i, t, 1.45, 0) for i, t in enumerate(((1, .80, .52), (1, .72, .76), (.86, .92, 1)))]
    for i, (x, y, k) in enumerate(((.42, 4.02, 1), (.30, 4.16, .8), (.46, 4.28, 1.2), (.36, 4.62, .9))): lathe("scent", rounded([(0, 0), (.030, 0), (.034, .02), (.034, .06), (.012, .075), (.012, .085), (0, .085)], .004), amber[i % 3], 32).location = (-w + x, y0 + y, .955); ball((-w + x, y0 + y, .955 + .100), .016, M.gold, 20)
    prop("ArmChair_01", (2.75, y0 + 5.3, 0), -68, 1.02); [prop("ClassicConsole_01", (w - .34, y0 + 8.0, 0), -90, 1.0)]
    flowers(M, q, [(-w + .36, y0 + 4.84, 1.22, .20), (w - .36, y0 + 8.0, 1.36, .30), (-2.9, y0 + 10.9, 1.45, .46), (2.9, y0 + 10.9, 1.45, .46)]); [lathe("vs", rounded([(0, 0), (.09, 0), (.06, .04), (.13, .15), (.10, .26), (.13, .30), (0, .28)], .006), M.gold, 48).__setattr__("location", p) for p in ((w - .36, y0 + 8.0, .95), (-w + .36, y0 + 4.84, .85))]; [(lathe("ped", rounded([(0, 0), (.24, 0), (.24, .09), (.17, .15), (.16, .94), (.23, 1.0), (.23, 1.06), (0, 1.06)], .012), M.marble, 64).__setattr__("location", (s * 2.9, y0 + 10.9, 0))) for s in (-1, 1)]
    ch = crystal(M, ((.62, 0, 12), (.42, .36, 8))); hang(ch, (0, y0 + 6.2, 4.15), 1.05, M, 40); tube("chain", [(0, y0 + 6.2, 5.0), (0, y0 + 6.2, h)], .015, M.gold); fix(S["rose"], c, 0, y0 + 6.2, .9, .01)
    C.sun("sun", 200, 33, 4.6, .6, (1, .85, .66)); [panes((s * (w + .5), (z[0] + z[1]) / 2, 2.6), (0, (z[0] + z[1]) / 2, 1.0), (1.5, 3.8), 80, (1, .93, .84) if s < 0 else (.90, .95, 1)) for z in W for s in (-1, 1)]; panes((0, y0 + .4, 3.2), (0, Yf, 1.6), (3, 2.6), 60, (1, .92, .82)); panes((0, Yf - 3.4, 4.6), (0, Yf, 2.5), (5, .5), 170, (1, .92, .82)); [panes((s * 1.2, y, 2.6), (s * w, y, 2.6), (1, 2.4), 26, (1, .90, .80)) for s in (-1, 1) for y in (y0 + 4.4, y0 + 8.0)]; panes((0, y0 + 5.4, h - .3), (0, y0 + 6.5, 0), (3.5, 8), 40, (1, .94, .86)); [panes((s * 2.4, y0 + 6, h - 1.0), (s * .6, y0 + 6, h + 2), (.6, 9), 60, (1, .86, .66)) for s in (-1, 1)]


def fitting(M, S):
    """an empty studio, to judge the suit by: front, turned, back"""
    K = Cloths(M); g = principled("paper", (.42, .40, .38), .9)[0]; mesh("sweep", [(-9, -9, 0), (9, -9, 0), (9, 3, 0), (-9, 3, 0), (9, 3.4, .4), (-9, 3.4, .4), (9, 3.4, 9), (-9, 3.4, 9)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], g, None, False)
    [suit(M, K, (x, 0, 0), t, form=x < .5) for x, t in ((-.86, 0), (0, 38), (.86, 180))]; panes((-3.2, -3.4, 3.6), (0, 0, 1.0), (1.6, 2.4), 260, (1, .95, .90)); panes((3.6, 1.4, 2.8), (0, 0, 1.1), (.8, 2.6), 240, (.88, .93, 1)); panes((-3.6, 1.6, 2.6), (0, 0, 1.1), (.6, 2.6), 170, (1, .95, .90)); panes((1.5, -4.5, 1.6), (0, 0, 1), (2, 2), 60, (1, 1, 1))


def things(M, S):
    """the things of the day in an empty studio. NUMS: 1 cart and keys, 2 cake, shoes, cushion, lantern"""
    R = _P["R"]; q = np.random.default_rng(1); g = principled("paper", (.30, .25, .23), .9)[0]; mesh("sweep", [(-9, -9, 0), (9, -9, 0), (9, 5, 0), (-9, 5, 0), (9, 5.4, .4), (-9, 5.4, .4), (9, 5.4, 9), (-9, 5.4, 9)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], g, None, False)
    if NUMS[0] == 1: trolley(R, (-.95, .4, 0), 20, q); keyboard(R, (.92, .5, 0), -14)
    else:
        L = Silks(M, OUT); flowers(M, q, [(2.6, 3.4, 1, .3)]); cake(R, L, (-.62, .3, .62), q, .92); lathe("t", rounded([(0, 0), (.6, 0), (.6, .62), (0, .62)], .02), M.satin, 90).location = (-.62, .3, 0); box("plinth", (1.1, .8, .9), (.85, 0, .45), M.marble, .02); shoe(M, L, (.62, -.24, .9), 200); shoe(M, L, (.80, -.16, .9), 232, -1); rings(R, (1.16, -.10, .9)); lantern(M, (.55, .22, .9), 1.0, 2); lantern(M, (1.25, .26, .9), .8, 2)
    panes((-3.2, -3.4, 3.8), (0, 0, 1.0), (1.4, 2.0), 300, (1, .94, .86)); panes((3.6, .4, 2.8), (0, .4, 1.1), (.8, 2.6), 170, (.90, .94, 1)); panes((0, -5, 2.0), (0, 0, 1), (3, 2), 60, (1, .95, .88))


def gown_(M, S):
    """the same studio, darker, for a white gown: from the front and from the back. NUMS: which gown, then 1 or 2 for a close look at either side"""
    L = Silks(M, OUT); g = principled("paper", (.17, .135, .125), .95)[0]; c = [(-9, 0), (3.4, 0)] + [(3.4 + 2.4 * math.sin(a), 2.4 - 2.4 * math.cos(a)) for a in np.linspace(.08, math.pi / 2, 24)] + [(5.8, 12)]; mesh("sweep", [(x, y, z) for y, z in c for x in (-16, 16)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(c) - 1)], g, None, True); k = NUMS[1] if len(NUMS) > 1 else 0
    if k != 2: bridal(M, L, NUMS[0], (-1.02, .2, 0), 22)
    if k != 1: bridal(M, L, NUMS[0], (.98, 1.2, 0), 154)
    panes((-4.8, -1.6, 3.6), (0, .6, .9), (.9, 2.6), 520, (1, .93, .85)); panes((5.0, 3.6, 3.2), (.4, .8, 1.0), (.8, 3), 460, (1, .88, .76)); panes((-4.6, 4.0, 3.2), (-.6, .6, 1.0), (.7, 3), 300, (1, .93, .88)); panes((2.2, -6.5, 2.2), (.4, 0, .8), (3, 2.4), 60, (1, .96, .92)); panes((0, 3.0, 5.5), (0, 5.8, 1.6), (3, .6), 90, (1, .80, .68))


def garden(M, S):
    """turned round to look back: every window lit, six fountains up, the sky full"""
    q = np.random.default_rng(28); _P["S"] = S; Y = 46; facade(Y, M, glow("lamplit", (1, .50, .14), 3.2)); lw = scanned("lawn", "coast_sand_01", 2, (.035, .13, .04), .9, 1, 1.0, (.9, 1), 1.0, .03); gv = scanned("gravel", "gravel_floor_02", 2.5, (.85, .74, .62), .4, 1, 1.0, (.9, 1), .8, .01); mesh("ground", [(-200, -60, 0), (200, -60, 0), (200, 400, 0), (-200, 400, 0)], [(0, 1, 2, 3)], gv, None, False); hw = 4.2; py0, py1 = 1.0, 33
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
    [lantern(M, (s * (hw + .3), y, .45), 1.5, 14) for s in (-1, 1) for y in np.arange(2.75, 30, 6.5)]; [lantern(M, (s * (hw + 2.1), y, 0), 1.7, 14) for s in (-1, 1) for y in np.arange(.6, 26, 3.6)]
    # lamps along the foot of the castle, washing it gold
    [area("wash", (x, Y - 9.5, .4), (x * .96, Y - 1, 9), (3.2, .4), 420, (1, .58, .24)) for x in np.arange(-25, 26, 6.25)]; [area("roof", (x, Y - 13, 10), (x, Y + 2, 17), (4, 1), 900, (.34, .46, 1.0)) for x in (-18, 0, 18)]
    for cx, z, r_, colr, n_, sd in ((-3, 74, 21, (1, .60, .20), 230, 1), (-25, 56, 14, (1, .14, .32), 150, 2), (25, 58, 15, (.32, .54, 1), 150, 3), (-20, 90, 12, (1, .80, .52), 130, 4), (22, 88, 13, (1, .22, .62), 130, 5), (4, 48, 10, (1, .86, .60), 120, 6)): burst((cx, Y + 56, z), r_, colr, n_, sd)
    pm = translucent("rosepet", (.86, .20, .30), (1.0, .42, .48), .5, .3, 9); feathers("pet", [((float(q.normal(0, 2.0)), q.uniform(-4.2, .1), .012), (*q.normal(0, 1, 2), 0), (0, 0, 1), .062, .028, .5) for _ in range(420)], pm, 5); [lantern(M, p, k, 10) for p, k in (((-1.75, -.55, 0), 1.35), ((-2.15, -.95, 0), 1.0), ((-1.62, -1.15, 0), .75), ((1.95, -.35, 0), 1.35), ((2.35, -.75, 0), 1.0))]; flowers(M, q, [(s * 2.15, .02, .20, .30) for s in (-1, 1)])
    # roses at your feet, and small lamps among them
    flowers(M, q, [(x + q.normal(0, .05), .62 + q.normal(0, .06), .56, .30 + .05 * abs(q.normal())) for x in np.arange(-4.4, 4.5, .46)]); [glow_at((x, .05, 1.25), 12, (1, .80, .56), .12) for x in np.arange(-3.6, 3.7, 1.8)]


def joined_o(L): me = joined(L); return again(me, (0, 0, 0))


SKY_ = {"things": (NOON, .3), "gown_": (NOON, .12), "fitting": (NOON, .25), "hall": (NOON, 1.3), "gallery": (NOON, 1.3), "chapel": (LATE, 1.2), "orangery": (AMBER, 1.0), "banquet": (DUSK, .55), "ballroom": (NIGHT, .9), "suite": (NOON, 1.3), "garden": (NIGHT, 1.0)}
FACE = {"hall": (.008, .030, .15), "gallery": (.24, .006, .016), "chapel": (.13, .25, .33), "orangery": (.030, .15, .085), "banquet": (.006, .055, .080), "ballroom": (.018, .030, .15), "suite": (.62, .27, .25)}
BUILD = {f.__name__: f for f in (hall, gallery, chapel, orangery, banquet, ballroom, suite, garden, fitting, gown_, things)}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); kind, room, shape = WHAT.split("-"); wide = shape == "wide"; size = (1216, 684) if wide else (684, 1216); size = tuple(2 * s for s in size) if "big" in ARGS else size; reset(*((size[0] // 2, size[1] // 2, 40) if TEST else (*size, 96))); sc = bpy.context.scene; c_ = sc.cycles; c_.max_bounces = 7; c_.diffuse_bounces = 4; c_.glossy_bounces = 4; c_.transmission_bounces = 5; c_.transparent_max_bounces = 12; c_.adaptive_threshold = .05; c_.use_light_tree = True; c_.sample_clamp_indirect = 6; c_.caustics_reflective = c_.caustics_refractive = False
    grade(*SKY_[room]); M = Mats(); c_.transmission_bounces = c_.max_bounces = 16 if room == "orangery" else 7; S = scrolls(M); _P["S"] = S; _P["St"] = principled("stone_", (1, .98, .95), .04, .85)[0]; _P["R"] = Riches(M, OUT); c_.transparent_max_bounces = 24; BUILD[room](M, S); PAIR = "pair" in ARGS
    if PAIR: K = Cloths(M); c_.transparent_max_bounces = 40; wedded(M, K, Silks(M, OUT), *{"chapel": ((0, 56.8, .012), 180, "altar"), "ballroom": ((0, 99.7, 0), next((float(a[4:]) for a in ARGS if a.startswith("turn")), 215), "dance"), "garden": ((-.36, -.75, 0), 180, "altar")}[room])
    if PAIR and room == "ballroom": panes((-2.6, 94.6, 3.6), (0, 99.6, 1.0), (1.4, 1.4), 95, (.96, .95, 1.0))
    if PAIR and room == "garden": panes((-3.2, -5.6, 3.4), (.2, -.6, 1.0), (1.2, 1.2), 150, (1, .80, .60)); panes((3.4, -4.2, 2.6), (.2, -.8, .9), (1, 1.4), 70, (.62, .72, 1)); [glow_at((x, .15, .9), 30, (1, .72, .44), .1) for x in (-1.3, 1.5)]
    if room == "garden": cam = camera((0, -3.7 - 2.6 * PAIR, 2.05 - .25 * PAIR), (0, 40, 9.4 if not wide else 7.0), 25 if not wide else 21)
    elif room == "gown_": c_.transparent_max_bounces = 40; k = NUMS[1] if len(NUMS) > 1 else 0; cam = camera((0, -7.6, 1.45), (0, 0, .74), 60) if not k else camera((-1.02, -5.2, 1.5), (-1.02, .2, 1.14), 100) if k == 1 else camera((.8, -5.2, 1.8), (.98, 1.2, 1.0), 95)
    elif room == "things": cam = camera((0, -4.6, 1.75), (0, 0, .98), 50 if NUMS[0] == 1 else 60)
    elif room == "fitting": cam = camera((0, -4.4, 1.25), (0, 0, .92), 44) if not NUMS else camera((0, -4.4, 1.55), ((0, .0, 1.32) if NUMS[0] == 1 else (-.86, 0, 1.32)), 120)
    else:
        y0, y1, w, h = ROOMS[room]; D = doors(y1 - .3, M, M.lacquer("face", FACE[room]), S); swing(D, 0); box("beyond", (4, .1, 5), (0, y1 + .2, 2.4), M.shade, .01)
        y = y0 + (NUMS[0] / 10 if NUMS else 1.0); cam = camera((0, y, 1.72), (0, y + 10, 1.72 + (1.55 if not wide else .9)), 20 if wide else 25); 
    if "rings" in ARGS: cam = camera((-.92, 54.45, 1.86), (-1.25, 55.25, 1.085), 85)
    cam.data.clip_end = 9000; shown(); f = os.path.join(OUT, WHAT + "".join("-%d" % n for n in NUMS) + "".join("-" + a for a in ARGS if a[0] == "g" and a[1:].isdigit()) + ("-pair" if PAIR else "") + ("-rings" if "rings" in ARGS else "") + ("-test" if TEST else "")); render_still(f + ".png"); I.AFTER.clear(); rich(1.12, 1.10); im = Image.open(f + ".png")
    for g in I.AFTER + ([bloom()] if room in ("garden", "ballroom", "banquet") else []): im = g(im)
    im.convert("RGB").save(f + ".jpg", quality=93)
