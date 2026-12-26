"""THE CAMPAIGN: brass initials in Bodoni on a travertine bench against oxblood lime plaster. Late sun
through a window falls across them and slides along as the camera tracks, like a fashion campaign film."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

mode, out = args()
sc = reset(1080, 1350, 256)
world((0.60, 0.40, 0.32), 0.12)

WALL_Y = 0.42
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, WALL_Y, 2), rotation=(math.radians(90), 0, 0))
bpy.context.active_object.data.materials.append(scanned("Oxblood", "Plaster001", 1.1, tint=(0.165, 0.026, 0.025), sat=0.0, contrast=1.3, rough=(0.8, 0.95), bump=0.4, depth=0.002))
ground(scanned("Floor", "Travertine009", 1.4, tint=(0.62, 0.55, 0.46), sat=0.5, rough=(0.4, 0.65), bump=0.2, depth=0.001), 10)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.16, 0.13))
bench = bpy.context.active_object
bench.scale = (1.5, 0.42, 0.26)
bpy.ops.object.transform_apply(scale=True)
bv = bench.modifiers.new("bv", "BEVEL"); bv.width = 0.003; bv.segments = 3
bench.data.materials.append(scanned("Bench", "Travertine009", 0.75, tint=(0.88, 0.84, 0.77), sat=0.55, rough=(0.40, 0.65), bump=0.35, depth=0.0015, offset=(0.2, 0.1, 0.3)))

font = bpy.data.fonts.load(BODONI)
gold = brass("Brass", (0.88, 0.60, 0.28), 0.20)       # brushed: a scanned gold was tried and looked flat and pale here
def letter(ch, x, size, y=0.16):
    cu = bpy.data.curves.new(ch, "FONT")
    cu.body = ch
    cu.font = font
    cu.size = size
    cu.extrude = 0.018
    cu.bevel_depth = 0.0016
    cu.bevel_resolution = 3
    cu.align_x = "CENTER"
    o = bpy.data.objects.new("L" + ch, cu)
    sc.collection.objects.link(o)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.location = (x, y, 0.26 + 0.018)
    o.data.materials.append(gold)
    return o
# all three on one line, with equal gaps between their real edges: the & used to stand 6 cm in front,
# and seen from the left it slid over the A's foot
GAP = 0.050
row = [letter("A", 0, 0.46), letter("&", 0, 0.30), letter("B", 0, 0.46)]
bpy.context.view_layer.update()
def edges(o):
    xs = [(o.matrix_world @ mathutils.Vector(c)).x for c in o.bound_box]
    return min(xs), max(xs)
total = sum(b - a for a, b in map(edges, row)) + GAP * (len(row) - 1)
at = -total / 2
for o in row:
    lo, hi = edges(o)
    o.location.x += at - lo
    at += hi - lo + GAP
print("letters: %.3f m wide" % total, flush=True)

# the window: an occluding wall with six panes, set between the sun and the bench
AZ0, AZ1, EL = 222.0, 236.0, 24.0
def window():
    parts = [(-4, -0.62, -4, 4), (0.62, 4, -4, 4), (-0.62, 0.62, 0.82, 4), (-0.62, 0.62, -4, -0.82),
             (-0.02, 0.02, -0.82, 0.82), (-0.62, 0.62, 0.255, 0.285), (-0.62, 0.62, -0.285, -0.255)]
    root = bpy.data.objects.new("Window", None); sc.collection.objects.link(root)
    m = principled("Occluder", (0.02, 0.02, 0.02), 0.9)[0]
    for i, (x0, x1, y0, y1) in enumerate(parts):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0))
        o = bpy.context.active_object
        o.scale = (x1 - x0, y1 - y0, 0.02)
        o.data.materials.append(m)
        o.visible_camera = False
        o.parent = root
    return root
win = window()
s = sun("Sun", AZ0, EL, strength=6.5, angle=0.6, color=(1.0, 0.82, 0.62))
# two dim panels exactly where the letters' flat faces mirror toward the camera: the brass shows them as a
# gradient that slides as the camera tracks. With nothing there the faces render black. They stand on
# the letters' side of the window wall (which would hide them) and the camera doesn't see them.
for nm, x, w, e in (("Softbox", -0.36, 0.30, 0.22), ("Softbox2", 0.42, 0.34, 0.16)):
    p = area(nm, (x, -1.2, 0.40), (x, 0.16, 0.45), size=(w, 0.85), energy=e, color=(1.0, 0.89, 0.76))
    p.visible_camera = False
TGT = mathutils.Vector((0.0, 0.3, 0.45))

F_END = 84
cam = camera((-0.35, -2.6, 0.62), (0, 0.2, 0.47), lens=74, fstop=4.0)          # 74, not 85: the B was cut at the right edge
for f in range(1, F_END + 1):
    t = ease_io((f - 1) / (F_END - 1))
    az = AZ0 + (AZ1 - AZ0) * t
    set_sun(s, az, EL)
    d = sun_dir(az, EL)
    win.location = TGT + d * 1.6
    win.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    cam.location = (-0.35 + 0.42 * t, -2.6 + 0.12 * t, 0.62)
    aim(cam, (-0.03 + 0.06 * t, 0.2, 0.47))
    for o, p in ((s, "location"), (s, "rotation_euler"), (win, "location"), (win, "rotation_euler"),
                 (cam, "location"), (cam, "rotation_euler")):
        o.keyframe_insert(p, frame=f)

STILL = 62
if mode == "test":
    sc.frame_set(int(sys.argv[-1]) if sys.argv[-1].isdigit() else STILL)
    sc.render.resolution_x, sc.render.resolution_y = 400, 500; sc.cycles.samples = 32
    render_still(os.path.join(out, "campaign-test.png"))
if mode in ("still", "both"):
    sc.frame_set(STILL)
    render_still(os.path.join(out, "campaign.png"))
if mode in ("clip", "both"):
    render_clip(out, "campaign", 1, F_END, 1080, 1350, 64)
