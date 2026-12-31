"""Riviera: the suitcase goes to sea. A hand-made case opens on the stern of a varnished boat, the poster of the place pasted in its lid.
The page sets the names on the poster's empty band; <scene>.json says where it lands. Nothing here carries a name or a date.
  blender -b --python-use-system-env -P yacht.py -- <scene> <out dir> [test] [still] [f=a-b]
scenes: open-tall | open-wide   the lid goes up, the wake runs out behind (film; its last frame is the still)      end-tall | end-wide   the case shut, the sun nearly in the sea
        boat   the launch from above      jetty-a | jetty-b | jetty-c   a landing stage from above, room on its boards for an hour
        boards   the deck from above, one repeat      buoy   a lifebelt from above      front   the case standing, to tie tags on      tag-tan | tag-red | tag-navy | tag-green   leather labels"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REAL = list(sys.argv); sys.argv[sys.argv.index("--") + 1] = "x"
import suitcase as R
import options as O
from next_six import *
from next_six import Matrix_
from bpy_extras.object_utils import world_to_camera_view as wcv
ARGS = REAL[REAL.index("--") + 1:]; NAME = ARGS[0]; FR = next((a[2:] for a in ARGS if a.startswith("f=")), None); N = 72; ONLY = "still" in ARGS; T = mathutils.Matrix.Translation
W, D, HB, HL = .68, .50, .135, .070                                                                                # the case: wide, deep, its base, its lid
M_ = {}
def mat(k, f):
    if k not in M_: M_[k] = f()
    return M_[k]
def plain(name, c, rough=.4, metal=0.0, coat=0.0):
    m, n, l, b = principled(name, c, rough, metal); b.inputs["Coat Weight"].default_value = coat; return m
ivory = lambda: mat("ivory", lambda: scanned("ivory", "leather_white", .42, (1.05, .87, .66), 1.0, 1.05, 1, (.38, .58), .55, .0008))
cognac = lambda: mat("cognac", lambda: scanned("cognac", "brown_leather", .30, (1.15, .62, .34), .9, 1.25, 1, (.32, .52), .5, .0008))
gold = lambda: mat("gold", lambda: brass("gold", (.90, .64, .30), .16))
silk = lambda: mat("silk", lambda: scanned("silk", "crepe_satin", .35, (.62, .86, .86), .5, 1.1, 1, (.35, .55), .4, .001))
thread = lambda: mat("thread", lambda: plain("thread", (.93, .86, .70), .8))
teak = lambda: mat("teak", lambda: (lambda m: (setattr(m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"], "default_value", 1), m)[1])(scanned("teak", "walnut_veneer_02", 1.1, (1.25, .62, .30), .8, 1.05, 1, (.14, .26), .2, .001)))
chrome = lambda: mat("chrome", lambda: plain("chrome", (.86, .86, .87), .07, 1))


def ring(w, d, r, ins, n=9):
    """a rounded rectangle, from the middle of its front edge round; ins pulls it in"""
    w, d, r = w - 2 * ins, d - 2 * ins, max(.0015, r - ins); P = []
    for sx, sy, t0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)): P += [(sx * (w / 2 - r) + r * math.cos(math.radians(t0 + 90 * i / (n - 1))), sy * (d / 2 - r) + r * math.sin(math.radians(t0 + 90 * i / (n - 1)))) for i in range(n)]
    return P


def loft(name, w, d, r, prof, m, caps=(False, False), only=None, n=9):
    """a wall drawn round a rounded rectangle: prof is (pulled in by, height); only = a corner, with a little of its sides"""
    V, F = [], []; k = 4 * n; idx = range(k)
    if only is not None:
        L = [ring(w, d, r, i, n)[only * n:only * n + n] for i, _ in prof]; e = .026
        for (i, z), q in zip(prof, L):
            a, b = q[0], q[-1]; t0 = {0: (-1, 0), 1: (0, -1), 2: (1, 0), 3: (0, 1)}[only]; t1 = {0: (0, 1), 1: (-1, 0), 2: (0, -1), 3: (1, 0)}[only]; V += [(x, y, z) for x, y in [(a[0] + t0[0] * e, a[1] + t0[1] * e)] + q + [(b[0] + t1[0] * e, b[1] + t1[1] * e)]]
        k = n + 2; F = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(len(prof) - 1) for i in range(k - 1)]; o = mesh(name, V, F, m, None, True, 40); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .0016; s.offset = 1; return o
    for i, z in prof: V += [(x, y, z) for x, y in ring(w, d, r, i, n)]
    F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(prof) - 1) for i in idx]
    if caps[0]: F.append(tuple(reversed(range(k))))
    if caps[1]: F.append(tuple((len(prof) - 1) * k + i for i in range(k)))
    return mesh(name, V, F, m, None, True, 40)


def stitches(name, P, m, step=.0075, up=(0, 0, 1), size=(.0046, .0011, .0011), closed=True):
    """a row of thread along a line"""
    P = [Vector(p) for p in P]; P = P + [P[0]] if closed else P; V, F = [], []; run = 0; at = step / 2
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        if L < 1e-6: continue
        t = (b - a) / L; u = Vector(up); s = t.cross(u).normalized()
        while at < run + L:
            c = a + t * (at - run); i = len(V); V += [tuple(c + t * x * size[0] / 2 + s * y * size[1] / 2 + u * z * size[2] / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; F += [tuple(i + q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]; at += step
        run += L
    return mesh(name, V, F, m, None, False)


def strap(x, P, w=.036):
    """a band of leather over the case; P is (y, z) along it"""
    V, F = [], []; k = 4; n = len(P)
    for i, (y, z) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; ty, tz = b[0] - a[0], b[1] - a[1]; L = math.hypot(ty, tz); ny, nz = tz / L, -ty / L
        for u, h in ((-w / 2, .0004), (-w / 2, .0034), (w / 2, .0034), (w / 2, .0004)): V.append((x + u, y + ny * h, z + nz * h))
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [(3, 2, 1, 0), tuple((n - 1) * k + j for j in range(4))]; o = mesh("strap", V, F, cognac(), None, True, 50)
    st = [stitches("ss", [(x + s * (w / 2 - .0045), y + (P[min(n - 1, i + 1)][1] - P[max(0, i - 1)][1]) / max(1e-6, math.hypot(P[min(n - 1, i + 1)][0] - P[max(0, i - 1)][0], P[min(n - 1, i + 1)][1] - P[max(0, i - 1)][1])) * .0036, z - (P[min(n - 1, i + 1)][0] - P[max(0, i - 1)][0]) / max(1e-6, math.hypot(P[min(n - 1, i + 1)][0] - P[max(0, i - 1)][0], P[min(n - 1, i + 1)][1] - P[max(0, i - 1)][1])) * .0036) for i, (y, z) in enumerate(P)], thread(), .0075, (1, 0, 0), (.0046, .0011, .0011), False) for s in (-1, 1)]; return [o] + st


def sticker(k):
    """old hotel labels, in the poster's inks"""
    I = R.INK; S = 900; im = Image.new("RGB", (S, S if k != 1 else 620), I["cream"]); d = ImageDraw.Draw(im); H = im.height
    if k == 0:
        d.rectangle((0, 0, S, S), fill=I["sea"]); d.ellipse((40, 40, S - 40, S - 40), fill=I["cream"]); d.ellipse((66, 66, S - 66, S - 66), fill=I["sky"]); d.ellipse((330, 190, 570, 430), fill=I["sun"]); d.chord((66, 66, S - 66, S - 66), 12, 168, fill=I["sea"]); d.polygon([(400, 640), (660, 640), (620, 700), (440, 700)], fill=I["cream"]); d.polygon([(530, 620), (530, 330), (670, 620)], fill=I["coral"]); d.polygon([(510, 620), (510, 390), (410, 620)], fill=I["cream"])
    elif k == 1:
        d.rectangle((18, 18, S - 18, H - 18), fill=I["coral"]); d.rectangle((44, 44, S - 44, H - 44), fill=I["ochre"]); d.rectangle((44, H * .62, S - 44, H - 44), fill=I["pine"])
        for i in range(5): x = 120 + i * 145; h = 170 + 40 * (i % 3); d.rectangle((x, H * .62 - h, x + 110, H * .62 + 30), fill=(I["cream"], I["rose"], I["coral"])[i % 3]); d.polygon([(x - 8, H * .62 - h), (x + 55, H * .62 - h - 44), (x + 118, H * .62 - h)], fill=I["brick"]); [d.rectangle((x + 22 + 44 * a, H * .62 - h + 30 + 60 * b, x + 42 + 44 * a, H * .62 - h + 62 + 60 * b), fill=I["dark"]) for a in range(2) for b in range(2)]
    else:
        d.rectangle((0, 0, S, S), fill=I["cream"]); d.ellipse((30, 30, S - 30, S - 30), fill=I["ochre"]); d.ellipse((60, 60, S - 60, S - 60), fill=I["pine"]); d.ellipse((250, 300, 520, 590), fill=I["sun"]); d.ellipse((430, 340, 690, 620), fill=(244, 190, 70)); d.polygon([(400, 320), (520, 210), (640, 220), (560, 320)], fill=(110, 160, 90))
    return im


