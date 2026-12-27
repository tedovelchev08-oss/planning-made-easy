"""The Picture House, grand: one unbroken shot from the projector's lens, down the beam and over the velvet seats, to the lit screen.
  blender -b --python-use-system-env -P cinema_grand.py -- <tall|wide> <out> [t=0..1] [test] [names]"""
import sys, os, math, time
T_ = time.time()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "concepts"))
from common import *
import common as C
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; part, out = A[:2]; TEST = "test" in A; NAMES = "names" in A; DARK = NAMES or "dark" in A; QUICK = "quick" in A; TEST = TEST or QUICK; T0 = next((float(a[2:]) for a in A if a.startswith("t=")), 1.0)
TALL = part == "tall"; sz = (1080, 1920) if TALL else (1920, 1080); sc = reset(*[v // 2 for v in sz], 48) if TEST else reset(*sz, 320)

if QUICK: sc.render.resolution_x //= 2; sc.render.resolution_y //= 2; sc.cycles.samples = 14
if 'film' in A and not TEST: sc.render.resolution_x = sc.render.resolution_x * 2 // 3; sc.render.resolution_y = sc.render.resolution_y * 2 // 3; sc.cycles.samples = 110
sc.cycles.volume_bounces = 0; hasattr(sc.cycles, "volume_biased") and setattr(sc.cycles, "volume_biased", True); sc.cycles.max_bounces = 7; sc.cycles.sample_clamp_indirect = 4; sc.cycles.adaptive_threshold = .03 if TEST else .012
LINK = sc.collection.objects.link; rng = np.random.default_rng(5); os.makedirs(out, exist_ok=True)
W, H = (5.4, 7.6) if TALL else (12.8, 5.6); Z0 = 1.1; ARCH = 1.5 if TALL else 1.3; HW = W / 2 + (1.75 if TALL else 3.0); TOP = Z0 + H + ARCH + 1.9; BACK = -21.0; PROJ = Vector((0, -16.4, Z0 + H * .5 + 2.35))
world((.05, .024, .018), .03)


def ease(t): t = min(1, max(0, t)); return t * t * t * (t * (6 * t - 15) + 10)


def grid(name, P, mat, smooth=True, uv=False):
    h, w = P.shape[:2]; idx = np.arange(h * w).reshape(h, w); f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3).tolist(), [], f.tolist()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    if smooth: me.set_sharp_from_angle(angle=math.radians(38))
    o = bpy.data.objects.new(name, me); LINK(o); return o


def inst(o, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
    n = bpy.data.objects.new(o.name, o.data); n.location = loc; n.rotation_euler = rot; n.scale = scale if hasattr(scale, "__len__") else (scale,) * 3; LINK(n); return n


def lathe(prof, mat, seg=48, name="lathe"):
    a = np.linspace(0, 2 * np.pi, seg + 1); P = np.array(prof); return grid(name, np.stack([P[:, :1] * np.cos(a), P[:, :1] * np.sin(a), np.repeat(P[:, 1:], seg + 1, 1)], -1), mat)


def emit(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = s; return m


def point(loc, w, c=(1, .56, .26), r=.05):
    l = bpy.data.lights.new("p", "POINT"); l.energy = w; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new("p", l); o.location = loc; LINK(o); return o


# ---------------------------------------------------------------- materials
gold, gn, gl, gb = principled("Gilt", (.83, .52, .19), .30, 1.0)                  # old gilding: worn smooth on the high parts, dull and brown in the hollows
ao = gn.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .10; rp = gn.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (.16, .062, .018, 1); rp.color_ramp.elements[0].position = .25; rp.color_ramp.elements[1].color = (.88, .57, .22, 1); rp.color_ramp.elements[1].position = .85; gl.new(ao.outputs["AO"], rp.inputs[0]); gl.new(rp.outputs[0], gb.inputs["Base Color"])
nz = gn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 26; nz.inputs["Detail"].default_value = 8; mr = gn.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .20; mr.inputs["To Max"].default_value = .46; gl.new(nz.outputs["Fac"], mr.inputs["Value"]); gl.new(mr.outputs[0], gb.inputs["Roughness"]); bump_from(gn, gl, gb, nz.outputs["Fac"], .25, .004)


def velvet(name, tint, tile, sheen):
    m = scanned(name, "velour_velvet", tile, tint, .9, 1, 1, (.75, .95), .35, .002); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .9; b.inputs["Sheen Roughness"].default_value = .32; b.inputs["Sheen Tint"].default_value = (*sheen, 1); return m


drapev = velvet("Drape", (.34, .008, .022), .5, (1, .25, .24)); seatv = velvet("Seat", (.26, .010, .018), .16, (1, .32, .26))
walnut = scanned("Walnut", "rosewood_veneer1", .5, (.6, .32, .2), 1, .6, 1.1, (.16, .34), .1, .0004); boards = scanned("Boards", "walnut_veneer_02", 1.4, (.75, .42, .26), rough=(.10, .26), bump=.15); carpet = scanned("Carpet", "dirty_carpet", 1.0, (.42, .03, .04), .4, .8, 1, (.9, 1), .6, .004)
damask = scanned("Damask", "floral_jacquard", 1.15, (1.0, .10, .10), .25, 1.3, 1.5, (.35, .75), .6, .004); m_ = damask.node_tree; b_ = m_.nodes["Principled BSDF"]
for q in ("Base Color", "Metallic", "Roughness"): [m_.links.remove(x) for x in list(b_.inputs[q].links)]
im_ = m_.nodes.new("ShaderNodeTexImage"); im_.image = bpy.data.images.load(os.path.join(C.LIBRARY, "textures", "floral_jacquard", "floral_jacquard_disp_2k.jpg")); im_.image.colorspace_settings.name = "Non-Color"; im_.projection = "BOX"; im_.projection_blend = .1                # a woven pattern: satin flowers on a matt wine-red ground
tc_ = m_.nodes.new("ShaderNodeTexCoord"); mp_ = m_.nodes.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (.95,) * 3; rm_ = m_.nodes.new("ShaderNodeValToRGB"); rm_.color_ramp.elements[0].color = (.050, .002, .006, 1); rm_.color_ramp.elements[0].position = .44; rm_.color_ramp.elements[1].color = (.33, .030, .036, 1); rm_.color_ramp.elements[1].position = .56
m_.links.new(tc_.outputs["Object"], mp_.inputs[0]); m_.links.new(mp_.outputs[0], im_.inputs[0]); m_.links.new(im_.outputs[0], rm_.inputs[0]); m_.links.new(rm_.outputs[0], b_.inputs["Base Color"]); b_.inputs["Metallic"].default_value = 0; b_.inputs["Roughness"].default_value = .5
cream = principled("Cream", (.60, .45, .30), .6)[0]


# ---------------------------------------------------------------- mouldings: a profile swept along the arch
def arch(off=0.0, n=150):
    """the opening's outline from the left foot over the top to the right foot, with its outward directions"""
    w, h = W / 2 + off, Z0 + H; L = np.stack([np.full(n, -w), np.linspace(Z0 - .35, h, n)], 1); a = np.linspace(math.pi, 0, n * 2); e = 2.6; c, s_ = np.cos(a), np.sin(a)
    M = np.stack([w * np.sign(c) * np.abs(c) ** (2 / e), h + (ARCH + off) * np.abs(s_) ** (2 / e)], 1); P = np.concatenate([L[:-1], M, np.stack([np.full(n, w), np.linspace(h, Z0 - .35, n)], 1)[1:]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, d[-1], n * 5)
    P = np.stack([np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])], 1); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); return P, np.stack([-t[:, 1], t[:, 0]], 1), q


def sweep(prof, mat=gold, off=0.0):
    P, N, _ = arch(off); pr = np.array(prof); return grid("mould", np.stack([P[:, None, 0] + N[:, None, 0] * pr[None, :, 0], np.repeat(pr[None, :, 1], len(P), 0), P[:, None, 1] + N[:, None, 1] * pr[None, :, 0]], -1), mat)


def curve(pts): 
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, d[-1], 90); from_ = gaussian_filter(np.stack([np.interp(q, d, P[:, i]) for i in (0, 1)], 1), (1.3, 0), mode="nearest"); return from_


