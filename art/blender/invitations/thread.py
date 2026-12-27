"""RED THREAD: the real objects.

  cord     one repeat of a twisted silk cord, see-through: the page lays it along its own path (thread.js)
  ring     a gold ring, lying down
  needle   a gold needle, point down
  linen    one tile of natural linen
  knot     the opening: a red cord comes in and turns, a second one finds its way through it, and they pull tight

Run:  blender -b --python-use-system-env -P art/blender/invitations/thread.py -- <what> <out> [tall|wide] [test]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "concepts"), os.path.join(HERE, "..", "materials")]
from common import *  # noqa: E402,F403
FRAMES = 84
SCALE = [1.0]                                                          # the cord's radius, for the depth of its filaments


def mesh(name, v, f, mat):
    me = bpy.data.meshes.new(name); f = np.asarray(f, np.int32); me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); me.loops.add(f.size); me.polygons.add(len(f))
    me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype=np.int32)); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def silk_red():
    """silk is thousands of filaments: each catches the light a little differently, and none is glossy like plastic"""
    m = bpy.data.materials.new("Red silk"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "fibre"
    def streak(scale, detail):
        z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = detail; z.inputs["Roughness"].default_value = 0.65; l.new(at.outputs["Vector"], z.inputs["Vector"]); return z.outputs[0]
    fine, broad = streak(9, 4), streak(2.2, 2)
    ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.30; ramp.color_ramp.elements[0].color = (0.115, 0.002, 0.007, 1); ramp.color_ramp.elements[1].position = 0.72; ramp.color_ramp.elements[1].color = (0.46, 0.016, 0.030, 1)
    l.new(fine, ramp.inputs[0]); l.new(ramp.outputs[0], b.inputs["Base Color"])
    mr = n.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.42; mr.inputs["To Max"].default_value = 0.72; l.new(broad, mr.inputs["Value"]); l.new(mr.outputs[0], b.inputs["Roughness"])
    bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.85; bu.inputs["Distance"].default_value = SCALE[0] * 0.05; l.new(fine, bu.inputs["Height"]); l.new(bu.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.42; b.inputs["Sheen Weight"].default_value = 0.30; b.inputs["Sheen Roughness"].default_value = 0.4; b.inputs["Sheen Tint"].default_value = (1, 0.35, 0.34, 1)
    return m


def gold():
    m = bpy.data.materials.new("Gold"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.60, 0.25, 1); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.16; return m


def cord(name, P, R, mat, period=7.7, M=108):
    """three plies twisted round each other, and the filaments of each ply twisted the other way"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / R
    N = np.zeros_like(P); n = np.cross(T[0], (0, 0, 1.0)); n = n / np.linalg.norm(n) if np.linalg.norm(n) > 1e-6 else np.array([0, 1.0, 0])
    for i in range(len(P)):
        n = n - T[i] * n.dot(T[i]); n /= np.linalg.norm(n); N[i] = n
    B = np.cross(T, N); phi = np.linspace(0, 2 * np.pi, M, endpoint=False); tw = 2 * np.pi * s / period
    d = (phi[None] - tw[:, None]) % (2 * np.pi / 3) - np.pi / 3; c, rp = 0.50, 0.52
    r = c * np.cos(d) + np.sqrt(np.maximum(rp ** 2 - (c * np.sin(d)) ** 2, 0)); own = np.arctan2(r * np.sin(d), r * np.cos(d) - c)      # the angle round its own ply
    k = 2 * np.pi * s[:, None] / period
    ply = np.floor((phi[None] - tw[:, None]) / (2 * np.pi / 3))
    v = P[:, None] + R * r[..., None] * (np.cos(phi)[None, :, None] * N[:, None] + np.sin(phi)[None, :, None] * B[:, None])
    i, j = np.mgrid[0:len(P) - 1, 0:M]; a = i * M + j; b = i * M + (j + 1) % M; f = np.stack([a, b, b + M, a + M], -1).reshape(-1, 4)
    o = mesh(name, v.reshape(-1, 3), f, mat)
    fib = np.stack([own * 1.1 + 0.5 * k, np.broadcast_to(s[:, None] * 0.035, own.shape), (ply % 3) * 7.3], -1); o.data.attributes.new("fibre", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", fib.astype(np.float32).ravel())
    return o


def turned(name, prof, mat, M=48, flat=None):
    """a turned thing: prof = [(along, radius)]; lies along x"""
    prof = np.array(prof, float); phi = np.linspace(0, 2 * np.pi, M, endpoint=False)
    sq = np.ones(len(prof)) if flat is None else np.asarray(flat); v = np.stack([np.repeat(prof[:, 0], M), (prof[:, 1:2] * np.cos(phi)).ravel(), (prof[:, 1:2] * sq[:, None] * np.sin(phi)).ravel()], -1)
    i, j = np.mgrid[0:len(prof) - 1, 0:M]; a = i * M + j; b = i * M + (j + 1) % M; return mesh(name, v, np.stack([a, b, b + M, a + M], -1).reshape(-1, 4), mat)


def above(w, h):
    cam = camera((0, 0, 9), (0, 0, 0), lens=100); cam.rotation_euler = (0, 0, 0); cam.data.type = "ORTHO"; cam.data.ortho_scale = max(w, h); return cam


def white_sky(v, c=(1, 0.97, 0.93)):
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs["Color"].default_value = (*c, 1); b.inputs["Strength"].default_value = v


def studio(strength=1.0):
    """a bright room out of focus: gold shows what is round it, and nothing makes it black"""
    white_sky(0.0); w = bpy.context.scene.world.node_tree; n, l = w.nodes, w.links; tc = n.new("ShaderNodeTexCoord"); g = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], g.inputs[0])
    mx = n.new("ShaderNodeMath"); mx.operation = "SUBTRACT"; l.new(g.outputs[1], mx.inputs[0]); l.new(g.outputs[0], mx.inputs[1]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.20, 0.15, 0.11, 1); e[1].position = 1.0; e[1].color = (2.2, 2.05, 1.8, 1); k = e.new(0.45); k.color = (0.62, 0.52, 0.42, 1); l.new(mx.outputs[0], r.inputs[0]); m2 = n.new("ShaderNodeMath")
    b = n["Background"]; l.new(r.outputs[0], b.inputs["Color"]); b.inputs["Strength"].default_value = strength; n.remove(m2)


