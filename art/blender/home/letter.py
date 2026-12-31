"""The emails' envelope, seen from above in daylight, its mouth at the bottom: the letter slides out of it
and the email's own words go on below. On nothing (shadow only), so it lies on any page colour.
args: <out dir> <width> <samples>"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "concepts"))
from common import *

out, W, SPP = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1])
EW, EH, CW, NOTCH, FLAP = 0.200, 0.092, 0.170, 0.034, 0.082     # metres: the envelope, the letter's width, the flap
SEEN_W, SEEN_H = 0.232, 0.126                                    # what the picture shows
sc = reset(W, round(W * SEEN_H / SEEN_W), SPP)
sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.view_settings.exposure = -0.62
world((0.90, 0.93, 1.0), 0.42)
sun("Sun", 128, 36, 3.0, 1.6, (1, 0.90, 0.76))

g = ground(principled("Table", (0.9, 0.86, 0.8), 0.9)[0], 3)
g.is_shadow_catcher = True
ht, tone, _ = paper_maps(2000, 1000, seed=4)
zero = np.zeros_like(ht)
paper = card_material("Envelope", image_from("EnvMaps", [ht, tone, zero, zero]), cream=(0.80, 0.735, 0.63), paper_amt=0.5)
letter = principled("Letter", (0.93, 0.90, 0.84), 0.75)[0]
lin = scanned("Liner", "crepe_satin", 0.08, tint=(0.30, 0.020, 0.030), sat=0.0, val=0.9, rough=(0.30, 0.5), bump=0.3, depth=0.0002)
hw, top, mouth = EW / 2, EH / 2 + 0.006, -EH / 2 + 0.006


def sheet(name, pts, z, mat, thick=0.0005, faces=None):
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, 0) for x, y in pts], [], faces or [list(range(len(pts)))])
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location.z = z; me.materials.append(mat)
    uv = me.uv_layers.new()
    for lp in me.loops:
        x, y, _ = me.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = (x / EW + 0.5, y / (EW / 2) + 0.5)
    s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = -1
    b = o.modifiers.new("b", "BEVEL"); b.width = 0.00015; b.segments = 2
    return o


def rounded(pts, r=0.003, n=8):
    """the same outline with soft corners, as folded paper has"""
    res = []
    for i, p in enumerate(pts):
        p = mathutils.Vector(p); a = mathutils.Vector(pts[i - 1]); c = mathutils.Vector(pts[(i + 1) % len(pts)])
        A, C = p + (a - p).normalized() * r, p + (c - p).normalized() * r
        res += [tuple(A.lerp(p, t).lerp(p.lerp(C, t), t)) for t in (k / n for k in range(n + 1))]
    return res


# the back sheet, its open flap hanging down with the red lining, the letter, and the pocket over it
sheet("Back", rounded([(-hw, mouth), (hw, mouth), (hw, top), (-hw, top)], .002), 0.0006, paper)
sheet("Flap", rounded([(hw, mouth + .001), (-hw, mouth + .001), (-0.012, mouth - FLAP), (0.012, mouth - FLAP)], .002), 0.0006, paper)
sheet("Lining", [(hw * .955, top - .01), (-hw * .955, top - .01), (-hw * .955, mouth), (-0.010, mouth - FLAP * .95), (0.010, mouth - FLAP * .95), (hw * .955, mouth)], 0.0008, lin, .0001)
sheet("LetterSheet", [(-CW / 2, -0.4), (CW / 2, -0.4), (CW / 2, top - .02), (-CW / 2, top - .02)], 0.0019, letter, .0006)
f = sheet("Pocket", [(hw, top), (-hw, top), (-hw, mouth), (0, mouth + NOTCH), (hw, mouth)], 0.0032, paper, .0005, [[0, 1, 3], [1, 2, 3], [0, 3, 4]])
# our two rings in gold foil
foil = gold_foil()
for x, r, t in ((-.0066, .0094, .00062), (.0066, .0094, .00095)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=128, minor_segments=16, location=(x, mouth + NOTCH + .029, .0033))
    o = bpy.context.active_object; o.scale.z = .35; o.data.materials.append(foil)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.0021, location=(-.0066, mouth + NOTCH + .029 + .0115, .0036))
bpy.context.active_object.data.materials.append(principled("Stone", (.97, .98, 1), .04, 1.0)[0])
area("FoilGlow", (.05, .25, .5), (0, 0, 0), size=(.3, .12), energy=2.6, color=(1, .92, .8))

# a branch outside the picture: only its shadow falls in
rng = np.random.default_rng(7); leaf = principled("Leaf", (.1, .2, .05), .8)[0]
toward = sun_dir(128, 36)
for stem in range(3):
    base = mathutils.Vector((-.135 + stem * .012, .075 - stem * .040)); d = mathutils.Vector((1, -.42 + stem * .16)).normalized()
    for k in range(13):
        c = base + d * (.008 + k * .0088); side = 1 if k % 2 else -1; L = .015 * (1 - k / 22) * rng.uniform(.8, 1.15)
        a = math.atan2(d.y, d.x) + side * rng.uniform(.55, .95); e = mathutils.Vector((math.cos(a), math.sin(a))); n = mathutils.Vector((-e.y, e.x))
        pts = [c + e * (L * 2 * t) + n * (L * .42 * math.sin(math.pi * t ** .8)) for t in np.linspace(0, 1, 9)] + [c + e * (L * 2 * t) - n * (L * .42 * math.sin(math.pi * t ** .8)) for t in np.linspace(1, 0, 9)[1:-1]]
        o = sheet(f"Leaf{stem}-{k}", [tuple(p) for p in pts], 0, leaf, .0002); o.location = toward * (.20 + stem * .03); o.visible_camera = False

cam = camera((0, 0, 1), (0, 0, 0)); cam.data.type = "ORTHO"; cam.data.ortho_scale = SEEN_W
cam.location = (0, top + .010 - SEEN_H / 2, 1); cam.rotation_euler = (0, 0, 0); sc.camera = cam
os.makedirs(out, exist_ok=True)
render_still(os.path.join(out, f"letter-{W}.png"))