Y = -1.55                                                                       # the arch stands in front of the curtain
sweep(curve([(0, .9), (0, 0), (.03, -.05), (.10, -.07), (.12, -.02), (.16, -.02), (.24, .09), (.36, .15), (.50, .10), (.56, -.03), (.60, -.05), (.62, -.12), (.72, -.15), (.80, -.10), (.82, -.02), (.90, 0), (.92, .10), (1.05, .12), (1.05, .9)]) + [0, Y])
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=20, ring_count=12); bead = bpy.context.active_object; bead.data.materials.append(gold); bpy.ops.object.shade_smooth(); bead.location = (0, 0, -50)


def leaf():
    """an acanthus leaf, curling forward at its tip"""
    u, v = np.meshgrid(np.linspace(-1, 1, 65), np.linspace(0, 1, 90)); w = (.42 * np.sin(np.pi * np.clip(v * .93 + .05, 0, 1)) ** .7) * (1 + .24 * (np.abs(np.sin(v * 5 * np.pi)) ** .6 - .6) * np.abs(u) ** 2); x = u * w; ribs = .035 * np.abs(np.cos(u * 5 + v * 3 * np.sign(u))) * (1 - v * .4); y = -(.16 * np.sin(v * np.pi * .8) + ribs + .30 * np.clip(v - .72, 0, 1) ** 1.3 * 2.2) + .20 * u ** 2; z = v - .55 * np.clip(v - .82, 0, 1); o = grid("leaf", np.stack([x, y, z], -1), gold); at_ = o.data.attributes.get("sharp_edge"); at_ and o.data.attributes.remove(at_); return o


lf = leaf(); lf.location = (0, 0, -50)


def along(off, step, fn, y):
    P, N, q = arch(off)
    for k in range(int(q[-1] / step)):
        i = int(np.searchsorted(q, (k + .5) * step + (q[-1] % step) / 2)); i = min(i, len(P) - 1); fn(k, (P[i, 0], y, P[i, 1]), math.atan2(N[i, 0], N[i, 1]))


