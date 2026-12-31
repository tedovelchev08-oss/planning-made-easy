"""The Tide: a wave runs up the beach and draws back, and there are their names. The sand is rendered smooth: the page writes in it
itself (public/designs/_shared/sand.js), behind the water's edge as it goes out, so <scene>.json says where that edge is in every frame.
  blender -b --python-use-system-env -P tide_sand.py -- <scene> <out dir> [test] [f=a-b]
scenes: shore-tall | shore-wide   the film, looking out to sea; its last frame is the still
        gold- | blue- | night- | dawn- (tall | wide)   the same beach at another hour, the tide a little higher each time      lamp   a lantern on the sand, with only its own shadow       wash   the same wave from straight above
        tile   the dry sand, one repeat      edge   the sea's edge alone, with nothing under it      end   the page runs into the sea      shell | bottle | glass | stones | pebble   finds, with their shadows"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
from bpy_extras.object_utils import world_to_camera_view as wcv
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; FR = next((a[2:] for a in ARGS if a.startswith("f=")), None); N = 84; ONLY = "still" in ARGS


def damp():
    """dry sand, dark and shining where the water has been: `line` is how far it came"""
    m = scanned("sand", "coast_sand_01", .55, (1.0, .84, .66), 1.0, 1.25, 1.0, (.42, .75), .55, .0016); n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], s.inputs[0]); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 1.6; z.inputs["Detail"].default_value = 5; l.new(tc.outputs["Object"], z.inputs["Vector"])
    ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .30; l.new(z.outputs["Fac"], ad.inputs[0]); l.new(s.outputs["Y"], ad.inputs[2]); r = n.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; l.new(ad.outputs[0], r.inputs["Value"]); k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; l.new(r.outputs[0], k.inputs[0]); k.inputs[1].default_value = 1
    for sock, fn in (("Base Color", "c"), ("Roughness", "r")):
        src = b.inputs[sock].links[0].from_socket if b.inputs[sock].links else None
        if fn == "c": x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; l.new(k.outputs[0], x.inputs["Factor"]); l.new(src, x.inputs["A"]); x.inputs["B"].default_value = (.50, .43, .40, 1); l.new(x.outputs["Result"], b.inputs[sock])
        else: x = n.new("ShaderNodeMix"); l.new(k.outputs[0], x.inputs["Factor"]); (l.new(src, x.inputs["A"]) if src else None); x.inputs["B"].default_value = .17; l.new(x.outputs["Result"], b.inputs[sock])
    def at(line, strength): r.inputs["From Min"].default_value = line + .02; r.inputs["From Max"].default_value = line + .24; k.inputs[1].default_value = strength
    at(1.62, 1); return m, at


def sea(kx, ky, reach=34, wide=14, breaker=True, clear=False):
    """the sheet of water: a thin running edge of foam, lace behind it, a breaker further out. at(front, t, rush) bends the mesh"""
    wm, n, l, b = principled("sea", (.02, .10, .12), .05); b.inputs["IOR"].default_value = 1.33; an = n.new("ShaderNodeVertexColor"); an.layer_name = "foam"; sp = n.new("ShaderNodeSeparateColor"); l.new(an.outputs["Color"], sp.inputs[0]); po = n.new("ShaderNodeAttribute"); po.attribute_name = "flow"
    def math_(op, a, c=None, d=None, clamp=False):
        q = n.new("ShaderNodeMath"); q.operation = op; q.use_clamp = clamp
        for k_, v_ in enumerate((a, c, d)):
            if v_ is None: continue
            if isinstance(v_, (int, float)): q.inputs[k_].default_value = v_
            else: l.new(v_, q.inputs[k_])
        return q.outputs[0]
    wp = n.new("ShaderNodeTexNoise"); wp.inputs["Scale"].default_value = 5; wp.inputs["Detail"].default_value = 6; l.new(po.outputs["Vector"], wp.inputs["Vector"]); mv = n.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY_ADD"; l.new(wp.outputs["Color"], mv.inputs[0]); mv.inputs[1].default_value = (.16, .16, 0); l.new(po.outputs["Vector"], mv.inputs[2]); lace = None
    for sc_, w_ in ((7, .9), (19, .60), (47, .42), (110, .22)):                                                  # froth: bubbles pull it into nets, small ones inside large ones
        v = n.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.voronoi_dimensions = "2D"; v.inputs["Scale"].default_value = sc_; l.new(mv.outputs[0], v.inputs["Vector"]); w = math_("SUBTRACT", w_, math_("MULTIPLY", v.outputs["Distance"], 3.2 * w_ if sc_ < 10 else 2.2 * w_)); lace = w if lace is None else math_("ADD", lace, w)
    foam = math_("MULTIPLY", math_("SUBTRACT", math_("ADD", math_("MULTIPLY", lace, .60), math_("MULTIPLY", sp.outputs["Red"], 1.05)), 1.10), 2.6, clamp=True); foam = math_("MULTIPLY", foam, math_("MULTIPLY", sp.outputs["Red"], 3.0, clamp=True))
    dp = n.new("ShaderNodeMix"); dp.data_type = "RGBA"; l.new(sp.outputs["Green"], dp.inputs["Factor"]); dp.inputs["A"].default_value = (.93, .86, .76, 1); dp.inputs["B"].default_value = (.0, .30, .31, 1) if clear else (.09, .22, .23, 1); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(foam, mx.inputs["Factor"]); l.new(dp.outputs["Result"], mx.inputs["A"]); mx.inputs["B"].default_value = (1.0, .97, .90, 1) if clear else (.96, .94, .91, 1); l.new(mx.outputs["Result"], b.inputs["Base Color"])
    l.new(math_("MULTIPLY", math_("SUBTRACT", 1.0, foam, clamp=True), math_("SUBTRACT", .97, math_("MULTIPLY", sp.outputs["Green"], .62 if clear else .30))), b.inputs["Transmission Weight"]); l.new(math_("MULTIPLY_ADD", foam, .8, .04), b.inputs["Roughness"]); bump_from(n, l, b, foam, .5, .006)
    if clear:                                                                       # daylight comes back out of deep clear water: it has a colour of its own, not only the sky's
        b.inputs["IOR"].default_value = 1.17; b.inputs["Specular IOR Level"].default_value = .5; b.inputs["Emission Color"].default_value = (.0, .40, .40, 1); l.new(math_("MULTIPLY", math_("SUBTRACT", 1.0, foam, clamp=True), math_("MULTIPLY", sp.outputs["Green"], .17)), b.inputs["Emission Strength"])
    u, vv = np.linspace(-1, 1, kx), np.linspace(0, 1, ky); gx, gv = np.meshgrid(u, vv); gx = wide * (.22 * gx + .78 * gx ** 3); away = gv ** 2.6 * reach; NZ = [smooth_noise((ky, kx), s_, k) for s_, k in ((9, 21), (9, 31), (3, 22), (3, 32), (1.1, 23), (5, 30))]; i = np.arange(kx * ky).reshape(ky, kx); Fc = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    o = mesh("sea", np.zeros((kx * ky, 3)).tolist(), Fc.tolist(), wm, None, True, 180); ca = o.data.color_attributes.new("foam", "FLOAT_COLOR", "POINT"); fl = o.data.attributes.new("flow", "FLOAT_VECTOR", "POINT"); o.visible_shadow = False
    def at(front, t, rush):
        ed = front + .10 * np.sin(gx * 1.7 + 1 + .5 * t) + .05 * np.sin(gx * 4.3 - .9 * t) + .02 * np.sin(gx * 11 + 2 + t); gy = ed + away; dist = away; w = .5 - .5 * math.cos(math.pi * min(1, max(0, t / 4.2))); nz = (NZ[0] * (1 - w) + NZ[1] * w) / math.sqrt(w * w + (1 - w) ** 2); nf = (NZ[2] * (1 - w) + NZ[3] * w) / math.sqrt(w * w + (1 - w) ** 2); fz = NZ[4]
        patch = np.clip(.62 + .34 * nz + .16 * nf, 0, 1); edge = np.exp(-(dist / (.035 + .10 * rush)) ** 2); foam = np.clip(np.maximum(edge * 1.0, np.clip(.42 + .62 * patch, 0, 1) * np.exp(-dist / (1.5 + 1.6 * rush)) * (.92 + .10 * rush)), 0, 1); br = np.exp(-((gy - 5.25 + .5 * rush - .3 * np.sin(gx * .7)) / .32) ** 2) * (1 if breaker else 0); foam = np.clip(foam + br * np.clip(.35 + .7 * nz + .6 * nf + .3 * fz, 0, 1.2), 0, 1); deep = np.clip((dist - .15) / 1.9, 0, 1) ** .8
        hz = -.055 * np.clip(gy - 1.5, 0, 1.6) ** 1.2 + (.012 + .012 * rush) * np.clip(dist / .03, 0, 1) + .022 * np.clip(dist / .5, 0, 1) + .012 * foam * np.clip(nf * .5 + .7, 0, 1.5) + br * .22 + .02 * np.sin(gy * 2.6 + .6 * np.sin(gx) + 1.4 * t) * np.clip((gy - 1.6) / 2, 0, 1) + .008 * NZ[5] * np.clip(dist, 0, 1)
        o.data.vertices.foreach_set("co", np.stack([gx.ravel(), gy.ravel(), hz.ravel()], 1).astype(np.float32).ravel()); q = foam.ravel(); ca.data.foreach_set("color", np.stack([q, deep.ravel(), q, np.ones_like(q)], -1).astype(np.float32).ravel()); fl.data.foreach_set("vector", np.stack([gx.ravel(), (away * .72 + .04 * t).ravel(), 0 * q], -1).astype(np.float32).ravel()); o.data.update()
    return at


def run(i, rest, far):
    """the wave's edge in frame i, the furthest it has been, and how hard it is running: up quickly, a breath, and slowly out"""
    t = i / (N - 1); up, hold = .36, .42
    s = lambda x: x * x * (3 - 2 * x)
    k = 1 - (1 - t / up) ** 2.2 if t < up else 1 if t < hold else 1 - s((t - hold) / (1 - hold)); front = rest + (far - rest) * k
    return front, (front if t < up else far), (max(0, 1 - t / up) * .8 + .2 if t < up else .2 * (1 - t))