def trunk(M=None, labels=False):
    """returns lid(degrees); everything is built round the origin and stands where M puts it"""
    M = M or T((0, 0, 0)); old = set(bpy.data.objects); iv, co, au = ivory(), cognac(), gold(); r = .034; t = .006
    loft("base", W, D, r, [(.012, 0), (.004, .003), (0, .012), (0, HB), (t, HB), (t, .010), (.012, .008)], iv, (True, False)); loft("lin", W, D, r, [(t + .0004, HB - .004), (t + .0004, .012), (.012, .010)], silk(), (False, True))
    loft("trim", W, D, r, [(0, HB - .030), (-.0028, HB - .029), (-.0028, HB - .001), (0, HB)], co); loft("trim0", W, D, r, [(.016, -.0015), (.003, .0008), (-.0024, .011), (-.0026, .030), (0, .031)], co); loft("rim", W, D, r, [(-.0032, HB - .0045), (-.0044, HB - .002), (-.0038, HB + .0004), (t, HB + .0004)], au)
    for z in (HB - .025, HB - .009, .0265): stitches("st", [(x, y, z) for x, y in ring(W, D, r, -.0030)], thread())
    for c in range(4): loft("corner", W, D, r, [(.040, -.0024), (.010, -.0022), (.001, .003), (-.0038, .013), (-.0040, .044)], au, only=c)
    fy = -D / 2; path = lambda z0, z1: [(fy, z) for z in np.linspace(z0, z1, 12)]
    for x in (-.215, .215): strap(x, [(fy - .003, z) for z in np.linspace(HB - .004, .012, 10)]); strap(x, [(D / 2 + .003, z) for z in np.linspace(.012, HB - .004, 10)])
    for x in (-.075, .075): box("hold", (.030, .012, .030), (x, fy - .008, HB - .052), au, .004); o = lathe("ringd", [(.012 + .003 * math.cos(a), .003 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)], au, 40); o.location = (x, fy - .016, HB - .056); o.rotation_euler = (math.radians(90), 0, math.radians(90))
    H = [(x, fy - .020 - .030 * (1 - (x / .078) ** 4) ** .6, HB - .062 - .026 * (1 - (x / .078) ** 4) ** .6) for x in np.linspace(-.078, .078, 50)]; tube("handle", H, .0100, co); stitches("hs", [(x, y - .0098, z) for x, y, z in H], thread(), .0070, (0, 1, 0), closed=False)
    for x in (-.130, .130): box("lockb", (.040, .005, .028), (x, fy - .0045, HB - .020), au, .002)
    base = [o for o in bpy.data.objects if o not in old]; old = set(bpy.data.objects); z0, z1 = HB + .0012, HB + HL
    loft("lid", W, D, r, [(t, z0), (0, z0), (0, z1 - .012), (.004, z1 - .003), (.012, z1)], iv, (False, True)); loft("linl", W, D, r, [(t + .0004, z0 + .002), (t + .0004, z1 - .012), (.012, z1 - .008)], silk(), (False, True)); bpy.data.objects["linl"].data.flip_normals()
    loft("triml", W, D, r, [(0, z0), (-.0028, z0 + .001), (-.0028, z0 + .024), (0, z0 + .025)], co); loft("trim1", W, D, r, [(0, z1 - .031), (-.0026, z1 - .030), (-.0024, z1 - .011), (.003, z1 - .0008), (.016, z1 + .0018), (.036, z1 + .0018), (.037, z1)], co); loft("riml", W, D, r, [(t, z0 - .0002), (-.0038, z0 - .0002), (-.0044, z0 + .002), (-.0032, z0 + .0045)], au)
    for z in (z0 + .0075, z0 + .020): stitches("st", [(x, y, z) for x, y in ring(W, D, r, -.0030)], thread())
    stitches("stt", [(x, y, z1 + .002) for x, y in ring(W, D, r, .031)], thread())
    for c in range(4): loft("corner", W, D, r, [(-.0040, z1 - .044), (-.0038, z1 - .013), (.001, z1 - .003), (.010, z1 + .0032), (.040, z1 + .0034)], au, only=c)
    a = [(D / 2 + .003, z) for z in np.linspace(z0 + .004, z1 - .012, 6)]; top = [(y, z1 + .0022) for y in np.linspace(D / 2 - .012, fy + .012, 40)]; b = [(fy - .003, z) for z in np.linspace(z1 - .012, z0 - .040, 14)]; arc = lambda s: [(s * (D / 2 - .012 + .015 * math.cos(q)), z1 - .0128 + .015 * math.sin(q)) for q in np.linspace(.15, 1.42, 6)]
    for x in (-.215, .215):
        strap(x, a + arc(1) + top + arc(-1)[::-1] + b); y, z = fy - .0085, z0 - .024; tube("buckle", [(x + sx * .024, y, z + sz * .017) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))], .0030, au, True); tube("pin", [(x, y - .001, z + .017), (x, y - .0035, z), (x, y, z - .017)], .0021, au)
    for x in (-.130, .130): box("lock", (.034, .007, .040), (x, fy - .0075, z0 + .002), au, .003); ball((x, fy - .0125, z0 - .004), .0052, au, 24)
    if labels:
        for k, x, y, s, a in ((0, -.085, .070, .135, 12), (1, .105, .045, .165, -8), (2, .020, -.095, .115, 24)): im = sticker(k); h = s * im.height / im.width; o = card("label%d" % k, s, h, .0004, printed("lb%d" % k, picture("lb%d" % k, im), (s, h), None, (.5, .7), .10, .25, 1400), .0001); o.location = (x, y, z1 + .0003); o.rotation_euler = (0, 0, math.radians(a))
    bpy.context.view_layer.update(); top_ = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in old]; E = T((0, D / 2, HB))
    for o in base: o.matrix_world = M @ o.matrix_world
    def lid(deg):
        G = M @ E @ Matrix_(-deg, "X") @ E.inverted()
        for o, w in top_: o.matrix_world = G @ w
        return G
    lid(0); return lid


