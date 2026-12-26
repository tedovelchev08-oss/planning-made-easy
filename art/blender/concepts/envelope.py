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
calm = 1 - 0.97 * np.exp(-((x / 0.15) ** 2 + ((y - 0.05) / 0.24) ** 2) ** 3)
co[:, 2] = fold * calm - 0.0015
silk_o.data.vertices.foreach_set("co", co.ravel())
silk_o.data.polygons.foreach_set("use_smooth", [True] * len(silk_o.data.polygons))
silk_o.data.materials.append(silk("Silk", (0.010, 0.009, 0.009)))
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.06))
bpy.context.active_object.data.materials.append(principled("Under", (0.005, 0.005, 0.005), 0.8)[0])

# paper for the envelope (no words)
ht, tone, _ = paper_maps(900, 1250, seed=4)
env_mat = card_material("Envelope", image_from("EnvMaps", [ht, tone, np.zeros_like(ht), np.zeros_like(ht)]),
                        cream=(0.60, 0.54, 0.44), paper_amt=0.5)
liner_m, n, l, b = principled("Liner", (0.16, 0.012, 0.018), 0.55)
# a fine woven liner
v = coords(n, l, 1.0)
wv = n.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 260; wv.inputs["Distortion"].default_value = 1
l.new(v, wv.inputs["Vector"]); bump_from(n, l, b, wv.outputs["Fac"], 0.15, 0.0002)
b.inputs["Sheen Weight"].default_value = 0.6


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
crd = invite_card()
crd.location = (0, -0.002, 0.0018)
poly("Back", [(-hw, -hh), (hw, -hh), (hw, hh), (0.0, hh - NOTCH), (-hw, hh)], ZE - 0.0006, env_mat,
     faces=[[0, 1, 3], [1, 2, 3], [0, 3, 4]])
# the flap, drawn open (lying beyond the top edge), hinged on the top edge
pivot = bpy.data.objects.new("Hinge", None); sc.collection.objects.link(pivot)
pivot.location = (0, hh, ZE)
flap_pts = [(-hw, 0.0), (hw, 0.0), (0.006, FLAP), (-0.006, FLAP)]
fo = poly("FlapOut", [(px, py) for px, py in flap_pts], -0.00005, env_mat, 0.0004)
fl = poly("FlapLiner", [(px * 0.93, py * 0.93) for px, py in flap_pts], 0.00012, liner_m, 0.0001)
for o in (fo, fl):
    o.parent = pivot

key = area("Key", (-0.55, 0.25, 0.42), (0, 0, 0), size=(0.30, 0.6), energy=22, color=(1.0, 0.91, 0.80))
rim = area("Rim", (0.55, 0.50, 0.18), (0, 0, 0), size=(0.7, 0.08), energy=10, color=(0.95, 0.92, 0.88))

F_END = 96
cam = camera((0.0, -0.10, 0.66), (0, 0.0, 0), lens=70, fstop=3.5)
focus = sc.objects["Focus"]
C0 = mathutils.Vector((0.0, -0.06, 0.64))
for f in range(1, F_END + 1):
    a = ease_io((f - 1) / 36)                    # the flap lifts and lies back
    pivot.rotation_euler.x = math.radians(180 - 138 * a)
    pivot.keyframe_insert("rotation_euler", frame=f)
    s_ = ease_io((f - 30) / 34)                  # the card slides out
    r_ = ease_io((f - 58) / 38)                  # and rises toward us
    crd.location = (0, -0.002 + 0.205 * s_, 0.0018 + 0.16 * r_)
    crd.rotation_euler.z = math.radians(2.5 * s_ * (1 - r_))
    crd.keyframe_insert("location", frame=f); crd.keyframe_insert("rotation_euler", frame=f)
    tgt = mathutils.Vector((0, 0.06 * s_ + 0.143 * r_, 0.002 + 0.16 * r_))
    cam.location = C0.lerp(mathutils.Vector((0.0, 0.203, 0.585)), ease_io((f - 46) / 50))
    aim(cam, tgt)
    focus.location = (0, crd.location.y, crd.location.z)
    for o, p in ((cam, "location"), (cam, "rotation_euler"), (focus, "location")):
        o.keyframe_insert(p, frame=f)

STILL = 40
if mode == "test":
    sc.frame_set(int(sys.argv[-1]) if sys.argv[-1].isdigit() else STILL)
    sc.render.resolution_x, sc.render.resolution_y = 400, 500; sc.cycles.samples = 32
    render_still(os.path.join(out, "envelope-test.png"))
if mode in ("still", "both"):
    sc.frame_set(STILL)
    render_still(os.path.join(out, "envelope.png"))
if mode in ("clip", "both"):
    render_clip(out, "envelope", 1, F_END, 1080, 1350, 64)
