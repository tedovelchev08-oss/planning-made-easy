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


def fluted_leaf(name, sign, w, d, h, mat, flutes=9, depth=0.016):
    """one door leaf with the flutes really carved in (as a bump map they never showed): a scalloped
    outline drawn from above and pulled up to the door's height. Its origin is on the hinge edge."""
    margin, fillet = 0.022, 0.006
    fw = (w - 2 * margin) / flutes
    front = [(0.0, -d / 2)]
    for i in range(flutes):
        x0 = margin + i * fw + fillet / 2
        for k in range(13):
            u = k / 12
            front.append((x0 + u * (fw - fillet), -d / 2 + depth * math.sin(math.pi * u) ** 0.8))
    front.append((w, -d / 2))
    outline = front + [(px, -py) for px, py in reversed(front)]
    outline = [(-sign * px, py) for px, py in outline]
    bm = bmesh.new()
    lo = [bm.verts.new((px, py, 0)) for px, py in outline]
    hi = [bm.verts.new((px, py, h)) for px, py in outline]
    k = len(outline)
    for i in range(k):
        bm.faces.new((lo[i], lo[(i + 1) % k], hi[(i + 1) % k], hi[i]))
    bm.faces.new(lo); bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.location = (sign * DW / 2, -T + 0.045, 0.003)     # almost flush, or the jamb shades the first flutes
    o.data.materials.append(mat)
    return o


dark_plaster = scanned("Outer", "Plaster001", 1.8, tint=(0.14, 0.13, 0.12), rough=(0.8, 0.95), bump=0.35, depth=0.002)
room_plaster = scanned("Room", "Plaster001", 1.8, tint=(0.60, 0.54, 0.46), rough=(0.8, 0.95), bump=0.3, depth=0.002)
stone = scanned("Floor", "Marble016", 1.5, tint=(0.75, 0.70, 0.64), rough=(0.10, 0.28), bump=0.0, rot=(0, 0, 24))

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
area("Sky", (-1.5, 2.1, 3.0), (0.1, 2.0, 1.0), size=(0.25, 2.2), energy=230, color=(1.0, 0.92, 0.82))
bounce = area("Bounce", (0.6, 0.6, 3.3), (0, 2, 0.5), size=(1.2, 1.2), energy=22, color=(1.0, 0.95, 0.9))
bounce.visible_glossy = False                   # half the foil line mirrored it and went as pale as the paper
# the hall: a low warm light from the left, slanting across the doors so every flute has a shadow, and
# a weak one from the right so the second door doesn't go black behind the first
hall = area("Hall", (-2.7, -1.75, 2.0), (0.0, -0.1, 1.25), size=(0.25, 1.2), energy=24, color=(1.0, 0.92, 0.82))
hall2 = area("Hall2", (2.6, -2.6, 2.2), (0.0, -0.1, 1.25), size=(0.25, 1.2), energy=3.0, color=(1.0, 0.88, 0.74))
hall.visible_camera = hall2.visible_camera = False

# the lectern and the card
lect = scanned("Lectern", "Travertine009", 0.7, tint=(0.30, 0.27, 0.23), sat=0.5, rough=(0.45, 0.7), bump=0.35, depth=0.0015)
box("Plinth", -0.24, 0.24, 1.78, 2.22, 0, 1.0, lect)
tray = box("Tray", -0.16, 0.16, -0.12, 0.12, -0.012, 0.012, lect)
tray.location = (0, 2.0, 1.04)
tray.rotation_euler.x = math.radians(28)
crd = invite_card(names_tone=0.76, ink=0.86)               # seen in soft, even light, so the names are inked too
crd.parent = tray
crd.location = (0, 0, 0.0125)

# a dim panel for the gold foil to reflect at the end of the walk; the camera never sees it
glow = area("FoilGlow", (0, 1.56, 2.25), (0, 2.0, 1.05), size=(0.28, 0.35), energy=0.12, color=(1, 0.86, 0.66))
glow.visible_camera = False

# the doors: hinged on their outer edges, opening inward
door_mat = scanned("Door", "Travertine009", 0.9, tint=(0.84, 0.80, 0.74), sat=0.22, rough=(0.5, 0.75), bump=0.3, depth=0.0015)
dl, dr = (fluted_leaf(nm, sg, DW / 2 - 0.004, 0.07, DH - 0.006, door_mat) for nm, sg in (("DoorL", -1), ("DoorR", 1)))

F_END = 110
cam = camera((0, -3.6, 1.5), (0, 2.0, 1.1), lens=32, fstop=2.8)
focus = sc.objects["Focus"]
P0, P1 = mathutils.Vector((0, -3.6, 1.50)), mathutils.Vector((0, 1.70, 1.46))
T0, T1 = mathutils.Vector((0, 2.0, 1.20)), mathutils.Vector((0, 2.0, 1.048))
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
    cam.data.lens = 32 + 30 * w
    cam.data.keyframe_insert("lens", frame=f)
    sc.view_settings.exposure = 0.4 - 0.5 * ease_io((f - 40) / (F_END - 40))   # the eye adjusts to the bright room
    sc.view_settings.keyframe_insert("exposure", frame=f)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    focus.keyframe_insert("location", frame=f)

STILL = 24
if mode == "test":
    sc.frame_set(int(sys.argv[-1]) if sys.argv[-1].isdigit() else STILL)
    sc.render.resolution_x, sc.render.resolution_y = 400, 500; sc.cycles.samples = 32
    render_still(os.path.join(out, "doors-test.png"))
if mode in ("still", "both"):
    sc.frame_set(STILL)
    render_still(os.path.join(out, "doors.png"))
if mode in ("clip", "both"):
    render_clip(out, "doors", 1, F_END, 1080, 1350, 64)
