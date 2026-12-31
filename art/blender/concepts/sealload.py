"""THE SEAL SETS (a loader): wax pools on the onyx ground, then a stamp of two interlocked rings presses
in. 24 frames; the page shows frame round(progress * 23), so the picture is the real progress."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy.ndimage import map_coordinates

out = sys.argv[-1]
os.makedirs(out, exist_ok=True)
sc = reset(360, 360, 40)
world((0.02, 0.018, 0.016), 0.3)
sc.render.film_transparent = False

EXT, RES = 2.2, 700
yy, xx = np.mgrid[0:RES, 0:RES]
px = RES / (2 * EXT)
# the stamp: two interlocked rings (the brand's mark), raised in the impression
def ring_mask(cx, cy, r, w):
    d = np.hypot(xx - (RES / 2 + cx * px), yy - (RES / 2 + cy * px))
    return np.clip(1 - np.abs(d - r * px) / (w * px), 0, 1)
mark = np.maximum(ring_mask(-0.28, 0, 0.52, 0.055), ring_mask(0.28, 0, 0.52, 0.055))
mark = gaussian_filter(np.flipud(mark), 1.5)
RIP = smooth_noise((RES, RES), 22, 11)
k = np.arange(2, 10)
rng = np.random.default_rng(3)
amp = 0.07 / k ** 0.85 * rng.uniform(0.5, 1.3, k.size)
ph = rng.uniform(0, 2 * np.pi, k.size)

bpy.ops.mesh.primitive_grid_add(x_subdivisions=420, y_subdivisions=420, size=2 * EXT)
wax = bpy.context.active_object
me = wax.data
co0 = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co0); co0 = co0.reshape(-1, 3)
X, Y = co0[:, 0].astype(float), co0[:, 1].astype(float)
r = np.hypot(X, Y); th = np.arctan2(Y, X)
u = ((X + EXT) / (2 * EXT) * (RES - 1)); v = ((Y + EXT) / (2 * EXT) * (RES - 1))
samp = lambda a: map_coordinates(a, [v, u], order=1)
MARK, RIPS = samp(mark), samp(RIP)
LOBES = (amp[:, None] * np.sin(k[:, None] * th[None, :] + ph[:, None])).sum(0)
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
m, n, l, b = principled("Wax", (0.13, 0.005, 0.009), 0.3)
b.inputs["Subsurface Weight"].default_value = 0.25
b.inputs["Subsurface Radius"].default_value = (0.9, 0.15, 0.1)
b.inputs["Subsurface Scale"].default_value = 0.03
me.materials.append(m)
ground(principled("Onyx", (0.006, 0.0055, 0.005), 0.7)[0], 30, 0.0)

def heights(t):
    pour = ease_out(min(t / 0.55, 1))
    press = ease_io(max((t - 0.55) / 0.45, 0))
    R = (0.35 + 1.30 * pour) * (1 + LOBES * pour)
    H0 = 0.30 - 0.06 * pour
    tt = r / R
    puddle = H0 * np.clip(1 - tt ** 7, 0, 1) ** 0.32
    RS = 1.15
    inside = smoothstep(RS + 0.035, RS - 0.035, r) * press
    rim = 0.045 * press * np.exp(-((r - (RS + 0.075)) / 0.07) ** 2)
    face = (H0 - 0.05) + 0.04 * MARK
    h = puddle * (1 - inside) + face * inside + (rim + 0.007 * RIPS * pour) * (tt < 1)
    return np.where(tt < 1, h, -0.05)

area("Key", (-6, 3, 2.6), (0, 0, 0), size=(3, 5), energy=2400, color=(1.0, 0.9, 0.78))
cam = camera((0, -0.6, 10.6), (0, 0, 0), lens=85)
for i in range(24):
    co = co0.copy(); co[:, 2] = heights(i / 23)
    me.vertices.foreach_set("co", co.ravel()); me.update()
    render_still(os.path.join(out, f"seal{i:02d}.png"))
