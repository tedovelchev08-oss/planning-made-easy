"""The Meadow: five kinds of wild flower, each with a field, a colour and an hour of its own.
  blender -b --python-use-system-env -P meadow.py -- <what> <out dir> [test] [from-to]
  look                      the five flowers close to, side by side
  field-<kind>-<tall|wide>  a field: mixed poppy gold cosmos corn daisy
  open-tall | open-wide     the opening, 112 frames: up out of the grass
The skies are photographs (Poly Haven, CC0): blender-library/skies."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT = ARGS[0]; OUT = ARGS[1]
from bold_ideas import *
from bold_ideas import I
import mathutils
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS; SPAN = next((tuple(map(int, a.split("-"))) for a in ARGS[2:] if a.count("-") == 1 and a.replace("-", "").isdigit()), None)
SKIES = r"C:\Users\tedov\Desktop\Work\blender-library\skies"; F = 112; WIDE = "wide" in WHAT; SPREAD = .72 if WIDE else .50; ease = lambda t: t * t * (3 - 2 * t)


# ---------------------------------------------------------------- petals
def petal(P, a, L, W, lift, shape, tip=lambda x: 0, cup=.1, crease=0, wave=0, seed=0, k=(16, 15), foot=.004, z0=0):
    """one petal, from the heart outwards at angle a. lift(t): how far it leans from upright, in degrees; shape(t): its width; tip(x): how much shorter it is at x"""
    V, Fc, U = P; q = np.random.default_rng(seed); ph = q.uniform(0, 6.28, 6); i0 = len(V); A, B = k
    for i in range(B):
        x = i / (B - 1) * 2 - 1; r = foot; z = z0; l = L * (1 - tip(x)); last = 0
        for j in range(A):
            t = j / (A - 1); g = math.radians(lift(t)) ; r += math.sin(g) * l / (A - 1) * (j > 0); z += math.cos(g) * l / (A - 1) * (j > 0); w = W * shape(t)
            n = cup * w * x * x + wave * L * t ** 2.2 * (math.sin(x * 3.1 + ph[0]) + .55 * math.sin(x * 7.3 + ph[1]) + .3 * math.sin(x * 15 + t * 6 + ph[2])) + crease * L * t ** .6 * (.5 * math.sin(x * 21 + 2.2 * math.sin(t * 5 + ph[3])) + .35 * math.sin(x * 37 + t * 9 + ph[4]) * math.sin(t * 13 + ph[5]))
            rr = r - n * math.cos(g); zz = z + n * math.sin(g); V.append((rr * math.cos(a) - w * x * math.sin(a), rr * math.sin(a) + w * x * math.cos(a), zz)); U.append((x * .5 + .5, t))
    Fc += [(i0 + i * A + j, i0 + (i + 1) * A + j, i0 + (i + 1) * A + j + 1, i0 + i * A + j + 1) for i in range(B - 1) for j in range(A - 1)]


def skin(P, mat):
    V, Fc, U = P; return mesh("petals", V, Fc, mat, [U[i] for f in Fc for i in f], True, 180)


def hair(at, n, r, h, w, mat, q, out=1.0, bead=None, spread=1.0):
    """stamens: threads round the heart, each with a grain on top"""
    L = []; E = []
    for _ in range(n): a = q.uniform(0, 6.283); s = r * math.sqrt(q.random()) * spread; b = Vector((s * math.cos(a), s * math.sin(a), 0)); d = Vector((math.cos(a) * out * q.uniform(.5, 1.3), math.sin(a) * out * q.uniform(.5, 1.3), 1)).normalized(); l = h * q.uniform(.7, 1.15); L.append((Vector(at) + b, d, (d.y, -d.x, .1), l, w, .1)); E.append(Vector(at) + b + d * l)
    O_ = [feathers("thread", L, mat, 3)]
    if bead: me = kept(ball((0, 0, 0), bead[0], bead[1], 8)); O_ += [again(me, e, tuple(q.uniform(0, 3, 3)), (1, 1, 1.7)) for e in E]
    return O_


def stalk(q, h, r, mat, bend=.10):
    b = q.normal(0, bend, 2); P = [(b[0] * t * t * h, b[1] * t * t * h, h * t) for t in np.linspace(0, 1, 10)]; return tube("stalk", P, r, mat), Vector(P[-1]), (Vector(P[-1]) - Vector(P[-2])).normalized()


def fuzz(P0, P1, n, l, mat, q, w=.0005):
    """the fine down on a poppy's stem"""
    L = []
    for _ in range(n): t = q.random(); a = q.uniform(0, 6.28); L.append((Vector(P0(t)), (math.cos(a), math.sin(a), .25), (0, 0, 1), l * q.uniform(.6, 1.2), w, .1))
    return feathers("down", L, mat, 2)