def film(at, wet, rest, far, cam):
    sc = bpy.context.scene; f = lambda y: round(1 - wcv(sc, cam, Vector((0, y, 0))).y, 4); json.dump(dict(line=[f(run(i, rest, far)[0]) for i in range(N)], **EXTRA), open(os.path.join(OUT, NAME + ".json"), "w"))
    def go(i): fr, most, rush = run(i, rest, far); at(fr, i / 20, rush); wet(most, 1 - .22 * max(0, i / N - .42))
    still = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png")
    if TEST:
        for i in (14, 30, 55, N - 1): go(i); p = still.replace(".png", "-%02d.png" % i); render_still(p); soften(p, .5)
        return
    if not os.path.exists(still.replace(".png", ".jpg")): go(N - 1); render_still(still); soften(still, .5)
    if ONLY: return
    d = os.path.join(OUT, NAME); os.makedirs(d, exist_ok=True); a, b = map(int, FR.split("-")) if FR else (0, N - 1); sc.cycles.samples = 64; sc.cycles.adaptive_threshold = .025
    for i in range(a, b + 1):
        p = os.path.join(d, "%03d.png" % i)
        if os.path.exists(p.replace(".png", ".jpg")): continue
        go(i); render_still(p); soften(p, .5); os.remove(p)


