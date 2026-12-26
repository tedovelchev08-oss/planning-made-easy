"""MIRROR PALACE: two mirrored doors in gilt frames open onto a hall of mirrors lit by candles.
The doors and the hall are modelled here; the chandelier is Poly Haven's (CC0, in the library).

Run:  blender -b --python-use-system-env -P art/blender/invitations/mirror_hall.py -- <tall|wide> <out> [test]
`tall` is for phones (720 x 1280), `wide` for laptops (1280 x 720). 84 frames at 24 a second."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
from common import *  # noqa: E402,F403

shape, out = args()
quick = sys.argv[-1] == "test"
W, H = (720, 1280) if shape == "tall" else (1280, 720)
sc = reset(W, H, 64)
world((0.010, 0.008, 0.007), 0.25)
sc.cycles.max_bounces = 14; sc.cycles.glossy_bounces = 12; sc.cycles.diffuse_bounces = 3
sc.cycles.sample_clamp_indirect = 6; sc.cycles.use_light_tree = True
rng = np.random.default_rng(4)
F_OPEN, F_END = 46, 84
LINK = sc.collection.objects.link


def box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 3
    return o


def arch(name, w, h, thick, mat):
    """an arched panel standing in the xz plane, facing -y, its foot at the origin"""
    r = w / 2
    pts = [(-r, 0), (r, 0)] + [(r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    bm = bmesh.new()
    a = [bm.verts.new((x, -thick, z)) for x, z in pts]; b = [bm.verts.new((x, 0, z)) for x, z in pts]; k = len(pts)
    bm.faces.new(a); bm.faces.new(b)
    for i in range(k):
        bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); LINK(o)
    return o


def mirror(name, tint=(0.86, 0.80, 0.70), age=0.5):
    """old glass: silver gone faintly warm, clouded in places"""
    m, n, l, b = principled(name, tint, 0.03, 1.0)
    v = coords(n, l, 1.0)
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = 0.72
    l.new(v, nz.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = 0.50; r.color_ramp.elements[1].position = 0.78
    r.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1); r.color_ramp.elements[1].color = (age * 0.6,) * 3 + (1,)
    l.new(nz.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs["Color"], b.inputs["Roughness"])
    c = n.new("ShaderNodeValToRGB"); c.color_ramp.elements[0].position = 0.55; c.color_ramp.elements[1].position = 0.85
    c.color_ramp.elements[0].color = (*tint, 1); c.color_ramp.elements[1].color = (tint[0] * 0.42, tint[1] * 0.36, tint[2] * 0.30, 1)
    l.new(nz.outputs["Fac"], c.inputs["Fac"]); l.new(c.outputs["Color"], b.inputs["Base Color"])
    return m


gilt = principled("Gilt", (0.83, 0.55, 0.24), 0.30, 1.0)[0]
old = mirror("OldMirror"); clean = mirror("HallMirror", (0.90, 0.86, 0.78), 0.12)
wall = scanned("Wall", "Plaster001", 1.8, tint=(0.46, 0.40, 0.33), rough=(0.6, 0.85), bump=0.25, depth=0.002)
dark = scanned("Outer", "Plaster001", 1.8, tint=(0.07, 0.06, 0.055), rough=(0.7, 0.9), bump=0.3, depth=0.002)
stone = scanned("Floor", "Marble016", 1.6, tint=(0.42, 0.37, 0.32), rough=(0.06, 0.18), bump=0.0, rot=(0, 0, 24))
wax = principled("Wax", (0.86, 0.78, 0.62), 0.45)[0]
wax.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.4
fl = bpy.data.materials.new("Flame"); fl.use_nodes = True; fl.node_tree.nodes.clear()
e_ = fl.node_tree.nodes.new("ShaderNodeEmission"); e_.inputs["Color"].default_value = (1.0, 0.66, 0.32, 1); e_.inputs["Strength"].default_value = 38
fl.node_tree.links.new(e_.outputs[0], fl.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])

# ---- the hall
HW, HH, Y0, Y1 = 2.3, 5.2, 0.25, 17.0
ground(stone, 60)
box("L", -HW - 0.2, -HW, Y0, Y1, 0, HH, wall); box("R", HW, HW + 0.2, Y0, Y1, 0, HH, wall)
box("End", -HW, HW, Y1, Y1 + 0.2, 0, HH, wall); box("Ceil", -HW - 0.2, HW + 0.2, Y0, Y1 + 0.2, HH, HH + 0.2, wall)
box("CorL", -HW, -HW + 0.16, Y0, Y1, HH - 0.34, HH - 0.22, gilt, 0.02); box("CorR", HW - 0.16, HW, Y0, Y1, HH - 0.34, HH - 0.22, gilt, 0.02)
BAY = 1.86
for i in range(9):
    y = Y0 + 0.95 + BAY * i
    for s in (-1, 1):
        for nm, w, h, t, z, mt in (("Fr", 1.42, 4.05, 0.06, 0.30, gilt), ("Mi", 1.26, 3.89, 0.066, 0.38, clean)):
            a = arch(nm, w, h, t, mt); a.location = (s * HW, y, z); a.rotation_euler.z = math.radians(90 * -s)
        box("Pil", *( (HW - 0.07, HW) if s > 0 else (-HW, -HW + 0.07)), y + BAY / 2 - 0.10, y + BAY / 2 + 0.10, 0, HH - 0.34, wall, 0.012)
for nm, w, h, t, z, mt in (("EFr", 2.5, 4.35, 0.08, 0.25, gilt), ("EMi", 2.3, 4.15, 0.09, 0.35, clean)):
    arch(nm, w, h, t, mt).location = (0, Y1, z)

# ---- candles: down both sides of the hall, and a few behind us for the closed doors to catch
bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=32); c0 = bpy.context.active_object
c0.data.materials.append(wax); c0.data.polygons.foreach_set("use_smooth", [True] * len(c0.data.polygons)); cm = c0.data; bpy.data.objects.remove(c0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=12); f0 = bpy.context.active_object
for v in f0.data.vertices:                                          # a drop, drawn out at the top
    if v.co.z > 0:
        v.co.x *= (1 - v.co.z) ** 0.6; v.co.y *= (1 - v.co.z) ** 0.6; v.co.z *= 2.1
f0.data.materials.append(fl); fm = f0.data; bpy.data.objects.remove(f0)


def candle(x, y, z, h, r=0.034):
    c = bpy.data.objects.new("Candle", cm); LINK(c); c.scale = (r, r, h); c.location = (x, y, z + h / 2)
    f = bpy.data.objects.new("Flame", fm); LINK(f); q = rng.uniform(0.85, 1.15); f.scale = (0.0085, 0.0085, 0.0165 * q); f.location = (x, y, z + h + 0.026)


def lamp(x, y, z, e, r=0.05):
    d = bpy.data.lights.new("Glow", "POINT"); d.energy = e; d.shadow_soft_size = r; d.color = (1.0, 0.76, 0.50)
    o = bpy.data.objects.new("Glow", d); LINK(o); o.location = (x, y, z); o.visible_glossy = False; o.visible_camera = False
    return o


for i in range(9):
    y = Y0 + 0.95 + BAY * i
    for s in (-1, 1):
        for k in range(5):
            candle(s * (HW - 0.22 - rng.uniform(0, 0.30)), y + (k - 2) * 0.26 + rng.uniform(-0.06, 0.06), 0, rng.uniform(0.10, 0.42), rng.uniform(0.028, 0.045))
        lamp(s * (HW - 0.45), y, 0.55, 9)
for k in range(46):
    candle(rng.uniform(-3.6, 3.6), rng.uniform(-10.6, -8.6), 0, rng.uniform(0.15, 0.75), rng.uniform(0.03, 0.05))
lamp(-1.7, -3.2, 3.4, 130, 0.25); lamp(1.9, -3.4, 1.3, 70, 0.25)
# a pale wall far behind us: with nothing there the closed doors mirrored plain black and vanished
box("Behind", -9, 9, -12.2, -12, 0, 14, wall); lamp(-2.0, -10.6, 0.8, 34, 0.4); lamp(2.2, -10.6, 0.8, 34, 0.4)

# ---- the chandeliers
with bpy.data.libraries.load(os.path.join(LIBRARY, "models", "Chandelier_01", "Chandelier_01_2k.blend")) as (src, dst):
    dst.objects = src.objects
parts = [o for o in dst.objects if o and o.type == "MESH"]
for o in parts:
    LINK(o)
bpy.context.view_layer.update()
co = np.array([(o.matrix_world @ mathutils.Vector(c))[:] for o in parts for c in o.bound_box]); lo_, hi_ = co.min(0), co.max(0)
print("CHANDELIER", len(parts), lo_, hi_, flush=True)
S = 1.45 / max(hi_[0] - lo_[0], hi_[1] - lo_[1]); mid = (lo_ + hi_) / 2
for y in (-9.4, 4.2, 8.6, 13.0):
    for o in parts:
        c = bpy.data.objects.new("Ch", o.data); LINK(c)
        c.matrix_world = mathutils.Matrix.Translation((0, y, HH)) @ mathutils.Matrix.Scale(S, 4) @ mathutils.Matrix.Translation((-mid[0], -mid[1], -hi_[2])) @ o.matrix_world
    zc = HH - S * (hi_[2] - lo_[2]) * 0.62
    lamp(0, y, zc, 95, 0.22)
for o in parts:
    bpy.data.objects.remove(o)

# ---- the wall we stand before, and the doors
DW, DH = 2.1, 3.9
box("OL", -8, -DW / 2 - 0.13, 0, 0.25, 0, 8, dark); box("OR", DW / 2 + 0.13, 8, 0, 0.25, 0, 8, dark); box("OT", -DW / 2 - 0.13, DW / 2 + 0.13, 0, 0.25, DH + 0.13, 8, dark)
box("JL", -DW / 2 - 0.13, -DW / 2, -0.05, 0.25, 0, DH + 0.13, gilt, 0.02); box("JR", DW / 2, DW / 2 + 0.13, -0.05, 0.25, 0, DH + 0.13, gilt, 0.02)
box("JT", -DW / 2, DW / 2, -0.05, 0.25, DH, DH + 0.13, gilt, 0.02)
leaves = []
for s in (-1, 1):
    hinge = bpy.data.objects.new("Hinge", None); LINK(hinge); hinge.location = (s * DW / 2, 0.02, 0)
    w = DW / 2 - 0.004; cols, rows, bar = 2, 5, 0.040; pw = (w - bar) / cols; ph = (DH - 0.02 - bar) / rows
    def put(o):
        o.parent = hinge
    for c in range(cols + 1):
        x = -s * (c * pw + bar / 2); put(box("Stile", x - bar / 2, x + bar / 2, -0.032, 0.032, 0.006, DH - 0.006, gilt, 0.008))
    for r_ in range(rows + 1):
        z = 0.012 + r_ * ph + bar / 2; x0, x1 = sorted((0, -s * w)); put(box("Rail", x0, x1, -0.030, 0.030, z - bar / 2, z + bar / 2, gilt, 0.008))
    for c in range(cols):
        for r_ in range(rows):                                   # each pane hung by hand, so each shows the room a little differently
            x = -s * (bar / 2 + (c + 0.5) * pw); z = 0.012 + bar / 2 + (r_ + 0.5) * ph
            p = box("Pane", -pw / 2, pw / 2, -0.006, 0.006, -ph / 2, ph / 2, old)
            p.location = (x, 0, z); p.rotation_euler = (math.radians(rng.normal(0, 0.55)), 0, math.radians(rng.normal(0, 0.55))); put(p)
    kn = box("Knob", -0.014, 0.014, -0.10, -0.03, 1.62, 1.95, gilt, 0.012); kn.location.x = -s * (w - 0.055); put(kn)
    leaves.append((s, hinge))

lens0, lens1 = (30, 25) if shape == "tall" else (21, 22)
cam = camera((0, -4.6, 1.75), (0, 6, 1.9), lens=lens0, fstop=4.0)
focus = sc.objects["Focus"]
for f in range(1, F_END + 1):
    op = ease_io((f - 4) / (F_OPEN - 4))
    for s, hinge in leaves:
        hinge.rotation_euler.z = math.radians(s * -98 * op); hinge.keyframe_insert("rotation_euler", frame=f)
    w = ease_io((f - 14) / (F_END - 14))
    cam.location = (0, -4.6 + 5.4 * w, 1.75 + 0.05 * w); aim(cam, mathutils.Vector((0, 8, 1.95 + 0.25 * w)))
    focus.location = (0, 0.0 + 6.0 * w, 1.9)
    cam.data.lens = lens0 + (lens1 - lens0) * w; cam.data.keyframe_insert("lens", frame=f)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); focus.keyframe_insert("location", frame=f)
sc.view_settings.exposure = 0.35

if quick:
    sc.render.resolution_x, sc.render.resolution_y = W // 2, H // 2; sc.cycles.samples = 48
    for f in (1, 30, F_END):
        sc.frame_set(f); render_still(os.path.join(out, "hall-%s-%02d.png" % (shape, f)))
else:
    render_clip(out, "hall-" + shape, 1, F_END, W, H, 64)
