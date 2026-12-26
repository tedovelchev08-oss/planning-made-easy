/*
 * The gold in Liquid Gold: letters, figures and two pools of molten gold, modelled and lit in
 * Blender (art/blender/invitations/cast_gold.py) and played here as frames.
 *
 *   LGCast.mark(host, 'A', 'B')   the couple's initials; false when a name doesn't start with a
 *                                 letter that has been cast (the page then stays with the names)
 *   LGCast.pour(host)             the gold wells up: first, &, second. Resolves when it lies still
 *   LGCast.rest(host)             straight to the finished letters
 *   LGCast.figures('12')          a number as gold figures (html)
 *   LGCast.flood(host)            gold runs down the screen, covers it and tears open: resolves as it
 *                                 opens, then its pools stay at the edges, slowly moving
 *   LGCast.pools(host)            straight to the pools
 *   LGCast.merge(canvas)          two pools flow into one, once, when it comes into view
 *
 * A letter has 20 frames: 0-8 it rises out of the dark, 9-19 the light travels over it.
 */
(function () {
  'use strict';
  var DIR = 'assets/cast/', COLS = 5, W = 440, H = 500, RISE = 8, LAST = 19;
  var STILL = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var SAME = { 'Ø': 'O', 'Ł': 'L', 'Đ': 'D', 'Æ': 'A', 'Œ': 'O', 'Þ': 'T', 'ß': 'S', 'ẞ': 'S' };
  var sheets = {}, marks = [];

  function sheet(name) {
    if (sheets[name]) return sheets[name];
    var img = new Image();
    var s = sheets[name] = { img: img, ok: false };
    s.ready = new Promise(function (done) {
      img.onload = function () { s.ok = true; done(true); };
      img.onerror = function () { done(false); };
    });
    img.src = DIR + name + '.webp';
    return s;
  }

  function letter(name) {
    var c = String(name || '').trim().charAt(0).toUpperCase();
    c = (SAME[c] || c).normalize('NFD').charAt(0);
    return /^[A-Z]$/.test(c) ? c : '';
  }

  /* between two frames both are drawn, the second as see-through as we are far from it */
  function draw(ctx, s, f, cols, w, h) {
    if (!s.ok) return;
    var a = Math.floor(f), b = Math.min(a + 1, cols === COLS ? LAST : 23), mix = f - a;
    ctx.clearRect(0, 0, w, h);
    ctx.globalAlpha = 1;
    ctx.drawImage(s.img, a % cols * w, Math.floor(a / cols) * h, w, h, 0, 0, w, h);
    if (mix > .02 && b !== a) {
      ctx.globalAlpha = mix;
      ctx.drawImage(s.img, b % cols * w, Math.floor(b / cols) * h, w, h, 0, 0, w, h);
    }
  }

  function markOf(host) { return marks.filter(function (m) { return m.host === host; })[0]; }

  function mark(host, one, two) {
    if (!host) return false;
    var a = letter(one), b = letter(two), key = a + b;
    if (!a || !b) { host.textContent = ''; host.dataset.cast = ''; return false; }
    var m = markOf(host);
    if (!m) { m = { host: host, mode: 'rest', light: .3, want: .3, seen: false }; marks.push(m); watch(m); }
    if (host.dataset.cast === key) return true;
    host.dataset.cast = key;
    host.textContent = '';
    m.parts = [a, 'amp', b].map(function (n, i) {
      var c = document.createElement('canvas');
      c.width = W; c.height = H;
      c.className = i === 1 ? 'cast-amp' : 'cast-letter';
      host.appendChild(c);
      var p = { ctx: c.getContext('2d'), sheet: sheet('l-' + n), f: -1 };
      p.sheet.ready.then(function () { paint(m, true); });
      return p;
    });
    return true;
  }

  function paint(m, force) {
    if (!m.parts) return;
    m.parts.forEach(function (p, i) {
      var f = m.frames ? m.frames[i] : RISE + 1 + m.light * (LAST - RISE - 1);
      if (f < 0) { p.ctx.clearRect(0, 0, W, H); p.f = -1; return; }
      if (!force && Math.abs(f - p.f) < .03) return;
      p.f = f;
      draw(p.ctx, p.sheet, f, COLS, W, H);
    });
  }

  function pour(host) {
    var m = markOf(host);
    if (!m) return Promise.resolve();
    if (STILL) { rest(host); return Promise.resolve(); }
    var turn = m.turn = (m.turn || 0) + 1;
    m.mode = 'pour'; m.frames = [-1, -1, -1]; paint(m, true);
    /* a slow connection waits for its letters, but not for ever */
    var loaded = Promise.all(m.parts.map(function (p) { return p.sheet.ready; }));
    var late = new Promise(function (r) { setTimeout(r, 2500); });
    return Promise.race([loaded, late]).then(function () {
      return new Promise(function (done) {
        var t0 = performance.now(), delays = [0, 420, 800], RISES = 1150;
        (function tick() {
          if (m.turn !== turn) return done();
          var t = performance.now() - t0;
          m.frames = delays.map(function (d) {
            var u = (t - d) / RISES;
            if (u <= 0) return -1;
            /* then the light starts across it, slowly, and hands over to idle() where it is */
            return u < 1 ? RISE * (1 - Math.pow(1 - u, 2)) : Math.min(RISE + 1, RISE + (t - d - RISES) / 500);
          });
          paint(m);
          if (t > 2500) { m.frames = null; m.mode = 'rest'; m.light = m.want = 0; m.t0 = performance.now(); idle(); return done(); }
          requestAnimationFrame(tick);
        })();
        /* a hidden tab runs no frames: the page must open all the same */
        setTimeout(done, 3200);
      });
    });
  }

  function rest(host) {
    var m = markOf(host);
    if (!m) return;
    m.turn = (m.turn || 0) + 1;
    m.frames = null; m.mode = 'rest';
    paint(m, true);
    idle();
  }

  /* lying still, the gold is never quite still: the light drifts over it, and follows a mouse */
  var running = false, pointer = null;
  function idle() {
    if (running || STILL) return;
    running = true;
    (function tick() {
      var live = marks.filter(function (m) { return m.seen && m.mode === 'rest' && m.host.isConnected; });
      if (!live.length || document.hidden) { running = false; return; }
      live.forEach(function (m) {
        if (m.t0 == null) m.t0 = performance.now() - 2600;
        var drift = .5 - .5 * Math.cos((performance.now() - m.t0) / 2600);
        m.want = pointer == null ? drift : pointer;
        m.light += (m.want - m.light) * .05;
        paint(m);
      });
      requestAnimationFrame(tick);
    })();
  }
  function watch(m) {
    if (!('IntersectionObserver' in window)) { m.seen = true; return; }
    new IntersectionObserver(function (es) { m.seen = es[es.length - 1].isIntersecting; if (m.seen) idle(); }).observe(m.host);
  }
  addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') pointer = Math.min(1, Math.max(0, e.clientX / innerWidth)); }, { passive: true });
  document.addEventListener('visibilitychange', idle);

  function figures(n) {
    var s = String(n);
    if (!/^\d+$/.test(s)) return '';
    return s.split('').map(function (d) { return '<img src="' + DIR + 'f-' + d + '.webp" alt="" decoding="async">'; }).join('');
  }

  function merge(canvas) {
    if (!canvas || canvas.dataset.cast) return;
    canvas.dataset.cast = 'merge';
    canvas.width = 640; canvas.height = 404;
    var ctx = canvas.getContext('2d'), s, played = false;
    var show = function (f) { draw(ctx, s, f, 6, 640, 404); };
    function near() { if (s) return; s = sheet('merge'); s.ready.then(function () { if (!played) show(STILL ? 23 : 0); }); }
    function play() {
      if (played) return;
      played = true; near();
      s.ready.then(function () {
        if (STILL) return show(23);
        var t0 = performance.now() + 500;
        (function tick() {
          var u = Math.min(1, Math.max(0, (performance.now() - t0) / 3000));
          show(u * 23);
          if (u < 1) requestAnimationFrame(tick);
        })();
      });
    }
    if (!('IntersectionObserver' in window)) return play();
    new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) near(); }, { rootMargin: '120% 0px' }).observe(canvas);
    new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) play(); }, { threshold: .7 }).observe(canvas);
  }

  /* THE POUR (gold_flow.py): one film, then a loop of what it leaves behind. Both on black, 24 a second. */
  var FLOW = 'assets/flow/', OPENS = 2.5;
  function flowOf(host) {
    if (host.lgFlow) return host.lgFlow;
    var shape = innerWidth > innerHeight ? 'wide' : 'tall';
    function film(name, loop) {
      var v = document.createElement('video');
      v.muted = true; v.playsInline = true; v.loop = loop; v.preload = 'none';
      v.setAttribute('muted', ''); v.setAttribute('playsinline', '');
      v.className = name; v.src = FLOW + name + '-' + shape + '.mp4';
      host.appendChild(v);
      return v;
    }
    var f = host.lgFlow = { idle: film('idle', true), flow: film('flow', false), turn: 0, seen: true };
    host.style.setProperty('--pools', 'url("' + FLOW + 'pools-' + shape + '.jpg")');
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
      f.seen = es[es.length - 1].isIntersecting;
      if (host.classList.contains('pooled')) { if (f.seen) play(f.idle); else f.idle.pause(); }
    }).observe(host);
    return f;
  }
  function play(v) {
    if (STILL) return Promise.reject();
    var p; try { p = v.play(); } catch (e) { return Promise.reject(); }
    p = p || Promise.resolve();
    p.catch(function () {});
    return p;
  }
  function pools(host) {
    if (!host) return;
    var f = flowOf(host);
    f.turn++; f.flow.pause();
    host.classList.remove('flooding'); host.classList.add('pooled');
    if (f.seen) play(f.idle);
  }
  function flood(host) {
    if (!host || STILL) { pools(host); return Promise.resolve(); }
    var f = flowOf(host), turn = ++f.turn;
    host.classList.remove('pooled'); host.classList.add('flooding');
    return new Promise(function (done) {
      var started = false;
      function give() { if (f.turn === turn) pools(host); done(); }
      /* a phone that refuses, or a line too slow, gets the pools and the letters without the film */
      setTimeout(function () { if (!started) give(); }, 2500);
      setTimeout(done, 6000);
      f.flow.onplaying = function () { started = true; f.idle.preload = 'auto'; };
      f.flow.ontimeupdate = function () { if (f.flow.currentTime >= OPENS) done(); };
      f.flow.onended = function () {
        if (f.turn !== turn) return;
        /* the loop starts on the film's last picture: change over only once it is really running */
        play(f.idle).then(function () { if (f.turn === turn) pools(host); }, function () { if (f.turn === turn) pools(host); });
      };
      f.flow.preload = 'auto';
      try { f.flow.currentTime = 0; } catch (e) { /* not loaded yet: it starts at the start */ }
      play(f.flow).catch(give);
    });
  }

  window.LGCast = { flood: flood, pools: pools, mark: mark, pour: pour, rest: rest, figures: figures, merge: merge, letter: letter };
})();