def heads(kind, M, q, close=False, open_=None):
    """one flower, its foot at the origin, looking up"""
    k = (26, 41) if close else (11, 13); P = ([], [], []); s = int(q.integers(1e6)); L = []; o = q.uniform(.85, 1.12) if open_ is None else open_
    if kind == "poppy":
        for i in range(4):
            out = i % 2; petal(P, i * 1.571 + q.normal(0, .10), .066 * (1.06 if out else .98), .058 * (1.1 if out else .98), lambda t, o=o, u=out: (24 + 48 * o * t ** .55 + 26 * o * t ** 2.4 + 6 * u), lambda t: (.16 + .84 * math.sin(min(1, t * 1.02) * 1.72) ** .8) * (1 - .10 * t ** 6), lambda x: .22 * abs(x) ** 2.6, .10, .011, .034, s + i, k, .005, .001 * (3 - i))
        L.append(skin(P, M["poppy%d" % int(q.integers(3))])); L.append(lathe("pod", [(0, 0), (.008, .001), (.0125, .010), (.0125, .017), (.015, .0185), (.0145, .021), (0, .0225)], M["pod"], 20)); L += hair((0, 0, .003), 90 if close else 36, .012, .020, .0005, M["black"], q, 1.0, (.0017, M["black"]))
    elif kind == "gold":
        for i in range(5): petal(P, i * 1.2566 + q.normal(0, .06), .068, .042, lambda t, o=o: 30 + 46 * o * t ** .55 + 20 * o * t ** 3, lambda t: (.12 + .88 * math.sin(min(1, t) * 1.80) ** .9), lambda x: .20 * abs(x) ** 2.4, .16, .0035, .016, s + i, k, .003, .0006 * i)
        L.append(skin(P, M["gold%d" % int(q.integers(3))])); L += hair((0, 0, .002), 40 if close else 14, .005, .016, .0009, M["gold0"], q, .45, (.0014, M["gold0"]))
    elif kind == "cosmos":
        for i in range(8): petal(P, i * .7854 + q.normal(0, .035), .053 * q.uniform(.95, 1.05), .0225, lambda t, o=o, d=q.normal(0, 5): 58 + 26 * o * t ** .5 + 8 * o * t ** 3 + d, lambda t: (.20 + .80 * math.sin(min(1, .08 + t * .92) * 1.95) ** 1.1), lambda x: .10 * abs(x) ** 3 + .045 * (.5 + .5 * math.cos(x * 7.4)) ** 2, .10, .0050, .012, s + i, k, .006, .0004 * (i % 2))
        L.append(skin(P, M["cosmos%d" % int(q.choice(4, p=[.42, .25, .18, .15]))])); L.append(ball((0, 0, .002), .0085, M["yolk"], 20)); L[-1].scale = (1, 1, .5); L += hair((0, 0, .003), 60 if close else 22, .0085, .007, .0008, M["yolk"], q, .35, (.0011, M["yolk"]))
    elif kind == "daisy":
        n = int(q.integers(20, 27))
        for i in range(n): petal(P, i * 6.283 / n + q.normal(0, .05), .034 * q.uniform(.9, 1.06), .0052, lambda t, o=o, d=q.normal(0, 7): 66 + 24 * o * t ** .5 + 10 * t ** 3 + d, lambda t: min(1, .45 + t * 2) * (1 - .75 * max(0, t - .82) ** 1.5 * 9), lambda x: .03 * x * x, .22, .0016, .006, s + i, (12, 7) if close else (6, 4), .0085, .0004 * (i % 3))
        L.append(skin(P, M["daisy"])); me = kept(ball((0, 0, 0), .00105, M["yolk"], 8 if close else 5)); n = 320 if close else 90; L += [again(me, (.0102 * math.sqrt(i / n) * math.cos(i * 2.39996), .0102 * math.sqrt(i / n) * math.sin(i * 2.39996), .0052 * (1 - (i / n)) ** .6 + .0004), (0, 0, 0), (1, 1, 1.4) if close else (1.8, 1.8, 1.8)) for i in range(n)]; L.append(lathe("disc", [(0, .0052), (.005, .0045), (.0102, .0005), (.010, -.002), (0, -.003)], M["yolk"], 20))
    elif kind == "corn":
        for ring, n, up, l in ((0, 9, 62, .026), (1, 8, 40, .021), (2, 7, 20, .016)):
            for i in range(n):
                a = i * 6.283 / n + ring * .35 + q.normal(0, .06); d = Vector((math.cos(a) * math.sin(math.radians(up)), math.sin(a) * math.sin(math.radians(up)), math.cos(math.radians(up)))); R_ = d.to_track_quat("Z", "Y"); T_ = ([], [], [])
                for j in range(6): petal(T_, j * 1.047 + q.normal(0, .08), l * q.uniform(.8, 1.1), l * .17, lambda t: 6 + 58 * t ** 2.2, lambda t: (.45 + .75 * t) if t < .62 else max(.03, 1.05 * (1 - t) / .38), lambda x: 0, .1, 0, .01, s + j + i * 7, (9, 5) if close else (5, 3), .0012)
                b = len(P[0]); P[0].extend([tuple(R_ @ Vector(v) + d * .006) for v in T_[0]]); P[1].extend([tuple(b + x for x in f) for f in T_[1]]); P[2].extend(T_[2])
        L.append(skin(P, M["corn%d" % int(q.integers(2))])); L += hair((0, 0, .006), 34 if close else 14, .006, .017, .0008, M["plum"], q, .35, (.0011, M["plum"])); L.append(lathe("cup", [(0, -.015), (.005, -.014), (.0085, -.007), (.0065, .004), (.005, .008), (0, .008)], M["stem"], 16))
        for i in range(48 if close else 0): a = i * 2.39996; z = -.014 + .020 * i / 48; r = .0088 * math.sin(max(.25, min(1, (z + .017) / .012)) * 1.571) * (1 - .35 * max(0, z) / .006); L.append(feathers("scale", [((r * math.cos(a), r * math.sin(a), z), (math.cos(a) * .25, math.sin(a) * .25, 1), (math.cos(a), math.sin(a), 0), .006, .0021, 0)], M["pod"], 5))
    return L


