"""Orange Grove: the closed book, as a real object.

A tall leather-bound book on a walnut desk, the cover tooled in gold (double rule, corner
fleurons, the design's own 1714 printer's ornament), a rounded spine with raised bands, and the
page edges showing. Lit by one warm low key light that rakes across the tooling, plus a dim
studio HDRI for the reflections in the gold.

The couple's names are NOT in the render (docs/BLENDER.md): the centre of the cover is left
blank and the page sets the names live in gold. `names` mode tools sample names into the
leather instead, only to show how far a made-for-the-couple render could go.

Textures are CC0 from Poly Haven (brown_leather, smoked_walnut_veneer, brown_photostudio_02).
They are downloaded once into art/blender/orange-grove/textures/ (kept out of git).

Run:  blender -b -P art/blender/orange-grove/book.py -- <mode> <out folder> [width height samples]
      mode: still (blank centre) | names (sample names tooled) | test (small, quick)
"""
import os, sys, math, urllib.request
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
from common import use_gpu  # noqa: E402

TEX = os.path.join(HERE, "textures")
PH = "https://dl.polyhaven.org/file/ph-assets/"
FILES = {
    "leather_col": "Textures/jpg/2k/brown_leather/brown_leather_albedo_2k.jpg",
    "leather_nor": "Textures/jpg/2k/brown_leather/brown_leather_nor_gl_2k.jpg",
    "leather_rough": "Textures/jpg/2k/brown_leather/brown_leather_rough_2k.jpg",
    "wood_col": "Textures/jpg/2k/smoked_walnut_veneer/smoked_walnut_veneer_diff_2k.jpg",
    "wood_nor": "Textures/jpg/2k/smoked_walnut_veneer/smoked_walnut_veneer_nor_gl_2k.jpg",
    "wood_rough": "Textures/jpg/2k/smoked_walnut_veneer/smoked_walnut_veneer_rough_2k.jpg",
    "hdri": "HDRIs/hdr/2k/brown_photostudio_02_2k.hdr",
}
OG = os.path.join(REPO, "public", "designs", "orange-grove", "assets")
FONT = os.path.join(REPO, "public", "og", "fonts", "eb-garamond-400-normal.ttf")


def tex(key):
    os.makedirs(TEX, exist_ok=True)
    p = os.path.join(TEX, os.path.basename(FILES[key]))
    if not os.path.exists(p):
        print("downloading", FILES[key], flush=True)
        urllib.request.urlretrieve(PH + FILES[key], p)
    return p


# ------------------------------------------------------------------ arguments
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "test"
OUT = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "out"))
os.makedirs(OUT, exist_ok=True)
W, H, SPP = (540, 960, 48) if MODE == "test" else (1080, 1920, 256)
if len(argv) >= 5:
    W, H, SPP = int(argv[2]), int(argv[3]), int(argv[4])

# the book, in metres: a tall octavo like the guest page's cover (about 0.46 wide to 1 high)
BW, BH, BT = 0.130, 0.282, 0.034     # board width, height, whole thickness
BOARD = 0.0032                        # board thickness
SQ = 0.0028                           # how far the boards stand out past the pages

# ------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
use_gpu()
sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -0.2


def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m, nt, bsdf


def image(path, colour=True):
    img = bpy.data.images.load(path, check_existing=True)
    if not colour:
        img.colorspace_settings.name = "Non-Color"
    return img


def img_node(nt, path, colour=True, vec=None, ext="REPEAT"):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = image(path, colour)
    n.extension = ext
    if vec is not None:
        nt.links.new(vec, n.inputs[0])
    return n


def mapping(nt, scale, coord="UV"):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs[coord], mp.inputs[0])
    return mp.outputs[0]


# ------------------------------------------------------------------ the tooling (a mask image)
TW, TH = 1300, int(1300 * BH / BW)