def ground(x0, x1, y0, y1, nx, ny, m, rough=1):
    g = nx / 700; yy, xx = np.mgrid[0:ny, 0:nx]; y = y1 - yy / (ny - 1) * (y1 - y0); x = x0 + xx / (nx - 1) * (x1 - x0); z = rough * (.0022 * smooth_noise((ny, nx), 26 * g, 9) + .0010 * smooth_noise((ny, nx), 7 * g, 10) + .0006 * smooth_noise((ny, nx), 1.6, 12)) - .055 * np.clip(y - 1.5, 0, 9) ** 1.2; i = np.arange(nx * ny).reshape(ny, nx); mesh("sand", np.stack([x.ravel(), y.ravel(), z.ravel()], 1).tolist(), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4).tolist(), m, None, True, 180)


def glory(el, disc=1.35):
    """a clear evening: turquoise above, gold along the sea, long thin clouds, and a great sun `el` degrees up"""
    w = bpy.context.scene.world; n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]; S = Vector((0, math.cos(math.radians(el)), math.sin(math.radians(el)))); tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0])
    def op(k, a, b=None, c=None, clamp=False):
        q = n.new("ShaderNodeMath"); q.operation = k; q.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: l.new(v, q.inputs[i])
        return q.outputs[0]
    ra = n.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; stops = ((0, (1.15, .46, .13)), (.05, (1.15, .58, .24)), (.11, (.98, .66, .44)), (.19, (.36, .64, .70)), (.30, (.13, .48, .64)), (1, (.05, .26, .52)))
    while len(e) < len(stops): e.new(.5)
    for x, (q, c) in zip(e, stops): x.position = q; x.color = (*c, 1)
    l.new(sp.outputs["Z"], ra.inputs["Fac"]); dt = n.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; l.new(tc.outputs["Generated"], dt.inputs[0]); dt.inputs[1].default_value = S; d = op("MAXIMUM", dt.outputs["Value"], 0.0)
    cm = n.new("ShaderNodeCombineXYZ"); l.new(op("MULTIPLY", sp.outputs["X"], 2.6), cm.inputs[0]); l.new(op("MULTIPLY_ADD", sp.outputs["Z"], 24.0, op("MULTIPLY", sp.outputs["X"], 1.6)), cm.inputs[1]); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 1.5; z.inputs["Detail"].default_value = 9; z.inputs["Distortion"].default_value = .5; l.new(cm.outputs[0], z.inputs["Vector"])
    cloud = op("MULTIPLY", op("MULTIPLY", op("SUBTRACT", z.outputs["Fac"], .46), 5.0, None, True), op("MULTIPLY", sp.outputs["Z"], 14.0, None, True))
    col = ra.outputs["Color"]
    def add(k, c, fac):
        nonlocal col
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = k; x.clamp_factor = False; x.clamp_result = False; l.new(fac, x.inputs["Factor"]); l.new(col, x.inputs["A"]); x.inputs["B"].default_value = (*c, 1); col = x.outputs["Result"]
    add("MIX", (1.5, .66, .36), op("MULTIPLY", cloud, .75)); add("ADD", (1, .44, .10), op("MULTIPLY", op("POWER", d, 22), .65)); add("ADD", (1, .56, .14), op("MULTIPLY", op("POWER", d, 180), 2.0)); add("ADD", (1, .66, .22), op("MULTIPLY", op("POWER", d, 1500), 5))
    a = math.cos(math.radians(disc)); add("ADD", (1, .74, .32), op("MULTIPLY", op("DIVIDE", op("SUBTRACT", d, a), (1 - a) * .25, None, True), 46.0)); l.new(col, bg.inputs["Color"]); bg.inputs["Strength"].default_value = .95