TALL = {"poppy": (.62, .0021), "gold": (.56, .0017), "cosmos": (.74, .0018), "daisy": (.58, .0015), "corn": (.64, .0015)}


def plant(kind, M, seed, close=False, h=None):
    """a whole plant, about as tall as TALL says: stem, flower tipped a little towards the light, leaves"""
    q = np.random.default_rng(seed); H, r = TALL[kind]; H = h or H; st, top, d = stalk(q, H, r, M["stem"]); H_ = heads(kind, M, q, close); tilt = Vector((d.x + q.normal(0, .28), d.y - abs(q.normal(.10, .24)) - (.30 if kind in ("gold", "daisy") else 0), 1)).normalized(); e = bpy.data.objects.new("e", None); col().objects.link(e); bpy.context.view_layer.update(); R_ = tilt.to_track_quat("Z", "Y").to_matrix().to_4x4(); R_.translation = top
    L = [st]
    for o in H_: o.matrix_world = R_ @ o.matrix_basis; L.append(o)
    bpy.data.objects.remove(e); Q = []; B = lambda t: Vector((top.x * t * t, top.y * t * t, H * t))
    for _ in range({"poppy": 10, "gold": 16, "cosmos": 34, "daisy": 9, "corn": 9}[kind]):
        t = q.uniform(.04, .72 if kind != "poppy" else .5); a = q.uniform(0, 6.28); l = {"poppy": .15, "gold": .10, "cosmos": .09, "daisy": .06, "corn": .13}[kind] * q.uniform(.6, 1.2); w = {"poppy": .008, "gold": .0022, "cosmos": .0010, "daisy": .006, "corn": .0036}[kind]; v = Vector((math.cos(a), math.sin(a), q.uniform(.5, 1.5))); Q.append((B(t), v, (0, 0, 1), l, w, q.normal(0, .3)))
        if kind in ("gold", "cosmos", "poppy"):
            for u in np.linspace(.3, .9, 5): Q += [(B(t) + v.normalized() * l * u, v.normalized() + Vector((-math.sin(a), math.cos(a), .2)) * s, (0, 0, 1), l * .36 * (1.1 - u * .5), w * .6, .1) for s in (-.9, .9)]
    L.append(feathers("blades", Q, M["leaf"], 6 if close else 4))
    if close and kind == "poppy": L.append(fuzz(B, None, 700, .006, M["down"], q))
    L.sort(key=lambda o: not o.name.startswith("petals")); bpy.context.view_layer.update(); foot = L[0].matrix_world.copy(); me = joined(L); me.transform(foot); return me          # petals first: the join keeps the first one's UVs


