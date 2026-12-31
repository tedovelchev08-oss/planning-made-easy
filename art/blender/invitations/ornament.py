"""The castle's drawn ornament, made with the lace-maker's tools (lace.py): gilded arabesques for its panels, a running frieze, and woven carpets.
  python ornament.py <folder>  ->  orn-panel.png (1 x 3, a candelabrum of scrolls), orn-frieze.png (4 x 1, repeats sideways), orn-carpet-<colour>.jpg (2 x 3, repeats lengthways)
Panel and frieze: red = height, alpha = where there is gold."""
import math, os, sys
import numpy as np
from PIL import Image, ImageFilter
from lace import Lace
PI = math.pi


def volute(L, p, a, r, side, th, leaves=4, buds=True):
    """a scroll that winds in on itself, throwing off leaves on its outer side; ends in an eye"""
    t = np.linspace(0, 1, 90); x, y = p; S = []
    for q in t: b = a + side * (2.75 * PI) * q ** 1.25; d = r * (1 - q * .80) * .092; x += d * math.cos(b); y += d * math.sin(b); S.append((x, y, b))
    for i in np.linspace(6, 52, leaves).astype(int): k = 1 - .5 * t[i]; L.leaf(S[i][:2], S[i][2] - side * .75, r * .62 * k, .50, max(3, th * .35), -side * .35)
    for i in np.linspace(14, 44, max(1, leaves - 2)).astype(int): L.leaf(S[i][:2], S[i][2] + side * .9, r * .30 * (1 - .4 * t[i]), .48, max(3, th * .3), side * .3)
    for i in range(89): L.cord([S[i][:2], S[i + 1][:2]], th * (1 - .55 * t[i]))
    c = S[-1]; L.daisy(c[:2], r * .20, a, max(3, th * .3), 5) if buds else None; return S
def panel(L, R, W, H, y0=None, y1=None, cx=None, k=1.0):
    """both halves at once; L takes the scrolls and leaves, R the flowers"""
    cx = W / 2 if cx is None else cx; y0 = H * .975 if y0 is None else y0; y1 = H * .02 if y1 is None else y1; q = np.random.default_rng(5); th = 13 * k; X = lambda s, x: cx + s * x; A = lambda s, a: a if s > 0 else PI - a; span = y0 - y1; L.cord([(cx, y0 - 40 * k), (cx, y1 + 60 * k)], th * .8)
    y = y0; r = W * .50 * k; n = 0
    while y - r * 1.25 > y1 + 40 * k:
        for s in (-1, 1): volute(L, (X(s, 6), y - r * .10), A(s, -.35), r, -s, th * (r / (W * .5 * k)) ** .5, 5); L.leaf((X(s, 4), y - r * .12), A(s, -1.15), r * .72, .42, 5 * k, s * .25); L.curl((X(s, 4), y - r * .30), A(s, -1.0), r * .50, s, 5 * k)
        L.leaf((cx, y - r * .25), -PI / 2, r * .85, .42, 6 * k, 0); R.rose((cx, y - r * .12), r * .23, n * .7, 6 * k); [R.daisy((X(s, r * .50), y - r * .98), r * .10, .4 * s, 4 * k) for s in (-1, 1)]
        y -= r * 1.28; r *= .86; n += 1
    [L.leaf((cx, y + r * .1), -PI / 2 + o, r * (.9 - .25 * abs(o)), .40, 5 * k, .3 * o) for o in (-1.0, -.5, 0, .5, 1.0)]; R.rose((cx, y + r * .1), r * .20, 0, 5 * k)
def frieze(L, R, W, H, n=4):
    """a wave of scrolls, one up, one down, a rose in every turn"""
    w = W / n; t = np.linspace(0, 1, 400); S = np.array([(W * u, H / 2 + H * .26 * math.cos(u * n * PI * 2 / 2 * 2)) for u in t]); L.cord(S, 16); D = np.gradient(S, axis=0); g = np.arctan2(D[:, 1], D[:, 0])
    for i in range(n * 2):
        s = -1 if i % 2 else 1; j = min(399, int((i + .25) / (n * 2) * 399)); volute(L, S[j], g[j] + s * .35 - s * .7, H * .50, s if False else -s, 13, 4); [L.leaf(S[min(399, j + d)], g[min(399, j + d)] + s * o, H * .24, .46, 6, .25 * s) for d, o in ((-14, .8), (12, .9), (20, -.7))]
    for i in range(n * 2): x = (i + .0) * w / 2; R.rose((x, H / 2 + (H * .26 if i % 2 == 0 else -H * .26)), H * .125, i, 7)
def both(f, fn, W, H):
    L = Lace(W, H); fn(L, L, W, H); L.save(f)
