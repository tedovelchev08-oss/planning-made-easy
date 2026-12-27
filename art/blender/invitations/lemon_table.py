"""Amalfi: lunch under the lemon trees. The film starts up in the boughs and comes down to a painted plate; the page paints the names on it,
so <scene>.json says where its white middle lands. Nothing here carries a name or a date.
  blender -b --python-use-system-env -P lemon_table.py -- <scene> <out dir> [test] [still] [f=a-b]
scenes: lunch-tall | lunch-wide   (film; its last frame is the still)      night-tall | night-wide   the same table by candlelight
        dish-0 | dish-1 | dish-2 | dish-3   plates from straight above      bottle   a bottle with an empty label      fruit   one lemon with its leaf
        linen   the cloth, one repeat      shade   what the boughs throw on it      tiles   eight painted tiles, for the top row"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from next_six import *
from bpy_extras.object_utils import world_to_camera_view as wcv
from scipy.ndimage import gaussian_filter as blur
ARGS = sys.argv[sys.argv.index("--") + 1:]; NAME = ARGS[0]; FR = next((a[2:] for a in ARGS if a.startswith("f=")), None); N = 84; ONLY = "still" in ARGS; PI2 = 2 * math.pi
BLUE, DEEP, YEL, ORG, GRN, LGRN, WHITE, RED = (38, 88, 170), (20, 50, 120), (247, 196, 40), (224, 124, 28), (44, 110, 66), (112, 160, 74), (249, 245, 232), (204, 72, 44)


# ---------------------------------------------------------------- painting on a glaze
class Brush:
    """strokes as a decorator lays them: heavy where the brush lands, thin where it leaves, and a little uneven"""
    def __init__(s, W, H=None, seed=3, ground=WHITE): s.W, s.H = W, H or W; s.a = np.full((s.H, s.W, 3), ground, np.float32); s.q = np.random.default_rng(seed)
    def lay(s, mask, col, strength=.92):
        m = blur(np.asarray(mask, np.float32) / 255, s.W / 2400 * 1.4); n = blur(s.q.standard_normal((s.H // 8 + 1, s.W // 8 + 1)), 3); n = np.kron(n / n.std(), np.ones((8, 8)))[:s.H, :s.W]; n = blur(n, 5); edge = np.clip(m - blur(m, s.W / 260), 0, 1); m = m * np.clip(strength + .10 * n + .45 * edge, 0, 1); s.a += (np.array(col, np.float32) - s.a) * m[..., None]
    def draw(s, fn, col, k=.92): im = Image.new("L", (s.W, s.H), 0); fn(ImageDraw.Draw(im)); s.lay(im, col, k)
    def petal(s, x, y, L, w, turn, col, k=.92):
        P = []
        for t in np.linspace(0, PI2, 60): u, v = math.cos(t) * L, math.sin(t) * w * (1 - .32 * math.cos(t)); P.append((x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)))
        s.draw(lambda d: d.polygon(P, fill=255), col, k); return P
    def leaf(s, x, y, L, turn, col=GRN):
        s.petal(x, y, L, L * .36, turn, col, .86); s.draw(lambda d: d.line([(x - .9 * L * math.cos(turn), y - .9 * L * math.sin(turn)), (x + .8 * L * math.cos(turn), y + .8 * L * math.sin(turn))], fill=255, width=max(2, int(L * .07))), DEEP, .8)
    def lemon(s, x, y, L, turn):
        P = []
        for t in np.linspace(0, PI2, 90): c, q = math.cos(t), math.sin(t); r = 1 + .20 * max(0, c) ** 14 + .09 * max(0, -c) ** 14; u, v = c * L * r, q * L * .72; P.append((x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)))
        s.draw(lambda d: d.polygon(P, fill=255), YEL, .95); s.petal(x + L * .18 * math.sin(turn), y + L * .28 * math.cos(turn), L * .72, L * .30, turn, ORG, .42); s.petal(x - L * .15, y - L * .28, L * .36, L * .12, turn, (255, 236, 150), .9); s.draw(lambda d: d.line(P + P[:2], fill=255, width=max(3, int(L * .065)), joint="curve"), DEEP, .85)
    def flower(s, x, y, r, col=WHITE):
        for j in range(5): a = j * PI2 / 5 + .3; s.petal(x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), r * .48, r * .30, a, BLUE if col == WHITE else col, .85)
        s.draw(lambda d: d.ellipse((x - r * .27, y - r * .27, x + r * .27, y + r * .27), fill=255), YEL)
    def ring(s, r, w, col, k=.9): c = s.W / 2; s.draw(lambda d: d.ellipse((c - r, c - r, c + r, c + r), outline=255, width=int(w)), col, k)
    def image(s): return Image.fromarray(np.clip(s.a * (1 + .012 * blur(s.q.standard_normal((s.H, s.W)), 2)[..., None] * 3), 0, 255).astype(np.uint8))


def plate_art(kind=0, S_=1800):
    """the rim painted, the middle left white for a name"""
    b = Brush(S_, seed=5 + kind); c = S_ / 2; b.ring(c * .985, c * .030, BLUE); b.ring(c * .925, c * .008, DEEP); b.ring(c * .665, c * .007, DEEP); b.ring(c * .645, c * .016, YEL if kind != 2 else RED); b.ring(c * .622, c * .006, DEEP); pt = lambda a, r: (c + c * r * math.cos(a), c + c * r * math.sin(a))
    if kind in (0, 3):
        n = 9 if kind == 0 else 12
        for k in range(n):
            a = k * PI2 / n
            b.draw(lambda d: d.line([pt(a + t, .80 + .045 * math.sin(t * n)) for t in np.linspace(0, PI2 / n, 30)], fill=255, width=int(c * .012)), GRN)
            for q, r, t in ((.20, .87, .6), (.30, .74, -.5), (.68, .86, 2.4), (.80, .73, -2.3), (.52, .885, .1)): x, y = pt(a + q * PI2 / n, r); b.leaf(x, y, c * .058, a + t + 1.57, (GRN, LGRN)[int(q * 10) % 2])
            x, y = pt(a, .795); b.lemon(x, y, c * (.088 if kind == 0 else .066), a + .9) if kind == 0 or k % 2 == 0 else b.petal(x, y, c * .07, c * .066, a, ORG, .92)
            x, y = pt(a + PI2 / n * .5, .80); b.flower(x, y, c * .046)
    elif kind == 1:                                                                                      # fish, nose to tail, and waves
        n = 7
        for k in range(n):
            a = k * PI2 / n; x, y = pt(a, .795); t = a + math.pi / 2; b.petal(x, y, c * .155, c * .062, t, BLUE, .86); fx, fy = x - c * .175 * math.cos(t), y - c * .175 * math.sin(t); [b.petal(fx, fy, c * .058, c * .022, t + s * .75 + math.pi, DEEP, .88) for s in (-1, 1)]; [b.draw(lambda d, u=u: d.arc((x + c * u * math.cos(t) - c * .035, y + c * u * math.sin(t) - c * .035, x + c * u * math.cos(t) + c * .035, y + c * u * math.sin(t) + c * .035), math.degrees(t) - 60, math.degrees(t) + 60, fill=255, width=int(c * .008)), WHITE, .9) for u in (-.06, 0, .05)]
            ex, ey = x + c * .105 * math.cos(t), y + c * .105 * math.sin(t); b.draw(lambda d: d.ellipse((ex - c * .014, ey - c * .014, ex + c * .014, ey + c * .014), fill=255), YEL); x, y = pt(a + PI2 / n / 2, .87); b.leaf(x, y, c * .035, t, LGRN); x, y = pt(a + PI2 / n / 2, .74); b.petal(x, y, c * .030, c * .014, t, ORG)
    else:                                                                                                # a chequer of diamonds with suns
        n = 14
        for k in range(n):
            a = k * PI2 / n; x, y = pt(a, .795); t = a; P = [pt(a - PI2 / n * .46, .795), pt(a, .905), pt(a + PI2 / n * .46, .795), pt(a, .685)]
            b.draw(lambda d: d.polygon(P, fill=255), BLUE if k % 2 else YEL, .85); b.flower(x, y, c * .055, WHITE if not k % 2 else RED)
            for r in (.885, .705): x, y = pt(a + PI2 / n / 2, r); b.petal(x, y, c * .030, c * .018, a + 1.57, GRN)
    return b.image()


def tile_art(i, S_=700):
    """one small painted tile; i: sun, two lemons, fork and fish, boat, plate, key, flowers, house"""
    b = Brush(S_, seed=40 + i); s = S_; c = s / 2; b.draw(lambda d: d.rectangle((s * .045, s * .045, s * .955, s * .955), outline=255, width=int(s * .030)), BLUE); [b.petal(s * x, s * y, s * .085, s * .035, t, YEL, .95) for x, y, t in ((.14, .14, .78), (.86, .14, 2.36), (.14, .86, -.78), (.86, .86, -2.36))]
    line = lambda P, w, col, k=.9: b.draw(lambda d: d.line([(s * x, s * y) for x, y in P], fill=255, width=int(s * w), joint="curve"), col, k)
    if i == 0:
        for k in range(12): a = k * PI2 / 12; b.petal(c + s * .285 * math.cos(a), c + s * .285 * math.sin(a), s * (.085 if k % 2 else .065), s * .030, a, ORG if k % 2 else YEL)
        b.draw(lambda d: d.ellipse((c - s * .17, c - s * .17, c + s * .17, c + s * .17), fill=255), YEL); b.ring(s * .17, s * .016, DEEP); [b.draw(lambda d, x=x: d.ellipse((s * x - 11, s * .465 - 14, s * x + 11, s * .465 + 14), fill=255), DEEP) for x in (.435, .565)]; b.draw(lambda d: d.arc((s * .41, s * .43, s * .59, s * .60), 25, 155, fill=255, width=int(s * .018)), DEEP)
    elif i == 1:
        line([(.50, .20), (.40, .34)], .018, GRN); line([(.50, .20), (.62, .36)], .018, GRN); b.leaf(s * .36, s * .22, s * .10, 3.4); b.leaf(s * .64, s * .22, s * .10, -.2, LGRN); b.lemon(s * .37, s * .56, s * .165, 1.9); b.lemon(s * .64, s * .58, s * .165, 1.25)
    elif i == 2:
        b.petal(s * .53, s * .60, s * .23, s * .095, 0, BLUE); [b.petal(s * .25, s * .60, s * .085, s * .032, 3.14 + t, DEEP) for t in (-.7, .7)]; b.draw(lambda d: d.ellipse((s * .66, s * .565, s * .69, s * .595), fill=255), YEL); [b.draw(lambda d, x=x: d.arc((s * x, s * .54, s * (x + .07), s * .66), -70, 70, fill=255, width=int(s * .012)), WHITE) for x in (.40, .47, .54)]; b.lemon(s * .68, s * .33, s * .085, .6); b.leaf(s * .48, s * .32, s * .09, 3.5); b.leaf(s * .34, s * .36, s * .07, 2.7, LGRN)
    elif i == 3:
        b.draw(lambda d: d.polygon([(s * .22, s * .62), (s * .78, s * .62), (s * .68, s * .745), (s * .32, s * .745)], fill=255), RED); b.draw(lambda d: d.polygon([(s * .52, s * .20), (s * .52, s * .58), (s * .76, s * .58)], fill=255), YEL); b.draw(lambda d: d.polygon([(s * .48, s * .26), (s * .48, s * .58), (s * .29, s * .58)], fill=255), BLUE, .75); line([(.50, .17), (.50, .62)], .016, DEEP); [line([(x, .80 + .012 * math.sin(x * 40)) for x in np.linspace(.2, .8, 30)], .016, BLUE)]
    elif i == 4: b.ring(s * .27, s * .030, BLUE); b.ring(s * .175, s * .012, DEEP); [b.petal(c + s * .222 * math.cos(k * .785), c + s * .222 * math.sin(k * .785), s * .035, s * .022, k * .785 + 1.57, YEL if k % 2 else GRN) for k in range(8)]; b.flower(c, c, s * .10)
    elif i == 5: b.draw(lambda d: d.ellipse((s * .36, s * .20, s * .64, s * .48), outline=255, width=int(s * .045)), DEEP); line([(.50, .47), (.50, .80)], .045, DEEP); line([(.50, .78), (.62, .78)], .045, DEEP); line([(.50, .68), (.59, .68)], .04, DEEP); b.flower(c, s * .34, s * .062); b.leaf(s * .30, s * .62, s * .08, 1.2); b.leaf(s * .70, s * .56, s * .07, 1.9, LGRN)
    elif i == 6: [line([(.50, .82), (x, y)], .014, GRN) for x, y in ((.33, .38), (.50, .30), (.68, .40))]; b.flower(s * .33, s * .36, s * .115); b.flower(s * .68, s * .38, s * .115, RED); b.flower(s * .50, s * .27, s * .10, ORG); b.leaf(s * .38, s * .66, s * .09, 3.9); b.leaf(s * .62, s * .66, s * .09, -.8, LGRN)
    else: b.draw(lambda d: d.rectangle((s * .30, s * .42, s * .70, s * .77), fill=255), ORG, .7); b.draw(lambda d: d.pieslice((s * .34, s * .22, s * .66, s * .60), 180, 360, fill=255), BLUE); b.draw(lambda d: d.rounded_rectangle((s * .44, s * .56, s * .56, s * .77), int(s * .06), fill=255), DEEP); [b.draw(lambda d, x=x: d.rectangle((s * x, s * .49, s * (x + .06), s * .57), fill=255), DEEP) for x in (.345, .595)]; b.leaf(s * .25, s * .68, s * .09, -1.4); b.leaf(s * .76, s * .66, s * .10, -1.7, LGRN)
    return b.image()


# ---------------------------------------------------------------- things on the table
RIM = [(.0001, .010), (.078, .010), (.090, .0125), (.100, .0185), (.146, .0285), (.150, .0275), (.149, .025), (.100, .013), (.090, .007), (.070, .003), (.066, 0), (.0001, .003)]
def dish(kind, at=(0, 0, .0), turn=0): m = printed("maj%d" % kind, picture("maj%d" % kind, plate_art(kind)), (.30, .30), None, (.09, .17), .02, .04, 300, 1.0); o = lathe("plate", rounded(RIM, .003), m, 220); o.location = at; o.rotation_euler[2] = math.radians(turn); return o


def lemony():
    """the scanned lemon, as yellow as one off the tree"""
    for m in bpy.data.materials:
        if "lemon" in m.name.lower() and m.use_nodes and not m.get("done") and "leaf" not in m.name:
            n, l = m.node_tree.nodes, m.node_tree.links; b = next((x for x in n if x.type == "BSDF_PRINCIPLED"), None)
            if not b or not b.inputs["Base Color"].links: continue
            src = b.inputs["Base Color"].links[0].from_socket; h = n.new("ShaderNodeHueSaturation"); h.inputs["Hue"].default_value = .522; h.inputs["Saturation"].default_value = 1.12; h.inputs["Value"].default_value = 2.1; l.new(src, h.inputs["Color"]); l.new(h.outputs[0], b.inputs["Base Color"]); b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.01, .006, .001); m["done"] = 1


def foliage():
    """a lemon leaf: dark and waxy above, pale below, its veins just showing, light coming through"""
    m, n, l, b = principled("limb", (.020, .085, .016), .30); b.inputs["Coat Weight"].default_value = .25; uv = n.new("ShaderNodeUVMap"); s = n.new("ShaderNodeSeparateXYZ"); l.new(uv.outputs[0], s.inputs[0])
    def ma(op, a, c=0.0):
        q = n.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, c)): (l.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v))
        return q.outputs[0]
    off = ma("ABSOLUTE", ma("SUBTRACT", s.outputs[0], .5)); rib = ma("SUBTRACT", 1.0, ma("MULTIPLY", off, 26.0)); side = ma("SUBTRACT", ma("ABSOLUTE", ma("SINE", ma("MULTIPLY", ma("SUBTRACT", s.outputs[1], ma("MULTIPLY", off, .55)), 30.0))), .0); vein = ma("MAXIMUM", rib, ma("MULTIPLY", ma("SUBTRACT", .16, side), 4.0)); q = n.new("ShaderNodeClamp"); l.new(vein, q.inputs[0]); bump_from(n, l, b, q.outputs[0], .35, -.0012)
    at = n.new("ShaderNodeVertexColor"); at.layer_name = "Tint"; o = n.new("ShaderNodeObjectInfo"); g = n.new("ShaderNodeNewGeometry"); tc = n.new("ShaderNodeTexCoord"); v = noise(n, l, 14, 3, tc.outputs["Object"], .3, .7); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (.016, .070, .014, 1); mx.inputs["B"].default_value = (.060, .150, .026, 1); l.new(v, mx.inputs["Factor"]); m2 = n.new("ShaderNodeMix"); m2.data_type = "RGBA"; l.new(mx.outputs["Result"], m2.inputs["A"]); m2.inputs["B"].default_value = (.20, .30, .09, 1); l.new(ma("MULTIPLY", q.outputs[0], .45), m2.inputs["Factor"]); m3 = n.new("ShaderNodeMix"); m3.data_type = "RGBA"; l.new(m2.outputs["Result"], m3.inputs["A"]); m3.inputs["B"].default_value = (.13, .22, .07, 1); l.new(g.outputs["Backfacing"], m3.inputs["Factor"]); l.new(m3.outputs["Result"], b.inputs["Base Color"])
    t = n.new("ShaderNodeBsdfTranslucent"); t.inputs["Color"].default_value = (.30, .46, .035, 1); x = n.new("ShaderNodeMixShader"); x.inputs["Fac"].default_value = .38; l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m


def boughs(kind, lf, seed=8):
    """what hangs over the table: some in the picture, more behind the camera so the light comes through leaves"""
    q = np.random.default_rng(seed); bark = principled("bark", (.13, .09, .055), .85)[0]; P, D = [], []; near = 30 if kind != "shade" else 0
    for i in range(near + 34):
        fr = i < near; a = Vector((q.uniform(-1.05, 1.05), q.uniform(.55, 1.25), q.uniform(.62, .86))) if fr else Vector((q.uniform(-1.8, .8), q.uniform(-.6, 1.8), q.uniform(1.35, 2.0))); dr = Vector((q.normal(0, 1), q.normal(0, .5), q.uniform(-.8, -.05) if fr else q.normal(0, .3))).normalized(); ln = q.uniform(.24, .50); pts = [a + dr * ln * t + Vector((0, 0, -.13 * t * t)) for t in np.linspace(0, 1, 14)]; tube("bough", pts, .0042, bark)
        for k, p in enumerate(pts[1:]):
            for j in range(3): P.append(p); w = Vector(q.normal(0, .8, 3)); D.append(dr * .55 + w + Vector((0, 0, -.25)))
        if fr and q.random() < .62: load("lemon", pts[-1] - Vector((0, 0, .055)), (180 + q.normal(0, 10), q.normal(0, 10), q.uniform(0, 360)), 1.05)
    leaves("pergola", P, D, .098, lf, .55)


def cloth_and_things(night=False):
    lin = scanned("linen", "rough_linen", .42, (1, .97, .91), .5, 1.0, 1, (.8, .95), .55, .0014); q = np.random.default_rng(2); bpy.ops.mesh.primitive_grid_add(x_subdivisions=300, y_subdivisions=300, size=2.8, location=(0, .0, 0)); tb = bpy.context.active_object; co = np.empty(len(tb.data.vertices) * 3); tb.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); k = 301; co[:, 2] += (.0018 * smooth_noise((k, k), 16, 2) + .0010 * smooth_noise((k, k), 5, 8)).ravel()[:len(co)]; tb.data.vertices.foreach_set("co", co.ravel()); tb.data.materials.append(lin); bpy.ops.object.shade_smooth(); tb.scale[1] = .62; tb.location[1] = -.05
    lathe("charger", rounded([(.0001, .003), (.12, .003), (.168, .010), (.172, .009), (.168, .006), (.12, 0), (.0001, 0)], .002), scanned("ch", "wood_table_001", .5, (.95, .80, .62), .9, .9, 1, (.5, .7), .4, .001), 200); dish(0, (0, 0, .006), -6)
    g = glass("wineglass", (1, 1, 1), 1.48); w = principled("wine", (.78, .60, .20), .02)[0]; wb = w.node_tree.nodes["Principled BSDF"]; wb.inputs["Transmission Weight"].default_value = 1; wb.inputs["IOR"].default_value = 1.34; wb.inputs["Base Color"].default_value = (.98, .90, .55, 1); o = lathe("glass", rounded([(.0001, .002), (.030, .0015), (.034, .003), (.012, .006), (.0042, .014), (.0038, .080), (.008, .092), (.028, .112), (.036, .140), (.034, .180), (.029, .210), (.0281, .210), (.0329, .180), (.0347, .140), (.027, .1135), (.0001, .097)], .002), g, 130, 70); o.location = (.205, .235, .002); c = lathe("wine", [(.0001, .098), (.0265, .1140), (.0342, .140), (.0338, .158), (.0001, .158)], w, 120, 60); c.location = (.205, .235, .002)
    if not night:                                                                                        # a white jug with blue bands
        wh, bl = principled("glz", (.88, .85, .76), .12)[0], principled("glb", (.02, .09, .36), .14)[0]; J = (-.30, .40, .002); pr = lambda z: .052 + .026 * math.sin(math.pi * min(1, z / .17) ** .8) - .012 * max(0, (z - .17) / .06) + .012 * max(0, (z - .21) / .03) ** 2; j = lathe("jug", [(.0001, .001), (.050, .001)] + [(pr(z), z) for z in np.linspace(.004, .240, 40)] + [(pr(z) - .004, z) for z in np.linspace(.240, .05, 20)] + [(.0001, .05)], wh, 140); j.location = J
        for z, t in ((.040, .004), (.052, .0015), (.178, .0015), (.190, .004)): r = lathe("band", [(pr(z - t) + .0004, z - t), (pr(z) + .0009, z), (pr(z + t) + .0004, z + t)], bl, 140); r.location = J
        tube("handle", [(J[0] - .070 - .050 * math.sin(math.pi * t), J[1] - .01, .205 - .135 * t) for t in np.linspace(0, 1, 26)], .0085, wh)
    L = [(.215, -.045, .034, 90, 10, 30), (.265, .035, .036, 82, 30, 140), (-.235, .03, .034, 95, 0, -50), (-.115, .245, .036, 88, 20, 80), (.02, .285, .036, 92, 0, 200), (-.045, .262, .080, 70, 0, 20)]
    for x, y, z, a, b, c_ in L: load("lemon", (x, y, z), (a, b, c_), 1.02)
    P, D = [], []
    for x, y, z, *_ in L[:5]:
        for k in range(3): a = q.uniform(0, 6.3); P.append((x + .03 * math.cos(a), y + .03 * math.sin(a), .020)); D.append((math.cos(a), math.sin(a), q.uniform(.0, .35)))
    lf = foliage(); leaves("loose", P, D, .085, lf, .5); return lf


VIEW = {"tall": ((.01, -.58, .47), (0, .17, .092), 36), "wide": ((.02, -.86, .50), (0, .30, .066), 34)}
def setup(kind):
    r = bpy.context.scene.render
    if kind == "wide": r.resolution_x, r.resolution_y = (960, 540) if TEST else (1760, 990)
    a, b, f = VIEW[kind]; cam = camera(a, b, f, 5.0, .78); cam.data.clip_end = 20000; bpy.context.view_layer.update(); R = .150 * .600; Q = [(x, y) for x, y in ((-R, R), (R, R), (R, -R), (-R, -R))]; json.dump({"at": [(lambda v: [round(v.x, 5), round(1 - v.y, 5)])(wcv(bpy.context.scene, cam, Vector((x, y, .0165)))) for x, y in Q]}, open(os.path.join(OUT, NAME + ".json"), "w")); return cam


def lunch(kind):
    day(float(os.environ.get("TURN", 32)), .62, (1.10, 1.0, .88)); sun("sun", 122, 47, 10.0, .53, (1, .90, .70)); terrace(1.62, -.45, .40); lf = cloth_and_things(); boughs(kind, lf); lemony(); area("bounce", (.3, -1.2, .8), (0, 0, .05), (1.6, 1.0), 26, (1, .86, .66)); cam = setup(kind); e0, t0 = Vector(VIEW[kind][0]), Vector(VIEW[kind][1]); foc = cam.constraints[0].target if cam.constraints else None
    if TEST or ONLY: F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); (place(cam, foc, e0, t0, float(os.environ["AT"])) if "AT" in os.environ else None); render_still(F); soften(F, .4); return
    D = os.path.join(OUT, NAME); os.makedirs(D, exist_ok=True); lo, hi = (int(v) for v in FR.split("-")) if FR else (0, N); bpy.context.scene.cycles.samples = 110
    for i in range(lo, hi):
        F = os.path.join(D, "%03d.jpg" % i)
        if os.path.exists(F): continue
        place(cam, foc, e0, t0, i / (N - 1)); G = os.path.join(D, "f.png"); render_still(G); soften(G, .4); Image.open(G).convert("RGB").save(F, quality=95)


def place(cam, foc, e0, t0, t):
    """from up among the lemons down to the plate, slowing all the way"""
    k = 1 - (1 - t) ** 3; k = k * k * (3 - 2 * k) * .35 + k * .65; e = e0 + Vector((-.10, -.10, .22)) * (1 - k); T_ = t0 + Vector((-.10, 1.05, .66)) * (1 - k) ** 1.15; d = (T_ - e).normalized(); cam.constraints.clear(); cam.location = e; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.data.dof.focus_object = None; cam.data.dof.focus_distance = .78 + .34 * (1 - k); bpy.context.view_layer.update()


def night(kind):
    day(210, .045, (.62, .74, 1.25), 3.0, "qwantani_dusk_2_puresky"); terrace(1.62, -.45, .40); lf = cloth_and_things(True); boughs(kind, lf); lemony(); q = np.random.default_rng(5); bulb = principled("bulb", (1, .7, .35), .3)[0]; b = bulb.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .60, .24, 1); b.inputs["Emission Strength"].default_value = 26
    for s, (y, z) in enumerate(((.95, .78), (1.30, .92))):
        P = [(x, y + .05 * math.sin(x * 3), z - .10 * math.cos(x * 5.2 + s)) for x in np.linspace(-1.4, 1.4, 90)]; tube("wire", P, .0016, principled("wire", (.02, .02, .02), .6)[0])
        for x, yy, zz in P[4::7]: ball((x, yy, zz - .018), .0115, bulb, 24)
    lamp = bpy.data.lights.new("lamp", "POINT"); lamp.energy = 7; lamp.color = (1, .62, .30); lamp.shadow_soft_size = .02; o = bpy.data.objects.new("lamp", lamp); o.location = (-.215, .175, .150); bpy.context.scene.collection.objects.link(o)      # a candle in a glass
    h = lathe("holder", rounded([(.0001, .001), (.034, .001), (.040, .012), (.042, .090), (.0405, .090), (.0385, .014), (.0001, .008)], .002), glass("holder", (1, 1, 1), 1.45), 110); h.location = (-.215, .175, .002); w = principled("wax", (.92, .80, .58), .5)[0]; w.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .6; c = lathe("wax", rounded([(.0001, .008), (.030, .008), (.030, .058), (.0001, .056)], .002), w, 90); c.location = (-.215, .175, .002); fm = principled("fl", (1, .7, .3), .5)[0]; b = fm.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .55, .16, 1); b.inputs["Emission Strength"].default_value = 60; f = lathe("flame", [(.0001, 0), (.0042, .006), (.0046, .011), (.0025, .022), (.0001, .032)], fm, 40); f.location = (-.215, .175, .062); f.visible_shadow = False
    area("warm", (.5, -.9, 1.3), (0, 0, 0), (1, 1), 5, (1, .72, .46)); setup(kind); F = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F); soften(F, .9)


def flat(w, h, H): r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (w // 2, h // 2) if TEST else (w, h); c = camera((0, 0, 6), (0, .0001, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = H * max(w, h) / h; c.rotation_euler = (0, 0, 0); c.constraints.clear(); return c
def noon(): sky("spiaggia_di_mondello", .55, 32, False); sun("sun", 142, 50, 5.4, .8, (1, .90, .74))
def catcher(col=(.86, .82, .74)): bpy.context.scene.render.film_transparent = True; g = mesh("catch", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], principled("c", col, .9)[0], None, False); g.is_shadow_catcher = True
def out(): render_still(os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"))


def over_dish(k): noon(); catcher(); dish(int(k)); flat(900, 900, .345); out()
def linen(): noon(); mesh("g", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], scanned("linen", "rough_linen", .42, (1, .97, .91), .5, 1.0, 1, (.8, .95), .55, .0014), None, False); flat(1000, 1000, .42); out()
def shade(): sun("sun", 122, 47, 5, .6, (1, 1, 1)); mesh("g", [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], principled("w", (.8, .8, .8), 1)[0], None, False); boughs("shade", foliage()); [setattr(o, "visible_camera", False) for o in bpy.data.objects if o.name.startswith(("pergola", "bough"))]; c = flat(900, 1500, 2.3); c.location = (.25, .35, 6); out()
def tiles():
    noon(); catcher((.7, .6, .5)); g = .1035
    for i in range(8): m = printed("t%d" % i, picture("t%d" % i, tile_art(i)), (.1, .1), None, (.07, .16), .02, .05, 260, 1.0); o = card("t%d" % i, .1, .1, .008, m, .0022); o.location = ((i % 4 - 1.5) * g, (.5 - i // 4) * g, .004); o.rotation_euler = [math.radians(v) for v in (rng.normal(0, .5), rng.normal(0, .5), 0)]
    flat(1600, 800, 2 * g); out()


def fruit(): noon(); catcher(); load("lemon", (0, 0, .034), (90, 0, 62), 1.05); lemony(); leaves("l", [(-.052, .030, .018), (-.045, .038, .012)], [(-.55, .75, .10), (.35, .95, .02)], .115, foliage(), .5); r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (450, 450) if TEST else (900, 900); camera((0, -.55, 1.15), (-.01, .025, .015), 200, None); out()


def bottle():
    """close on the label, which is left empty"""
    day(32, .7, (1.08, 1, .9)); sun("sun", 212, 42, 7.0, .6, (1, .88, .68)); g = principled("bg", (.10, .22, .045), .04)[0]; b = g.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = .82; b.inputs["IOR"].default_value = 1.5; prof = [(.0001, 0), (.034, 0), (.0375, .004), (.0375, .185), (.034, .208), (.0165, .240), (.0140, .262), (.0140, .300), (.0158, .302), (.0158, .310), (.0125, .312)]; lathe("bottle", rounded(prof, .003), g, 200); wn = principled("wn", (.75, .62, .16), .2)[0]; lathe("inner", [(.0001, .006), (.0345, .008), (.0345, .180), (.0300, .205), (.0125, .240), (.0001, .240)], wn, 140); lathe("capsule", rounded([(.0150, .262), (.0150, .300), (.0168, .302), (.0168, .312), (.0001, .3125)], .001), principled("cap", (.84, .62, .08), .35)[0], 120)
    R, Z0, Z1, A = .03775, .022, .160, 1.22; lb = scanned("label", "Paper003", .25, (1.0, .97, .88), .8, 1.05, 1, (.7, .85), .4, .0004); V, F = [], []; k = 60
    for i in range(k + 1): a = -math.pi / 2 - A + 2 * A * i / k; V += [(R * math.cos(a), R * math.sin(a), Z0), (R * math.cos(a), R * math.sin(a), Z1)]
    for i in range(k): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    mesh("label", V, F, lb, None, True); lin = scanned("linen", "rough_linen", .42, (1, .97, .91), .5, 1.0, 1, (.8, .95), .55, .0014); box("table", (3, 1.2, .02), (0, .2, -.01), lin, .004); terrace(1.62, -.45, .40)
    for x, y, a, c in ((.075, .03, 90, 40), (.105, .10, 80, 150), (-.085, .06, 92, -40)): load("lemon", (x, y, .034), (a, 10, c), 1.0)
    lemony(); lf = foliage(); leaves("l", [(.06, .0, .012), (-.07, .03, .012), (.09, .05, .02)], [(.8, -.5, .1), (-.8, -.4, .1), (.5, -.6, .3)], .085, lf, .5); r = bpy.context.scene.render; r.resolution_x, r.resolution_y = (540, 800) if TEST else (1080, 1600); cam = camera((0, -.62, .165), (0, 0, .098), 126, 4.0, .58); cam.data.clip_end = 20000; bpy.context.view_layer.update(); f = lambda x, z: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(wcv(bpy.context.scene, cam, Vector((x, -math.sqrt(R * R - x * x), z)))); json.dump({"at": [f(-.029, Z1), f(.029, Z1), f(.029, Z0), f(-.029, Z0)]}, open(os.path.join(OUT, "bottle.json"), "w")); F_o = os.path.join(OUT, NAME + ("-test" if TEST else "") + ".png"); render_still(F_o); soften(F_o, .4)


if __name__ == "__main__":
    reset(540, 960, 48) if TEST else reset(1080, 1920, 320); bpy.context.scene.cycles.adaptive_threshold = .04 if TEST else .01; k, _, v = NAME.partition("-")
    {"lunch": lambda: lunch(v), "night": lambda: night(v), "dish": lambda: over_dish(v), "bottle": bottle, "fruit": fruit, "linen": linen, "shade": shade, "tiles": tiles}[k]()
