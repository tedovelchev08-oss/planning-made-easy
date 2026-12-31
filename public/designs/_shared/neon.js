/* ============================================================
   NEON: a word bent out of glass tube
   ------------------------------------------------------------
   A sign maker follows the middle of each stroke with one tube. So does this:
   the word is drawn big in a real face, every stroke is thinned to its centre
   line, and a tube is laid along it. Any name, any alphabet.
     Neon.word(text, font, px)  -> { w, h, pts }          (the centre line)
     Neon.draw(canvas, word, height, colour, lit)         (glass, dark or lit)
   ============================================================ */
(function () {
'use strict';
var NEAR = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]];
/* Zhang and Suen's thinning, only ever looking at the pixels that are left */
function thin(a, w) {
  var left = [], i, step = NEAR.map(function (n) { return n[0] + n[1] * w; }), changed = true; for (i = 0; i < a.length; i++) if (a[i]) left.push(i);
  while (changed) {
    changed = false;
    for (var pass = 0; pass < 2; pass++) {
      var gone = left.filter(function (p) {
        var n = 0, turns = 0, v = [], k; for (k = 0; k < 8; k++) { v[k] = a[p + step[k]]; n += v[k]; } if (n < 2 || n > 6) return false;
        for (k = 0; k < 8; k++) if (!v[k] && v[(k + 1) % 8]) turns++; if (turns !== 1) return false;
        return pass ? !(v[0] && v[2] && v[6]) && !(v[0] && v[4] && v[6]) : !(v[0] && v[2] && v[4]) && !(v[2] && v[4] && v[6]);
      });
      if (gone.length) { changed = true; gone.forEach(function (p) { a[p] = 0; }); left = left.filter(function (p) { return a[p]; }); }
    }
  }
  return left;
}
function word(text, font, px) {
  var c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); if (!g || !text) return null;
  g.font = font.replace('$', px + 'px'); var m = g.measureText(text), L = Math.ceil(m.actualBoundingBoxLeft || 0) + 8, up = Math.ceil(m.actualBoundingBoxAscent || px) + 8, w = L + Math.ceil(m.actualBoundingBoxRight || m.width) + 8, h = up + Math.ceil(m.actualBoundingBoxDescent || px * .3) + 8;
  c.width = w; c.height = h; g.font = font.replace('$', px + 'px'); g.fillText(text, L, up);
  var d = g.getImageData(0, 0, w, h).data, a = new Uint8Array(w * h), i, x, y; for (y = 2; y < h - 2; y++) for (x = 2; x < w - 2; x++) if (d[(y * w + x) * 4 + 3] > 110) a[y * w + x] = 1;
  var line = thin(a, w), at = new Int32Array(w * h).fill(-1), pts = line.map(function (p, n) { at[p] = n; return [p % w, p / w | 0]; });
  /* a hand never bends as squarely as a pixel does: each point moves to the middle of its neighbours along the tube */
  for (var round = 0; round < 5; round++) pts = pts.map(function (p, n) { var q = line[n], sx = p[0] * 2, sy = p[1] * 2, k = 2; NEAR.forEach(function (s) { var j = at[q + s[0] + s[1] * w]; if (j >= 0) { sx += pts[j][0]; sy += pts[j][1]; k++; } }); return k > 3 ? [sx / k, sy / k] : p; });
  var links = []; line.forEach(function (q, n) { [[1, 0], [0, 1], [1, 1], [-1, 1]].forEach(function (s) { var j = at[q + s[0] + s[1] * w]; if (j < 0) return; if (s[0] && s[1] && (at[q + s[0]] >= 0 || at[q + s[1] * w] >= 0)) return; links.push([n, j]); }); });
  /* the dot of an i thins to a single point: it stays, as a short bend of tube */
  var tied = {}; links.forEach(function (l) { tied[l[0]] = tied[l[1]] = 1; }); pts.slice().forEach(function (p, n) { if (tied[n]) return; pts.push([p[0] + px * .012, p[1] - px * .02]); links.push([n, pts.length - 1]); });
  return { w: w, h: h, base: up, px: px, pts: pts, links: links };
}
/* the canvas ends up `scale` × the size the word was read at, with `pad` px round it for the light */
function draw(c, W, scale, pad, colour, lit, thick) {
  var r = Math.min(2, window.devicePixelRatio || 1), w = W.w * scale + pad * 2, h = W.h * scale + pad * 2, g; c.width = Math.ceil(w * r); c.height = Math.ceil(h * r); c.style.width = w + 'px'; c.style.height = h + 'px'; g = c.getContext('2d'); if (!g) return;
  g.setTransform(r, 0, 0, r, 0, 0); g.lineCap = g.lineJoin = 'round'; var path = new Path2D(); W.links.forEach(function (l) { var a = W.pts[l[0]], b = W.pts[l[1]]; path.moveTo(a[0] * scale + pad, a[1] * scale + pad); path.lineTo(b[0] * scale + pad, b[1] * scale + pad); });
  function line(width, style, blur, glow, dx, dy) { g.save(); g.translate(dx || 0, dy || 0); g.lineWidth = width; g.strokeStyle = style; g.shadowBlur = (blur || 0) * r; g.shadowColor = glow || 'transparent'; g.stroke(path); g.restore(); }
  if (!lit) { line(thick * 1.5, 'rgba(0,0,0,.35)', 3, 'rgba(0,0,0,.5)', thick * .8, thick * 1.1); line(thick * 1.35, '#6d6673'); line(thick, '#a59ca6'); line(thick * .35, 'rgba(255,255,255,.75)', 0, '', -thick * .2, -thick * .22); return; }
  line(thick * 1.7, colour, pad * .9, colour); line(thick * 1.7, colour, pad * .4, colour); line(thick * 1.25, colour, thick * 2, colour); line(thick * .8, 'rgba(255,255,255,.55)', thick, '#fff'); line(thick * .42, '#fff');
}
window.Neon = { word: word, draw: draw };
})();
