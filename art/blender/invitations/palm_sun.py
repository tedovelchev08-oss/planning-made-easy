"""Palm Shadow: a wall the sun writes on. Every light on it is a real sun through a real hole.
  blender -b --python-use-system-env -P palm_sun.py -- <scene> <out dir> [test] [f=a-b]
scenes: wall-tall | wall-wide (film: the sun travels until the arch stands still; last frame = the still)
        night-tall | night-wide   the same wall by lantern and moon
        blinds   (film: louvres opening in a six-pane window)       dial   the sundial, without its shadow
        frond-a | frond-b   a palm's shadow alone, for the page"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
from bpy_extras.object_utils import world_to_camera_view as wcv
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; FR = next((a[2:] for a in ARGS if a.startswith("f=")), None)
AZ, EL = 232, 27; D = sun_dir(AZ, EL); K = 1.35; C0 = Vector((-.02, 0, 1.72)); N = 90


def shade(o): o.visible_camera = o.visible_diffuse = o.visible_glossy = False; return o


def hole(im, w, h, at=C0):
    """a wall of shadow with one opening in it, K metres up the sun's path"""
    m = bpy.data.materials.new("gobo"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"]); t = n.new("ShaderNodeTexImage"); t.image = picture("gobo-" + NAME, im, True); d = n.new("ShaderNodeBsdfDiffuse"); tr = n.new("ShaderNodeBsdfTransparent"); x = n.new("ShaderNodeMixShader"); l.new(t.outputs["Color"], x.inputs["Fac"]); l.new(d.outputs[0], x.inputs[1]); l.new(tr.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"])
    q = at + D * K; B = principled("blk", (.2, .15, .1), 1)[0]; a, b = w / 2, h / 2
    def quad(x0, x1, z0, z1, mat, uv=None): shade(mesh("gobo", [(q.x + x0, q.y, q.z + z0), (q.x + x1, q.y, q.z + z0), (q.x + x1, q.y, q.z + z1), (q.x + x0, q.y, q.z + z1)], [(0, 1, 2, 3)], mat, uv, False))
    quad(-a, a, -b, b, m, [(0, 0), (1, 0), (1, 1), (0, 1)]); [quad(*r, B) for r in ((-9, -a, -4, 7), (a, 9, -4, 7), (-a, a, b, 7), (-a, a, -4, -b))]; shade(mesh("gobo", [(-22, -6, -1), (8, -6, -1), (8, -6, 3.2), (-22, -6, 3.2)], [(0, 1, 2, 3)], B, None, False)); return q


def room(night=False):
    world((.42, .46, .56) if not night else (.10, .16, .34), .34 if not night else .10); wl = scanned("lime", "white_plaster_02", 2.2, (1.0, .82, .60), .8, 1.0, 1.15, (.85, .97), .7, .006); fl = scanned("floor", "terracotta_floor_tiles", 1.7, (.90, .80, .68), .62, .8, 1, (.4, .7), .5, .004); mesh("wall", [(-6, 0, 0), (6, 0, 0), (6, 0, 6), (-6, 0, 6)], [(0, 1, 2, 3)], wl, None, False); mesh("floor", [(-6, -7, 0), (6, -7, 0), (6, 0, 0), (-6, 0, 0)], [(0, 1, 2, 3)], fl, None, False)
    if not night: area("sky", (-1.5, -4.5, 3.8), (0, 0, 1.2), (3, 3), 160, (.72, .80, 1)); area("bounce", (.4, -2.4, .1), (0, 0, 1.4), (2.5, 1.5), 55, (1, .62, .34))


def props(hat=True):
    load("antique_ceramic_vase_01", (.80, -.42, 0), (0, 0, 30), 1.75); spray((.80, -.42, .50)); ben = scanned("bench", "wood_table_worn", .9, (.75, .56, .40), 1, .9, 1.1, (.4, .7), .4, .001); box("bench", (1.0, .34, .05), (-.80, -.42, .42), ben, .008); [box("leg", (.05, .28, .40), (x, -.42, .20), ben, .006) for x in (-1.22, -.38)]
    if hat: load("fishermans_hat", (-.78, -.40, .475), (3, -4, 60), 1.0)


def fronds(sets, dist=3.1, at=C0):
    pm = principled("palmy", (.05, .08, .03), .6)[0]; c = at + D * dist; old = set(bpy.data.objects); out = []
    for tip, base, dr in sets:
        frond(c + Vector(base), c + Vector(tip), dr, pm, .30, 40); new = set(bpy.data.objects) - old; old |= new; e = bpy.data.objects.new("sway", None); e.location = c + Vector(base); bpy.context.scene.collection.objects.link(e); bpy.context.view_layer.update()
        for o in new: shade(o); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
        out.append(e)
    return out


def arch(W=1500, H=2250):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); m = 50; d.rectangle((m, W / 2, W - m, H - m), fill=255); d.ellipse((m, m, W - m, W - m), fill=255); return im


