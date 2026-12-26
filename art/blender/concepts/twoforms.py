"""TWO FORMS: two halves of a bronze ring on plinths of different heights. As the sun turns, their
shadows slide together on the plaster wall and become one ring; the names are written inside it."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

mode, out = args()
sc = reset(1080, 1350, 256)
world((0.55, 0.50, 0.45), 0.10)

R, r = 0.30, 0.020
AZ0, AZ1, EL = 200.0, 235.0, 18.0
L = sun_dir(AZ1, EL)
c1 = mathutils.Vector((0.15, 0.55, 0.62))
c2 = c1 + 0.55 * L


def half_ring(name, keep_left, centre, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=160, minor_segments=28)
    o = bpy.context.active_object
    o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    drop = [v for v in bm.verts if (v.co.x > 1e-5 if keep_left else v.co.x < -1e-5)]
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    edges = [e for e in bm.edges if e.is_boundary]
    bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bm.to_mesh(o.data); bm.free()
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.rotation_euler = (math.radians(90), 0, 0)   # stand the ring up, parallel to the wall
    o.location = centre
    o.data.materials.append(mat)
    return o


bronze = principled("Bronze", (0.30, 0.20, 0.12), 0.42, 1.0)
m, n, l, b = bronze
rough_var(n, l, b, 0.36, 0.55, 40)
half_ring("FormA", True, c1, m)
half_ring("FormB", False, c2, m)


def plinth(name, x, y, h, w=0.26):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h / 2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, w, h)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.002; bv.segments = 3
    o.data.materials.append(travertine("Plinth" + name, (0.62, 0.55, 0.45), (0.74, 0.67, 0.56), 2.0, 0.6))
    return o


plinth("P1", c1.x, c1.y, c1.z - R - r * 0.6)
plinth("P2", c2.x, c2.y, c2.z - R - r * 0.6)

# floor: honed travertine slabs; wall: lime plaster
ground(travertine("Floor", (0.48, 0.40, 0.30), (0.60, 0.51, 0.39), 0.6, 0.5), 8)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 1.1, 2), rotation=(math.radians(90), 0, 0))
wall = bpy.context.active_object
wall.data.materials.append(plaster("Wall", (0.66, 0.60, 0.51), (0.74, 0.68, 0.58), 0.7))

s = sun("Sun", AZ0, EL, strength=5.5, angle=1.4, color=(1.0, 0.86, 0.70))
F_END = 72
for f in range(1, F_END + 1):
    t = (f - 1) / (F_END - 13)
    set_sun(s, AZ0 + (AZ1 - AZ0) * ease_io(t), EL)
    s.keyframe_insert("location", frame=f)
    s.keyframe_insert("rotation_euler", frame=f)

cam = camera((-0.75, -2.75, 0.80), (0.22, 0.75, 0.62), lens=50, fstop=5.6)
cam.location = (-0.85, -2.90, 0.78); cam.keyframe_insert("location", frame=1)
cam.location = (-0.72, -2.65, 0.80); cam.keyframe_insert("location", frame=F_END)

if mode == "test":
    sc.frame_set(int(sys.argv[-1]) if sys.argv[-1].isdigit() else F_END)
    sc.render.resolution_x, sc.render.resolution_y = 400, 500; sc.cycles.samples = 32
    render_still(os.path.join(out, "twoforms-test.png"))
if mode in ("still", "both"):
    sc.frame_set(F_END)
    render_still(os.path.join(out, "twoforms.png"))
if mode in ("clip", "both"):
    render_clip(out, "twoforms", 1, F_END, 1080, 1350, 64)