def shore(kind):
    glory(5.6 if kind == "tall" else 4.6); m, wet = damp(); X = 1.9 if kind == "tall" else 3.6; k = X / 1.9; ground(-X, X, -.6, 3.1, int((900 if TEST else 1500) * k), 800 if TEST else 1350, m); at = sea(int((700 if TEST else 1300) * min(k, 1.5)), 560 if TEST else 950, wide=14 if kind == "tall" else 34, clear=True)
    if kind == "tall": load("lambis_shell", (.60, .33, .004), (8, -6, 130), 1.25)
    else: load("lambis_shell", (1.28, .62, .004), (8, -6, 130), 1.5)
    sm = principled("peb", (.62, .52, .44), .5)[0]
    for _ in range(60): p = (rng.uniform(-1.8, 1.8), rng.uniform(-.3, .32)); e = ball((*p, .001), rng.uniform(.002, .006), sm, 12); e.scale = (1, .75, .5)
    sun("sun", 90.5, 15, 13, .8, (1, .70, .42)).visible_glossy = False; area("fill", (0, -1.5, 2.2), (0, 1, 0), (2, 2), 42, (1, .90, .80)); r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990); cam = camera((0, -1.30, .98), (0, 1.05, .35), 24, 8, 2.0)
    else: cam = camera((0, -1.02, .98), (0, .95, .19), 27, 8, 1.7)
    cam.data.clip_end = 2000; bpy.context.view_layer.update(); f = lambda x, y: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(wcv(bpy.context.scene, cam, Vector((x, y, 0)))); EXTRA.update(names=[f(-.72, 1.50), f(.72, 1.50), f(.72, .22), f(-.72, .22)]); film(at, wet, 1.62, -.62, cam)


