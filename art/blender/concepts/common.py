"""Shared helpers for the invitation concept scenes. Units are metres, so depth of field and
light falloff behave as they would on a real table. Everything is procedural: no downloads."""
import math, os, subprocess, sys
import numpy as np
import bpy, bmesh, mathutils
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FONTS = os.path.join(REPO, "public", "og", "fonts") + os.sep
CORM_I = FONTS + "cormorant-garamond-400-italic.ttf"
CORM_L = FONTS + "cormorant-garamond-300-normal.ttf"
EBG = FONTS + "eb-garamond-400-normal.ttf"
EBG_I = FONTS + "eb-garamond-400-italic.ttf"
BODONI = FONTS + "bodoni-moda-normal.ttf"


def args():
    """mode (still|clip|both), out dir, quality scale"""
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    mode = a[0] if a else "still"
    out = a[1] if len(a) > 1 else os.getcwd()
    return mode, out


def smooth_noise(shape, sigma, seed):
    r = np.random.default_rng(seed).standard_normal(shape)
    n = gaussian_filter(r, sigma, mode="wrap")
    return n / (n.std() + 1e-9)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def ease_io(t):
    """a slow, cinematic in-out (quintic)"""
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


# ------------------------------------------------------------------ scene
def use_gpu():
    """render on the graphics card when there is one (OptiX on an RTX card, else CUDA); TWOFOLD_CPU=1 forces the processor"""
    if os.environ.get("TWOFOLD_CPU") == "1":
        return False
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return False
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            bpy.context.scene.cycles.device = "GPU"
            print("Rendering on", kind, ", ".join(d.name for d in gpus), flush=True)
            return True
    print("No graphics card found: rendering on the processor", flush=True)
    return False


def reset(W=800, H=1000, spp=128):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    use_gpu()
    sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    # On the RTX 2070 a clip frame took 12 s with the card idle most of it: the scene was rebuilt
    # and denoised on the processor every frame. These two cut it to about 5 s, same pixels.
    sc.render.use_persistent_data = True
    try:
        sc.cycles.denoising_use_gpu = True
    except AttributeError:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    return sc


def world(color=(0.02, 0.018, 0.015), strength=0.3):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength


def aim(obj, target, up="Y"):
    """look-at that keeps the picture upright: world +Z is up, or world +Y when looking straight down"""
    f = (mathutils.Vector(target) - obj.location).normalized()
    wu = mathutils.Vector((0, 1, 0)) if abs(f.z) > 0.8 else mathutils.Vector((0, 0, 1))
    r = f.cross(wu).normalized()
    u = r.cross(f).normalized()
    m = mathutils.Matrix((r, u, -f)).transposed()
    obj.rotation_euler = m.to_euler()


def camera(loc, target, lens=85, fstop=None, focus=None, sensor=36):
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.location = loc
    cam.data.lens = lens
    cam.data.sensor_width = sensor
    cam.data.clip_start = 0.01
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    aim(cam, target)
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        if focus is None:
            fo = bpy.data.objects.new("Focus", None)
            fo.location = target
            bpy.context.scene.collection.objects.link(fo)
            cam.data.dof.focus_object = fo
        else:
            cam.data.dof.focus_distance = focus
    return cam


def area(name, loc, target, size=(1, 1), energy=100, color=(1, 0.92, 0.82), spread=None):
    l = bpy.data.lights.new(name, "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = size
    l.energy = energy
    l.color = color
    if spread:
        l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    aim(o, target)
    return o


def sun(name, azimuth, elevation, strength=4, angle=1.0, color=(1, 0.9, 0.78)):
    """azimuth: degrees, 0 = light comes from +x; the light travels toward the origin"""
    l = bpy.data.lights.new(name, "SUN")
    l.energy = strength
    l.angle = math.radians(angle)
    l.color = color
    o = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(o)
    set_sun(o, azimuth, elevation)
    return o


def sun_dir(azimuth, elevation):
    a, e = math.radians(azimuth), math.radians(elevation)
    # direction FROM the scene TOWARD the light
    return mathutils.Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))


def set_sun(o, azimuth, elevation):
    d = sun_dir(azimuth, elevation)
    o.location = d * 5
    o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