def label():
    """the round hotel label, cut out and a little worn, to stick on the case"""
    im = sticker(0).convert("RGBA"); S = im.width; a = Image.new("L", (S, S), 0); ImageDraw.Draw(a).ellipse((22, 22, S - 22, S - 22), fill=255); g = np.asarray(im.convert("RGB"), np.float32) * (1 + .05 * smooth_noise((S, S), 1.1, 2) + .05 * smooth_noise((S, S), 50, 3))[..., None]; im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); im.putalpha(a); im.save(os.path.join(OUT, "sticker.png"))


def deck_():
    """the stern: varnished boards, a chrome rail, a striped flag"""
    te, se, ch = teak(), plain("seam", (.93, .88, .76), .6), chrome()
    for i in range(27): box("bd", (.108, 3.4, .04), ((i - 13) * .118, .3, -.02), te, .003); box("sm", (.010, 3.4, .034), ((i - 13) * .118 + .059, .3, -.02), se, .001)
    tube("rail", [(-3, 1.30, .47), (3, 1.30, .47)], .016, ch); tube("rail2", [(-3, 1.30, .25), (3, 1.30, .25)], .009, ch); box("lip", (6, .13, .09), (0, 1.60, .02), te, .025)
    for x in np.arange(-2.4, 2.5, .80): tube("post", [(x, 1.30, 0), (x, 1.30, .47)], .012, ch); lathe("foot", rounded([(0, .012), (.026, .012), (.030, 0)], .002), ch, 40).location = (x, 1.30, 0)


