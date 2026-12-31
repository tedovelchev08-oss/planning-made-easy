"""All In: the private table. The page's own objects, built with the pieces of six_scenes.py.
  blender -b --python-use-system-env -P all_in.py -- <deal|bet|chips|back|felt|rail|button> <out> [wide] [test] [one] [f=a-b]
deal: the two of you dealt out of the dark, 84 frames (one: only the last), cards left blank for the page to print, and where
their corners land (deal-<shape>.json). bet: the line the guest's chips are pushed over. The rest are the page's small parts."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import six_scenes as S
from six_scenes import *
from bpy_extras.object_utils import world_to_camera_view

S.PLAIN = True; WIDE = "wide" in A; ONE = "one" in A; N = 84; GREEN = (.016, .098, .058)
if WIDE: S.SPREAD = True; S.TURN = float(next((a[5:] for a in A if a.startswith("turn=")), 60))       # the bar has a television on one wall


def out(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3.4
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def back_picture():
    W, H = 1260, 1760; red, cream_, gold = (96, 6, 16), (244, 236, 220), (206, 156, 78); im = Image.new("RGB", (W, H), cream_); d = ImageDraw.Draw(im); f = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(f)
    d.rounded_rectangle((62, 62, W - 62, H - 62), 40, fill=red); t = np.linspace(0, 2 * np.pi, 9000); cx, cy = W / 2, H / 2
    for k in range(14):                                                          # engine turning, corner to corner
        for base, amp, lobes, col in ((470, 70, 24, gold), (330, 48, 16, (150, 40, 44)), (610, 60, 32, (138, 26, 34))):
            r = base + amp * np.sin(lobes * t + k * 2 * np.pi / 14) + 26 * np.cos(4 * t); p = list(zip(cx + r * np.cos(t) * .92, cy + r * np.sin(t) * 1.30)); d.line(p, fill=col, width=3)
            if col == gold: fd.line(p, fill=210, width=3)
    d.rectangle((0, 0, W, 61), fill=cream_); d.rectangle((0, H - 61, W, H), fill=cream_); d.rectangle((0, 0, 61, H), fill=cream_); d.rectangle((W - 61, 0, W, H), fill=cream_)
    for q, w in ((84, 9), (106, 3)): d.rounded_rectangle((q, q, W - q, H - q), 30, outline=gold, width=w); fd.rounded_rectangle((q, q, W - q, H - q), 30, outline=255, width=w)
    d.ellipse((cx - 210, cy - 270, cx + 210, cy + 270), fill=red, outline=gold, width=9); fd.ellipse((cx - 210, cy - 270, cx + 210, cy + 270), fill=0, outline=255, width=9); d.polygon(heart(cx, cy, 120), fill=gold); fd.polygon(heart(cx, cy, 120), fill=255); return im, f


def backed(o):
    im, f = back_picture()
    if "cardback" not in bpy.data.materials: printed("cardback", picture("cardback", im), (.063, .088), picture("cardbackf", f, True), (.30, .42), .05, .05, 5200, .25)
    o.data.materials.append(bpy.data.materials["cardback"]); o.modifiers["s"].material_offset = 1; o.modifiers["s"].material_offset_rim = 0; return o


def bounce(u):
    """a chip's height after it is let go: it lands at u=.45, then two small hops"""
    if u < .45: return 1 - (u / .45) ** 2
    for a, b, h in ((.45, .72, .10), (.72, .88, .025)):
        if u < b: q = (u - a) / (b - a); return 4 * h * q * (1 - q)
    return 0


