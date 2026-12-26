"""THE GALLERY DOORS: two fluted limestone doors in a dark wall swing inward; light from a skylit room
spills across the floor; the camera walks through to the card resting on a stone lectern."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

mode, out = args()
sc = reset(1080, 1350, 256)
world((0.02, 0.02, 0.022), 0.15)
sc.cycles.max_bounces = 6


def box(name, x0, x1, y0, y1, z0, z1, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    return o


def fluted(name, c=(0.60, 0.54, 0.45), flutes=26.0):
    """limestone with vertical flutes"""
    m = travertine(name, c, tuple(v * 1.12 for v in c), 1.6, 0.6)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    w = n.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "X"; w.wave_profile = "SIN"
    w.inputs["Scale"].default_value = flutes
    l.new(tc.outputs["Object"], w.inputs["Vector"])
    old = b.inputs["Normal"].links[0].from_node  # the pores' bump
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.006
    l.new(w.outputs["Fac"], bp.inputs["Height"]); l.new(old.outputs["Normal"], bp.inputs["Normal"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


dark_plaster = plaster("Outer", (0.10, 0.095, 0.088), (0.13, 0.12, 0.11), 0.8)
room_plaster = plaster("Room", (0.66, 0.60, 0.51), (0.72, 0.66, 0.56), 0.8)
stone = travertine("Floor", (0.46, 0.39, 0.30), (0.56, 0.48, 0.37), 0.5, 0.45)

# the outer wall, with its doorway
DW, DH, T = 1.0, 2.5, 0.22
box("WallL", -5, -DW / 2, -T, 0, 0, 4.2, dark_plaster)
box("WallR", DW / 2, 5, -T, 0, 0, 4.2, dark_plaster)
box("Lintel", -DW / 2, DW / 2, -T, 0, DH, 4.2, dark_plaster)
# the room behind
box("Back", -1.8, 1.8, 3.4, 3.6, 0, 3.4, room_plaster)
box("SideL", -2.0, -1.8, 0, 3.6, 0, 3.4, room_plaster)
box("SideR", 1.8, 2.0, 0, 3.6, 0, 3.4, room_plaster)
box("CeilF", -2, 2, 0, 1.0, 3.4, 3.6, room_plaster)
box("CeilB", -2, 2, 2.6, 3.6, 3.4, 3.6, room_plaster)
box("CeilL", -2, -0.8, 1.0, 2.6, 3.4, 3.6, room_plaster)
box("CeilR", 0.8, 2, 1.0, 2.6, 3.4, 3.6, room_plaster)
ground(stone, 12)

# the skylight: a soft north light falling into the room
area("Sky", (-1.5, 2.1, 3.0), (0.1, 2.0, 1.0), size=(0.25, 2.2), energy=420, color=(1.0, 0.92, 0.82))
area("Bounce", (0.6, 0.6, 3.3), (0, 2, 0.5), size=(1.2, 1.2), energy=60, color=(1.0, 0.95, 0.9))

# the lectern and the card
lect = travertine("Lectern", (0.20, 0.18, 0.15), (0.26, 0.23, 0.19), 2.0, 0.5)
box("Plinth", -0.24, 0.24, 1.78, 2.22, 0, 1.0, lect)
tray = box("Tray", -0.16, 0.16, -0.12, 0.12, -0.012, 0.012, lect)
tray.location = (0, 2.0, 1.04)
tray.rotation_euler.x = math.radians(28)
crd = invite_card()
crd.parent = tray
crd.location = (0, 0, 0.0125)

# the doors: hinged on their outer edges, opening inward
door_mat = fluted("Door", (0.58, 0.52, 0.43))
def leaf(name, sign):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.data.transform(mathutils.Matrix.Translation((0.5 * -sign, 0, 0.5)))
    o.scale = (DW / 2 - 0.004, 0.07, DH - 0.006)
    o.location = (sign * DW / 2, -T / 2, 0.003)
    o.data.materials.append(door_mat)
    return o
dl, dr = leaf("DoorL", -1), leaf("DoorR", 1)

F_END = 110
cam = camera((0, -3.6, 1.5), (0, 2.0, 1.1), lens=32, fstop=2.8)
focus = sc.objects["Focus"]
P0, P1 = mathutils.Vector((0, -3.6, 1.50)), mathutils.Vector((0, 1.56, 1.36))
T0, T1 = mathutils.Vector((0, 2.0, 1.20)), mathutils.Vector((0, 2.0, 1.05))
for f in range(1, F_END + 1):
    od = ease_io((f - 1) / 52)                       # the doors take two seconds
    dl.rotation_euler.z = math.radians(-84 * od)
    dr.rotation_euler.z = math.radians(84 * od)
    dl.keyframe_insert("rotation_euler", frame=f); dr.keyframe_insert("rotation_euler", frame=f)
    w = ease_io((f - 30) / (F_END - 30))             # then the walk in
    cam.location = P0.lerp(P1, w)
    tgt = T0.lerp(T1, w)
    aim(cam, tgt)
    focus.location = tgt
    cam.data.lens = 32 + 18 * w
    cam.data.keyframe_insert("lens", frame=f)
    sc.view_settings.exposure = 0.5 - 1.2 * ease_io((f - 40) / (F_END - 40))   # the eye adjusts to the bright room
    sc.view_settings.keyframe_insert("exposure", frame=f)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    focus.keyframe_insert("location", frame=f)

STILL = 28
if mode == "test":
    sc.frame_set(int(sys.argv[-1]) if sys.argv[-1].isdigit() else STILL)
    sc.render.resolution_x, sc.render.resolution_y = 400, 500; sc.cycles.samples = 32
    render_still(os.path.join(out, "doors-test.png"))
if mode in ("still", "both"):
    sc.frame_set(STILL)
    render_still(os.path.join(out, "doors.png"))
if mode in ("clip", "both"):
    render_clip(out, "doors", 1, F_END, 1080, 1350, 64)