def flag(at, h=1.15, w=.52):
    """a striped flag on a varnished staff; returns wave(phase)"""
    x0, y0, z0 = at; tube("staff", [at, (x0, y0 + .10, z0 + h)], .011, teak()); ball((x0, y0 + .10, z0 + h + .012), .020, gold(), 24); nx, nz = 40, 16; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]; o = mesh("flag", [(0, 0, 0)] * ((nx + 1) * (nz + 1)), F, plain("fc", (.93, .90, .82), .8), None, True, 180); o.data.materials.append(plain("fr", (.72, .075, .05), .8)); o.data.polygons.foreach_set("material_index", [(j // 4) % 2 for j in range(nz) for i in range(nx)])
    def wave(p):
        co = []
        for j in range(nz + 1):
            for i in range(nx + 1): u, v = i / nx, j / nz; co += [x0 + (u if x0 > .7 else -u) * w * (.96 - .05 * v), y0 + .10 - .012 * v + .045 * u * math.sin(6.2832 * (u * 1.25 - p) + v * .9), z0 + h - .03 - v * .32 - .05 * u * u + .010 * u * math.sin(6.2832 * (u * 1.1 - p))]
        o.data.vertices.foreach_set("co", co); o.data.update()
    wave(0); return wave


def wake(gold_=False):
    """white water running out behind; returns run(metres)"""
    m = bpy.data.materials.new("wake"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; b.inputs["Base Color"].default_value = (.95, .97, .97, 1) if not gold_ else (.95, .72, .55, 1); b.inputs["Roughness"].default_value = .8; tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, .34, 1); l.new(tc.outputs["Object"], mp.inputs["Vector"]); z = noise(n, l, .30, 9, mp.outputs["Vector"], 0, 1, .40, .62)
    s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["UV"], s.inputs[0]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (0, 0, 0, 1); e[1].position = 1; e[1].color = (0, 0, 0, 1)
    for p, v in ((.10, .15), (.20, .95), (.30, .42), (.42, .55), (.50, .95), (.58, .55), (.70, .42), (.80, .95), (.90, .15)): q = e.new(p); q.color = (v, v, v, 1)
    l.new(s.outputs["X"], r.inputs["Fac"]); far = n.new("ShaderNodeMath"); far.operation = "POWER"; inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; l.new(s.outputs["Y"], inv.inputs[1]); l.new(inv.outputs[0], far.inputs[0]); far.inputs[1].default_value = .8; a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY"; l.new(r.outputs[0], a.inputs[0]); l.new(far.outputs[0], a.inputs[1]); c = n.new("ShaderNodeMath"); c.operation = "MULTIPLY"; l.new(a.outputs[0], c.inputs[0]); l.new(z, c.inputs[1]); l.new(c.outputs[0], b.inputs["Alpha"])
    k = 40; V, F, U = [], [], []; y = lambda v: 60 + 560 * v ** 1.4; hw = lambda v: 9 + 46 * v ** .9
    for j in range(k): i = len(V); V += [(-hw(j / k), y(j / k), -27.9), (hw(j / k), y(j / k), -27.9), (hw((j + 1) / k), y((j + 1) / k), -27.9), (-hw((j + 1) / k), y((j + 1) / k), -27.9)]; F.append((i, i + 1, i + 2, i + 3)); U += [(0, j / k), (1, j / k), (1, (j + 1) / k), (0, (j + 1) / k)]
    mesh("wake", V, F, m, U, False)
    def run(d): mp.inputs["Location"].default_value = (0, -d * .34, 0)
    return run


def pack():
    """what they take: linen, a striped shirt, a straw hat, a camera, scent, a silk scarf"""
    lin = scanned("wl", "rough_linen", .28, (.98, .96, .90), .6, 1.15, 1, (.8, .95), .5, .0012); box("bed", (W - .03, D - .03, .03), (0, 0, .050), silk(), .012); cloth("shirt", (-.17, .075, .066), (.27, .30), .034, lin, 3); cloth("stripe", (.165, .085, .066), (.29, .28), .032, stripes((.96, .93, .85), (.05, .26, .40), 9), 9); load("Camera_01", (-.19, -.04, .102), (0, 0, 200), .95); R.boater((.165, .01, .103), (6, -4, 20))
    g = plain("scent", (.98, .72, .42), .02); g.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1; box("flask", (.046, .026, .060), (-.045, -.155, .098), g, .006, (0, 0, 14)); lathe("stop", rounded([(0, 0), (.009, 0), (.011, .006), (.011, .020), (0, .022)], .002), gold(), 50).location = (-.045, -.155, .129); cloth("scarf", (.045, -.160, .062), (.10, .13), .018, scanned("sc", "crepe_satin", .3, (1.0, .30, .18), .7, 1.2, 1, (.3, .5), .4, .001), 6)


def stern(kind, late=False):
    if late: day(float(os.environ.get("TURN", 270)), .58, (1, .84, .76), 6.0, "qwantani_dusk_2_puresky"); R.headland((.20, .13, .22), -1); O.grade([(0, (1.0, .56, .20)), (.05, (1.0, .42, .20)), (.16, (.95, .30, .26)), (.36, (.50, .22, .40)), (.75, (.12, .13, .34))], .85); sm = bpy.data.materials.new("sunm"); sm.use_nodes = True; b_ = sm.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (0, 0, 0, 1); b_.inputs["Emission Color"].default_value = (1, .62, .22, 1); b_.inputs["Emission Strength"].default_value = 4.5; ball((-218 if kind == "tall" else 760, 5450, 262), 318, sm, 96); sun("sun", 92.3 if kind == "tall" else 82, 9, 4.2, 1.0, (1, .50, .22))
    else: day(32, .66, (.88, 1.0, 1.12)); R.headland((.20, .33, .46)); O.town(35, 330, 75, 78); sun("sun", 218, 40, 7.6, .5, (1, .87, .68))
    deck_(); run = wake(late); wv = flag((.80, 1.28, .0) if kind == "wide" else (.47, 1.28, 0), .84 if kind == "wide" else 1.12, .42 if kind == "wide" else .44); M = T((-.02 if kind == "tall" else .0, .28, .002)) @ Matrix_(3 if not late else 8, "Z"); lid = trunk(M, labels=late); return run, wv, lid, M


def opened(kind):
    run, wv, lid, M = stern(kind); old = set(bpy.data.objects); pack(); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in old and not o.parent]: o.matrix_world = M @ o.matrix_world
    im = R.art(); PW, PH = .600, .450; po = card("poster", PW, PH, .0008, printed("poster", picture("poster", im), (PW, PH), None, (.5, .7), .12, .10, 1800), .0002); area("bounce", (-.9, -1.4, .9), (0, .3, .15), (1.2, 1.2), 16, (1, .93, .84)); r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990); cam = camera((.05, -1.95, .92), (0, .42, .40), 44, 5.6, 2.3)
    else: cam = camera((.0, -1.80, .95), (0, .40, .43), 49, 5.6, 2.2)
    cam.data.clip_end = 20000; END = 100; home = cam.location.copy()
    def at(deg, i=N - 1): p = i / 48; lid_ = lid(deg); po.matrix_world = lid_ @ T((0, 0, HB + HL - .0092)) @ Matrix_(180, "X"); run(46 * i / 24); wv(p); cam.location = home + Vector((0, 0, .006 * math.sin(6.2832 * (i - N + 1) / 72))); bpy.data.objects["bay"].location.y = -46 * (i - N + 1) / 24 * .25
    at(END); bpy.context.view_layer.update(); f = lambda p: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(wcv(bpy.context.scene, cam, po.matrix_world @ Vector(((p[0] - .5) * PW, (.5 - p[1]) * PH, .001)))); json.dump({"band": [f(p) for p in R.BAND]}, open(os.path.join(OUT, NAME + ".json"), "w")); F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png")
    if TEST or ONLY: at(float(os.environ.get("DEG", END))); render_still(F); soften(F, .35); return
    D_ = os.path.join(OUT, NAME); os.makedirs(D_, exist_ok=True); lo, hi = (int(v) for v in FR.split("-")) if FR else (0, N); bpy.context.scene.cycles.samples = 110
    for i in range(lo, hi):
        G = os.path.join(D_, "%03d.jpg" % i)
        if os.path.exists(G): continue
        t = min(1, max(0, (i - 7) / 50)); e = t * t * (3 - 2 * t); at(END * e ** 1.15 + (0 if t < 1 else 1.5 * math.exp(-(i - 57) * .42) * math.sin((i - 57) * .95)), i); q = G[:-4] + ".png"; render_still(q); soften(q, .35); Image.open(q).convert("RGB").save(G, quality=95); os.remove(q)
    bpy.context.scene.cycles.samples = 320; at(END); render_still(F); soften(F, .35)


def end(kind):
    run, wv, lid, M = stern(kind, True); run(40); wv(.3); R.boater((.17, .20, HB + HL + .006), (0, 4, 30)); area("bounce", (.2, -2.0, 1.2), (0, .2, .15), (1.6, 1.2), 30, (1, .80, .66)); r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990); cam = camera((.0, -2.4, 1.05), (0, .45, .62), 32, 5.6, 2.6)
    else: cam = camera((.0, -2.3, 1.10), (0, .5, .92), 32, 5.6, 2.6)
    cam.data.clip_end = 20000; F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, .5)


