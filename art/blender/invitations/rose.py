"""The Rose on the lake: a bud at night, a rose as big as a house by the morning.
  blender -b --python-use-system-env -P rose.py -- <what> <out dir> [test] [from-to]
  way-tall | way-wide    72 pictures: the rose opens while the night becomes a morning
  open-tall | open-wide  the opening, 112 frames: low over the water to the bud, which lights
The skies are photographs (Poly Haven, CC0), one fading into the next."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT = ARGS[0]; OUT = ARGS[1]
from bold_ideas import *
from bold_ideas import I
ARGS = sys.argv[sys.argv.index("--") + 1:]; WHAT = ARGS[0]; OUT = ARGS[1]; TEST = "test" in ARGS; SPAN = next((tuple(map(int, a.split("-"))) for a in ARGS[2:] if a.count("-") == 1 and a.replace("-", "").isdigit()), None)
SKIES = r"C:\Users\tedov\Desktop\Work\blender-library\skies"; WAY, FILM = 72, 112; WIDE = "wide" in WHAT; ease = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t))); mixn = lambda a, b, k: a + (b - a) * k
C = Vector((0, 13, .55)); AX = Vector((0, -.80, 1)).normalized(); SIZE = 7.4
#        when, photograph, its turn, how bright, how full its colour, lamp in the rose, sun (strength, colour, height), moonlight, the far hills, the near ones
LIGHT_ = [(0.00, "stars", 0, .75, 1.0, 1.00, (0, (1, .6, .4), 6), 1.0, (.030, .040, .16), (.010, .014, .060)),
          (0.26, "qwantani_dusk_2", 216, .66, 2.1, .95, (0, (1, .55, .50), 6), .9, (.17, .085, .32), (.060, .030, .15)),
          (0.52, "belfast_sunset", 239, 1.1, 1.75, .65, (5.0, (1, .50, .34), 12), .5, (.42, .17, .28), (.19, .065, .15)),
          (0.76, "table_mountain_2", 223, 1.35, 1.7, .22, (6.8, (1, .80, .56), 24), .2, (.62, .44, .36), (.36, .25, .24)),
          (1.00, "kloofendal_48d_partly_cloudy", 99, 1.6, 1.25, .12, (5.2, (1, .93, .84), 40), 0, (.22, .42, .58), (.10, .25, .20))]


def sky():
    """all five skies in one world, each with its own strength"""
    w = bpy.context.scene.world; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputWorld"); tc = n.new("ShaderNodeTexCoord"); last, S = None, []
    for _, name, turn, k, tint, *_r in LIGHT_:
        mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(turn)); l.new(tc.outputs["Generated"], mp.inputs["Vector"]); t = n.new("ShaderNodeTexEnvironment"); f = os.path.join(SKIES, name + "_puresky.jpg")
        if name == "stars": t.image = star_sky(); mp.inputs["Rotation"].default_value = (0, 0, 0)
        else: t.image = bpy.data.images.load(f)
        l.new(mp.outputs[0], t.inputs["Vector"]); mu = n.new("ShaderNodeHueSaturation"); mu.inputs["Saturation"].default_value = tint; l.new(t.outputs[0], mu.inputs["Color"]); b = n.new("ShaderNodeBackground"); l.new(mu.outputs[0], b.inputs["Color"]); S.append(b)
        if last: a = n.new("ShaderNodeAddShader"); l.new(last, a.inputs[0]); l.new(b.outputs[0], a.inputs[1]); last = a.outputs[0]
        else: last = b.outputs[0]
    l.new(last, o.inputs["Surface"]); return S


def star_sky():
    """a night sky wrapped round: the Milky Way of the other designs, down to a violet glow at the horizon"""
    f = os.path.join(OUT, "stars.png")
    if not os.path.exists(f):
        s = O.sky_of_stars().convert("RGB").resize((1500, 2048), Image.LANCZOS); W = Image.new("RGB", (6000, 3000)); x = 3000 - 750
        for k in range(-2, 3): W.paste(s if k % 2 == 0 else s.transpose(Image.FLIP_LEFT_RIGHT), (x + k * 1500, -500))
        a = np.asarray(W, np.float32) / 255; y = (np.arange(3000) / 1500.)[:, None, None]; g = np.clip(y, 0, 1) ** 3; a = a * 1.5 * (1 - .8 * g) + np.array((.020, .034, .13)) * (1 - g) + np.array((.30, .13, .40)) * g; a[1500:] = a[1499:1500]; Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(f)
    return bpy.data.images.load(f)


def world_at(u, S, sun_, fill):
    i = max(j for j in range(len(LIGHT_)) if LIGHT_[j][0] <= u); A = LIGHT_[i]; B = LIGHT_[min(i + 1, len(LIGHT_) - 1)]; k = ease((u - A[0]) / (B[0] - A[0])) if B is not A else 0
    for j, s in enumerate(S): s.inputs["Strength"].default_value = (A[3] * (1 - k) if j == i else 0) + (B[3] * k if B is not A and LIGHT_[j] is B else 0)
    sun_.data.energy = mixn(A[6][0], B[6][0], k); sun_.data.color = [mixn(a, b, k) for a, b in zip(A[6][1], B[6][1])]; h = math.radians(mixn(A[6][2], B[6][2], k)); d = Vector((-.62 * math.cos(h), mixn(.50, .12, ease((u - .5) / .4)) * math.cos(h), math.sin(h))).normalized(); sun_.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); fill.data.energy = 1400 * mixn(A[7], B[7], k); [setattr(bpy.data.materials["hill" if not j else "near"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"], "default_value", (*[mixn(a, b, k) for a, b in zip(A[8 + j], B[8 + j])], 1)) for j in (0, 1)]; return mixn(A[5], B[5], k)


def skin():
    """a real petal close to: many fine veins, a velvet bloom on it, its lip paler and a little burnt"""
    m = veined("petal", (1.0, .52, .22), (.95, .055, .13), (.98, .115, .20), .44, .55, 46); b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .62; b.inputs["Sheen Weight"].default_value = .12; b.inputs["Sheen Tint"].default_value = (1, .62, .66, 1); b.inputs["Specular IOR Level"].default_value = .18; return m


def rolled(me, n, u, k=(26, 29)):
    """a rose's petals roll back at the lip, the outer ones most; and none of them is quite smooth"""
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); A, B = k[0] + 1, k[1]; P = a.reshape(n, A, B, 3).astype(float); q = np.random.default_rng(12); T = np.linspace(0, 1, A); X = np.linspace(-1, 1, B)
    for i in range(n):
        g = P[i]; s = (i / (n - 1)) ** .9; o = max(0, min(1, (u - .25) / .55)); how = (.35 + 2.3 * s) * (.30 + .70 * min(1, o * 1.6) - .52 * o * o) * q.uniform(.7, 1.25); t0 = .80 - .06 * s; j0 = int(t0 * (A - 1)); base = g[j0].copy(); d = g[j0 + 1] - g[j0 - 1]; d /= np.linalg.norm(d, axis=1, keepdims=True); ac = np.gradient(g[j0], axis=0); ac /= np.linalg.norm(ac, axis=1, keepdims=True); nb = np.cross(d, ac); out = np.concatenate([base[:, :2], np.zeros((B, 1)) - .25], 1); nb *= np.sign((nb * out).sum(1).mean()); ph = q.uniform(0, 6.28, 4)
        for j in range(j0 + 1, A): w = (T[j] - T[j0]) / (1 - T[j0]); L = np.linalg.norm(g[-1] - base, axis=1, keepdims=True) if j == j0 + 1 else L; th = np.maximum(.05, how * (1 + .30 * np.sin(X * 4.2 + ph[0]) + .18 * np.sin(X * 9 + ph[1])))[:, None]; g[j] = base + L * (d * np.sin(th * w) + nb * (1 - np.cos(th * w))) / th
        no = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)); no /= np.linalg.norm(no, axis=2, keepdims=True) + 1e-9; TT, XX = np.meshgrid(T, X, indexing="ij"); g += no * ((.0022 + .0050 * s) * TT * (np.sin(XX * 5 + TT * 4 + ph[2]) * .6 + np.sin(XX * 11 - TT * 7 + ph[3]) * .35 + np.sin(XX * 23 + TT * 13 + ph[0]) * .14))[..., None]; P[i] = g
    return P.reshape(-1).astype(np.float32)