def materials():
    M = {}
    for i, (a, b, c) in enumerate((((.02, .003, .004), (.86, .022, .008), (.98, .10, .018)), ((.03, .003, .006), (.78, .012, .014), (.95, .05, .02)), ((.03, .004, .004), (.93, .05, .008), (1.0, .17, .03)))): M["poppy%d" % i] = veined("poppy%d" % i, a, b, c, .55, .7, 34)
    for i, (a, b, c) in enumerate((((.95, .24, .003), (1.0, .50, .004), (1.0, .68, .02)), ((1.0, .34, .003), (1.0, .62, .006), (1.0, .80, .04)), ((.86, .16, .003), (1.0, .38, .003), (1.0, .58, .01)))): M["gold%d" % i] = veined("gold%d" % i, a, b, c, .45, .5, 40)
    for i, (a, b, c) in enumerate((((.62, .02, .22), (.93, .20, .46), (.98, .42, .62)), ((.45, .004, .11), (.78, .02, .24), (.90, .07, .34)), ((.90, .55, .66), (.97, .84, .88), (1.0, .95, .95)), ((.75, .10, .34), (.97, .46, .62), (1.0, .72, .80)))): M["cosmos%d" % i] = veined("cosmos%d" % i, a, b, c, .50, .8, 22)
    for i, (a, b, c) in enumerate((((.07, .05, .55), (.03, .10, .85), (.12, .26, 1.0)), ((.12, .05, .55), (.07, .08, .80), (.22, .24, .98)))): M["corn%d" % i] = veined("corn%d" % i, a, b, c, .45, .5, 8)
    M["daisy"] = veined("daisy", (.72, .78, .55), (.93, .93, .90), (.98, .97, .95), .40, .35, 12); M["yolk"] = principled("yolk", (.93, .50, .015), .75)[0]; M["pod"] = principled("pod", (.16, .24, .08), .7)[0]; M["black"] = principled("black", (.010, .006, .012), .6)[0]; M["plum"] = principled("plum", (.16, .02, .30), .6)[0]
    M["stem"] = translucent("stem", (.12, .24, .05), (.22, .34, .08), .6, .25, 9); M["leaf"] = translucent("leaf", (.07, .17, .03), (.16, .30, .05), .6, .4, 9); M["grass"] = translucent("grass", (.08, .19, .025), (.26, .38, .06), .55, .45, 3); M["down"] = principled("down", (.62, .66, .50), .6)[0]
    for m in M.values():
        for b in m.node_tree.nodes:
            if b.type == "BSDF_PRINCIPLED": b.inputs["Sheen Weight"].default_value = 0; b.inputs["Specular IOR Level"].default_value = .12
    return M


# ---------------------------------------------------------------- the field
# sky, how far round it is turned, how far it is lowered; light: azimuth (0 = straight ahead), height, strength, colour; the sky's own light; exposure
HOURS = {"mixed": ("kloofendal_48d_partly_cloudy_puresky", .275, .0, (-38, 44, 7.5, (1, .93, .82)), 1.15, 1.0), "poppy": ("kloofendal_48d_partly_cloudy_puresky", .775, 0, (38, 42, 7.5, (1, .93, .82)), 1.15, 1.0),
         "gold": ("table_mountain_2_puresky", .62, 0, (14, 24, 7.5, (1, .80, .52)), 1.25, 1.0), "cosmos": ("belfast_sunset_puresky", .665, 0, (24, 13, 6.5, (1, .56, .36)), 1.5, 1.0),
         "corn": ("qwantani_dusk_2_puresky", .60, 0, (0, 15, 3.2, (1, .60, .70)), 1.25, 1.0), "daisy": ("night", 0, 0, (-24, 38, 3.4, (.66, .78, 1.0)), .75, 1.0)}
