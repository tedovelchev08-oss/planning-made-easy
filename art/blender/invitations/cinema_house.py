"""The Picture House's opening: velvet curtains draw apart on a silver screen as the projector catches.
The last picture is the first screen's own ground.
Run:  blender -b --python-use-system-env -P art/blender/invitations/cinema_house.py -- <tall|wide> <out> [frame] [cut]
cut: the last frame with the screen cut away, so a photo or the credits can play behind the velvet"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
from common import *  # noqa: E402,F403

part, out = args(); CUT = sys.argv[-1] == "cut"; one = next((int(a) for a in sys.argv[-2:] if a.isdigit()), None)
TALL = part == "tall"; FRAMES = 84
sc = reset(1080 if TALL else 1920, 1920 if TALL else 1080, 72); LINK = sc.collection.objects.link
# metres; the screen stands at y = 0, the audience looks along +y from below zero
W = 5.2 if TALL else 12.8; H = 8.3 if TALL else 5.45; Z0 = 1.05
sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.022, 0.018, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
velvet, vn, vl, vb = principled("Velvet", (0.23, 0.004, 0.018), 0.75); vb.inputs["Sheen Weight"].default_value = 0.9; vb.inputs["Sheen Roughness"].default_value = 0.35
vb.inputs["Sheen Tint"].default_value = (1.0, 0.34, 0.36, 1)
gold = principled("Gold", (0.86, 0.55, 0.20), 0.28, 1.0)[0]
boards = scanned("Boards", "walnut_veneer_02", 1.6, tint=(0.75, 0.42, 0.26), rough=(0.12, 0.3), bump=0.15)


def grid(name, P, mat, smooth=True):
    h, w = P.shape[:2]; idx = np.arange(h * w).reshape(h, w)
    f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3).tolist(), [], f.tolist()); me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); o = bpy.data.objects.new(name, me); LINK(o)
    return o


U, V = np.meshgrid(np.linspace(0, 1, 620), np.linspace(0, 1, 90)); PL = 9 if TALL else 17


def drape(side, k):
    """one half of the curtain, drawn open by k; the hem hangs back a little behind the runners"""
    lag = np.clip(k - 0.09 * (1 - V) ** 1.4 * math.sin(math.pi * min(1, k)), 0, 1); half = W / 2 + 0.75
    left = 0.42 if TALL else 0.20; wide = half * (1 - (1 - left) * lag)                       # what's left of its width
    amp = 0.15 + 0.17 * lag; ph = U * PL * 2 * math.pi
    ph = ph + 0.5 * np.sin(U * 9 + side) + 0.25 * np.sin(V * 3 + U * 21)
    x = half - U * wide + 0.022 * np.sin(2 * ph); y = -0.95 - amp * (0.55 + 0.45 * np.cos(ph)) * (0.75 + 0.25 * (1 - V)) + 0.02 * np.sin(ph * 2.3 + 4 * V)
    y = y - 0.10 * math.sin(math.pi * min(1, k)) * np.sin(U * 5 + 2) * (1 - V)
    z = Z0 - 0.31 + V * (H + 0.9)
    return np.stack([side * x, y, z], -1)


def ease(t): t = min(1, max(0, t)); return t * t * t * (t * (6 * t - 15) + 10)
OPEN = [ease((f - 14) / 58) for f in range(FRAMES)]
for s in (-1, 1):
    o = grid("Curtain", drape(s, 0), velvet); o.shape_key_add(name="Basis")
    n = 13; keys = np.linspace(0, 1, n)
    ks = []
    for q in keys[1:]:
        sk = o.shape_key_add(name="k%.2f" % q); sk.data.foreach_set("co", drape(s, q).reshape(-1).astype(np.float32)); ks.append(sk)
    for f, k in enumerate(OPEN):                                   # each frame lies between two of the drawn shapes
        p = k * (n - 1); i = min(n - 2, int(p)); r = p - i
        for j, sk in enumerate(ks):
            sk.value = (1 - r) if j == i - 1 else r if j == i else 0
            sk.keyframe_insert("value", frame=f)
    # its gold hem moves with it
# the valance: three rows of swags with a gold fringe
sw = 3 if TALL else 7; X, T = np.meshgrid(np.linspace(-W / 2 - 1.6, W / 2 + 1.6, 1100), np.linspace(0, 1, 46))
u = (X / W * sw) % 1.0; sag = 0.42 * np.sin(math.pi * u) ** 0.8; top = Z0 + H + 0.35; rise = 1.6
dep = 0.70 + sag; z = top + rise * (1 - T) ** 2 - T * dep; y = -1.42 - 0.16 * np.sin(math.pi * T) - 0.055 * np.sin(T * 22 + 5 * sag) * np.sin(math.pi * u) ** .5
grid("Valance", np.stack([X, y, z], -1), velvet)
xs = np.arange(-W / 2 - 1.5, W / 2 + 1.5, 0.020)
fr = []
for x in xs:
    d = 0.70 + 0.42 * math.sin(math.pi * ((x / W * sw) % 1.0)) ** 0.8; fr.append((x, top - d))
cu = bpy.data.curves.new("Fringe", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0085; cu.materials.append(gold)
for x, z_ in fr:
    s_ = cu.splines.new("POLY"); s_.points.add(1); s_.points[0].co = (x, -1.44, z_ + .02, 1); s_.points[1].co = (x, -1.44, z_ - 0.15, 1)
s_ = cu.splines.new("POLY"); s_.points.add(len(fr) - 1)
for p, (x, z_) in zip(s_.points, fr): p.co = (x, -1.46, z_ + .01, 1); p.radius = 2.4
LINK(bpy.data.objects.new("Fringe", cu))
# the silver screen: a little brighter in the middle, as a projector throws it
scr = bpy.data.materials.new("Screen"); scr.use_nodes = True; n_ = scr.node_tree.nodes; l_ = scr.node_tree.links; n_.clear()
em = n_.new("ShaderNodeEmission"); g = n_.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; mp = n_.new("ShaderNodeMapping"); tc = n_.new("ShaderNodeTexCoord")
mp.inputs["Scale"].default_value = (1.35 / W, 1, 1.35 / H); mp.inputs["Location"].default_value = (0, 0, 0)
l_.new(tc.outputs["Object"], mp.inputs[0]); l_.new(mp.outputs[0], g.inputs[0]); r_ = n_.new("ShaderNodeValToRGB"); l_.new(g.outputs[0], r_.inputs[0])
r_.color_ramp.interpolation = "EASE"; r_.color_ramp.elements[0].color = (0.50, 0.40, 0.27, 1); r_.color_ramp.elements[1].color = (1.0, 0.89, 0.70, 1); r_.color_ramp.elements[1].position = 0.75
l_.new(r_.outputs[0], em.inputs[0]); l_.new(em.outputs[0], n_.new("ShaderNodeOutputMaterial").inputs[0])
lamp = [0.0] * 20 + [0.5, 0.12, 0.75, 0.2, 0.85, 0.55, 0.9, 0.75, 0.95, 0.85]
for f in range(FRAMES):
    em.inputs[1].default_value = 0.02 + 1.03 * (lamp[f] if f < len(lamp) else 1); em.inputs[1].keyframe_insert("default_value", frame=f)
q = grid("Screen", np.stack(np.meshgrid(np.linspace(-W / 2 - 1, W / 2 + 1, 2), np.linspace(-H / 2 - .3, H / 2 + .6, 2)), -1)[..., [0, 0, 1]] * np.array([1, 0, 1]), scr); q.location = (0, 0, Z0 + H / 2)
grid("Stage", np.array([[(-9, 0.3, Z0 - .30), (9, 0.3, Z0 - .30)], [(-9, -2.35, Z0 - .30), (9, -2.35, Z0 - .30)]], float), boards)
# the stage's edge: gilt moulding, and the footlights in their brass shells
prof = [(-2.35, -.30), (-2.42, -.30), (-2.46, -.34), (-2.44, -.40), (-2.40, -.43), (-2.40, -.52), (-2.45, -.55), (-2.45, -.60), (-2.40, -.64), (-2.40, -1.6)]
grid("Edge", np.array([[(x, y_, Z0 + z_) for y_, z_ in prof] for x in (-9, 9)], float), gold, False)
bulb = bpy.data.materials.new("Bulb"); bulb.use_nodes = True; bulb.node_tree.nodes.clear(); be = bulb.node_tree.nodes.new("ShaderNodeEmission"); be.inputs[0].default_value = (1, 0.66, 0.32, 1); be.inputs[1].default_value = 9
bulb.node_tree.links.new(be.outputs[0], bulb.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
nf = 7 if TALL else 15
for i in range(nf):
    x = (i - (nf - 1) / 2) * (W / nf) * 1.02
    A, B = np.meshgrid(np.linspace(0, math.pi, 24), np.linspace(0, math.pi / 2, 12)); R = 0.115
    grid("Shell", np.stack([x + R * np.cos(A) * np.sin(B + .0), -2.26 - R * np.cos(B) * .9, Z0 - .30 + R * 1.15 * np.sin(A) * np.sin(B)], -1), gold)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.040, location=(x, -2.17, Z0 - .25)); bpy.context.active_object.data.materials.append(bulb)
d = area("Foot", (0, -2.10, Z0 - .18), (0, -0.9, Z0 + 2.4), (W, 0.12), 46 if TALL else 120, (1.0, 0.62, 0.36)); d.visible_camera = False
# the front rows, seen from behind
seat, *_x, sb = principled("Seat", (0.20, 0.008, 0.014), 0.7); sb.inputs["Sheen Weight"].default_value = 0.7; sb.inputs["Sheen Tint"].default_value = (1, 0.4, 0.3, 1)
for r, (yy, zz, pitch) in enumerate(((-3.7, -0.34, 0.74), (-4.7, -0.70, 0.74))):
    m = 12 if not TALL else 7
    for i in range(-m, m + 1):
        x = (i + 0.5 * (r % 2)) * pitch; S, Q = np.meshgrid(np.linspace(-1, 1, 30), np.linspace(-1.4, 1, 26))
        hz = 0.90 + 0.13 * (1 - np.abs(S) ** 2.6); wd = 0.335 * (1 - 0.06 * np.clip(Q, 0, 1))
        yb = yy - 0.10 * (1 - np.abs(S) ** 6) * np.sin(math.pi * np.clip(Q, 0.02, .98)) ** .4
        grid("Seat", np.stack([x + S * wd, yb, zz + Q * hz], -1), seat)
        c = bpy.data.curves.new("Rim", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 0.014; c.materials.append(gold); s2 = c.splines.new("POLY"); s2.points.add(29)
        for p, a in zip(s2.points, np.linspace(-1, 1, 30)): p.co = (x + a * .318, yy - .015, zz + 0.90 + 0.13 * (1 - abs(a) ** 2.6), 1)
        LINK(bpy.data.objects.new("Rim", c))
area("House", (-3, -7, 7.5 if TALL else 6.0), (0, -1, 3 if TALL else 2), (3, 1.5), 230 if TALL else 250, (1.0, 0.62, 0.42)).visible_camera = False
area("House2", (3.4, -6, 7.0 if TALL else 5.6), (0.6, -1, 4), (2, 1.5), 110 if TALL else 120, (1.0, 0.50, 0.38)).visible_camera = False
beam = area("Projector", (0, -9, 6.2), (0, 0, 4), (0.3, 0.3), 0, (1.0, 0.9, 0.74)); beam.visible_camera = False
far = 10.6 if TALL else 13.4; mid = 4.25 if TALL else 2.72
cam = camera((0, -far, 2.6), (0, 0, mid), lens=50)
for f in range(FRAMES):                                          # walk down the aisle while it opens
    t = ease(f / (FRAMES - 1)); cam.location = (0, -(far + 1.3 * (1 - t)), 2.9 - .15 * t); cam.data.lens = (34 if TALL else 35); cam.keyframe_insert("location", frame=f)
    cam.rotation_euler = (mathutils.Vector((0, 0, mid)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("rotation_euler", frame=f)
if one is not None:
    sc.frame_set(one)
    if CUT:                                                       # lit by the screen still, but the camera sees through it
        sc.render.film_transparent = True; lp = n_.new("ShaderNodeLightPath"); mx = n_.new("ShaderNodeMixShader"); ho = n_.new("ShaderNodeHoldout"); om = next(x for x in n_ if x.type == "OUTPUT_MATERIAL")
        l_.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); l_.new(em.outputs[0], mx.inputs[1]); l_.new(ho.outputs[0], mx.inputs[2]); l_.new(mx.outputs[0], om.inputs[0])
    render_still(os.path.join(out, "cinema-%s-%s.png" % (part, "cut" if CUT else "%03d" % one)))
else:
    d_ = os.path.join(out, "cinema-%s_frames" % part); os.makedirs(d_, exist_ok=True); sc.cycles.samples = 56
    sc.frame_start = 0; sc.frame_end = FRAMES - 1; sc.render.filepath = os.path.join(d_, "f"); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(animation=True)
