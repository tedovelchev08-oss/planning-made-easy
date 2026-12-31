"""INSCRIPTION: the stone, and what is cut into it by a sculptor (the names are cut by the page itself, carve.js).

  slab     white marble (ambientCG Marble001, CC0) in soft daylight (tall, wide)
  shade    the shadow of an olive branch in the sun, on white: the page lays it over the stone and lets it sway
  wreath   a laurel wreath in low relief, for the couple's names; on white, lit like the page's own letters
  garland  a branch in low relief, to lie between sections

Run:  blender -b --python-use-system-env -P art/blender/invitations/marble.py -- <slab|shade|wreath|garland|all> <out>
Then pack_marble.py turns shade and reliefs into see-through layers of shadow and light."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "concepts"), os.path.join(HERE, "..", "materials")]
from common import *  # noqa: E402,F403
from scipy.ndimage import gaussian_filter  # noqa: E402

TEX = os.path.join(LIBRARY, "textures", "Marble001", "Marble001_2K-JPG_")


def plain(name, colour, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = rough
    return m


def above(w, h):
    cam = camera((0, 0, 9), (0, 0, 0), lens=100); cam.rotation_euler = (0, 0, 0)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = max(w, h)


def sky(v):
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs["Color"].default_value = (1, 1, 1, 1); b.inputs["Strength"].default_value = v


def sun(angle, elevation, power, soft):
    """from the upper left, as on the page: angle from the right, against the clock"""
    d = bpy.data.lights.new("Sun", "SUN"); d.energy = power; d.angle = math.radians(soft); o = bpy.data.objects.new("Sun", d)
    a, e = math.radians(angle), math.radians(elevation); v = mathutils.Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    o.rotation_euler = v.to_track_quat("Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)


def slab(out, shape):
    W, H = (1290, 2580) if shape == "tall" else (2560, 1440); sc = reset(W, H, 64); sc.view_settings.view_transform = "Standard"; h = 2.0; w = h * W / H; above(w, h); sky(0.55)
    m = bpy.data.materials.new("Marble"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); l.new(tc.outputs["Object"], mp.inputs[0])
    mp.inputs["Rotation"].default_value[2] = math.radians(24); s = 0.42 if shape == "tall" else 0.27; mp.inputs["Scale"].default_value = (s, s, s); mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    def tex(f, raw):
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX + f + ".jpg"); t.interpolation = "Cubic"; t.extension = "MIRROR"
        if raw: t.image.colorspace_settings.name = "Non-Color"
        l.new(mp.outputs[0], t.inputs[0]); return t
    calm = n.new("ShaderNodeMix"); calm.data_type = "RGBA"; calm.inputs[0].default_value = 0.55      # the veins stay, the blotches step back behind the words
    calm.inputs[7].default_value = (0.80, 0.765, 0.715, 1); l.new(tex("Color", False).outputs[0], calm.inputs[6]); l.new(calm.outputs[2], b.inputs["Base Color"]); l.new(tex("Roughness", True).outputs[0], b.inputs["Roughness"])
    bpy.ops.mesh.primitive_plane_add(size=8); bpy.context.active_object.data.materials.append(m)
    k = area("Window", (-2.6, 2.4, 2.2), (0.2, -0.1, 0), size=(1.8, 1.8), energy=95, color=(1, 0.95, 0.87)); k.visible_glossy = False
    render_still(os.path.join(out, "slab-%s.png" % shape))


def twig(rng, n, length, bend):
    """an olive twig as points, headings and leaves in pairs: (x, y, angle, length, width)"""
    t = np.linspace(0, 1, 60); a = bend * (t - 0.3); dx = np.cumsum(np.cos(a)) * length / 60; dy = np.cumsum(np.sin(a)) * length / 60
    leaves = []
    for i in range(n):
        u = 0.06 + 0.92 * i / (n - 1); k = min(59, int(u * 59)); size = 1.0 - 0.45 * u
        for side in (1, -1):
            if n < 10 and rng.random() < 0.12:
                continue
            k = min(59, max(0, k + int(rng.integers(-2, 3)))) if n < 10 else k
            leaves.append((dx[k], dy[k], a[k] + side * rng.uniform(0.45, 0.85) * (1.1 - 0.5 * u), rng.uniform(0.80, 1.25) * size, rng.uniform(0.15, 0.22) * size))
    leaves.append((dx[-1], dy[-1], a[-1], 0.6, 0.13))
    return dx, dy, a, leaves


def shade(out):
    W, H = 1400, 1800; sc = reset(W, H, 200); sc.view_settings.view_transform = "Standard"; h = 2.4; above(h * W / H, h); sky(0.30); sun(128, 50, 3.0, 1.6)
    bpy.ops.mesh.primitive_plane_add(size=12); bpy.context.active_object.data.materials.append(plain("White", (0.8, 0.8, 0.8)))
    rng = np.random.default_rng(12); leaf = plain("Leaf", (0.05, 0.05, 0.05)); V, F = [], []
    for x, y, z, turn, size in ((-1.45, 0.95, 0.42, -0.35, 0.30), (-1.35, 1.45, 0.75, -0.75, 0.34), (-0.4, 1.75, 0.55, -1.15, 0.30), (0.75, 1.7, 1.0, -1.75, 0.34), (-1.6, 0.1, 1.2, 0.05, 0.32), (1.4, -1.35, 0.9, 2.5, 0.28), (1.55, -0.75, 1.3, 2.9, 0.28)):
        dx, dy, a, leaves = twig(rng, 9, 1.25, rng.uniform(-0.7, 0.7)); c, s = math.cos(turn), math.sin(turn)
        off = 0.0                                                      # the sun moves shadows down and to the right: hang them that much higher
        ox, oy = x + math.cos(math.radians(128)) * z / math.tan(math.radians(50)), y + math.sin(math.radians(128)) * z / math.tan(math.radians(50))
        for lx, ly, la, ll, lw in leaves:
            u = np.linspace(0, 1, 9); wid = np.sin(np.pi * u ** 0.8) * lw * size * 0.5; tilt = rng.uniform(-0.9, 0.9); cen = np.stack([lx + u * ll * size * math.cos(la), ly + u * ll * size * math.sin(la)], -1); nrm = np.array([-math.sin(la), math.cos(la)])
            pts = np.concatenate([cen + wid[:, None] * nrm * math.cos(tilt), cen - wid[:, None] * nrm * math.cos(tilt)]); b = len(V)
            zz = z + np.concatenate([wid, -wid]) * math.sin(tilt)
            V += [(ox + c * p[0] - s * p[1], oy + s * p[0] + c * p[1], q) for p, q in zip(pts, zz)]; F += [(b + i, b + i + 1, b + 9 + i + 1, b + 9 + i) for i in range(8)]
        b = len(V)
        for i in range(60):
            for side in (0.006, -0.006):
                px, py = dx[i] - math.sin(a[i]) * side * (1.5 - i / 60), dy[i] + math.cos(a[i]) * side * (1.5 - i / 60); V.append((ox + c * px - s * py, oy + s * px + c * py, z))
        F += [(b + 2 * i, b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1) for i in range(59)]
    me = bpy.data.meshes.new("Olive"); me.from_pydata(V, [], F); me.materials.append(leaf); o = bpy.data.objects.new("Olive", me); sc.collection.objects.link(o); o.visible_camera = False
    render_still(os.path.join(out, "shade.png"))


def relief(out, name, W, H, leaves, stems, fruit, unit):
    """leaves, stem and olives as one height field, cut from the slab in low relief"""
    px = H * 0.75; w, h = W / H * 2 / 2, 1.0; gw, gh = int(w * 1.04 * px), int(h * 1.04 * px); ys, xs = np.mgrid[0:gh, 0:gw]
    X, Y = (xs - gw / 2) / px, (gh / 2 - ys) / px; Z = np.zeros((gh, gw))
    def near(x, y, r):
        i0, i1 = np.clip([(gh / 2 - (y + r) * px), (gh / 2 - (y - r) * px)], 0, gh).astype(int); j0, j1 = np.clip([gw / 2 + (x - r) * px, gw / 2 + (x + r) * px], 0, gw).astype(int); return slice(i0, i1), slice(j0, j1)
    for x, y, r in stems:
        b = near(x, y, r); d = np.hypot(X[b] - x, Y[b] - y) / r; Z[b] = np.maximum(Z[b], 1.1 * r * np.sqrt(np.maximum(1 - d ** 2, 0)))
    for k, (x, y, a, ll, lw) in enumerate(leaves):
        b = near(x + ll / 2 * math.cos(a), y + ll / 2 * math.sin(a), ll * 0.6); U = (X[b] - x) * math.cos(a) + (Y[b] - y) * math.sin(a); S = -(X[b] - x) * math.sin(a) + (Y[b] - y) * math.cos(a)
        u = np.clip(U / ll, 0, 1); S = S - 0.05 * ll * np.sin(np.pi * u) * (1 if k % 2 else -1); half = np.maximum(np.sin(np.pi * u ** 0.78), 0) * lw / 2 + 1e-6; q = np.abs(S) / half
        body = np.maximum(1 - q ** 2.4, 0) ** 0.5 * (0.55 + 0.45 * np.sin(np.pi * u)); rib = np.exp(-(S / (0.055 * lw)) ** 2)
        z = lw * 0.42 * body * (1 - 0.42 * rib * (q < 1)) + 0.012 * unit * (k % 3); Z[b] = np.where((q < 1) & (U > 0) & (U < ll), np.maximum(Z[b], z), Z[b])
    for x, y, r in fruit:
        b = near(x, y, r * 1.3); d = np.hypot(X[b] - x, (Y[b] - y) / 1.2) / r; Z[b] = np.maximum(Z[b], 1.25 * r * np.sqrt(np.maximum(1 - d ** 2, 0)))
    Z = gaussian_filter(Z, 0.0016 * px + 0.5)
    sc = reset(W, H, 160); sc.view_settings.view_transform = "Standard"; above(w, h); sky(0.34); sun(135, 30, 3.4, 5)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); i, j = np.mgrid[0:gh - 1, 0:gw - 1]; a = (i * gw + j).ravel(); f = np.stack([a, a + gw, a + gw + 1, a + 1], -1).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(f.size); me.polygons.add(len(f))
    me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set("use_smooth", [True] * len(f)); me.materials.append(plain("White", (0.8, 0.8, 0.8))); sc.collection.objects.link(bpy.data.objects.new(name, me))
    render_still(os.path.join(out, name + ".png"))


def wreath(out):
    rng = np.random.default_rng(4); leaves, stems, fruit = [], [], []; R = 0.385
    for side in (1, -1):
        for t in np.linspace(-0.035, 0.93, 280):
            a = -math.pi / 2 + side * t * math.pi; stems.append((R * math.cos(a), R * math.sin(a), 0.0075 * (1.25 - 0.7 * t)))
        for i in range(19):
            t = 0.05 + 0.90 * i / 18; a = -math.pi / 2 + side * t * math.pi; way = a + side * math.pi / 2
            for lean in (1, -1):
                ll = rng.uniform(0.115, 0.14) * (1.08 - 0.35 * t); leaves.append((R * math.cos(a), R * math.sin(a), way + lean * rng.uniform(0.42, 0.66), ll, ll * rng.uniform(0.25, 0.30)))
            if i % 4 == 2:
                r = R + rng.choice((-0.036, 0.036)); fruit.append((r * math.cos(a + 0.05), r * math.sin(a + 0.05), 0.0125))
        a = -math.pi / 2 + side * 0.94 * math.pi; leaves.append((R * math.cos(a), R * math.sin(a), a + side * math.pi / 2, 0.08, 0.02))
    relief(out, "wreath", 1500, 1500, leaves, stems, fruit, 0.2)


def garland(out):
    rng = np.random.default_rng(7); leaves, stems, fruit = [], [], []; W, H = 2200, 620; half = W / H / 2 * 0.93
    y = lambda x: 0.13 * (abs(x) / half) ** 1.6 - 0.06 + 0.02 * math.sin(x * 5)
    for side in (1, -1):
        for x in np.linspace(0.02, half * 0.96, 420):
            stems.append((side * x, y(side * x), 0.0125 * (1.2 - 0.75 * x / half)))
        for i in range(14):
            u = 0.03 + 0.92 * i / 13; x = side * u * half; s = (y(x + 0.01) - y(x - 0.01)) / 0.02; way = math.atan(s) + (0 if side > 0 else math.pi)
            for lean in (1, -1):
                ll = rng.uniform(0.24, 0.31) * (1.08 - 0.5 * u); leaves.append((x, y(x), way + lean * rng.uniform(0.42, 0.72), ll, ll * rng.uniform(0.24, 0.30)))
            if i % 4 == 1:
                fruit.append((x - side * 0.03, y(x) + rng.choice((-0.10, 0.10)), 0.03))
        x = side * half * 0.96; leaves.append((x, y(x), 0.2 if side > 0 else math.pi - 0.2, 0.13, 0.034))
    relief(out, "garland", W, H, leaves, stems, fruit, 0.4)


if __name__ == "__main__":
    which, out = args(); os.makedirs(out, exist_ok=True)
    if which in ("slab", "all"): slab(out, "tall"); slab(out, "wide")
    if which in ("shade", "all"): shade(out)
    if which in ("wreath", "all"): wreath(out)
    if which in ("garland", "all"): garland(out)