along(.36, .30, lambda k, p, a: inst(lf, p, (0, a, 0), (.36, .55, .34)), Y + .16); along(.36, .30, lambda k, p, a: inst(lf, (p[0] - math.sin(a) * .16, p[1], p[2] - math.cos(a) * .16), (0, a, 0), (.26, .4, .30)), Y + .13)
along(.075, .085, lambda k, p, a: inst(bead, p, (0, a, 0), (.030, .034, .030)), Y - .065); along(.77, .115, lambda k, p, a: inst(bead, p, (0, a, 0), (.036, .045, .046)), Y - .13); along(.98, .16, lambda k, p, a: inst(bead, p, (0, a, 0), (.062, .06, .045)), Y + .06)
# the wall round it, and a keystone
P, N, _ = arch(1.0); wall = np.stack([np.stack([P[:, 0], np.full(len(P), Y + .22), P[:, 1]], -1), np.stack([np.clip(P[:, 0] + N[:, 0] * 9, -HW - .6, HW + .6), np.full(len(P), Y + .22), np.clip(P[:, 1] + N[:, 1] * 9, -1, TOP + 1)], -1)], 1); grid("wall", wall, damask, False)
f = os.path.join(C.LIBRARY, "models", "lion_head", "lion_head_2k.blend")
with bpy.data.libraries.load(f) as (s, t): t.objects = s.objects
for o in t.objects:
    if o and o.type == "MESH":
        LINK(o); o.data.materials.clear(); o.data.materials.append(gold); o.scale = (2.7,) * 3; o.location = (0, Y - .16, Z0 + H + ARCH + .02); o.rotation_euler = (math.radians(14), 0, 0)
for sx in (-1, 1):
    for k in range(7): a = sx * math.radians(26 + k * 17); inst(lf, (sx * .36 + math.sin(a) * .16, Y - .02, Z0 + H + ARCH + .55 + math.cos(a) * .2), (0, a, 0), (.55, .8, .95 - .05 * k))


# ---------------------------------------------------------------- curtain, valance, screen, stage
U, V = np.meshgrid(np.linspace(0, 1, 760), np.linspace(0, 1, 110)); PL = 8 if TALL else 17; HH = H + ARCH + .6


def drape(side, k):
    lag = np.clip(k - .13 * (1 - V) ** 1.4 * math.sin(math.pi * min(1, k)), 0, 1); half = W / 2 + .87; left = .40 if TALL else .24; wide = half * (1 - (1 - left) * lag); amp = .15 + .17 * lag; ph = U * PL * 2 * math.pi + .6 * np.sin(U * 9 + side) + .3 * np.sin(V * 3 + U * 21) + .18 * np.sin(V * 8 + U * 40)
    x = W / 2 + .75 - U * wide + .03 * np.sin(2 * ph); y = -.55 - amp * (.55 + .45 * np.cos(ph)) * (.7 + .3 * (1 - V)) + .02 * np.sin(ph * 2.3 + 4 * V) + .012 * np.sin(ph * 5 + 9 * V); y = y - .16 * math.sin(math.pi * min(1, k)) * np.sin(U * 5 + 2) * (1 - V); return np.stack([side * x, y, Z0 - .31 + V * HH], -1)


def opened(t): return ease((t - .58) / .34)


CUR = []
for s in (-1, 1):
    o = grid("Curtain", drape(s, opened(T0)), drapev)
    K = drape(s, opened(T0))[:3]; hem = grid("Hem", np.stack([K[0], K[0] + [0, -.012, .16]], 0) + [0, -.012, .05], gold); CUR.append((s, o, hem))