def still(W, H, spp, clear=True):
    sc = reset(W, H, spp); sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = clear
    if clear: sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    return sc


def do_cord(out):
    W, H = 1280, 128; still(W, H, 256); R = 1.0; L = 7.7 / 3 * 10      # two twists more than the tile: pack_thread.py melts the ends together
    SCALE[0] = R; above(L, L * H / W); white_sky(0.55)
    x = np.arange(-L / 2 - 6, L / 2 + 6, 0.05); cord("Cord", np.stack([x, 0 * x, 0 * x], -1), R, silk_red(), M=160)
    area("Key", (0, 0.8, 9), (0, 0, 0), size=(60, 1.2), energy=2600, color=(1, 0.95, 0.88)).data.shape = "RECTANGLE"
    render_still(os.path.join(out, "cord.png"))


def do_ring(out):
    still(640, 640, 256); above(1.2, 1.2); studio(1.1)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.055, major_segments=200, minor_segments=48); o = bpy.context.active_object; bpy.ops.object.shade_smooth(); o.data.materials.append(gold())
    area("Key", (-1.4, 1.6, 2.2), (0, 0, 0), size=(0.9, 0.5), energy=60, color=(1, 0.93, 0.82)); render_still(os.path.join(out, "ring.png"))


def do_needle(out):
    still(160, 1200, 256); above(1.0 * 160 / 1200, 1.0); studio(1.1); g = gold(); t = np.linspace(0, 1, 160); x = -0.47 + 0.94 * t
    r = 0.017 * np.where(t < 0.02, np.sqrt(np.maximum(1 - (1 - t / 0.02) ** 2, 0)), 1) * (1 + 0.45 * np.exp(-((t - 0.09) / 0.055) ** 2)) * np.where(t > 0.45, (1 - (t - 0.45) / 0.55) ** 0.72, 1) + 0.0004
    n = turned("Needle", np.stack([x, r], -1), g, flat=1 - 0.45 * np.exp(-((t - 0.09) / 0.055) ** 2)); n.rotation_euler = (0, 0, -math.pi / 2)
    e = np.linspace(0, 1, 40); hole = turned("Eye", np.stack([-0.422 + 0.075 * e, 0.0098 * np.sqrt(np.maximum(1 - (2 * e - 1) ** 6, 1e-6))], -1), g, flat=np.full(40, 8.0)); hole.rotation_euler = n.rotation_euler; hole.hide_render = True
    b = n.modifiers.new("Eye", "BOOLEAN"); b.object = hole; b.operation = "DIFFERENCE"; b.solver = "EXACT"
    area("Key", (-1.4, 1.2, 2.2), (0, 0, 0), size=(0.5, 1.6), energy=40, color=(1, 0.93, 0.82)); render_still(os.path.join(out, "needle.png"))


def linen(tile, val=1.0):
    return scanned("Linen", "rough_linen", tile, tint=(1.0, 0.885, 0.70), sat=0.35, val=val, contrast=1.15, rough=(0.85, 1.0), bump=0.8, depth=tile * 0.006)