def deal():
    sc = bpy.context.scene; S.table_bare(); cards = []
    for rank, x, y, z, rot, first, side in (("Q", -.030, .0165, .0425, (71, 0, 9), 8, -1), ("K", .020, -.0005, .0418, (69, 0, -8), 18, 1)): cards.append((backed(play_card(rank, "", "", (x, y, z), rot)), (x, y, z), rot, first, side))
    falls = []
    for kind, loc, turn, tilt, at in (("ivory", (-.047, -.052, 0), 24, (0, 0), 34), ("oxblood", (-.028, -.066, 0), 70, (0, 0), 39), ("black", (.054, -.050, 0), 12, (0, 0), 43), ("oxblood", (.046, -.034, .0029), 95, (6, -7), 49), ("green", (.005, -.105, 0), 40, (0, 0), 46)): falls.append((chip(kind, loc, turn, tilt), loc, turn, tilt, at))
    lights = [(o.data, o.data.energy) for o in sc.objects if o.type == "LIGHT"]; bulb = bpy.data.materials["bulb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; b0 = bulb.default_value
    end = Vector((.010, -.42, .160)); aim_ = Vector((0, .02, .083)); cam = camera(end, aim_, 32 if WIDE else 57, 4.0, .418)

    def pose(f):
        for o, loc, rot, first, side in cards:
            u = out((f - first) / 34); k = 1 - u; o.location = (loc[0] + side * .30 * k, loc[1] - .16 * k, loc[2] + .10 * math.sin(math.pi * min(1, u)) * k + .05 * k); o.rotation_euler = (math.radians(rot[0] - 30 * k), math.radians(25 * k * side), math.radians(rot[2] + side * 540 * k))
            for q in (o,): q.hide_render = f < first
        for o, loc, turn, tilt, at in falls:
            u = (f - at) / 30; h = bounce(min(1, max(0, u))); o.hide_render = u < 0; o.location = (loc[0], loc[1], loc[2] + .20 * h); w = min(1, h * 6) * 22 if u > .45 else h * 160; o.rotation_euler = (math.radians(tilt[0] + w), math.radians(tilt[1] + w * .4), math.radians(turn + 200 * h))
        s = (0 if f < 3 else .9 if f < 5 else .15 if f < 7 else .5 + .5 * ease((f - 7) / 14))                                                             # the lamp catches
        for L, e in lights: L.energy = e * max(.004, s)
        bulb.default_value = b0 * s; k = 1 - ease(f / (N - 1)); cam.location = end + Vector((.05 * k, -.075 * k, .035 * k)); cam.rotation_euler = (aim_ - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.dof.focus_distance = (aim_ - cam.location).length - .02
    tag = "deal-" + ("wide" if WIDE else "tall"); pose(N - 1); bpy.context.view_layer.update()
    where = {r: [[round(q, 5) for q in (c.x, 1 - c.y)] for c in (world_to_camera_view(sc, cam, o.matrix_world @ Vector((x * .0315, y * .044, .0002))) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1)))] for r, (o, *_) in zip("QK", cards)}
    json.dump(where, open(os.path.join(OUT, tag + ".json"), "w")); print("CORNERS", where)
    if ONE: F = os.path.join(OUT, tag + ".png"); render_still(F); return finish(F)
    d_ = os.path.join(OUT, tag + ("-test" if TEST else "")); os.makedirs(d_, exist_ok=True); a, b = [int(v) for v in next((q[2:] for q in A if q.startswith("f=")), "0-%d" % N).split("-")]
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45
    for f in range(a, b, next((int(q[2:]) for q in A if q.startswith('s=')), 1)):
        for g in (f - 1, f, f + 1):
            pose(g)
            for o in [c[0] for c in cards] + [c[0] for c in falls] + [cam]: o.keyframe_insert("location", frame=g); o.keyframe_insert("rotation_euler", frame=g)
        pose(f); sc.frame_set(f); F = os.path.join(d_, "%03d.png" % f); render_still(F); finish(F)


def over():
    """the reply's camera: leaning over the table's edge"""
    return camera((0, -.300, .372), (0, .002, 0), 92, 8.0, .478)


def bet():
    sky("warm_bar", .05, 150, False, (1, .72, .5)); felt(GREEN, (1.2, 1.2), (0, .302, .400, .4042), True, (0, .1)); dust((-.12, .12, -.12, .12), .0003, 60, (.00006, .0002)); over()
    lamp("pool", (0, .10, .55), (0, .050, 0), 26, (1, .78, .52), .03, 25, 1); area("fill", (.1, -.5, .5), (0, 0, 0), (.4, .4), 1.3, (1, .74, .5))


def chips():
    k = next(a for a in A if a in ("oxblood", "black", "green", "ivory")); sky("warm_bar", .10, 150, False, (1, .72, .5)); chip(k, (0, -.055, 0), {"oxblood": 8, "black": -14, "green": 20, "ivory": -4}[k])
    over(); lamp("pool", (-.10, .10, .50), (0, -.05, 0), 9, (1, .80, .56), .03, 50, .9); area("fill", (.15, -.5, .4), (0, -.05, 0), (.3, .3), 1.6, (1, .80, .60)); bpy.context.scene.render.film_transparent = True


def flat(w, h):
    """straight down, true to size"""
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = max(w, h); o = bpy.data.objects.new("c", c); o.location = (0, 0, 1); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o