sw = 3 if TALL else 7; X, T = np.meshgrid(np.linspace(-W / 2 - .3, W / 2 + .3, 1100), np.linspace(0, 1, 70)); u = (X / W * sw + .5) % 1.0; sag = .55 * np.sin(math.pi * u) ** .8; top = Z0 + H + ARCH * np.sqrt(np.clip(1 - np.abs(X / (W / 2 + .3)) ** 2.6, 0, 1)); dep = .55 + sag
grid("Valance", np.stack([X, -1.12 - .20 * np.sin(math.pi * T) - .055 * np.sin(T * 30 + 5 * sag) * np.sin(math.pi * u) ** .5 - .02 * np.sin(T * 61 + X * 4), top + .3 * (1 - T) - T * dep], -1), drapev)
cu = bpy.data.curves.new("Fringe", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0075; cu.materials.append(gold); base = (top - dep)[0]
for x, zz in zip(X[0][::2], base[::2]): q = cu.splines.new("POLY"); q.points.add(2); q.points[0].co = (x, -1.15, zz + .02, 1); q.points[1].co = (x + rng.normal(0, .003), -1.16, zz - .10, 1); q.points[2].co = (x + rng.normal(0, .006), -1.15, zz - .19, 1)
q = cu.splines.new("POLY"); q.points.add(len(X[0]) - 1)
for p, x, zz in zip(q.points, X[0], base): p.co = (x, -1.17, zz + .01, 1); p.radius = 3
LINK(bpy.data.objects.new("Fringe", cu))
pw, ph_ = (1080, int(1080 * (H + ARCH) / W)); im = Image.new("L", (pw, ph_), 0); d = ImageDraw.Draw(im)
if NAMES:
    F = lambda s: ImageFont.truetype(C.BODONI, int(s)); w_ = pw / (1 if TALL else 2.0)
    if TALL: [d.text((pw / 2, ph_ * y), t, font=F(s), fill=255, anchor="mm") for t, y, s in (("Ana", .44, w_ * .27), ("&", .56, w_ * .15), ("Boris", .68, w_ * .27), ("12 . 06 . 2027", .81, w_ * .055))]
    else: [d.text((pw / 2, ph_ * y), t, font=F(s), fill=255, anchor="mm") for t, y, s in (("Ana & Boris", .56, w_ * .25), ("12 . 06 . 2027", .78, w_ * .05))]
yy, xx = np.mgrid[0:ph_, 0:pw]; tone = 1 - .80 * np.clip(np.hypot((xx / pw - .5) / .66, (yy / ph_ - .58) / .60), 0, 1) ** 1.3; tone = tone * (1 + .03 * smooth_noise((ph_, pw), 1.2, 3)); ink = np.asarray(im, np.float32) / 255
glow_ = sum(gaussian_filter(ink, pw * k) * g for k, g in ((.006, .30), (.022, .30), (.07, .35)))
pic = np.clip(np.stack([(tone * b_ if DARK else tone * w_c) + ink * i_ + glow_ * g_ for b_, w_c, i_, g_ in ((.30, 1, .95, .55), (.105, .90, .84, .30), (.045, .71, .62, .10))], -1), 0, 1); pth = os.path.join(out, "screen-%s%s.png" % (part, "-names" if NAMES else "")); Image.fromarray((pic * 255).astype(np.uint8)).save(pth)
scr, n, l, b = principled("Screen", (.03, .03, .03), .9); tx = n.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(pth); tx.extension = "EXTEND"; tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / W, 1, 1 / (H + ARCH)); mp.inputs["Location"].default_value = (.5, 0, 0); sx_ = n.new("ShaderNodeSeparateXYZ"); cx_ = n.new("ShaderNodeCombineXYZ"); l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], sx_.inputs[0]); l.new(sx_.outputs[0], cx_.inputs[0]); l.new(sx_.outputs[2], cx_.inputs[1]); l.new(cx_.outputs[0], tx.inputs[0]); l.new(tx.outputs[0], b.inputs["Emission Color"]); SCR = b; b.inputs["Emission Strength"].default_value = 2.4 if DARK else 1.15
o = grid("Screen", np.array([[(-W / 2 - .6, 0, 0), (W / 2 + .6, 0, 0)], [(-W / 2 - .6, 0, H + ARCH + .4), (W / 2 + .6, 0, H + ARCH + .4)]], float), scr); o.location = (0, .25, Z0)
grid("Stage", np.array([[(-9, .3, Z0 - .30), (9, .3, Z0 - .30)], [(-9, -2.75, Z0 - .30), (9, -2.75, Z0 - .30)]], float), boards)
pr = curve([(-2.75, -.30), (-2.86, -.31), (-2.90, -.36), (-2.86, -.42), (-2.80, -.45), (-2.80, -.62), (-2.87, -.65), (-2.87, -.72), (-2.80, -.76), (-2.80, -1.9)]); grid("Edge", np.stack([np.stack([np.full(90, x), pr[:, 0], Z0 + pr[:, 1]], -1) for x in (-9, 9)]), gold)
for k in range(int(18 / .2)): inst(lf, (-9 + .2 * k + .1, -2.80, Z0 - .625), (0, 0, 0), (.22, .16, .16))
bulb = emit("Bulb", (1, .60, .26), 14); nf = 9 if TALL else 19
for i in range(nf):
    x = (i - (nf - 1) / 2) * (W * 1.12 / nf); a_, b_ = np.meshgrid(np.linspace(0, math.pi, 41), np.linspace(0, math.pi / 2, 14)); R = .13 * (1 + .05 * np.cos(a_ * 14)); grid("Shell", np.stack([x + R * np.cos(a_) * np.sin(b_), -2.66 - R * np.cos(b_) * .9, Z0 - .30 + R * 1.2 * np.sin(a_) * np.sin(b_)], -1), gold)
    inst(bead, (x, -2.57, Z0 - .25), scale=.036).data = bead.data.copy(); bpy.context.scene.collection.objects[-1].data.materials[0] = bulb
area("Foot", (0, -2.50, Z0 - .22), (0, -.6, Z0 + 3), (W * 1.05, .10), 110 if TALL else 240, (1, .55, .28)).visible_camera = False
for sx in (-1, 1):                                                              # limelight from the boxes: along the velvet's folds, and on the walls by the arch
    area("Lime", (sx * (HW - .7), -5.6, Z0 + H * .75), (sx * W * .36, -.7, Z0 + H * .45), (.3, .3), 110 if TALL else 190, (1, .66, .46)).visible_camera = False
    area("Wash", (sx * (HW - .35), Y - .9, Z0 + .2), (sx * (HW - .3), Y + .1, Z0 + H), (.5, .1), 22, (1, .55, .28)).visible_camera = False


