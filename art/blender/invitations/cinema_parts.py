"""The Picture House's objects, each lit the same way and seen straight on (1 px of a phone is 1 mm):
  bulbs   the marquee's lower edge, repeats every 24 px     slot   the brass plate the tickets come out of
  ticket  one ticket, cut and perforated, repeats downwards  case   a brass poster case, for a nine-slice frame
  film    a strip of 35 mm film's edge, repeats downwards    board  the lobby board's grooved felt, repeats
  drape   the velvet behind the reply                        bulbsoff  the same bulbs, dark
Run:  blender -b --python-use-system-env -P art/blender/invitations/cinema_parts.py -- <part> <out>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
from common import *  # noqa: E402,F403

part, out = args()
SIZE = {"bulbs": (96, 30), "bulbsoff": (96, 30), "slot": (320, 90), "ticket": (260, 190), "case": (360, 360), "film": (46, 114), "board": (120, 120), "drape": (390, 844)}
W, H = SIZE[part]; K = {"case": 3, "drape": 2.8, "ticket": 4}.get(part, 6)
sc = reset(int(W * K), int(H * K), 200); LINK = sc.collection.objects.link
P = lambda x, y, z=0.0: ((x - W / 2) / 1000, (H / 2 - y) / 1000, z / 1000)
cam = camera((0, 0, 3), (0, 0, 0), lens=50); cam.data.type = "ORTHO"; cam.data.ortho_scale = max(W, H) / 1000
sc.world.use_nodes = True; nt = sc.world.node_tree; nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(LIBRARY, "hdris", "studio_small_09_2k.hdr"))
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(38), math.radians(24), math.radians(30)); bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = {"case": .5, "slot": .5, "drape": .10}.get(part, .42)
nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], nt.nodes.new("ShaderNodeOutputWorld").inputs[0])
brass_ = principled("Brass", (0.80, 0.53, 0.22), 0.26, 1.0)[0]; plate = principled("Plate", (0.80, 0.53, 0.22), 0.42, 1.0)[0]; dark = principled("Dark", (0.010, 0.007, 0.006), 0.5)[0]


def grid(P_, mat, smooth=True, closed=False):
    h, w = P_.shape[:2]; idx = np.arange(h * w).reshape(h, w)
    if closed: idx = np.vstack([idx, idx[:1]])
    f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("G"); me.from_pydata(P_.reshape(-1, 3).tolist(), [], f.tolist()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    o = bpy.data.objects.new("G", me); LINK(o); return o


def lathe(x, y, prof, mat, z=0):
    A = np.linspace(0, 2 * math.pi, 96, endpoint=False); c = P(x, y)
    return grid(np.array([[(c[0] + r * math.cos(a) / 1000, c[1] + r * math.sin(a) / 1000, (z + h) / 1000) for r, h in prof] for a in A]), mat, closed=True)


def moulding(x0, y0, x1, y1, prof, mat, r=0):
    """a frame around a rectangle; prof runs outwards: (distance, height)"""
    ring = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for a in (np.linspace(0, 90, 10) if r else (45,)): ring.append((cx, cy, math.radians(a0 + a)))
    s = 1 if r else math.sqrt(2)
    grid(np.array([[P(cx + (r + d * s) * math.cos(a), cy + (r + d * s) * math.sin(a), h) for d, h in prof] for cx, cy, a in ring]), mat, bool(r), True)


def slab(x0, y0, x1, y1, z, mat):
    grid(np.array([[P(x0, y0, z), P(x1, y0, z)], [P(x0, y1, z), P(x1, y1, z)]]), mat, False)


dome = lambda r, h: [(r * math.sin(t), h * math.cos(t)) for t in np.linspace(0, math.pi / 2, 18)]
if part.startswith("bulbs"):
    lit = bpy.data.materials.new("Lit"); lit.use_nodes = True; lit.node_tree.nodes.clear(); e = lit.node_tree.nodes.new("ShaderNodeEmission"); lw = lit.node_tree.nodes.new("ShaderNodeLayerWeight"); rp = lit.node_tree.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (1, .90, .66, 1); rp.color_ramp.elements[1].color = (1, .50, .16, 1); lit.node_tree.links.new(lw.outputs["Facing"], rp.inputs[0]); lit.node_tree.links.new(rp.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.25
    lit.node_tree.links.new(e.outputs[0], lit.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0]); off = principled("Off", (.62, .50, .36), 0.12)[0]
    Y = [(0, 6), (3, 9), (5, 9), (6, 4), (24, 4), (25, 9), (27, 9), (30, 0)]
    grid(np.array([[P(x, y, h) for y, h in Y] for x in (-40, W + 40)], float), brass_, False)
    for x in range(-12, W + 40, 24):
        lathe(x, 15, [(9, 4), (9.6, 6.4), (8.2, 6.6), (7, 4.4)], brass_); lathe(x, 15, dome(6.2, 9), lit if part == "bulbs" else off, 5)
elif part == "slot":
    sc.render.film_transparent = True
    moulding(24, 24, W - 24, H - 24, [(6, 7.5), (8, 8.8), (9.5, 7.6), (12, 7.6), (14, 9.4), (17, 8), (18, 0)], brass_, 8); slab(16, 16, W - 16, H - 16, 7.6, plate)
    moulding(44, 40, W - 44, 52, [(0, 7.7), (0.5, 12), (3, 13), (6, 11), (6.6, 7.5)], brass_, 4); slab(41, 37, W - 41, 55, 9.4, dark)
    for x, y in ((18, 18), (W - 18, 18), (18, H - 18), (W - 18, H - 18)): lathe(x, y, dome(4.4, 3.4), brass_, 8.6)
elif part == "case":
    sc.render.film_transparent = True
    moulding(46, 46, W - 46, H - 46, [(0, 3), (0, 14), (3, 16), (7, 12), (9, 12), (12, 20), (18, 25), (25, 25), (31, 20), (33, 13), (36, 13), (38, 16), (42, 12), (43, 0)], brass_)
    for i in range(12):
        t = 46 + (W - 92) * (i + .5) / 12
        for x, y in ((t, 24.5), (t, H - 24.5), (24.5, t), (W - 24.5, t)): lathe(x, y, dome(3.4, 3.4), brass_, 24.4)
    for x, y in ((24.5, 24.5), (W - 24.5, 24.5), (24.5, H - 24.5), (W - 24.5, H - 24.5)):
        lathe(x, y, [(0, 33), (4, 32), (6, 29), (9, 28.6), (13, 30), (16, 27), (17, 24)], brass_)
elif part == "ticket":
    sc.render.film_transparent = True
    paper = scanned("Paper", "Paper001", 0.2, tint=(0.98, 0.86, 0.66), rough=(0.7, 0.9), bump=0.35, depth=0.0006)
    y = np.linspace(0, H, 381); saw = 3.6 * np.abs((y / 9.5) % 1 * 2 - 1); T = np.linspace(0, 1, 60); wave = lambda q: 2.2 * np.sin(2 * math.pi * q / H)
    Z = np.array([[P(6 + saw[i] + t * (W - 12 - 2 * saw[i]), y[i], 2 + wave(y[i]) + 3.5 * (1 - (2 * t - 1) ** 2)) for t in T] for i in range(len(y))]); grid(Z, paper)
    for x in np.arange(16, W - 12, 7):
        for yy in (0, H): lathe(x, yy, [(0, .5), (1.25, .5)], dark, 6)
elif part == "film":
    sc.render.film_transparent = True
    base, bn, bl, bb = principled("Film", (0.055, 0.020, 0.008), 0.16); bb.inputs["Coat Weight"].default_value = 0.6
    pitch = 19; bm = bmesh.new(); xs = [0, 9, 9, 27, 27, W]
    def quad(a, b, c, d):
        bm.faces.new([bm.verts.new(P(*p, 1.2)) for p in ((a, b), (c, b), (c, d), (a, d))])
    for i in range(-1, H // pitch + 2):
        t = i * pitch; quad(0, t, 9, t + pitch); quad(27, t, W + 2, t + pitch); quad(9, t, 27, t + 3.5); quad(9, t + 15.5, 27, t + pitch)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("F"); bm.to_mesh(me); me.materials.append(base); LINK(bpy.data.objects.new("F", me))
elif part == "board":
    felt = scanned("Felt", "velour_velvet", 0.06, tint=(0.020, 0.016, 0.015), sat=0.2, rough=(0.85, 0.98), bump=0.4)
    v = np.linspace(-10, H + 10, 1100); h = 2.4 * np.abs(np.sin(math.pi * v / 7.5)) ** .45
    grid(np.array([[P(x, v[i], h[i]) for x in (-20, W + 20)] for i in range(len(v))]), felt)
else:
    vel, *_a, vb = principled("Velvet", (0.23, 0.004, 0.018), 0.75); vb.inputs["Sheen Weight"].default_value = 0.9; vb.inputs["Sheen Roughness"].default_value = .35; vb.inputs["Sheen Tint"].default_value = (1, .34, .36, 1)
    X, Y = np.meshgrid(np.linspace(-30, W + 30, 1000), np.linspace(-20, H + 20, 160)); ph = X / W * 9 * 2 * math.pi
    ph = ph + .5 * np.sin(X / W * 2 * math.pi) + .18 * np.sin(Y / 190 + X / W * 4 * math.pi); Z = 26 * (0.5 + .5 * np.cos(ph)) + 2 * np.sin(2.3 * ph + Y / 150)
    grid(np.stack([(X - W / 2) / 1000, (H / 2 - Y) / 1000, Z / 1000], -1), vel)
if part == "drape":
    area("Key", (-0.55, .75, .55), (0, .05, 0), (.5, .3), 7, (1, .72, .52)); area("Foot", (0, -.62, .22), (0, 0, 0), (.6, .06), 2.6, (1, .58, .30))
else:
    area("Key", (-0.9, 1.0, 0.9), (0, 0, 0), (0.35, 0.35), 9, (1.0, 0.90, 0.76))
render_still(os.path.join(out, "part-%s.png" % part))
