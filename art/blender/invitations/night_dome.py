"""Celestial: an observatory on their night. The slit in the dome is a real hole in the picture: the page puts the sky of
their own date behind it, and draws the two shutters apart.
  blender -b --python-use-system-env -P night_dome.py -- <scene> <out dir> [test]
scenes: dome-tall | dome-wide   the room      shut-l-tall | shut-r-tall | shut-l-wide | shut-r-wide   the shutters
        moon   thirty phases, one for each day of its month      chart   a brass astrolabe with an empty plate      eye   the telescope's eyepiece      plate   a brass nameplate      desk   dark planks, one repeat"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]


def dome(shape, part):
    """the room; or, for the opening, one of the two shutters that close it, alone"""
    world((.02, .035, .08), .10); R = 5.0; half = 2.05; eye = Vector((-.25, -4.1, 1.15)); aimv = Vector((.02, 1.6, 3.95)) if shape == "tall" else Vector((.12, 1.6, 3.10)); bpy.context.scene.render.film_transparent = True
    wood = scanned("dome", "dark_planks", 1.9, (.50, .36, .27), .8, .8, 1.2, (.35, .6), .5, .004); iron = principled("iron", (.030, .032, .036), .42, .9)[0]; br = brass("br", (.86, .56, .24), .20); old = brass("old", (.62, .38, .15), .34)
    def sp(a, e, q=R): return (q * math.cos(e) * math.sin(a), q * math.cos(e) * math.cos(a), 1.6 + q * math.sin(e))
    def open_(x, y, z): return y > -2.6 and abs(x) < half and z > 2.1
    V, F, U = [], [], []; na, ne = 360, 130
    for j in range(ne + 1):
        for i in range(na): V.append(sp(i / na * 2 * math.pi, j / ne * math.pi / 2))
    for j in range(ne):
        for i in range(na):
            q = (j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i); o = np.mean([V[k] for k in q], 0)
            if not open_(*o): F.append(q)
    if part:
        s = -1 if part == "l" else 1; V, F = [], []; nx, ne2 = 60, 220
        for j in range(ne2 + 1):
            e = .02 + j / ne2 * math.pi * .72
            for i in range(nx + 1): x = s * (.012 + (half + .35) * i / nx); q = math.sqrt(max(.01, (R + .16) ** 2 - x * x)); V.append((x, q * math.cos(e), 1.6 + q * math.sin(e)))
        for j in range(ne2):
            for i in range(nx): q = j * (nx + 1) + i; F.append((q, q + 1, q + nx + 2, q + nx + 1))
        mesh("shutter", V, F, wood, None, True, 80)
        for x in (.05, .75, 1.45): q = math.sqrt((R + .10) ** 2 - x * x); tube("bar", [(s * x, q * math.cos(e), 1.6 + q * math.sin(e)) for e in np.linspace(.03, math.pi * .70, 140)], .055 if x < .1 else .035, old if x < .1 else iron)
        for e in np.linspace(.12, math.pi * .68, 13): tube("cross", [(s * x, math.sqrt((R + .08) ** 2 - x * x) * math.cos(e), 1.6 + math.sqrt((R + .08) ** 2 - x * x) * math.sin(e)) for x in np.linspace(.05, half + .3, 30)], .028, iron)
    else:
        mesh("dome", V, F, wood, None, True, 80); lathe("wall", [(R, -.1), (R, 1.6)], wood, 200)
        for k in range(28):                                                          # the ribs, each with its rivets
            a = k / 28 * 2 * math.pi + .112; P = [sp(a, e, R - .05) for e in np.linspace(0, 1.45, 60)]; run = []
            for p in P + [None]:
                if p is not None and not (abs(p[0]) < half + .05 and p[1] > -2.6 and p[2] > 2): run.append(p)
                elif len(run) > 2: tube("rib", run, .035, iron); run = []
                else: run = []
        for s in (-1, 1):                                                            # the slit's two rails
            P = []
            for e in np.linspace(.06, math.pi * .68, 110): y = math.cos(e); q = math.sqrt(R * R - half * half); P.append((s * half, q * y, 1.6 + q * math.sin(e)))
            tube("rail", P, .075, old); tube("rail2", [(x + s * .16, y * .985, 1.6 + (z - 1.6) * .985) for x, y, z in P], .03, iron)
        for z, q in ((1.6, .09), (1.42, .05)): tube("ring", [((R - .08) * math.cos(a), (R - .08) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 200)][:-1], q, old, True)
        ax = Vector((-.50, .62, .74)).normalized(); piv = Vector((1.42, .15, 1.72)); prof = [(.0, -1.55), (.040, -1.55), (.046, -1.50), (.046, -1.34), (.070, -1.32), (.070, -1.18), (.118, -1.14), (.150, -1.12), (.165, -1.08), (.165, -1.0), (.150, -.97), (.150, -.30), (.172, -.28), (.172, -.12), (.150, -.10), (.150, .30), (.172, .32), (.172, .42), (.154, .44), (.160, 1.55), (.190, 1.58), (.190, 1.66), (.178, 1.70), (.205, 1.86), (.212, 1.88), (.205, 1.90), (.192, 1.88), (.170, 1.66), (.0, 1.66)]
        turned(lathe("tube", rounded(prof, .008), br, 200), piv, ax); sd = ax.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(ax)
        turned(lathe("finder", rounded([(.0, -.9), (.022, -.9), (.022, -.8), (.034, -.78), (.034, .55), (.046, .57), (.046, .70), (.040, .70), (.0, .60)], .003), old, 80), piv + up * .25 - ax * .35, ax)
        for q in (-.75, .0): tube("clamp", [piv + ax * (q - .10), piv + ax * (q - .10) + up * .23], .014, br)
        turned(lathe("circle", rounded([(.055, -.02), (.40, -.02), (.42, -.012), (.42, .012), (.40, .02), (.37, .02), (.36, .008), (.07, .008), (.055, .03)], .003), br, 260), piv - sd * .30, -sd)
        for k in range(120): a = k * math.pi / 60; e1 = up * math.cos(a) + ax * math.sin(a); tube("tick", [piv - sd * .322 + e1 * (.375 if k % 5 else .355), piv - sd * .322 + e1 * .398], .0016, iron)
        tube("axle", [piv - sd * .34, piv + sd * .55], .06, old); turned(lathe("weight", rounded([(0, 0), (.17, 0), (.17, .20), (0, .20)], .02), iron, 100), piv + sd * .55, sd)
        lathe("pier", rounded([(.52, 0), (.52, .10), (.40, .14), (.27, .30), (.20, .80), (.185, 1.55), (.26, 1.62), (.26, 1.74), (.12, 1.80), (.10, 2.0)], .02), iron, 120).location = (piv.x, piv.y, 0); lathe("collar", [(.265, 1.63), (.275, 1.64), (.275, 1.70), (.265, 1.71)], br, 120).location = (piv.x, piv.y, 0)
        for k in range(5): a = k * 1.2566 + .5; q = piv - ax * 1.02; e1 = up * math.cos(a) + sd * math.sin(a); tube("spoke", [q, q + e1 * .24], .010, br)
        q = piv - ax * 1.02; tube("wheel", [q + (up * math.cos(a) + sd * math.sin(a)) * .24 for a in np.linspace(0, 2 * math.pi, 80)][:-1], .014, br, True)
        ground(wood, 12); e, _ = load("wooden_lantern_01", (-1.25, -.5, 0), (0, 0, 40), 1.6); point((-1.25, -.5, .30), 60, (1, .55, .22), .05); point((3.0, -2.4, 1.6), 420, (1, .52, .22), .25); point((-3.6, .6, 1.0), 260, (1, .50, .20), .2)
    if part: point((3.0, -2.4, 1.6), 420, (1, .52, .22), .25); point((-3.6, .6, 1.0), 420, (1, .50, .20), .2)
    area("moon", (.0, 5.5, 9.5), (.3, 0, 1.6), (2.6, 3.4), 1500, (.50, .66, 1), 50); area("key", (-3.2, -3.4, 2.8), Vector((1.42, .15, 1.72)), (.8, 1.6), 420, (1, .72, .42)); sc = bpy.context.scene; camera(eye, aimv, 21 if shape == "tall" else 25, None); bpy.context.view_layer.update()


def ortho(w, h, H):
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h); c = camera((0, 0, 6), (0, .0001, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = H * max(w, h) / h; c.constraints.clear(); c.rotation_euler = (0, 0, 0); return c


def moon():
    """a small grey world of our own making: seas and craters pressed into a sphere, and the sun going round it"""
    world((0, 0, 0), 0); bpy.context.scene.render.film_transparent = True; n_ = 1300; rg = np.random.default_rng(4); bpy.ops.mesh.primitive_uv_sphere_add(segments=1100 if not TEST else 500, ring_count=550 if not TEST else 250, radius=1); o = bpy.context.active_object; bpy.ops.object.shade_smooth(); me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); h = np.zeros(len(P), np.float32)
    C_ = rg.normal(size=(n_, 3)); C_ /= np.linalg.norm(C_, axis=1)[:, None]; S = np.clip(.013 * rg.pareto(1.9, n_) + .013, 0, .105)
    for c, s in zip(C_, S):
        d = np.arccos(np.clip(P @ c, -1, 1)) / s; k = d < 2.2; q = d[k]; h[k] += s * .055 * (np.where(q < 1, q ** 4 - .9, 0) + .55 * np.exp(-((q - 1.02) / .20) ** 2))
    P *= (1 + h)[:, None]; me.vertices.foreach_set("co", P.ravel()); me.update()
    m, n, l, b = principled("moon", (.5, .5, .5), 1); b.inputs["Specular IOR Level"].default_value = 0; tc = n.new("ShaderNodeTexCoord"); z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 1.15; z.inputs["Detail"].default_value = 7; z.inputs["Roughness"].default_value = .55; mp = n.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (3.2, 1.4, .4); l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs[0], z.inputs["Vector"]); r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .44; r.color_ramp.elements[0].color = (.105, .10, .105, 1); r.color_ramp.elements[1].position = .56; r.color_ramp.elements[1].color = (.60, .57, .52, 1); l.new(z.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs[0], b.inputs["Base Color"]); z2 = n.new("ShaderNodeTexNoise"); z2.inputs["Scale"].default_value = 26; z2.inputs["Detail"].default_value = 9; l.new(tc.outputs["Object"], z2.inputs["Vector"]); bump_from(n, l, b, z2.outputs["Fac"], .5, .012); o.data.materials.append(m)
    d = bpy.data.lights.new("sun", "SUN"); d.energy = 7.5; d.angle = .009; d.color = (1, .95, .86); s = bpy.data.objects.new("sun", d); bpy.context.scene.collection.objects.link(s); d2 = bpy.data.lights.new("earth", "SUN"); d2.energy = .06; d2.color = (.6, .75, 1); e = bpy.data.objects.new("earth", d2); bpy.context.scene.collection.objects.link(e); ortho(420, 420, 2.1); dr = os.path.join(OUT, "moon"); os.makedirs(dr, exist_ok=True); bpy.context.scene.cycles.samples = 48
    for i in ((4, 9, 15) if TEST else range(30)):                                 # new: behind; full: over our shoulder. North is up, so it fills from the right
        a = 2 * math.pi * i / 30; s.rotation_euler = Vector((math.sin(a), 0, -math.cos(a))).normalized().to_track_quat("Z", "Y").to_euler(); render_still(os.path.join(dr, "%02d.png" % i))


def lamplight(k=1.0): world((.05, .07, .13), .5); area("lamp", (-1.6, 1.5, 2.2), (0, 0, 0), (.7, .7), 150 * k, (1, .74, .46)); area("night", (1.8, .6, 2.4), (0, 0, 0), (1.2, 1.2), 55 * k, (.55, .70, 1)); area("card", (0, 2.6, 1.2), (0, 0, 0), (2.4, .4), 40 * k, (1, .88, .72))


def chart():
    """an astrolabe: a throne and ring, a limb cut with degrees, and a dark plate for the page to draw their sky on"""
    bpy.context.scene.render.film_transparent = True; lamplight(); br = brass("br", (.88, .60, .27), .24); old = brass("old", (.60, .38, .16), .36); ink = principled("ink", (.05, .03, .015), .7)[0]; ring = rounded([(.80, .0), (1.0, .0), (1.0, .052), (.965, .060), (.83, .060), (.80, .048), (.80, .0)], .008); lathe("limb", ring, br, 360); lathe("lip", rounded([(.965, .055), (1.004, .055), (1.004, .074), (.965, .074), (.965, .055)], .006), br, 360); lathe("lip2", rounded([(.792, .05), (.826, .05), (.826, .070), (.792, .070), (.792, .05)], .006), old, 360)
    pl = principled("plate", (.006, .011, .030), .38)[0]; lathe("plate", [(0, .018), (.80, .018)], pl, 200)
    for k in range(360): a = k * math.pi / 180; q = .93 if k % 15 == 0 else .945 if k % 5 == 0 else .953; tube("tick", [(math.cos(a) * q, math.sin(a) * q, .0605), (math.cos(a) * .962, math.sin(a) * .962, .0605)], .0040 if k % 5 == 0 else .0022, ink)
    P = [(-.30, .97), (-.26, 1.02), (-.17, 1.03), (-.13, 1.09), (-.075, 1.10), (-.06, 1.16), (0, 1.185), (.06, 1.16), (.075, 1.10), (.13, 1.09), (.17, 1.03), (.26, 1.02), (.30, .97)]; n = len(P); mesh("throne", [(x, y, .008) for x, y in P] + [(x, y, .048) for x, y in P], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], br, None, False).modifiers.new("b", "BEVEL").width = .008
    tube("shackle", [(.05 * math.cos(a), 1.17 + .055 * math.sin(a), .05) for a in np.linspace(0, 2 * math.pi, 50)][:-1], .012, old, True); tube("ringtop", [(.15 * math.cos(a), 1.35 + .15 * math.sin(a), .03) for a in np.linspace(0, 2 * math.pi, 100)][:-1], .014, br, True); g = mesh("catch", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 1, 2, 3)], principled("c", (.1, .06, .03), .9)[0], None, False); g.is_shadow_catcher = True; c = ortho(1300, 1500, 2.72); c.location = (0, .235, 6); render_still(os.path.join(OUT, "chart.png"))


def eye():
    """what you put your eye to: a knurled focus ring in a brass collar, dark inside, with a hole where the sky will be"""
    bpy.context.scene.render.film_transparent = True; lamplight(1.1); br = brass("br", (.88, .60, .27), .22); old = brass("old", (.60, .38, .16), .34); bl = principled("black", (.008, .008, .010), .32)[0]; lathe("cup", rounded([(.665, -.30), (.70, -.02), (.715, .05), (.75, .065), (.775, .03), (.775, -.10), (.775, -.4)], .01), bl, 360); lathe("collar", rounded([(.775, -.10), (.775, .02), (.80, .035), (.835, .035), (.845, .02), (.845, -.12)], .006), br, 360)
    nk = 150; V, F = [], []; prof = [(.855, -.12), (.855, .005), (.865, .018), (.985, .018), (.997, .004), (.997, -.12)]
    for k in range(nk * 4):
        a = 2 * math.pi * k / (nk * 4); d = .008 * (1 if k % 4 in (1, 2) else 0)
        for i, (r, z) in enumerate(prof): V.append(((r + (d if i > 2 else 0)) * math.cos(a), (r + (d if i > 2 else 0)) * math.sin(a), z + (d * .6 if i in (2, 3) else 0)))
    M_, Q = nk * 4, len(prof)
    for k in range(M_):
        for i in range(Q - 1): F.append((k * Q + i, ((k + 1) % M_) * Q + i, ((k + 1) % M_) * Q + i + 1, k * Q + i + 1))
    mesh("knurl", V, F, old, None, False); ortho(1200, 1200, 2.06); render_still(os.path.join(OUT, "eye.png"))


def plate():
    """a brass nameplate on four screws, waiting for its words"""
    bpy.context.scene.render.film_transparent = True; lamplight(1.2); br = brass("br", (.88, .60, .27), .27); old = brass("old", (.60, .38, .16), .36); b = box("p", (1.8, .42, .03), (0, 0, .015), br, .012); b2 = box("p2", (1.68, .31, .006), (0, 0, .0315), old, .004); box("p3", (1.655, .285, .006), (0, 0, .0330), br, .004)
    for x in (-.862, .862):
        for y in (-.168, .168): lathe("screw", rounded([(0, .03), (.022, .03), (.022, .034), (.014, .039), (0, .040)], .002), old, 40).location = (x, y, 0)
    g = mesh("catch", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 1, 2, 3)], principled("c", (.1, .06, .03), .9)[0], None, False); g.is_shadow_catcher = True; ortho(1400, 400, .55); render_still(os.path.join(OUT, "plate.png"))


def desk(): lamplight(1.4); mesh("g", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], scanned("d", "dark_planks", 1.2, (.40, .32, .30), .7, .8, 1.2, (.35, .6), .5, .003), None, False); ortho(1200, 1200, 1.2); render_still(os.path.join(OUT, "desk.png"))


if __name__ == "__main__":
    reset(540, 960, 48) if TEST else reset(1080, 1920, 384); sc = bpy.context.scene; k = NAME.split("-")
    if k[0] in ("dome", "shut"):
        if k[-1] == "wide": sc.render.resolution_x, sc.render.resolution_y = (960, 540) if TEST else (1920, 1080)
        dome(k[-1], k[1] if k[0] == "shut" else ""); render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))
    else: {"moon": moon, "chart": chart, "eye": eye, "desk": desk, "plate": plate}[NAME]()