# ---------------------------------------------------------------- the house: walls, boxes, ceiling, chandelier
for sx in (-1, 1):
    grid("Side", np.array([[(sx * HW, y, z) for z in (-2, TOP)] for y in (Y + .3, BACK)], float), damask, False)
    pil = curve([(0, 0), (.10, 0), (.10, .10), (.14, .12), (.14, .16), (.18, .20), (.18, .60), (.14, .64), (.14, .68), (.10, .70), (.10, .80), (0, .80)])
    for y in np.arange(-3.4, BACK, -3.6):
        grid("Pil", np.stack([np.stack([sx * (HW - pil[:, 0] * 1.5), y - pil[:, 1], np.full(90, z)], -1) for z in (-1, TOP - .8)]), gold)
        for tier, z in enumerate((3.3, 6.5) if TALL else (2.6, 5.2)):              # a box: a bowed gilt front, a velvet rail, dark behind
            c = y - 2.2; a = np.linspace(-math.pi / 2, math.pi / 2, 60); bow = curve([(0, 0), (.10, .02), (.20, .10), (.34, .30), (.36, .42), (.30, .50), (.30, .60), (.40, .66), (.42, .72), (.34, .78), (.30, .80)]); rr = 1.05
            grid("Box", np.stack([np.stack([sx * (HW - (rr * .55 + bow[:, 0]) * math.cos(t_)), c + (rr + bow[:, 0]) * math.sin(t_), z - .8 + bow[:, 1]], -1) for t_ in a]), gold)
            grid("Rail", np.stack([np.stack([sx * (HW - (rr * .55 + .34 + .09 * np.cos(q_)) * math.cos(t_)), c + (rr + .34 + .09 * np.cos(q_)) * math.sin(t_), z + .03 + .07 * np.sin(q_)], -1) for t_ in a for q_ in [np.linspace(0, 2 * math.pi, 16)]]), seatv)
            for t_ in a[4:-4:6]: inst(lf, (sx * (HW - (rr * .55 + .33) * math.cos(t_)), c + (rr + .33) * math.sin(t_), z - .56), (0, 0, sx * (-math.pi / 2 + t_ * -1) * -1 if sx < 0 else math.pi * 1.5 + t_), (.30, .22, .30))
            grid("Dark", np.array([[(sx * (HW - .02), c + dy, zz) for zz in (z, z + 1.75)] for dy in (-.95, .95)], float), principled("dark", (.012, .004, .004), 1)[0], False)
            for dy in (-1, 1): grid("Boxdrape", np.stack([np.stack([sx * (HW - .10 - .05 * np.cos(np.linspace(0, 26, 120))), c + dy * (1.0 - np.linspace(0, .42, 120) * (.45 + .55 * abs(v_ - .35) ** .7)), np.full(120, z + 1.8 * v_)], -1) for v_ in np.linspace(0, 1, 30)]), drapev)
        for z in ((4.9, 2.0) if TALL else (4.0, 1.9)):
            for dy in (-.13, .13): inst(bead, (sx * (HW - .50), y - .40 + dy, z), scale=(.055, .055, .075)).data = bead.data.copy(); bpy.context.scene.collection.objects[-1].data.materials[0] = bulb
            inst(lf, (sx * (HW - .34), y - .40, z - .42), (0, 0, sx * -math.pi / 2), (.35, .5, .42)); point((sx * (HW - .62), y - .40, z + .05), 22 if TALL else 30, (1, .55, .25), .08)
a = np.linspace(0, math.pi, 90); rise = 1.1
grid("Vault", np.stack([np.stack([HW * np.cos(a), np.full(90, y), TOP - .5 + rise * np.sin(a) ** .8], -1) for y in np.linspace(Y + .3, BACK, 60)]), cream)
for y in np.arange(-3.8, BACK, -1.8):
    rb = curve([(0, 0), (.06, .02), (.10, .10), (.13, .20), (.10, .30), (.06, .38), (0, .40)]); grid("Rib", np.stack([np.stack([(HW - rb[:, 0]) * math.cos(t_), y - rb[:, 1], TOP - .5 + (rise - rb[:, 0]) * math.sin(t_) ** .8], -1) for t_ in a]), gold)
    for t_ in np.linspace(.35, math.pi - .35, 9): inst(lf, (HW * .97 * math.cos(t_), y - 1.1, TOP - .53 + rise * .97 * math.sin(t_) ** .8), (math.pi / 2, 0, 0), (.6, .6, .3))
for sx in (-1, 1): area("Cove", (sx * (HW - .5), -9, TOP - .9), (sx * (HW - 1.6), -9, TOP + 1), (.15, 14), 34, (1, .55, .28)).visible_camera = False
f = os.path.join(C.LIBRARY, "models", "Chandelier_03", "Chandelier_03_2k.blend")
with bpy.data.libraries.load(f) as (s, t): t.objects = s.objects
ch = [o for o in t.objects if o and o.type == "MESH"]
for y, k in ((-5.0, 2.1), (-11.0, 2.1)):
    for o in ch: c = bpy.data.objects.new("ch", o.data); LINK(c); c.scale = (k,) * 3; c.location = (0, y, TOP + .5); c.rotation_euler[2] = .3
    for q_ in range(12): a_ = q_ * math.pi / 6; inst(bead, (.80 * math.cos(a_) * k / 2.5, y + .80 * math.sin(a_) * k / 2.5, TOP + .5 - .60 * k), scale=(.028, .028, .06)).data = bead.data.copy(); bpy.context.scene.collection.objects[-1].data.materials[0] = emit("flame%d" % q_, (1, .60, .28), 26) if q_ == 0 and y > -6 else bpy.data.materials["flame0"]
    point((0, y, TOP + .5 - .68 * k), 60, (1, .60, .32), .35)


