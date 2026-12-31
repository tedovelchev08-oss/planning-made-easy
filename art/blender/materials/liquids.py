"""Four materials to build invitations from, each shown on one simple real object:
gold (liquid gold, poured), champagne (in a flute), glass (cast crystal) and pearl (on satin).

Run:  blender -b --python-use-system-env -P art/blender/materials/liquids.py -- <gold|champagne|glass|pearl> <out folder> [test]
The material functions (liquid_gold, champagne, crystal, pearl) can be imported into a scene."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "concepts"))
from common import *  # noqa: E402,F403
from scipy.interpolate import PchipInterpolator  # noqa: E402


def put(b, **kw):
    """set Principled inputs by name; underscores for spaces"""
    for k, v in kw.items():
        b.inputs[k.replace("_", " ")].default_value = v


# ------------------------------------------------------------------ the materials
def liquid_gold(name="LiquidGold"):
    """molten, not polished: nearly a mirror, a deep yellow that goes orange where it reflects itself"""
    m, n, l, b = principled(name, (1.0, 0.54, 0.155), 0.045, 1.0)
    return m


def clear(name, ior, rough=0.0, tint=(1, 1, 1), absorb=None, density=0.0):
    """a clear body; absorb + density (per metre) colour it by thickness, as real liquids and glass do"""
    m, n, l, b = principled(name, tint, rough)
    put(b, Transmission_Weight=1.0, IOR=ior)
    if density:
        v = n.new("ShaderNodeVolumeAbsorption")
        v.inputs["Color"].default_value = (*absorb, 1); v.inputs["Density"].default_value = density
        l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    return m


def champagne(name="Champagne"):
    return clear(name, 1.34, absorb=(0.96, 0.76, 0.34), density=26)


def crystal(name="Crystal"):
    """lead crystal: heavier than window glass, so it bends light more; the faintest warm grey in the thick parts"""
    return clear(name, 1.56, absorb=(0.86, 0.90, 0.88), density=5)


def pearl(name="Pearl", body=(0.74, 0.61, 0.49)):
    """nacre: a soft cream body that light sinks into, under a clear skin with a faint rose and green orient"""
    m, n, l, b = principled(name, body, 0.27, 0.40)      # part metallic: nacre glows from its layers, china does not
    put(b, Subsurface_Weight=0.25, Subsurface_Radius=(1.0, 0.75, 0.6), Subsurface_Scale=0.0015, IOR=1.6,
        Coat_Weight=0.55, Coat_Roughness=0.06, Coat_IOR=1.55, Sheen_Weight=0.15, Sheen_Tint=(1.0, 0.80, 0.80, 1),
        Thin_Film_Thickness=420.0, Thin_Film_IOR=1.42)
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    ramp = n.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*body, 1)
    e[1].position, e[1].color = 1.0, (0.50, 0.53, 0.50, 1)
    mid = e.new(0.55); mid.color = (0.74, 0.56, 0.53, 1)
    l.new(lw.outputs["Facing"], ramp.inputs["Fac"]); l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ helpers
def studio(hdri, strength, turn=0.0, seen=(0.01, 0.009, 0.008), colour=0.15):
    """a real studio for the reflections; the camera itself sees only a plain dark ground"""
    w = bpy.context.scene.world.node_tree; n, l = w.nodes, w.links
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(turn)
    env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(LIBRARY, "hdris", hdri + "_2k.hdr"))
    l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], env.inputs["Vector"])
    a = n["Background"]; a.inputs["Strength"].default_value = strength; hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = colour   # a window's trees turned the gold green
    l.new(env.outputs["Color"], hs.inputs["Color"]); l.new(hs.outputs["Color"], a.inputs["Color"])
    c = n.new("ShaderNodeBackground"); c.inputs["Color"].default_value = (*seen, 1); c.inputs["Strength"].default_value = 1
    lp = n.new("ShaderNodeLightPath"); mx = n.new("ShaderNodeMixShader")
    l.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"]); l.new(a.outputs[0], mx.inputs[1]); l.new(c.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], n["World Output"].inputs["Surface"])


def mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(verts.tolist(), [], faces.tolist() if hasattr(faces, "tolist") else faces)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def turned(name, r, z, mat, segs=128, wobble=None):
    """a surface of revolution from a profile, as if turned on a lathe; ends on the axis if r reaches 0"""
    r, z = np.asarray(r), np.asarray(z); k = len(r)
    a = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    x, y, zz = r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.repeat(z[:, None], segs, 1)
    if wobble is not None:
        x, y, zz = wobble(x, y, zz, r[:, None])
    v = np.stack([x, y, zz], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(segs), indexing="ij"); j2 = (j + 1) % segs
    f = np.stack([i * segs + j, i * segs + j2, (i + 1) * segs + j2, (i + 1) * segs + j], -1).reshape(-1, 4)
    return mesh(name, v, f, mat)


def curve(points, count=160):
    p = np.array(points, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.linspace(0, t[-1], count)
    return PchipInterpolator(t, p[:, 0])(s), PchipInterpolator(t, p[:, 1])(s)


def spheres(name, centres, radii, mat, sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); s = bpy.context.active_object
    v0 = np.array([v.co[:] for v in s.data.vertices]); f0 = np.array([p.vertices[:] for p in s.data.polygons])
    bpy.data.objects.remove(s)
    v = (v0[None] * np.asarray(radii)[:, None, None] + np.asarray(centres)[:, None]).reshape(-1, 3)
    f = (f0[None] + np.arange(len(radii))[:, None, None] * len(v0)).reshape(-1, 3)
    return mesh(name, v, f, mat)


# ------------------------------------------------------------------ the four stills
def scene_gold():
    studio("photo_studio_loft_hall", 0.65, 60)      # gold is only as good as the room it reflects: a bright one
    r1 = np.linspace(0.0042, 0.0050, 60); z1 = np.linspace(0.30, 0.020, 60)             # the falling stream
    r2 = np.linspace(0.0050, 0.34, 900)                                                # its foot, then the pool
    d = r2 - 0.0050
    z2 = 0.020 * np.exp(-d / 0.0045) + 0.0030 * np.cos(2 * np.pi * d / 0.021) * np.exp(-d / 0.055) * smoothstep(0.004, 0.02, d)

    def folds(x, y, z, r):
        out = smoothstep(0.03, 0.16, r)
        u = x * 21 + 1.5 * np.sin(y * 17 + 0.6) + 0.8 * np.sin(x * 31 + y * 12)
        h = 0.0048 * np.sin(u) + 0.0026 * np.sin(y * 34 + 1.4 * np.sin(x * 23 + 2.0))
        fall = smoothstep(0.02, 0.3, z) * (r < 0.0051)                                 # the stream sways slightly
        return x + 0.003 * fall * np.sin(z * 22), y, z + h * out
    turned("Pour", np.r_[r1, r2[1:]], np.r_[z1, z2[1:]], liquid_gold(), 512, folds)
    area("Strip", (-0.5, 0.45, 0.5), (0, 0, 0), size=(0.24, 0.8), energy=3, color=(1, 0.93, 0.84))
    camera((0.02, -0.36, 0.235), (0, 0.012, 0.022), lens=70, fstop=5.6)


def scene_champagne():
    studio("studio_small_03", 0.12, 0)
    outer = [(0.0002, 0.0), (0.034, 0.0), (0.0345, 0.0012), (0.012, 0.0045), (0.0042, 0.012), (0.0034, 0.03), (0.0034, 0.085), (0.006, 0.098),
             (0.016, 0.112), (0.0245, 0.135), (0.0290, 0.17), (0.0288, 0.205), (0.0262, 0.245)]
    inner = [(0.0254, 0.2455), (0.0278, 0.205), (0.0280, 0.17), (0.0235, 0.136), (0.0148, 0.1145), (0.0002, 0.104)]
    turned("Flute", *curve(outer + inner, 420), crystal("FluteGlass"), 160)
    ir, iz = curve(inner, 300); fill = 0.212
    keep = iz <= fill
    lr, lz = ir[keep] + 0.00012, iz[keep]                                  # just inside the glass wall: no air gap
    top = np.linspace(0, lr[0], 24)
    # drawn from the bottom up, so the surface faces outward: inside out, the wine absorbs outside itself and goes red
    turned("Wine", np.r_[top, lr[1:]][::-1], np.r_[fill + 0.0009 * np.exp(-(lr[0] - top) / 0.0012), lz[1:]][::-1], champagne(), 160)
    rng = np.random.default_rng(7); wall = lambda z: np.interp(z, iz[::-1], ir[::-1])
    c, rad = [], []
    for k in range(26):                                                      # threads of bubbles, growing as they rise
        a, z0 = rng.uniform(0, 2 * np.pi), rng.uniform(0.106, 0.15)
        q = rng.uniform(0.05, 0.80); z = z0
        while z < fill - 0.001:
            g = (z - z0) / (fill - z0); R_ = wall(z) - 0.0012
            c.append((q * R_ * np.cos(a) + rng.normal(0, 0.00012), q * R_ * np.sin(a) + rng.normal(0, 0.00012), z)); rad.append(0.00013 + 0.00026 * g)
            z += 0.0011 + 0.0034 * g * rng.uniform(0.7, 1.3)
    for _ in range(420):                                                    # the ring of fine foam at the glass
        a, R_ = rng.uniform(0, 2 * np.pi), wall(fill) - abs(rng.normal(0, 0.0022)) - 0.0006
        rr = rng.uniform(0.0003, 0.0009); c.append((R_ * np.cos(a), R_ * np.sin(a), fill + rr * 0.1)); rad.append(rr)
    spheres("Bubbles", c, rad, clear("Bubble", 1 / 1.34), 3)
    # a warm glow behind the glass, bright low down and gone by the edges: wine is judged against the light
    bpy.ops.mesh.primitive_plane_add(size=1.6, location=(0, 0.55, 0.17), rotation=(math.radians(90), 0, 0))
    bk = bpy.context.active_object; m = bpy.data.materials.new("Glow"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.6, 3.6, 1)
    gr = n.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; rp = n.new("ShaderNodeValToRGB")
    rp.color_ramp.interpolation = "EASE"; rp.color_ramp.elements[0].color = (0.012, 0.009, 0.007, 1); rp.color_ramp.elements[1].color = (0.80, 0.56, 0.31, 1)
    em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.9; o = n.new("ShaderNodeOutputMaterial")
    l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], gr.inputs[0]); l.new(gr.outputs["Color"], rp.inputs[0])
    l.new(rp.outputs[0], em.inputs[0]); l.new(em.outputs[0], o.inputs[0]); bk.data.materials.append(m)
    for s in (-1, 1):
        area("Rim%d" % s, (0.32 * s, 0.10, 0.22), (0, 0, 0.17), size=(0.05, 0.5), energy=2.2 if s < 0 else 1.0, color=(1, 0.95, 0.88))
    camera((0, -0.52, 0.215), (0, 0, 0.176), lens=100, fstop=8)


def scene_glass():
    studio("studio_small_03", 0.30, 120)
    ground(scanned("Slab", "Marble016", 0.6, tint=(0.8, 0.76, 0.7), rough=(0.12, 0.30), bump=0), 4)
    cu = bpy.data.curves.new("Amp", "FONT"); cu.body = "&"; cu.font = bpy.data.fonts.load(BODONI); cu.size = 0.20
    cu.extrude = 0.016; cu.bevel_depth = 0.0035; cu.bevel_resolution = 6; cu.resolution_u = 32; cu.align_x = "CENTER"
    o = bpy.data.objects.new("Amp", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(crystal())
    o.rotation_euler = (math.radians(90), 0, math.radians(-16)); bpy.context.view_layer.update()
    o.location.z = -min((o.matrix_world @ mathutils.Vector(c)).z for c in o.bound_box) + 0.0002
    back = area("Back", (0.10, 0.75, 0.40), (0, 0, 0.07), size=(0.55, 0.35), energy=7, color=(1, 0.90, 0.78))
    back.visible_glossy = False                    # seen through the glass, but not as a white patch on the marble
    area("Side", (-0.6, -0.1, 0.35), (0, 0, 0.07), size=(0.08, 0.6), energy=6, color=(1.0, 0.97, 0.92))
    camera((0, -0.72, 0.20), (0, 0, 0.068), lens=85, fstop=8)


def scene_pearl():
    studio("studio_small_03", 0.30, 200)
    N = 300; g = np.linspace(-0.2, 0.2, N); x, y = np.meshgrid(g, g)
    u = (x * 0.75 + y * 0.66) * 30 + 0.9 * np.sin(y * 21 + 0.4)
    z = 0.0075 * (0.5 + 0.5 * np.cos(2 * u)) ** 1.6 * smoothstep(0.02, 0.055, np.abs(x - 0.036 * np.sin(y / 0.024 * 1.25))) - 0.0002
    i, j = np.meshgrid(np.arange(N - 1), np.arange(N - 1), indexing="ij"); q = i * N + j
    sat = scanned("Satin", "crepe_satin", 0.05, tint=(0.10, 0.007, 0.011), sat=0.0, val=0.8, rough=(0.42, 0.60), bump=0.9, depth=0.0003)
    mesh("Satin", np.stack([x, y, z], -1).reshape(-1, 3), np.stack([q, q + 1, q + N + 1, q + N], -1).reshape(-1, 4), sat)
    rng = np.random.default_rng(3); r = 0.0048; t = np.linspace(-6, 6, 5000)           # a strand laid in loose S curves, running out of the picture
    px, py = 0.036 * np.sin(t * 1.25), 0.024 * t
    s = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]; at = np.arange(0, s[-1], 2 * r * 1.015)
    c = np.stack([np.interp(at, s, px), np.interp(at, s, py), np.full(len(at), r)], -1)
    hx, hy = (c[:, 0] + 0.2) / 0.4 * (N - 1), (c[:, 1] + 0.2) / 0.4 * (N - 1)             # rest on the cloth
    c[:, 2] += z[np.clip(hy, 0, N - 1).astype(int), np.clip(hx, 0, N - 1).astype(int)]
    spheres("Strand", c, r * rng.normal(1, 0.012, len(at)), pearl(), 5)
    area("Window", (-0.25, 0.22, 0.30), (0, 0, 0), size=(0.10, 0.14), energy=1.0, color=(1, 0.95, 0.88))
    camera((0.0, -0.20, 0.19), (0, 0.004, 0.003), lens=85, fstop=5.6)


if __name__ == "__main__":
    which, out = args()
    quick = sys.argv[-1] == "test"
    sc = reset(400 if quick else 1080, 500 if quick else 1350, 48 if quick else 384)
    sc.cycles.max_bounces = 24; sc.cycles.transmission_bounces = 20; sc.cycles.glossy_bounces = 8; sc.cycles.transparent_max_bounces = 16
    sc.cycles.blur_glossy = 0.3
    globals()["scene_" + which]()
    render_still(os.path.join(out, which + ("-test" if quick else "") + ".png"))