FAR = {"mixed": ((.20, .38, .55), (.08, .20, .10)), "poppy": ((.22, .42, .60), (.09, .22, .10)), "gold": ((.42, .50, .52), (.18, .28, .10)), "cosmos": ((.42, .20, .30), (.16, .06, .13)), "corn": ((.34, .13, .30), (.09, .035, .16)), "daisy": ((.055, .08, .32), (.012, .022, .10))}
MIX = {"mixed": (("poppy", 5), ("cosmos", 6), ("daisy", 5), ("corn", 5), ("gold", 4)), "poppy": (("poppy", 22), ("daisy", 1), ("corn", 1)), "gold": (("gold", 26), ("corn", 1)), "cosmos": (("cosmos", 22), ("daisy", 1)), "corn": (("corn", 22), ("poppy", 1), ("daisy", 1)), "daisy": (("daisy", 26), ("corn", 2))}


def sky(kind, pitch=0):
    """what the camera sees is a photograph; what lights the field is a plain gradient of the same colours"""
    name, turn, _, light, amb, _ = HOURS[kind]; w = bpy.context.scene.world or bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear(); out = n.new("ShaderNodeOutputWorld"); mx = n.new("ShaderNodeMixShader"); lp = n.new("ShaderNodeLightPath"); a, b = n.new("ShaderNodeBackground"), n.new("ShaderNodeBackground"); l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); l.new(a.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0]); tc = n.new("ShaderNodeTexCoord")
    C_ = {"mixed": (.45, .66, 1.0), "poppy": (.45, .66, 1.0), "gold": (.62, .66, .92), "cosmos": (.80, .50, .66), "corn": (.50, .42, .95), "daisy": (.10, .16, .55)}[kind]; a.inputs[0].default_value = (*C_, 1); a.inputs[1].default_value = amb
    if name == "night": sp = n.new("ShaderNodeSeparateXYZ"); r = n.new("ShaderNodeValToRGB"); l.new(tc.outputs["Generated"], sp.inputs[0]); l.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e.new(.18); [(setattr(x, "position", p), setattr(x, "color", (*c, 1))) for x, p, c in zip(e, (0, .16, .7), ((.13, .16, .50), (.030, .050, .26), (.006, .012, .09)))]; l.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1; return
    t = n.new("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(os.path.join(SKIES, name + ".jpg")); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, turn * 2 * math.pi); l.new(tc.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs[0]); hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = {"cosmos": 1.75, "corn": 1.7, "gold": 1.8, "mixed": 1.25, "poppy": 1.45}.get(kind, 1.05); hs.inputs["Value"].default_value = {"mixed": 1.55, "poppy": 1.55, "gold": 1.25, "cosmos": .95, "corn": .95}.get(kind, 1.0); l.new(t.outputs[0], hs.inputs["Color"]); l.new(hs.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1


def lamp(kind):
    az, el, k, c = HOURS[kind][3]; o = bpy.data.lights.new("sun", "SUN"); o.angle = .012; o.energy = k; o.color = c; o = bpy.data.objects.new("sun", o); col().objects.link(o); a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


H = lambda x, y: .10 * math.sin(x * .42 + 1) * min(1, y / 5) + .22 * math.sin(y * .13 + x * .05 + .4) * min(1, y / 10) + .010 * max(0, y - 8)


def field(kind, M, back=0):
    q = np.random.default_rng(21); names = [k for k, w in MIX[kind] for _ in range(w)]; ME = {k: [plant(k, M, 100 + i * 7 + len(k)) for i in range(9)] for k in set(names)}; big = {k: [plant(k, M, 300 + i * 5 + len(k), True) for i in range(4)] for k in set(names)}; S = []; n = {"gold": 14000, "corn": 12500, "daisy": 14000}.get(kind, 8200); n = int(n * (1.35 if WIDE else 1))
    for i in range(n):
        y = .15 + 62 * q.random() ** 2.15; x = q.uniform(-1, 1) * (1.0 + SPREAD * y); k = names[int(q.integers(len(names)))]; s = q.uniform(.80, 1.12) * (1.12 if k in ("gold", "daisy") else 1)
        S.append((again((big if y < 2.2 else ME)[k][int(q.integers(4 if y < 2.2 else 9))], (x, y, H(x, y) - q.uniform(0, .10)), (q.normal(0, .07), q.normal(0, .07), q.uniform(-.9, .9)), s), x, y, q.uniform(0, 6.28)))
    if back:                                                                                   # what the opening comes up through, behind where it ends
        p = np.random.default_rng(5)
        for _ in range(back): y = -p.uniform(-.15, 3.4); x = p.uniform(-1.5, 1.5); k = names[int(p.integers(len(names)))]; S.append((again(big[k][int(p.integers(4))], (x, y, -p.uniform(0, .08)), (p.normal(0, .07), p.normal(0, .07), p.uniform(-.9, .9)), p.uniform(.85, 1.1)), x, y, p.uniform(0, 6.28)))
    T = [kept(feathers("tuft", [((q.normal(0, .05), q.normal(0, .05), 0), (q.normal(0, .30), q.normal(0, .30), 1), (q.normal(0, 1), -1, 0), q.uniform(.24, .60), .0024, q.normal(0, .3)) for _ in range(34)], M["grass"], 5)) for _ in range(6)]
    for _ in range(34000 if WIDE else 26000): y = .05 + 50 * q.random() ** 2.3; x = q.uniform(-1, 1) * (1.0 + SPREAD * y); again(T[int(q.integers(6))], (x, y, H(x, y) - .02), (0, 0, q.uniform(0, 6.28)), q.uniform(.75, 1.25) * (1 + .03 * y))
    if back:
        for _ in range(900): y = -p.uniform(0, 3.4); x = p.uniform(-1.4, 1.4); S.append((again(T[int(p.integers(6))], (x, y, -.02), (0, 0, p.uniform(0, 6.28)), p.uniform(.6, 1.0)), x, y, p.uniform(0, 6.28)))
    for y, h, c, seed in ((520, 21, 0, 4), (300, 9.5, 1, 9)): hills(y, h, FAR[kind][c], seed, 700)
    k = 90; X, Yy = np.meshgrid(np.linspace(-190, 190, k), np.linspace(-3, 130, k)); i = np.arange(k * k).reshape(k, k); mesh("earth", [(a, b, H(a, b) - .02) for a, b in zip(X.ravel(), Yy.ravel())], np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), principled("earth", (.06, .10, .02), .95)[0], None, True, 180); return S


