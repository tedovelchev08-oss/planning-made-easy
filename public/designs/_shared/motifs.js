/* ============================================================
   MOTIFS: small pictures made of shapes, for carve.js
   ------------------------------------------------------------
   Each is a list of { d, tone, run }: an outline (absolute M, L, C, Q, Z
   only, so its size can be read from the numbers), the name of its colour,
   and the way the thread lies in it (radians). The Red Thread sews them,
   the Inscription carves them.
   ============================================================ */
(function () {
  'use strict';
  var f = function (n) { return n.toFixed(1); };
  function at(x, y, a, along, side) { return f(x + Math.cos(a) * along - Math.sin(a) * side) + ' ' + f(y + Math.sin(a) * along + Math.cos(a) * side); }

  /* two halves, sewn at opposite slants, so a vein shows down the middle */
  function leaf(x, y, a, len, w, tone) {
    return [1, -1].map(function (s) {
      return { d: 'M' + at(x, y, a, 0, 0) + ' C' + at(x, y, a, len * .22, s * w * .62) + ' ' + at(x, y, a, len * .66, s * w * .60) + ' ' + at(x, y, a, len, 0) + ' Q' + at(x, y, a, len * .5, s * w * .05) + ' ' + at(x, y, a, 0, 0) + 'Z', tone: tone || 'leaf', run: a + s * .75 };
    });
  }
  function petal(x, y, a, len, w, tone) {
    return { d: 'M' + at(x, y, a, 0, w * .10) + ' C' + at(x, y, a, len * .35, w * .62) + ' ' + at(x, y, a, len * .95, w * .66) + ' ' + at(x, y, a, len, w * .10) + ' Q' + at(x, y, a, len * .92, 0) + ' ' + at(x, y, a, len, -w * .10) + ' C' + at(x, y, a, len * .95, -w * .66) + ' ' + at(x, y, a, len * .35, -w * .62) + ' ' + at(x, y, a, 0, -w * .10) + 'Z', tone: tone || 'bloom', run: a };
  }
  function dot(x, y, r, tone, run) { var k = r * .55; return { d: 'M' + f(x - r) + ' ' + f(y) + ' C' + f(x - r) + ' ' + f(y - k) + ' ' + f(x - k) + ' ' + f(y - r) + ' ' + f(x) + ' ' + f(y - r) + ' C' + f(x + k) + ' ' + f(y - r) + ' ' + f(x + r) + ' ' + f(y - k) + ' ' + f(x + r) + ' ' + f(y) + ' C' + f(x + r) + ' ' + f(y + k) + ' ' + f(x + k) + ' ' + f(y + r) + ' ' + f(x) + ' ' + f(y + r) + ' C' + f(x - k) + ' ' + f(y + r) + ' ' + f(x - r) + ' ' + f(y + k) + ' ' + f(x - r) + ' ' + f(y) + 'Z', tone: tone, run: run || .6 }; }
  /* a stalk along a curve, thinner at its end */
  function stem(p, w, tone) {
    var up = [], down = [], n = 14, i;
    for (i = 0; i <= n; i++) {
      var t = i / n, u = 1 - t, x = u * u * u * p[0] + 3 * u * u * t * p[2] + 3 * u * t * t * p[4] + t * t * t * p[6], y = u * u * u * p[1] + 3 * u * u * t * p[3] + 3 * u * t * t * p[5] + t * t * t * p[7];
      var dx = 3 * u * u * (p[2] - p[0]) + 6 * u * t * (p[4] - p[2]) + 3 * t * t * (p[6] - p[4]), dy = 3 * u * u * (p[3] - p[1]) + 6 * u * t * (p[5] - p[3]) + 3 * t * t * (p[7] - p[5]), l = Math.hypot(dx, dy) || 1, h = w * (1 - .45 * t) / 2;
      up.push(f(x - dy / l * h) + ' ' + f(y + dx / l * h)); down.unshift(f(x + dy / l * h) + ' ' + f(y - dx / l * h));
    }
    return { d: 'M' + up.concat(down).join(' L') + 'Z', tone: tone || 'stem', run: Math.atan2(p[7] - p[1], p[6] - p[0]) + .9 };
  }
  function bloom(x, y, r, n, turn, tone, heart) {
    var out = [], i; for (i = 0; i < n; i++) out.push(petal(x, y, turn + i * 2 * Math.PI / n, r, r * .92, i % 2 ? tone : tone + '2'));
    return out.concat(dot(x, y, r * .24, heart || 'gold'));
  }
  function bud(x, y, a, s, tone) { return [petal(x, y, a, s, s * .72, tone)].concat(leaf(x, y, a + .5, s * .62, s * .3), leaf(x, y, a - .5, s * .62, s * .3)); }
  /* the same picture facing the other way, about the line x = m */
  function flip(shapes, m) {
    return shapes.map(function (s) { var i = 0; return { d: s.d.replace(/-?\d+(\.\d+)?/g, function (n) { return i++ % 2 ? n : f(2 * m - n); }), tone: s.tone, run: Math.PI - s.run }; });
  }
  function place(shapes, x, y, k) {
    return shapes.map(function (s) { var i = 0; return { d: s.d.replace(/-?\d+(\.\d+)?/g, function (n) { return f(i++ % 2 ? y + n * k : x + n * k); }), tone: s.tone, run: s.run }; });
  }

  function dove() { // facing right, about 100 x 60
    return [
      { d: 'M34 40 L2 34 L6 40 L-2 44 L7 47 L4 53 L36 50Z', tone: 'wing', run: .1 },
      { d: 'M22 45 C34 32 50 26 64 22 C68 8 88 8 90 20 L99 24 L89 27 C87 46 72 58 54 57 C40 57 30 53 22 45Z', tone: 'dove', run: .5 },
      { d: 'M60 30 C52 12 36 0 14 -6 C22 4 26 10 34 18 C38 28 48 38 60 30Z', tone: 'wing', run: -2.5 },
      { d: 'M64 33 C54 20 40 12 22 9 C28 18 34 24 42 30 C48 40 58 43 64 33Z', tone: 'wing2', run: -2.7 },
      { d: 'M67 37 C58 29 46 24 32 24 C38 32 44 36 50 40 C56 45 65 45 67 37Z', tone: 'wing', run: -2.9 },
      dot(81, 18, 1.7, 'eye')
    ];
  }

  var make = {
    /* 200 x 120 */
    sprig: function () {
      var o = [stem([100, 118, 96, 88, 104, 66, 100, 42], 3.4), stem([100, 96, 82, 90, 62, 84, 44, 60], 2.8), stem([100, 96, 118, 90, 138, 84, 156, 60], 2.8)];
      [[92, 92, -2.75], [74, 85, -1.9], [66, 80, 2.7], [55, 70, -1.55], [50, 66, 3.1]].forEach(function (l) { o = o.concat(leaf(l[0], l[1], l[2], 25, 13), leaf(200 - l[0], l[1], Math.PI - l[2], 25, 13)); });
      return o.concat(bud(43, 60, -2.1, 19, 'rose'), bud(157, 60, -1.04, 19, 'rose'), leaf(100, 76, -2.6, 24, 12), leaf(100, 76, -.54, 24, 12), bloom(100, 36, 28, 7, -1.57, 'bloom'));
    },
    birds: function () {
      var one = place(dove(), 0, 38, .86), o = one.concat(flip(one, 100));
      return [stem([87, 60, 93, 52, 107, 52, 113, 60], 2.4, 'bloom')].concat(o, leaf(100, 54, -1.57, 20, 11), leaf(98, 55, -2.5, 17, 9), leaf(102, 55, -.64, 17, 9));
    },
    heart: function () {
      var side = [stem([62, 74, 44, 84, 26, 78, 12, 58], 2.6)].concat(leaf(48, 79, 2.2, 21, 11), leaf(44, 79, -2.3, 21, 11), leaf(28, 74, 2.5, 20, 10), leaf(27, 73, -1.9, 20, 10), bud(12, 58, -2.0, 17, 'rose'));
      return place(side.concat(flip(side, 100), [{ d: 'M100 108 C78 88 58 72 60 48 C62 28 90 26 100 46Z', tone: 'bloom', run: .75 }, { d: 'M100 108 C122 88 142 72 140 48 C138 28 110 26 100 46Z', tone: 'bloom2', run: 2.39 }]), 6, 4, .94);
    },
    /* two rings, one through the other: the first goes over again where they cross lower down */
    rings: function () {
      var ring = function (x) { return { d: dot(x, 62, 34, 'gold').d + ' ' + dot(x, 62, 26, 'gold').d, tone: 'gold', run: .6 }; }, a = ring(80), over = ring(80), b = ring(120), side = [];
      over.clip = [92, 76, 112, 100];
      [[44, 78, 2.5], [40, 78, -2.6], [28, 68, 2.8], [25, 66, -2.2]].forEach(function (l) { side = side.concat(leaf(l[0], l[1], l[2], 20, 10)); });
      side = [stem([54, 80, 40, 82, 26, 74, 14, 54], 2.6)].concat(side, bud(14, 54, -1.9, 16, 'rose'));
      return side.concat(flip(side, 100), [a, b, over]);
    },
    garland: function () {
      var side = [stem([98, 40, 74, 58, 40, 62, 8, 38], 2.6)];
      [[84, 48, 2.2], [80, 50, -2.4], [62, 56, 2.4], [56, 56, -2.2], [38, 54, 2.7], [32, 52, -1.9], [18, 45, 3.0]].forEach(function (l) { side = side.concat(leaf(l[0], l[1], l[2], 21, 11)); });
      side = side.concat(bud(8, 38, -2.4, 16, 'rose'));
      return place(side.concat(flip(side, 100), bloom(100, 42, 20, 6, -1.57, 'bloom')), 12, 6, .88);
    },
    olive: function () {
      var o = [stem([12, 88, 60, 92, 120, 74, 186, 34], 4)];
      [[36, 90, -1.0], [48, 89, .75], [66, 87, -1.1], [80, 83, .7], [98, 78, -1.15], [112, 73, .6], [130, 65, -1.2], [142, 59, .5], [158, 50, -1.15], [168, 45, .35], [184, 35, -.55]].forEach(function (l) { o = o.concat(leaf(l[0], l[1], l[2], 34, 14)); });
      return place(o.concat(dot(60, 98, 6.5, 'fruit'), dot(94, 89, 7, 'fruit'), dot(124, 78, 6.5, 'fruit'), dot(116, 60, 6, 'fruit'), dot(152, 63, 6, 'fruit')), 4, 8, .88);
    },
    /* a crown of leaves with room for two letters: 200 x 200 */
    crown: function () {
      var o = [], i, a, r = 78;
      for (i = 0; i < 13; i++) { a = 1.57 + .20 + i * .205; [1, -1].forEach(function (s) { var q = s > 0 ? a : Math.PI - a, x = 100 + r * Math.cos(q), y = 100 + r * Math.sin(q), along = q + s * 1.57; o = o.concat(leaf(x, y, along + s * .5, 25, 12), leaf(x, y, along - s * .5, 25, 12)); }); }
      return o.concat(bloom(100, 178, 17, 6, -1.57, 'bloom'), bud(74, 174, 2.9, 14, 'rose'), bud(126, 174, .24, 14, 'rose'));
    }
  };
  var tall = { crown: 200 }, kept = {};
  window.Motifs = { get: function (name) { return make[name] && (kept[name] = kept[name] || { w: 200, h: tall[name] || 120, shapes: make[name]() }); } };
})();