def back():
    sky("warm_bar", .22, 150, False); im, f = back_picture(); w, h = .063, .088; o = play_card("X", "", "", (0, 0, 0), (0, 0, 0)); o.data.materials[0] = printed("cb", picture("cb", im), (w, h), picture("cbf", f, True), (.26, .38), .05, .05, 5200, .25)
    flat(w, h); area("soft", (-.7, .6, .7), (0, 0, 0), (.5, .3), 15, (1, .88, .72)); area("low", (.8, -.3, .4), (0, 0, 0), (.2, .5), 6, (1, .80, .58)); bpy.context.scene.render.film_transparent = True


def felt_():
    felt((.020, .112, .068), (1, 1), None, False, (0, 0)); flat(.10, .10); area("rake", (-.9, .5, .5), (0, 0, 0), (1.2, 1.2), 26, (1, .88, .70)); area("top", (0, 0, 2), (0, 0, 0), (2, 2), 20, (1, .9, .76))


def rail():
    """the table's edge: padded leather, a brass bead, then the wood"""
    sky("wooden_lounge", .7, 60, False); le = scanned("Leather", "brown_leather", .16, (.30, .13, .09), .8, .9, 1.1, (.30, .55), .5, .0006); br = brass("Bead", (.80, .56, .25), .2, False); L = .3
    def strip(prof, mat): P = np.array(prof); v = [(x, y, z) for x in (-L, L) for y, z in P]; k = len(P); mesh("strip", v, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], mat, None, True, 60)
    a = np.linspace(0, math.pi, 40); strip([(.0275 - .0215 * (1 - math.cos(t)), .013 * math.sin(t) ** .7) for t in a], le); strip([(-.0140 - .0024 * (1 - math.cos(t)), .0030 * math.sin(t) + .001) for t in a], br)
    strip([(.05, -.001), (-.05, -.001)], principled("shade", (.012, .006, .005), .8)[0]); flat(.10, .05); area("soft", (0, .6, .5), (0, 0, 0), (2, .3), 14, (1, .84, .64)); area("top", (0, -.25, 1), (0, 0, 0), (2, .2), 7, (1, .74, .48))


def button():
    """the dealer's button: a thick ivory disc that marks whose turn it is"""
    sky("wooden_lounge", .7, 60, False); iv, n, l, b = principled("Ivory", (.78, .70, .54), .26); b.inputs["Coat Weight"].default_value = .5; b.inputs["Subsurface Weight"].default_value = .15; b.inputs["Subsurface Radius"].default_value = (.004, .003, .002)
    r = .025; lathe("disc", rounded([(.0001, .0052), (r * .74, .0052), (r * .76, .0045), (r * .80, .0045), (r * .82, .0060), (r, .0060), (r, 0), (.0001, 0)], .0009, 8), iv, 180); brass_ = brass("Ring", (.82, .56, .24), .2, False); lathe("ring", [(r * .762, .0047), (r * .77, .0054), (r * .79, .0054), (r * .798, .0047)], brass_, 180)
    flat(.052, .052); area("soft", (-.6, .7, .6), (0, 0, 0), (.4, .3), 9, (1, .88, .70)); bpy.context.scene.render.film_transparent = True


if __name__ == "__main__":
    w, h, n = {"deal": (1280, 720, 150) if WIDE else (720, 1280, 150), "bet": (1080, 1350, 400), "chips": (1080, 1350, 300), "back": (756, 1056, 300), "felt": (640, 640, 300), "rail": (800, 400, 300), "button": (360, 360, 300)}[SCENE]
    if SCENE == "deal" and ONE and not TEST: w, h, n = w * 3 // 2, h * 3 // 2, 512
    if TEST: w, h, n = w * 2 // 3, h * 2 // 3, 48
    sc = reset(w, h, n); sc.cycles.adaptive_threshold = .03 if TEST else .012; sc.cycles.max_bounces = 10; sc.cycles.sample_clamp_indirect = 6
    {"deal": deal, "bet": bet, "chips": chips, "back": back, "felt": felt_, "rail": rail, "button": button}[SCENE]()
    if SCENE != "deal":
        k = next((a for a in A if a in ("oxblood", "black", "green", "ivory")), ""); F = os.path.join(OUT, SCENE + ("-" + k if k else "") + ".png")
        if sc.render.film_transparent: sc.render.image_settings.color_mode = "RGBA"
        render_still(F)
