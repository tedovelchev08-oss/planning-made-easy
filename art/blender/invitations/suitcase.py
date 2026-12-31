"""Riviera: a suitcase opens on a terrace above the sea, the poster of the place pasted inside its lid. The names are set by the page
on the poster's empty band, so <scene>.json says where the band lands. Nothing here carries a name or a date.
  blender -b --python-use-system-env -P suitcase.py -- <scene> <out dir> [test] [still] [f=a-b]
scenes: open-tall | open-wide   the lid goes up (film; its last frame is the still)      end-tall | end-wide   two cases on the wall at the end of the day
        case-olive | case-oxblood | case-tan | case-navy   one shut case from the front      tag   a luggage label      table   the stone, one repeat      art   the poster itself"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
from next_six import Matrix_
from bpy_extras.object_utils import world_to_camera_view as wcv
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; FR = next((a[2:] for a in ARGS if a.startswith("f=")), None); N = 66; ONLY = "still" in ARGS; T = mathutils.Matrix.Translation
INK = dict(sky=(126, 196, 200), pale=(196, 226, 214), sun=(252, 206, 94), sea=(18, 98, 124), mid=(40, 128, 146), foam=(238, 232, 208), coral=(228, 88, 68), brick=(176, 66, 46), cream=(250, 238, 212), pine=(26, 78, 70), dark=(16, 56, 66), rose=(240, 158, 132), ochre=(240, 176, 88), hill=(88, 148, 142))


def art(W=2800, H=2100):
    """a travel poster of the 1960s in flat inks, with an empty band for the names"""
    q = np.random.default_rng(11); im = Image.new("RGB", (W, H), INK["sky"]); d = ImageDraw.Draw(im); I = INK; hz = H * .47; cx, cy = W * .33, H * .27
    for r, c in ((.30, (140, 203, 203)), (.235, (160, 212, 204)), (.175, (188, 222, 202))): d.ellipse((cx - H * r, cy - H * r, cx + H * r, cy + H * r), fill=c)
    d.ellipse((cx - H * .118, cy - H * .118, cx + H * .118, cy + H * .118), fill=I["sun"])
    d.polygon([(0, hz)] + [(x, hz - H * (.055 + .040 * math.sin(x / W * 7 + 1) + .02 * math.sin(x / W * 17))) for x in range(0, W + 1, 20)] + [(W, hz)], fill=(120, 172, 168)); d.rectangle((0, hz, W, H), fill=I["sea"])
    for k in range(15):
        y = hz + H * (.018 + .021 * k); c = (I["mid"], (74, 156, 164), (120, 188, 184))[k % 3]
        for _ in range(5): x, w = q.uniform(-.1, 1) * W, q.uniform(.10, .30) * W; d.polygon([(x + w * t, y + 5 * math.sin(t * 20)) for t in np.linspace(0, 1, 40)] + [(x + w * (1 - t), y + H * (.0045 + .0012 * k ** .5) * math.sin(math.pi * t) + 5 * math.sin((1 - t) * 20)) for t in np.linspace(0, 1, 40)], fill=c)
    for k in range(20): x = cx + q.normal(0, .045) * W; y = hz + H * (.01 + .015 * k); w = W * (.012 + .0022 * k); d.rounded_rectangle((x - w, y, x + w, y + H * .006), 6, fill=(250, 220, 140))
    top = lambda x: hz + H * .10 - H * .44 * max(0, (x / W - .53) / .47) ** .62                                  # the hill the town climbs
    d.polygon([(W * .53, hz + H * .13)] + [(x, top(x)) for x in range(int(W * .53), W + 20, 20)] + [(W, hz + H * .15)], fill=I["hill"]); wall = [I["coral"], I["cream"], I["rose"], I["ochre"], (246, 218, 170), (232, 120, 88), (252, 244, 226)]
    for row in range(6):
        for i in range(12):
            x = W * (.565 + .040 * i + .013 * (row % 2)) + q.uniform(-8, 8); base = top(x) + H * (.045 + .068 * row); base = min(base, hz + H * .105); w, h = W * q.uniform(.034, .046), H * q.uniform(.070, .105)
            if x > W - 10 or base - h < top(x) - H * .02 or base < top(x) + H * .035: continue
            c = wall[int(q.integers(len(wall)))]; d.rectangle((x, base - h, x + w, base), fill=c); d.rectangle((x + w * .80, base - h, x + w, base), fill=tuple(int(v * .84) for v in c)); d.polygon([(x - 8, base - h + 2), (x + w * .3, base - h - H * .020), (x + w * .8, base - h - H * .020), (x + w + 8, base - h + 2)], fill=I["brick"])
            for a in range(3):
                for b in range(2): X, Y = x + w * (.14 + .32 * b), base - h + H * (.014 + .028 * a); d.rectangle((X, Y, X + W * .0052, Y + H * .015), fill=I["dark"] if (a + b + i) % 4 else I["sea"])
    x = W * .755; b = top(x) + H * .06; d.rectangle((x, b - H * .19, x + W * .026, b), fill=I["cream"]); d.rectangle((x + W * .019, b - H * .19, x + W * .026, b), fill=(222, 206, 176)); d.polygon([(x - 8, b - H * .19), (x + W * .013, b - H * .245), (x + W * .026 + 8, b - H * .19)], fill=I["brick"]); d.ellipse((x + W * .006, b - H * .172, x + W * .017, b - H * .150), fill=I["dark"])
    for x, h in ((.60, .10), (.665, .13), (.86, .15), (.945, .12), (.90, .11)): X = W * x; Y = top(X) + H * .03; d.polygon([(X - W * .010, Y), (X - W * .008, Y - H * h * .6), (X, Y - H * h), (X + W * .008, Y - H * h * .6), (X + W * .010, Y)], fill=I["pine"])
    d.polygon([(W * .52, hz + H * .150), (W, hz + H * .118), (W, hz + H * .165), (W * .52, hz + H * .165)], fill=I["cream"]); d.rectangle((W * .52, hz + H * .158, W, hz + H * .172), fill=(214, 196, 164))      # the quay
    def boat(x, y, s, sail, jib):
        d.polygon([(x - s * .52, y), (x + s * .56, y), (x + s * .42, y + s * .16), (x - s * .36, y + s * .16)], fill=I["cream"]); d.polygon([(x - s * .50, y + s * .04), (x + s * .54, y + s * .04), (x + s * .52, y + s * .07), (x - s * .47, y + s * .07)], fill=I["coral"]); d.rectangle((x - s * .008, y - s * 1.18, x + s * .008, y), fill=I["dark"]); d.polygon([(x + s * .03, y - s * .06), (x + s * .03, y - s * 1.14), (x + s * .52, y - s * .06)], fill=sail); d.polygon([(x - s * .03, y - s * .06), (x - s * .03, y - s * .96), (x - s * .42, y - s * .06)], fill=jib)
        for k in range(3): d.rounded_rectangle((x - s * (.44 - .1 * k), y + s * (.20 + .06 * k), x + s * (.46 - .12 * k), y + s * (.225 + .06 * k)), 5, fill=I["cream"])
    boat(W * .155, hz + H * .16, H * .185, I["cream"], I["coral"]); boat(W * .435, hz + H * .055, H * .072, I["coral"], I["cream"])
    for k in range(9): a = math.radians(4 + k * 11); L = H * q.uniform(.30, .40); P = [(W * .985 - L * t * math.cos(a) * 1.15, -H * .035 + L * t * math.sin(a) * .62 + H * .02 * t * t) for t in np.linspace(0, 1, 20)]; d.line(P, fill=I["brick"], width=9); [d.line([p, (p[0] + math.cos(g) * H * .030, p[1] + math.sin(g) * H * .030)], fill=I["pine"], width=7) for p in P[2:] for g in q.uniform(0, 6.28, 13)]      # a pine leans in
    d.rectangle((0, H * .715, W, H), fill=I["coral"]); d.rectangle((0, H * .715, W, H * .724), fill=I["cream"]); im = im.resize((W // 2, H // 2), Image.LANCZOS); w, h = im.size; b = round(w * .024); fr = Image.new("RGB", (w, h), I["cream"]); fr.paste(im.resize((w - 2 * b, h - 2 * b), Image.LANCZOS), (b, b))
    a = np.asarray(fr, np.float32); a *= (1 + .05 * smooth_noise((h, w), 1.1, 2) + .03 * smooth_noise((h, w), 60, 3))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


BAND = [(.05, .745), (.95, .745), (.95, .945), (.05, .945)]                                                     # the poster's empty band, from its top left corner


def paint(o, col):
    """the same case in another leather"""
    for s in o.material_slots:
        m = s.material; n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); src = b.inputs["Base Color"].links[0].from_socket
        hs = n.new("ShaderNodeSeparateColor"); hs.mode = "HSV"; l.new(src, hs.inputs[0]); r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .125; r.inputs["From Max"].default_value = .155; l.new(hs.outputs[0], r.inputs["Value"])      # only what is green: the brass and the handle keep theirs
        k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 3.6; l.new(hs.outputs[2], k.inputs[0]); c = n.new("ShaderNodeMix"); c.data_type = "RGBA"; c.blend_type = "MULTIPLY"; c.inputs["Factor"].default_value = 1; c.inputs["A"].default_value = (*col, 1); l.new(k.outputs[0], c.inputs["B"]); x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; l.new(r.outputs[0], x.inputs["Factor"]); l.new(src, x.inputs["A"]); l.new(c.outputs["Result"], x.inputs["B"]); l.new(x.outputs["Result"], b.inputs["Base Color"])


def case(at=(0, .30, .131), turn=0.0, col=None):
    """the scanned suitcase lying on its back; returns lid(angle): 0 is shut"""
    e, g = load("vintage_suitcase", (0, 0, 0), (0, 0, 0), 1.0, ["suitcase_01"]); H = T(at) @ Matrix_(turn, "Z"); R = Matrix_(180, "Z") @ Matrix_(-90, "X") @ T((-.458, 0, 0)); bpy.context.view_layer.update(); tops = []
    for k, o in g.items():
        w = o.matrix_world.copy(); o.parent = None; o.matrix_world = H @ R @ w
        if col: paint(o, col)
        if k.endswith("top"): tops.append((o, w))
    def lid(deg):
        for o, w in tops: o.matrix_world = H @ Matrix_(-deg, "X") @ R @ w
        return H @ Matrix_(-deg, "X")
    return lid


def boater(at, rot):
    """a straw boater: a plait wound round and round, and a ribbon"""
    m, n, l, b = principled("straw", (.80, .58, .30), .62); tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], s.inputs[0])
    def ma(op, a, c=0.0):
        q = n.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, c)): (l.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v))
        return q.outputs[0]
    rad = ma("SQRT", ma("ADD", ma("MULTIPLY", s.outputs[0], s.outputs[0]), ma("MULTIPLY", s.outputs[1], s.outputs[1]))); an = ma("ARCTAN2", s.outputs[1], s.outputs[0]); run = ma("ADD", ma("MULTIPLY", ma("ADD", rad, ma("MULTIPLY", s.outputs[2], -1.0)), 820.0), an); ring = ma("ABSOLUTE", ma("SINE", run)); tw = ma("ABSOLUTE", ma("SINE", ma("ADD", ma("MULTIPLY", an, 150.0), ma("MULTIPLY", ring, 2.2)))); hgt = ma("ADD", ma("MULTIPLY", ring, .7), ma("MULTIPLY", tw, .35)); bump_from(n, l, b, hgt, .9, .0016)
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.36, .21, .08, 1); cr.color_ramp.elements[1].color = (.90, .70, .40, 1); cr.color_ramp.elements[1].position = .7; l.new(hgt, cr.inputs[0]); l.new(cr.outputs[0], b.inputs["Base Color"])
    h = lathe("hat", rounded([(.0001, .078), (.080, .078), (.088, .070), (.089, .008), (.096, .003), (.150, .001), (.152, 0), (.150, -.002), (.094, -.001), (.086, .006), (.084, .066), (.0001, .074)], .004), m, 200); rb = lathe("ribbon", rounded([(.0885, .010), (.0905, .011), (.0903, .036), (.0880, .037)], .0006), principled("rb", (.015, .05, .10), .55)[0], 200)
    M = T(at) @ mathutils.Euler([math.radians(v) for v in rot]).to_matrix().to_4x4()
    for o in (h, rb): o.matrix_world = M


def parasol(at, r, tilt):
    """the edge of a striped sunshade, its valance scalloped"""
    a, c = principled("ps1", (.90, .84, .70), .85)[0], principled("ps2", (.80, .16, .09), .85)[0]; V, F, G, k, seg = [], [], [], 16, 12
    for i in range(k):
        for j in range(seg):
            i0 = len(V)
            for q in (j, j + 1):
                th = (i + q / seg) * 2 * math.pi / k; sag = 1 - .035 * math.sin(math.pi * q / seg)
                for u in (0.0, .34, .68, 1.0): V.append((r * sag * u * math.cos(th), r * sag * u * math.sin(th), -.42 * r * u ** 1.35))
                V.append((r * sag * 1.004 * math.cos(th), r * sag * 1.004 * math.sin(th), -.42 * r - .055 - .045 * math.sin(math.pi * q / seg)))
            for u in range(4): F.append((i0 + u, i0 + u + 1, i0 + u + 6, i0 + u + 5)); G.append(i % 2)
    o = mesh("parasol", V, F, a, None, False); o.data.materials.append(c)
    for p, m in zip(o.data.polygons, G): p.material_index = m
    for m in (a, c):
        n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeBsdfTranslucent"); t.inputs["Color"].default_value = b.inputs["Base Color"].default_value; x = n.new("ShaderNodeMixShader"); x.inputs["Fac"].default_value = .45; l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"])
    o.location = at; o.rotation_euler = [math.radians(v) for v in tilt]


def headland(col, side=1):
    """the far side of the bay, blue with distance"""
    for k, (y, h, c) in enumerate(((5200, 250, .62), (3400, 150, 1.0))):
        m = bpy.data.materials.new("far%d" % k); m.use_nodes = True; n = m.node_tree.nodes; b = n["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Emission Color"].default_value = (*(v * (1.18 if k == 0 else 1) for v in col), 1); b.inputs["Emission Strength"].default_value = 1; X = np.linspace(-6000, 6000, 260); V, F = [], []
        for x in X: q = side * x / 6000; V += [(x, y, -40), (x, y, -28 + h * (.16 + .84 * max(0, q * (.8 if k else 1.0) + (.05 if k else .55)) ** 1.5) * (1 + .16 * math.sin(x * .0031 + k) + .07 * math.sin(x * .011 + 2)))]
        for i in range(len(X) - 1): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        mesh("far%d" % k, V, F, m, None, False)


def opened(kind):
    day(float(os.environ.get("TURN", 32)), .60, (.90, 1.0, 1.10)); headland((.20, .33, .46)); sun("sun", 212, 38, 7.2, .5, (1, .86, .66)); terrace(1.7, -.06, .10); st = scanned("stone", "Travertine009", 1.0, (1, .93, .82), .9, 1.0, 1.1, (.4, .65), .4, .002); box("table", (3.6, 1.9, .06), (0, 0, -.03), st, .012)
    lid = case(); lin = stripes((.90, .80, .60), (.74, .42, .26), 7.5); box("bed", (.655, .50, .02), (0, .025, .060), lin, .004); lining = box("lining", (.64, .50, .006), (0, 0, 0), lin, .003); im = art(); PW, PH = .588, .441; po = card("poster", PW, PH, .0008, printed("poster", picture("poster", im), (PW, PH), None, (.5, .7), .12, .10, 1800), .0002)
    cloth("shirt", (-.17, .10, .072), (.28, .30), .032, scanned("wl", "rough_linen", .28, (.98, .96, .90), .6, 1.15, 1, (.8, .95), .5, .0012), 3); cloth("stripe", (.17, .12, .072), (.29, .27), .030, stripes((.96, .93, .85), (.11, .29, .42)), 9); load("Camera_01", (-.17, .03, .104), (0, 0, 205), .92); boater((.165, -.055, .106), (7, -5, 20))
    dust((-.8, .8, -.7, .1), 0, 160, (.0002, .0006)); area("bounce", (-.9, -1.2, .9), (0, 0, .15), (1, 1), 10, (1, .93, .84)); r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990); parasol((-1.02, 1.95, 1.52), 1.2, (5, 4, 6)); cam = camera((.10, -2.05, .78), (0, .1, .285), 47, 5.6, 2.1)
    else: parasol((-.34, 1.9, 1.50), 1.15, (5, 3, 9)); cam = camera((.03, -1.86, .80), (0, .02, .315), 57, 5.6, 1.9)
    cam.data.clip_end = 20000; END = 101
    def at(deg): M = lid(deg); lining.matrix_world = M @ T((0, -.27, .028)); po.matrix_world = M @ T((0, -.27, .0235)) @ Matrix_(180, "X"); return M
    M = at(END); bpy.context.view_layer.update(); f = lambda p: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(wcv(bpy.context.scene, cam, po.matrix_world @ Vector(((p[0] - .5) * PW, (.5 - p[1]) * PH, .001)))); json.dump({"band": [f(p) for p in BAND], "poster": [f(p) for p in ((0, 0), (1, 0), (1, 1), (0, 1))]}, open(os.path.join(OUT, NAME + ".json"), "w"))
    if TEST or ONLY: at(float(os.environ.get("DEG", END))); F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, .35); return
    D = os.path.join(OUT, NAME); os.makedirs(D, exist_ok=True); lo, hi = (int(v) for v in FR.split("-")) if FR else (0, N); bpy.context.scene.cycles.samples = 110
    for i in range(lo, hi):
        t = min(1, max(0, (i - 5) / 50)); e = t * t * (3 - 2 * t); back = 0 if t < 1 else 1.6 * math.exp(-(i - 55) * .42) * math.sin((i - 55) * .95); at(END * (e ** 1.15) + back); F = os.path.join(D, "%03d.jpg" % i)      # up, and one small rock as it comes to rest
        if os.path.exists(F): continue
        G = os.path.join(D, "f.png"); render_still(G); soften(G, .35); Image.open(G).convert("RGB").save(F, quality=95)


def end(kind):
    """both cases shut, on the terrace wall, and the sun nearly in the sea"""
    day(float(os.environ.get("TURN", 270)), .52, (1, .84, .76), 6.0, "qwantani_dusk_2_puresky"); headland((.16, .13, .22), -1); sun("sun", 75, 9, 5.5, 1.0, (1, .52, .26)); st = scanned("stone", "Travertine009", 1.0, (1, .90, .78), .9, 1.0, 1.1, (.4, .65), .4, .002); box("table", (6, 1.0, .10), (0, 0, -.05), st, .016)
    case((-.12, .22, .131), 6); case((-.06, .20, .131 + .183), -7, (.42, .06, .045)); boater((.05, .10, .418), (0, 4, 30)); area("bounce", (.2, -2.0, 1.0), (0, 0, .15), (1.6, 1.2), 34, (1, .80, .66)); r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990); cam = camera((.0, -2.7, .55), (-.62, .1, .42), 42, 5.6, 2.6)
    else: cam = camera((.0, -2.5, .62), (0, .1, .62), 45, 5.6, 2.5)
    cam.data.clip_end = 20000; F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, .5)


def shut(col):
    """one shut case from the front, for the pile"""
    sky("spiaggia_di_mondello", .5, 32, False); sun("sun", 212, 42, 4.6, .9, (1, .88, .70)); area("fill", (.8, -2, .6), (0, 0, .1), (1.4, 1), 14, (1, .95, .9)); r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (600, 188) if TEST else (1500, 470); case((0, .30, .131), 0, dict(olive=None, oxblood=(.40, .045, .035), tan=(.60, .30, .11), navy=(.035, .075, .16))[col])
    cam = camera((0, -4.2, .62), (0, 0, .112), 146, None); render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))


def tag():
    """a manila label with a bound eye and its string, waiting for a name"""
    sky("spiaggia_di_mondello", .5, 32, False); sun("sun", 215, 40, 4.6, 1.2, (1, .9, .74)); r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (600, 300) if TEST else (1400, 700); g = mesh("catch", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], principled("c", (.6, .5, .4), .9)[0], None, False); g.is_shadow_catcher = True
    w, h, c = .62, .30, .075; P = [(-w + .62 + c - .31, -h / 2)]; X0, X1 = -.36, .30; P = [(X0 + c, -h / 2), (X1, -h / 2), (X1, h / 2), (X0 + c, h / 2), (X0, h / 2 - c), (X0, -h / 2 + c)]; Z = .003; V = [(x, y, z) for z in (Z, Z + .003) for x, y in P]; F = [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
    o = mesh("tag", V, F, scanned("manila", "Paper003", .5, (.86, .60, .32), .9, 1.1, 1, (.7, .9), .5, .0008), None, False); b = o.modifiers.new("b", "BEVEL"); b.width = .0012; b.segments = 3; eye = lathe("eye", rounded([(.014, .0), (.034, .0), (.036, .002), (.033, .0045), (.015, .0045)], .001), principled("eye", (.55, .08, .05), .6)[0], 90); eye.location = (X0 + .062, 0, Z + .0025); lathe("hole", [(.0001, .0), (.0142, .0)], principled("hole", (.03, .02, .015), .9)[0], 60).location = (X0 + .062, 0, Z + .0066)
    S_ = [(X0 + .062, 0, Z + .008)] + [(X0 + .062 - .30 * t, .05 * math.sin(t * 4) + .02 * math.sin(t * 11), Z + .010 + .012 * math.sin(math.pi * min(1, t * 3))) for t in np.linspace(.03, 1, 40)]; cord = principled("cord", (.80, .70, .52), .8)[0]
    for k in range(2): tube("cord%d" % k, [(x, y + .006 * math.cos(i * 1.1 + k * math.pi), z + .004 * math.sin(i * 1.1 + k * math.pi)) for i, (x, y, z) in enumerate(S_)], .0050, cord)
    c_ = camera((0, 0, 6), (0, .0001, 0), 50, None); c_.data.type = "ORTHO"; c_.data.ortho_scale = .74; c_.rotation_euler = (0, 0, 0); c_.constraints.clear(); c_.location = (-.03, 0, 6); render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))


def table():
    sky("spiaggia_di_mondello", .55, 32, False); sun("sun", 212, 38, 4.2, .5, (1, .88, .72)); mesh("g", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], scanned("stone", "Travertine009", 1.0, (1, .93, .82), .9, 1.0, 1.1, (.4, .65), .4, .002), None, False); r = bpy.context.scene.render; r.resolution_x = r.resolution_y = 550 if TEST else 1100; c = camera((0, 0, 6), (0, .0001, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = 1.0; c.rotation_euler = (0, 0, 0); c.constraints.clear(); render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))


if __name__ == "__main__":
    reset(540, 960, 48) if TEST else reset(1080, 1920, 320); bpy.context.scene.cycles.adaptive_threshold = .04 if TEST else .01; k, _, v = NAME.partition("-")
    {"open": lambda: opened(v), "end": lambda: end(v), "case": lambda: shut(v), "tag": tag, "table": table, "art": lambda: art(4400, 3300).save(os.path.join(OUT, "art.png"))}[k]()