def lantern(at, turn, size=1.0, watts=2.2):
    load("wooden_lantern_01", (*at, .002), (0, 0, turn), size); point((at[0], at[1], .10 * size), watts, (1, .46, .15), .02); point((at[0], at[1] - .03, .22 * size), watts * 1.4, (1, .50, .19), .03)


HOURS = {                                     # sky, its strength, turn, tint;   the sun or moon: azimuth, height, strength, softness, colour;   fill;   where the water stops;   lanterns
    "gold": (("spiaggia_di_mondello", .80, 40, (1.25, .96, .70)), (68, 15, 9.0, .8, (1, .60, .28)), 14, 1.95, 0),
    "blue": (("qwantani_dusk_2_puresky", .55, 90, (.72, .78, 1.15)), (95, 9, .7, 6, (1, .52, .50)), 5, 1.36, 1.6),
    "night": (("qwantani_moonrise_puresky", .16, 90, (.40, .58, 1.2)), (84, 26, 1.1, 5, (.55, .70, 1)), 2, 1.10, 1.5),
    "dawn": (("qwantani_dusk_2_puresky", 1.3, 90, (1.15, .92, .90)), (90, 7, 3.2, 1.5, (1, .60, .44)), 12, 1.62, 0)}


def hour(which, kind):
    """time passes on the same beach: only the light, the tide and the lanterns change"""
    (h, st, turn, tint), (az, el, pw, soft, col), fill, line, lit = HOURS[which]; sky(h, st, turn, True, tint); m, wet = damp(); ground(-1.9, 1.9, -.6, 3.1, 900 if TEST else 1500, 800 if TEST else 1350, m); mesh("far", [(-30, -2, -.012), (-1.85, -2, -.012), (-1.85, 3.4, -.13), (-30, 3.4, -.13), (1.85, -2, -.012), (30, -2, -.012), (30, 3.4, -.13), (1.85, 3.4, -.13)], [(0, 1, 2, 3), (4, 5, 6, 7)], m, None, False); at = sea(700 if TEST else 1300, 560 if TEST else 950)
    sun("sun", az, el, pw, soft, col).visible_glossy = which == "night"; area("fill", (0, -1.5, 2.2), (0, 1, 0), (2, 2), fill, (.72, .80, 1)); r = bpy.context.scene.render
    if lit:
        for x, y, t, q in (((-.50, .86, 20, .62), (.56, .70, -35, .74), (.36, 1.02, 60, .5)) if kind == "tall" else ((-1.15, .80, 20, .7), (1.10, .62, -35, .8), (.86, 1.0, 60, .55), (-.86, 1.06, 5, .5))): lantern((x, y), t, q, 2.2 * lit)
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990); cam = camera((0, -1.30, .98), (0, 1.05, .10), 30, 8, 2.0)
    else: cam = camera((0, -1.02, .98), (0, .95, .06), 27, 8, 1.7)
    cam.data.clip_end = 2000; wet(line - .42, .9); at(line, {"gold": 1.1, "blue": 2.3, "night": 3.1, "dawn": 4.0}[which], .12); F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F)
    if which == "night": stars(F)
    soften(F, .7)


