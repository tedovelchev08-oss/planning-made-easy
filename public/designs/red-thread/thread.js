/* ============================================================
   THREAD: a real cord along the page's own path
   ------------------------------------------------------------
   design.js measures the page and says where the two threads run
   (railAnchors). This lays a silk cord rendered in Blender along that
   path, passes it through the gold ring, weaves it over and under at every
   crossing, and lets two needles pull it down the page as the guest reads.
   Until the pictures are here, design.js draws its plain line instead.

   The drawing is cut into pieces a screen tall, painted when they come near
   and let go when they are far: one canvas for a whole page is more than a
   phone allows.
   ============================================================ */
(function () {
  'use strict';
  var PIECE = 900, STEP = 2.4, pics = {}, ready = false, waiting = [], now = null;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  Promise.all(['cord', 'ring', 'needle'].map(function (n) {
    return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { pics[n] = i; ok(); }; i.onerror = no; i.src = 'assets/' + n + '.webp'; });
  })).then(function () { ready = true; waiting.splice(0).forEach(function (f) { f(); }); }, function () {});

  /* the same curve as design.js draws, as points a couple of pixels apart */
  function points(pts) {
    var raw = [], i, k, n, marks = [0];
    for (i = 0; i < pts.length - 1; i++) {
      var a = pts[i - 1] || pts[i], b = pts[i], c = pts[i + 1], d = pts[i + 2] || pts[i + 1];
      var x1 = b[0] + (c[0] - a[0]) / 6, y1 = b[1] + (c[1] - a[1]) / 6, x2 = c[0] - (d[0] - b[0]) / 6, y2 = c[1] - (d[1] - b[1]) / 6;
      n = Math.max(12, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / 5));
      for (k = 0; k < n; k++) { var t = k / n, u = 1 - t; raw.push([u * u * u * b[0] + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * c[0], u * u * u * b[1] + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * c[1]]); }
      marks.push(raw.length);
    }
    raw.push(pts[pts.length - 1]);
    var out = [], left = 0, stop = 1; out.at = [0]; // out.at: where each of the given points ended up
    for (i = 1; i < raw.length; i++) {
      var p = raw[i - 1], q = raw[i], len = Math.hypot(q[0] - p[0], q[1] - p[1]), at = left, ang = Math.atan2(q[1] - p[1], q[0] - p[0]);
      while (at < len) { out.push({ x: p[0] + (q[0] - p[0]) * at / len, y: p[1] + (q[1] - p[1]) * at / len, a: ang }); at += STEP; }
      left = at - len;
      if (i === marks[stop]) { out.at.push(out.length - 1); stop++; }
    }
    // the turns between two samples, smoothed: a cord never bends at a corner
    for (k = 0; k < 2; k++) for (i = 1; i < out.length - 1; i++) out[i].a = (out[i - 1].a + 2 * out[i].a + out[i + 1].a) / 4;
    return out;
  }

  /* the cord at the size it is drawn at, one repeat and a bit */
  var cords = {};
  function strip(thick, k) {
    var key = thick + '@' + k; if (cords[key]) return cords[key];
    var h = Math.round(thick * 1.28 * k), w = Math.round(1024 * h / 128), from = pics.cord, fw = 1024, fh = 128;
    while (fh > h * 2) { var half = document.createElement('canvas'); half.width = fw / 2; half.height = fh / 2; half.getContext('2d').drawImage(from, 0, 0, fw / 2, fh / 2); from = half; fw /= 2; fh /= 2; }
    var c = document.createElement('canvas'), x = c.getContext('2d'); c.width = w + 40; c.height = h; x.imageSmoothingQuality = 'high'; x.drawImage(from, 0, 0, w, h); x.drawImage(from, w, 0, w, h);
    return (cords[key] = { c: c, w: w, h: h });
  }

  function shade(x, line, i0, i1, thick, k, oy, strong, from, to) {
    x.setTransform(k, 0, 0, k, 0, -oy * k); x.lineCap = 'butt'; x.lineJoin = 'round'; x.strokeStyle = '#4a2c1c';
    [[2.3, .05], [1.75, .07], [1.25, .10], [.8, .12]].forEach(function (s) {
      x.globalAlpha = s[1] * strong; x.lineWidth = thick * s[0]; x.beginPath();
      for (var i = Math.max(0, i0), on = false; i < i1; i += 2) { var p = line[i]; if (!p || p.y < from || p.y > to) { on = false; continue; } if (on) x.lineTo(p.x + thick * .34, p.y + thick * .42); else x.moveTo(p.x + thick * .34, p.y + thick * .42); on = true; }
      x.stroke();
    });
    x.globalAlpha = 1;
  }
  function lay(x, line, i0, i1, thick, k, oy, from, to) {
    var s = strip(thick, k), per = STEP * k;
    for (var i = Math.max(0, i0); i < Math.min(line.length, i1); i++) {
      var p = line[i]; if (p.y < from || p.y > to) continue;
      var c = Math.cos(p.a), n = Math.sin(p.a), sx = (i * per) % s.w;
      x.setTransform(c, n, -n, c, p.x * k, (p.y - oy) * k);
      x.drawImage(s.c, sx, 0, per + 1.4, s.h, -0.7, -s.h / 2, per + 1.4, s.h);
    }
  }

  function paint(r, piece) {
    var k = Math.min(3, Math.max(1.5, devicePixelRatio || 1)), y0 = piece.y, h = piece.h, c = piece.c, x, T = r.thick, w = Math.round(r.g.W * k), from = y0 - 40, to = y0 + h + 40;
    if (c.width !== w) { c.width = w; c.height = Math.round(h * k); }
    x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, c.width, c.height);
    var g = r.g, R = g.narrow ? 31 : 40, A = r.A, B = r.B, ia = r.ia, ib = r.ib, ring = g.ringY + R + 40 > y0 && g.ringY - R - 40 < y0 + h;
    if (ring) { x.setTransform(k, 0, 0, k, 0, -y0 * k); x.strokeStyle = '#4a2c1c'; [[9, .07], [6, .10], [3.5, .14]].forEach(function (s) { x.globalAlpha = s[1]; x.lineWidth = s[0]; x.beginPath(); x.arc(g.ringX + 2.5, g.ringY + 5, R * .9, 0, 7); x.stroke(); }); x.globalAlpha = 1; }
    shade(x, B, 0, ib, T, k, y0, 1, from, to); shade(x, A, 0, ia, T, k, y0, 1, from, to);
    lay(x, B, 0, ib, T, k, y0, from, to); lay(x, A, 0, ia, T, k, y0, from, to);
    r.over.forEach(function (i) { lay(x, B, i - 24, Math.min(ib, i + 24), T, k, y0, from, to); }); // every other crossing, the second cord goes over
    if (ring) {
      x.setTransform(k, 0, 0, k, 0, -y0 * k); x.drawImage(pics.ring, g.ringX - R * 1.09, g.ringY - R * 1.09, R * 2.18, R * 2.18);
      // in from behind, out over the front
      [B, A].forEach(function (l) { var i = l.at[HEAD], j = i + Math.ceil((R + 20) / STEP); shade(x, l, i + 8, j - 4, T * .8, k, y0, .9, from, to); lay(x, l, i, j, T, k, y0, from, to); });
    }
    piece.on = true;
  }

  /* How far down the page has to be read before each bit of cord is out. Straight down the side it keeps pace with the
     reader; where it swings across, it takes its time. At every crossing it is back in step. */
  function pace(line, g) {
    var key = new Float64Array(line.length), ends = [0, line.at[HEAD]], ys = [-70, g.ringY];
    g.cross.forEach(function (y, i) { ends.push(line.at[HEAD + 1 + (i + 1) * 3]); ys.push(y); }); ends.push(line.length - 1); ys.push(Math.min(g.H + 60, ys[ys.length - 1] + 130));
    for (var s = 1; s < ends.length; s++) {
      var a = ends[s - 1], b = ends[s], i, sum = 0; key[a] = 0;
      for (i = a + 1; i <= b; i++) { sum += Math.max(.30 * STEP, line[i].y - line[i - 1].y); key[i] = sum; }
      for (i = a; i <= b; i++) key[i] = ys[s - 1] + (ys[s] - ys[s - 1]) * key[i] / (sum || 1);
    }
    return key;
  }
  function upTo(key, y) { var lo = 0, hi = key.length - 1; while (lo < hi) { var m = (lo + hi) >> 1; if (key[m] < y) lo = m + 1; else hi = m; } return lo; }
  var HEAD = 3; // the ring is the fourth point of either line

  function rail(host, g) {
    if (now) now.stop();
    host.textContent = ''; host.style.cssText = 'width:' + g.W + 'px;height:' + g.H + 'px';
    var r = { g: g, thick: g.narrow ? 7.5 : 10, A: points(g.headA.concat(g.tailA.slice(1))), B: points(g.headB.concat(g.tailB.slice(1))), ia: 0, ib: 0 };
    r.over = g.cross.map(function (y, i) { return i % 2 ? -99 : r.B.at[HEAD + 1 + (i + 1) * 3]; }).filter(function (i) { return i > 0; });
    var ka = pace(r.A, g), kb = pace(r.B, g);
    var cloth = document.createElement('div'); cloth.className = 'cords'; host.appendChild(cloth);
    var pieces = [], io, live = true, y = 0, goal = 0, moving = false;
    for (var top = 0; top < g.H; top += PIECE) { var c = document.createElement('canvas'), h = Math.min(PIECE, g.H - top); c.style.cssText = 'position:absolute;left:0;top:' + top + 'px;width:' + g.W + 'px;height:' + h + 'px'; cloth.appendChild(c); pieces.push({ c: c, y: top, h: h, on: false }); }
    var needles = [r.A, r.B].map(function (l, i) { var n = document.createElement('img'); n.src = pics.needle.src; n.alt = ''; n.className = 'needle' + (i ? ' two' : ''); host.appendChild(n); return { el: n, line: l }; });
    function look(es) { es.forEach(function (e) { var p = pieces.filter(function (q) { return q.c === e.target; })[0]; if (e.isIntersecting && !p.on) paint(r, p); else if (!e.isIntersecting && p.on) { p.c.width = p.c.height = 0; p.on = false; } }); }
    if ('IntersectionObserver' in window) { io = new IntersectionObserver(look, { rootMargin: '90% 0px 90% 0px' }); pieces.forEach(function (p) { io.observe(p.c); }); } else pieces.forEach(function (p) { paint(r, p); });

    function aim() {
      var top = host.getBoundingClientRect().top, vh = innerHeight, room = Math.max(1, g.H - vh), read = Math.min(1, Math.max(0, -top / room));
      goal = reduce ? g.H + 60 : Math.max(g.ringY + (g.narrow ? 150 : 190), -top + vh * (.70 + .42 * read * read * read * read));
    }
    function put() {
      var a = upTo(ka, y), b = upTo(kb, y), lo = 1e9, hi = -1e9;
      [[r.A, r.ia, a], [r.B, r.ib, b]].forEach(function (m) { for (var i = Math.min(m[1], m[2]); i <= Math.max(m[1], m[2]); i += 4) { var q = m[0][Math.min(i, m[0].length - 1)].y; if (q < lo) lo = q; if (q > hi) hi = q; } });
      r.ia = a; r.ib = b;
      pieces.forEach(function (p) { if (p.on && p.y < hi + 60 && p.y + p.h > lo - 60) paint(r, p); });
      needles.forEach(function (n, i) {
        var p = n.line[i ? b : a], show = !reduce && (i ? b : a) < n.line.length - 2;
        n.el.style.opacity = show ? 1 : 0;
        n.el.style.transform = 'translate(' + p.x.toFixed(1) + 'px,' + (p.y - 5).toFixed(1) + 'px) rotate(' + (p.a - Math.PI / 2).toFixed(3) + 'rad)';
      });
    }
    function step() { if (!live) return; var d = goal - y; y += Math.abs(d) < .4 ? d : d * .16; put(); if (y !== goal) requestAnimationFrame(step); else moving = false; }
    function go() { aim(); if (!moving) { moving = true; requestAnimationFrame(step); } }
    addEventListener('scroll', go, { passive: true }); aim(); y = goal; put();
    pieces.forEach(function (p) { if (p.y < innerHeight - host.getBoundingClientRect().top) paint(r, p); });
    now = { stop: function () { live = false; if (io) io.disconnect(); removeEventListener('scroll', go); pieces.forEach(function (p) { p.c.width = p.c.height = 0; }); } };
  }

  /* two cords on their own (the figure for a guest who can't come: they meet, and go on) */
  function figure(canvas, lines, W, H, thick) {
    var k = Math.min(3, Math.max(2, devicePixelRatio || 1)), x; canvas.width = W * k; canvas.height = H * k; canvas.style.width = W + 'px'; canvas.style.height = H + 'px'; x = canvas.getContext('2d');
    lines.map(points).forEach(function (l) { shade(x, l, 0, l.length, thick, k, 0, 1, -99, H + 99); lay(x, l, 0, l.length, thick, k, 0, -99, H + 99); });
  }

  window.Thread = { ready: function () { return ready; }, when: function (f) { if (ready) f(); else waiting.push(f); }, rail: rail, figure: figure, needle: function () { return pics.needle; } };
})();
