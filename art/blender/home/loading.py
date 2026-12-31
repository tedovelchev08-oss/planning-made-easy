"""Three ideas for the loading screen, all in daylight.
  blender -b --python-use-system-env -P loading.py -- <rings|glasses|cake> <out> <tall|wide> <width> <samples> <first> <last> [step]
rings: her ring and his spin like coins and settle as the two O's of the wordmark.  glasses: two flutes fill, then touch.  cake: tier by tier."""
import math, os, re, sys
H_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H_, "..", d)) for d in ("invitations", "concepts", "materials")]
from new_ideas import rose_mesh, veined  # noqa: E402
from liquids import *  # noqa: E402,F403
from mathutils import Matrix, Vector  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]; WHAT, OUT, SHAPE = A[:3]; W, SPP, F0, F1 = map(int, A[3:7]); STEP = int(A[7]) if len(A) > 7 else 1
TALL = SHAPE == "tall"; N = 84; HH = round(W * (2.164 if TALL else .625) / 2) * 2; os.makedirs(OUT, exist_ok=True); sc = reset(W, HH, SPP); link = sc.collection.objects.link
sc.view_settings.look = "AgX - Punchy" if WHAT != "glasses" else "AgX - Medium High Contrast"
def lathe(name, P, m, segs=96, rib=0.0, ribs=0):
    P = np.array(P, float); t = np.linspace(0, 2 * np.pi, segs, endpoint=False); k = 1 + (rib * np.abs(np.sin(t * ribs / 2)) if ribs else 0 * t); V = np.stack([P[:, 0, None] * np.cos(t) * k, P[:, 0, None] * np.sin(t) * k, np.repeat(P[:, 1, None], segs, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(segs), indexing="ij"); j2 = (j + 1) % segs
    return mesh(name, V, np.stack([i * segs + j, i * segs + j2, (i + 1) * segs + j2, (i + 1) * segs + j], -1).reshape(-1, 4), m)
def rnd(r, h, b, n=8): a = np.linspace(0, np.pi / 2, n); return [(1e-4, 0), (r * .5, 0), (r - b - .006, 0), (r - b - .001, 0)] + [(r - b + b * math.sin(x), b - b * math.cos(x)) for x in a] + [(r - b + b * math.cos(x), h - b + b * math.sin(x)) for x in a] + [(1e-4, h)]
def plane(size, loc, rot, m): bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.scale = (*size, 1); o.data.materials.append(m); return o

def rings():
    world((1, .93, .84), .50); sc.view_settings.exposure = .55; pap = scanned("Paper", "Paper001", 2.2, tint=(1, .88, .70), sat=.6, val=1.15, rough=(.75, .9), bump=.5, depth=.012); plane((60, 60), (0, 0, 0), (0, 0, 0), pap); s = open(os.path.join(REPO, "public", "brand", "twofold-wordmark-on-light.svg")).read()
    ink = principled("Ink", (.012, .010, .009), .32)[0]; K = .001; X0 = {0: 0, 1: 0}; at = lambda x, y, low: Vector((((x - 4362) if low else (x - 1365)) * K, (350 - y) * K + (-.62 if low else .62), 0)) if TALL else Vector(((x - 2945) * K, (350 - y) * K, 0))
    for d in re.findall(r'<path d="([^"]+)" fill="#0F0E0D"', s):
        cu = bpy.data.curves.new("letter", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .010; cu.bevel_depth = .003; P, p = [], (0, 0); low = float(re.match(r"M([\d.]+)", d)[1]) > 2700
        for c, a in re.findall(r"([MHVLQZ])([^MHVLQZ]*)", d):
            v = [float(x) for x in re.findall(r"-?[\d.]+", a)]
            if c == "M": P.append([tuple(v)]); p = tuple(v)
            elif c in "HV": p = (v[0], p[1]) if c == "H" else (p[0], v[0]); P[-1].append(p)
            elif c == "L": p = tuple(v); P[-1].append(p)
            elif c == "Q":
                for i in range(0, len(v), 4): a0, a1, a2 = map(np.array, (p, v[i:i + 2], v[i + 2:i + 4])); P[-1] += [tuple((1 - t) ** 2 * a0 + 2 * t * (1 - t) * a1 + t * t * a2) for t in np.linspace(0, 1, 9)[1:]]; p = tuple(a2)
        for q in P:
            q = [x for i, x in enumerate(q) if i == 0 or math.dist(x, q[i - 1]) > .5]; q = q[:-1] if math.dist(q[0], q[-1]) < .5 else q; sp = cu.splines.new("POLY"); sp.points.add(len(q) - 1); sp.use_cyclic_u = True
            for i, (x, y) in enumerate(q): sp.points[i].co = (*at(x, y, low)[:2], .008, 1)
        o = bpy.data.objects.new("letter", cu); link(o); cu.materials.append(ink)
    gold = principled("Gold", (.95, .62, .26), .10, 1.0)[0]; ice = clear("Ice", 2.1); fps = 28
    for k, (x, r, w, deep, low, wait, side) in enumerate(((2200, .3272, .0456, .10, False, 0, -1), (3927, .3164, .0673, .13, True, 10, 1))):
        bz = .016; prof = [(r + sx * (w / 2 - bz) + bz * math.cos(a), sz * (deep / 2 - bz) + bz * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 6))]; o = lathe("ring", prof + prof[:1], gold, 200); o.data.materials[0] = gold
        if k == 0:
            g = lathe("stone", [(1e-4, 0), (.063, .078), (.063, .086), (.038, .116), (1e-4, .116)], ice, 8); [setattr(f, "use_smooth", False) for f in g.data.polygons]; g.parent = o; g.matrix_parent_inverse = Matrix(); g.location = (0, r + .030, 0); g.rotation_euler = (-math.pi / 2, 0, 0)
            for a in (45, 135, 225, 315):
                a = math.radians(a); bpy.ops.mesh.primitive_cylinder_add(radius=.007, depth=.115, vertices=16); c = bpy.context.active_object; c.data.materials.append(gold); c.parent = o; c.location = (.040 * math.cos(a), r + .072, .040 * math.sin(a)); c.rotation_euler = (math.pi / 2, 0, 0); c.rotation_euler = Vector((math.cos(a) * .5, 1, math.sin(a) * .5)).to_track_quat("Z", "X").to_euler()
        home = at(x, 350, low); o.rotation_mode = "QUATERNION"; tt = np.arange(N + 1) / N; u = np.clip((np.arange(N + 1) - wait - 22) / 40, 0, 1); tilt = np.radians(86) * (1 - u ** 1.7) * (1 - u * .15); tilt[u >= 1] = 0; rate = (1.15 + 2.4 * u ** 2) * 2 * np.pi / fps * 1.0; phi = np.cumsum(rate) * -side; dphi = np.diff(phi, prepend=phi[0]); psi = -np.cumsum(np.cos(tilt) * dphi); end = int(np.argmax(u >= 1)); psi -= phi[end] + psi[end]; phi[end:] = phi[end]; psi[end:] = -phi[end]
        for f in range(N + 1):
            a = tilt[f]; m = Matrix.Rotation(phi[f], 4, "Z") @ Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(psi[f], 4, "Z"); q = m.to_quaternion(); go = ease_out((f - wait + 6) / 44); far = side * (2.6 if TALL else 4.4); rr = r + w / 2
            if f and q.dot(old) < 0: q.negate()
            old = q.copy(); o.rotation_quaternion = q; o.location = home + Vector((far * (1 - go), (.5 if k else -.35) * (1 - go), rr * math.sin(a) + deep / 2 * math.cos(a) + .001)); o.keyframe_insert("rotation_quaternion", frame=f); o.keyframe_insert("location", frame=f)
    sun("Sun", 142, 34, 8.5, .9, (1, .84, .64)); d = sun_dir(142, 34); bar = principled("bar", (.1, .1, .1), 1)[0]                        # a window's glazing bars, out of the picture
    for i in range(-3, 4):
        for rot, off in ((0, Vector((0, i * 2.1, 0))), (90, Vector((i * 2.1, 0, 0)))): p = plane((40, .16), d * 9 + off, (0, 0, math.radians(rot + 24)), bar); p.visible_camera = False; p.visible_glossy = False
    area("Shine", (0, 6, 7), (0, 0, 0), (9, 2), 520, (1, .97, .92)); camera((0, -.0001, 12), (0, 0, 0), 36 * 12 / (3.75 if TALL else 7.9)); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45
    return lambda f: sc.frame_set(f)

def glasses():
    sc.render.use_persistent_data = False; sc.cycles.max_bounces = 22; sc.cycles.transmission_bounces = 18; sc.cycles.transparent_max_bounces = 16; studio("studio_small_03", .9, 0, (1, 1, 1), .2); w = bpy.data.materials.new("sky"); w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear(); tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); rp = n.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position, e[1].position = .10, .66; e[0].color = (1.0, .62, .42, 1); e[1].color = (.36, .62, .90, 1); q = e.new(.34); q.color = (1.0, .84, .62, 1); em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.7; out = n.new("ShaderNodeOutputMaterial"); l.new(tc.outputs["UV"], sp.inputs[0]); l.new(sp.outputs[1], rp.inputs[0]); l.new(rp.outputs[0], em.inputs[0]); l.new(em.outputs[0], out.inputs[0]); plane((3.2, 1.0), (0, .9, .32), (math.pi / 2, 0, 0), w)
    ground(principled("Table", (.86, .70, .55), .16)[0], 1.7)
    outer = [(.0002, 0), (.0275, 0), (.028, .0012), (.011, .0045), (.0042, .012), (.0034, .03), (.0034, .085), (.006, .098), (.016, .112), (.0245, .135), (.0290, .17), (.0288, .205), (.0262, .245)]; inner = [(.0254, .2455), (.0278, .205), (.0280, .17), (.0235, .136), (.0148, .1145), (.0002, .104)]; gl, wine, air = crystal("FluteGlass"), champagne(), clear("Bubble", 1 / 1.34); ir, iz = curve(inner, 300); wall = lambda z: np.interp(z, iz[::-1], ir[::-1]); fl = [turned("Flute", *curve(outer + inner, 420), gl, 128) for _ in (0, 1)]; foam = bpy.data.materials.new("Foam"); foam.use_nodes = True; nt = foam.node_tree; fb = nt.nodes["Principled BSDF"]; put(fb, Base_Color=(1, .95, .85, 1), Roughness=.35, Emission_Color=(1, .90, .74, 1), Emission_Strength=.35, Subsurface_Weight=.4)
    area("Sun", (-.7, .5, .8), (0, 0, .12), (.15, .15), 16, (1, .90, .76)); area("L", (-.4, 0, .25), (0, 0, .16), (.05, .5), 2.5, (1, .97, .92)); camera((0, -1.05, .235), (0, 0, .150 if TALL else .150), 36 * 1.05 / (.185 if TALL else .52), 11); junk = []
    def at(f):
        for o in junk: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        junk.clear()
        for k in (0, 1):
            u = ease_io((f - 5 - 7 * k) / 48) * .55 + min(max((f - 5 - 7 * k) / 48, 0), 1) * .45; fill = .1062 + (.212 - .1062) * u; keep = iz <= fill; x = (-1, 1)[k] * (.0296 + .012 * (1 - ease_io((f - 62) / 9))); fl[k].location.x = x
            lr, lz = ir[keep] + .00012, iz[keep]; top = np.linspace(0, lr[0], 24); o = turned("Wine", np.r_[top, lr[1:]][::-1], np.r_[np.full(24, fill), lz[1:]][::-1], wine, 128); o.location.x = x; junk.append(o); rng = np.random.default_rng(7 + k); c, rad = [], []
            for _ in range(24):
                a, z0, q, sh = rng.uniform(0, 6.28), rng.uniform(.106, .135), rng.uniform(.05, .8), rng.uniform()
                for i in range(18):
                    s = ((i + sh) / 18 + f / 40) % 1; z = z0 + (fill - z0) * s ** 1.25
                    if z0 < fill - .003 and z < fill - .0012: R_ = wall(z) - .0012; c.append((q * R_ * math.cos(a), q * R_ * math.sin(a), z)); rad.append(.00016 + .00034 * s)
            if c: o = spheres("Bubbles", c, rad, air, 2); o.location.x = x; junk.append(o)
            pour = 0 < u < 1; head = .0055 * (1 if pour else max(0, 1 - (f - 53 - 7 * k) / 14)); c, rad = [], []
            if u > .01:
                for _ in range(900 if head > 0 else 420): rr = rng.uniform(.0004, .0011); z = fill + rng.uniform(0, 1) * head; R_ = (wall(z) - rr) * (math.sqrt(rng.uniform()) if head > .0004 and rng.uniform() < .8 else 1 - abs(rng.normal(0, .05))); a = rng.uniform(0, 6.28); c.append((R_ * math.cos(a), R_ * math.sin(a), z)); rad.append(rr)
                o = spheres("Foam", c, rad, foam, 2); o.location.x = x; junk.append(o)
            if pour: zz = np.linspace(fill, .60, 90); o = turned("Pour", .0021 + .0005 * np.sin(zz * 170 + f * 1.7), zz, wine, 24); o.location.x = x + .004; junk.append(o)
    return at

def cake():
    world((.80, .89, 1), 1.0); sc.view_settings.exposure = .45; wl = plaster("Wall", (.27, .52, .72), (.30, .56, .76)); plane((8, 5), (0, 1.0, 1.5), (math.pi / 2, 0, 0), wl); plane((8, 3), (0, 0, 0), (0, 0, 0), principled("Table", (.90, .80, .69), .22)[0]); gold = principled("Gold", (.93, .62, .28), .2, 1)[0]; ice = principled("Icing", (.93, .85, .74), .42)[0]; b = ice.node_tree.nodes["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = .25; b.inputs["Subsurface Radius"].default_value = (.02, .014, .01); blush = principled("Blush", (.90, .62, .55), .42)[0]
    lathe("stand", [(1e-4, 0), (.10, 0), (.10, .008), (.05, .02), (.022, .05), (.020, .09), (.05, .118), (.205, .128), (.212, .134), (.212, .142), (1e-4, .142)], gold, 160); T = ((.172, .115), (.130, .110), (.092, .100), (.058, .085)); z = .142; parts = []; bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1); pm = bpy.context.active_object.data; [setattr(f, "use_smooth", True) for f in pm.polygons]; pm.materials.append(ice); bpy.data.objects.remove(bpy.context.active_object); q = np.random.default_rng(4)
    for i, (r, h) in enumerate(T):
        e = bpy.data.objects.new("tier", None); link(e); rib = i % 2; o = lathe("cake", rnd(r, h, .009), blush if rib else ice, 720 if rib else 160, .030 if rib else 0, round(r * 2 * math.pi / .0155) if rib else 0); o.parent = e
        for zz, rad in ((.006, .0068), (h - .001, .0042)):
            m = round(2 * math.pi * r / (rad * 1.9)); R = r * (1.022 if rib else 1) - (0 if zz < .01 else .004)
            for a in np.linspace(0, 2 * math.pi, m, endpoint=False): p = bpy.data.objects.new("pearl", pm); link(p); p.parent = e; p.scale = (rad,) * 3; p.location = (R * math.cos(a), R * math.sin(a), zz)
        if not rib: g = lathe("band", [(r + .0012, .018), (r + .0026, .020), (r + .0026, .026), (r + .0012, .028)], gold, 160); g.parent = e
        parts.append((e, z)); z += h
    me = [rose_mesh(a, o, 60 + a, .03) for a, o in ((26, .85), (30, 1.0), (16, .55))]; col = [veined("rose%d" % i, *c, k=.25) for i, c in enumerate((((.62, .20, .20), (.92, .52, .48), (.98, .76, .70)), ((.75, .50, .35), (.95, .82, .70), (.99, .93, .85)), ((.55, .08, .12), (.80, .22, .26), (.92, .42, .42))))]; lf = principled("Leaf", (.10, .22, .07), .45)[0]; lf.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .1; R = []; z = .142; tiers = []
    for r, h in T: tiers.append((z, r, h)); z += h
    def rose(at, d, s, when, i, j): o = bpy.data.objects.new("rose", me[i].copy()); link(o); o.data.materials.append(col[j]); o.location = at; o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); R.append((o, s, when))
    def leaf(at, d, s, when): V = [(0, 0, 0)] + [(s * t, sx * s * .26 * math.sin(math.pi * t ** .8), -.25 * s * t * t + abs(sx) * .05 * s) for t in np.linspace(.12, .92, 9) for sx in (-1, 0, 1)] + [(s, 0, -.25 * s)]; F = [(0, 1, 2), (0, 2, 3)] + [(1 + 3 * a + b_, 4 + 3 * a + b_, 5 + 3 * a + b_, 2 + 3 * a + b_) for a in range(8) for b_ in (0, 1)] + [(25, 28, 26), (26, 28, 27)]; o = mesh("leaf", np.array(V, float), F, lf); o.location = at; o.rotation_euler = Vector(d).to_track_quat("X", "Z").to_euler(); R.append((o, 1.0, when))
    for i, (a0, n) in enumerate(((-1.05, 5), (-2.25, 4), (-.95, 3))):                                        # a cluster on each ledge, winding round the cake
        z1, r1, _ = tiers[i + 1]; r0 = tiers[i][1]
        for j in range(n): a = a0 + (j - (n - 1) / 2) * (.30 + .09 * i); s = (.062, .056, .046)[i] * (1 - .13 * abs(j - (n - 1) / 2)) * q.uniform(.95, 1.08); p = (r1 + (r0 - r1) * .62); d = (math.cos(a) * .8, math.sin(a) * .8 - .15, .75); rose((p * math.cos(a), p * math.sin(a), z1 + s * .10), d, s, 52 + 3 * i + 1.5 * j, int(q.integers(3)), int(q.integers(3)))
        for s_ in (-1, 1): a = a0 + s_ * ((n - 1) / 2 + .75) * (.30 + .09 * i); leaf((p * math.cos(a - s_ * .10), p * math.sin(a - s_ * .10), z1 + .006), (-math.sin(a) * s_ + math.cos(a) * .3, math.cos(a) * s_ + math.sin(a) * .3, .75), .062 - .007 * i, 53 + 3 * i)
    rose((0, 0, z + .004), (.1, -.35, 1), .078, 64, 1, 0); rose((-.036, -.012, z + .002), (-.8, -.5, .7), .046, 66, 0, 1); rose((.036, -.016, z), (.8, -.6, .6), .042, 67, 2, 2)
    sun("Sun", 218, 38, 6.2, 1.0, (1, .87, .70)); area("Fill", (1.2, -1.2, 1.0), (0, 0, .35), (1, 1), 9, (.85, .92, 1)); camera((0, -2.6, .62), (0, 0, .345 if TALL else .335), 36 * 2.6 / (.52 if TALL else 1.12), 5.6)
    for a, k in ((-.9, 0), (-.35, 1), (.4, 0)): pass
    def at(f):
        for i, (e, z) in enumerate(parts):
            t = (f - 2 - 12 * i) / 13; fall = min(max(t, 0), 1); up = .62 * (1 - fall ** 2) if t < 1 else 0; sq = 0 if t < 1 else .07 * math.exp(-(t - 1) * 5.5) * math.cos((t - 1) * 15); e.location = (0, 0, z + up - 0); e.scale = (1 + sq * .5, 1 + sq * .5, 1 - sq); vis = t > 0 or i == 0 and t > 0
            for c in e.children: c.hide_render = not vis
        for o, s, w in R: t = min(max((f - w) / 9, 0), 1); k = 0 if t == 0 else 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2; o.hide_render = t == 0; o.scale = (max(s * k, 1e-4),) * 3
    return at

at = {"rings": rings, "glasses": glasses, "cake": cake}[WHAT](); sc.camera.data.sensor_fit = "HORIZONTAL"
for f in range(F0, F1 + 1, STEP):
    p = os.path.join(OUT, "%s-%s-%03d.png" % (WHAT, SHAPE, f))
    if os.path.exists(p): continue
    at(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("ALL DONE")