def stars(F):
    """the sky over the sea, once it is dark enough"""
    im = Image.open(F).convert("RGB"); W, H = im.size; a = np.asarray(im, np.float32); q = np.random.default_rng(8); hz = H * (.155 if H > W else .15); s = np.zeros((H, W), np.float32)
    for _ in range(420 if H > W else 700): x, y = q.uniform(0, W), hz * q.uniform(0, 1) ** 1.25; s[int(y), int(x)] += (1 - y / hz) ** .6 * q.uniform(.1, 1) ** 4 * 2600 * (W / 1080) ** 2
    Image.fromarray(np.clip(a + (gaussian_filter(s, 1.1) + gaussian_filter(s, 3) * .5)[..., None] * (.9, .95, 1), 0, 255).astype(np.uint8)).save(F)


def lamp():
    """a lantern to stand on the page's own sand; the page lights the sand round it"""
    world((.10, .14, .26), .5); r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (400, 500) if TEST else (800, 1000); lantern((0, 0), 28, 1.0, 3.0); area("moon", (-2, -1, 3), (0, 0, .2), (1, 1), 40, (.55, .68, 1)); camera((0, -1.6, 1.25), (0, 0, .19), 95, None); render_still(os.path.join(OUT, "lamp" + ("-test" if TEST else "") + ".png"))


