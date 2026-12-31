"""Celestial, after the dome: a jetty on a still lake, two chairs and lanterns, the sky cut out so the page's own stars stand behind it.
  blender -b --python-use-system-env -P night_pier.py -- <pier|morning>-<tall|wide> <out dir> [test]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]


def hills(cols):
    """the far shore, one ridge behind another, and a few lit windows"""
    for k, (y, h, seed) in enumerate(((900, 170, 3), (520, 92, 5), (300, 34, 8))):
        q = np.random.default_rng(seed); ph = q.uniform(0, 6.28, 9); X = np.linspace(-900, 900, 900); m = bpy.data.materials.new("hill%d" % k); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Emission Color"].default_value = (*cols[k], 1); b.inputs["Emission Strength"].default_value = 1; V, F = [], []
        for x in X: z = h * (.62 + .24 * math.sin(x * .0052 + ph[0]) + .15 * math.sin(x * .013 + ph[1]) + .06 * math.sin(x * .031 + ph[2]) + .03 * math.sin(x * .09 + ph[3])) + (1.6 * q.random() if k == 2 else 0); V += [(x, y, -2), (x, y, z)]
        for i in range(len(X) - 1): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        mesh("hill%d" % k, V, F, m, None, False)
    q = np.random.default_rng(4); w = glow("window", (1, .56, .22), 26)
    for _ in range(26): x = q.uniform(-260, 260); ball((x, 296, q.uniform(1.0, 9) if abs(x) > 30 else 1.4), q.uniform(.16, .34), w, 8)


def lantern(x, y, z, turn, s, watts): load("wooden_lantern_01", (x, y, z), (0, 0, turn), s); point((x, y, z + .10 * s), watts, (1, .46, .15), .02); point((x, y - .04, z + .22 * s), watts * 1.6, (1, .50, .19), .03)


def pier(kind, morning):
    r = bpy.context.scene.render; r.film_transparent = True; world((.30, .22, .30) if morning else (.020, .034, .085), 1.0 if morning else 1.0)
    hills([(.42, .28, .36), (.22, .15, .23), (.07, .055, .09)] if morning else [(.012, .020, .050), (.006, .011, .030), (.0022, .0035, .010)])
    m, n, l, b = principled("lake", (.004, .008, .016), .035); b.inputs["IOR"].default_value = 1.33; tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, .35, 1); l.new(tc.outputs["Object"], mp.inputs["Vector"]); z = noise(n, l, 1.7, 4, mp.outputs["Vector"]); bump_from(n, l, b, z, .10, .05); mesh("lake", [(-2000, -20, 0), (2000, -20, 0), (2000, 2000, 0), (-2000, 2000, 0)], [(0, 1, 2, 3)], m, None, False)
    P = [scanned("plank%d" % k, "dark_planks", .9 + .1 * k, t, .8, .9, 1.2, (.35, .7), .6, .004) for k, t in enumerate(((.80, .62, .48), (.66, .50, .40), (.92, .72, .55)))]; q = np.random.default_rng(6); H = .52; END = 7.4
    for i in range(82): y = -3.4 + i * .132; box("plank", (2.02 + q.uniform(-.03, .03), .118, .045), (q.uniform(-.012, .012), y, H + q.uniform(-.004, .004)), P[int(q.integers(3))], .006, (q.uniform(-.4, .4), 0, q.uniform(-.35, .35)))
    [box("beam", (.10, 10.8, .16), (s * .86, 2.0, H - .11), P[1], .01) for s in (-1, 1)]
    for y in (-.2, 2.4, 5.0, END):
        for s in (-1, 1): lathe("post", rounded([(0, -1.2), (.085, -1.2), (.080, .98), (.066, 1.0), (0, 1.0)], .01), P[0], 40).location = (s * 1.09, y, 0)
    for s in (-1, 1): e, _ = load("outdoor_table_chair_set_01", (s * .42, 6.2, H + .022), (0, 0, 180 + s * -9), .92, ["chair"])
    for s, y, t, k in ((-1, .9, 20, 1.0), (1, 2.3, -30, .95), (-1, 3.9, 50, .95), (1, 5.4, 10, .95), (0, 7.0, 25, .8)): lantern(s * .80, y, H + .022, t, k, 0.0 if morning else 7)
    if morning: sun("sun", 62, 6, 3.0, 2, (1, .60, .46)); area("soft", (0, -4, 5), (0, 3, .5), (5, 3), 160, (.80, .80, 1))
    else: area("moon", (-7, 3, 9), (0, 3, .5), (1, 1), 420, (.50, .64, 1))
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1920, 1080); cam = camera((0, -3.1, 1.95), (0, 6, 1.95), 27, None); cam.data.shift_y = .17
    else: r.resolution_x, r.resolution_y = (540, 960) if TEST else (1080, 1920); cam = camera((0, -3.3, 1.95), (0, 6, 1.95), 38, None); cam.data.shift_y = .30
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.clip_end = 5000; render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))


if __name__ == "__main__": reset(540, 960, 64) if TEST else reset(1080, 1920, 384); bpy.context.scene.cycles.adaptive_threshold = .04 if TEST else .01; k, _, v = NAME.partition("-"); pier(v, k == "morning")