TONES = {"rose": ((.50, .27, .27), (.66, .43, .40), (.36, .16, .18)), "crimson": ((.30, .012, .020), (.42, .03, .035), (.14, .006, .016)), "ivory": ((.80, .73, .62), (.66, .55, .42), (.62, .36, .34)), "midnight": ((.030, .050, .15), (.05, .09, .22), (.012, .02, .07))}
def carpet(f, tone, W=1536, H=2304):
    """field, medallion, a border of running scrolls between gold lines; colours are linear light"""
    field, damask, band = (np.array(c) for c in TONES[tone]); y, x = np.mgrid[0:H, 0:W].astype(np.float32); e = np.minimum(x, W - 1 - x) / W; I = np.broadcast_to(field, (H, W, 3)).copy(); gold = np.array((.62, .38, .11)); pale = np.array((.86, .70, .42)); rose = np.array((.72, .22, .26)); cream = np.array((.92, .80, .66))
    def lay(A, a, lo, hi, x0=0, y0=0, part=1.0): h, w = A.shape[:2]; al = (A[..., 3:4] / 255.) * part; s = (A[..., :1] / 255.) ** 1.2; I[y0:y0 + h, x0:x0 + w] = I[y0:y0 + h, x0:x0 + w] * (1 - al) + (lo * (1 - s) + hi * s) * al
    def pic(L): return np.dstack([np.asarray(L.H)] * 3 + [np.asarray(L.A)])
    D = Lace(W, H, True)                                                  # tone on tone behind it all
    for i in range(4):
        for j in range(6): c = ((i + .5 * (j % 2)) * W / 4, (j + .5) * H / 6); [D.leaf(c, a, 150, .5, 5, .2) for a in np.arange(6) * PI / 3]; D.daisy(c, 60, j, 5)
    lay(pic(D), 1, damask * .92, damask * 1.15)
    F, G = Lace(W, H, True), Lace(W, H, True); c = (W / 2, H / 2)
    for a in np.arange(8) * PI / 4:
        for s in (-1, 1): volute(F, (c[0] + 120 * math.cos(a), c[1] + 120 * math.sin(a)), a + s * .25, 300, s, 11, 4)
        F.leaf((c[0] + 150 * math.cos(a), c[1] + 150 * math.sin(a)), a, 330, .40, 6, 0)
    for yy in (0,):                                                       # between the medallions
        for s in (-1, 1):
            for v in (-1, 1): volute(F, (c[0] + s * 30, yy + v * 60), (0 if s > 0 else PI) + s * v * .5, 300, s * v, 12, 5); volute(F, (c[0] + s * 20, yy + v * 90), v * PI / 2 - s * v * .35, 260, -s * v, 11, 4)
        for k in range(7): a = k * 2 * PI / 7; G.rose((c[0] + 105 * math.cos(a), yy + 105 * math.sin(a)), 74, k, 6)
        G.rose((c[0], yy), 120, 0, 7)
    lay(pic(F), 1, gold * .8, pale); [G.rose((c[0] + 165 * math.cos(a), c[1] + 165 * math.sin(a)), 88, a, 6) for a in np.arange(8) * PI / 4 + .39]; G.rose(c, 175, 0, 8); lay(pic(G), 1, rose if tone != "crimson" else cream * .8, cream)
    b = .135; m = e < b; I[m] = np.broadcast_to(band, I.shape)[m]; bw = int(W * b); n = int(round(H / (bw * .78) / 4)) * 4 // 4; L, Q = Lace(H, int(bw * .78)), Lace(H, int(bw * .78)); frieze(L, Q, H, int(bw * .78), 4)
    for k in (0, 1):
        for A, lo, hi in ((pic(L), gold * .75, pale), (pic(Q), rose, cream)): B = np.rot90(A, 1 if k else 3); lay(B, 1, lo, hi, (int(bw * .11) if not k else W - int(bw * .11) - B.shape[1]), 0)
    for lo, hi in ((.004, .010), (b - .006, b + .004), (b + .012, b + .016)): k = (e > lo) & (e < hi); I[k] = gold * 1.1
    I *= (1 + .10 * np.random.default_rng(1).normal(0, 1, (H, W, 1))); I = np.clip(I, 0, 1) ** (1 / 2.2); Image.fromarray((I * 255).astype(np.uint8)).save(f, quality=94)


def draw(d):
    os.makedirs(d, exist_ok=True); both(os.path.join(d, "orn-panel.png"), panel, 1536, 4608); both(os.path.join(d, "orn-frieze.png"), frieze, 4096, 1024); [carpet(os.path.join(d, "orn-carpet-%s.jpg" % t), t) for t in TONES]
if __name__ == "__main__": draw(sys.argv[1])
