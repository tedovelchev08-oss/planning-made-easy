"""ART DECO: two lift doors, a brass sunburst on black lacquer, slide apart onto a stepped hall
lit from behind each arch. Everything is modelled here; the marble floor is a CC0 scan.

Run:  blender -b --python-use-system-env -P art/blender/invitations/deco_doors.py -- <tall|wide> <out> [test]
`tall` is for phones (720 x 1280), `wide` for laptops (1280 x 720). 84 frames at 24 a second."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
from common import *  # noqa: E402,F403

shape, out = args()
quick = sys.argv[-1] == "test"
W, H = (720, 1280) if shape == "tall" else (1280, 720)
sc = reset(W, H, 64)
world((0.010, 0.008, 0.007), 0.3)
sc.cycles.max_bounces = 10; sc.cycles.glossy_bounces = 8; sc.cycles.sample_clamp_indirect = 6
F_OPEN, F_END = 50, 84
LINK = sc.collection.objects.link
DW, DH = (2.5, 4.45) if shape == "tall" else (4.9, 2.78)       # the pair of doors fills the frame
CZ = DH / 2

brass_hi = principled("BrassPolished", (0.86, 0.60, 0.28), 0.20, 1.0)[0]
brass_lo = principled("BrassSatin", (0.70, 0.46, 0.20), 0.36, 1.0)[0]
black = principled("Lacquer", (0.010, 0.009, 0.009), 0.16)[0]
black.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
ivory = scanned("Ivory", "Plaster001", 2.2, tint=(0.92, 0.84, 0.72), rough=(0.45, 0.65), bump=0.12, depth=0.001)
floor = scanned("Floor", "Marble016", 1.6, tint=(0.80, 0.74, 0.66), rough=(0.05, 0.14), bump=0.0)


def box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 3
    return o


def rays(name, side, w, h, cz, n, r0, ridge, mats, y=0.0):
    """half a sunburst on a panel w wide and h tall: folded rays from a point on the shared edge.
    Each ray is a ridge, two flat facets meeting in the middle, so neighbours never catch the light alike."""
    def edge(a):                                                  # where a ray at angle a (0 up, pi down) leaves the panel
        dx, dz = math.sin(a), math.cos(a)
        t = [w / dx if dx > 1e-6 else 1e9, (h - cz) / dz if dz > 1e-6 else 1e9, -cz / dz if dz < -1e-6 else 1e9]
        return min(t)
    corners = [math.atan2(w, h - cz), math.pi - math.atan2(w, cz)]
    bm = bmesh.new()
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; am = (a0 + a1) / 2
        def v(a, r):
            k = 1 - abs(a - am) / (am - a0)
            return bm.verts.new((side * r * math.sin(a), y - ridge * k * min(1, 0.25 + r / 1.6), cz + r * math.cos(a)))
        for lo, hi in ((a0, am), (am, a1)):
            cut = [lo] + [c for c in corners if lo + 1e-5 < c < hi - 1e-5] + [hi]
            for p, q in zip(cut, cut[1:]):
                f = bm.faces.new([v(p, r0), v(p, edge(p)), v(q, edge(q)), v(q, r0)]); f.material_index = i % len(mats)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me); LINK(o)
    return o


def half_ring(name, side, r0, r1, y0, y1, cz, mat, bevel=0.006):
    bm = bmesh.new(); k = 72; rows = []
    for i in range(k + 1):
        a = math.pi * i / k; s, c = side * math.sin(a), math.cos(a)
        rows.append([bm.verts.new((r * s, y, cz + r * c)) for r, y in ((r0, y1), (r0, y0 + bevel), (r0 + bevel, y0), (r1 - bevel, y0), (r1, y0 + bevel), (r1, y1))])
    for a, b in zip(rows, rows[1:]):
        for j in range(5):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); LINK(o)
    return o


# ---- the doors
R = 0.36 if shape == "tall" else 0.40                             # the medallion, left plain for their initials
leaves = []
for s in (-1, 1):
    e = bpy.data.objects.new("Leaf", None); LINK(e)
    x0, x1 = sorted((0, s * DW / 2))
    parts = [box("Back", x0, x1, 0.0, 0.05, 0, DH, black),
             rays("Rays", s, DW / 2, DH, CZ, 18, R, 0.060, (brass_hi, black, brass_lo, black), -0.002),
             half_ring("Rim", s, R - 0.012, R + 0.045, -0.085, 0, CZ, brass_hi),
             half_ring("Rim2", s, R + 0.075, R + 0.095, -0.062, 0, CZ, brass_hi, 0.004),
             half_ring("Face", s, 0.0, R, -0.045, 0, CZ, black, 0.0005),
             box("Edge", *sorted((0.0, s * 0.012)), -0.030, 0.05, 0, DH, brass_hi, 0.003)]
    parts.append(half_ring("Band", s, 1.00, 1.035, -0.075, 0, CZ, brass_hi, 0.005))
    parts.append(half_ring("Band2", s, 1.075, 1.09, -0.070, 0, CZ, brass_lo, 0.004))
    for p in parts:
        p.parent = e
    leaves.append((s, e))


# ---- the hall: arches with stepped shoulders, each a little smaller, each lit from behind the one before
def arch(name, w, h, y, d, step, mat, big=6.0):
    """a wall with an opening 2w wide and h high whose top corners come in by two steps"""
    box(name, -big, -w, y, y + d, 0, h + big, mat); box(name, w, big, y, y + d, 0, h + big, mat)
    box(name, -w, w, y, y + d, h, h + big, mat)
    for s in (-1, 1):
        for k, (a, b) in enumerate(((1.0, 2.0), (2.0, 1.0))):
            box(name, *sorted((s * w, s * (w - a * step))), y, y + d, h - b * step, h, mat)


def liner(w, h, y, step, t=0.022, d=0.05):
    """the brass edge that follows the opening, steps and all"""
    p = [(w, 0), (w, h - 2 * step), (w - step, h - 2 * step), (w - step, h - step), (w - 2 * step, h - step), (w - 2 * step, h), (0, h)]
    for s in (-1, 1):
        for (xa, za), (xb, zb) in zip(p, p[1:]):
            xs, zs = sorted((s * xa, s * xb)), sorted((za, zb))
            if xs[0] == xs[1]:
                x = sorted((xs[0], xs[0] - s * t)); box("Trim", *x, y - d, y + 0.02, zs[0] - (t if zs[0] > 0 else 0), zs[1], brass_hi, 0.004)
            else:
                box("Trim", xs[0], xs[1], y - d, y + 0.02, zs[0] - t, zs[0], brass_hi, 0.004)


def glow(loc, size, energy, to):
    a = area("Glow", loc, to, size, energy, (1.0, 0.72, 0.42)); a.visible_camera = False; a.visible_glossy = False
    return a


ground(floor, 60)
N = 6; Y0, GAP = 0.35, 0.62
hw, hh = DW / 2 - 0.05, DH - 0.06
kx, kz = (0.105, 0.40) if shape == "tall" else (0.235, 0.105)
STEP = 0.115 if shape == "tall" else 0.105
for i in range(N):
    y, w, h = Y0 + GAP * i, hw - kx * i, hh - kz * i
    arch("Arch%d" % i, w, h, y, 0.10, STEP, ivory); liner(w, h, y, STEP)
    e = 9.5 * (0.92 ** i)
    for s in (-1, 1):
        glow((s * (w + 0.10), y + 0.16, h * 0.45), (0.06, h * 0.9), e, (s * (w - kx), y + GAP, h * 0.45))
    glow((0, y + 0.16, h + 0.10), (w * 1.4, 0.06), e * 0.8, (0, y + GAP, h - kz))
YE = Y0 + GAP * N
ew, eh = hw - kx * (N - 1), hh - kz * (N - 1)
for s in (-1, 1):                                                 # the end wall: the same sunburst, all in black, for the names to lie on
    rays("EndRays", s, ew + 0.3, eh + 0.3, 0.0, 26, 0.02, 0.035, (ivory,), YE)
    half_ring("FanRim", s, 0.300, 0.335, YE - 0.10, YE, 0.0, brass_hi)
    half_ring("FanRim2", s, 0.360, 0.372, YE - 0.07, YE, 0.0, brass_hi, 0.003)
    half_ring("FanFace", s, 0.0, 0.31, YE - 0.05, YE, 0.0, black, 0.0005)
    for i in range(1, 13):                                        # a small sun coming up: brass blades, long and short by turns
        a = math.pi / 2 * (i - 0.5) / 12; L = 0.62 if i % 2 else 0.50
        b = box("Blade", -0.008, 0.008, -0.03, 0, 0.385, L, brass_hi, 0.003); b.rotation_euler.y = s * a
        b.location = (0, YE - 0.02, 0)
        g = box("Inner", -0.004, 0.004, -0.01, 0, 0.05, 0.285, brass_lo, 0.001); g.rotation_euler.y = s * a
        g.location = (0, YE - 0.052, 0)

# ---- the room we stand in: strips of light for the brass to catch
area("Key", (-2.6, -4.6, 5.2), (0, 0, CZ), (0.7, 3.4), 150, (1.0, 0.86, 0.68))
area("Rim", (3.4, -3.0, 2.2), (0, 0, CZ), (0.5, 3.8), 70, (1.0, 0.80, 0.58))
area("Low", (0.4, -5.6, 0.5), (0, 0, CZ), (3.0, 0.5), 34, (1.0, 0.76, 0.52))

lens = 40
def dist(w, h):
    return max(1e-3, min(w / (36 * min(1, W / H) / lens), h / (36 * min(1, H / W) / lens)))
D0 = dist(DW, DH) * 0.985
D1 = 2 * ew / (0.80 if shape == "tall" else 0.54) / (36 * min(1, W / H) / lens)      # how close we end: the last arch frames the names
cam = camera((0, -D0, CZ), (0, 0, CZ), lens=lens)
for f in range(1, F_END + 1):
    op = ease_io((f - 5) / (F_OPEN - 5))
    for s, e in leaves:
        e.location.x = s * (DW / 2 + 0.05) * op; e.keyframe_insert("location", frame=f)
    w = ease_io((f - 10) / (F_END - 10))
    cam.location = (0, -D0 + (D0 + YE - D1) * w, CZ + (eh * 0.5 - CZ) * w); aim(cam, mathutils.Vector((0, YE, CZ + (eh * 0.5 - CZ) * w)))
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
sc.view_settings.exposure = 0.3

if quick:
    sc.render.resolution_x, sc.render.resolution_y = W * 5 // 8, H * 5 // 8; sc.cycles.samples = 48
    for f in (1, 28, F_END):
        sc.frame_set(f); render_still(os.path.join(out, "deco-%s-%02d.png" % (shape, f)))
else:
    render_clip(out, "deco-" + shape, 1, F_END, W, H, 64)
