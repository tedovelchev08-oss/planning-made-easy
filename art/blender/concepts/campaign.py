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
bpy.context.active_object.data.materials.append(plaster("Oxblood", (0.155, 0.030, 0.028), (0.19, 0.042, 0.036), 0.9))
ground(travertine("Floor", (0.40, 0.33, 0.25), (0.48, 0.40, 0.31), 0.5, 0.5), 10)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.16, 0.13))
bench = bpy.context.active_object
bench.scale = (1.5, 0.42, 0.26)
bpy.ops.object.transform_apply(scale=True)
bv = bench.modifiers.new("bv", "BEVEL"); bv.width = 0.003; bv.segments = 3
bench.data.materials.append(travertine("Bench", (0.66, 0.58, 0.46), (0.76, 0.68, 0.55), 1.5, 0.45))

font = bpy.data.fonts.load(BODONI)
gold = brass("Brass", (0.86, 0.64, 0.36), 0.20)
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
letter("A", -0.275, 0.46)
letter("&", 0.0, 0.30, 0.10)
letter("B", 0.275, 0.46)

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
TGT = mathutils.Vector((0.0, 0.3, 0.45))

F_END = 84
cam = camera((-0.35, -2.6, 0.62), (0, 0.2, 0.47), lens=85, fstop=4.0)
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
