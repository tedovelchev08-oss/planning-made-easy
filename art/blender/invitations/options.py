"""Three ways to go on, for each invitation the owner found flat after its opening. Pictures to choose from, not parts of a page.
  blender -b --python-use-system-env -P options.py -- <scene> <out dir> test
scenes: under | dinner (The Tide)   jetty | lanterns | jar (Celestial)   motel | strip | sundown (Palm Springs)   deck | train | balcony (Riviera)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import next_six as X
from next_six import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; AFTER = []


def grade(stops, strength=1.0, seen=True):
    """a sky from the horizon up: [(height 0-1, colour)]"""
    w = bpy.context.scene.world; n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]; tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], s.inputs[0]); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 2.2; z.inputs["Detail"].default_value = 7; mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 7); l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], z.inputs["Vector"]); a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .10; l.new(z.outputs["Fac"], a.inputs[0]); b = n.new("ShaderNodeMath"); b.operation = "SUBTRACT"; b.inputs[1].default_value = .05; l.new(s.outputs["Z"], b.inputs[0]); l.new(b.outputs[0], a.inputs[2]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1)
    l.new(a.outputs[0], r.inputs["Fac"]); l.new(r.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength; w.cycles_visibility.camera = seen


HOT = [(0, (1.0, .30, .06)), (.07, (1.0, .15, .10)), (.20, (.85, .06, .26)), (.42, (.28, .035, .36)), (.80, (.045, .02, .16))]


def water(name, col, rough=.03, scale=2.0, stretch=.4, strength=.15, dist=.05, z=0, y0=-20, y1=3000, x=3000):
    m, n, l, b = principled(name, col, rough); b.inputs["IOR"].default_value = 1.33; tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, stretch, 1) if stretch < 1 else (1 / stretch, 1, 1); l.new(tc.outputs["Object"], mp.inputs["Vector"]); bump_from(n, l, b, noise(n, l, scale, 6, mp.outputs["Vector"]), strength, dist); mesh(name, [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)], [(0, 1, 2, 3)], m, None, False); return m


def stars(im, hz, k=1.0):
    W, H = im.size; a = np.asarray(im.convert("RGBA"), np.float32) / 255; s = np.asarray(sky_of_stars().resize((round(H * .8), round(H * 1.1)), Image.LANCZOS), np.float32) / 255; s = s[:H, :W] * k; y = np.mgrid[0:H, 0:W][0] / (H * hz); s = s * (1 - .55 * np.clip(y, 0, 1) ** 3)[..., None] + np.clip(y, 0, 1)[..., None] ** 3 * np.array([.05, .07, .16]); return Image.fromarray((np.clip(a[..., :3] * a[..., 3:] + s * (1 - a[..., 3:]), 0, 1) * 255).astype(np.uint8))
def sky_of_stars():
    X.centre = lambda *a: None; return X.star_picture(2400, 3300)


# ---------------------------------------------------------------- The Tide
def under():
    """below the wave: turquoise water, light dancing on the sand"""
    grade([(0, (.02, .30, .36)), (.35, (.06, .50, .56)), (.8, (.45, .95, .95)), (1, (.9, 1, 1))], .8); m = scanned("sand", "coast_sand_01", .8, (1.0, .92, .76), 1.0, 1.1, 1.0, (.7, .9), .6, .003); n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    tc = n.new("ShaderNodeTexCoord"); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 1.8; l.new(tc.outputs["Object"], z.inputs["Vector"]); mv = n.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY_ADD"; l.new(z.outputs["Color"], mv.inputs[0]); mv.inputs[1].default_value = (.7, .7, 0); l.new(tc.outputs["Object"], mv.inputs[2]); tot = None
    for sc_ in (2.1, 3.7):
        v = n.new("ShaderNodeTexVoronoi"); v.voronoi_dimensions = "2D"; v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = sc_; l.new(mv.outputs[0], v.inputs["Vector"]); r = n.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHERSTEP"; r.inputs["From Max"].default_value = .15; r.inputs["To Min"].default_value = 1; r.inputs["To Max"].default_value = 0; l.new(v.outputs["Distance"], r.inputs["Value"])
        if tot is None: tot = r.outputs[0]
        else: q = n.new("ShaderNodeMath"); q.operation = "ADD"; l.new(tot, q.inputs[0]); l.new(r.outputs[0], q.inputs[1]); tot = q.outputs[0]
    p = n.new("ShaderNodeMath"); p.operation = "MULTIPLY"; p.inputs[1].default_value = .42; l.new(tot, p.inputs[0]); b.inputs["Emission Color"].default_value = (.70, 1, .88, 1); l.new(p.outputs[0], b.inputs["Emission Strength"])
    k = 420; gx, gy = np.meshgrid(np.linspace(-9, 9, k), np.linspace(-2, 22, k)); gz = .035 * np.sin(gy * 7 + 1.4 * np.sin(gx * 1.3) + .8 * smooth_noise((k, k), 12, 3)) + .22 * smooth_noise((k, k), 50, 4); i = np.arange(k * k).reshape(k, k); mesh("bed", np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), m, None, True, 180)
    load("coast_rocks_01", (-3.6, 9.5, -.25), (0, 0, 30), .16); load("coast_rocks_01", (5.2, 13, -.3), (0, 0, 160), .22); load("lambis_shell", (.42, .35, .05), (6, -8, 150), 2.2)
    sf, n, l, b = principled("top", (0, 0, 0), 1); tc = n.new("ShaderNodeTexCoord"); zz = n.new("ShaderNodeTexNoise"); zz.inputs["Scale"].default_value = .5; zz.inputs["Detail"].default_value = 3; l.new(tc.outputs["Object"], zz.inputs["Vector"]); mv = n.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY_ADD"; l.new(zz.outputs["Color"], mv.inputs[0]); mv.inputs[1].default_value = (3, 3, 0); l.new(tc.outputs["Object"], mv.inputs[2]); vo = n.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = "2D"; vo.feature = "SMOOTH_F1"; vo.inputs["Scale"].default_value = .85; l.new(mv.outputs[0], vo.inputs["Vector"]); q1 = n.new("ShaderNodeMapRange"); q1.interpolation_type = "SMOOTHERSTEP"; q1.inputs["From Min"].default_value = .25; q1.inputs["From Max"].default_value = .75; l.new(vo.outputs["Distance"], q1.inputs["Value"]); ds = n.new("ShaderNodeVectorMath"); ds.operation = "DISTANCE"; ds.inputs[1].default_value = (-1, 7, 5.2); l.new(tc.outputs["Object"], ds.inputs[0]); q2 = n.new("ShaderNodeMapRange"); q2.interpolation_type = "SMOOTHSTEP"; q2.inputs["From Min"].default_value = 0; q2.inputs["From Max"].default_value = 11; q2.inputs["To Min"].default_value = 3.4; q2.inputs["To Max"].default_value = .25; l.new(ds.outputs["Value"], q2.inputs["Value"]); q3 = n.new("ShaderNodeMath"); q3.operation = "MULTIPLY_ADD"; q3.inputs[1].default_value = .75; q3.inputs[2].default_value = .25; l.new(q1.outputs[0], q3.inputs[0]); q4 = n.new("ShaderNodeMath"); q4.operation = "MULTIPLY"; l.new(q3.outputs[0], q4.inputs[0]); l.new(q2.outputs[0], q4.inputs[1]); v = q4.outputs[0]; b.inputs["Emission Color"].default_value = (.32, .95, .92, 1); l.new(v, b.inputs["Emission Strength"]); mesh("top", [(-40, -4, 5.2), (40, -4, 5.2), (40, 60, 5.2), (-40, 60, 5.2)], [(0, 1, 2, 3)], sf, None, False); sun("sun", 75, 62, 3.4, 3, (.85, 1, .92)); cam = camera((0, -1.7, 1.0), (0, 4, 1.75), 24, 8, 2.3); vl = bpy.context.view_layer; vl.use_pass_z = True; cam.data.clip_end = 300
    vol = bpy.data.materials.new("haze"); vol.use_nodes = True; n, l = vol.node_tree.nodes, vol.node_tree.links; n.remove(n["Principled BSDF"]); ab = n.new("ShaderNodeVolumePrincipled"); ab.inputs["Color"].default_value = (.16, .72, .78, 1); ab.inputs["Density"].default_value = .085; ab.inputs["Emission Color"].default_value = (.03, .36, .42, 1); ab.inputs["Emission Strength"].default_value = .030; l.new(ab.outputs[0], n["Material Output"].inputs["Volume"]); box("haze", (60, 60, 7), (0, 20, 2.2), vol, 0)
    def rays(im):
        a = np.asarray(im.convert("RGB"), np.float32) / 255; H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W] / H; t = np.arctan2(x - .36, y + .28); g = sum(np.clip(np.sin(t * f + p), 0, 1) ** e for f, p, e in ((34, .4, 5), (57, 2.0, 7), (91, 4.0, 5))) * np.clip(1 - y * 1.15, 0, 1) ** 1.3; return Image.fromarray((np.clip(a + gaussian_filter(g, 3)[..., None] * np.array([.16, .25, .23]), 0, 1) * 255).astype(np.uint8))
    AFTER.append(rays)


def plate(x, y, z, r, m):
    lathe("plate", rounded([(0, .004), (.62 * r, .004), (.70 * r, .010), (r, .018), (r, .021), (.69 * r, .014), (.60 * r, .008), (0, .008)], .001), m, 90).location = (x, y, z)


def dinner():
    """a long table by the last of the light, the sea a few steps away"""
    sys.argv[sys.argv.index("--") + 1] = "x"; import tide_sand as T; T.TEST = True; sky("qwantani_dusk_2_puresky", .30, 90, True, (.92, .68, 1.05)); m, wet = T.damp(); wet(1.2, .9); T.ground(-1.9, 1.9, -.6, 3.1, 1100, 1000, m); mesh("far", [(-30, -2, -.012), (-1.85, -2, -.012), (-1.85, 3.4, -.13), (-30, 3.4, -.13), (1.85, -2, -.012), (30, -2, -.012), (30, 3.4, -.13), (1.85, 3.4, -.13)], [(0, 1, 2, 3), (4, 5, 6, 7)], m, None, False); T.sea(800, 640)(1.66, 2.3, .12); sun("sun", 95, 8, 1.1, 5, (1, .50, .42)).visible_glossy = False
    k = .42; ln = scanned("linen", "rough_linen", .16, (1, .95, .88), .5, 1.1, 1, (.8, .95), .5, .0008); top = .76 * k; box("cloth", (.92 * k, 2.9 * k, .012), (0, .42, top), ln, .005)
    for s in (-1, 1):
        N_ = 160; V = [(s * (.46 * k + .010 + .010 * math.sin(i * .55) * u), .42 - 1.45 * k + 2.9 * k * i / (N_ - 1), top + .004 - .30 * k * 1.5 * u) for i in range(N_) for u in (0, .5, 1)]; mesh("fall", V, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(N_ - 1) for j in (0, 1)], ln, None, True, 180)
    V = [(-.46 * k + .92 * k * i / 60, .42 - 1.45 * k - .008 - .008 * math.sin(i * .62) * u, top + .004 - .30 * k * 1.5 * u) for i in range(61) for u in (0, .5, 1)]; mesh("front", V, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(60) for j in (0, 1)], ln, None, True, 180)
    ch = principled("china", (.92, .90, .86), .18)[0]; wd = scanned("wood", "wood_table_worn", .5, (.70, .50, .34), .8, .9, 1, (.5, .7), .5, .001); gl = principled("gl", (1, 1, 1), .02)[0]; gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1; card_ = principled("card", (.95, .90, .80), .8)[0]
    for i in range(5):
        y = .42 - 1.20 * k + i * .58 * k
        for s in (-1, 1):
            plate(s * .30 * k, y, top + .007, .135 * k, ch); g = lathe("glass", rounded([(0, 0), (.032, 0), (.032, .003), (.005, .008), (.005, .085), (.030, .110), (.038, .150), (.032, .205), (.030, .205), (.036, .150), (.028, .113), (0, .092)], .001), gl, 60); g.scale = (k,) * 3; g.location = (s * .13 * k, y + .15 * k, top + .007); box("card", (.05, .002, .026), (s * .30 * k, y, top + .024), card_, .0003, (-14, 0, 0))
            x = s * .72 * k; [box("leg", (.035 * k, .035 * k, .46 * k), (x + a * .19 * k, y + b * .19 * k, .23 * k), wd, .002) for a in (-1, 1) for b in (-1, 1)]; box("seat", (.44 * k, .44 * k, .035 * k), (x, y, .46 * k), wd, .004); [box("post", (.035 * k, .035 * k, .50 * k), (x + s * .20 * k, y + b * .19 * k, .70 * k), wd, .002) for b in (-1, 1)]; [box("rail", (.02 * k, .36 * k, .07 * k), (x + s * .20 * k, y, h * k), wd, .002) for h in (.66, .80, .92)]
    fl = glow("flame", (1, .50, .16), 40); wx = principled("wax", (.95, .88, .74), .5)[0]; br = brass("br", (.86, .58, .26), .25); ge = leaf_mat("sprig", (.05, .09, .035), (.14, .20, .08)); P, D = [], []
    for i in range(9):
        y = .42 - 1.30 * k + i * .325 * k; h = (.20, .28, .24)[i % 3] * k; x = (i % 2 - .5) * .05 * k; lathe("stick", rounded([(0, 0), (.035 * k, 0), (.03 * k, .012 * k), (.010 * k, .02 * k), (.010 * k, .07 * k), (.018 * k, .08 * k), (0, .08 * k)], .001), br, 40).location = (x, y, top + .006); lathe("candle", [(0, 0), (.0105 * k, 0), (.0105 * k, h), (0, h)], wx, 24).location = (x, y, top + .006 + .08 * k); f = lathe("flame", [(.0001, 0), (.0040, .003), (.0055, .010), (.0040, .020), (.0001, .036)], fl, 20); f.scale = (1.15,) * 3; f.location = (x, y, top + .008 + .08 * k + h); point((x, y, top + .02 + .08 * k + h), 1.7, (1, .48, .17), .008)
        for _ in range(26): P.append((x + rng.normal(0, .035), y + rng.uniform(-.07, .07), top + .012)); D.append((rng.normal(0, 1), rng.normal(0, 1), rng.uniform(.1, .7)))
    leaves("sprig", P, D, .030, ge)
    for x, y, t in ((-.62, -.02, 20), (.64, .10, -30), (-.70, .95, 50), (.72, 1.05, 10)): load("wooden_lantern_01", (x, y, .002), (0, 0, t), .5); point((x, y, .06), 4, (1, .46, .15), .02); point((x, y - .02, .12), 6, (1, .5, .19), .02)
    cam = camera((.02, -1.05, .74), (0, .62, .26), 27, 5, 1.2); cam.data.clip_end = 2000


# ---------------------------------------------------------------- Celestial
def lake(lamps):
    sys.argv[sys.argv.index("--") + 1] = "x"; import night_pier as N; bpy.context.scene.render.film_transparent = True; N.hills([(.014, .024, .062), (.007, .013, .036), (.0025, .004, .012)]); grade([(0, (.030, .045, .11)), (.5, (.012, .020, .055)), (1, (.006, .010, .03))], 1.2); water("lake", (.004, .008, .016), .03, 1.7, .35, .10, .05); return N


def jetty():
    N = lake(5); P = [scanned("plank%d" % k, "dark_planks", .9 + .1 * k, t, .8, 1.3, 1.2, (.35, .7), .6, .004) for k, t in enumerate(((1, .80, .62), (.84, .64, .50), (1, .86, .68)))]; q = np.random.default_rng(6); H = .52
    for i in range(82): box("plank", (2.02 + q.uniform(-.03, .03), .118, .045), (q.uniform(-.012, .012), -3.4 + i * .132, H + q.uniform(-.004, .004)), P[int(q.integers(3))], .006, (q.uniform(-.4, .4), 0, q.uniform(-.35, .35)))
    for y in (-.2, 2.4, 5.0, 7.4):
        for s in (-1, 1): lathe("post", rounded([(0, -1.2), (.085, -1.2), (.080, .98), (.066, 1.0), (0, 1.0)], .01), P[0], 40).location = (s * 1.09, y, 0)
    for i in range(6):
        for s in (-1, 1): y = .5 + i * 1.28 + (.3 if s > 0 else 0); N.lantern(s * .80, y, H + .022, 20 * s + 11 * i, 1.0, 10)
    cloth("blanket", (0, 6.6, H + .024), (1.2, .9), .05, scanned("wl", "rough_linen", .3, (1, .92, .80), .6, 1.1, 1, (.85, .95), .5, .002), 4); area("moon", (-7, 3, 9), (0, 3, .5), (1, 1), 700, (.50, .64, 1)); cam = camera((0, -3.3, 1.95), (0, 6, 1.95), 25, None); cam.data.shift_y = .16; cam.data.clip_end = 5000; AFTER.append(lambda im: stars(im, .60))


def lanterns():
    """paper lanterns let go over the lake, one for each guest"""
    lake(0); q = np.random.default_rng(12); m, n, l, b = principled("rice", (.9, .5, .2), .9); tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], s.inputs[0]); r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0; r.inputs["From Max"].default_value = .95; r.inputs["To Min"].default_value = 5.5; r.inputs["To Max"].default_value = .75; l.new(s.outputs["Z"], r.inputs["Value"]); b.inputs["Emission Color"].default_value = (1, .40, .10, 1); z = noise(n, l, 5, 5, tc.outputs["Object"], .65, 1.15); k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; l.new(r.outputs[0], k.inputs[0]); l.new(z, k.inputs[1]); l.new(k.outputs[0], b.inputs["Emission Strength"])
    pos = [(-.75, 4.2, 2.35, 1), (1.05, 5.8, 3.7, 1), (-1.35, 7.5, 5.0, 1), (.35, 9, 2.2, .95)] + [(q.uniform(-1, 1) * (1.6 + y * .30), y, q.uniform(1.2, 2.2 + y * .62), 1) for y in q.uniform(10, 46, 46)]
    for x, y, z_, sc_ in pos:
        prof = [(.26, 0), (.31, .10), (.37, .34), (.39, .58), (.35, .80), (.22, .93), (.0001, .97)]; o = lathe("paper", rounded(prof, .05, 6), m, 48, 80); o.location = (x, y, z_); o.scale = (sc_,) * 3; o.rotation_euler = (q.normal(0, .07), q.normal(0, .07), q.uniform(0, 6))
        w = tube("hoop", [(.26 * math.cos(a), .26 * math.sin(a), 0) for a in np.linspace(0, 6.28, 40)][:-1], .006, principled("bamboo", (.12, .07, .03), .7)[0], True); w.parent = o
        if y < 12: f = ball((x, y, z_ + .07), .05, glow("fl", (1, .6, .22), 30), 12)
    cam = camera((0, -1.6, 1.5), (0, 12, 1.5), 24, 4, 7); cam.data.shift_y = .28; cam.data.clip_end = 5000; AFTER.append(lambda im: stars(im, .62, .8))


def jar():
    """a jar of small lights on the boards, one light for each guest"""
    bpy.context.scene.render.film_transparent = True; world((.02, .034, .09), 1.0); w = scanned("plank", "dark_planks", .55, (1, .82, .64), .8, 1.3, 1.2, (.35, .6), .6, .002)
    for i in range(12): box("pl", (.115, 2.2, .03), ((i - 5.5) * .120, .5, -.015), w, .004)
    gl = principled("jar", (.96, 1, .98), .015)[0]; b = gl.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.45
    lathe("jar", rounded([(0, 0), (.080, 0), (.092, .012), (.094, .17), (.082, .205), (.066, .218), (.066, .250), (.070, .254), (.064, .256), (.062, .218), (.078, .203), (.089, .170), (.087, .016), (0, .010)], .004), gl, 180).visible_shadow = False; cd = principled("cord", (.62, .48, .30), .85)[0]; [tube("cord", [(.0685 * math.cos(a), .0685 * math.sin(a), .226 + .006 * j) for a in np.linspace(0, 6.28, 80)][:-1], .003, cd, True) for j in range(4)]
    q = np.random.default_rng(3); f = glow("fly", (1, .50, .12), 60)
    for i in range(30): a, r, z = q.uniform(0, 6.28), .078 * q.uniform(0, 1) ** .5, q.uniform(.022, .195); ball((r * math.cos(a), r * math.sin(a), z), q.uniform(.0018, .0034), f, 10)
    for i in range(16): ball((q.uniform(-.34, .34), q.uniform(-.1, 1.0), q.uniform(.10, .70)), q.uniform(.0014, .0024), f, 10)
    P_ = point((0, 0, .10), 12, (1, .52, .16), .05); P_ = P_ or bpy.context.scene.collection.objects[-1]; P_.visible_camera = P_.visible_glossy = P_.visible_transmission = False; area("moon", (-1, 1.4, 1.6), (0, 0, .1), (.4, .4), 20, (.5, .66, 1)); camera((0, -.92, .17), (0, 0, .235), 42, 2.8, .92); AFTER.append(lambda im: stars(im, .85))


# ---------------------------------------------------------------- Palm Springs, hot
def motel():
    X.sky = lambda *a, **k: grade(HOT, .75); X.neon_(); [setattr(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", 3.4) for m in bpy.data.materials if m.name in ("pink", "warm", "blue")]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("pool")]; water("poolw", (.02, .04, .08), .02, 2.6, .45, .16, .06, -.18, -14, 1.4, 24); sun("low", 80, 5, 3.0, 3, (1, .35, .22)); area("pinkfill", (-3, -9, 5), (0, 3, 2), (6, 3), 70, (1, .30, .42))


def strip():
    """an ocean road after the rain: every sign twice"""
    grade(HOT, .55); q = np.random.default_rng(9); m, n, l, b = principled("road", (.018, .017, .022), .12); tc = n.new("ShaderNodeTexCoord"); r = noise(n, l, .7, 7, tc.outputs["Object"], .03, .42, .42, .60); l.new(r, b.inputs["Roughness"]); bump_from(n, l, b, noise(n, l, 160, 3, tc.outputs["Object"]), .12, .004); mesh("road", [(-60, -8, 0), (60, -8, 0), (60, 400, 0), (-60, 400, 0)], [(0, 1, 2, 3)], m, None, False); ln = principled("line", (.85, .55, .10), .5)[0]
    for i in range(2, 24): box("dash", (.13, 2.2, .004), (.0, -2 + i * 5, .002), ln, .001)
    P = [scanned("st%d" % k, "white_stucco", 2.2, c, 1, 1, 1, (.7, .9), .5, .004) for k, c in enumerate(((.95, .52, .48), (.40, .70, .70), (.95, .74, .46), (.80, .50, .72)))]; G = [glow("n%d" % k, c, s) for k, (c, s) in enumerate((((1, .05, .28), 9), ((.05, .75, 1), 7), ((1, .40, .08), 8), ((.62, .14, 1), 9)))]; dk = principled("dk", (.012, .016, .022), .8)[0]
    for s in (-1, 1):
        y = 3
        for i in range(8):
            w, d, h = q.uniform(7, 10), 10, q.uniform(7, 12); x = s * (6.2 + d / 2); c = P[(i + (s > 0) * 2) % 4]; g = G[(i * 2 + (s > 0)) % 4]; g2 = G[(i + 1 + (s > 0)) % 4]; box("hotel", (d, w - .5, h), (x, y + w / 2, h / 2), c, .35); fx = s * 6.16
            for z in np.arange(3.1, h - .6, 2.4):
                box("brow", (.75, w - .9, .14), (s * 5.95, y + w / 2, z), c, .05); tube("tb", [(s * 5.55, y + .5, z + .1), (s * 5.55, y + w - .9, z + .1)], .035, g)
                for j in range(4): box("win", (.05, 1.05, 1.2), (fx, y + 1.3 + j * (w - 2) / 3.4, z - 1.2), curtain(int(q.integers(9))), .01)
            box("fin", (1.1, .35, h * .55), (s * 5.65, y + w * .5, h * .80), c, .08); [tube("fn", [(s * 5.05, y + w * .5 + a, h * .55), (s * 5.05, y + w * .5 + a, h * 1.06)], .045, g2) for a in (-.12, .12)]; y += w
    for i in range(7):
        for s in (-1, 1): palm((s * 4.5, 4 + i * 8.5 + (s > 0) * 3, 0), q.uniform(7, 10), 2.3, dk, -s * .5, 20)
    sd = glow("sun", (1, .32, .08), 5); ball((0, 390, 34), 26, sd, 60); F = F_; script = next((F + k for k in ("yellowtail-400-normal.ttf", "newsreader-300-italic.ttf") if os.path.exists(F + k)), C.CORM_I)
    G[0] = glow("names", (1, .05, .26), 3.8)
    for k in (("Ana", -.55, 5.15), ("Boris", .35, 3.65)): neon(k[0], script, 1.75, (k[1], 7.5, k[2]), G[0], .028)
    neon("&", C.CORM_I, 1.0, (1.45, 7.5, 5.3), G[2], .022); tube("wire", [(-5.2, 7.6, 6.9), (0, 7.6, 6.55), (5.2, 7.6, 6.9)], .02, dk); [tube("w", [(x, 7.6, 6.6), (x, 7.6, 5.4)], .008, dk) for x in (-1.3, 1.2)]; area("sp", (0, 6.5, 4.6), (0, 0, 0), (3, 2), 160, (1, .08, .3)); cam = camera((-.5, -4.6, .62), (.1, 10, 3.6), 24, None); cam.data.clip_end = 1500


def sundown():
    """their names stand in the shallows, in front of an enormous sun"""
    grade(HOT, .8); water("bay", (.02, .015, .05), .03, 1.6, .22, .22, .07); dk = principled("dk", (.006, .006, .012), .9)[0]; m, n, l, b = principled("sunm", (0, 0, 0), 1); tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], s.inputs[0]); r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (1, .06, .16, 1); r.color_ramp.elements[0].position = .25; r.color_ramp.elements[1].color = (1, .55, .10, 1); r.color_ramp.elements[1].position = .95; l.new(s.outputs["Z"], r.inputs["Fac"]); l.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.5; o = ball((0, 900, 40), 165, m, 90)
    for x, y, h, r_, le in ((-3.1, 8, 7.4, 2.3, .9), (3.4, 10, 8.8, 2.5, -1.1), (-4.6, 15, 9.5, 2.5, .5), (5.6, 17, 8.4, 2.4, -.4), (-6.4, 24, 10, 2.6, .6)): palm((x, y, -.2), h, r_, dk, le, 24)
    for x, y, sx in ((-5.5, 14, 4.5), (6.0, 15, 4.0)): e = ball((x, y, -.35), 1, dk, 40); e.scale = (sx, 6, .6)
    F = F_; script = next((F + k for k in ("yellowtail-400-normal.ttf", "newsreader-300-italic.ttf") if os.path.exists(F + k)), C.CORM_I); pk, wm = glow("pink", (1, .05, .26), 3.6), glow("wh", (1, .55, .20), 3); neon("Ana", script, 1.7, (-.45, 5.5, 3.75), pk, .026); neon("&", C.CORM_I, .9, (1.05, 5.5, 3.95), wm, .02); neon("Boris", script, 1.7, (.1, 5.5, 2.35), pk, .026); [tube("pole", [(x, 5.6, -.3), (x, 5.6, z)], .022, dk) for x, z in ((-1.0, 4.4), (.95, 4.0))]; cam = camera((0, -3.4, .72), (0, 6, 2.25), 27, None); cam.data.clip_end = 3000


# ---------------------------------------------------------------- Riviera
def town(cx, cy, w, rise, n=620, seed=5):
    cy, w, rise = cy + 420, w * 3.2, rise * .85
    """a painted town going up its hill"""
    q = np.random.default_rng(seed); W = [principled("h%d" % k, c, .9)[0] for k, c in enumerate(((.86, .30, .16), (.92, .62, .30), (.93, .80, .60), (.88, .48, .36), (.95, .90, .80), (.80, .42, .20)))]; R = principled("roof", (.42, .12, .06), .9)[0]; wi = principled("wi", (.04, .10, .10), .5)[0]; gr = principled("tree", (.025, .07, .035), .95)[0]; hill, n_, l_, b_ = principled("hill", (.07, .13, .05), .95)
    tc = n_.new("ShaderNodeTexCoord"); v = noise(n_, l_, .035, 9, tc.outputs["Object"], 0, 1, .40, .62); rr = n_.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].color = (.018, .045, .018, 1); rr.color_ramp.elements[1].color = (.20, .17, .09, 1); l_.new(v, rr.inputs["Fac"]); l_.new(rr.outputs[0], b_.inputs["Base Color"]); bump_from(n_, l_, b_, noise(n_, l_, .09, 8, tc.outputs["Object"]), 1.0, 9)
    top = lambda x, t: -27 + rise * t * (.55 + .30 * math.sin(x * .017 + 1) + .15 * math.sin(x * .043)); k = 60; V = [(cx - w * 1.7 + 3.4 * w * i / k, cy + 220 * j / 20, -29 + rise * 2.5 * (j / 20) ** .9 * (.62 + .28 * math.sin(i * .19 + 2) + .12 * math.sin(i * .53)) * min(1, 7 * (.5 - abs(i / k - .5))) + 2.4 * math.sin(i * 1.3 + j)) for j in range(21) for i in range(k + 1)]; mesh("hillm", V, [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(20) for i in range(k)], hill, None, True)
    for m in W + [R, wi, gr, hill]:                                                 # the air between here and there
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.42, .60, .78, 1); b.inputs["Emission Strength"].default_value = .16
    B = {}
    def block(m, size, at): (a, b, c), (x, y, z) = size, at; V, F = B.setdefault(m.name, (m, [], []))[1:]; i = len(V); V += [(x + a / 2 * p, y + b / 2 * r, z + c / 2 * t) for p in (-1, 1) for r in (-1, 1) for t in (-1, 1)]; F += [tuple(i + k for k in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    for _ in range(n):
        t = q.uniform(0, 1) ** 1.9; x = cx + w * q.uniform(-1, 1) * (1 - .35 * t); y = cy + 150 * t; z = top(x, t); a, h = q.uniform(6, 10), q.uniform(8, 16); block(W[int(q.integers(6))], (a, 8, h), (x, y - 4, z + h / 2 - 2)); block(R, (a + .8, 8.8, .9), (x, y - 4, z + h - 1.8))
        for i in range(int(a // 2.6)):
            for j in range(int(h // 3.6)): block(wi, (.9, .1, 1.6), (x - a / 2 + 1.5 + i * 2.5, y - 8.05, z + 1.2 + j * 3.3))
        if q.random() < .35: e = ball((x + q.uniform(-6, 6), y - 9, z + 2), q.uniform(2, 3.6), gr, 12); e.scale = (1, 1, q.uniform(1, 2.4))
    for m, V, F in B.values(): mesh("town", V, F, m, None, False)


def bay(turn=32):
    import suitcase as R; day(turn, .62, (.86, 1.0, 1.14)); R.headland((.20, .33, .46)); return R
def riv(): sys.argv[sys.argv.index("--") + 1] = "x"


def deck():
    """the case goes to sea: varnished boards, a chrome rail, the town going by"""
    riv(); R = bay(); town(35, 330, 75, 78); sun("sun", 215, 36, 7.5, .5, (1, .86, .64)); w = scanned("teak", "walnut_veneer_02", 1.1, (1.15, .62, .32), .7, 1.0, 1, (.14, .26), .2, .001); w.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1; se = principled("seam", (.92, .86, .74), .6)[0]
    for i in range(17): box("bd", (.108, 3.2, .04), ((i - 8) * .118, .4, -.02), w, .003); box("sm", (.010, 3.2, .034), ((i - 8) * .118 + .059, .4, -.02), se, .001)
    ch = principled("chrome", (.85, .85, .86), .08, 1)[0]; tube("rail", [(-2, 1.25, .46), (2, 1.25, .46)], .016, ch); [tube("st", [(x, 1.25, 0), (x, 1.25, .46)], .012, ch) for x in (-1.0, -.33, .33, 1.0)]; box("lip", (4, .10, .09), (0, 1.62, .02), w, .02); R.case((-.02, .34, .131), 8, (.50, .07, .045)); R.boater((.14, .20, .236), (0, 3, 30)); cloth("towel", (-.52, -.25, .0), (.36, .55), .05, stripes((.96, .93, .85), (.05, .30, .46), 7), 5); load("Camera_01", (.52, -.22, .0), (0, 0, 200), 1.2); cam = camera((.0, -2.1, 1.02), (0, .9, .46), 31, 5.6, 2.3); cam.data.clip_end = 20000


def train():
    """a window seat on the coast line"""
    riv(); R = bay(); town(-20, 420, 80, 80); wd = scanned("wal", "walnut_veneer_02", .9, (1.1, .72, .46), .8, 1.1, 1, (.16, .3), .2, .001); wd.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .8; br = brass("br", (.86, .58, .26), .2); vel = scanned("vel", "velour_velvet", .5, (.75, .05, .06), .3, .9, 1, (.8, .95), .5, .002); W, z0, z1 = .56, .02, 1.36
    for a in ((3, .12, 1.0), (0, .04, z0 - .5)), ((3, .12, 1.2), (0, .04, z1 + .6)), ((1.6, .12, 3), (-W - .8, .04, .7)), ((1.6, .12, 3), (W + .8, .04, .7)): box("wall", *a, wd, .02)
    tube("fr", [(x, -.03, z) for x, z in ((-W, z0), (W, z0), (W, z1), (-W, z1))], .022, br, True); tube("mid", [(-W, -.02, 1.02), (W, -.02, 1.02)], .014, br); box("table", (.80, .46, .035), (0, -.26, -.10), wd, .012); cu = scanned("cur", "crepe_satin", .4, (.95, .76, .46), .3, 1.1, 1, (.5, .7), .4, .001)
    for s in (-1, 1): N_ = 90; V = [(s * (W + .16 - .30 * i / N_), -.075 + .022 * math.sin(i * .62), z) for i in range(N_) for z in (-.05, 1.5)]; mesh("curt", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N_ - 1)], cu, None, True, 180); box("seat", (.6, .7, .22), (s * .80, -.50, -.36), vel, .07); box("back", (.22, .7, .95), (s * 1.0, -.50, .10), vel, .08)
    lathe("lampb", rounded([(0, 0), (.055, 0), (.05, .012), (.012, .025), (.010, .20), (0, .20)], .003), br, 60).location = (-.28, -.20, -.08); sh = principled("shade", (.9, .5, .25), .9)[0]; sh.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .42, .14, 1); sh.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6; lathe("shade", [(.095, .13), (.055, .25), (.052, .25), (.092, .13)], sh, 80).location = (-.28, -.20, -.08); point((-.28, -.20, .10), 5, (1, .55, .25), .03); load("Camera_01", (.20, -.24, -.08), (0, 0, 215), .95); plate(-.02, -.33, -.082, .07, principled("ch", (.94, .92, .88), .15)[0]); lathe("cup", rounded([(0, 0), (.020, 0), (.036, .03), (.040, .05), (.037, .05), (.032, .03), (0, .006)], .002), principled("ch2", (.94, .92, .88), .15)[0], 60).location = (-.02, -.33, -.068)
    sun("sun", 78, 34, 6.5, .5, (1, .84, .60)); area("in", (0, -2.2, 1.6), (0, 0, .4), (1.6, 1.2), 34, (1, .86, .70)); cam = camera((.0, -2.0, .72), (0, 0, .56), 33, 5.6, 1.85); cam.data.clip_end = 20000


def balcony():
    """green shutters thrown open on the bay, breakfast outside"""
    riv(); R = bay(); town(-28, 300, 70, 82); sun("sun", 200, 40, 7.5, .5, (1, .84, .60)); wl = scanned("ochre", "yellow_plaster", 1.4, (1, .78, .52), .9, 1.1, 1, (.8, .95), .6, .004); g = principled("green", (.02, .17, .12), .4)[0]; ti = scanned("tiles", "terracotta_floor_tiles", 1.1, (1, .72, .55), .8, 1.1, 1, (.35, .6), .5, .003); ir = principled("iron", (.02, .022, .025), .45)[0]; W = .72
    for a in ((3, .3, 4), (-W - 1.5, 0, 1.2)), ((3, .3, 4), (W + 1.5, 0, 1.2)), ((6, .3, 1.4), (0, 0, 2.95)): box("wall", *a, wl, .015)
    box("floor", (8, 5, .06), (0, .3, -.03), ti, .003)
    for s in (-1, 1):
        a = math.radians(38); d = Vector((s * math.cos(a), math.sin(a), 0)); h0 = Vector((s * W, .16, 0)); box("sf", (.06, .05, 2.2), h0 + d * .03 + Vector((0, 0, 1.12)), g, .006, (0, 0, s * 38)); box("sf", (.06, .05, 2.2), h0 + d * .69 + Vector((0, 0, 1.12)), g, .006, (0, 0, s * 38)); [box("sr", (.70, .05, .07), h0 + d * .36 + Vector((0, 0, z)), g, .006, (0, 0, s * 38)) for z in (.06, 1.05, 2.19)]; [box("slat", (.62, .05, .010), h0 + d * .36 + Vector((0, 0, .13 + .052 * i)), g, .003, (38, 0, s * 38)) for i in range(40) if abs(.13 + .052 * i - 1.05) > .05]
    tube("hr", [(-2, 1.35, .98), (2, 1.35, .98)], .022, ir); tube("lr", [(-2, 1.35, .10), (2, 1.35, .10)], .014, ir); [tube("bar", [(x, 1.35, .10), (x, 1.35, .98)], .008, ir) for x in np.arange(-1.9, 1.95, .115)]
    st = scanned("stone", "Marble012", .8, (1, .98, .94), .8, 1.0, 1, (.1, .25), .2, .001); lathe("top", rounded([(0, .70), (.36, .70), (.36, .73), (0, .73)], .008), st, 120).location = (.06, .72, 0); tube("leg", [(.06, .72, 0), (.06, .72, .70)], .022, ir); ch = principled("china", (.94, .92, .88), .15)[0]; plate(-.10, .56, .732, .11, ch); [load("lemon", (.18 + .075 * i, .80 - .05 * (i % 2), .77), (20 * i, 0, 70 * i), 1.0) for i in range(3)]; lathe("cup", rounded([(0, 0), (.022, 0), (.040, .035), (.044, .06), (.041, .06), (.036, .035), (0, .006)], .002), ch, 60).location = (.18, .54, .732); R.boater((.12, .74, .735 + .001), (0, 0, 40)) if False else None; load("antique_ceramic_vase_01", (-.98, .95, 0), (0, 0, 30), 1.0); spray((-.98, .95, .30)); area("room", (0, -3, 1.8), (0, 0, 1.0), (2, 2), 70, (1, .88, .74)); cam = camera((0, -2.15, 1.42), (0, 1.0, 1.12), 27, 5.6, 2.8); cam.data.clip_end = 20000


if __name__ == "__main__":
    out = OUT; go = globals()[NAME]; reset(720, 1280, 140); bpy.context.scene.cycles.adaptive_threshold = .02; go(); F = os.path.join(out, NAME + ".png"); render_still(F); im = Image.open(F)
    for f in AFTER: im = f(im)
    im.convert("RGB").save(F); soften(F, .9 if NAME in ("motel", "strip", "sundown", "jetty", "lanterns", "jar", "dinner") else .4)
