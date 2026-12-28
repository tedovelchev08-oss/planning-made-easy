"""The web files for Jackpot, from jackpot.py's renders.
  python pack_jackpot.py <renders/jackpot> <public/designs/jackpot/assets>"""
import glob, os, shutil, sys, tempfile
import numpy as np
from PIL import Image
from packing import save, film, sizes
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
def op(n, e="png"): return Image.open(os.path.join(src, n + "." + e))
def rich(i):
    """warm things warmer: gold as gold and not brass, red as red"""
    a = np.asarray(i, np.float32).copy(); c = a[..., :3]; k = np.clip((c[..., :1] - c[..., 2:]) / 60, 0, 1); a[..., :3] = c * (1 - k) + 255 * np.clip(c / 255 * np.array((1.10, 1.05, 1.0)), 0, 1) ** np.array((.95, 1.18, 1.9)) * k; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
def fit(n, w): i = rich(op(n).convert("RGBA")); i = i.crop((0, 0, i.width, round(i.height * .89))) if n[:5] == "lever" else i; return i.resize((w, round(w * i.height / i.width)), Image.LANCZOS)
def sheet(n, k, w): L = [fit("%s%02d" % (n, a), w) for a in range(k)]; s = Image.new("RGBA", (w * k, L[0].height)); [s.paste(i, (a * w, 0)) for a, i in enumerate(L)]; return s


for f in sorted(glob.glob(os.path.join(src, "room-*-*.jpg"))): n = os.path.basename(f)[:-4]; "test" in n or save(Image.open(f), out, n, 82)
for n in ("heart", "seven", "cherry", "bell", "gem", "ring", "clover"): save(fit("sym-" + n, 200), out, "sym-" + n, 86)
for n, w in (("coin-a", 280), ("coin-b", 280), ("ticket", 760), ("panel", 760)): save(fit(n, w), out, n, 86)
save(sheet("lever", 12, 250), out, "lever", 84); save(sheet("spin", 12, 160), out, "spin", 84)
for s in ("tall", "wide"):
    o = sorted(glob.glob(os.path.join(src, "open-%s-[0-9][0-9][0-9].jpg" % s)))
    if len(o) == 112: t = tempfile.mkdtemp(); [shutil.copy(f, os.path.join(t, "%03d.jpg" % k)) for k, f in enumerate(o)]; film(t, 112, os.path.join(out, "open-%s.mp4" % s), 25); shutil.rmtree(t); save(Image.open(o[0]), out, "start-" + s, 60)
sizes(out)
