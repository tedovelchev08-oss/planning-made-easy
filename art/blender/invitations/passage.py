"""Passage: a rowing boat glides through a tunnel of wisteria, from noon to sunset, and out on to the lake.
  blender -b --python-use-system-env -P passage.py -- <what> <out dir> [test] [frame] [from-to]
  open-tall | open-wide   the opening, 112 frames: under the first curtain of flowers and in
  ride-tall | ride-wide   72 pictures of the way, one for each step of the page (0 is where the opening ends)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT = ARGS[0]; OUT = ARGS[1]
from bold_ideas import *
from bold_ideas import I
from gates import CARDS, card
import gates as G
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS; NUMS = [int(a) for a in ARGS[2:] if a.isdigit()]; SPAN = next((tuple(map(int, a.split("-"))) for a in ARGS[2:] if a.count("-") == 1 and a.replace("-", "").isdigit()), None)
L, N, F = 48.0, 72, 112; W = 2.35
NOON = [(0, (.80, .93, 1.0)), (.12, (.42, .74, 1.0)), (.35, (.12, .42, .93)), (.8, (.03, .17, .66))]
DUSK = [(0, (1.0, .52, .24)), (.12, (1.0, .36, .32)), (.35, (.72, .22, .50)), (.8, (.17, .09, .44))]
mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b)); ease = lambda t: t * t * (3 - 2 * t); clamp = lambda v: max(0.0, min(1.0, v))


def boat(rig):
    """the bow you sit behind: planks lapped over each other, ribs, a rail, a bench with flowers on it"""
    out = scanned("paint", "wood_table_worn", 1.1, (1.9, 1.95, 1.85), .15, 1.5, .8, (.35, .6), .5, .0015); ins = scanned("inside", "wood_table_worn", .8, (1.0, .86, .68), .42, 1.25, 1, (.28, .5), .5, .002); rail = scanned("rail", "black_walnut_veneer_01", .6, (.80, .56, .38), .8, 1.0, 1.1, (.16, .30), .3, .001); br = brass("fit", GOLD, .22, False); O_ = []
    def side(t, u): w = .74 * (1 - t ** 2.7) ** .62; return Vector((w * math.sin(u * math.pi / 2) ** .72, -.9 + 3.3 * t + .16 * t * u, .02 + (.50 + .24 * t ** 2.6) * u ** 1.35))
    T = np.linspace(0, .9995, 60)
    for s in (-1, 1):
        for k in range(7):
            u0, u1 = k / 7, (k + 1) / 7 + .012; V = [(s * (side(t, u).x + e), side(t, u).y, side(t, u).z) for t in T for u, e in ((u0, .010), (u1, 0))]; O_.append(mesh("plank", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(T) - 1)], ins, None, True, 25)); O_[-1].modifiers.new("s", "SOLIDIFY").thickness = .014
        O_.append(tube("rail", [(s * (side(t, 1).x + .008), side(t, 1).y, side(t, 1).z + .012) for t in T], .021, rail))
        for t in np.linspace(.08, .90, 11): O_.append(tube("rib", [(s * (side(t, u).x - .012), side(t, u).y, side(t, u).z) for u in np.linspace(.03, .97, 12)], .011, ins))
    O_.append(tube("stem", [side(1, u) * 1 + Vector((-side(1, u).x, .02, .02)) for u in np.linspace(0, 1, 12)] + [Vector((0, 2.60, .90))], .026, rail)); O_.append(ball((0, 2.60, .925), .034, br, 24))
    def deck(t0, t1, u, m): Tt = np.linspace(t0, t1, 14); V = []; [V.extend([(-side(t, u).x, side(t, u).y, side(t, u).z), (side(t, u).x, side(t, u).y, side(t, u).z)]) for t in Tt]; o = mesh("deck", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Tt) - 1)], m, None, False); o.modifiers.new("s", "SOLIDIFY").thickness = .022; O_.append(o)
    deck(.80, .9995, .93, rail); deck(.60, .69, .72, rail)
    q = np.random.default_rng(6); me = [rose_mesh(a, b, 30 + a, .03) for a, b in ((24, .85), (32, 1.0))]; cs = [veined("b%d" % i, *c) for i, c in enumerate((I.CREAM, ((.98, .60, .64), (.96, .42, .54), (1.0, .72, .76)), ((.74, .52, .92), (.62, .38, .86), (.84, .70, .98))))]; c = side(.645, .72); P, D = [], []
    for _ in range(64): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); p = Vector((d[0] * .24, c.y + d[1] * .11, c.z + .03 + d[2] * .12)); O_.append(put(me[int(q.integers(2))], cs[int(q.integers(3))], p, d, q.uniform(.08, .125))); [(P.append(p + Vector(q.normal(0, .05, 3))), D.append(d)) for _ in range(2)]
    O_.append(leaves("green", P, D, .055, leaf_mat("bg", (.04, .13, .04), (.20, .36, .08))))
    for o in O_:
        if o: o.parent = rig


def world():
    grade(NOON, 1.3); w = bpy.context.scene.world.node_tree.nodes; ramp = next(n for n in w if n.type == "VALTORGB").color_ramp; back = w["Background"]; q = np.random.default_rng(3); R = []; S = {"ramp": ramp, "back": back}
    for i, (a, b) in enumerate((((.52, .30, .90), (.82, .64, 1.0)), ((.72, .34, .84), (.96, .70, .96)), ((.92, .46, .68), (1.0, .82, .88)))):
        m = translucent("w%d" % i, a, b, .5, .55, 7); P = []
        for k in range(230):
            t = q.uniform(0, 1) ** .85; r = .125 * (1 - t) ** .7 + .012; a_ = q.uniform(0, 6.283); d = (math.cos(a_), math.sin(a_), q.uniform(-.7, .3)); P.append(((d[0] * r * .55, d[1] * r * .55, -t), d, (d[0], d[1], 1.2), q.uniform(.045, .075) * (1 - .5 * t), .026 * (1 - .45 * t), .15))
        R.append(kept(feathers("raceme", P, m, 4)))
    roof = lambda x: 2.05 + 1.75 * math.sqrt(max(0, 1 - (x / (W + .1)) ** 2)); n = 0
    while n < 6600:
        x, y = q.uniform(-W, W), q.uniform(-3.0, L); s_ = abs(x) > 1.55; z = q.uniform(1.0, roof(x)) if s_ and q.random() < .35 else roof(x) + q.uniform(-.1, .12); s = min(q.uniform(.55, 1.05) * (1.35 if s_ else .85), z - .12)
        if abs(x) < 1.05 and z - s < 2.0: s = max(.25, z - 2.0 - q.uniform(0, .5))
        again(R[int(q.choice(3, p=[.52, .28, .20]))], (x, y, z), (q.normal(0, .05), q.normal(0, .05), q.uniform(0, 6.28)), (1.15, 1.15, s)); n += 1
    S["curtain"] = []
    for _ in range(230): x = q.uniform(-2.3, 2.3); y = -3.2 - q.uniform(0, .8); o = again(R[int(q.choice(3, p=[.45, .30, .25]))], (x, y, roof(x) + .05), (0, 0, q.uniform(0, 6.28)), (1.3, 1.3, q.uniform(2.1, 3.1))); o.scale.z = min(o.scale.z, roof(x) - q.uniform(.45, .9)); S["curtain"].append((o, x, y, q.uniform(.7, 1.2)))
    wd = scanned("posts", "wood_table_worn", 1.0, (2.0, 1.9, 1.75), .15, 1.5, .8, (.5, .7), .5, .002)
    for y in np.arange(-3, L + 1, 3.0): tube("rib", [(W * 1.06 * math.cos(a), y, 2.0 + 1.95 * math.sin(a)) for a in np.linspace(0, math.pi, 40)], .035, wd); [tube("post", [(s * W * 1.06, y, -.5), (s * W * 1.06, y, 2.0)], .045, wd) for s in (-1, 1)]
    P, D = [], []
    for _ in range(18000): x = q.uniform(-W, W); P.append((x * 1.06, q.uniform(-3, L), roof(x) + q.uniform(.0, .3))); D.append(q.normal(0, 1, 3) + (0, 0, -.5))
    leaves("green", P, D, .12, leaf_mat("g", (.05, .13, .04), (.30, .42, .10)))
    S["water"] = water("lake", (.004, .10, .12), .018, 2.2, 1, .13, .022, 0, -30, 1500, 900)
    feathers("floating", [((q.uniform(-2.2, 2.2), q.uniform(-6, L + 10), .008), (*q.normal(0, 1, 2), 0), (0, 0, 1), .055, .024, .1) for _ in range(2600)], bpy.data.materials["w1"], 4); S["fall"] = [(again(kept(feathers("p", [((0, 0, 0), (1, 0, 0), (0, 0, 1), .055, .024, .25)], bpy.data.materials["w2"], 4)), (0, 0, 0)), q.uniform(-1.6, 1.6), q.uniform(-3, L + 4), q.uniform(0, 3.2), q.uniform(0, 6.28, 3)) for _ in range(260)]
    S["h"] = []
    for y, h, a, b, seed in ((1100, 118, (.50, .70, .90), (.66, .20, .38), 7), (800, 58, (.22, .48, .50), (.32, .08, .26), 15)): hills(y, h, a, seed, 900); m = bpy.context.scene.collection.objects[-1].data.materials[0]; S["h"].append((m, a, b))
    G.OUT = os.path.join(os.path.dirname(os.path.abspath(OUT)), "gates")
    for x, z, w_, f, c in ((-430, 150, 760, 0, "d"), (430, 330, 700, 1, "a"), (60, 110, 900, 1, "d"), (-800, 420, 760, 1, "a")): card(c, x, 1450, z, w_, bool(f), 0, 1)
    rig = bpy.data.objects.new("rig", None); col().objects.link(rig); S["rig"] = rig; boat(rig); S["sun"] = far_sun(200, 27, (1, .66, .34), 5); S["sun"].parent = rig; o = bpy.data.lights.new("noon", "SUN"); o.angle = .02; S["lamp"] = bpy.data.objects.new("noon", o); col().objects.link(S["lamp"]); S["area"] = []
    for x, y, z, tx, ty, tz, w_, h_, e0, e1, c0, c1 in ((0, -1.0, 1.5, 0, 5, 2.9, 3, 1.2, 190, 330, (1, .95, .98), (.95, .74, 1)), (0, 5, .25, 0, 5.01, 3, 2.8, 4.5, 215, 170, (1, .96, .98), (1, .56, .54)), (0, 11, .25, 0, 11.01, 3, 2.8, 5, 215, 200, (1, .96, .98), (1, .54, .48)), (0, 18, .25, 0, 18.01, 3, 2.8, 6, 215, 240, (1, .96, .98), (1, .52, .42)), (.9, -.9, 2.0, 0, 1.4, .4, .8, .8, 26, 22, (1, .95, .88), (1, .66, .46))): area("a", (x, y, z), (tx, ty, tz), (w_, h_), 1); a = bpy.context.scene.collection.objects[-1]; a.parent = rig; a.visible_camera = a.visible_glossy = False; S["area"].append((a, e0, e1, c0, c1))
    return S


def at(S, y, k, clock, wide):
    """the boat at y; k: 0 noon to 1 sunset; clock in seconds for everything that sways"""
    k_ = ease(clamp(k)); rig = S["rig"]; rig.location = (.035 * math.sin(clock * .5), y, .014 * math.sin(clock * 1.1)); rig.rotation_euler = (math.radians(.35) * math.sin(clock * .9), math.radians(.9) * math.sin(clock * .62), math.radians(.5) * math.sin(clock * .41))
    for e, (p, a), (_, b) in zip(S["ramp"].elements, NOON, DUSK): e.color = (*mix(a, b, k_), 1)
    S["back"].inputs["Strength"].default_value = 1.3 + (.78 - 1.3) * k_; b = S["water"].node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*mix((.004, .17, .19), (.045, .022, .06), k_), 1)
    for m, a, c in S["h"]: e = next(n for n in m.node_tree.nodes if n.type in ("EMISSION", "BSDF_PRINCIPLED")); e.inputs["Color" if e.type == "EMISSION" else "Emission Color"].default_value = (*mix(a, c, k_), 1)
    for i, (o, tint, x, d, near, fade, _) in enumerate(CARDS): o.location = (x, y + 1450 + 25 * i, o.location.z); tint["front"].default_value = mix((.80, .77, .72), (.50, .16, .20), k_); tint["back"].default_value = mix((.12, .12, .12), (1.0, .42, .20), k_); tint["all"].default_value = mix((.74, .80, .90), (.42, .16, .28), k_); fade.default_value = 1
    u = clamp((k - .45) / .55); S["sun"].location = (0, 420, 250 + (15 - 250) * ease(u)); S["sun"].hide_render = u <= .25; l = S["lamp"]; l.data.energy = 8 + (13 - 8) * k_; l.data.color = mix((1, .93, .82), (1, .54, .28), k_); l.rotation_euler = C_sun(78 + 12 * k_, 42 + (9 - 42) * k_)
    for a, e0, e1, c0, c1 in S["area"]: a.data.energy = e0 + (e1 - e0) * k_; a.data.color = mix(c0, c1, k_)
    for o, x, y_, z, r in S["fall"]: zz = (z - clock * .22) % 3.3; o.location = (x + .18 * math.sin(clock * .9 + r[0]), y_, zz + .02); o.hide_render = -1.6 < y_ - y < 3.4 and abs(x) < 1.1 and abs(o.location.z - .8) < 1.4; o.rotation_euler = (r[0] + clock * .9, r[1] + clock * .7, r[2])
    for o, x, y_, w_ in S["curtain"]: d = (y + 2.1) - y_; p = ease(clamp((d + 1.5) / 2.1)) * clamp(1.6 - .15 * max(0, d - 3)); s = 1 if x >= 0 else -1; o.rotation_euler = (.03 * math.sin(clock * 1.3 + x * 3) - .10 * p, -s * p * (.62 - .16 * abs(x)) * w_ + .03 * math.sin(clock * 1.1 + x * 5), o.rotation_euler.z); o.location.x = x + s * p * .55 * (1 - abs(x) / 2.6)
    cam = bpy.context.scene.camera; cam.location = (rig.location.x * .6, y - .55, 1.24 + rig.location.z * .7); C.aim(cam, (0, y + 10, 2.45 if not wide else 1.75)) if hasattr(C, "aim") else None


def C_sun(az, el): return (-sun_dir(az, el)).to_track_quat("-Z", "Y").to_euler()


def after(im, k):
    k_ = ease(clamp(k)); b = clamp((k - .6) / .4); I.AFTER.clear()
    if b > 0: halo(.5, S_AT, .12, (1, .62, .38), .34 * b); rays(.5, S_AT, .34 * b, (1, .66, .46), .6, .86)
    rich(1.16 + .06 * k_, 1.12 + .10 * k_)
    for f in I.AFTER: im = f(im)
    return im.convert("RGB")


if __name__ == "__main__":
    kind, shape = WHAT.split("-"); wide = shape == "wide"; os.makedirs(OUT, exist_ok=True); size = (1216, 684) if wide else (684, 1216); reset(*((size[0] // 2, size[1] // 2, 32) if TEST else (*size, 24))); sc = bpy.context.scene; c_ = sc.cycles; c_.transparent_max_bounces = 12; c_.adaptive_threshold = .08; c_.max_bounces = 4; c_.diffuse_bounces = 2; c_.glossy_bounces = 2; c_.transmission_bounces = 2; c_.use_light_tree = False; S = world(); cam = camera((0, 0, 1.2), (0, 10, 2), 21 if wide else 27); cam.data.clip_end = 9000; total = F if kind == "open" else N
    rng_ = NUMS or range(*(SPAN or (0, total)))
    for f in rng_:
        name = os.path.join(OUT, "%s-%03d" % (WHAT, f)) + ("-test" if TEST else ""); 
        if not TEST and os.path.exists(name + ".jpg"): continue
        if kind == "open": t = f / 24; u = min(1, t / 4.6); u = 1 - (1 - u) ** 2.2; y = -9.6 + 8.6 * u; k = 0
        else: s = f / (N - 1); t = 4.67 + f * .9; y = -1.0 + (L + 12) * s; k = clamp((s - .10) / .82)
        at(S, y, k, t, wide); bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as seen; S_AT = 1 - seen(sc, cam, S["sun"].matrix_world.translation).y; render_still(name + ".png"); after(Image.open(name + ".png"), k).save(name + ".jpg", quality=94); os.remove(name + ".png"); print("FRAME", f, flush=True)