def above(w, h, span, watts=1.0):
    """straight down, in the page's own sun: from the upper left"""
    sky("spiaggia_di_mondello", .55, 32, False); sun("sun", 130, 48, 4.4 * watts, .6, (1, .92, .78)); r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h); c = camera((0, 0, 20), (0, .0001, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = span; c.rotation_euler = (0, 0, 0); c.constraints.clear(); c.location = (0, 0, 20); c.data.clip_end = 100
def save_(): render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))
def catch(z=0): g = mesh("catch", [(-30, -30, z), (30, -30, z), (30, 30, z), (-30, 30, z)], [(0, 1, 2, 3)], plain("c", (.3, .5, .5), .9), None, False); g.is_shadow_catcher = True


def boat():
    """a varnished launch, bow to the top: 7 m"""
    above(620, 1500, 8.0); te, ch, se = teak(), chrome(), plain("seam", (.95, .90, .78), .5); wh = plain("hull", (.94, .93, .88), .15, 0, 1); lea = scanned("seat", "leather_white", .5, (.42, .88, .86), .9, 1.0, 1, (.35, .5), .5, .001); L0, L1 = -3.4, 3.6
    HW = lambda y: 1.02 * np.clip(1 - np.clip((y - .1) / 3.5, 0, 1) ** 2.35, 0, 1) ** .72 * (1 - .10 * np.clip((-y - 1) / 2.4, 0, 1) ** 2)
    def skin(name, s0, s1, z, m, y0=L0, y1=L1, crown=.09, n=150, k=16):
        Y = y0 + (y1 - y0) * np.linspace(0, 1, n) ** .9 if y1 == L1 else np.linspace(y0, y1, n); V = [(s * HW(y), y, z + crown * (1 - s * s)) for y in Y for s in np.linspace(s0, s1, k)]; return mesh(name, V, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n - 1) for i in range(k - 1)], m, None, True, 60)
    skin("hull", -1.05, 1.05, .30, wh, crown=.02); 
    for a, b in ((L0 + .03, -1.95), (-.42, -.10), (.55, L1 - .02)): skin("deck", -.965, .965, .36, te, a, b); [skin("ln", s - .006, s + .006, .3625, se, a, b, k=2) for s in np.linspace(-.80, .80, 11)]
    for s in (-1, 1): skin("side", *(sorted((s * .80, s * .965))), .36, te, -1.96, .56, k=4)
    for a, b in ((-1.95, -.42), (-.10, .55)):
        skin("floor", -.80, .80, -.06, plain("sole", (.24, .13, .07), .5), a, b, 0)
        y = a + .30; w = 1.50; box("seat", (w, .50, .22), (0, y + .12, .10), lea, .07); box("back", (w, .16, .46), (0, y - .20, .22), lea, .07); [box("pleat", (.012, .44, .02), (x, y + .12, .212), wh, .004) for x in np.linspace(-.6, .6, 9)]
    o = lathe("wheel", [(.17 + .013 * math.cos(q), .013 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14)], wh, 70); o.location = (.38, .40, .34); [tube("sp", [(.38, .40, .34), (.38 + .17 * math.cos(q), .40 + .17 * math.sin(q), .34)], .008, ch) for q in (.5, 2.6, 4.7)]
    P = [(1.0 * HW(.8) * math.sin(q) * .93, .60 + .34 * math.cos(q), .62) for q in np.linspace(-1.45, 1.45, 40)]; tube("wind", P, .016, ch); gl = plain("glass", (.85, .97, .97), .02); gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .9; mesh("pane", [p for x, y, z in P for p in ((x, y, z), (x * 1.02, y + .10, .44))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(39)], gl, None, True)
    for s in (-1, 1): tube("rail", [(s * float(HW(y)) * 1.055, y, .345) for y in np.linspace(L0, L1 - .01, 120)], .020, ch); box("cleat", (.05, .20, .05), (s * .62, -3.0, .47), ch, .02)
    tube("rub", [(x, L0, .345) for x in np.linspace(-1.05, 1.05, 20) * HW(L0)], .020, ch); box("vent", (.10, .34, .05), (0, 2.1, .47), ch, .02); cloth("towel", (-.42, -2.75, .455), (.5, .62), .05, stripes((.96, .93, .85), (.72, .08, .05), 7), 5); R.boater((.36, -2.7, .47), (0, 0, 30)); bpy.data.objects["hat"].scale = (1.35,) * 3; bpy.data.objects["ribbon"].scale = (1.35,) * 3; save_()


