"""The phone on the home page: titanium edge, black glass, an open screen. The camera looks straight on but stands to one side (a shifted lens),
so the screen stays a perfect rectangle for the planner's own picture to lie under, while the side with its buttons still shows.
  blender -b --python-use-system-env -P phone.py -- <out dir> [samples]       writes phone.png and phone.json (where the screen is)"""
import bpy, json, math, os, sys
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; N = int(A[1]) if len(A) > 1 else 256; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H, D = 7.15, 14.96, .83; RC = 1.12; IN = .245   # centimetres; IN: black edge and titanium lip beside the picture

def squircle(w, h, r, n=26, k=2.45):
    P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); c, s = math.cos(a), math.sin(a); P.append((cx + r * math.copysign(abs(c) ** (2 / k), c), cy + r * math.copysign(abs(s) ** (2 / k), s)))
    return P
def loft(name, rings, mat, cap0=False, cap1=False, smooth=True):
    """rings: [(points, y)] ; y runs away from the camera"""
    n = len(rings[0][0]); V = [(x, y, z) for P, y in rings for x, z in P]; F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(rings) - 1) for i in range(n)]
    if cap0: F.append(tuple(range(n)))
    if cap1: F.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); bpy.context.view_layer.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False)
    for f in me.polygons: f.use_smooth = smooth and len(f.vertices) == 4
    return o
def mat(name, col, metal, rough, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    for a, v in k.items(): b.inputs[a.replace("_", " ")].default_value = v
    return m, b
ti, tb = mat("titanium", (.40, .365, .325), 1, .30); nt = ti.node_tree; tx = nt.nodes.new("ShaderNodeTexNoise"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4, 260, 4); tx.inputs["Scale"].default_value = 1.2; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .05
nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs["Vector"]); nt.links.new(tx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], tb.inputs["Normal"])
black, _ = mat("black glass", (.002, .002, .0025), 0, .035, Coat_Weight=1.0); line, _ = mat("aerial", (.16, .15, .14), 0, .55); lens, _ = mat("lens", (.004, .006, .014), 0, .02, Coat_Weight=1.0)
ring = lambda e: squircle(W - 2 * e, H - 2 * e, RC - e)
# the band: a flat side with rounded shoulders, front (y = 0) to back
R = .16; band = [(ring(.115), 0)] + [(ring(R * (1 - math.sin(math.radians(a)))), R * (1 - math.cos(math.radians(a)))) for a in range(17, 91, 9)] + [(ring(R * (1 - math.cos(math.radians(a)))), D - R + R * math.sin(math.radians(a))) for a in range(0, 91, 9)]
loft("band", band, ti, cap1=True)
# the glass: a black rim with a soft edge, and an open picture
loft("rim", [(ring(.125), .02), (ring(.125), -.006), (ring(.14), -.022), (ring(.175), -.030), (squircle(W - 2 * IN, H - 2 * IN, RC - IN), -.030)], black)
# what lies over the picture: only the light that the glass throws back
gl = bpy.data.materials.new("glass"); gl.use_nodes = True; n, l = gl.node_tree.nodes, gl.node_tree.links; mx = n.new("ShaderNodeMixShader"); tr = n.new("ShaderNodeBsdfTransparent"); go = n.new("ShaderNodeBsdfGlossy"); go.inputs["Roughness"].default_value = .02; mx.inputs[0].default_value = .035; l.new(tr.outputs[0], mx.inputs[1]); l.new(go.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n["Material Output"].inputs["Surface"])
loft("glass", [(squircle(W - 2 * IN + .01, H - 2 * IN + .01, RC - IN), -.0301), (squircle(.5, .5, .2), -.0301)], gl, cap1=True, smooth=False)
ho = bpy.data.materials.new("open"); ho.use_nodes = True; h_ = ho.node_tree.nodes.new("ShaderNodeHoldout"); ho.node_tree.links.new(h_.outputs[0], ho.node_tree.nodes["Material Output"].inputs["Surface"])
loft("open", [(squircle(W - 2 * IN + .02, H - 2 * IN + .02, RC - IN), -.0298), (squircle(.5, .5, .2), -.0298)], ho, cap1=True, smooth=False)
# island and its lens; the ear slot
loft("island", [(squircle(2.02, .60, .30, k=2), -.0312), (squircle(2.02, .60, .30, k=2), -.031)], black, cap0=True).location = (0, 0, H / 2 - IN - .30 - .40)
loft("eye", [(squircle(.30, .30, .15, k=2), -.0325), (squircle(.30, .30, .15, k=2), -.032)], lens, cap0=True).location = (.70, 0, H / 2 - IN - .70)
loft("ear", [(squircle(1.25, .05, .025, k=2), -.0312), (squircle(1.25, .05, .025, k=2), -.031)], line, cap0=True).location = (0, 0, H / 2 - .20)
def button(side, z, h):
    P = squircle(.30, h, .15, k=2); o = loft("key", [(P, -.055), ([(x * .94, y * .985) for x, y in P], -.075), ([(x * .80, y * .96) for x, y in P], -.080)], ti, cap1=True); o.rotation_euler = (0, 0, math.radians(90 * side)); o.location = (side * (W / 2 - .001), D / 2, z); return o