def starry(im):
    """stars and a soft milky way, in the sky only"""
    a = np.asarray(im.convert("RGB"), np.float32) / 255; H_, W_ = a.shape[:2]; q = np.random.default_rng(4); k = H_ / 1600; L = np.zeros((H_, W_, 3), np.float32); top = int(H_ * .485)
    y, x = np.mgrid[0:H_, 0:W_]; d = ((x / W_ - .5) * .75 - (y / H_ - .22) * .62) / .13; from_ = smooth_noise((H_, W_), (9, 9), 3); from_ = (from_ - from_.min()) / np.ptp(from_); L += (np.exp(-d * d) * (.25 + .9 * from_ ** 1.6) * .20)[..., None] * np.array((.62, .60, 1.0)); n = int(1500 * W_ / 900)
    for _ in range(n):
        u, v = q.uniform(0, W_), q.uniform(0, top) ; m = q.random() ** 7; r = (.55 + 1.6 * m) * k; c = np.array((1, .93, .84)) if q.random() < .3 else np.array((.84, .91, 1.0)); x0, y0, w = int(u), int(v), int(5 * k + 4); X = slice(max(0, x0 - w), x0 + w + 1); Y = slice(max(0, y0 - w), min(top, y0 + w + 1)); g = np.exp(-((x[Y, X] - u) ** 2 + (y[Y, X] - v) ** 2) / (2 * r * r + .1)); L[Y, X] += g[..., None] * c * (.35 + 1.2 * m)
    L *= np.clip((top - y) / (H_ * .16), 0, 1)[..., None]; return Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(L, 0, 1)), 0, 1) * 255).astype(np.uint8))


def dusk(im):
    """violet coming down from the top of an evening sky"""
    a = np.asarray(im.convert("RGB"), np.float32) / 255; h = a.shape[0]; t = np.clip(1 - np.arange(h) / (h * .46), 0, 1)[:, None, None] ** .8; return Image.fromarray((a * (1 - t * (1 - np.array((.50, .36, .86)))) * 255).clip(0, 255).astype(np.uint8))


def finish(kind):
    I.AFTER.clear()
    if kind == "corn": I.AFTER.append(dusk)
    if kind == "daisy": I.AFTER.append(starry)
    rich({"mixed": 1.12, "poppy": 1.12}.get(kind, 1.15), 1.12)


