"""Bridal lace, drawn by us stitch by stitch: roses, leaves and tendrils with a corded edge, for the château's gowns.
  python lace.py <folder>   ->  lace-hem.png (90 cm wide, repeats sideways, scalloped at the bottom, climbing vines), lace-all.png (36 cm, repeats both ways),
                                lace-edge.png (45 cm wide strip, repeats sideways). Red = how high the thread stands, alpha = where there is thread."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


class Lace:
    def __init__(s, w, h, tall=False): s.w, s.h, s.tall = w, h, tall; s.A = Image.new("L", (w, h), 0); s.H = Image.new("L", (w, h), 0); s.a, s.d = ImageDraw.Draw(s.A), ImageDraw.Draw(s.H)
    def each(s, P):
        P = np.asarray(P, float); x0, x1, y0, y1 = P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()
        for i in (-1, 0, 1):
            for j in ((-1, 0, 1) if s.tall else (0,)):
                if x1 + i * s.w > -20 and x0 + i * s.w < s.w + 20 and y1 + j * s.h > -20 and y0 + j * s.h < s.h + 20: yield [(x + i * s.w, y + j * s.h) for x, y in P]
    def fill(s, P, a=205, h=105):
        for Q in s.each(P): s.a.polygon(Q, a); s.d.polygon(Q, h)
    def cord(s, P, w=5, h=255, a=255):
        for Q in s.each(P):
            s.a.line(Q, a, int(w), "curve"); s.d.line(Q, h, int(w), "curve")
            for x, y in (Q[0], Q[-1]): r = w / 2; s.a.ellipse((x - r, y - r, x + r, y + r), a); s.d.ellipse((x - r, y - r, x + r, y + r), h)
    def petal(s, c, a, r0, r1, w, th, ruff=.06, n=30):
        """a petal from radius r0 to r1 round c, w wide (radians), with ribs and a cord round it"""
        t = np.linspace(-1, 1, n); R = r0 + (r1 - r0) * (1 - np.abs(t) ** 2.6) ** .5 * (1 + ruff * np.cos(t * 9)); E = [(c[0] + R[i] * math.cos(a + t[i] * w * (.55 + .45 * (R[i] - r0) / (r1 - r0 + 1e-6))), c[1] + R[i] * math.sin(a + t[i] * w * (.55 + .45 * (R[i] - r0) / (r1 - r0 + 1e-6)))) for i in range(n)]; s.fill(E)
        for k in np.linspace(-.8, .8, max(3, int((r1 - r0) * w / th / 1.5))): i = int((k + 1) / 2 * (n - 1)); q = r0 + .10 * (r1 - r0); s.cord([(c[0] + q * math.cos(a + k * w * .5), c[1] + q * math.sin(a + k * w * .5)), (c[0] * .12 + E[i][0] * .88, c[1] * .12 + E[i][1] * .88)], max(1, th * .42), 178, 235)
        s.cord(E, th)
    def rose(s, c, r, turn=0.0, th=5):
        for n, r0, r1, w, off in ((7, .42, 1.0, .56, 0), (6, .26, .70, .62, .4), (5, .10, .44, .72, .1)):
            for k in range(n): a = turn + off + 2 * math.pi * k / n; s.petal(c, a, r * r0, r * r1, w, th)
        s.fill([(c[0] + r * .15 * math.cos(a), c[1] + r * .15 * math.sin(a)) for a in np.linspace(0, 6.3, 24)], 255, 150); s.cord([(c[0] + r * .13 * (1 - t) * math.cos(t * 13), c[1] + r * .13 * (1 - t) * math.sin(t * 13)) for t in np.linspace(0, 1, 40)], th * .8)
    def daisy(s, c, r, turn=0.0, th=4, n=6):
        for k in range(n): s.petal(c, turn + 2 * math.pi * k / n, r * .18, r, .50, th, 0)
        s.fill([(c[0] + r * .2 * math.cos(a), c[1] + r * .2 * math.sin(a)) for a in np.linspace(0, 6.3, 20)], 255, 255)
    def leaf(s, p, a, l, w=.40, th=4, bend=.25):
        u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a))); t = np.linspace(0, 1, 26); mid = np.array(p)[None] + np.outer(t * l, u) + np.outer(bend * l * t * t, v); g = np.sin(math.pi * t ** .8) * w * l * .5; L, R = mid + g[:, None] * v, mid - g[:, None] * v; s.fill(np.concatenate([L, R[::-1]]))
        for i in range(3, 23, 2): s.cord([mid[i], L[min(25, i + 2)] * .92 + mid[i] * .08], max(1, th * .42), 178, 235); s.cord([mid[i], R[min(25, i + 2)] * .92 + mid[i] * .08], max(1, th * .42), 178, 235)
        s.cord(mid, th * .8); s.cord(np.concatenate([L, R[::-1]]), th)
    def curl(s, p, a, r, side=1, th=4, turns=1.5):
        t = np.linspace(0, 1, 60); k = turns * 2 * math.pi; pts = []; x, y = p
        for q in t: b = a + side * k * q ** 1.6; d = r * (1 - q * .86) * .17; x += d * math.cos(b); y += d * math.sin(b); pts.append((x, y))
        s.cord(pts, th); x, y = pts[-1]; s.fill([(x + th * 1.8 * math.cos(b), y + th * 1.8 * math.sin(b)) for b in np.linspace(0, 6.3, 16)], 255, 255); return pts
    def spray(s, p, a, l, q, th=4, side=1, buds=3):
        """a stem with leaves on both sides and a flower at its tip"""
        t = np.linspace(0, 1, 60); S = np.array([(p[0] + l * u * math.cos(a) - side * l * .22 * math.sin(math.pi * u) * math.sin(a), p[1] + l * u * math.sin(a) + side * l * .22 * math.sin(math.pi * u) * math.cos(a)) for u in t]); s.cord(S, th * 1.2); D = np.gradient(S, axis=0); g = np.arctan2(D[:, 1], D[:, 0]); n = max(3, int(l / (th * 13)))
        for j, i in enumerate(np.linspace(6, 52, n).astype(int)): k = 1 if j % 2 else -1; m = (1 - .5 * t[i]) * l * .40; s.leaf(S[i], g[i] + k * .85, m, .46, th, -.22 * k)
        return S[-1], g[-1]
    def save(s, f, net=0):
        H = np.asarray(s.H.filter(ImageFilter.GaussianBlur(1.3)), np.uint8); A = np.asarray(s.A.filter(ImageFilter.GaussianBlur(.6)), np.uint8); A = np.maximum(A, net); Image.fromarray(np.dstack([H, H, H, A])).save(f)


def hem(f, N=4096):
    """bottom edge of a gown: scallops, big roses, vines climbing and thinning into sprays"""
    L = Lace(N, N); q = np.random.default_rng(4); n = 10; W = N / n; y0 = N - 150
    for i in range(n):
        x = (i + .5) * W; t = np.linspace(0, math.pi, 40); E = [(x - W / 2 * math.cos(a), y0 + 112 * math.sin(a) ** .8) for a in t]; L.fill(E + [(x + W / 2, y0 - 60), (x - W / 2, y0 - 60)], 150, 70); L.cord(E, 9); L.cord([(x - W / 2 * .86 * math.cos(a), y0 + 82 * math.sin(a) ** .8) for a in t], 4)
        for a in np.linspace(.28, math.pi - .28, 9): p = (x - W / 2 * .72 * math.cos(a), y0 + 54 * math.sin(a) ** .8); L.fill([(p[0] + 10 * math.cos(b), p[1] + 10 * math.sin(b)) for b in np.linspace(0, 6.3, 14)], 255, 255)
        L.leaf((x, y0 + 30), -math.pi / 2 - .5, 150, .5, 5, -.2); L.leaf((x, y0 + 30), -math.pi / 2 + .5, 150, .5, 5, .2); L.leaf((x, y0 + 36), -math.pi / 2, 170, .42, 5, 0)
    for i in range(5):                                                 # five vines to a repeat, tall and short by turns
        x = (i + .5) * N / 5; tall = (1.0, .62, .84, .56, .74)[i]; H = (N - 520) * tall; k = 1 if i % 2 else -1; t = np.linspace(0, 1, 240); S = np.array([(x + k * 190 * math.sin(u * 8.2) * (1 - .45 * u), y0 - 60 - H * u) for u in t]); L.cord(S, 10); D = np.gradient(S, axis=0); g = np.arctan2(D[:, 1], D[:, 0])
        m = int(15 * tall) + 2
        for j, a in enumerate(np.linspace(10, 226, m).astype(int)):
            e = -1 if j % 2 else 1; z = 1 - .55 * t[a]; p, b = L.spray(S[a], g[a] + e * (.95 + .2 * q.random()), 330 * z * (.85 + .3 * q.random()), q, 5, -e); L.daisy(p, 48 * z + 10, b, 4)
            L.curl(S[min(239, a + 5)], g[a] - e * .7, 120 * z, -e, 4)
            L.leaf(S[a], g[a] - e * .75, 270 * z, .44, 5, .25 * e)
        for u, r in ((.03, 175), (.21, 150), (.42, 118), (.63, 88), (.82, 62)): L.rose(S[int(u * 239)], r, q.random() * 6, 6)
        L.leaf(S[-1], g[-1], 120, .4, 5, .1); L.rose((x + N / 10, y0 - 150), 118, q.random() * 6, 6); L.leaf((x + N / 10, y0 - 240), -math.pi / 2, 210, .4, 5, .1); [L.leaf((x + N / 10, y0 - 200), -math.pi / 2 + o, 190, .42, 5, .25 * o) for o in (-.8, .8)]
    L.save(f)
def allover(f, N=3072):
    """for bodices and sleeves: close, the same in every direction"""
    L = Lace(N, N, True); q = np.random.default_rng(9); C = [(.25, .22), (.75, .47), (.25, .72), (.75, .97)]
    for i, (x, y) in enumerate(C):
        c = (x * N, y * N); k = 1 if i % 2 else -1
        for a in np.arange(6) * math.pi / 3 + .3 * k: p, b = L.spray((c[0] + 200 * math.cos(a), c[1] + 200 * math.sin(a)), a, 460, q, 9, k); L.daisy(p, 112, b, 8); L.curl((c[0] + 330 * math.cos(a + .52), c[1] + 330 * math.sin(a + .52)), a + .4, 230, k, 8)
        L.rose(c, 300, q.random() * 6, 11); [L.leaf((c[0] + 285 * math.cos(a), c[1] + 285 * math.sin(a)), a, 330, .5, 9, .2 * k) for a in np.arange(6) * math.pi / 3 + .3 * k + .52]; [L.daisy((c[0] + dx, c[1] + dy), 120, i, 9) for dx, dy in ((0, N * .25), (N * .25, -N * .125 * k * 3))]
    L.save(f)
def edge(f, W=4096, H=1024):
    L = Lace(W, H); q = np.random.default_rng(2); n = 8; w = W / n; y0 = H - 130
    for i in range(n):
        x = (i + .5) * w; t = np.linspace(0, math.pi, 40); E = [(x - w / 2 * math.cos(a), y0 + 116 * math.sin(a) ** .8) for a in t]; L.fill(E + [(x + w / 2, y0 - 50), (x - w / 2, y0 - 50)], 150, 70); L.cord(E, 14); L.rose((x, y0 - 90), 165, q.random() * 6, 9); [L.leaf((x, y0 - 170), -math.pi / 2 + o, 300 - 70 * abs(o), .42, 8, .3 * o) for o in (-1.0, 0, 1.0)]
        p, b = L.spray((x + w / 2, y0 + 10), -math.pi / 2, 480, q, 8, 1 if i % 2 else -1); L.daisy(p, 84, b, 7); [L.curl((x + w / 2, y0 - 60), -math.pi / 2 + o, 190, 1 if o > 0 else -1, 7) for o in (-.8, .8)]
    L.save(f)


if __name__ == "__main__":
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); [fn(os.path.join(d, "lace-%s.png" % n)) for fn, n in ((hem, "hem"), (allover, "all"), (edge, "edge"))]
