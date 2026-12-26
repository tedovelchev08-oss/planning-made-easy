"""Wax seal still: deep red wax with an A & B monogram on cream cotton paper, low side light.

Run: bvenv/bin/python seal.py <out.png> <width> <height> <samples>
Everything is procedural: no downloaded textures.
"""
import math, sys
import numpy as np
import bpy, bmesh
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

OUT, W, H, SPP = sys.argv[-4], int(sys.argv[-3]), int(sys.argv[-2]), int(sys.argv[-1])
import os
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "public", "og", "fonts", "cormorant-garamond-400-italic.ttf")
rng = np.random.default_rng(7)


def smooth_noise(shape, sigma, seed):
    r = np.random.default_rng(seed).standard_normal(shape)
    n = gaussian_filter(r, sigma, mode="wrap")
    return n / (n.std() + 1e-9)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import use_gpu
use_gpu()
sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.view_settings.exposure = 0.45
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

# ---------------------------------------------------------------- wax height field
EXT = 2.15          # the wax grid covers [-EXT, EXT]^2
RES = 900           # raster for the monogram
R0, H0 = 1.70, 0.24  # puddle radius and height
RS = 1.22            # the stamp's radius
RB = 1.07            # bead ring inside the stamp
D = 0.055            # how deep the stamp pressed

# the monogram, rasterised on the same square as the grid
img = Image.new("L", (RES, RES), 0)
dr = ImageDraw.Draw(img)
px = RES / (2 * EXT)  # pixels per unit
f_big = ImageFont.truetype(FONT, int(1.32 * px))
f_amp = ImageFont.truetype(FONT, int(0.66 * px))
cx = cy = RES / 2
def draw_c(text, font, x, y):
    l, t, r, b = dr.textbbox((0, 0), text, font=font)
    dr.text((x - (l + r) / 2, y - (t + b) / 2), text, font=font, fill=255)
draw_c("A", f_big, cx - 0.43 * px, cy - 0.08 * px)
draw_c("B", f_big, cx + 0.45 * px, cy + 0.06 * px)
draw_c("&", f_amp, cx + 0.02 * px, cy + 0.42 * px)
mono = np.asarray(img, dtype=np.float32) / 255.0
mono = np.flipud(mono)                      # image rows run down, the grid's y runs up
mono_soft = gaussian_filter(mono, 1.6)      # wax never takes a razor edge
mono_body = gaussian_filter(mono, 3.5)      # a little shoulder around each stroke

# outline: a circle with slow, irregular lobes, the way poured wax spreads
k = np.arange(2, 11)
amp = 0.075 / k ** 0.85 * rng.uniform(0.5, 1.3, k.size)
ph = rng.uniform(0, 2 * np.pi, k.size)

def wax_height(x, y):
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    R = R0 + (amp[:, None] * np.sin(k[:, None] * th[None, :] + ph[:, None])).sum(0)
    t = r / R
    puddle = H0 * np.clip(1 - t ** 7, 0, 1) ** 0.32
    # slow ripples where the wax cooled, outside the stamp
    u = ((x + EXT) / (2 * EXT) * (RES - 1)).clip(0, RES - 1)
    v = ((y + EXT) / (2 * EXT) * (RES - 1)).clip(0, RES - 1)
    samp = lambda a: map_coordinates(a, [v, u], order=1)
    ripple = samp(RIPPLE) * 0.007 + samp(FINE) * 0.0004
    inside = smoothstep(RS + 0.035, RS - 0.035, r)
    rim = 0.045 * np.exp(-((r - (RS + 0.075)) / 0.07) ** 2) * (1 + 0.35 * samp(RIPPLE))
    bead = 0.016 * np.exp(-((r - RB) / 0.014) ** 2)
    field = (H0 - D) + samp(FINE) * 0.0009            # the stamp's flat face
    letters = 0.040 * samp(mono_soft) + 0.006 * samp(mono_body)
    h = puddle * (1 - inside) + (field + bead + letters) * inside + rim * (t < 1) + ripple * (1 - inside) * (t < 1)
    return np.where(t < 1, h, -0.02), t