def butterflies(n=34):
    """common blues: a pair of wings each, up out of the flowers"""
    W_, H_ = 512, 512; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); up = [(20, 300), (60, 190), (170, 70), (330, 12), (430, 14), (478, 60), (470, 150), (410, 240), (270, 300), (110, 322)]; lo = [(20, 306), (120, 318), (260, 306), (370, 300), (430, 350), (424, 430), (350, 492), (250, 500), (150, 440), (70, 360)]
    def soft(P): P = np.array(P + P[:1], float); t = np.linspace(0, len(P) - 1, 200); from_ = np.stack([np.interp(t, range(len(P)), P[:, i]) for i in (0, 1)], 1); k = 11; e = np.concatenate([from_[-k:], from_, from_[:k]]); return [tuple(v) for v in np.stack([np.convolve(e[:, i], np.ones(k) / k, "same") for i in (0, 1)], 1)[k:-k]]
    c = np.array((20, 304.))
    for P in (lo, up):
        S_ = soft(P); d.polygon(S_, fill=(240, 244, 255, 255)); i1 = [tuple(c + (np.array(v) - c) * .965) for v in S_]; d.polygon(i1, fill=(18, 20, 44, 255)); i2 = [tuple(c + (np.array(v) - c) * .90) for v in S_]; d.polygon(i2, fill=(58, 112, 240, 255)); i3 = [tuple(c + (np.array(v) - c) * .55) for v in S_]; d.polygon(i3, fill=(86, 146, 255, 255)); [d.line([tuple(c), S_[j]], fill=(26, 44, 130, 255), width=3) for j in range(24, 170, 13)]
    im = im.filter(ImageFilter.GaussianBlur(1.2)); im.save(os.path.join(OUT, "wing.png")); m = bpy.data.materials.new("wing"); m.use_nodes = True; nn, l = m.node_tree.nodes, m.node_tree.links; b = nn["Principled BSDF"]; b.inputs["Roughness"].default_value = .55; t = nn.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(OUT, "wing.png")); l.new(t.outputs[0], b.inputs["Base Color"]); l.new(t.outputs[1], b.inputs["Alpha"])
    q = np.random.default_rng(8); L = []; body = kept(lathe("body", [(0, -.009), (.0012, -.006), (.0016, 0), (.0011, .006), (0, .008)], principled("body", (.03, .03, .06), .8)[0], 10)); me = [kept(mesh("wing", [(0, -.017, 0), (s * .030, -.017, 0), (s * .030, .013, 0), (0, .013, 0)], [(0, 1, 2, 3)], m, [(.04, 0), (1, 0), (1, 1), (.04, 1)], False)) for s in (-1, 1)]
    for i in range(n): L.append((again(body, (0, 0, 0)), again(me[0], (0, 0, 0)), again(me[1], (0, 0, 0)), q.uniform(-1.1, 1.1), q.uniform(-.1, 2.6), q.uniform(1.1, 2.5), q.uniform(0, 6.28, 4), q.uniform(-.5, .5), q.uniform(.9, 1.5)))
    return L


def fly(B, t):
    for body, a, b, x, y, t0, r_, side, up in B:
        u = max(0, t - t0); z = H(x, y) + .62 + up * .33 * u ** 1.35 + .05 * math.sin(u * 5 + r_[0]) * min(1, u); p = Vector((x + side * .55 * u + .09 * math.sin(u * 3.1 + r_[1]) * min(1, u), y + .25 * u * math.sin(r_[2]), z)); yaw = r_[3] + .7 * math.sin(u * 1.7 + r_[1]); flap = (.45 + 1.0 * abs(math.sin(u * 17 + r_[0]))) if u > 0 else 1.35; M_ = mathutils.Matrix.Translation(p) @ mathutils.Euler((.55, .15 * math.sin(u * 4), yaw)).to_matrix().to_4x4(); S_ = mathutils.Matrix.Scale(1.25, 4); body.matrix_world = M_ @ S_ @ mathutils.Euler((-1.571, 0, 0)).to_matrix().to_4x4(); a.matrix_world = M_ @ S_ @ mathutils.Euler((0, flap, 0)).to_matrix().to_4x4(); b.matrix_world = M_ @ S_ @ mathutils.Euler((0, -flap, 0)).to_matrix().to_4x4()


