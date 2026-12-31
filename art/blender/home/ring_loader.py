"""The loading screen's two rings as real jewellery, on nothing (transparent), so they can lie on cream or on black.
  blender -b --python-use-system-env -P ring_loader.py -- <drawn|meet|turn|hers|his> <out> <width> <samples> <first> <last> [step]
30 pictures a second: 0-30 loading, 30-48 the shine (a small bright light passes the stone).  hers/his: one ring straight from the front, for the logo."""
import math, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H_, "..", d)) for d in ("concepts", "materials")]
from liquids import *  # noqa: E402,F403
from mathutils import Matrix, Vector  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]; WHAT, OUT = A[:2]; W, SPP, F0, F1 = map(int, A[2:6]); STEP = int(A[6]) if len(A) > 6 else 1; LOAD = 30; SOLO = WHAT in ("hers", "his")
os.makedirs(OUT, exist_ok=True); sc = reset(W, W if SOLO else round(W * .375) * 2, SPP); link = sc.collection.objects.link; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; sc.cycles.max_bounces = 16; sc.cycles.transmission_bounces = 14; sc.cycles.blur_glossy = .2; sc.render.use_persistent_data = WHAT != "drawn"
sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "High Contrast"; sc.view_settings.exposure = .05
gold = principled("Gold", (1.0, .59, .20), .07, 1.0)[0]; satin = principled("Satin gold", (1.0, .60, .22), .24, 1.0)[0]
def stone_mat():
    """three glasses, a little apart in how far they bend light: that is a diamond's fire"""
    m = bpy.data.materials.new("Diamond"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; o = n["Material Output"]; n.remove(n["Principled BSDF"]); last = None
    for c, ior in (((1, 0, 0), 2.395), ((0, 1, 0), 2.42), ((0, 0, 1), 2.45)):
        g = n.new("ShaderNodeBsdfGlass"); g.inputs["Color"].default_value = (*c, 1); g.inputs["Roughness"].default_value = 0; g.inputs["IOR"].default_value = ior
        if last: a = n.new("ShaderNodeAddShader"); l.new(last.outputs[0], a.inputs[0]); l.new(g.outputs[0], a.inputs[1]); last = a
        else: last = g
    l.new(last.outputs[0], o.inputs["Surface"]); return m
ice = stone_mat()
def brilliant(name="stone"):
    """a round brilliant of radius 1, its table up: the hull of its corners gives the facets"""
    P = [(.56 * math.cos(a), .56 * math.sin(a), .34) for a in np.radians(np.arange(0, 360, 45))] + [(.80 * math.cos(a), .80 * math.sin(a), .215) for a in np.radians(np.arange(22.5, 382, 45))] + [(math.cos(a), math.sin(a), z) for a in np.radians(np.arange(0, 360, 22.5)) for z in (.03, -.02)] + [(.42 * math.cos(a), .42 * math.sin(a), -.53) for a in np.radians(np.arange(0, 360, 45))] + [(0, 0, -.86)]
    b = bmesh.new(); [b.verts.new(p) for p in P]; bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.dissolve_limit(b, angle_limit=.01, verts=b.verts, edges=b.edges); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(ice); return me
BR = brilliant()
def band(R, prof, a0=0.0, a1=2 * math.pi, segs=256, mats=(gold,), pick=None):
    """a ring standing up in the xz plane; prof = (radial, along the finger); open arcs get round ends"""
    P = np.array(prof, float); full = a1 - a0 > 2 * math.pi - .01; n = segs + (0 if full else 1); t = np.linspace(a0, a1, n, endpoint=not full); k = np.ones(n)
    if not full: L = np.minimum(t - a0, a1 - t) * R; e = P[:, 1].max(); k = np.sqrt(np.clip(1 - (1 - np.clip(L / (e * .6), 0, 1)) ** 2, 1e-4, 1))
    V = np.stack([(R + P[None, :, 0] * k[:, None]) * np.sin(t)[:, None], np.broadcast_to(P[None, :, 1] * k[:, None], (n, len(P))), (R + P[None, :, 0] * k[:, None]) * np.cos(t)[:, None]], -1).reshape(-1, 3); m = len(P); F, I = [], []
    for i in range(segs if full else segs):
        for j in range(m): a, b = i * m, ((i + 1) % n) * m; F.append((a + j, b + j, b + (j + 1) % m, a + (j + 1) % m)); I.append(pick(j) if pick else 0)
    me = bpy.data.meshes.new("band"); me.from_pydata(V.tolist(), [], F); [me.materials.append(x) for x in mats]; me.polygons.foreach_set("material_index", I); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("band", me); link(o); return o
def oval(r, d, k=2.6, n=40): return [(r * math.copysign(abs(math.cos(a)) ** (2 / k), math.cos(a)), d * math.copysign(abs(math.sin(a)) ** (2 / k), math.sin(a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def his_prof():
    """a satin band between two polished steps"""
    o = [(-.055, -.110), (-.030, -.124), (.030, -.124), (.050, -.114), (.052, -.082), (.040, -.076), (.040, -.070), (.066, -.064)]; top = [(.066 + .010 * math.cos(x / .064 * math.pi / 2), x) for x in np.linspace(-.058, .058, 13)]; return o + top + [(r, -d) for r, d in reversed(o)] + [(-.064, y) for y in np.linspace(.085, -.085, 7)]
HP = his_prof(); hers_prof = oval(.043, .066)
def hers(a0=0.0, a1=2 * math.pi, stone=True):
    e = bpy.data.objects.new("hers", None); link(e); b = band(1.0, hers_prof, a0, a1); b.parent = e; s = .185
    if stone:
        g = bpy.data.objects.new("stone", BR); link(g); g.parent = e; g.scale = (s,) * 3; g.location = (0, 0, 1.0 + .235); g.rotation_euler = (0, 0, math.radians(11.25))
        for i in range(6):                                                                                    # six claws rising out of the band and folding over the girdle
            a = math.radians(30 + 60 * i); c, d = math.cos(a), math.sin(a); cu = bpy.data.curves.new("claw", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0135; cu.bevel_resolution = 6; cu.use_fill_caps = True; sp = cu.splines.new("NURBS"); pts = [(.025 * c, .025 * d, 1.01), (.07 * c, .07 * d, 1.055), (.145 * c, .145 * d, 1.14), (.196 * c, .196 * d, 1.225), (.194 * c, .194 * d, 1.262), (.160 * c, .160 * d, 1.278)]; sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
            for q, p in zip(sp.points, pts): q.co = (*p, 1)
            o = bpy.data.objects.new("claw", cu); cu.materials.append(gold); link(o); o.parent = e
        hoop = bpy.data.objects.new("hoop", None); bpy.ops.mesh.primitive_torus_add(major_radius=.108, minor_radius=.0095, major_segments=64, minor_segments=14, location=(0, 0, 1.108)); t = bpy.context.active_object; t.data.materials.append(gold); [setattr(f, "use_smooth", True) for f in t.data.polygons]; t.parent = e
        for side in (-1, 1):                                                                                  # small stones down the shoulders
            for i in range(9): a = side * math.radians(10.5 + 5.1 * i); r = .041 - .0013 * i; g = bpy.data.objects.new("small", BR); link(g); g.parent = e; g.scale = (r,) * 3; g.location = ((1.043 + r * .28) * math.sin(a), 0, (1.043 + r * .28) * math.cos(a)); g.rotation_euler = (0, a, 0)
    return e
def his(a0=0.0, a1=2 * math.pi): e = bpy.data.objects.new("his", None); link(e); b = band(1.0, HP, a0, a1, mats=(gold, satin), pick=lambda j: 1 if 7 <= j <= 20 else 0); b.parent = e; return e
def room():
    """dark room, big soft windows: gold lives from the edge between bright and dark"""
    w = sc.world.node_tree; n, l = w.nodes, w.links; env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(LIBRARY, "hdris", "studio_small_09_2k.hdr")); tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(200); hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .2; l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], env.inputs["Vector"]); l.new(env.outputs["Color"], hs.inputs["Color"]); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "LIGHTEN"; mx.inputs["Factor"].default_value = 1; mx.inputs["B"].default_value = (.135, .115, .09, 1); l.new(hs.outputs["Color"], mx.inputs["A"]); l.new(mx.outputs["Result"], n["Background"].inputs["Color"]); n["Background"].inputs["Strength"].default_value = .85; lp = n.new("ShaderNodeLightPath"); wb = n.new("ShaderNodeBackground"); wb.inputs["Color"].default_value = (.92, .96, 1, 1); wb.inputs["Strength"].default_value = .62; ad = n.new("ShaderNodeAddShader"); ms = n.new("ShaderNodeMixShader"); l.new(n["Background"].outputs[0], ad.inputs[0]); l.new(wb.outputs[0], ad.inputs[1]); l.new(lp.outputs["Is Transmission Ray"], ms.inputs[0]); l.new(n["Background"].outputs[0], ms.inputs[1]); l.new(ad.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], n["World Output"].inputs["Surface"])   # what the stones let through is brighter than the room: white, not black
    area("Key", (-4, -5, 5), (0, 0, 0), (2.2, 3.4), 620, (1, .96, .90)); area("Rim", (5, -1.5, 2.5), (0, 0, 0), (.7, 4), 330, (1, .95, .88)); area("Low", (0, -5, -4), (0, 0, 0), (5, .8), 160, (1, .86, .70)); area("Top", (0, 1, 6), (0, 0, 0), (4, 1.2), 260, (1, 1, 1))
D, TILT, YAW = .62, math.radians(14), math.radians(-17)
def pose(e, x, tilt, roll=0.0, yaw=0.0): e.matrix_world = Matrix.Rotation(YAW + yaw, 4, "Z") @ Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
room(); glint = area("Glint", (0, -4, 4), (0, 0, 1.2), (.35, .35), 0, (1, 1, 1))
def shine(f): v = (f - LOAD) / 14; glint.data.energy = 1500 * math.sin(math.pi * min(max(v, 0), 1)); glint.location = (-3.2 + 6.4 * v, -3.6, 3.6); aim(glint, (0, 0, 1.1))
if SOLO:
    e = hers() if WHAT == "hers" else his(); camera((0, -14, .12), (0, 0, .12), 36 * 14 / 2.9); step = shine
else:
    camera((0, -13, 2.0), (0, 0, .14), 36 * 13 / 4.6)
    if WHAT == "drawn":
        wire = [band(1.0, oval(.006, .006, 2, 10), mats=(gold,)) for _ in (0, 1)]; pose(wire[0], -D, TILT); pose(wire[1], D, -TILT); live = []
        def step(f):
            for o in live:
                for c in list(o.children): bpy.data.objects.remove(c)
                bpy.data.objects.remove(o)
            live.clear(); u = ease_io(min(f / LOAD, 1)) * .75 + min(f / LOAD, 1) * .25; a = 2 * math.pi * u
            if u > .004: h = hers(0, a, False); m = his(-a, 0); pose(h, -D, TILT); pose(m, D, -TILT); live.extend((h, m))
            if f >= LOAD - 5:
                g = hers(0, .0001, True); [bpy.data.objects.remove(c) for c in list(g.children) if c.name.startswith("band")]; pose(g, -D, TILT); live.append(g); k = min((f - LOAD + 6) / 6, 1); k = 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2
                for c in g.children:
                    if not c.name.startswith("band"): c.matrix_parent_inverse = Matrix.Translation((0, 0, 1)) @ Matrix.Scale(max(k, .01), 4) @ Matrix.Translation((0, 0, -1))
            shine(f)
    else:
        h, m = hers(), his(); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
        for f in range(-1, 50):
            u = min(max(f / LOAD, 0), 1)
            if WHAT == "meet": k = 1 - ease_io(u) * .6 - (1 - (1 - u) ** 2) * .4; x = .60 * k; pose(h, -D - x, TILT, -x * 2.6); pose(m, D + x, -TILT, x * 2.6)
            else: y = 2 * math.pi * (ease_io(u) * .5 + (1 - (1 - u) ** 2) * .5); pose(h, -D, TILT, 0, y); pose(m, D, -TILT, 0, y)
            for o in (h, m):
                o.rotation_mode = "QUATERNION"; q = o.matrix_world.to_quaternion(); p = o.get("q"); q = -q if p and q.dot(p) < 0 else q; o["q"] = list(q); o.rotation_quaternion = q; o.location = o.matrix_world.translation; o.keyframe_insert("rotation_quaternion", frame=f); o.keyframe_insert("location", frame=f)
        def step(f): sc.frame_set(f); shine(f)
for f in range(F0, F1 + 1, STEP):
    p = os.path.join(OUT, "%s-%03d.png" % (WHAT, f))
    if not os.path.exists(p): step(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("ALL DONE")
