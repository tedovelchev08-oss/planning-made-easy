"""The Crossing: the captain's desk. The page's own objects, built with the pieces of six_scenes.py.
  blender -b --python-use-system-env -P crossing.py -- <desk|seal|compass|needle|lens|dividers|pin> <out> [wide] [test] [one|at=n] [bare] [f=a-b] [s=n]
desk: the lantern catches, the compass opens, its needle settles and the camera draws back over the chart, 96 frames. The
names are left off: the page writes them (desk-<shape>.json says where). seal: a folded letter, molten wax, and the stamp
that presses it, 54 frames (bare: only the letter). The rest are the page's small parts, seen from straight above."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import six_scenes as S
from six_scenes import *
from bpy_extras.object_utils import world_to_camera_view

S.PLAIN = True; WIDE = "wide" in A; ONE = "one" in A; BARE = "bare" in A; AT = next((int(a[3:]) for a in A if a.startswith("at=")), None)


def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def soft(t): t = min(1, max(0, t)); return t ** 3 * (t * (6 * t - 15) + 10)


def polish(gain, sat=1.0):
    """the scanned compass is nearly black under a candle: the same picture, developed brighter"""
    for m in bpy.data.materials:
        if not m.name.startswith("seadogs_compass"): continue
        n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); s = b.inputs["Base Color"]
        if not s.links: continue
        g = n.new("ShaderNodeGamma"); g.inputs["Gamma"].default_value = .86; h = n.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = gain; h.inputs["Saturation"].default_value = sat; l.new(s.links[0].from_socket, g.inputs["Color"]); l.new(g.outputs[0], h.inputs["Color"]); l.new(h.outputs[0], s); t = b.inputs["Metallic"]; [l.remove(x) for x in list(t.links)]; t.default_value = .72; b.inputs["Coat Weight"].default_value = .25; b.inputs["Coat Roughness"].default_value = .3


def part(got, k): return next((o for n, o in got.items() if (k and k in n) or (not k and "lid" not in n and "needle" not in n)), None)


def height(x, y, W=.42, H=.546):
    z = .0017
    for dd, amp in ((W / 2 - x, .020), (x + W / 2, .012), (H / 2 - y, .030), (y + H / 2, .016)): z = z + amp * np.exp(-np.clip(dd, 0, None) / .022) * (1 + .35 * np.sin(9 * (x + y)))
    for fy in (-.09, .09): z = z + .0012 * np.exp(-np.abs(y - fy) / .004)
    return z


def chart(name="chart", crop=None):
    W, H = .42, .546; n, k = 160, 208; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); x, y = (u - .5) * W, (v - .5) * H; z = height(x, y) + .0011 * np.clip(smooth_noise((k, n), 26, 2), -1, 2)
    uv = [c for j in range(k - 1) for i in range(n - 1) for c in ((u[j, i], v[j, i]), (u[j, i + 1], v[j, i]), (u[j + 1, i + 1], v[j + 1, i]), (u[j + 1, i], v[j + 1, i]))]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    pm = printed("chart", picture("chart", chart_picture()), None, None, (.72, .9), .16, .06, 900); c = mesh("chart", np.c_[x.ravel(), y.ravel(), z.ravel()].tolist(), F, pm, uv, True, 80); c.modifiers.new("s", "SOLIDIFY").thickness = .00025; c.rotation_euler[2] = math.radians(4); c.location = (0, .13, 0); bpy.context.view_layer.update(); return c


def oak(): return ground(scanned("oak", "wood_table_worn", .9, (.62, .46, .34), 1, .55, 1.15, (.38, .62), .5, .0012, rot=(0, 0, 90)), 4)


def shoot(tag, n, pose, moving, shutter=.45):
    """the whole film, one frame (at=), or its last (one)"""
    sc = bpy.context.scene
    if ONE or AT is not None: pose(n - 1 if ONE else AT); F = os.path.join(OUT, tag + ("" if ONE else "-at%d" % AT) + ".png"); render_still(F); return finish(F)
    d = os.path.join(OUT, tag + ("-test" if TEST else "")); os.makedirs(d, exist_ok=True); a, b = [int(v) for v in next((q[2:] for q in A if q.startswith("f=")), "0-%d" % n).split("-")]; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = shutter
    for f in range(a, b, next((int(q[2:]) for q in A if q.startswith("s=")), 1)):
        for g in (f - 1, f, f + 1):
            pose(g)
            for o in moving: o.keyframe_insert("location", frame=g); o.keyframe_insert("rotation_euler", frame=g)
        pose(f); sc.frame_set(f); F = os.path.join(d, "%03d.png" % f); render_still(F); finish(F)


def desk():
    sc = bpy.context.scene; N = 96; sky("fireplace", .10, 90, True, (1, .74, .5)); oak(); c = chart()
    e, got = load("seadogs_compass", (.034, -.052, .0030), (0, 0, 336), 1.12); polish(2.5, 1.05); shut = 0.0; lid, needle = part(got, "lid"), part(got, "needle"); wide_open = lid.rotation_euler[0]; print("LID", [math.degrees(v) for v in lid.rotation_euler]); load("magnifying_glass_01", (.185, .235, .012), (90, 0, 150), .62)
    load("wooden_lantern_01", (-.085, .425, .004), (0, 0, 24), .46); ball((-.085, .425, .068), .0001, glow("x", (1, 1, 1), 0), 8); tallow = glow("tallow", (1, .42, .12), 1.2); lathe("candle", rounded([(.0001, .012), (.016, .012), (.016, .050), (.0001, .050)], .002), tallow, 40).location = (-.080, .412, 0)
    fm = glow("flame", (1, .50, .16), 160); flame = lathe("flame", [(.0001, 0), (.0030, .003), (.0046, .009), (.0040, .016), (.0018, .026), (.0001, .034)], fm, 24); flame.location = (-.080, .412, .052); point((-.085, .425, .075), 7, (1, .54, .22), .008); load("book_encyclopedia_set_01", (.145, .47, .012), (0, 90, 78), 1, ["book17", "book15"])
    dust((-.2, .2, -.1, .1), .0030, 160); area("lamplight", (-.34, .40, .42), (.02, .04, 0), (.10, .10), 4.6, (1, .62, .30)); area("soft", (-.1, -.55, .5), (0, 0, 0), (.3, .2), 2.4, (1, .82, .62)); lamp("brassy", (-.20, -.20, .34), (.036, -.045, .012), 5.2, (1, .74, .44), .02, 26, 1)
    warm = [(o.data, o.data.energy) for o in sc.objects if o.type == "LIGHT"]; area("window", (.55, .10, .50), (0, .06, 0), (.12, .4), 4.2, (.62, .74, 1)); em = [(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], k) for m, k in ((fm, 160), (tallow, 1.2))]
    end, look_ = (Vector((.030, -.345, .300)), Vector((-.006, .088, .020))) if not WIDE else (Vector((.012, -.290, .285)), Vector((.0, .092, .010))); near, close = Vector((.105, -.205, .098)), Vector((.034, -.046, .020)); cam = camera(end, look_, 26 if WIDE else 38, 9.0, .43); f1 = cam.data.lens

    def pose(f):
        t = soft((f - 26) / (N - 30)); s = 0 if f < 3 else .7 if f < 5 else .2 if f < 7 else .45 + .55 * ease((f - 7) / 16); s *= 1 + .035 * math.sin(f * .9) * math.sin(f * .37)
        for L, k in warm: L.energy = k * max(.004, s)
        for k, v in em: k.default_value = v * s
        lid.rotation_euler[0] = shut + (wide_open - shut) * (soft((f - 13) / 30) + .03 * math.exp(-max(0, f - 43) / 5) * math.sin(max(0, f - 43) * .55)); q = max(0, N - 4 - f) / N; needle.rotation_euler[2] = math.radians(28 + 760 * q ** 3 + 34 * math.sin((f - N) * .24) * q ** 1.2)
        p = near.lerp(end, t); p.z += .05 * math.sin(math.pi * t); a = close.lerp(look_, soft((f - 32) / (N - 38))); cam.location = p; cam.rotation_euler = (a - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = f1 + (46 if not WIDE else 34) * (1 - t) * .55; d = (Vector((.034, -.046, .02)) - p).length; cam.data.dof.focus_distance = d + (.43 - d) * t; cam.data.dof.aperture_fstop = 5 + 4 * t
    tag = "desk-" + ("wide" if WIDE else "tall"); pose(N - 1); bpy.context.view_layer.update(); W, H = .42, .546; where = []
    for u, v in ((.10, .895), (.90, .895), (.90, .575), (.10, .575)): x, y = (u - .5) * W, (v - .5) * H; w = c.matrix_world @ Vector((x, y, float(height(x, y)))); q = world_to_camera_view(sc, cam, w); where.append([round(q.x, 5), round(1 - q.y, 5)])
    json.dump(where, open(os.path.join(OUT, tag + ".json"), "w")); print("CORNERS", where); shoot(tag, N, pose, [cam, lid, needle])


def anchor(n):
    im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im); c, u = n / 2, n / 2.55; w = int(u * .15); P = lambda x, y: (c + x * u, c - y * u)
    d.ellipse((*P(-.13, .74), *P(.13, .48)), outline=255, width=int(w * .75)); d.line((*P(0, .50), *P(0, -.55)), fill=255, width=w); d.line((*P(-.30, .30), *P(.30, .30)), fill=255, width=w)
    for x in (-.30, .30): d.ellipse((*P(x - .07, .37), *P(x + .07, .23)), fill=255)
    d.arc((*P(-.52, .42), *P(.52, -.62)), 22, 158, fill=255, width=w)
    for s in (-1, 1): d.polygon([P(s * .60, .08), P(s * .28, -.12), P(s * .52, -.32)], fill=255)
    d.polygon([P(0, -.74), P(-.11, -.52), P(.11, -.52)], fill=255); return im


def letter():
    """one sheet folded in three, its last third lying over the front"""
    m = scanned("laid", "Paper001", .20, (.86, .80, .69), .8, .92, 1.0, (.7, .88), .15, .0002); W, H = .172, .118
    def leaf(x0, x1, y0, y1, zf, name):
        n, k = 90, 60; x, y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, k)); o = mesh(name, np.c_[x.ravel(), y.ravel(), zf(x, y).ravel()].tolist(), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)], m, None, True, 80); o.modifiers.new("s", "SOLIDIFY").thickness = .0003; return o
    wob = lambda x, y: .0005 * np.sin(31 * x + 1) * np.cos(24 * y) + .0012 * np.exp(-(W / 2 - np.abs(x)) / .012)
    leaf(-W / 2, W / 2, -H / 2, H / 2, lambda x, y: .0080 + wob(x, y), "under"); leaf(-W / 2 + .001, W / 2 - .001, -.002, H / 2 + .0002, lambda x, y: .0092 + wob(x, y) + .0016 * np.clip((.012 - y) / .014, 0, 1) ** 2 * (1 - np.exp(-(x / .026) ** 2)) - .0010 * np.clip((y - H / 2 + .006) / .006, 0, 1) ** 2, "over")


def seal():
    sc = bpy.context.scene; N = 54; sky("fireplace", .10, 90, True, (1, .74, .5)); oak(); c = chart(); c.location = (.03, .02, .0014); c.rotation_euler[2] = math.radians(-16); letter(); r = .0150; at = Vector((0, .004, .0098)); moving = []
    if not BARE:
        n = 380; x, y = np.meshgrid(np.linspace(-1.5, 1.5, n), np.linspace(-1.5, 1.5, n)); a, q = np.arctan2(y, x), np.hypot(x, y); lobes = .06 * np.sin(3 * a + 1) + .05 * np.sin(5 * a + 2) + .035 * np.sin(8 * a); rel = gaussian_filter(np.asarray(anchor(n), np.float32)[::-1] / 255, 1.5); lump = smooth_noise((n, n), 26, 5)
        idx = q < 1.36; ids = -np.ones(n * n, int); keep = np.flatnonzero(idx.ravel()); ids[keep] = np.arange(len(keep)); quads = [(ids[j * n + i], ids[j * n + i + 1], ids[(j + 1) * n + i + 1], ids[(j + 1) * n + i]) for j in range(n - 1) for i in range(n - 1) if idx[j, i] and idx[j, i + 1] and idx[j + 1, i] and idx[j + 1, i + 1]]
        def form(edge, tall, press):
            body = np.sqrt(np.clip(1 - np.clip((q - (edge - .30)) / .30, 0, 1) ** 2, 0, 1)); dome = tall * (1 - .22 * np.clip(q / edge, 0, 1) ** 2); p = 1 / (1 + np.exp((q - .93) * 40)); z = body * (dome * (1 - .46 * press * p) + press * .0006 * np.exp(-((q - 1.05) / .07) ** 2)) + press * p * (rel * .0019 + .00055 * np.exp(-((q - .82) / .022) ** 2)) + body * .00012 * lump
            return np.where(body > 0, z, -.004)
        m, nn, l, b = principled("wax", (.20, .005, .010), .22); b.inputs["Subsurface Weight"].default_value = .15; b.inputs["Subsurface Radius"].default_value = (1, .1, .08); b.inputs["Subsurface Scale"].default_value = .002; b.inputs["Coat Weight"].default_value = .35; b.inputs["Coat Roughness"].default_value = .12; l.new(noise(nn, l, 400, 5, None, .20, .36), b.inputs["Roughness"])
        X, Y = (x * r).ravel()[keep], (y * r).ravel()[keep]; z0, z1 = form(1.03 + lobes * .7, .0040, 0).ravel()[keep], form(1.24 + lobes, .0046, 1).ravel()[keep]; o = mesh("wax", np.c_[X, Y, z0].tolist(), quads, m, None, True, 80); o.location = at; o.shape_key_add(name="b"); k = o.shape_key_add(name="pressed"); k.data.foreach_set("co", np.c_[X, Y, z1].ravel())
        br = brass("die", (.86, .60, .26), .20, False); wood = scanned("handle", "rosewood_veneer1", .12, (.75, .45, .32), 1.0, .8, 1.2, (.22, .34), .2, .0003); wood.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .6
        P = [(.0001, 0), (r * .93, 0), (r * .96, .001), (r * .96, .0085), (r * .72, .0105), (.0062, .013), (.0058, .020), (.0082, .0215), (.0082, .0240), (.0060, .0252)]; st = lathe("die", rounded(P, .0007, 5), br, 160); hd = lathe("handle", rounded([(.0060, .0250), (.0078, .031), (.0066, .040), (.0072, .050), (.0112, .062), (.0128, .072), (.0112, .082), (.0066, .088), (.0001, .0895)], .004, 6), wood, 120); hd.parent = st; moving = [st]
    lamp("lantern", (-.30, .26, .30), (0, 0, 0), 11, (1, .66, .36), .035, 46, 1); area("soft", (.05, -.5, .45), (0, 0, 0), (.3, .2), 2.6, (1, .82, .62)); area("window", (.50, .20, .40), (0, 0, 0), (.10, .35), 3.4, (.62, .74, 1)); cam = camera((0, -.232, .262), (0, .007, .010), 60, 10, .345)

    def pose(f):
        if BARE: return
        down = soft((f - 5) / 11); up = soft((f - 27) / 13); gone = soft((f - 34) / 18); k.value = ease((f - 14.2) / 3.4); st.location = (at.x + .017 * (1 - down) + .13 * gone, at.y + .010 * (1 - down) + .055 * gone, at.z + .0024 + .034 * (1 - down) + .046 * up); st.rotation_euler = (math.radians(-9 * (1 - down) - 10 * gone), math.radians(13 * (1 - down) + 22 * gone), math.radians(5 * math.sin(max(0, f - 16) * .5) * (16 < f < 28)))
    shoot("seal" + ("-bare" if BARE else ""), N, pose, moving)


def flat(w, h):
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = max(w, h); o = bpy.data.objects.new("c", c); o.location = (0, 0, 1); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; bpy.context.scene.render.film_transparent = True
def studio(k=1): sky("wooden_lounge", .8 * k, 60, False); area("soft", (-.5, .6, .6), (0, 0, 0), (.4, .3), 9 * k, (1, .86, .68)); area("low", (.7, -.2, .3), (0, 0, 0), (.2, .5), 3 * k, (1, .80, .60))


def compass():
    studio(1.3); e, got = load("seadogs_compass", (0, 0, 0), (0, 0, -45 if SCENE == "needle" else 0), 1); polish(2.6, 1.05)
    for o in got.values(): o.hide_render = ("needle" in o.name) != (SCENE == "needle") or "lid" in o.name
    flat(.132, .132)


def lens():
    studio(); g, got = load("magnifying_glass_01", (0, .1358, .012), (90, 0, 0), 1); br = brass("lb", (.80, .57, .27), .26, False); next(iter(got.values())).data.materials[0] = br
    for m in bpy.data.materials:
        if m.name.startswith("magnifying_glass_01_lense"): m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; l.new(n.new("ShaderNodeBsdfTransparent").outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs["Surface"])
    flat(.142, .284)


def dividers():
    studio(); br, st = brass("br", (.84, .60, .28), .22, False), principled("steel", (.62, .62, .64), .22, 1.0)[0]
    for s in (-1, 1):
        a = math.radians(180 + s * 19); leg = lathe("leg", rounded([(.0001, 0), (.0030, .001), (.0026, .012), (.0034, .014), (.0034, .018), (.0024, .020), (.0019, .070), (.0027, .072), (.0027, .077), (.0015, .079), (.0001, .079)], .0004), br, 48); tip = lathe("tip", [(.0013, .078), (.0010, .096), (.0001, .112)], st, 32)
        for o in (leg, tip): o.rotation_euler = (math.radians(-90), 0, a); o.location = (0, .050, .006 + s * .0012)
    lathe("hinge", rounded([(.0001, .0125), (.0040, .0125), (.0062, .0110), (.0066, .0020), (.0001, .0020)], .0008), br, 80).location = (0, .050, 0); lathe("knob", rounded([(.0001, 0), (.0026, 0), (.0022, .006), (.0034, .010), (.0030, .015), (.0001, .016)], .0006), br, 48).rotation_euler = (math.radians(-90), 0, 0); bpy.data.objects["knob"].location = (0, .054, .006); bpy.context.view_layer.update(); [setattr(o, "location", o.location + Vector((0, -.012, 0))) for o in bpy.data.objects if o.type == "MESH"]; flat(.146, .146)


def pin():
    studio(1.2); br = brass("br", (.90, .62, .26), .18, False); o = lathe("pin", rounded([(.0001, .0100), (.0024, .0098), (.0040, .0080), (.0040, .0062), (.0022, .0050), (.0014, .0040), (.0030, .0022), (.0030, .0014), (.0008, .0008), (.0006, -.004), (.0001, -.008)], .0005), br, 72); o.rotation_euler = (math.radians(24), math.radians(-20), 0); flat(.014, .014)


if __name__ == "__main__":
    w, h, n = {"desk": (1280, 720, 120) if WIDE else (720, 1280, 120), "seal": (864, 864, 130), "compass": (440, 440, 300), "needle": (440, 440, 300), "lens": (520, 1040, 300), "dividers": (560, 560, 300), "pin": (120, 120, 300)}[SCENE]
    if SCENE in ("desk", "seal") and ONE and not TEST: w, h, n = w * 3 // 2, h * 3 // 2, 512
    if TEST: w, h, n = w * 2 // 3, h * 2 // 3, 40
    sc = reset(w, h, n); sc.cycles.adaptive_threshold = .03 if TEST else .014; sc.cycles.max_bounces = 10; sc.cycles.sample_clamp_indirect = 6
    {"desk": desk, "seal": seal, "compass": compass, "needle": compass, "lens": lens, "dividers": dividers, "pin": pin}[SCENE]()
    if SCENE not in ("desk", "seal"): sc.render.image_settings.color_mode = "RGBA"; render_still(os.path.join(OUT, SCENE + ".png"))