def key(obj, path, frame, value):
    setattr(obj, path, value) if not isinstance(path, tuple) else None
    obj.keyframe_insert(data_path=path, frame=frame)


# ------------------------------------------------------------------ materials
def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m, m.node_tree.nodes, m.node_tree.links, b


def coords(n, l, scale=1.0):
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def bump_from(n, l, b, height_socket, strength=0.3, distance=0.001):
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = distance
    l.new(height_socket, bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp


def rough_var(n, l, b, lo, hi, scale=30):
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = lo
    mr.inputs["To Max"].default_value = hi
    l.new(nz.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])


def color_var(n, l, b, c1, c2, scale=3, vec=None, detail=4):
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    if vec is not None:
        l.new(vec, nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.65
    l.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return nz


def plaster(name="Plaster", c1=(0.62, 0.55, 0.45), c2=(0.70, 0.63, 0.52), scale=1.0):
    """hand-trowelled lime plaster: slow colour clouds, a fine grain and broad trowel waves"""
    m, n, l, b = principled(name, c1, 0.9)
    v = coords(n, l, scale)
    color_var(n, l, b, c1, c2, 2.5, v, 5)
    fine = n.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 220; fine.inputs["Detail"].default_value = 3
    l.new(v, fine.inputs["Vector"])
    broad = n.new("ShaderNodeTexNoise"); broad.inputs["Scale"].default_value = 3.5; broad.inputs["Detail"].default_value = 2
    l.new(v, broad.inputs["Vector"])
    mix = n.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"
    l.new(broad.outputs["Fac"], mix.inputs[0]); mix.inputs[1].default_value = 3.0; l.new(fine.outputs["Fac"], mix.inputs[2])
    bump_from(n, l, b, mix.outputs[0], 0.12, 0.002)
    rough_var(n, l, b, 0.82, 0.95, 8)
    return m


def travertine(name="Travertine", c1=(0.55, 0.45, 0.33), c2=(0.68, 0.58, 0.45), scale=1.0, honed=0.55):
    """warm travertine: banded colour, small dark pores, honed surface"""
    m, n, l, b = principled(name, c1, honed)
    v = coords(n, l, scale)
    # bands: stretched noise
    mp2 = n.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (1.0, 7.0, 1.0)
    l.new(v, mp2.inputs["Vector"])
    nz = color_var(n, l, b, c1, c2, 1.6, mp2.outputs["Vector"], 8)
    # pores
    vor = n.new("ShaderNodeTexVoronoi"); vor.feature = "F1"; vor.inputs["Scale"].default_value = 90
    vor.inputs["Randomness"].default_value = 1.0
    l.new(mp2.outputs["Vector"], vor.inputs["Vector"])
    pn = n.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 18
    l.new(v, pn.inputs["Vector"])
    th = n.new("ShaderNodeMath"); th.operation = "LESS_THAN"; th.inputs[1].default_value = 0.08
    sub = n.new("ShaderNodeMath"); sub.operation = "MULTIPLY"
    l.new(vor.outputs["Distance"], sub.inputs[0]); l.new(pn.outputs["Fac"], sub.inputs[1])
    l.new(sub.outputs[0], th.inputs[0])
    # darken in pores
    base = b.inputs["Base Color"].links[0].from_socket
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    l.new(th.outputs[0], mx.inputs["Factor"]); l.new(base, mx.inputs["A"]); mx.inputs["B"].default_value = (0.45, 0.4, 0.34, 1)
    l.new(mx.outputs["Result"], b.inputs["Base Color"])
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
    l.new(th.outputs[0], inv.inputs[1])
    bump_from(n, l, b, inv.outputs[0], 0.35, 0.0015)
    rough_var(n, l, b, honed - 0.1, honed + 0.15, 12)
    return m


def brass(name="Brass", color=(0.80, 0.58, 0.30), rough=0.30, brushed=True):
    m, n, l, b = principled(name, color, rough, 1.0)
    if brushed:
        b.inputs["Anisotropic"].default_value = 0.6
        v = coords(n, l, 1.0)
        mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (400, 3, 3)
        l.new(v, mp.inputs["Vector"])
        nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2; nz.inputs["Detail"].default_value = 8
        l.new(mp.outputs["Vector"], nz.inputs["Vector"])
        mr = n.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough - 0.03; mr.inputs["To Max"].default_value = rough + 0.05
        l.new(nz.outputs["Fac"], mr.inputs["Value"]); l.new(mr.outputs["Result"], b.inputs["Roughness"])
        bump_from(n, l, b, nz.outputs["Fac"], 0.015, 0.0001)
    return m


def gold_foil(name="Foil"):
    m, n, l, b = principled(name, (0.95, 0.72, 0.38), 0.22, 1.0)
    v = coords(n, l, 1.0)
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 2
    l.new(v, nz.inputs["Vector"])
    bump_from(n, l, b, nz.outputs["Fac"], 0.25, 0.00005)
    return m


def linen(name="Linen", color=(0.035, 0.032, 0.028), scale=1.0):
    """a dark, heavy linen: two wave textures crossed, slubby"""
    m, n, l, b = principled(name, color, 0.75)
    v = coords(n, l, scale)
    w1 = n.new("ShaderNodeTexWave"); w1.wave_type = "BANDS"; w1.bands_direction = "X"; w1.inputs["Scale"].default_value = 900
    w1.inputs["Distortion"].default_value = 3; w1.inputs["Detail"].default_value = 1
    w2 = n.new("ShaderNodeTexWave"); w2.wave_type = "BANDS"; w2.bands_direction = "Y"; w2.inputs["Scale"].default_value = 900
    w2.inputs["Distortion"].default_value = 3; w2.inputs["Detail"].default_value = 1
    l.new(v, w1.inputs["Vector"]); l.new(v, w2.inputs["Vector"])
    mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    l.new(w1.outputs["Fac"], mx.inputs[0]); l.new(w2.outputs["Fac"], mx.inputs[1])
    bump_from(n, l, b, mx.outputs[0], 0.25, 0.0004)
    sl = n.new("ShaderNodeTexNoise"); sl.inputs["Scale"].default_value = 40
    l.new(v, sl.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (color[0] * 0.75, color[1] * 0.75, color[2] * 0.75, 1)
    ramp.color_ramp.elements[1].color = (color[0] * 1.25, color[1] * 1.25, color[2] * 1.25, 1)
    l.new(sl.outputs["Fac"], ramp.inputs["Fac"]); l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Sheen Weight"].default_value = 0.4
    return m


def silk(name="Silk", color=(0.012, 0.011, 0.010)):
    m, n, l, b = principled(name, color, 0.22)
    b.inputs["Sheen Weight"].default_value = 1.0
    b.inputs["Sheen Tint"].default_value = (0.75, 0.68, 0.58, 1)
    b.inputs["Sheen Roughness"].default_value = 0.35
    b.inputs["Anisotropic"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


# ------------------------------------------------------------------ paper
def text_mask(w_px, h_px, items, blur=0.8):
    """items: (text, font path, size as a fraction of height, cx, cy as fractions); returns float [h, w]"""
    img = Image.new("L", (w_px, h_px), 0)
    d = ImageDraw.Draw(img)
    for text, font, size, cx, cy in items:
        f = ImageFont.truetype(font, max(6, int(size * h_px)))
        l, t, r, bt = d.textbbox((0, 0), text, font=f)
        d.text((cx * w_px - (l + r) / 2, cy * h_px - (t + bt) / 2), text, font=f, fill=255)
    a = np.asarray(img, np.float32) / 255.0
    return gaussian_filter(a, blur) if blur else a


def paper_maps(w_px, h_px, seed=0, deckle=False):
    """cotton paper: cloudy formation + short fibres -> height; tone; optional deckle alpha"""
    form = smooth_noise((h_px, w_px), 6, 21 + seed) * 0.6 + smooth_noise((h_px, w_px), 22, 22 + seed) * 0.4
    fib = Image.new("L", (w_px, h_px), 0)
    fd = ImageDraw.Draw(fib)
    fr = np.random.default_rng(23 + seed)
    for _ in range(int(w_px * h_px / 90)):
        x0, y0 = fr.uniform(0, w_px), fr.uniform(0, h_px)
        a = fr.uniform(0, np.pi)
        L = fr.uniform(4, 16)
        pts = [(x0, y0)]
        for s in range(3):
            a += fr.normal(0, 0.35)
            x0 += np.cos(a) * L / 3; y0 += np.sin(a) * L / 3
            pts.append((x0, y0))
        fd.line(pts, fill=int(fr.uniform(60, 150)), width=1)
    fibres = gaussian_filter(np.asarray(fib, np.float32) / 255.0, 0.7)
    height = 0.6 * (gaussian_filter(form, 2) * 0.5 + 0.5) + 0.4 * fibres
    tone = 1 + 0.02 * smooth_noise((h_px, w_px), 40, 26 + seed)
    alpha = np.ones_like(height)
    if deckle:
        yy, xx = np.mgrid[0:h_px, 0:w_px].astype(np.float32)
        dist = np.minimum.reduce([xx, w_px - 1 - xx, yy, h_px - 1 - yy])
        rough = smooth_noise((h_px, w_px), 7, 24) * 3.5 + smooth_noise((h_px, w_px), 26, 25) * 8 + fibres * 2.5
        body = smoothstep(16, 24, dist + rough)
        fringe = smoothstep(9, 17, dist + rough) * np.clip(0.35 + 1.2 * fibres, 0, 1)
        alpha = np.maximum(body, fringe * 0.85)
    return height, tone, alpha


def image_from(name, channels):
    """channels: list of up to 4 float arrays [h, w] (top row first) -> packed non-colour image"""
    h, w = channels[0].shape
    rgba = np.ones((h, w, 4), np.float32)
    for i, c in enumerate(channels):
        rgba[..., i] = c
    rgba = np.flipud(rgba)  # Blender's pixels start at the bottom row
    im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    return im


def card_material(name, maps_img, cream=(0.84, 0.75, 0.58), deboss=0.0, foil=None, ink=None, ink_color=(0.05, 0.04, 0.035),
                  bump_strength=0.7, paper_distance=0.00025, deboss_distance=0.0004, paper_amt=1.0):
    """maps image channels: R paper height, G tone, B deboss mask, A foil/ink mask (or alpha)
    deboss: 1 presses the B mask into the sheet; foil: the A mask becomes gold foil; ink: the A mask is printed ink"""
    m, n, l, b = principled(name, cream, 0.85)
    uv = n.new("ShaderNodeTexCoord")
    tex = n.new("ShaderNodeTexImage"); tex.image = maps_img; tex.interpolation = "Cubic"
    l.new(uv.outputs["UV"], tex.inputs["Vector"])
    sep = n.new("ShaderNodeSeparateColor"); l.new(tex.outputs["Color"], sep.inputs["Color"])
    # paper colour * tone
    cr = n.new("ShaderNodeRGB"); cr.outputs[0].default_value = (*cream, 1)
    tn = n.new("ShaderNodeCombineColor")
    for i in range(3):
        l.new(sep.outputs["Green"], tn.inputs[i])
    mul = n.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    l.new(cr.outputs[0], mul.inputs["A"]); l.new(tn.outputs[0], mul.inputs["B"])
    col = mul.outputs["Result"]
    # in the deboss the sheet is burnished: a touch darker and smoother
    if deboss:
        dk = n.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"
        fac = n.new("ShaderNodeMath"); fac.operation = "MULTIPLY"; fac.inputs[1].default_value = 0.25
        l.new(sep.outputs["Blue"], fac.inputs[0]); l.new(fac.outputs[0], dk.inputs["Factor"])
        l.new(col, dk.inputs["A"]); dk.inputs["B"].default_value = (0.75, 0.7, 0.62, 1)
        col = dk.outputs["Result"]
    l.new(col, b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.06
    b.inputs["Subsurface Radius"].default_value = (1, 0.8, 0.6)
    b.inputs["Subsurface Scale"].default_value = 0.002
    # height: paper texture, minus the deboss
    h = sep.outputs["Red"]
    if paper_amt != 1.0:
        pa = n.new("ShaderNodeMath"); pa.operation = "MULTIPLY"; pa.inputs[1].default_value = paper_amt
        l.new(h, pa.inputs[0]); h = pa.outputs[0]
    if deboss:
        hm = n.new("ShaderNodeMath"); hm.operation = "MULTIPLY_ADD"
        l.new(sep.outputs["Blue"], hm.inputs[0]); hm.inputs[1].default_value = -deboss * (deboss_distance / paper_distance)
        l.new(h, hm.inputs[2]); h = hm.outputs[0]
    bump_from(n, l, b, h, bump_strength, paper_distance)
    shader = b.outputs["BSDF"]
    if foil or ink:
        if foil:
            g = n.new("ShaderNodeBsdfPrincipled")
            g.inputs["Base Color"].default_value = (0.93, 0.70, 0.36, 1)
            g.inputs["Metallic"].default_value = 1.0
            g.inputs["Roughness"].default_value = 0.24
            wr = n.new("ShaderNodeTexNoise"); wr.inputs["Scale"].default_value = 4000; wr.inputs["Detail"].default_value = 2
            gb = n.new("ShaderNodeBump"); gb.inputs["Strength"].default_value = 0.2; gb.inputs["Distance"].default_value = 0.00002
            l.new(wr.outputs["Fac"], gb.inputs["Height"]); l.new(gb.outputs["Normal"], g.inputs["Normal"])
        else:
            g = n.new("ShaderNodeBsdfPrincipled")
            g.inputs["Base Color"].default_value = (*ink_color, 1)
            g.inputs["Roughness"].default_value = 0.6
            l.new(b.inputs["Normal"].links[0].from_socket, g.inputs["Normal"])
        mx = n.new("ShaderNodeMixShader")
        l.new(sep.outputs["Alpha"] if False else tex.outputs["Alpha"], mx.inputs["Fac"])
        l.new(shader, mx.inputs[1]); l.new(g.outputs["BSDF"], mx.inputs[2])
        out = n["Material Output"]
        l.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def card(name, w, h, thick, mat, bevel=0.0003, subdiv=0):
    """a sheet of card stock: a thin box with a slight bevel, UVs over the top face"""
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    so = o.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = -1; so.use_rim = True
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = bevel; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def ground(mat, size=6, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    g = bpy.context.active_object
    g.name = "Ground"
    g.data.materials.append(mat)
    return g


# ------------------------------------------------------------------ output
def render_still(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("WROTE", path, flush=True)


def render_clip(dirpath, name, f0, f1, W, H, spp, fps=24):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.cycles.samples = spp
    sc.frame_start, sc.frame_end = f0, f1
    fr = os.path.join(dirpath, name + "_frames")
    os.makedirs(fr, exist_ok=True)
    sc.render.filepath = os.path.join(fr, "f####")
    bpy.ops.render.render(animation=True)
    mp4 = os.path.join(dirpath, name + ".mp4")
    import shutil
    exe = shutil.which("ffmpeg")
    if not exe:
        try:
            import imageio_ffmpeg
            exe = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            print("No ffmpeg: frames are in", fr, "but no mp4 was made (pip install imageio-ffmpeg)", flush=True)
            return
    subprocess.run([exe, "-y", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(f0),
                    "-i", os.path.join(fr, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    "-preset", "slow", "-movflags", "+faststart", mp4], check=True)
    print("WROTE", mp4, flush=True)


INVITE_LINES = [
    ("together with their families", CORM_L, 0.024, 0.5, 0.19),
    ("Ana", CORM_I, 0.125, 0.5, 0.325),
    ("&", CORM_I, 0.07, 0.5, 0.435),
    ("Boris", CORM_I, 0.125, 0.5, 0.535),
    ("request the pleasure of your company", CORM_L, 0.024, 0.5, 0.655),
]
INVITE_FOIL = [
    ("the twelfth of June, two thousand twenty-seven", CORM_I, 0.028, 0.5, 0.735),
    ("Villa Ariana, Sofia", CORM_L, 0.024, 0.5, 0.79),
]


def invite_card(name="Card", w=0.127, h=0.178, thick=0.0011, px=(1300, 1820), seed=1, deckle=False):
    """the letterpress card: names debossed, the day in gold foil. Sample names, as in the planner's demo."""
    ht, tone, alpha = paper_maps(*px, seed=seed, deckle=deckle)
    deb = text_mask(*px, INVITE_LINES, 1.6)
    fm = text_mask(*px, INVITE_FOIL, 0.6)
    deb = np.maximum(deb, fm * 0.6)
    img = image_from(name + "Maps", [ht, tone, deb, fm])
    mat = card_material(name, img, deboss=1.0, foil=True, bump_strength=1.0, deboss_distance=0.0008, paper_amt=0.4)
    return card(name, w, h, thick, mat)
