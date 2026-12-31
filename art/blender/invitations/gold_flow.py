"""LIQUID GOLD, the pour: gold runs down the screen in streams until it covers everything, then tears open
from the middle and draws back to the edges, where it stays, slowly moving.

  flow    the opening, 100 frames at 24 a second (tall 1080 x 1920, wide 1920 x 1080)
  idle    the pools that are left, 72 frames that loop
  river   two bands of gold to lie between sections, on nothing
  frame   a melted frame, cut into nine by the page (border-image)

Run:  blender -b --python-use-system-env -P art/blender/invitations/gold_flow.py -- <flow|idle|river|frame> <out> <tall|wide> [test]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "concepts"), os.path.join(HERE, "..", "materials")]
from cast_gold import *  # noqa: E402,F403

FILL, OPEN, END, LOOP = 44, 54, 100, 72


def smin(a, b, k):
    u = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - u) + a * u - k * u * (1 - u)


def noise(shape, sy, sx, seed):
    n = gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (sy, sx), mode="wrap")
    return (n - n.mean()) / n.std()


class Sheet:
    """one grid the size of the picture whose heights change from frame to frame"""
    def __init__(self, w, h, cells, mat):
        self.px = cells / h; m = 0.12
        self.W, self.H = int((w + 2 * m) * self.px), int((h + 2 * m) * self.px)
        ys, xs = np.mgrid[0:self.H, 0:self.W]
        self.x, self.y = (xs / self.px - w / 2 - m).astype(np.float32), (h / 2 + m - ys / self.px).astype(np.float32)
        i, j = np.mgrid[0:self.H - 1, 0:self.W - 1]; a = (i * self.W + j).ravel()
        f = np.stack([a, a + self.W, a + self.W + 1, a + 1], -1).astype(np.int32)
        me = self.me = bpy.data.meshes.new("Sheet"); me.vertices.add(self.W * self.H); me.loops.add(f.size); me.polygons.add(len(f))
        me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32))
        self.co = np.stack([self.x, self.y, np.zeros_like(self.x)], -1)
        me.vertices.foreach_set("co", self.co.ravel()); me.update(calc_edges=True); me.validate()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat)
        self.ob = bpy.data.objects.new("Sheet", me); bpy.context.scene.collection.objects.link(self.ob)

    def set(self, d, radius, ripple, soft=0.012, drops=()):
        """d: distance outside the gold (negative inside), only roughly right; the edge is measured again here"""
        m = d < 0
        if m.all():
            q = np.full(d.shape, 9.0, np.float32)
        else:
            e = (edt(m) - edt(~m)).astype(np.float32)
            # counted in whole cells the edge has stairs in it: close to it, take the true distance from the slope of d
            gy, gx = np.gradient(d); near = np.clip(-d / np.maximum(np.hypot(gx, gy), 1e-5), -6, 6)
            t = smoothstep(2.0, 5.0, np.abs(e))
            q = gaussian_filter(near * (1 - t) + e * t, 1.6) / self.px
        h = drop(q, self.px, radius * 0.7) + gaussian_filter(ripple * smoothstep(0.0, radius * 0.9, q), soft * self.px)
        z = np.minimum(h, np.maximum(q * 4, -radius))   # one wall through the ground, no step at the edge
        for cx, cy, r in drops:                                  # beads left behind: low round caps, found when the sheet has gone by
            z = np.maximum(z, 0.75 * (np.sqrt(np.maximum((r * 1.12) ** 2 - (self.x - cx) ** 2 - (self.y - cy) ** 2, 0)) - r * 0.5))
        self.co[..., 2] = z
        self.me.vertices.foreach_set("co", self.co.ravel()); self.me.update()


def black():
    bpy.ops.mesh.primitive_plane_add(size=40); o = bpy.context.active_object
    m = bpy.data.materials.new("Black"); m.use_nodes = True; m.node_tree.nodes.clear()
    e = m.node_tree.nodes.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = 0
    m.node_tree.links.new(e.outputs[0], m.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0]); o.data.materials.append(m)


POOLS = {"tall": [(0.70, 0.52, 0.42), (0.66, 0.02, 0.20), (-0.72, 0.16, 0.24), (-0.60, -1.06, 0.50), (0.62, -1.08, 0.44), (0.0, -1.22, 0.30)],
         "wide": [(1.98, 0.66, 0.86), (1.36, 1.14, 0.36), (-2.04, -0.58, 0.92), (-1.30, -1.18, 0.44), (1.86, -1.08, 0.52), (-1.86, 1.12, 0.50)]}
DROPS = {"tall": [(0.33, 0.150, 0.030), (0.245, 0.215, 0.014), (-0.40, -0.075, 0.022), (-0.45, -0.60, 0.034), (-0.375, -0.535, 0.013), (0.44, -0.625, 0.024), (0.20, 0.80, 0.020), (-0.44, 0.70, 0.026)],
         "wide": [(1.10, 0.44, 0.045), (1.00, 0.34, 0.020), (-1.06, -0.66, 0.050), (-0.95, -0.56, 0.022), (1.22, -0.72, 0.034), (-1.24, 0.72, 0.034), (-1.12, 0.62, 0.015)]}


def left_over(s, shape):
    d = np.full(s.x.shape, 9.0, np.float32)
    for cx, cy, r in POOLS[shape]:
        d = smin(d, np.hypot(s.x - cx, (s.y - cy) * 0.92) - r, 0.10)
    return d


def scene(shape, spp, cells):
    W, H = (1080, 1920) if shape == "tall" else (1920, 1080)
    w, h = 2 * W / H, 2.0
    sc = reset(W, H, spp); sc.cycles.glossy_bounces = 3; sc.cycles.max_bounces = 6   # more, and gold facing gold goes red
    studio("photo_studio_loft_hall", 0.95, 60); soft_studio(); black(); lights(); overhead(w, h, 14)
    return Sheet(w, h, cells, liquid_gold()), w, h


SHEET = 0.018


def flow_frame(s, shape, f, tex):
    n_edge, n_run, n_a, n_b, n_c = tex; px = s.px; rng = np.random.default_rng(8)
    half = 1.0 * (0.5625 if shape == "tall" else 1.7778); d = np.full(s.x.shape, 9.0, np.float32)
    k = 5 if shape == "tall" else 11
    xs = np.linspace(-half * 0.86, half * 0.86, k) + rng.uniform(-0.04, 0.04, k); late = rng.permutation(k) / k * 13; wd = rng.uniform(0.042, 0.072, k)
    if f <= OPEN:                                                # the streams: each a rounded tongue, wider as it runs
        for x0, t0, r0 in zip(xs, late, wd):
            t = max(0.0, f - t0)
            if t <= 0:
                continue
            tip = 1.10 - 0.013 * t - 0.00235 * t * t; r = r0 * (0.8 + 0.032 * t)
            sway = x0 + 0.020 * np.sin(s.y * 5 + x0 * 9)
            dy = np.maximum(tip + r - s.y, 0)
            bulge = 1 + 0.35 * np.exp(-((s.y - tip - r) / 0.10) ** 2)
            d = smin(d, np.hypot(s.x - sway, dy) - r * bulge, 0.045)
        d = d - 0.5 * smoothstep(FILL - 20, FILL + 2, f) ** 2
    if f >= FILL:                                                 # one sheet, then a hole that runs outward
        o = left_over(s, shape); u = min(1.0, max(0.0, (f - OPEN) / (END - 10 - OPEN)))
        g = (2.4 if shape == "wide" else 1.25) * (1 - ease_out(u)) ** 1.15
        d2 = o - g + 0.07 * n_edge * min(1.0, g * 2.2)
        d = np.minimum(d, d2) if f <= OPEN else d2
    run = float(1 - smoothstep(OPEN - 4, END - 8, f))
    sh = f * 0.021 * px; a, b = int(sh), sh - int(sh)             # what runs on the surface runs down it
    r1 = np.roll(n_run, a, 0) * (1 - b) + np.roll(n_run, a + 1, 0) * b
    # on one closed sheet the streams' deep ripples turn into dark eyes (and their clipped tops into flat orange ones):
    # there they are shallower, and rounded off instead of clipped
    r1 = r1[:s.H, :s.W]; shut = float(smoothstep(FILL - 24, FILL - 11, f))
    lines = 0.038 * (1 - shut) * np.clip(r1, -1.7, 2.4) + SHEET * shut * np.tanh(r1 / 1.6) * 1.6
    s.set(d, 0.17, run * lines + 0.010 * (1 - run) * n_a, drops=DROPS[shape] if f >= FILL else ())


def textures(s):
    H2 = s.H * 2; px = s.px
    return (noise((s.H, s.W), 0.10 * px, 0.10 * px, 1), noise((H2, s.W), 0.30 * px, 0.085 * px, 2), noise((s.H, s.W), 0.12 * px, 0.12 * px, 3),
            noise((s.H, s.W), 0.12 * px, 0.12 * px, 4), noise((s.H, s.W), 0.045 * px, 0.045 * px, 5))


def shoot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:]; which, out, shape = av[0], av[1], av[2]; quick = av[-1].startswith("test"); since = int(av[-1][5:]) if av[-1].startswith("from=") else 0      # from=30: only that frame and later
    if which in ("flow", "idle"):
        s, w, h = scene(shape, 64, 1250 if shape == "tall" else 1000); tex = textures(s)
        fold = os.path.join(out, "%s-%s_frames" % (which, shape)); os.makedirs(fold, exist_ok=True)
        rest = left_over(s, shape)
        for f in ((28, 36, 46, 56, 66, 80) if quick else range(since, END)) if which == "flow" else ((0, 30) if quick else range(LOOP)):
            if which == "flow":
                flow_frame(s, shape, f, tex)
            else:
                p = 2 * math.pi * f / LOOP
                s.set(rest + 0.006 * (tex[0] * (math.cos(p) - 1) + tex[4] * math.sin(p)), 0.17, 0.010 * (tex[2] * math.cos(p) + tex[3] * math.sin(p)), drops=DROPS[shape])
            shoot(os.path.join(fold, "f%04d.png" % (f + 1)))
    if which in ("river", "frame"):
        for k in ((0, 1) if which == "river" else (0,)):
            W, H = (2200, 790) if which == "river" else (1080, 1440)
            setup(W, H, 128); lights(); h = 0.86 if which == "river" else 2.0; w = h * W / H; overhead(max(w, h), max(w, h), 14)
            s = Sheet(w, h, 1000 if which == "river" else 1400, liquid_gold()); t = textures(s)
            if which == "river":
                x = s.x if k == 0 else -s.x
                mid = 0.10 * np.sin(x * 2.6 + 0.5) + 0.05 * np.sin(x * 6.1 + 1.0 + k) - 0.05 * x
                wide = 0.060 + 0.050 * np.sin(x * 3.4 + 2.0 + 2 * k) + 0.075 * np.abs(x / 1.2) ** 2
                d = np.abs(s.y - mid) - np.maximum(wide, -0.05) + 0.012 * t[0]
                beads = [((cx if k == 0 else -cx), cy, r) for cx, cy, r in ((-0.62, 0.26, 0.030), (-0.52, 0.31, 0.013), (0.18, -0.25, 0.034), (0.27, -0.31, 0.015), (0.74, 0.21, 0.020))]
            else:
                bx, by = w / 2 - 0.115, h / 2 - 0.115; q = np.hypot(np.maximum(np.abs(s.x) - bx + 0.09, 0), np.maximum(np.abs(s.y) - by + 0.09, 0)) + np.minimum(np.maximum(np.abs(s.x) - bx, np.abs(s.y) - by) + 0.09, 0) - 0.09
                d = np.abs(q) - 0.040 + 0.012 * t[0]
            s.set(d, 0.10, 0.006 * t[2], 0.010, beads if which == "river" else ()); shoot(os.path.join(out, "%s-%d.png" % (which, k)))