# ---------------------------------------------------------------- the seats
def seat():
    P = bpy.data.objects.new("seat", None); s, v = np.meshgrid(np.linspace(0, 2 * math.pi, 65), np.linspace(-1, 1, 36)); hw = .285; r_ = np.sqrt(np.clip(1 - np.abs(v) ** 5, 0, 1)); sgn = lambda q, p: np.sign(q) * np.abs(q) ** p
    crown = .06 * (1 - np.abs(np.cos(s)) ** 2.4); X_ = hw * sgn(np.cos(s), .55) * (.94 + .06 * r_); Y_ = .075 * sgn(np.sin(s), .8) * r_ ** .8 ; Z_ = .66 + .36 * v + np.clip(v, 0, 1) * .09 * (1 - np.abs(X_ / hw) ** 2.6); back = grid("back", np.stack([X_, Y_ - .12 * v, Z_], -1), seatv)
    cush = grid("cush", np.stack([hw * .97 * sgn(np.cos(s), .5), .30 + .24 * sgn(np.sin(s), .5), .40 + .085 * v], -1), seatv); arm = grid("arm", np.stack([.33 + .032 * sgn(np.cos(s), .6), .16 + .25 * sgn(np.sin(s), .6), .60 + .022 * v], -1), walnut); leg = grid("leg", np.stack([.33 + .024 * sgn(np.cos(s), .4), .16 + .16 * sgn(np.sin(s), .4), .29 + .30 * v], -1), gold)
    q = bpy.data.curves.new("piping", "CURVE"); q.dimensions = "3D"; q.bevel_depth = .009; q.materials.append(gold); sp = q.splines.new("POLY"); sp.points.add(40)
    for p, a in zip(sp.points, np.linspace(-1, 1, 41)): e = 1 - abs(a) ** 9; p.co = (a * .278, -.185, .60 + .30 * (1 - abs(a) ** 14) + .10 * (1 - abs(a) ** 2.6) * (abs(a) < 2), 1)
    pip = bpy.data.objects.new("piping", q); LINK(pip); return [back, cush, arm, leg, pip]


parts = seat(); [setattr(p, "location", (0, 0, -50)) for p in parts]; pitch = .69
def floor(y): return -.65 + .115 * max(0, -y - 4)
for r in range(12):
    y = -4.4 - 1.0 * r; m = int(HW / pitch) - 0
    for i in range(-m, m + 1):
        x = (i + .5 * (r % 2)) * pitch
        if abs(x) > HW - .7: continue
        yy_ = y + .035 * x * x; up = rng.random() < .35
        for p in parts: inst(p, (x, yy_, floor(y)), (0, 0, x * .07))
grid("Floor", np.array([[(x, y, floor(y)) for x in (-HW, HW)] for y in (-2.7, -4, BACK)], float), carpet, False)


# ---------------------------------------------------------------- the projector: two spoked reels, film, a brass lens
steel, *_ = principled("Steel", (.42, .41, .40), .28, 1); iron = principled("Iron", (.018, .018, .020), .38, .6)[0]; celluloid, _, _, cb = principled("Film", (.05, .022, .012), .16); cb.inputs["Coat Weight"].default_value = .8
br = brass("LensBrass", (.80, .52, .20), .18, False); px, py, pz = PROJ


def reel(loc, spin, full=.7):
    R = .30; e = []
    for side in (-.022, .022):
        for r0, r1 in ((.262, R), (.045, .085)): o = lathe([(r0, -.0025), (r1, -.0025), (r1, .0025), (r0, .0025), (r0, -.0025)], steel, 128); e.append((o, side))
        for k in range(6):
            a = k * math.pi / 3; t = np.linspace(0, 1, 20); wd = .017 + .020 * np.abs(2 * t - 1) ** 2; rr = .075 + t * .195; q = np.stack([np.stack([rr * math.cos(a) - s * wd * math.sin(a), rr * math.sin(a) + s * wd * math.cos(a), np.zeros(20)], -1) for s in (-1, 1)]); o = grid("spoke", q, steel); o.modifiers.new("s", "SOLIDIFY").thickness = .004; e.append((o, side))
    rf = .06 + .19 * full; zz = np.linspace(-.0175, .0175, 2); e.append((lathe([(rf + .0006 * (i % 2), -.0175 + i * .035 / 40) for i in range(41)], celluloid, 128), 0)); disc = [(.05 + (rf - .05) * i / 90, .0175 + .0007 * (i % 2)) for i in range(91)]; e += [(lathe(disc, celluloid, 128), 0), (lathe([(r, -z) for r, z in disc], celluloid, 128), 0)]
    E = bpy.data.objects.new("reel", None); LINK(E); E.location = loc; E.rotation_euler = (spin, math.pi / 2, 0)
    for o, z in e: o.parent = E; o.location = (0, 0, z)
    E.rotation_mode = "ZYX"; E.rotation_euler = (0, math.pi / 2, spin); return E