def panes(W=1500, H=1740):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); m, g = 40, 44; w, h = (W - 2 * m - g) / 2, (H - 2 * m - 2 * g) / 3; [d.rectangle((m + i * (w + g), m + j * (h + g), m + i * (w + g) + w, m + j * (h + g) + h), fill=255) for i in range(2) for j in range(3)]; return im


def view(kind):
    r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1920, 1080); return camera((.10, -4.35, 1.42), (.0, 0, 1.46), 26, None)
    if kind == "square": r.resolution_x, r.resolution_y = (540, 660) if TEST else (1080, 1320); return camera((.0, -4.35, 1.62), (.0, 0, 1.70), 47, None)
    return camera((.10, -4.35, 1.42), (.0, 0, 1.52), 33, None)


def where(cam, w, h, at=C0):
    bpy.context.view_layer.update(); return [[round(v, 5) for v in (lambda p: (p.x, 1 - p.y))(wcv(bpy.context.scene, cam, at + Vector((x, 0, z))))] for x, z in ((-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2, -h / 2))]


def ease(t): return 1 - (1 - t) ** 3


def shoot(step, n, folder):
    """frames as jpg, skipping what is there already; the last one again as the still, with more samples"""
    sc = bpy.context.scene; d = os.path.join(OUT, folder); os.makedirs(d, exist_ok=True); a, b = map(int, FR.split("-")) if FR else (0, n - 1); full = sc.cycles.samples; still = os.path.join(OUT, folder + ("-test" if TEST else "") + ".png")
    if not os.path.exists(still.replace(".png", ".jpg")) or TEST: step(1.0); render_still(still); soften(still, .35)
    if TEST: return
    sc.cycles.samples = 72; sc.cycles.adaptive_threshold = .02
    for i in range(a, b + 1):
        f = os.path.join(d, "%03d.jpg" % i)
        if os.path.exists(f): continue
        step(i / (n - 1)); p = f.replace(".jpg", ".png"); render_still(p); soften(p, .35); os.remove(p)
    sc.cycles.samples = full


def wall(kind):
    room(); props(); w, h = 1.62, 2.43; hole(arch(), w, h); s = sun("sun", AZ, EL, 11, .42, (1, .70, .38)); F = fronds((((-.95, .0, .95), (1.5, .4, 2.2), .25), ((.0, .0, -1.28), (1.75, .3, .05), .18), ((.45, .2, 1.05), (2.0, .4, .75), .15))); cam = view(kind)
    json.dump(dict(names=where(cam, 1.40, 1.40, C0 + Vector((0, 0, .08))), arch=where(cam, 1.53, 2.34)), open(os.path.join(OUT, "wall-" + kind + ".json"), "w"))
    def step(t):
        e = ease(t); set_sun(s, AZ - 24 * (1 - e), EL - 11 * (1 - e)); s.data.energy = 11 * (.45 + .55 * min(1, t * 2.2)); s.data.color = (1, .55 + .15 * e, .24 + .14 * e)
        for i, f in enumerate(F): f.rotation_euler = (0, .05 * math.sin(6.3 * t * 1.4 + i * 2) * (1 - t), .03 * math.sin(6.3 * t + i))
    shoot(step, N, "wall-" + kind)


def night(kind):
    room(True); props(); hole(arch(), 1.62, 2.43); sun("moon", AZ, EL, 6.5, .42, (.50, .66, 1)); fronds((((-.95, .0, .95), (1.5, .4, 2.2), .25), ((.0, .0, -1.28), (1.75, .3, .05), .18))); load("wooden_lantern_01", (-.16, -.62, 0), (0, 0, 30), 1.25); point((-.16, -.62, .22), 30, (1, .50, .18), .03); point((-.16, -.66, .42), 70, (1, .52, .20), .05); area("fill", (-1.5, -4.5, 3.8), (0, 0, 1.2), (3, 3), 70, (.5, .65, 1)); view(kind); F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, .8)


def blinds():
    room(); w, h = 1.72, 2.0; at = Vector((0, 0, 1.70)); q = hole(panes(), w, h, at); s = sun("sun", AZ, EL, 11, .42, (1, .68, .36)); n = 26; B = principled("slat", (.3, .2, .1), 1)[0]; S = []; pitch = h / n
    for i in range(n): o = mesh("slat", [(-w / 2, 0, -pitch * .54), (w / 2, 0, -pitch * .54), (w / 2, 0, pitch * .54), (-w / 2, 0, pitch * .54)], [(0, 1, 2, 3)], B, None, False); o.location = q + D * .03 + Vector((0, 0, -h / 2 + pitch * (i + .5))); S.append(shade(o))
    fronds((((-.2, .0, -1.5), (1.6, .3, -.3), .18),), 3.1, at); cam = view("square"); json.dump(dict(panes=where(cam, 1.63, 1.91, at)), open(os.path.join(OUT, "blinds.json"), "w")); flat = math.radians(EL) / abs(math.sin(math.radians(AZ)))
    def step(t): e = t * t * (3 - 2 * t); a = math.radians(15 + 42.1 * e); [setattr(o, "rotation_euler", (a, 0, 0)) for o in S]
    shoot(step, 40, "blinds"); step(0); F = os.path.join(OUT, "blinds-shut" + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, .35)