def jetty(k):
    """a landing stage; its right hand end is bare boards, for the page to write on"""
    above(1600, 900, 5.6); te = scanned("grey", "dark_planks", 1.6, (2.1, 1.72, 1.34), .55, 1.35, 1, (.6, .85), .6, .004); wd = scanned("plank", "wood_table_worn", 1.5, (2.0, 1.72, 1.38), .55, 1.45, 1, (.6, .8), .5, .003); q = np.random.default_rng(ord(k)); x = -2.5
    while x < 2.42: w = .172; box("plank", (w, 2.12 + q.uniform(-.03, .03), .05), (x + w / 2, q.uniform(-.012, .012), 0), wd, .006, (0, 0, q.uniform(-.25, .25))); [ball((x + w / 2, sy * .86, .025), .012, plain("nail", (.25, .24, .23), .4, 1), 12) for sy in (-1, 1)]; x += w + .013
    for px in (-2.42, .10, 2.36):
        for sy in (-1, 1): lathe("pile", rounded([(0, .34), (.085, .34), (.095, .31), (.095, -.6)], .01), scanned("pilew", "wood_table_worn", .6, (.9, .72, .55), .6, 1.0, 1, (.7, .9), .5, .003), 60).location = (px, sy * 1.10, 0); o = lathe("rope", [(.108 + .016 * math.cos(a), .016 * math.sin(a)) for a in np.linspace(0, 6.2832, 12)], plain("ropem", (.82, .72, .52), .9), 50); o.location = (px, sy * 1.10, .20)
    up = lambda n, **kw: [setattr(o, "location", o.location) for o in ()]
    if k == "a": R.parasol((-1.45, .10, 1.55), 1.06, (4, -5, 8)); cloth("towel", (-.40, -.42, .03), (.52, 1.05), .03, stripes((.96, .93, .85), (.03, .34, .42), 6), 4)
    if k == "b":
        o = lathe("table", rounded([(0, .72), (.52, .72), (.52, .69), (0, .69)], .008), scanned("mar", "Marble012", .8, (1, .98, .94), .8, 1.05, 1, (.1, .25), .2, .001), 120); o.location = (-1.35, .10, 0); ch = plain("china", (.95, .93, .89), .15, 0, 1)
        for a in (-60, 120): x_, y_ = -1.35 + .32 * math.cos(math.radians(a)), .10 + .32 * math.sin(math.radians(a)); lathe("pl", rounded([(0, .728), (.09, .728), (.135, .742), (.138, .740), (.09, .722), (0, .722)], .002), ch, 90).location = (x_, y_, 0)
        [load("lemon", (-1.35 + .085 * math.cos(i * 2.1), .10 + .085 * math.sin(i * 2.1), .77), (20 * i, 30 * i, 70 * i), 1.5) for i in range(3)]
        for a in (30, 210): c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); lathe("stool", rounded([(0, .46), (.20, .46), (.22, .43), (.20, .40), (0, .40)], .02), scanned("cush", "rough_linen", .3, (1.0, .36, .24), .8, 1.1, 1, (.8, .95), .5, .002), 80).location = (-1.35 + .80 * c, .10 + .80 * s_, 0)
    if k == "c":
        for i, c in enumerate(((.72, .08, .05), (.03, .34, .42), (.90, .55, .08))): cloth("t%d" % i, (-2.05 + .62 * i, .05 + .06 * (i % 2), .03), (.50, 1.15), .03, stripes((.96, .93, .85), c, 6), 3 + i)
        R.boater((-1.42, .42, .075), (0, 0, 40)); [setattr(bpy.data.objects[n], "scale", (1.2,) * 3) for n in ("hat", "ribbon")]
    save_()