RL = [reel((px + .11, py - .28, pz + .44), .3 + T0 * 9, .62), reel((px + .11, py - .52, pz - .40), 1.1 + T0 * 11, .34)]
def cube(size, loc, mat, bv=.012): bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.scale = size; bpy.ops.object.transform_apply(location=False, scale=True); o.data.materials.append(mat); m = o.modifiers.new("b", "BEVEL"); m.width = bv; m.segments = 4; bpy.ops.object.shade_auto_smooth(angle=.6); return o
cube((.20, .52, .30), (px, py - .42, pz), iron, .025); cube((.05, .12, .62), (px + .02, py - .30, pz + .24), iron); cube((.36, .5, .05), (px, py - .42, pz - .42), iron)
barrel = lathe([(.030, -.16), (.060, -.16), (.060, -.10), (.066, -.095), (.066, -.05), (.060, -.045), (.060, .02), (.074, .03), (.078, .05), (.078, .075), (.072, .082), (.058, .080), (.055, .055), (.050, .0)], br, 96); barrel.location = (px, py, pz); aimq = (Vector((0, 0, Z0 + H * .53)) - PROJ).to_track_quat("Z", "Y"); barrel.rotation_mode = "QUATERNION"; barrel.rotation_quaternion = aimq
hot = lathe([(.0001, .058), (.03, .055), (.053, .046)], emit("Hot", (1, .84, .60), 45), 64); hot.location = PROJ; hot.rotation_mode = "QUATERNION"; hot.rotation_quaternion = aimq
fl = bpy.data.curves.new("strip", "CURVE"); fl.dimensions = "3D"; fl.extrude = .0175; fl.materials.append(celluloid); q = fl.splines.new("BEZIER"); pts = [(px + .11, py - .10, pz + .50), (px + .10, py - .055, pz + .22), (px + .10, py - .13, pz + .10), (px + .10, py - .12, pz - .05), (px + .10, py - .06, pz - .18), (px + .11, py - .36, pz - .32)]; q.bezier_points.add(len(pts) - 1)
for bp, p in zip(q.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
LINK(bpy.data.objects.new("strip", fl)); area("Booth", (px + .9, py - 1.3, pz + .9), PROJ - Vector((0, .3, 0)), (.3, .3), 9, (1, .62, .34)).visible_camera = False; area("Booth2", (px - .8, py - .1, pz + .6), PROJ - Vector((0, .3, 0)), (.1, .5), 5, (.6, .75, 1)).visible_camera = False


# ---------------------------------------------------------------- the beam, the haze and its dust
sp = bpy.data.lights.new("Beam", "SPOT"); sp.energy = 7000; sp.color = (1, .86, .64); sp.shadow_soft_size = .012; sp.spot_size = 2 * math.atan(max(W, H + ARCH) / 2 * 1.10 / abs(py)); sp.spot_blend = .08; so = bpy.data.objects.new("Beam", sp); so.location = PROJ + aimq @ Vector((0, 0, .10)); LINK(so); so.rotation_euler = (Vector((0, 0, Z0 + H * .53)) - PROJ).to_track_quat("-Z", "Y").to_euler()
sp.use_nodes = True; n, l = sp.node_tree.nodes, sp.node_tree.links; em = n["Emission"]; tc = n.new("ShaderNodeTexCoord"); sx3 = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Normal"], sx3.inputs[0]); dv = []
for i in (0, 1): q = n.new("ShaderNodeMath"); q.operation = "DIVIDE"; l.new(sx3.outputs[i], q.inputs[0]); l.new(sx3.outputs[2], q.inputs[1]); dv.append(q.outputs[0])
cv = n.new("ShaderNodeCombineXYZ"); l.new(dv[0], cv.inputs[0]); l.new(dv[1], cv.inputs[1]); no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 44; no.inputs["Detail"].default_value = 3; l.new(cv.outputs[0], no.inputs["Vector"]); rm = n.new("ShaderNodeMapRange"); rm.inputs["From Min"].default_value = .38; rm.inputs["From Max"].default_value = .66; rm.inputs["To Min"].default_value = .25; rm.inputs["To Max"].default_value = 1.9; l.new(no.outputs["Fac"], rm.inputs["Value"]); prev = rm.outputs[0]
for i, hw_ in ((0, (W / 2 + .1) / abs(py)), (1, ((H + ARCH) / 2 + .1) / abs(py))):
    ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; l.new(dv[i], ab.inputs[0]); lt = n.new("ShaderNodeMapRange"); lt.inputs["From Min"].default_value = hw_; lt.inputs["From Max"].default_value = hw_ * .94; l.new(ab.outputs[0], lt.inputs["Value"]); mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; l.new(prev, mu.inputs[0]); l.new(lt.outputs[0], mu.inputs[1]); prev = mu.outputs[0]
l.new(prev, em.inputs["Strength"])     # film grain on the glass: it combs the beam into rays
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (BACK - 1.6) / 2, TOP / 2)); hz = bpy.context.active_object; hz.scale = (2 * HW + 1, abs(BACK) - 2, TOP + 4); hm = bpy.data.materials.new("Haze"); hm.use_nodes = True; hn, hl = hm.node_tree.nodes, hm.node_tree.links; hn.remove(hn["Principled BSDF"]); vs = hn.new("ShaderNodeVolumeScatter"); vs.inputs["Color"].default_value = (1, .93, .84, 1); vs.inputs["Density"].default_value = .012; vs.inputs["Anisotropy"].default_value = .10; hl.new(vs.outputs[0], hn["Material Output"].inputs["Volume"]); hz.data.materials.append(hm)
spk = principled("Mote", (.9, .85, .75), .8)[0]; k = 5200; t = rng.uniform(.01, .93, k) ** 1.0; end = Vector((0, 0, Z0 + H * .53)); c = np.array(PROJ)[None] * (1 - t[:, None]) + np.array(end)[None] * t[:, None]; c[:, 0] += rng.uniform(-1, 1, k) * W / 2 * t; c[:, 2] += rng.uniform(-1, 1, k) * H / 2 * t; r = rng.uniform(.0006, .0022, k); D = np.array([(1, 0, -.7), (-1, 0, -.7), (0, 1, .7), (0, -1, .7)]) * .7; vv = (c[:, None] + D[None] * r[:, None, None]).reshape(-1, 3); ff = np.concatenate([np.arange(k)[:, None] * 4 + np.array(q)[None] for q in ((0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3))]); me = bpy.data.meshes.new("motes"); me.from_pydata(vv.tolist(), [], ff.tolist()); me.materials.append(spk); LINK(bpy.data.objects.new("motes", me))