RIPPLE = smooth_noise((RES, RES), 26, 11)
FINE = smooth_noise((RES, RES), 1.2, 12)

bpy.ops.mesh.primitive_grid_add(x_subdivisions=700, y_subdivisions=700, size=2 * EXT)
wax = bpy.context.active_object
wax.name = "Wax"
me = wax.data
co = np.empty(len(me.vertices) * 3, dtype=np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
h, t = wax_height(co[:, 0].astype(np.float64), co[:, 1].astype(np.float64))
co[:, 2] = h
me.vertices.foreach_set("co", co.ravel())
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
drop = [bm.verts[i] for i in np.nonzero(t > 1.03)[0]]
bmesh.ops.delete(bm, geom=drop, context="VERTS")
bm.to_mesh(me)
bm.free()
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
wax.location = (-0.45, 0.75, 0.0)
wax.rotation_euler = (0, 0, math.radians(-8))

# ---------------------------------------------------------------- materials
def principled(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]

# wax: deep red, waxy (soft subsurface), a satin sheen that varies
mw, n, l, b = principled("Wax")
b.inputs["Base Color"].default_value = (0.13, 0.005, 0.009, 1)
b.inputs["Subsurface Weight"].default_value = 0.25
b.inputs["Subsurface Radius"].default_value = (0.9, 0.15, 0.1)
b.inputs["Subsurface Scale"].default_value = 0.03
noise = n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 9; noise.inputs["Detail"].default_value = 6
rmap = n.new("ShaderNodeMapRange"); rmap.inputs["To Min"].default_value = 0.26; rmap.inputs["To Max"].default_value = 0.40
l.new(noise.outputs["Fac"], rmap.inputs["Value"]); l.new(rmap.outputs["Result"], b.inputs["Roughness"])
wax.data.materials.append(mw)

# paper: a texture made here, in numpy: cloudy formation, short cotton fibres, a deckled edge
PW, PH = 8.6, 11.0
TW, TH = 1600, int(1600 * PH / PW)
form = smooth_noise((TH, TW), 6, 21) * 0.6 + smooth_noise((TH, TW), 22, 22) * 0.4
fib = Image.new("L", (TW, TH), 0)
fd = ImageDraw.Draw(fib)
fr = np.random.default_rng(23)
for _ in range(26000):
    x0, y0 = fr.uniform(0, TW), fr.uniform(0, TH)
    a = fr.uniform(0, np.pi)
    L = fr.uniform(4, 18)
    pts = [(x0, y0)]
    for s in range(3):
        a += fr.normal(0, 0.35)
        x0 += np.cos(a) * L / 3; y0 += np.sin(a) * L / 3
        pts.append((x0, y0))
    fd.line(pts, fill=int(fr.uniform(60, 160)), width=1)
fibres = gaussian_filter(np.asarray(fib, np.float32) / 255.0, 0.6)
height = 0.55 * (form * 0.5 + 0.5) + 0.45 * fibres
# deckle: distance to the sheet's edge, roughened at two scales, with a thin soft fringe
yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32)
dist = np.minimum.reduce([xx, TW - 1 - xx, yy, TH - 1 - yy])
rough = smooth_noise((TH, TW), 7, 24) * 3.5 + smooth_noise((TH, TW), 26, 25) * 8 + fibres * 2.5
# a deckle thins out over a few millimetres: the body, then a see-through fringe of fibres
body = smoothstep(16, 24, dist + rough)
fringe = smoothstep(9, 17, dist + rough) * np.clip(0.35 + 1.2 * fibres + 0.25 * smooth_noise((TH, TW), 2, 27), 0, 1)
alpha = np.maximum(body, fringe * 0.85)
tone = 1 + 0.025 * smooth_noise((TH, TW), 30, 26)
rgba = np.zeros((TH, TW, 4), np.float32)
rgba[..., 0] = height
rgba[..., 1] = tone
rgba[..., 2] = 0
rgba[..., 3] = alpha
im = bpy.data.images.new("paper", TW, TH, alpha=True, float_buffer=True)
im.colorspace_settings.name = "Non-Color"
im.pixels.foreach_set(rgba.ravel())
im.pack()

