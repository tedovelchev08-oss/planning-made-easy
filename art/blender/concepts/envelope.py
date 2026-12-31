"""THE ENVELOPE: a heavy cotton envelope on folded black silk. The flap lifts on an oxblood liner, the
card slides out and rises toward the viewer, and the camera follows it until it is the flat page."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

mode, out = args()
sc = reset(1080, 1350, 256)
world((0.03, 0.028, 0.026), 0.2)

EW, EH, NOTCH, FLAP = 0.138, 0.192, 0.07, 0.105
ZE = 0.0035  # the envelope's thickness at the hinge

# silk: soft diagonal folds, calmer under the envelope
N = 360
bpy.ops.mesh.primitive_grid_add(x_subdivisions=N, y_subdivisions=N, size=0.9)
silk_o = bpy.context.active_object
co = np.empty(len(silk_o.data.vertices) * 3, np.float32); silk_o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
x, y = co[:, 0].astype(float), co[:, 1].astype(float)
u = x * 0.8 + y * 0.6
w = u * 11 + 0.9 * np.sin(y * 5.5 + 0.4) + 0.5 * np.sin(x * 7.3)
fold = 0.011 * (1 - np.abs(np.sin(w))) ** 2.2 + 0.004 * (1 - np.abs(np.sin(w * 1.9 + 1.1))) ** 3 + 0.0015 * np.sin((x - y) * 40)
calm = 1 - 0.97 * np.exp(-((x / 0.15) ** 2 + ((y - 0.09) / 0.29) ** 2) ** 3)   # flat under the open flap and the card too
co[:, 2] = fold * calm - 0.0015
silk_o.data.vertices.foreach_set("co", co.ravel())
silk_o.data.polygons.foreach_set("use_smooth", [True] * len(silk_o.data.polygons))
silk_m = scanned("Silk", "crepe_satin", 0.10, tint=(0.010, 0.009, 0.009), sat=0.0, rough=(0.24, 0.42), bump=0.25, depth=0.0002)
sb = silk_m.node_tree.nodes["Principled BSDF"]
sb.inputs["Sheen Weight"].default_value = 0.12; sb.inputs["Sheen Roughness"].default_value = 0.4
sb.inputs["Sheen Tint"].default_value = (0.75, 0.68, 0.58, 1)
silk_o.data.materials.append(silk_m)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.06))
bpy.context.active_object.data.materials.append(principled("Under", (0.005, 0.005, 0.005), 0.8)[0])

# paper for the envelope (no words)
ht, tone, _ = paper_maps(1800, 2504, seed=4)
env_mat = card_material("Envelope", image_from("EnvMaps", [ht, tone, np.zeros_like(ht), np.zeros_like(ht)]),
                        cream=(0.60, 0.54, 0.44), paper_amt=0.5)
# the liner: oxblood satin
liner_m = scanned("Liner", "crepe_satin", 0.08, tint=(0.21, 0.012, 0.018), sat=0.0, val=0.75, rough=(0.32, 0.55), bump=0.3, depth=0.0002)
liner_m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.08


def poly(name, pts, z, mat, thick=0.0006, faces=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(px, py, 0) for px, py in pts], [], faces or [list(range(len(pts)))])
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.location.z = z
    me.materials.append(mat)
    # UVs from x, y so the paper texture lies flat
    uvl = me.uv_layers.new()
    for lp in me.loops:
        px, py, _ = me.vertices[lp.vertex_index].co
        uvl.data[lp.index].uv = ((px + EW / 2) / EW, (py + EH / 2) / EH)
    so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = thick; so.offset = -1
    return o


hw, hh = EW / 2, EH / 2
poly("Front", [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)], 0.0006, env_mat)
poly("InnerLiner", [(-hw * 0.95, -hh * 0.97), (hw * 0.95, -hh * 0.97), (hw * 0.95, hh), (-hw * 0.95, hh)], 0.0007, liner_m, 0.0001)
crd = invite_card()
CZ = 0.0020                                      # the card's top: clear of the liner below and the pocket above
crd.location = (0, -0.002, CZ)
poly("Back", [(-hw, -hh), (hw, -hh), (hw, hh), (0.0, hh - NOTCH), (-hw, hh)], ZE - 0.0006, env_mat,
     faces=[[0, 1, 3], [1, 2, 3], [0, 3, 4]])
# the flap, drawn open (lying beyond the top edge), hinged on the top edge. It grows out of the FRONT
# sheet, as on a real envelope: closed it wraps over the pocket, open it lies flat below the card's
# path. (Hinged at the pocket's height it stood in the card's way, and the card went through it.)
pivot = bpy.data.objects.new("Hinge", None); sc.collection.objects.link(pivot)
pivot.location = (0, hh, ZE)
flap_pts = [(-hw, 0.0), (hw, 0.0), (0.006, FLAP), (-0.006, FLAP)]
fo = poly("FlapOut", [(px, py) for px, py in flap_pts], -0.00005, env_mat, 0.0004)
fl = poly("FlapLiner", [(px * 0.93, py * 0.93) for px, py in flap_pts], 0.00012, liner_m, 0.0001)
for o in (fo, fl):
    o.parent = pivot

key = area("Key", (-0.55, 0.25, 0.42), (0, 0, 0), size=(0.30, 0.6), energy=18, color=(1.0, 0.91, 0.80))
rim = area("Rim", (0.55, 0.50, 0.18), (0, 0, 0), size=(0.7, 0.08), energy=10, color=(0.95, 0.92, 0.88))

# a dim panel above the camera, for the gold foil to reflect once the card is up
area("FoilGlow", (0.0, 0.26, 1.15), (0, 0.2, 0), size=(0.22, 0.30), energy=0.30, color=(1, 0.86, 0.66))

F_END = 96
HINGE = 0.0005                                   # the open flap: level with the front sheet
cam = camera((0.0, -0.10, 0.66), (0, 0.0, 0), lens=70, fstop=3.5)
focus = sc.objects["Focus"]
C0 = mathutils.Vector((0.0, -0.06, 0.68))
for f in range(1, F_END + 1):
    a = ease_io((f - 1) / 38)                    # the flap lifts, goes right over and lies flat
    deg = 180 - 180 * a
    pivot.rotation_euler.x = math.radians(deg)
    pivot.location.z = HINGE + (ZE - HINGE) * float(smoothstep(0, 90, deg))   # past upright, the fold settles to the front sheet
    pivot.keyframe_insert("rotation_euler", frame=f); pivot.keyframe_insert("location", frame=f)
    s_ = ease_io((f - 33) / 33)                  # the card slides out over it
    r_ = ease_io((f - 60) / 36)                  # and rises toward us
    crd.location = (0, -0.002 + 0.205 * s_, CZ + 0.16 * r_)
    crd.rotation_euler.z = math.radians(2.5 * s_ * (1 - r_))
    crd.keyframe_insert("location", frame=f); crd.keyframe_insert("rotation_euler", frame=f)
    tgt = mathutils.Vector((0, 0.040 * a + 0.045 * s_ + 0.118 * r_, 0.002 + 0.16 * r_))
    k = ease_io((f - 46) / 50)
    cam.location = C0.lerp(mathutils.Vector((0.0, 0.203, 0.585)), k) + mathutils.Vector((0, 0.05 * a * (1 - k), 0))
    aim(cam, tgt)
    focus.location = (0, crd.location.y, crd.location.z)
    for o, p in ((cam, "location"), (cam, "rotation_euler"), (focus, "location")):
        o.keyframe_insert(p, frame=f)

STILL = 44
if mode == "test":
    sc.frame_set(int(sys.argv[-1]) if sys.argv[-1].isdigit() else STILL)
    sc.render.resolution_x, sc.render.resolution_y = 400, 500; sc.cycles.samples = 32
    render_still(os.path.join(out, "envelope-test.png"))
if mode in ("still", "both"):
    sc.frame_set(STILL)
    render_still(os.path.join(out, "envelope.png"))
if mode in ("clip", "both"):
    render_clip(out, "envelope", 1, F_END, 1080, 1350, 64)
