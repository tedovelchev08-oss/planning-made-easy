"""ART DECO, the small parts of the page: `marble` a slab of black marble, `rule` a brass moulding seen from
above (repeats sideways), `medal` a brass sunburst medallion, plain in the middle for their initials. The reply is the lift's own panel: `panel` the brass plate
(cut in nine by the page, so it grows with the form), `off` and `lit` a call button, `dial` the half-round floor
indicator, `hand` its arrow.

Run:  blender -b --python-use-system-env -P art/blender/invitations/deco_parts.py -- <marble|rule|medal|panel|off|lit|dial|hand> <out>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
from common import *  # noqa: E402,F403

part, out = args()
W, H, SPAN = {"marble": (1100, 1500, 1.1), "rule": (1200, 60, 0.6), "medal": (760, 760, 0.76),
              "panel": (1000, 1000, 1.0), "off": (400, 400, 0.4), "lit": (400, 400, 0.4), "dial": (1200, 640, 1.2), "hand": (100, 600, 0.1)}[part]
sc = reset(W, H, 160)
# brass seen from straight above mirrors whatever is overhead, so it needs a whole studio round it, not a lamp
sc.world.use_nodes = True; nt = sc.world.node_tree; nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(LIBRARY, "hdris", "studio_small_09_2k.hdr"))
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(38), math.radians(24), math.radians(30))
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = {"marble": 0.5, "rule": 1.5, "medal": 1.3}.get(part, 0.42)
nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], env.inputs[0])
nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], nt.nodes.new("ShaderNodeOutputWorld").inputs[0])
sc.render.film_transparent = part not in ("marble", "rule")
hi = principled("BrassPolished", (0.86, 0.60, 0.28), 0.20, 1.0)[0]
lo = principled("BrassSatin", (0.70, 0.46, 0.20), 0.36, 1.0)[0]
black = principled("Lacquer", (0.010, 0.009, 0.009), 0.2)[0]
cam = camera((0, 0, 3), (0, 0, 0), lens=50); cam.data.type = "ORTHO"; cam.data.ortho_scale = SPAN * max(1, H / W)


def solid(name, rows, mats, pick=lambda i: 0, closed=False):
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rows]
    for i in range(len(vs) if closed else len(vs) - 1):
        a, b = vs[i], vs[(i + 1) % len(vs)]
        for j in range(len(a) - 1):
            f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])); f.material_index = pick(i)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    return o


if part == "marble":
    ground(scanned("Marble", "Marble016", 1.5, tint=(0.75, 0.70, 0.65), contrast=1.25, rough=(0.10, 0.22), bump=0.0), 6)
    area("Key", (-1.6, 1.8, 2.4), (0, 0, 0), (1.6, 1.6), 60, (1.0, 0.92, 0.82))
elif part == "rule":
    # a stepped moulding: thin fillet, ridge, thin fillet
    prof = [(-.0150, 0), (-.0150, .004), (-.0128, .004), (-.0128, 0), (-.0085, 0), (-.0085, .003), (0, .0115), (.0085, .003), (.0085, 0), (.0128, 0), (.0128, .004), (.0150, .004), (.0150, 0)]
    solid("Rule", [[(x, y, z) for y, z in prof] for x in (-1, 1)], (hi,))
    ground(black, 4, -0.001)
    area("Key", (0, 1.4, 1.2), (0, 0, 0), (6, 0.5), 160, (1.0, 0.86, 0.68)); area("Fill", (0, -1.4, 0.8), (0, 0, 0), (6, 0.3), 14, (1.0, 0.76, 0.52))
elif part == "panel":
    # brushed plate with stepped corners, a raised edge, a groove, and a screw in each corner
    brushed, n_, l_, b_ = principled("Brushed", (0.80, 0.57, 0.29), 0.34, 1.0)
    tc = n_.new("ShaderNodeTexCoord"); mp_ = n_.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (420, 1.2, 1)
    nz = n_.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 6
    l_.new(tc.outputs["Object"], mp_.inputs[0]); l_.new(mp_.outputs[0], nz.inputs["Vector"])
    rp = n_.new("ShaderNodeMapRange"); rp.inputs["To Min"].default_value = 0.26; rp.inputs["To Max"].default_value = 0.46
    l_.new(nz.outputs["Fac"], rp.inputs[0]); l_.new(rp.outputs[0], b_.inputs["Roughness"])
    bp = n_.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.0006
    l_.new(nz.outputs["Fac"], bp.inputs["Height"]); l_.new(bp.outputs[0], b_.inputs["Normal"])
    def outline(e, st):
        q = [(e, e - 2 * st), (e - st, e - 2 * st), (e - st, e - st), (e - 2 * st, e - st), (e - 2 * st, e)]
        return q + [(-x, y) for x, y in q[::-1]] + [(-x, -y) for x, y in q] + [(x, -y) for x, y in q[::-1]]
    def slab_(rings, mat, cap):
        bm = bmesh.new(); vs = [[bm.verts.new((x, y, z)) for x, y in outline(e, st)] for e, st, z in rings]
        for a, b in zip(vs, vs[1:]):
            for j in range(len(a)):
                bm.faces.new((a[j], a[(j + 1) % len(a)], b[(j + 1) % len(a)], b[j]))
        if cap:
            bm.faces.new(vs[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("Plate"); bm.to_mesh(me); bm.free(); me.materials.append(mat); sc.collection.objects.link(bpy.data.objects.new("Plate", me))
    S = 0.030
    slab_([(0.490, S, 0), (0.490, S, 0.018), (0.484, S, 0.024), (0.470, S, 0.024), (0.464, S, 0.016)], hi, False)      # the raised edge
    slab_([(0.464, S, 0.016), (0.452, S, 0.016), (0.452, S, 0.0165)], black, False)                                  # a line of black enamel
    slab_([(0.452, S, 0.0165), (0.449, S, 0.021), (0.446, S, 0.021)], hi, False)
    slab_([(0.446, S, 0.021), (0.4459, S, 0.021)], brushed, True)
    for x in (-1, 1):
        for y in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.013, segments=48, ring_count=24, location=(x * 0.352, y * 0.405, 0.021)); o = bpy.context.active_object
            o.scale = (1, 1, 0.42); o.data.materials.append(hi); bpy.ops.object.shade_smooth()
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x * 0.352, y * 0.405, 0.0265)); c = bpy.context.active_object
            c.scale = (0.021, 0.0026, 0.003); c.rotation_euler.z = 0.5 + x * 0.9 + y * 0.4; c.data.materials.append(black)
elif part in ("off", "lit"):
    ring = lambda r0, r1, z0, z1, mat, b=0.004: solid("Ring", [[(r * math.sin(a), r * math.cos(a), q) for r, q in ((r0, 0), (r0, z1 - b), (r0 + b, z1), (r1 - b, z1), (r1, z1 - b), (r1, z0))]
                                       for a in np.linspace(0, 2 * math.pi, 200, endpoint=False)], (mat,), closed=True)
    ring(0.150, 0.186, 0, 0.034, hi, 0.009); ring(0.138, 0.151, 0, 0.020, black, 0.001); ring(0.126, 0.139, 0, 0.030, hi)
    glass, n_, l_, b_ = principled("Glass", (0.86, 0.76, 0.58) if part == "off" else (1.0, 0.80, 0.46), 0.22)
    b_.inputs["Coat Weight"].default_value = 0.8
    if part == "lit":                                             # a lamp behind milk glass: brightest in the middle
        gr = n_.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; tc = n_.new("ShaderNodeTexCoord"); mp_ = n_.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (5.2, 5.2, 0)
        l_.new(tc.outputs["Object"], mp_.inputs[0]); l_.new(mp_.outputs[0], gr.inputs[0])
        mr = n_.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.5; mr.inputs["To Max"].default_value = 2.6; l_.new(gr.outputs["Fac"], mr.inputs[0])
        b_.inputs["Emission Color"].default_value = (1.0, 0.56, 0.16, 1); l_.new(mr.outputs[0], b_.inputs["Emission Strength"])
    N = 40
    solid("Dome", [[(0.127 * math.sin(t) * math.sin(a), 0.127 * math.sin(t) * math.cos(a), 0.012 + 0.020 * math.cos(t)) for t in np.linspace(0.001, math.pi / 2, N)]
                   for a in np.linspace(0, 2 * math.pi, 160, endpoint=False)], (glass,), closed=True)
    for o in list(sc.collection.objects):
        if o.name.startswith("Dome"):
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
elif part == "dial":
    enamel = principled("Enamel", (0.90, 0.77, 0.56), 0.28)[0]; CY = -0.30
    def sector(r0, r1, z, mat, a0=0.0, a1=math.pi, b=0.004, k=160):
        return solid("Arc", [[(r * math.cos(a), CY + r * math.sin(a), q) for r, q in ((r0, 0), (r0, z - b), (r0 + b, z), (r1 - b, z), (r1, z - b), (r1, 0))] for a in np.linspace(a0, a1, k)], (mat,))
    sector(0.001, 0.500, 0.008, enamel, b=0.0002)
    sector(0.500, 0.548, 0.040, hi, b=0.010); sector(0.470, 0.482, 0.013, black, b=0.0005); sector(0.560, 0.574, 0.022, hi)
    for i in range(37):                                           # a sun of thin rays inside, as on the doors
        a = math.pi * i / 36
        sector(0.135, 0.255 if i % 3 else 0.300, 0.012, lo if i % 3 else hi, a - 0.007, a + 0.007, 0.001, 3)
    sector(0.0, 0.115, 0.030, hi, b=0.008)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, CY - 0.004, 0.016)); o = bpy.context.active_object; o.scale = (1.172, 0.034, 0.044); o.data.materials.append(hi)
    bv = o.modifiers.new("B", "BEVEL"); bv.width = 0.008; bv.segments = 3
else:
    if part == "hand":                                            # the arrow: a folded blade, its pivot 5 cm from the bottom
        L, B = 0.285, -0.25
        solid("Hand", [[(-w, y, 0), (0, y, h), (w, y, 0)] for y, w, h in ((B - 0.035, 0.010, 0.006), (B, 0.017, 0.011), (B + 0.36, 0.0075, 0.009), (B + 0.361, 0.032, 0.011), (B + 0.50, 0.0004, 0.004))], (black,))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.027, segments=64, ring_count=32, location=(0, B, 0.008)); o = bpy.context.active_object; o.scale.z = 0.6; o.data.materials.append(hi); bpy.ops.object.shade_smooth()
        area("Key", (-1.2, 1.3, 1.5), (0, 0, 0), (0.5, 1.6), 34, (1.0, 0.88, 0.70))
        render_still(os.path.join(out, "deco-hand.png")); sys.exit()
    n = 48; R0, R1 = 0.215, 0.345
    rows = []
    for i in range(2 * n):                                        # folded rays: up on the ridge, down in the crease
        a = math.pi * i / n; z = 0.030 if i % 2 else 0.004
        rows.append([(r * math.sin(a), r * math.cos(a), z) for r in (R0, R1)])
    solid("Rays", rows, (hi, black), lambda i: (i // 2) % 2, True)
    def ring(r0, r1, z, mat, b=0.004):
        return solid("Ring", [[(r * math.sin(a), r * math.cos(a), q) for r, q in ((r0, 0), (r0, z - b), (r0 + b, z), (r1 - b, z), (r1, z - b), (r1, 0))]
                              for a in np.linspace(0, 2 * math.pi, 240, endpoint=False)], (mat,), closed=True)
    ring(0.342, 0.366, 0.044, hi); ring(0.198, 0.220, 0.044, hi); ring(0.182, 0.189, 0.026, lo, 0.002)
    ring(0.0005, 0.200, 0.012, black, 0.0002)
    area("Key", (-1.2, 1.3, 1.5), (0, 0, 0), (0.5, 1.6), 34, (1.0, 0.88, 0.70)); area("Rim", (1.4, -0.6, 0.9), (0, 0, 0), (0.4, 1.6), 16, (1.0, 0.78, 0.54))
if part in ("panel", "off", "lit", "dial"):
    area("Key", (-1.2, 1.5, 1.6), (0, 0, 0), (0.7, 1.6), 9, (1.0, 0.90, 0.74))
render_still(os.path.join(out, "deco-%s.png" % part))
