"""THE PROOF: a letterpress card on dark linen. A blade of low sun crosses it, then the shutters open."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

mode, out = args()
sc = reset(1080, 1350, 256)
world((0.03, 0.028, 0.025), 0.25)

CW, CH = 0.127, 0.178
PX = 1300, 1820
ht, tone, _ = paper_maps(*PX, seed=1)
lines = [
    ("together with their families", CORM_L, 0.024, 0.5, 0.19),
    ("Ana", CORM_I, 0.125, 0.5, 0.325),
    ("&", CORM_I, 0.07, 0.5, 0.435),
    ("Boris", CORM_I, 0.125, 0.5, 0.535),
    ("request the pleasure of your company", CORM_L, 0.024, 0.5, 0.655),
]
foil = [
    ("the twelfth of June, two thousand twenty-seven", CORM_I, 0.028, 0.5, 0.735),
    ("Villa Ariana, Sofia", CORM_L, 0.024, 0.5, 0.79),
]
deb = text_mask(*PX, lines, 1.6)
fm = text_mask(*PX, foil, 0.6)
deb = np.maximum(deb, fm * 0.6)  # foil is stamped in too
img = image_from("card", [ht, tone, deb, fm])
mat = card_material("Card", img, deboss=1.0, foil=True, bump_strength=1.0, deboss_distance=0.0008, paper_amt=0.4)
c = card("Card", CW, CH, 0.0011, mat)
c.location.z = 0.0011
c.rotation_euler.z = math.radians(-3.5)

ground(linen("Linen", (0.013, 0.012, 0.011)), 3)

s = sun("Sun", 172, 13, strength=7, angle=0.5)
# a soft ceiling, out of frame, for the foil to catch
ceil = area("Ceiling", (0.05, -0.35, 0.9), (0, 0, 0), size=(0.8, 0.5), energy=6, color=(1, 0.93, 0.84))
# two shutter boards between the sun and the table; the slit between them is the blade of light
def board(name):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (0.01, 2.0, 0.8)
    o.data.materials.append(principled(name, (0.02, 0.02, 0.02), 0.9)[0])
    return o
A, B = board("ShutterA"), board("ShutterB")

def shutters(f, centre, gap):
    A.location = (-0.26, centre - gap / 2 - 1.0, 0.4)
    B.location = (-0.26, centre + gap / 2 + 1.0, 0.4)
    for o in (A, B):
        o.keyframe_insert("location", frame=f)

F_END = 66
for f in range(1, F_END + 1):
    t = (f - 1) / (F_END - 1)
    sweep = ease_io(min(t / 0.62, 1))            # the blade crosses top to bottom
    open_ = ease_io(max((t - 0.58) / 0.42, 0))    # then the shutters part
    centre = 0.20 - 0.24 * sweep
    gap = 0.010 + 1.6 * open_
    shutters(f, centre, gap)
    ceil.data.energy = 0.7 + 5.3 * open_
    ceil.data.keyframe_insert("energy", frame=f)

cam = camera((0.03, -0.165, 0.60), (0, 0.0, 0), lens=85, fstop=4.0)
cam.location = (0.03, -0.165, 0.60); cam.keyframe_insert("location", frame=1)
cam.location = (0.026, -0.150, 0.535); cam.keyframe_insert("location", frame=F_END)
for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
    for k in fc.keyframe_points:
        k.interpolation = "SINE"

if mode == "test":
    sc.frame_set(int(sys.argv[-1]) if sys.argv[-1].isdigit() else F_END); sc.render.resolution_x, sc.render.resolution_y = 400, 500; sc.cycles.samples = 32
    render_still(os.path.join(out, "proof-test.png"))
if mode in ("still", "both"):
    sc.frame_set(F_END)
    render_still(os.path.join(out, "proof.png"))
if mode in ("clip", "both"):
    render_clip(out, "proof", 1, F_END, 1080, 1350, 64)
