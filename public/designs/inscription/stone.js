/* ============================================================
   THE INSCRIPTION: how it opens
   ------------------------------------------------------------
   A blank slab in the shade. The sun comes round, the shadow of a laurel
   falls across the stone, and the couple's names are cut into it, line by
   line, chips flying (carve.js). Afterwards the sun keeps moving a little,
   and the cuts and the leaves move with it.

   body.lit is the finished state, and what the rest of the page waits for.
   ============================================================ */
(function () {
  'use strict';

  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var params = new URLSearchParams(location.search);
  var quiet = params.get('quiet') === '1'; // the planner's own view: no opening
  var root = document.documentElement, body = document.body;
  var lines = [], begun = false, done = false;
  var LINES = '.inscription h1 > span, .inscription .below, .tablet .mark';

  /* Cinzel is capitals only and widely spaced, so a long name runs out of room fast: step it down until it fits. */
  function fitNames() {
    var h1 = document.querySelector('.inscription h1');
    if (!h1) return;
    h1.style.fontSize = '';
    var avail = h1.clientWidth;
    if (!avail) return;
    for (var i = 0; i < 26 && h1.scrollWidth > avail; i++) h1.style.fontSize = (parseFloat(getComputedStyle(h1).fontSize) * 0.95).toFixed(2) + 'px';
  }

  function prepare() {
    lines.forEach(function (l) { l.remove(); });
    fitNames();
    lines = window.Carve ? [].slice.call(document.querySelectorAll(LINES)).map(function (el) { return window.Carve(el); }).filter(Boolean) : [];
  }
  /* the couple's own names get gold leaf, over the red */
  function named(l) { return !!l.el.closest('h1') && !l.el.classList.contains('amp'); }
  function whole() { lines.forEach(function (l) { l.whole(); if (named(l) && (done || quiet || reduce) && !leafing) l.gild(0); }); }
  var leafing = false;

  /* the chips: light and dark specks that jump off the chisel and fall */
  function chips() {
    var c = document.createElement('canvas'), k = Math.min(2, window.devicePixelRatio || 1), W = innerWidth, H = innerHeight, x = c.getContext('2d'), bits = [], open = true;
    c.width = W * k; c.height = H * k; c.className = 'chips'; c.setAttribute('aria-hidden', 'true'); body.appendChild(c); x.scale(k, k);
    var last = performance.now();
    (function step(now) {
      var dt = Math.min(0.04, Math.max(0, (now - last) / 1000)); last = now; x.clearRect(0, 0, W, H);
      bits = bits.filter(function (b) {
        b.vy += 900 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.va * dt; b.life -= dt;
        if (b.life <= 0 || b.y > H + 10) return false;
        var o = Math.min(1, b.life * 2.4);
        x.save(); x.translate(b.x, b.y); x.rotate(b.a);
        x.fillStyle = 'rgba(70,56,44,' + 0.34 * o + ')'; x.fillRect(-b.r / 2 + 1.5, -b.r / 3 + 2.5, b.r, b.r * 0.66);
        x.fillStyle = b.red ? 'rgba(168,48,30,' + o + ')' : 'rgba(' + b.tone + ',' + o + ')';
        x.beginPath(); x.moveTo(-b.r / 2, -b.r / 3); x.lineTo(b.r / 2, -b.r / 4); x.lineTo(b.r / 3, b.r / 3); x.lineTo(-b.r / 3, b.r / 4); x.fill(); x.restore();
        return true;
      });
      if (open || bits.length) requestAnimationFrame(step); else if (c.parentNode) c.parentNode.removeChild(c);
    })(last);
    return {
      fly: function (px, py) {
        if (bits.length > 420) return;
        var g = 206 + Math.random() * 46 | 0;
        bits.push({ x: px, y: py, vx: -60 + Math.random() * 190, vy: -210 + Math.random() * 190, a: Math.random() * 6, va: -9 + Math.random() * 18, r: 1.2 + Math.pow(Math.random(), 3) * 5, life: 0.5 + Math.random() * 0.9, tone: g + ',' + (g - 3) + ',' + (g - 12), red: Math.random() < 0.12 });
      },
      end: function () { open = false; }
    };
  }

  function lit() { if (done) return; done = begun = true; body.classList.add('sun', 'lit'); whole(); drift(); }

  function begin() {
    if (begun) return;
    begun = true;
    body.classList.add('sun');
    if (!lines.length || reduce) { lit(); return; }
    var hero = lines.filter(function (l) { return !l.el.closest('.tablet'); }), dust = chips(), at = 650;
    lines.forEach(function (l) { if (hero.indexOf(l) < 0) l.whole(); });
    hero.forEach(function (l, i) {
      var small = l.el.classList.contains('amp'), ms = small ? 420 : l.el.closest('h1') ? 1150 : 900;
      setTimeout(function () { if (!done) l.cut(ms, dust.fly); }, at);
      at += ms * (i === hero.length - 1 ? 1 : 0.72);
    });
    setTimeout(function () {
      if (done) return;
      dust.end(); leafing = true; lit();
      var i = 0; lines.forEach(function (l) { if (named(l)) setTimeout(function () { l.gild(1500); }, 250 + 700 * i++); });
      setTimeout(function () { leafing = false; }, 3400);
    }, at + 120);
  }

  /* the sun goes on moving, slowly, while the names are on the screen */
  function drift() {
    if (reduce || !lines.length || !('IntersectionObserver' in window)) return;
    var seen = new Set(), last = 0, t0 = performance.now(), io;
    io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); }); });
    lines.forEach(function (l) { io.observe(l.el); });
    (function step(now) {
      requestAnimationFrame(step);
      if (document.hidden || !seen.size || now - last < 48) return;
      last = now;
      var a = window.Carve.sun + 0.42 * Math.sin((now - t0) / 4200);
      lines.forEach(function (l) { if (seen.has(l.el)) l.light(a); });
    })(t0);
  }

  function ready() {
    var fonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    fonts.catch(function () {}).then(function () {
      prepare();
      body.classList.add('set');
      if (quiet || reduce) { lit(); return; }
      document.addEventListener('pointerdown', begin, { once: true });
      document.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') begin(); }, { once: true });
      setTimeout(begin, 1100); // it comes by itself: nobody is left looking at a blank stone
    });
  }

  // never while the couple's details are still on their way (the page is hidden until then)
  if (!root.classList.contains('luma-loading')) ready();
  else {
    var mo = new MutationObserver(function () { if (!root.classList.contains('luma-loading')) { mo.disconnect(); ready(); } });
    mo.observe(root, { attributes: true, attributeFilter: ['class'] });
  }
  setTimeout(function () { if (!done && !root.classList.contains('luma-loading')) lit(); }, 14000);

  // the letters are drawn for one size of screen: draw them again for another
  var wide = innerWidth, wait;
  addEventListener('resize', function () {
    if (innerWidth === wide) return; // a phone's address bar only changes the height
    wide = innerWidth; clearTimeout(wait);
    wait = setTimeout(function () { if (!done) lit(); prepare(); whole(); }, 220);
  });

  // past the names the leaves step back, so the words read easily
  function reading() { body.classList.toggle('reading', scrollY > innerHeight * 0.55); }
  addEventListener('scroll', reading, { passive: true }); reading();

  var hint = document.getElementById('hint');
  if (hint) { hint.setAttribute('role', 'button'); hint.tabIndex = 0; }
  window.__stone = { chips: chips, lit: lit, lines: function () { return lines; } };
})();