def dial():
    """a sundial let into the wall: carved limestone, a brass gnomon; the page casts the shadow itself"""
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (540, 440) if TEST else (1200, 978); r.film_transparent = True; world((.62, .60, .60), .55); W, H = 2400, 1956; cx, cy = W / 2, H * .17; R0, R1 = 1010, 1250; hm = Image.new("L", (W, H), 255); d = ImageDraw.Draw(hm)
    for k in range(0, 13):
        a = math.radians(-78 + 13 * k); f = lambda rr: (cx + rr * math.sin(a), cy + rr * math.cos(a)); d.line((f(330), f(1290 if k % 2 == 0 else 1200)), fill=60, width=9)
    for rr in (1330, 1366): d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 6, 174, fill=60, width=9)
    d.ellipse((cx - 210, cy - 210, cx + 210, cy + 210), outline=60, width=10)
    for k in range(24): a = k * math.pi / 12; d.polygon([(cx + 226 * math.cos(a - .05), cy + 226 * math.sin(a - .05)), (cx + (300 if k % 2 else 276) * math.cos(a), cy + (300 if k % 2 else 276) * math.sin(a)), (cx + 226 * math.cos(a + .05), cy + 226 * math.sin(a + .05))], fill=60)
    hm = hm.filter(ImageFilter.GaussianBlur(3)); st = scanned("lime", "Travertine009", .5, (1.0, .86, .66), .8, 1.0, 1, (.7, .9), .5, .001); n, l = st.node_tree.nodes, st.node_tree.links; b = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord"); t = n.new("ShaderNodeTexImage"); t.image = picture("dial", hm, True); t.extension = "EXTEND"; l.new(tc.outputs["UV"], t.inputs["Vector"]); src = b.inputs["Base Color"].links[0].from_socket; mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(t.outputs["Color"], mx.inputs["Factor"]); mx.inputs["A"].default_value = (.20, .105, .05, 1); l.new(src, mx.inputs["B"]); l.new(mx.outputs["Result"], b.inputs["Base Color"]); prev = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].links else None; bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .006; l.new(t.outputs["Color"], bp.inputs["Height"]); prev and l.new(prev, bp.inputs["Normal"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])
    w, h = 1.2, .978; o = mesh("slab", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], st, [(0, 0), (1, 0), (1, 1), (0, 1)], False); box("edge", (w - .002, .05, h - .002), (0, .027, 0), st, .006); gy = h / 2 - h * .17; br = brass("gn", (.80, .52, .22), .26); g0 = Vector((0, .0, gy)); tip = Vector((0, -.30, gy - .17)); g = [tube("gnomon", [g0, tip], .0085, br), ball(tip, .017, br), ball(g0, .040, br)]; [setattr(x, "visible_shadow", False) for x in g[:2]]
    s = sun("sun", 236, 40, 5.2, .5, (1, .76, .48)); area("fill", (1, -3, 1), (0, 0, 0), (2, 2), 14, (.75, .84, 1)); camera((0, -5.2, 0), (0, 0, 0), 36 * 5.2 / 1.24, None); F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F)


def one_frond(which):
    r = bpy.context.scene.render; r.resolution_x = r.resolution_y = 540 if TEST else 1200; w = mesh("wall", [(-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)], [(0, 1, 2, 3)], principled("white", (.8, .8, .8), 1)[0], None, False); world((0, 0, 0), 0); sun("sun", AZ, EL, 8, .42, (1, 1, 1)); at = Vector((0, 0, 0))
    fronds((((-1.0, 0, -.55), (1.35, .3, .75), .28),) if which == "a" else (((-.85, 0, .70), (1.3, .2, 1.05), .30), ((-.7, .1, -.35), (1.4, .3, .55), .22)), 3.1, at); camera((0, -8, 0), (0, 0, 0), 36 * 8 / 2.6, None); bpy.context.scene.view_settings.view_transform = "Standard"; render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))


if __name__ == "__main__":
    reset(540, 960, 64) if TEST else reset(1080, 1920, 512); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .03 if TEST else .008; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16; sc.cycles.sample_clamp_indirect = 6; sc.view_settings.exposure = .35 if NAME[:4] in ("wall", "blin") else 0
    k, _, v = NAME.partition("-"); {"wall": lambda: wall(v), "night": lambda: night(v), "blinds": blinds, "dial": dial, "frond": lambda: one_frond(v)}[k]()