def tooling(names):
    """white = gold tooled into the leather. Drawn at the cover's own proportions."""
    im = Image.new("L", (TW, TH), 0)
    d = ImageDraw.Draw(im)
    px = TW / BW                                   # pixels per metre
    def rule(inset, w):
        i = int(inset * px)
        d.rectangle([i, i, TW - 1 - i, TH - 1 - i], outline=255, width=max(2, int(w * px)))
    rule(0.0068, 0.0007)                          # outer fillet
    rule(0.0086, 0.00035)                          # inner hairline
    # corner fleurons: a small four-dot rosette, as the guest page draws them
    r = int(0.0011 * px)
    for cx, cy in ((0.016, 0.016), (BW - 0.016, 0.016), (0.016, BH - 0.016), (BW - 0.016, BH - 0.016)):
        x, y = cx * px, cy * px
        for dx, dy in ((0, 0), (1.9, 0), (-1.9, 0), (0, 1.9), (0, -1.9)):
            rr = r if (dx, dy) == (0, 0) else int(r * 0.7)
            d.ellipse([x + dx * r - rr, y + dy * r - rr, x + dx * r + rr, y + dy * r + rr], fill=255)
    # the 1714 printer's ornament (the design's own), above the names
    orn = Image.open(os.path.join(OG, "stars-mask.png")).convert("RGBA").split()[-1]
    ow = int(0.030 * px)
    orn = orn.resize((ow, int(ow * orn.height / orn.width)), Image.LANCZOS)
    im.paste(255, (TW // 2 - ow // 2, int(0.098 * px)), orn)
    # a short rule under the names, and the year, as on the guest page
    y = int(0.178 * px)
    d.line([TW // 2 - int(0.0095 * px), y, TW // 2 + int(0.0095 * px), y], fill=255, width=max(2, int(0.0003 * px)))
    if names:
        def centred(text, size, ypos, track=0.0):
            f = ImageFont.truetype(FONT, int(size * px))
            widths = [d.textlength(c, font=f) for c in text]
            total = sum(widths) + track * px * (len(text) - 1)
            x = TW / 2 - total / 2
            for c, w in zip(text, widths):
                d.text((x, ypos * px), c, font=f, fill=255, anchor="ls")
                x += w + track * px
        centred("THE MARRIAGE OF", 0.0042, 0.117, 0.0012)
        centred("ANA", 0.0158, 0.141, 0.0010)
        centred("&", 0.0110, 0.154)
        centred("BORIS", 0.0158, 0.171, 0.0010)
        centred("MMXXVII", 0.0048, 0.188, 0.0014)
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    p = os.path.join(OUT, "tooling-names.png" if names else "tooling.png")
    im.save(p)
    return p


# ------------------------------------------------------------------ materials
def leather_mat(tool_png):
    m, nt, b = node_mat("Leather")
    uv = mapping(nt, (BW / 0.075, BH / 0.075, 1))               # fine calf grain: one tile per 7.5 cm
    col = img_node(nt, tex("leather_col"), True, uv)
    nor = img_node(nt, tex("leather_nor"), False, uv)
    rough = img_node(nt, tex("leather_rough"), False, uv)
    # tint the scan to Orange Grove's own 1714 calf: a warm, slightly reddish brown
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value = 0.515
    hs.inputs["Saturation"].default_value = 1.15      # warmer: it read mauve-grey on the RTX test
    hs.inputs["Value"].default_value = 0.55
    nt.links.new(col.outputs[0], hs.inputs["Color"])
    # the old book's own mottling, from the design's leather.jpg, laid over as a soft-light layer
    uv2 = mapping(nt, (1, 1, 1))
    old = img_node(nt, os.path.join(OG, "leather.jpg"), True, uv2, "EXTEND")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "SOFT_LIGHT"
    mix.inputs[0].default_value = 0.85
    nt.links.new(hs.outputs[0], mix.inputs[6]); nt.links.new(old.outputs[0], mix.inputs[7])
    # the tooling: gold metal where the mask is white, pressed in
    uvt = nt.nodes.new("ShaderNodeTexCoord")
    tl = nt.nodes.new("ShaderNodeTexImage"); tl.image = image(tool_png, False); tl.extension = "CLIP"
    nt.links.new(uvt.outputs["UV"], tl.inputs[0])
    m_gold = nt.nodes.new("ShaderNodeMath"); m_gold.operation = "GREATER_THAN"; m_gold.inputs[1].default_value = 0.42
    nt.links.new(tl.outputs[0], m_gold.inputs[0])
    gold_col = nt.nodes.new("ShaderNodeMix"); gold_col.data_type = "RGBA"
    nt.links.new(m_gold.outputs[0], gold_col.inputs[0])
    nt.links.new(mix.outputs[2], gold_col.inputs[6])
    gold_col.inputs[7].default_value = (0.95, 0.70, 0.34, 1)
    nt.links.new(gold_col.outputs[2], b.inputs["Base Color"])
    nt.links.new(m_gold.outputs[0], b.inputs["Metallic"])
    # roughness: the leather's own, a little waxed; gold leaf is bright but not a mirror
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs[3].default_value = 0.38; rmap.inputs[4].default_value = 0.72
    nt.links.new(rough.outputs[0], rmap.inputs[0])
    rmix = nt.nodes.new("ShaderNodeMix"); rmix.data_type = "FLOAT"
    nt.links.new(m_gold.outputs[0], rmix.inputs[0]); nt.links.new(rmap.outputs[0], rmix.inputs[2])
    rmix.inputs[3].default_value = 0.22
    nt.links.new(rmix.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.30
    b.inputs["Coat Weight"].default_value = 0.05            # the sheen of old wax on calf
    b.inputs["Coat Roughness"].default_value = 0.35
    # surface: the grain from the scan, plus the tooling pressed 0.25 mm in
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.45
    nt.links.new(nor.outputs[0], nmap.inputs["Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.invert = True
    bump.inputs["Strength"].default_value = 1.0; bump.inputs["Distance"].default_value = 0.0005
    nt.links.new(tl.outputs[0], bump.inputs["Height"]); nt.links.new(nmap.outputs[0], bump.inputs["Normal"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


SPINE_VALUE = 0.46      # darker than the cover's 0.55: the spine faces the key light head-on


def plain_leather_mat():
    """the spine, edges and back: the same calf without tooling"""
    m, nt, b = node_mat("LeatherPlain")
    uv = mapping(nt, (13, 13, 13), "Object")
    col = img_node(nt, tex("leather_col"), True, uv)
    col.projection = "BOX"; col.projection_blend = 0.3
    nor = img_node(nt, tex("leather_nor"), False, uv); nor.projection = "BOX"; nor.projection_blend = 0.3
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value = 0.515; hs.inputs["Saturation"].default_value = 0.72
    hs.inputs["Value"].default_value = SPINE_VALUE
    nt.links.new(col.outputs[0], hs.inputs["Color"])
    # the same old-calf layer as the cover: without it the spine stayed orange beside the red-brown cover
    old = img_node(nt, os.path.join(OG, "leather.jpg"), True, mapping(nt, (7.7, 3.5, 7.7), "Object"))
    old.projection = "BOX"; old.projection_blend = 0.3
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "SOFT_LIGHT"
    mix.inputs[0].default_value = 0.85
    nt.links.new(hs.outputs[0], mix.inputs[6]); nt.links.new(old.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.8
    nt.links.new(nor.outputs[0], nmap.inputs["Color"]); nt.links.new(nmap.outputs[0], b.inputs["Normal"])
    # The camera sees the spine's side at a grazing angle, where a glossy surface mirrors the key
    # and glint: it rendered pale grey-white even with near-black leather. Less shine, no wax coat.
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 0.0
    return m


def pages_mat():
    """the page edges: leaves of old laid paper, faintly gilt-free and warm"""
    m, nt, b = node_mat("Pages")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 2600; wv.inputs["Distortion"].default_value = 6
    wv.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], wv.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.62, 0.53, 0.40, 1)
    ramp.color_ramp.elements[1].color = (0.84, 0.76, 0.62, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.0002
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85
    return m


def wood_mat():
    m, nt, b = node_mat("Walnut")
    uv = mapping(nt, (0.8, 0.8, 0.8), "Object")
    col = img_node(nt, tex("wood_col"), True, uv)
    nor = img_node(nt, tex("wood_nor"), False, uv)
    rough = img_node(nt, tex("wood_rough"), False, uv)
    bc = nt.nodes.new("ShaderNodeHueSaturation")          # a dark, aged walnut
    # very little shine: seen under a low light, a glossy desk goes pale and hides the wood
    bc.inputs["Saturation"].default_value = 1.15; bc.inputs["Value"].default_value = 0.07
    nt.links.new(col.outputs[0], bc.inputs["Color"]); nt.links.new(bc.outputs[0], b.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs[3].default_value = 0.55; rm.inputs[4].default_value = 0.85
    nt.links.new(rough.outputs[0], rm.inputs[0]); nt.links.new(rm.outputs[0], b.inputs["Roughness"])
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.6
    nt.links.new(nor.outputs[0], nmap.inputs["Color"]); nt.links.new(nmap.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.05
    b.inputs["Coat Weight"].default_value = 0.0
    return m


# ------------------------------------------------------------------ geometry
def smooth():
    """smooth curves, sharp corners. Plain shade_smooth() also blended across hard edges, so the flat
    desk, cover and spine were lit as if curved: a pale desk, haze on the cover, patches on the spine"""
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))


def box(name, sx, sy, sz, loc, mat, bevel=0.0, segs=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:  # hardened normals keep the flat faces flat
        mod = o.modifiers.new("Bevel", "BEVEL"); mod.width = bevel; mod.segments = segs
        mod.limit_method = "ANGLE"; mod.harden_normals = True
    o.data.materials.append(mat)
    smooth()
    return o


tool_png = tooling(MODE == "names")
LEATHER, PLAIN, PAGES, WOOD = leather_mat(tool_png), plain_leather_mat(), pages_mat(), wood_mat()

# the desk
desk = box("Desk", 2.4, 1.6, 0.04, (0, 0.15, -0.02), WOOD)

# the book lies on the desk, spine to the left, cover up
z0 = 0.0
# back board
box("BackBoard", BW, BH, BOARD, (0, 0, z0 + BOARD / 2), PLAIN, 0.0012)
# text block, set in from the boards' edges
tb_h = BT - 2 * BOARD
box("Pages", BW - SQ - 0.004, BH - 2 * SQ, tb_h, (SQ / 2 + 0.002, 0, z0 + BOARD + tb_h / 2), PAGES, 0.0006)
# front board: a flat top face with its own UVs (the tooling maps onto it) and bevelled edges
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z0 + BT))
top = bpy.context.object; top.name = "Cover"
top.scale = (BW, BH, 1); bpy.ops.object.transform_apply(scale=True)
top.data.materials.append(LEATHER)
sol = top.modifiers.new("Board", "SOLIDIFY"); sol.thickness = BOARD; sol.offset = -1
bev = top.modifiers.new("Bevel", "BEVEL"); bev.width = 0.0013; bev.segments = 4; bev.limit_method = "ANGLE"; bev.harden_normals = True
sol.material_offset_rim = 1
top.data.materials.append(PLAIN)
smooth()
# the spine: a half-round of leather over the left edge, with five raised bands
R = BT / 2
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=BH, location=(-BW / 2 + 0.0015, 0, z0 + R),
                                    rotation=(math.pi / 2, 0, 0))
sp = bpy.context.object; sp.name = "Spine"
sp.scale = (0.42, 1, 1); bpy.ops.object.transform_apply(scale=True)
sp.data.materials.append(PLAIN); smooth()
for i in range(5):
    y = -BH / 2 + BH * (i + 1) / 6
    # raised bands: a low, broad ridge that bulges only sideways out of the spine. They used to be a
    # ring 0.4 mm bigger all round, so their tops poked up through the cover near its left edge.
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R, depth=0.0055,
                                        location=(-BW / 2 + 0.0015, y, z0 + R), rotation=(math.pi / 2, 0, 0))
    bd = bpy.context.object; bd.scale = (0.42 * (R + 0.0007) / R, (R - 0.0004) / R, 1); bpy.ops.object.transform_apply(scale=True)
    bv = bd.modifiers.new("Bevel", "BEVEL"); bv.width = 0.0009; bv.segments = 5; bv.limit_method = "ANGLE"; bv.harden_normals = True
    bd.data.materials.append(PLAIN); smooth()

# ------------------------------------------------------------------ light
world = bpy.data.worlds.new("World"); sc.world = world; world.use_nodes = True
wn = world.node_tree
env = wn.nodes.new("ShaderNodeTexEnvironment"); env.image = image(tex("hdri"))
bg = wn.nodes["Background"]; bg.inputs["Strength"].default_value = 0.05
wn.links.new(env.outputs[0], bg.inputs[0])

def area(name, loc, target, energy, size, color):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object; l.name = name
    l.data.energy = energy; l.data.size = size; l.data.color = color
    d = (np.array(target) - np.array(loc)); d /= np.linalg.norm(d)
    l.rotation_euler = bpy.data.objects.new("tmp", None).rotation_euler  # placeholder
    import mathutils
    l.rotation_euler = mathutils.Vector(d).to_track_quat("-Z", "Y").to_euler()
    return l

# the key: a low, warm window to the upper left, raking across the tooling
# Levels chosen side by side on the RTX 2070. Narrowing an area light's spread concentrates its
# power, so these are far lower than for open panels: at 8 W the key washed the walnut to tan, and
# at 1 W the glint left a pale haze on the lower cover.
key = area("Key", (-0.60, 0.50, 0.26), (0.0, 0.0, 0.0), 2.2, 0.30, (1.0, 0.84, 0.66))
key.data.spread = math.radians(16)        # a pool of light on the book; the desk falls into shadow
# a faint fill from the right so the shadow side of the cover isn't black
fill = area("Fill", (0.6, -0.3, 0.5), (0, 0, 0), 0.5, 0.4, (0.95, 0.92, 0.90))
fill.data.spread = math.radians(30)
# a small high panel the gold reflects toward the camera
glint = area("Glint", (0.0, -0.32, 0.55), (0, 0.02, 0), 0.3, 0.08, (1.0, 0.93, 0.82))
glint.data.spread = math.radians(24)

# ------------------------------------------------------------------ camera
import mathutils
bpy.ops.object.camera_add(location=(0.010, -0.20, 0.78))
cam = bpy.context.object; sc.camera = cam
cam.data.lens = 70
cam.data.sensor_width = 36
tgt = mathutils.Vector((0.004, 0.006, BT))
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (tgt - cam.location).length
cam.data.dof.aperture_fstop = 5.6

path = os.path.join(OUT, {"still": "book.png", "names": "book-names.png", "test": "book-test.png"}.get(MODE, "book.png"))
sc.render.filepath = path
bpy.ops.render.render(write_still=True)
print("WROTE", path, flush=True)