def aim(cam, pitch): cam.rotation_euler = (math.radians(90 + pitch), 0, 0)


def rise(S, B, cam, f, end):
    """frame f of the opening: down among the stems, looking up at the light in the petals, then up and out"""
    t = f / 24; u = ease(max(0, min(1, (t - .55) / 2.75))); z = .27 + (1.10 - .27) * u - .10 * ease(max(0, min(1, (t - 2.9) / 1.6))); y = -2.75 + 2.15 * (1 - (1 - min(1, t / 4.5)) ** 2); cam.location = (.10 * math.sin(t * 1.2) * (1 - min(1, t / 4.4)), y, z); aim(cam, 33 * (1 - u) ** 1.2 + end); cam.data.dof.focus_distance = .55 + 1.35 * ease(min(1, t / 3.2)); fly(B, t)
    for o, x, y_, ph in S:
        if y_ > 7: continue
        if not hasattr(rise, "r"): rise.r = {}
        r0 = rise.r.setdefault(o.name, tuple(o.rotation_euler)); d = math.hypot(x - cam.location.x, y_ - y - .12); push = max(0, 1 - d / .42) ** 1.3 * .75 * (1 - .4 * u); s = 1 if x >= cam.location.x else -1; o.rotation_mode = "ZYX" if False else "XYZ"; w = min(1, max(0, (4.55 - t) / .8)) ; o.rotation_euler = (r0[0] + .035 * math.sin(t * 2.1 + y_ * 1.3 + ph * .3) * w, r0[1] + (.045 * math.sin(t * 1.7 + x * 1.5 + ph * .3) * w) + s * push, r0[2])


def save(name):
    render_still(name + ".png"); im = Image.open(name + ".png")
    for f in I.AFTER: im = f(im)
    im.convert("RGB").save(name + ".jpg", quality=94); os.remove(name + ".png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if WHAT == "look":
        reset(1500, 900, 64); M = materials(); sky("mixed"); lamp("mixed"); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .8
        for i, k in enumerate(("poppy", "gold", "cosmos", "corn", "daisy")):
            for j in range(3): again(plant(k, M, 40 + i * 3 + j, True), (-.40 + i * .20 + (j - 1) * .055, .05 * (j % 2) - .02 * j, -TALL[k][0] * 1.0 + (j - 1) * .045))
        cam = camera((0, -1.15, .32), (0, 0, .005), 40); finish("mixed"); save(os.path.join(OUT, "look")); sys.exit()
    kind, *rest = WHAT.split("-"); shape = rest[-1]; wide = shape == "wide"; size = (1600, 900) if wide else (900, 1600)
    if kind == "open":
        size = (1216, 684) if wide else (684, 1216); reset(*((size[0] // 2, size[1] // 2, 16) if TEST else (*size, 28))); c_ = bpy.context.scene.cycles; c_.use_light_tree = False; c_.transparent_max_bounces = 10; c_.max_bounces = 5; c_.adaptive_threshold = .06; M = materials(); sky("mixed"); lamp("mixed"); S = field("mixed", M, 330); B = butterflies(); cam = camera((0, -.60, 1.0), (0, 6, 1.02 if not wide else .96), 30, 2.6, 1.9); cam.data.clip_end = 9000; cam.data.clip_start = .02; end = math.degrees(math.atan2((1.02 if not wide else .96) - 1.0, 6.6)); finish("mixed")
        for f in range(*(SPAN or (0, F))):
            name = os.path.join(OUT, "%s-%03d" % (WHAT, f)) + ("-test" if TEST else "")
            if TEST and f % 14 and f != F - 1 or not TEST and os.path.exists(name + ".jpg"): continue
            rise(S, B, cam, f, end); bpy.context.view_layer.update(); save(name); print("FRAME", f, flush=True)
    if kind == "field":
        k = rest[0]; reset(*((size[0] // 2, size[1] // 2, 24) if TEST else (*size, 64))); c_ = bpy.context.scene.cycles; c_.use_light_tree = False; c_.transparent_max_bounces = 12; M = materials(); sky(k); lamp(k); S = field(k, M); cam = camera((0, -.60, 1.00), (0, 6, 1.02 if not wide else .96), 30, 2.6, 1.9); cam.data.clip_end = 9000; finish(k); save(os.path.join(OUT, "field-%s-%s" % (k, shape)) + ("-test" if TEST else ""))