hc = bpy.data.collections.new("haze"); hc.objects.link(hz); hc.objects.link(bpy.data.objects["motes"]); so.light_linking.receiver_collection = hc
s2 = bpy.data.lights.new("Even", "SPOT"); s2.energy = 3000; s2.color = (1, .84, .62); s2.shadow_soft_size = .012; s2.spot_size = sp.spot_size; s2.spot_blend = 1; o2 = bpy.data.objects.new("Even", s2); LINK(o2); o2.location = so.location; o2.rotation_euler = so.rotation_euler
ec = bpy.data.collections.new("house"); [ec.objects.link(o) for o in sc.objects if o.type in ("MESH", "CURVE") and o is not hz]; o2.light_linking.receiver_collection = ec

# ---------------------------------------------------------------- the one shot
far = 14.2 if TALL else 14.6; mid = Z0 + H * .5 + .35
KEY = [(.00, (px + .74, py + .60, pz + .20), (px + .03, py - .13, pz + .07), 34), (.15, (px + .80, py + .62, pz + .17), (px + .02, py + .02, pz + .03), 32), (.27, (px + 1.0, py + .30, pz + .12), (px + .1, py + 3.0, pz - .35), 26), (.42, (px + .80, py + .9, pz - .25), (0, -4, mid + .55), 25), (.64, (.35, -14.4, 3.0), (0, 0, mid + .30), 25), (1.0, (0, -far, 2.75), (0, 0, mid + (.40 if TALL else .1)), 29.5 if TALL else 27)]
Q_ = np.linspace(-.25, 1.25, 1501); PATH = gaussian_filter(np.stack([np.interp(Q_, [k[0] for k in KEY], v) for v in np.array([(*k[1], *k[2], k[3]) for k in KEY]).T], 1), (55, 0), mode="nearest")      # one path, never stopping


def at(t):
    v = [np.interp(t, Q_, PATH[:, i]) for i in range(7)]; return np.array(v[:3]), np.array(v[3:6]), float(v[6])


def finish(name):
    """what a real lens adds: halation round the bright parts, and grain"""
    im = np.asarray(Image.open(name + ".png").convert("RGB"), np.float32) / 255; h, w = im.shape[:2]; hi = np.clip(im - .75, 0, 1); im = im + sum(gaussian_filter(hi, (w * k, w * k, 0)) * g for k, g in ((.006, .3), (.03, .3), (.10, .3))); im += gaussian_filter(rng.standard_normal((h, w)), .7)[..., None] * .008; Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(name + ".jpg", quality=93)


def look(t, cam=None):
    p, a, L = at(t); near = t < .34; f = 1.8 + 14 * ease((t - .10) / .22); d = (Vector(p) - PROJ).length * (1 + 9 * ease((t - .12) / .20))
    if cam is None: return camera(tuple(p), tuple(a), L, f if near else None, d if near else None)
    cam.location = p; cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = L; cam.data.dof.use_dof = near
    if near: cam.data.dof.aperture_fstop = f; cam.data.dof.focus_distance = d


cam = look(T0); print("BUILT", round(time.time() - T_, 1))
if "film" in A:
    N = 144; d_ = os.path.join(out, part + "-film" + ("-quick" if QUICK else "-test" if TEST else "")); os.makedirs(d_, exist_ok=True); a_, b_ = [int(q) for q in next((q[2:] for q in A if q.startswith("f=")), "0-%d" % N).split("-")]; dust_ = bpy.data.objects["motes"]; dust0 = dust_.location.copy()
    for f in range(a_, b_):
        t = f / (N - 1); k = opened(t)
        if f == a_ or k != opened((f - 1) / (N - 1)):
            for s, o, hem in CUR:
                P = drape(s, k); o.data.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); o.data.update(); hem.data.vertices.foreach_set("co", (np.stack([P[0], P[0] + [0, -.012, .16]], 0) + [0, -.012, .05]).reshape(-1).astype(np.float32)); hem.data.update()
        for E, q0, q1 in zip(RL, (.3, 1.1), (9, 11)): E.rotation_euler[2] = q0 + t * q1
        flick = 1 + .05 * math.sin(f * 2.4) + .03 * math.sin(f * 5.1); strike = ease(t / .06) * (1 if t > .07 else .55 + .45 * (f % 2)); sp.energy = 7000 * flick * max(.02, strike); s2.energy = 3000 * flick * max(.02, strike)
        SCR.inputs["Emission Strength"].default_value = 2.4 * flick * ease((t - .70) / .20); dust_.location = dust0 + Vector((.10 * math.sin(t * 5), .5 * t, .12 * math.sin(t * 3.4))); look(t, cam); n_ = os.path.join(d_, "%03d" % f); render_still(n_ + ".png"); finish(n_)
else:
    name = os.path.join(out, "%s-%03d%s%s" % (part, round(T0 * 100), "-names" if NAMES else "", "-test" if TEST else "")); render_still(name + ".png"); finish(name)
print("RENDERED", round(time.time() - T_, 1))
