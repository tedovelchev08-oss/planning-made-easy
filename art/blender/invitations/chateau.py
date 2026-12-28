"""Château: a walk through a French castle on the one straight line of its doors, from the gates at noon to fireworks at night.
  blender -b --python-use-system-env -P chateau.py -- <what> <out dir> [test] [frame] [from-to]
  look-<room>-<tall|wide>   one still from a few steps inside, to judge the room by
The rooms stand one behind the other along +y; the camera only ever walks that line. A room is built with the one after it, seen through its doors."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau_parts import *
from chateau_parts import I, _P
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT, OUT = ARGS[:2]; TEST = "test" in ARGS; NUMS = [int(a) for a in ARGS[2:] if a.isdigit()]
NOON = [(0, (.80, .92, 1.0)), (.15, (.42, .72, 1.0)), (.4, (.14, .42, .92)), (.8, (.04, .18, .66))]
#        from, to, half its width, height
ROOMS = {"hall": (0, 15, 5.6, 9.6), "gallery": (15, 30, 3.3, 6.2)}; ORDER = list(ROOMS)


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
        side_ = left(3.55) if s > 0 else right(3.55); wallp = (lambda a, b, d, s=s: V3((s * (3.55 - d), a, b))); sweep(wallp, [(Y0s, .02), (Y1s, .02), (Y1s, Zb - .45), (Y0s + 1.1, .22)], OGEE, M.white, True, 1.0); sweep(wallp, [(Y0s, .02), (Y1s, .02), (Y1s, Zb - .45), (Y0s + 1.1, .22)], BEAD, M.gold, True, 1.0); fix(S["rose"], wallp, Y1s - 1.6, 1.6, 1.1, .01)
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
    q = np.random.default_rng(2); flowers(M, q, [(s * 2.05, 3.1, 1.42, .62) for s in (-1, 1)])
    for s in (-1, 1): lathe("ped", rounded([(0, 0), (.30, 0), (.30, .10), (.22, .16), (.20, .84), (.28, .92), (.28, 1.0), (0, 1.0)], .015), M.marble, 64).location = (s * 2.05, 3.1, 0); lathe("urn", rounded([(0, 0), (.12, 0), (.05, .08), (.06, .12), (.22, .26), (.24, .40), (.18, .44), (.22, .48), (0, .46)], .01), M.gold, 64).location = (s * 2.05, 3.1, 1.0)
    # light: the sun high over the gallery, the sky at every window
    C.sun("sun", 81, 40, 26.0, .35, (1, .86, .64)); [panes((a0 / 2 + a1 / 2, y1 + .6, 7.4), (0, 4, 0), (1.6, 2.8), 200, (.92, .95, 1)) for a0, a1, *_ in up]; [panes((-w - .5, a0 / 2 + a1 / 2, 6.8), (2, a0 / 2 + a1 / 2, 1), (1.5, 3), 260, (.80, .90, 1)) for a0, a1, *_ in side]; panes((0, -.2, 3.2), (0, 9, 2.6), (3, 4), 300, (1, .95, .88)); panes((0, Yb + .15, Zb - .5), (0, Yf, 1.7), (4.2, .25), 150, (1, .80, .56)); [panes((s * 3.2, Yb - 1.6, .5), (0, Yf, 2.4), (.5, .5), 60, (1, .84, .62)) for s in (-1, 1)]


def flowers(M, q, spots, kinds=None):
    """round bouquets: (x, y, z, radius)"""
    me = _P.get("roses") or [rose_mesh(a, o, 60 + a, .03) for a, o in ((22, .8), (30, 1.0), (16, .5))]; _P["roses"] = me; cs = _P.get("pinks") or [veined("bq%d" % i, *c) for i, c in enumerate(kinds or PINKS)]; _P["pinks"] = cs; P, D = [], []
    for x, y, z, r in spots:
        for _ in range(int(130 * (r / .5) ** 1.6)): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = d[2] * .8 + .25; p = V3((x + d[0] * r * .92, y + d[1] * r * .92, z + d[2] * r * .85)); put(me[int(q.integers(len(me)))], cs[int(q.choice(len(cs), p=[.34, .24, .26, .16] if len(cs) == 4 else None))], p, d, q.uniform(.15, .25) * (.7 + .5 * r)); [(P.append(p + V3(q.normal(0, .06, 3))), D.append(V3(d) + V3(q.normal(0, .6, 3)))) for _ in range(3)]
    leaves("green", P, D, .12, _P.get("leaf") or _P.setdefault("leaf", leaf_mat("lf", (.03, .13, .03), (.18, .36, .08))))


def gallery(M, S):
    y0, y1, w, h = ROOMS["gallery"]; red = M.silk("crimson", (.62, .025, .045)); shell("gallery", M, red, ceil=M.white); pq = scanned("parquet", "herringbone_parquet", 1.8, (.80, .56, .38), .9, 1.0, 1.1, (.14, .28), .3, .001); mesh("floor", [(-w, y0, 0), (w, y0, 0), (w, y1, 0), (-w, y1, 0)], [(0, 1, 2, 3)], pq, None, False)
    for f in (left(w), right(w)): cornice(f, y0, y1 - .3, h, M, .9); skirting(f, y0, y1 - .3, M)
    panes((0, (y0 + y1) / 2, h - .1), (0, (y0 + y1) / 2, 0), (3, 10), 500, (1, .95, .88))


FACE = {"hall": (.012, .050, .24), "gallery": (.30, .008, .02)}
BUILD = {"hall": hall, "gallery": gallery}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); kind, room, shape = WHAT.split("-"); wide = shape == "wide"; size = (1216, 684) if wide else (684, 1216); reset(*((size[0] // 2, size[1] // 2, 40) if TEST else (*size, 96))); sc = bpy.context.scene; c_ = sc.cycles; c_.max_bounces = 7; c_.diffuse_bounces = 4; c_.glossy_bounces = 4; c_.transmission_bounces = 5; c_.transparent_max_bounces = 12; c_.adaptive_threshold = .05; c_.use_light_tree = True; c_.sample_clamp_indirect = 6; c_.caustics_reflective = c_.caustics_refractive = False
    grade(NOON, 1.3); M = Mats(); S = scrolls(M); k = ORDER.index(room); BUILD[room](M, S); y0, y1, w, h = ROOMS[room]
    D = doors(y1 - .3, M, M.lacquer("face", FACE[room]), S); swing(D, 0)
    y = y0 + (NUMS[0] / 10 if NUMS else 1.0); cam = camera((0, y, 1.72), (0, y + 10, 1.72 + (1.55 if not wide else .9)), 20 if wide else 25); cam.data.clip_end = 9000; shown(); f = os.path.join(OUT, WHAT + ("-%d" % NUMS[0] if NUMS else "") + ("-test" if TEST else "")); render_still(f + ".png"); I.AFTER.clear(); rich(1.12, 1.10); im = Image.open(f + ".png")
    for g in I.AFTER: im = g(im)
    im.convert("RGB").save(f + ".jpg", quality=93)