def do_linen(out):
    still(1024, 1024, 128, False); above(1, 1); white_sky(0.62); bpy.ops.mesh.primitive_plane_add(size=4); bpy.context.active_object.data.materials.append(linen(1.0, 1.78))
    d = bpy.data.lights.new("Sun", "SUN"); d.energy = 2.0; d.angle = 0.1; d.color = (1, 0.96, 0.9); o = bpy.data.objects.new("Sun", d); o.rotation_euler = (math.radians(48), 0, math.radians(35)); bpy.context.scene.collection.objects.link(o)
    render_still(os.path.join(out, "linen.png"))


ease = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def bight(r, w, wi, R, sway):
    """one cord: in from the left, round a loop, out to the left; its loop lies over the other cord, its legs under the other's loop"""
    c = r - w; x = np.arange(-7.0, c, 0.012); hw = wi + (w - wi) * ease(-0.12 * r, c, x)
    far = np.maximum(-x - r - 0.25, 0); up = hw + 0.16 * far ** 1.3 + sway * 0.10 * np.sin(far * 1.7); dn = hw + 0.10 * far ** 1.35 - sway * 0.08 * np.sin(far * 1.4)
    th = np.arange(0, math.pi, 0.012 / w); X = np.concatenate([x, c + w * np.sin(th), x[::-1]]); Y = np.concatenate([up, w * np.cos(th), -dn[::-1]])
    Z = R + 2.15 * R * ease(-0.62 * r, -0.12 * r, X); P = np.stack([X, Y, Z], -1)
    for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = int(s[-1] / 0.0085); u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s, P[:, k]) for k in range(3)], -1)


def do_knot(out, shape, test):
    W, H = (1080, 1920) if shape == "tall" else (1920, 1080); sc = still(W, H, 64 if not test else 48, False); R = 0.125
    if test: sc.render.resolution_percentage = 50
    turn = math.radians(-62 if shape == "tall" else -14); red, g = None, gold(); SCALE[0] = R; red = silk_red(); w = 2.9 if shape == "tall" else 5.4
    cam = camera((0, -1.0, 11), (0, 0, 0), lens=100, fstop=None); cam.data.lens = 36 * 11.05 / max(w, w * H / W)
    bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.active_object.data.materials.append(linen(3.4, 1.42))
    white_sky(0.42); k = area("Window", (-5.5, 4.2, 3.6), (0, 0, 0), size=(2.2, 2.2), energy=1150, color=(1, 0.94, 0.85)); area("Far", (5, -4, 5), (0, 0, 0), size=(4, 4), energy=130, color=(0.9, 0.94, 1))
    d = os.path.join(out, "knot-" + shape); os.makedirs(d, exist_ok=True); rot = lambda P, a: np.stack([P[:, 0] * math.cos(a) - P[:, 1] * math.sin(a), P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a), P[:, 2]], -1)
    reach = w * (H / W if shape == "tall" else 1) * 0.56 + 0.4
    for f in ((12, 30, 46, 58, 83) if test else range(FRAMES)):
        if not test and os.path.exists(os.path.join(d, "f%03d.png" % f)): continue      # carries on where it was stopped
        t = f / 24; q = ease(2.05, 3.05, t); q = q + 0.03 * math.sin(math.pi * np.clip((t - 2.95) / 0.45, 0, 1)); r, wd, wi = 1.42 - 0.66 * q, 0.76 - 0.31 * q, 0.40 - 0.245 * q; made = []
        for who, (a, start, end) in enumerate(((turn, 0.0, 1.35), (turn + math.pi, 0.75, 2.1))):
            P = bight(r, wd, wi, R, 1 if who else -1); first = np.argmax(np.hypot(P[:, 0], P[:, 1]) < reach); last = len(P) - 1 - first; g01 = np.clip((t - start) / (end - start), 0, 1); g01 = g01 * g01 * (3 - 2 * g01) * 0.5 + g01 * 0.5
            n = int(first + (last - first + 60) * g01)
            if g01 <= 0: continue
            P = rot(P, a); P = P[:n] if g01 < 1 else P
            if len(P) < 40: continue
            made.append(cord("Cord%d" % who, P, R, red))
            if g01 < 1:
                T = mathutils.Vector(P[-1] - P[-12]).normalized(); tip = turned("Tip", [(-0.10, 0.0), (-0.10, R * 1.02), (0.0, R * 1.06), (0.02, R * 0.98), (0.40, R * 0.80), (0.47, R * 0.55), (0.49, 0.0)], g); tip.location = P[-1]; tip.rotation_euler = T.to_track_quat("X", "Z").to_euler(); made.append(tip)
        sc.render.filepath = os.path.join(d, "f%03d.png" % f); bpy.ops.render.render(write_still=True)
        for o in made: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; what, out = a[:2]; os.makedirs(out, exist_ok=True)
    if what == "knot": do_knot(out, a[2] if len(a) > 2 else "tall", "test" in a)
    else:
        for n in (("cord", "ring", "needle", "linen") if what == "objects" else (what,)): {"cord": do_cord, "ring": do_ring, "needle": do_needle, "linen": do_linen}[n](out)