def blossom(m, o, u, n=78):
    """the rose at one moment of its opening"""
    me = rose_mesh(n, u, 5, .034, k=(26, 29))
    a = rolled(me, n, u)
    if o:                                   # the same petals, moved: swapping whole meshes made Blender crash
        o.data.vertices.foreach_set("co", a); o.data.update(); bpy.data.meshes.remove(me); return o
    me.vertices.foreach_set("co", a); me.update(); q = put(me, m, C, AX, SIZE, 0); s = q.modifiers.new("t", "SOLIDIFY"); s.thickness = .0035; s.offset = 0; s = q.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; return q


def scene(m):
    q = np.random.default_rng(6); water("lake", (.004, .012, .030), .015, 1.3, .45, .16, .05, 0, -16, 900); bpy.data.materials["lake"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .8
    for y, h, c, s in ((620, 74, "hill", 4), (430, 34, "near", 9)):
        g = glow(c, (0, 0, 0), 1); n_, l_ = g.node_tree.nodes, g.node_tree.links; b = n_["Principled BSDF"]; e = n_.new("ShaderNodeMapRange"); ge = n_.new("ShaderNodeNewGeometry"); sp = n_.new("ShaderNodeSeparateXYZ"); l_.new(ge.outputs["Position"], sp.inputs[0]); l_.new(sp.outputs[2], e.inputs["Value"]); e.inputs["From Max"].default_value = h * .8; e.inputs["To Min"].default_value = 1.9; e.inputs["To Max"].default_value = .85; l_.new(e.outputs[0], b.inputs["Emission Strength"])      # mist lies on the water
        N = 900; X = np.linspace(-520, 520, N); z = sum(smooth_noise((1, N), (0, sg), s + round(sg))[0] / np.abs(smooth_noise((1, N), (0, sg), s + round(sg))).max() * k_ for sg, k_ in ((46, 1), (17, .34), (6, .10), (1.6, .022))); z = (z - z.min()) / np.ptp(z); z = h * (.22 + .78 * z); mesh("hill", [(x, y - 60, -4) for x in X] + [(x, y + 90 * k / h, k) for x, k in zip(X, z)], [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)], g, None, True)
    small = [rose_mesh(30, .92, 90 + k, .04, k=(12, 11)) for k in range(3)]; P = []; wm = glow("wick", (1, .60, .24), 1); T_ = []; NS = 260 if WIDE else 170
    q2 = np.random.default_rng(31)          # those the opening passes; the page never sees them
    for n_ in range(NS + (60 if WHAT.startswith("open") else 0)):
        if n_ < NS: x, y = q.uniform(-9, 9), q.uniform(.6, 30)
        else: q = q2; x, y = q.choice((-1, 1)) * q.uniform(.5, 2.9), q.uniform(-11, .1)
        if n_ < NS and (abs(x) < .8 + .05 * y and y < 9 or math.hypot(x, y - 13) < 5.0 or abs(x) > .8 + y * (.36 if not WIDE else .62)): continue
        if any(math.hypot(x - a, (y - b) * .4) < .55 for a, b in T_): continue
        T_.append((x, y)); z = q.uniform(.34, .62); p = Vector((x, y, .06)); put(small[int(q.integers(3))], m, p, (q.normal(0, .12), -.25, 1), z); l = bpy.data.lights.new("candle", "POINT"); l.color = (1, .52, .20); l.shadow_soft_size = .03; lo = bpy.data.objects.new("candle", l); lo.visible_glossy = False; lo.location = p + Vector((0, -.02, z * .42)); col().objects.link(lo); setattr(ball(p + Vector((0, 0, z * .34)), .012, wm, 10), "visible_glossy", False); P.append((l, y))
    q = np.random.default_rng(16); feathers("float", [((q.normal(0, 2.6), q.uniform(2.0, 11), .012), (*q.normal(0, 1, 2), 0), (0, 0, 1), .20, .10, .1) for _ in range(70)], translucent("adrift", (.90, .07, .16), (1.0, .30, .38), .5, .3, 3), 9); H = []
    for d, e, r in ((1.55, 1500, .35), (.75, 900, .30)): l = bpy.data.lights.new("heart", "POINT"); l.color = (1, .50, .20); l.shadow_soft_size = r; o = bpy.data.objects.new("heart", l); o.visible_glossy = False; o.location = C + AX * d; col().objects.link(o); H.append((l, e))
    area("moon", (-9, -1, 13), (0, 13, 2), (5, 5), 1400, (.50, .62, 1)); s = bpy.data.lights.new("dawn", "SUN"); s.angle = .03; so = bpy.data.objects.new("dawn", s); col().objects.link(so); return P, H, wm, so, bpy.data.objects["moon"] if "moon" in bpy.data.objects else [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA"][0]


def light(u, L, S, near=1e9, heart_=1.0):
    P, H, wm, so, moon = L; k = world_at(u, S, so, moon)
    for l, y in P: l.energy = 5.5 * k * ease((near - y) / 4)
    for l, e in H: l.energy = e * k * heart_
    for n in wm.node_tree.nodes:
        if "Emission Strength" in n.inputs: n.inputs["Emission Strength"].default_value = 26 * k + .5
        elif n.type == "EMISSION": n.inputs["Strength"].default_value = 26 * k + .5
    def violet(im, w=max(0, 1 - abs(u - .24) / .24) * .55):
        a = np.asarray(im.convert("RGB"), np.float32); h = a.shape[0]; t = (np.clip(1 - np.arange(h) / (h * .52), 0, 1) ** .7)[:, None, None] * w; return Image.fromarray((a * (1 - t * (1 - np.array((.42, .30, .95))))).clip(0, 255).astype(np.uint8))
    I.AFTER.clear(); I.AFTER.append(violet); halo(.5, .60 if not WIDE else .55, .13, (1, .56, .28), .30 * k * heart_); halo(.5, .60 if not WIDE else .55, .42, (1, .34, .28), .14 * k * heart_); rich(1.16, 1.14)


def save(name):
    render_still(name + ".png"); im = Image.open(name + ".png")
    for f in I.AFTER: im = f(im)
    im.convert("RGB").save(name + ".jpg", quality=94); os.remove(name + ".png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); kind = WHAT.split("-")[0]; size = ((1280, 720) if WIDE else (720, 1280)); reset(*((size[0] // 2, size[1] // 2, 20) if TEST and not SPAN else (*size, 32))); sc = bpy.context.scene; c_ = sc.cycles; c_.use_light_tree = False; c_.max_bounces = 6; c_.transparent_max_bounces = 8; c_.adaptive_threshold = .05; sc.render.film_transparent = False; sc.render.use_persistent_data = False
    S = sky(); m = skin(); L = scene(m); cam = camera((0, -4.2, 1.7), (0, 13, 4.1 if not WIDE else 2.7), 34 if not WIDE else 35); cam.data.clip_end = 6000; o = None; N = WAY if kind == "way" else FILM
    for f in range(*(SPAN or (0, N))):
        name = os.path.join(OUT, "%s-%03d" % (WHAT, f)) + ("-test" if TEST else "")
        if TEST and not SPAN and f % 14 and f != N - 1 or not TEST and os.path.exists(name + ".jpg"): continue
        if kind == "way": u = f / (N - 1); o = blossom(m, o, .42 + .47 * ease(u * 1.05)); light(u, L, S)
        else:
            t = f / 24; k = ease(t / 4.3); o = blossom(m, o, mixn(.16, .42, ease((t - 2.0) / 2.3))); light(0, L, S, mixn(-13, 36, ease((t - .1) / 3.0)), ease((t - 1.9) / 1.3)); z = mixn(.34, 1.7, ease((t - .8) / 3.4)); cam.location = (-.10 * math.sin(k * 3.14), mixn(-12.6, -4.2, 1 - (1 - min(1, t / 4.4)) ** 2.0), z); aim_ = Vector((0, 13, mixn(3.4, 4.1 if not WIDE else 2.7, k))); cam.rotation_euler = (aim_ - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update(); save(name); print("FRAME", f, flush=True)