for z, h in ((4.55, .78), (3.05, 1.18), (1.55, 1.18)): button(-1, z, h)
button(1, 2.45, 1.90)
for s in (-1, 1):
    for z in (H / 2 - 1.75, -H / 2 + 1.75):
        me = bpy.data.meshes.new("aerial"); x = s * (W / 2 + .0006); me.from_pydata([(x, .13, z - .045), (x, D - .13, z - .045), (x, D - .13, z + .045), (x, .13, z + .045)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("aerial", me); sc.collection.objects.link(o); me.materials.append(line)
def soft(at, size, watts, col, to=(0, 0, 0)):
    from mathutils import Vector
    L = bpy.data.lights.new("soft", "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y = size; L.energy = watts; L.color = col; o = bpy.data.objects.new("soft", L); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
soft((-30, -8, 6), (9, 34), 15000, (1, .93, .84)); soft((24, -4, 4), (3, 34), 6000, (.93, .96, 1)); soft((0, -8, 30), (22, 5), 4200, (1, .97, .92)); soft((-14, -34, 22), (4, 26), 5200, (1, .97, .94), (3, 0, 0)); soft((4, -20, -26), (18, 4), 900, (1, .85, .7))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .048, .045, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; DX, DZ, DIST = -17.0, 1.4, 62.0; cam.location = (DX, -DIST, DZ); cam.rotation_euler = (math.pi / 2, 0, 0); c = cam.data
FW, FH = 8.4, 15.9; px = 140; sc.render.resolution_x, sc.render.resolution_y = int(FW * px), int(FH * px); c.sensor_fit = "VERTICAL"; c.sensor_height = 24; c.lens = 24 * DIST / FH; OX = -.24; c.shift_x = (OX - DX) / FH; c.shift_y = -DZ / FH; c.clip_end = 500
r = sc.render; r.engine = "CYCLES"; r.film_transparent = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "8"; sc.cycles.samples = N; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices(); [setattr(d, "use", d.type != "CPU") for d in P.devices]; sc.cycles.device = "GPU"
from bpy_extras.object_utils import world_to_camera_view as seen; from mathutils import Vector
bpy.context.view_layer.update(); a, b = (seen(sc, cam, Vector(q)) for q in ((-W / 2 + IN, -.03, H / 2 - IN), (W / 2 - IN, -.03, -H / 2 + IN)))
json.dump({"left": round(a.x * 100, 3), "top": round((1 - a.y) * 100, 3), "width": round((b.x - a.x) * 100, 3), "height": round((a.y - b.y) * 100, 3), "radius": round((RC - IN) / (W - 2 * IN) * 100, 2), "ratio": [FW, FH]}, open(os.path.join(OUT, "phone.json"), "w"))
r.filepath = os.path.join(OUT, "phone.png"); bpy.ops.render.render(write_still=True)