mp, n, l, b = principled("Paper")
mp.blend_method = "HASHED" if hasattr(mp, "blend_method") else None
tex = n.new("ShaderNodeTexImage"); tex.image = im; tex.interpolation = "Cubic"
sep = n.new("ShaderNodeSeparateColor")
l.new(tex.outputs["Color"], sep.inputs["Color"])
cream = n.new("ShaderNodeRGB"); cream.outputs[0].default_value = (0.84, 0.72, 0.52, 1)
mul = n.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
tonec = n.new("ShaderNodeCombineColor")
for i in range(3):
    l.new(sep.outputs["Green"], tonec.inputs[i])
l.new(cream.outputs[0], mul.inputs["A"]); l.new(tonec.outputs[0], mul.inputs["B"])
l.new(mul.outputs["Result"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.88
b.inputs["Subsurface Weight"].default_value = 0.08
b.inputs["Subsurface Radius"].default_value = (1, 0.8, 0.6)
b.inputs["Subsurface Scale"].default_value = 0.05
bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.8; bump.inputs["Distance"].default_value = 0.004
l.new(sep.outputs["Red"], bump.inputs["Height"]); l.new(bump.outputs["Normal"], b.inputs["Normal"])
l.new(tex.outputs["Alpha"], b.inputs["Alpha"])

bpy.ops.mesh.primitive_plane_add(size=1)
paper = bpy.context.active_object
paper.name = "Paper"
paper.scale = (PW, PH, 1)
paper.location = (-1.55, 1.75, 0.0)
paper.rotation_euler = (0, 0, math.radians(3.5))
bpy.ops.object.transform_apply(scale=True)
mod = paper.modifiers.new("sub", "SUBSURF"); mod.subdivision_type = "SIMPLE"; mod.levels = mod.render_levels = 6
ct = bpy.data.textures.new("lift", "CLOUDS"); ct.noise_scale = 3.0
dm = paper.modifiers.new("lift", "DISPLACE"); dm.texture = ct; dm.strength = 0.05; dm.mid_level = 0.0
paper.data.materials.append(mp)
paper.location.z = 0.0
wax.location.z = 0.035  # sits on the paper's raised surface

# ground: near-black, matte, faintly uneven
mg, n, l, b = principled("Ground")
b.inputs["Base Color"].default_value = (0.010, 0.009, 0.008, 1)
b.inputs["Roughness"].default_value = 0.55
gn = n.new("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value = 3
gb = n.new("ShaderNodeBump"); gb.inputs["Strength"].default_value = 0.08
l.new(gn.outputs["Fac"], gb.inputs["Height"]); l.new(gb.outputs["Normal"], b.inputs["Normal"])
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.03))
bpy.context.active_object.data.materials.append(mg)

# ---------------------------------------------------------------- light and camera
world = bpy.data.worlds.new("w"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.020, 0.017, 0.014, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

def aim(obj, target):
    d = (target[0] - obj.location.x, target[1] - obj.location.y, target[2] - obj.location.z)
    import mathutils
    obj.rotation_euler = mathutils.Vector(d).to_track_quat("-Z", "Y").to_euler()

key = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "AREA"))
key.data.shape = "RECTANGLE"; key.data.size = 5.0; key.data.size_y = 9.0
key.data.energy = 16000; key.data.color = (1.0, 0.90, 0.78)
key.location = (-15.0, 4.0, 2.9)
sc.collection.objects.link(key); aim(key, (0, 0.5, 0))

cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
cam.data.lens = 85
cam.location = (0.4, -8.0, 19.5)
sc.collection.objects.link(cam); sc.camera = cam
aim(cam, (0.25, 0.15, 0))

bpy.ops.wm.save_as_mainfile(filepath=OUT.rsplit(".", 1)[0] + ".blend")
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