def above(w, h, H): r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h); c = camera((0, 0, 6), (0, .0001, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = H * max(w, h) / h; c.rotation_euler = (0, 0, 0); c.constraints.clear(); return c
def light(up=17): sky("ivy_beach_dusk", .55, 57.6, False, (1.10, .86, .72)); sun("sun", 90.5, up, 4.2 if up < 20 else 3.0, 1.2 if up < 20 else 3, (1, .62, .38)); area("fill", (0, -1.5, 3), (0, 0, 0), (3, 3), 60, (.80, .84, 1))


def wash(): light(); m, wet = damp(); wet(9, 0); ground(-1.3, 1.3, -1.3, 1.3, 700 if TEST else 1300, 700 if TEST else 1300, m); at = sea(700 if TEST else 1200, 560 if TEST else 900, 30, 9, False, clear=True); cam = above(1080, 1080, 1.65); film(at, wet, 1.15, -1.25, cam)
def tile(): light(); m, wet = damp(); wet(9, 0); mesh("g", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], m, None, False); above(1100, 1100, 1.10); render_still(os.path.join(OUT, "tile.png"))
def edge(): light(); bpy.context.scene.render.film_transparent = True; at = sea(900, 700, 30, 9, False); above(1800, 420, .60); at(-.16, 2.2, .75); F = os.path.join(OUT, "edge.png"); render_still(F)


def end():
    """where the page ends: the sand runs down into the sea"""
    light(); m, wet = damp(); wet(.02, 1); ground(-1.6, 1.6, -1.3, 1.3, 1500, 1300, m); at = sea(1500, 1000, 30, 9, False); c = above(1440, 1300, 1.9); c.location = (0, .35, 6); at(.02, 2.6, .45); render_still(os.path.join(OUT, "end.png"))


def find(what):
    """something the tide left, seen from above and a little in front, with its own shadow and nothing else"""
    light(46); r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (400, 400) if TEST else (900, 900); g = mesh("catch", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], principled("c", (.6, .45, .33), .9)[0], None, False); g.is_shadow_catcher = True; H = .5
    if what == "shell": load("lambis_shell", (0, 0, .004), (8, -6, 130), 1.6); H = .34
    elif what == "pebble":
        e = ball((0, 0, .012), .1, principled("stone", (.72, .66, .58), .42)[0], 96); e.scale = (1, .40, .13)
        for v in e.data.vertices: q = v.co / .1; v.co = [math.copysign(abs(c) ** k, c) * .1 for c, k in zip(q, (.88, .88, 1))]
        t = e.data.materials[0].node_tree; z = t.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 60; z.inputs["Detail"].default_value = 9; tc = t.nodes.new("ShaderNodeTexCoord"); t.links.new(tc.outputs["Object"], z.inputs["Vector"]); mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = .78; mr.inputs["To Max"].default_value = 1.06; t.links.new(z.outputs["Fac"], mr.inputs["Value"]); hs = t.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value = (.72, .66, .58, 1); t.links.new(mr.outputs[0], hs.inputs["Value"]); t.links.new(hs.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"]); r.resolution_x, r.resolution_y = (600, 300) if TEST else (1200, 600); H = .27; dm = e.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("tp", "CLOUDS"); tx.noise_scale = .12; dm.texture = tx; dm.strength = .012
    elif what == "bottle":
        import six_scenes as X
        outer = [(0, 0), (.036, 0), (.040, .006), (.040, .150), (.036, .172), (.018, .196), (.0142, .210), (.0142, .240), (.0165, .242), (.0165, .250), (.0130, .251)]; ins = [(.0100, .248), (.0100, .212), (.0135, .195), (.030, .170), (.0355, .150), (.0355, .010), (0, .008)]; gl = principled("bg", (.80, .95, .90), .03)[0]; b = gl.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.47; P = [lathe("bottle", rounded(outer, .003) + rounded(ins, .003), gl, 160), lathe("cork", rounded([(0, .226), (.0098, .226), (.0108, .262), (0, .263)], .0015), principled("cork", (.42, .24, .12), .85)[0], 60), lathe("roll", [(0, .02), (.017, .02), (.0172, .165), (.0165, .165), (.0163, .022)], scanned("paper", "Paper003", .2, (1, .90, .72), .8, 1, 1, (.8, .95), .3, .0004), 90), lathe("tie", rounded([(.0176, .088), (.0186, .089), (.0186, .095), (.0176, .096)], .0004), principled("tie", (.55, .06, .05), .6)[0], 60)]
        from mathutils import Matrix as Mx; M = Mx.Translation((-.10, -.045, .040)) @ Mx.Rotation(math.radians(24), 4, "Z") @ Mx.Rotation(math.radians(90), 4, "Y")
        for o in P: o.matrix_world = M @ o.matrix_world
        P[0].visible_shadow = "shade" in ARGS                                                             # render it both ways (the second saved as bottle-shade.png): clear paper from one, the glass's own shadow from the other
        H = .34
    else:
        for i in range(5 if what == "glass" else 4):
            a = i * 2.4 + .4; d = .030 * math.sqrt(i) * 1.3; e = ball((d * math.cos(a), d * math.sin(a), .008), .021 - .0022 * i, principled("p%d" % i, ((.10, .52, .46), (.30, .62, .30), (.10, .36, .60), (.66, .80, .76), (.72, .36, .06))[i] if what == "glass" else ((.36, .31, .27), (.10, .095, .10), (.50, .36, .27), (.22, .17, .15))[i], .42 if what == "glass" else .55)[0], 48); e.scale = (1.25, .85, .42); e.rotation_euler = (.1, .08, a * 1.7); dm = e.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("t%d" % i, "CLOUDS"); tx.noise_scale = .03; dm.texture = tx; dm.strength = .006
            if what == "glass": b = e.data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = .8; b.inputs["IOR"].default_value = 1.45
        H = .20
    c = camera((0, -1.1, 2.2), (0, 0, .01), 36 * 2.46 / H, None); render_still(os.path.join(OUT, what + ("-test" if TEST else "") + ".png"))


if __name__ == "__main__":
    EXTRA = {}; reset(540, 960, 48) if TEST else reset(1080, 1920, 320); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .04 if TEST else .01; k, _, v = NAME.partition("-")
    {"shore": lambda: shore(v), "wash": wash, "tile": tile, "edge": edge, "end": end, "lamp": lamp, **{q: (lambda q=q: hour(q, v)) for q in HOURS}}.get(k, lambda: find(NAME))()