def boards():
    """the deck from above, one repeat: ten boards"""
    sky("spiaggia_di_mondello", .55, 32, False); sun("sun", 130, 48, 3.6, .6, (1, .92, .78)); r = bpy.context.scene.render; r.resolution_x = r.resolution_y = 550 if TEST else 1100; te, se = teak(), plain("seam", (.93, .88, .76), .6)
    for i in range(-1, 11): box("bd", (.108, 3, .04), ((i - 4.5) * .118, 0, -.02), te, .003); box("sm", (.010, 3, .034), ((i - 4.5) * .118 + .059, 0, -.02), se, .001)
    c = camera((0, 0, 6), (0, .0001, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = 1.18; c.rotation_euler = (0, 0, 0); c.constraints.clear(); c.location = (0, 0, 6); save_()


def buoy():
    """a lifebelt, painted red and white, its rope looped round it"""
    above(1100, 1100, 1.0); wh, rd = plain("wh", (.94, .92, .86), .30, 0, .6), plain("rd", (.78, .055, .035), .30, 0, .6); a_, b_ = .315, .105; k, s = 192, 40; V = [((a_ + b_ * math.cos(q)) * math.cos(p), (a_ + b_ * math.cos(q)) * math.sin(p), .72 * b_ * math.sin(q)) for p in np.linspace(0, 2 * math.pi, k, False) for q in np.linspace(0, 2 * math.pi, s, False)]; o = mesh("ring", V, [(i * s + j, ((i + 1) % k) * s + j, ((i + 1) % k) * s + (j + 1) % s, i * s + (j + 1) % s) for i in range(k) for j in range(s)], wh, None, True, 180); o.data.materials.append(rd); o.data.polygons.foreach_set("material_index", [1 if (i / k * 4 + .5) % 1 > .70 or (i / k * 4 + .5) % 1 < .30 else 0 for i in range(k) for j in range(s)] if False else [1 if abs(((i / k * 4 + .5) % 1) - .5) < .17 else 0 for i in range(k) for j in range(s)])
    P = [((.445 + .020 * abs(math.sin(2 * p))) * math.cos(p), (.445 + .020 * abs(math.sin(2 * p))) * math.sin(p), .01) for p in np.linspace(0, 2 * math.pi, 400, False)]; cord = plain("cord", (.86, .77, .58), .9)
    for j in range(3): tube("rope", [(x + .0055 * math.cos(i * .55 + j * 2.094) * x / .45, y + .0055 * math.cos(i * .55 + j * 2.094) * y / .45, z + .0055 * math.sin(i * .55 + j * 2.094)) for i, (x, y, z) in enumerate(P)], .0068, cord, True)
    for a in (0, 90, 180, 270): p = math.radians(a); tube("bind", [((a_ + (b_ + .004) * math.cos(q)) * math.cos(p) , (a_ + (b_ + .004) * math.cos(q)) * math.sin(p), .72 * (b_ + .004) * math.sin(q)) for q in np.linspace(0, 6.2832, 40)], .009, cord)
    save_()


def front():
    """the case standing on its feet, its handle up, facing you"""
    sky("spiaggia_di_mondello", .6, 32, False); sun("sun", 215, 44, 4.6, 1.0, (1, .90, .74)); area("fill", (.8, -2.4, .8), (0, 0, .3), (1.6, 1.6), 20, (1, .95, .9)); r = bpy.context.scene.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (560, 480) if TEST else (1400, 1200); catch(-.0015); trunk(T((0, 0, D / 2 + .003)) @ Matrix_(180, "Z") @ Matrix_(-90, "X"), labels=False); cam = camera((0, -4.6, .62), (0, 0, .30), 190, None); save_()


def tag(c):
    """a leather label with a cream card in its window, and its strap"""
    col = dict(tan=(1.15, .62, .34), red=(1.1, .10, .07), navy=(.10, .20, .42), green=(.10, .42, .28))[c]; above(760, 1300, .235); m = scanned("tl", "brown_leather", .16, col, .9, 1.25, 1, (.35, .55), .5, .0008) if c == "tan" else scanned("tl", "leather_white", .16, col, .9, .9, 1, (.35, .55), .5, .0008); w, h, cx = .108, .150, -.030; P = [(-w / 2 + .012, -h / 2), (w / 2 - .012, -h / 2), (w / 2, -h / 2 + .012), (w / 2, h / 2 - .034), (.020, h / 2), (-.020, h / 2), (-w / 2, h / 2 - .034), (-w / 2, -h / 2 + .012)]; P = [(x, y + cx) for x, y in P]
    def slab(P, z, t, m, b=.0010): n = len(P); o = mesh("slab", [(x, y, z) for x, y in P] + [(x, y, z + t) for x, y in P], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, None, False); q = o.modifiers.new("b", "BEVEL"); q.width = b; q.segments = 3; return o
    slab(P, 0, .0036, m); slab([(x * .66, (y - cx) * .54 - .014 + cx) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], .0032, .0010, scanned("cardp", "Paper003", .25, (1.0, .94, .80), .9, 1.1, 1, (.7, .9), .4, .0005), .0004)
    fr = [(x * .695, (y - cx) * .565 - .014 + cx) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]; tube("frame", [(x, y, .0042) for x, y in fr], .0014, gold(), True); In = [(x * .925, (y - cx) * .945 + cx, .0040) for x, y in P]; stitches("ts", In, thread(), .0060, size=(.0038, .0009, .0009)); e = lathe("eye", rounded([(.0052, 0), (.0100, 0), (.0104, .0014), (.0056, .0018)], .0004), gold(), 60); e.location = (0, h / 2 - .014 + cx, .0036)
    st = [(0, h / 2 - .014 + cx), (.004, h / 2 + .010 + cx), (.013, h / 2 + .036 + cx), (.004, h / 2 + .058 + cx), (-.010, h / 2 + .040 + cx), (-.005, h / 2 + .012 + cx), (0, h / 2 - .014 + cx)]; Q = []; pts = [st[0]] + st + [st[-1]]
    for i in range(len(pts) - 3):
        for t in np.linspace(0, 1, 14, False): a, b, c_, d = (np.array(p) for p in pts[i:i + 4]); Q.append(tuple(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3)))
    tube("loop", [(x, y, .0060 + .004 * math.sin(math.pi * i / len(Q))) for i, (x, y) in enumerate(Q)], .0026, m); save_()


if __name__ == "__main__":
    reset(540, 960, 48) if TEST else reset(1080, 1920, 320); bpy.context.scene.cycles.adaptive_threshold = .04 if TEST else .01; k, _, v = NAME.partition("-"); {"open": lambda: opened(v), "end": lambda: end(v), "boat": boat, "jetty": lambda: jetty(v), "buoy": buoy, "boards": boards, "sticker": label, "front": front, "tag": lambda: tag(v)}[k]()
