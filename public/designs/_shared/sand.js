/* ============================================================
   SAND: words written in it with a finger
   ------------------------------------------------------------
   Each letter is thinned to the line a finger would follow (neon.js does
   that), and the line is pressed into the sand: a round furrow with the sand
   it pushed aside heaped along both edges, a little uneven. The sun is low
   and ahead, so the near wall catches it and the far wall is in shade. Only
   light and shadow are drawn, on nothing: it lies on whatever sand is below.
     Sand.write(canvas, word, scale, pad, finger)   word from Neon.word
     Sand.reveal(canvas, ms)                        written from left to right
     Sand.feet(canvas, size, down)                  a pair of bare feet, walking up the page (or down it)
   ============================================================ */
(function () {
'use strict';
function noise(x, y) { var n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return n - Math.floor(n); }
function soft(x, y) { var i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return (noise(i, j) * (1 - f) + noise(i + 1, j) * f) * (1 - g) + (noise(i, j + 1) * (1 - f) + noise(i + 1, j + 1) * f) * g; }
function write(c, W, scale, pad, finger) {
  var r = Math.min(2, window.devicePixelRatio || 1), w = Math.ceil((W.w * scale + pad * 2) * r), h = Math.ceil((W.h * scale + pad * 2) * r), R = finger * r, far = Math.ceil(R * 2.6), D = new Float32Array(w * h).fill(9), g = c.getContext('2d'); if (!g) return;
  c.width = w; c.height = h; c.style.width = w / r + 'px'; c.style.height = h / r + 'px'; var last = {};
  W.links.forEach(function (l) {
    var a = W.pts[l[0]], b = W.pts[l[1]], x = ((a[0] + b[0]) / 2 * scale + pad) * r, y = ((a[1] + b[1]) / 2 * scale + pad) * r, key = (x / (R * .16) | 0) + ',' + (y / (R * .16) | 0); if (last[key]) return; last[key] = 1;       /* near enough to a point that is already pressed */
    var x0 = Math.max(0, Math.floor(x - far)), x1 = Math.min(w - 1, Math.ceil(x + far)), y0 = Math.max(0, Math.floor(y - far)), y1 = Math.min(h - 1, Math.ceil(y + far));
    for (var j = y0; j <= y1; j++) for (var i = x0; i <= x1; i++) { var d = Math.sqrt((i - x) * (i - x) + (j - y) * (j - y)) / R; if (d < D[j * w + i]) D[j * w + i] = d; }
  });
  var H = new Float32Array(w * h), i, j, p;
  for (j = 0; j < h; j++) for (i = 0; i < w; i++) { p = j * w + i; if (D[p] > 2.55) continue; var u = i / R, v = j / R, d = D[p] + (soft(u * 1.7, v * 1.7) - .5) * .42 + (soft(u * 5, v * 5) - .5) * .16; H[p] = -Math.pow(Math.max(0, 1 - d * d), .62) + .30 * Math.exp(-Math.pow((d - 1.36) / .36, 2)) * (.55 + .9 * soft(u * 2.3 + 9, v * 2.3)) + (D[p] < 2 ? (noise(i, j) - .5) * .055 * (2 - D[p]) : 0); }
  shade(g, H, D, w, h, R);
}
/* H: how deep it is, in fingers; D: how far from the middle, where it fades out */
function shade(g, H, D, w, h, R) {
  var i, j, p, im = g.createImageData(w, h), o = im.data;
  for (j = 1; j < h - 1; j++) for (i = 1; i < w - 1; i++) {
    p = j * w + i; if (D[p] > 2.5) continue; var gx = (H[p + 1] - H[p - 1]) * R * .5, gy = (H[p + w] - H[p - w]) * R * .5, n = 1 / Math.sqrt(1 + gx * gx + gy * gy), lit = (gy * .80 + gx * .16 + .60) * n - .60, fade = Math.min(1, (2.5 - D[p]) * 1.6), deep = Math.max(0, -H[p]) * .26, q = p * 4, a;
    /* the far wall keeps the sun off the bottom of the furrow */
    var up = Math.max(0, p - Math.round(R * .75) * w); if (H[p] < -.2) deep += Math.max(0, H[up] - H[p]) * .24;
    lit -= deep; if (lit < 0) { a = Math.min(.80, -lit * .98) * fade; o[q] = 44; o[q + 1] = 20; o[q + 2] = 9; } else { a = Math.min(.62, lit * .78) * fade; o[q] = 255; o[q + 1] = 219; o[q + 2] = 182; } o[q + 3] = a * 255;
  }
  g.putImageData(im, 0, 0);
}
/* heel, outer edge, ball and five toes, twice */
var SOLE = [[.50, .86, .155, .125], [.53, .72, .135, .14], [.54, .58, .15, .14], [.50, .42, .215, .125], [.42, .385, .17, .10]], TOES = [[.27, .215, .088, .098], [.43, .165, .058, .066], [.55, .185, .052, .060], [.655, .225, .047, .054], [.745, .285, .043, .048]];
function feet(c, size, down) {
  var r = Math.min(2, window.devicePixelRatio || 1), w = Math.round(size * .92 * r), h = Math.round(size * r), g = c.getContext('2d'); if (!g) return; c.width = w; c.height = h; var D = new Float32Array(w * h), H = new Float32Array(w * h), F = h * .72;
  for (var j = 0; j < h; j++) for (var i = 0; i < w; i++) {
    var best = 9, p = j * w + i;
    for (var k = 0; k < 2; k++) { var x = (i - w * (k ? .74 : .26)) / F, y = (j - h * (k ? .02 : .24)) / F, a = k ? .10 : -.10, x2 = (x * Math.cos(a) + (y - .5) * Math.sin(a)) * (k ? 1 : -1) + .5, y2 = (y - .5) * Math.cos(a) - x * Math.sin(a) + .5, sum = 0; SOLE.forEach(function (e) { var q = Math.pow((x2 - e[0]) / e[2], 2) + Math.pow((y2 - e[1]) / e[3], 2); sum += Math.exp(-q * 1.5); }); var d = sum > 1e-4 ? Math.sqrt(Math.max(0, -Math.log(Math.min(1, sum)) / 1.5)) : 9; TOES.forEach(function (e) { d = Math.min(d, Math.sqrt(Math.pow((x2 - e[0]) / e[2], 2) + Math.pow((y2 - e[1]) / e[3], 2))); }); best = Math.min(best, d); }
    var u = i / w * 26, v = j / w * 26, n = best + (soft(u, v) - .5) * .22; D[p] = Math.max(0, best * 1.55); if (best > 2) { D[p] = 9; continue; } H[p] = -.85 * Math.pow(Math.max(0, 1 - Math.pow(n, 4)), .6) + .20 * Math.exp(-Math.pow((n - 1.16) / .16, 2)) * (.4 + soft(u * .7 + 5, v * .7)) + (noise(i, j) - .5) * .05 + (soft(u * 2, v * 2) - .5) * .10 * (best < 1 ? 1 : 0);
  }
  if (down) { H.reverse(); D.reverse(); }                                              /* walking down the page: turned before the sun falls on it */
  shade(g, H, D, w, h, h * .035);
}
function reveal(c, ms) { c.style.transition = 'none'; c.style.webkitMask = c.style.mask = 'linear-gradient(97deg,#000 45%,transparent 55%) 100% 0/230% 100% no-repeat'; void c.offsetWidth; c.style.transition = '-webkit-mask-position ' + ms + 'ms linear,mask-position ' + ms + 'ms linear'; c.style.webkitMaskPosition = c.style.maskPosition = '0 0'; }
window.Sand = { write: write, reveal: reveal, feet: feet };
})();
