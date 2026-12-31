"""Preview pictures only: the proposed reply and top row of a design, each as one phone screen (390 x 844), without the words.
Run:  blender -b --python-use-system-env -P art/blender/invitations/reply_ideas.py -- <cinema|cards|chart> <out>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
from common import *  # noqa: E402,F403

part, out = args()
sc = reset(780, 1688, 160); LINK = sc.collection.objects.link; rng = np.random.default_rng(3)
P = lambda x, y, z=0.0: ((x - 195) / 1000, (422 - y) / 1000, z)              # phone pixels to metres: 1 px is 1 mm
cam = camera((0, 0, 3), (0, 0, 0), lens=50); cam.data.type = "ORTHO"; cam.data.ortho_scale = 0.844
sc.world.use_nodes = True; nt = sc.world.node_tree; nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(LIBRARY, "hdris", "studio_small_09_2k.hdr"))
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(38), math.radians(24), math.radians(30))
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = {"cinema": 0.16, "cards": 0.30, "chart": 0.42}[part]
nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], env.inputs[0])
nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], nt.nodes.new("ShaderNodeOutputWorld").inputs[0])
gold = principled("Gold", (0.90, 0.60, 0.22), 0.16, 1.0)[0]; brass_ = principled("Brass", (0.80, 0.55, 0.26), 0.3, 1.0)[0]
steel = principled("Steel", (0.9, 0.72, 0.42), 0.18, 1.0)[0]; dark = principled("Dark", (0.012, 0.009, 0.007), 0.5)[0]


def mesh(name, rows, mat, closed=True, smooth=True):
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rows]
    for i in range(len(vs) if closed else len(vs) - 1):
        a, b = vs[i], vs[(i + 1) % len(vs)]
        for j in range(len(a) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); LINK(o)
    return o


def lathe(x, y, prof, mat, wob=0.0, z=0.0, seed=0):
    """a turned thing seen from above; prof: (radius, height) in mm from the middle out; wob: how uneven its edge is"""
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4); rows = []
    for a in np.linspace(0, 2 * math.pi, 160, endpoint=False):
        k = 1 + wob * sum(math.sin(a * (n + 2) + ph[n]) / (n + 1.5) for n in range(4))
        rows.append([(q * k * math.sin(a) / 1000, q * k * math.cos(a) / 1000, h / 1000) for q, h in prof])
    o = mesh("Turned", rows, mat); o.location = P(x, y, z)
    return o


def box(x0, x1, y0, y1, z0, z1, mat, bevel=2.0, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.scale = ((x1 - x0) / 1000, (y1 - y0) / 1000, (z1 - z0) / 1000)
    bpy.ops.object.transform_apply(scale=True); o.location = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2000); o.rotation_euler.z = rot; o.data.materials.append(mat)
    b = o.modifiers.new("B", "BEVEL"); b.width = bevel / 1000; b.segments = 4
    return o


def tube(pts, r, mat, taper=None):
    """a cord through points (x, y, z) in phone pixels"""
    c = bpy.data.curves.new("Cord", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r / 1000; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = min(4, len(pts))
    for i, (x, y, z) in enumerate(pts):
        s.points[i].co = (*P(x, y, z / 1000), 1); s.points[i].radius = taper[i] if taper else 1
    c.materials.append(mat); o = bpy.data.objects.new("Cord", c); LINK(o)
    return o


def words(t, x, y, size, mat, font=EBG, z=0.0, deep=0.6):
    c = bpy.data.curves.new("T", "FONT"); c.body = t; c.font = bpy.data.fonts.load(font); c.size = size / 1000; c.extrude = deep / 1000; c.bevel_depth = 0.00025
    c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(mat); o = bpy.data.objects.new("T", c); LINK(o); o.location = P(x, y, z / 1000)
    return o


flame = bpy.data.materials.new("Flame"); flame.use_nodes = True; flame.node_tree.nodes.clear()
e_ = flame.node_tree.nodes.new("ShaderNodeEmission"); e_.inputs["Color"].default_value = (1.0, 0.62, 0.24, 1); e_.inputs["Strength"].default_value = 14
flame.node_tree.links.new(e_.outputs[0], flame.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
wax, _, _, wb = principled("Candle", (0.86, 0.76, 0.58), 0.45); wb.inputs["Subsurface Weight"].default_value = 0.3


def candle(x, y, h, r, lit, z=14):
    """standing up the screen, its foot at y"""
    n = 20; k = 40
    prof = [(0, 0), (r, 0), (r, h - 1), (r - 1, h), (0, h - 1.5)]
    mesh("Candle", [[((x - 195 + q * math.cos(a)) / 1000, (422 - y + v) / 1000, (z + q * math.sin(a)) / 1000) for q, v in prof] for a in np.linspace(0, 2 * math.pi, k, endpoint=False)], wax)
    tube([(x, y - h + 2, z), (x, y - h - 5, z)], 0.6, dark)
    if lit:
        f = [(3.6 * math.sin(math.pi * t ** 0.62) * (1 - t * 0.25), 17 * t) for t in np.linspace(0, 1, n)]
        mesh("Flame", [[((x - 195 + q * math.cos(a)) / 1000, (422 - (y - h - 2) + v) / 1000, (z + q * math.sin(a)) / 1000) for q, v in f] for a in np.linspace(0, 2 * math.pi, k, endpoint=False)], flame)
        d = bpy.data.lights.new("Glow", "POINT"); d.energy = 0.10; d.shadow_soft_size = 0.008; d.color = (1.0, 0.62, 0.30)
        o = bpy.data.objects.new("Glow", d); LINK(o); o.location = P(x, y - h - 10, (z + 16) / 1000)


glow = bpy.data.materials.new("Lit"); glow.use_nodes = True; glow.node_tree.nodes.clear()
g_ = glow.node_tree.nodes.new("ShaderNodeEmission"); g_.inputs["Color"].default_value = (1.0, 0.80, 0.52, 1); g_.inputs["Strength"].default_value = 1.15
glow.node_tree.links.new(g_.outputs[0], glow.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
paper = scanned("Paper", "Paper001", 0.2, tint=(0.95, 0.88, 0.74), rough=(0.7, 0.9), bump=0.25, depth=0.0006)


def sheet(pts, z, thick, mat, bend=None):
    """a flat piece cut to an outline given in phone pixels"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(P(x, y, z / 1000)) for x, y in pts])
    e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, thick / 1000), verts=[v for v in e["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("Sheet"); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new("Sheet", me); LINK(o)
    return o


def turned(pts, cx, cy, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def rounded(w, h, r):
    out_ = []
    for qx, qy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out_ += [(qx + r * math.cos(math.radians(a0 + a)), qy + r * math.sin(math.radians(a0 + a))) for a in np.linspace(0, 90, 10)]
    return out_


if part == "cinema":
    velvet = scanned("Velvet", "velour_velvet", 0.25, tint=(0.40, 0.006, 0.030), sat=0.3, rough=(0.6, 0.85), bump=0.3)
    velvet.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.7
    xs = np.arange(-20, 412, 1.5); fold = lambda x, y: 13 * abs(math.sin(x / 26 + 0.25 * math.sin(y / 260 + x / 60))) ** 0.7 + 4 * math.sin(x / 11 + 1)
    c = mesh("Curtain", [[P(x, y, (fold(x, y) - 22) / 1000) for x in xs] for y in np.arange(-20, 870, 12)], velvet, closed=False)
    # the marquee: a lit letter board with a border of bulbs. It is the top row, and its letters change with the page
    box(10, 380, -20, 150, 0, 34, dark, 3); box(24, 366, 14, 130, 30, 35, glow, 1)
    for y in (14, 72, 130):
        box(22, 368, y - 1.6, y + 1.6, 34, 38, brass_, 0.6)
    for x0, x1, y0, y1 in ((8, 382, 146, 154), (6, 14, -20, 154), (376, 384, -20, 154)):
        box(x0, x1, y0, y1, 0, 40, brass_, 2)
    bulbs = [(x, 139) for x in np.linspace(24, 366, 20)] + [(x, 6) for x in np.linspace(24, 366, 20)]
    for x, y in bulbs:
        lathe(x, y, [(q * 4.6, 4.6 * (1 - q * q) ** 0.5 + 34) for q in np.linspace(0, 1, 12)], flame)
    d = area("Marquee", (0, 0.27, 0.16), (0, 0.05, 0), (0.34, 0.05), 0.7, (1.0, 0.80, 0.62)); d.visible_camera = False
    words("NOW SHOWING", 195, 44, 38, dark, FONTS + "bodoni-moda-normal.ttf", z=36, deep=0.8); words("YOUR REPLY", 195, 102, 44, dark, FONTS + "bodoni-moda-normal.ttf", z=36, deep=0.8)
    # the brass slot, and the strip of tickets coming out of it
    sheet(turned(rounded(286, 62, 12), 195, 262, 0), 16, 6, brass_); box(74, 316, 256, 268, 20, 22.6, dark, 1)
    for x in (66, 324):
        lathe(x, 262, [(0, 24.5), (3.5, 24), (5, 22)], gold)
    n = 7
    for t in range(2):
        y0, y1 = 262 + 176 * t, 262 + 176 * (t + 1); hole = 7
        e = [(90, y0)] + [(300, y0)]
        side = [(300 - (3.2 if k % 2 else 0), y0 + 4 + (y1 - y0 - 8) * k / 40) for k in range(41)]
        tk = sheet(e + side + [(300, y1), (90, y1)] + [(600 - 210 - x, y) for x, y in side[::-1]], 0, 0.6, paper)
        for v in tk.data.vertices:                                      # it hangs out of the slot and lifts a little at the free end
            y = 422 - v.co.y * 1000; v.co.z += (24 + 9 * math.sin(max(0, (y - 262)) / 352 * math.pi) + 10 * max(0, (y - 520) / 94) ** 2) / 1000
        for x in np.arange(96, 298, 8):                                 # the perforation
            if t == 0:
                lathe(x, y1, [(0, 34.5), (1.3, 34.5)], dark)
elif part == "cards":
    felt = scanned("Felt", "velour_velvet", 0.10, tint=(0.030, 0.23, 0.115), sat=0.4, val=1.1, rough=(0.85, 0.98), bump=0.5); ground(felt, 4)
    hide = scanned("Rail", "Leather037", 0.22, tint=(0.30, 0.17, 0.12), rough=(0.35, 0.55), bump=0.6, depth=0.002)
    walnut = scanned("Wood", "black_walnut_veneer_01", 0.3, tint=(0.7, 0.5, 0.36), rough=(0.2, 0.35), bump=0.2)
    # the table's own rail is the top row: padded leather, a walnut race with a brass line
    C = (195, 760); arc = lambda R, a: (C[0] + R * math.sin(a), C[1] - R * math.cos(a)); A = np.linspace(-0.42, 0.42, 60)
    def rail(r0, r1, h, mat, z=0):
        mesh("Rail", [[P(*arc(r0 + (r1 - r0) * t, a), (z + h * math.sin(math.pi * min(1, max(0, t))) ** 0.55) / 1000) for t in np.linspace(0, 1, 26)] for a in A], mat, closed=False)
    rail(712, 860, 46, hide); rail(684, 713, 13, walnut); rail(681, 685, 15, gold)
    line = principled("Paint", (0.78, 0.60, 0.30), 0.6)[0]; cream = principled("Cream", (0.88, 0.82, 0.70), 0.35)[0]; crimson = principled("Crimson", (0.40, 0.012, 0.022), 0.32)[0]
    tube([(*arc(300 + 22, a), 0.1) for a in np.linspace(-0.62, 0.62, 30)], 1.1, line)      # the line on the felt to push the chips across
    for r in (92, 86):
        tube([(195 + 1.32 * r * math.cos(a), 300 + r * math.sin(a), 0.1) for a in np.linspace(0, 2 * math.pi + 0.05, 70)], 0.9, line)

    def chip(x, y, k, turn=0.0, r=31):
        z = 5.2 * k; n_ = 144; prof = [(0, 4), (r * .60, 4), (r * .62, 4.6), (r * .70, 4.6), (r * .72, 4.2), (r * .96, 4.2), (r, 3.5), (r, .6), (r * .97, 0)]
        bm = bmesh.new(); vs = [[bm.verts.new((q * math.sin(a) / 1000, q * math.cos(a) / 1000, h / 1000)) for q, h in prof] for a in np.linspace(0, 2 * math.pi, n_, endpoint=False)]
        for i in range(n_):
            for j in range(len(prof) - 1):
                f = bm.faces.new((vs[i][j], vs[i][j + 1], vs[(i + 1) % n_][j + 1], vs[(i + 1) % n_][j])); f.material_index = 2 if j in (1, 2, 3) else 1 if (j >= 4 and (i % 24) < 9) or j == 0 else 0
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("Chip"); bm.to_mesh(me); bm.free()
        for m in (crimson, cream, gold):
            me.materials.append(m)
        o = bpy.data.objects.new("Chip", me); LINK(o); o.location = P(x, y, z / 1000); o.rotation_euler.z = turn
        words("1", x, y + 1, 24, crimson, FONTS + "bodoni-moda-normal.ttf", z=z + 4.1, deep=0.15).rotation_euler.z = turn * 0.6
    chip(172, 306, 0, 0.3); chip(222, 288, 0, -0.5)
    for i, (x, y) in enumerate(((46, 566), (52, 624), (338, 580), (346, 636))):
        chip(x, y, 0, i * 1.1)
    card_ = principled("Card", (0.93, 0.90, 0.84), 0.32)[0]; back = principled("Back", (0.36, 0.014, 0.024), 0.3)[0]
    sheet(turned(rounded(196, 274, 12), 206, 618, 0.075), 1.2, 0.7, back); sheet(turned(rounded(196, 274, 12), 193, 612, -0.035), 2.2, 0.8, card_)
else:
    # a chart cut from paper: each depth of the lake is a sheet lower than the last
    X, Y = np.meshgrid(np.arange(-6, 397, 0.75), np.arange(-6, 851, 0.75)); n1 = np.random.default_rng(12)
    big = smooth_noise(X.shape, 120, 12) * 0.22 + smooth_noise(X.shape, 38, 5) * 0.10
    shore = np.minimum(np.hypot((X - 60) / 1.0, (Y - 250) / 1.0) / 190, 9)
    path = 195 + 92 * np.sin((Y - 60) / 235); land = np.abs(X - path) / 150 + big + 0.16 * smoothstep(330, 110, Y) + 0.22 * smoothstep(690, 860, Y)
    lev = np.clip(np.floor((land - 0.34) / 0.135), 0, 5).astype(int); Z = lev * 3.4 / 1000
    col = np.array([(0.030, 0.115, 0.190), (0.075, 0.235, 0.315), (0.185, 0.400, 0.450), (0.400, 0.600, 0.590), (0.800, 0.740, 0.590), (0.880, 0.830, 0.700)])[lev]
    h, w = X.shape; me = bpy.data.meshes.new("Chart"); idx = np.arange(h * w).reshape(h, w)
    vv = np.stack([(X - 195) / 1000, (422 - Y) / 1000, Z], -1).reshape(-1, 3); ff = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    me.from_pydata(vv.tolist(), [], ff.tolist()); at = me.color_attributes.new("Depth", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.concatenate([col.reshape(-1, 3), np.ones((h * w, 1))], 1).ravel())
    m, mn, ml, mb = principled("Sheets", (1, 1, 1), 0.8); an = mn.new("ShaderNodeVertexColor"); an.layer_name = "Depth"; ml.new(an.outputs[0], mb.inputs["Base Color"])
    nz = mn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; ml.new(coords(mn, ml, 1.0), nz.inputs["Vector"]); bump_from(mn, ml, mb, nz.outputs["Fac"], 0.25, 0.0004)
    me.materials.append(m); LINK(bpy.data.objects.new("Chart", me))
    pth = lambda y: 195 + 92 * math.sin((y - 60) / 235)
    red = principled("Route", (0.62, 0.03, 0.05), 0.4)[0]
    for y in np.arange(236, 660, 17):                                   # the route, a red dashed line
        if not 392 < y < 500:
            tube([(pth(y), y, 1.5), (pth(y + 9), y + 9, 1.5)], 1.5, red)
    white = principled("Sail", (0.93, 0.90, 0.84), 0.7)[0]; wood = scanned("Hull", "walnut_veneer_02", 0.12, tint=(0.95, 0.62, 0.42), rough=(0.25, 0.4), bump=0.1)

    def boat(cx, cy, a, L=112, B=34):
        """seen from above and a little to the side: hull, deck, two sails"""
        half = lambda t: B / 2 * (math.sin(math.pi * min(1, t * 0.62 + 0.38 * t ** 3 + 0.04)) ** 0.75 if t < 1 else 0)
        T = np.linspace(0, 1, 40); o_ = [(half(t), -L / 2 + L * t) for t in 1 - T] + [(-half(t), -L / 2 + L * t) for t in T]
        sheet(turned(o_, cx, cy, a), 1, 11, wood); inn = [(x * 0.80, y * 0.90 + 1) for x, y in o_]
        sheet(turned(inn, cx, cy, a), 12, 0.6, principled("Deck", (0.52, 0.32, 0.17), 0.5)[0])
        tube([(*q, 13) for q in turned([(0, L * .42), (0, -L * .40)], cx, cy, a)], 1.3, gold); lathe(*turned([(0, -4)], cx, cy, a)[0], [(0, 60), (2.4, 58), (2.6, 12)], gold)
        for (ax, ay), (bx, by), (kx, ky) in (((1, -6), (3, 46), (32, 30)), ((1, -10), (2, -52), (25, -26))):      # each sail a curved triangle that catches the wind
            rows = []
            for u in np.linspace(0, 1, 22):
                row = []
                for v in np.linspace(0, 1, 22):
                    px = (1 - v) * (ax + (bx - ax) * u) + v * kx; py = (1 - v) * (ay + (by - ay) * u) + v * ky
                    row.append(P(*turned([(px, py)], cx, cy, a)[0], (20 + 16 * math.sin(math.pi * u) * (1 - v) + 10 * v * (1 - v)) / 1000))
                rows.append(row)
            mesh("Sail", rows, white, closed=False)
    boat(pth(446), 446, 0.42)
    lathe(pth(214), 214, [(q * 11, 11 * (1 - q * q) ** 0.5 + 22) for q in np.linspace(0, 1, 24)], principled("PinRed", (0.55, 0.012, 0.03), 0.12)[0]); lathe(pth(214), 214, [(16, 14), (17.5, 17), (20.5, 17), (22, 14)], gold)
    # the ship's nameplate, and the anchor for those who stay
    sheet(turned(rounded(250, 74, 9), 195, 716, 0), 16, 4, brass_); sheet(turned(rounded(238, 62, 6), 195, 716, 0), 20, 0.5, principled("Plate", (0.012, 0.030, 0.050), 0.45)[0])
    for x in (80, 310):
        lathe(x, 716, [(0, 22.5), (2.6, 22), (3.6, 20.5)], gold)
    ax, ay = 62, 795
    tube([(ax, ay - 17, 21), (ax, ay + 18, 21)], 2.3, gold); tube([(ax - 9, ay - 9, 21), (ax + 9, ay - 9, 21)], 1.8, gold); tube([(ax - 17, ay + 6, 21), (ax - 12, ay + 17, 21), (ax, ay + 21, 21), (ax + 12, ay + 17, 21), (ax + 17, ay + 6, 21)], 2.1, gold)
    lathe(ax, ay - 22, [(3.4, 19), (3.8, 21), (5.4, 21), (5.8, 19)], gold)
    # a compass in the corner, instead of a bar
    lathe(338, 56, [(0, 26), (27, 26), (28, 30), (33, 31), (35, 28), (35, 14)], gold); lathe(338, 56, [(0, 26.4), (26.5, 26.4)], white)
    sheet(turned([(0, -23), (5, 0), (-5, 0)], 338, 56, 0.5), 27, 1.2, red); sheet(turned([(0, 23), (5, 0), (-5, 0)], 338, 56, 0.5), 27, 1.2, dark); lathe(338, 56, [(0, 30), (2.6, 29), (3, 27)], gold)
area("Key", (-0.9, 1.0, 0.9), (0, 0, 0), (0.35, 0.35), {"cinema": 5.5, "cards": 9, "chart": 12}[part], (1.0, 0.90, 0.76))
render_still(os.path.join(out, "idea-%s.png" % part))
