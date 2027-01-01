/* Orange Grove: the couple's words written into the book, the pages bound
   into leaves that turn (paper peels from the corner on a phone; the leather
   cover swings like a board), and the reply sent through Twofold.

   Waits for window.lumaBoot (luma-bridge.js) for the couple's details, draws,
   then calls window.lumaAfterRender. Nothing moves until the guest touches the
   cover, and nothing at all while html.luma-loading still hides the page. */
(function () {
  'use strict';

  /* ------------------------------ sound ------------------------------ */
  // Synthesised, not recorded: stick-slip grains through the resonances of a board
  // for the creak, shaped noise for the paper. Nothing plays before the guest's first touch.
  var tfSound = (function () {
    var ctx = null, out = null, on = true;
    try { on = window.localStorage.getItem('tf.sound') !== 'off'; } catch (e) { /* storage blocked */ }
    function unlock() {
      if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
      ctx = new AC(); out = ctx.createDynamicsCompressor(); out.threshold.value = -18; out.ratio.value = 3;
      var g = ctx.createGain(); g.gain.value = .9; out.connect(g); g.connect(ctx.destination);
    }
    ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) { window.addEventListener(ev, unlock, { capture: true, passive: true }); });
    function buffer(sec, fill) { var b = ctx.createBuffer(1, Math.ceil(sec * ctx.sampleRate), ctx.sampleRate); fill(b.getChannelData(0), ctx.sampleRate); return b; }
    function play(buf, chain, at, vol) {
      var src = ctx.createBufferSource(); src.buffer = buf; var node = src;
      chain.forEach(function (f) { node.connect(f); node = f; });
      var g = ctx.createGain(); g.gain.value = vol; node.connect(g); g.connect(out); src.start(ctx.currentTime + Math.max(0, at || 0));
    }
    function filt(type, freq, q) { var f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; if (q) f.Q.value = q; return f; }
    function ready() { return on && ctx && ctx.state !== 'closed'; }
    return {
      get on() { return on; },
      set on(v) { on = v; try { window.localStorage.setItem('tf.sound', v ? 'on' : 'off'); } catch (e) { /* fine */ } },
      creak: function (sec, at) {
        if (!ready()) return; sec = sec || 1.5;
        var buf = buffer(sec, function (d, sr) {
          var t = 0, phase = Math.random() * 6;
          while (t < sec) {
            var x = t / sec, env = Math.sin(Math.PI * Math.min(1, x * 1.1)) * (0.55 + 0.45 * Math.sin(phase + x * 9));
            var gap = 0.005 + 0.022 * (1 - env) * Math.random();
            var i0 = Math.floor(t * sr), len = Math.floor(sr * (0.0015 + Math.random() * 0.003)), a = env * (0.4 + Math.random() * 0.6);
            for (var k = 0; k < len && i0 + k < d.length; k++) d[i0 + k] += (Math.random() * 2 - 1) * a * Math.exp(-k / (len * .35));
            t += gap;
          }
        });
        [[260, 14, .9], [470, 16, .7], [830, 12, .45], [1500, 8, .2]].forEach(function (r) { play(buf, [filt('bandpass', r[0] * (0.95 + Math.random() * .1), r[1])], at, r[2] * 2.2); });
        play(buf, [filt('lowpass', 2400)], at, .25);
      },
      thud: function (at) {
        if (!ready()) return;
        var buf = buffer(.45, function (d, sr) {
          for (var i = 0; i < d.length; i++) { var t = i / sr; d[i] = Math.sin(2 * Math.PI * (62 + 30 * Math.exp(-t * 30)) * t) * Math.exp(-t * 14) * .9 + (Math.random() * 2 - 1) * Math.exp(-t * 40) * .5; }
        });
        play(buf, [filt('lowpass', 520, .7)], at, .9);
        var air = buffer(.25, function (d, sr) { for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / sr * 22); });
        play(air, [filt('bandpass', 900, .8)], (at || 0) - .04, .22);
      },
      rustle: function (strength, sec) {
        if (!ready()) return; strength = strength == null ? 1 : strength; sec = sec || .55;
        var buf = buffer(sec, function (d) {
          var bumps = [], nb = 5 + Math.floor(Math.random() * 5);
          for (var b = 0; b < nb; b++) bumps.push([Math.random() * .85 + .05, .015 + Math.random() * .05, .3 + Math.random() * .7]);
          var brown = 0;
          for (var i = 0; i < d.length; i++) {
            var x = i / d.length, env = Math.pow(Math.sin(Math.PI * Math.min(1, x * 1.15)), 1.4) * .5;
            bumps.forEach(function (q) { var z = (x - q[0]) / q[1]; env += q[2] * Math.exp(-z * z); });
            var w = Math.random() * 2 - 1; brown = brown * .9 + w * .1;
            var crack = Math.random() < .004 ? (Math.random() * 2 - 1) * 3 : 0;
            d[i] = (w * .7 + brown * 1.6 + crack) * env * .5;
          }
        });
        play(buf, [filt('highpass', 450), filt('peaking', 3200, 1), filt('lowpass', 9000)], 0, .55 * strength);
      }
    };
  })();

  /* ------------------------------ words ------------------------------ */
  var T = window.twofoldText || { lang: 'en', t: function (s, v) { return String(s).replace(/\{(\w+)\}/g, function (_, k) { return v && v[k] != null ? v[k] : ''; }); }, date: function (s) { return s; } };
  var LOCAL = false; // anything but English: dates and times as the language writes them, not spelled out
  var ORD = ['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth', 'twentieth', 'twenty-first', 'twenty-second', 'twenty-third', 'twenty-fourth', 'twenty-fifth', 'twenty-sixth', 'twenty-seventh', 'twenty-eighth', 'twenty-ninth', 'thirtieth', 'thirty-first'];
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var HOURS = ['twelve', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven'];
  var WORDS = ['one', 'two', 'three', 'four', 'five', 'six'];

  function blank(v) { return !v || !String(v).trim(); }
  function txt(v, d) { v = v == null ? '' : String(v).trim(); return v || d || ''; }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return [].slice.call((root || document).querySelectorAll(sel)); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function setAll(sel, v) { $$(sel).forEach(function (e) { e.textContent = v; }); }

  function parts(iso) {
    var p = String(iso || '').split('-');
    if (p.length !== 3 || !/^\d{4}$/.test(p[0])) return null;
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    return isNaN(d) ? null : { y: +p[0], m: +p[1], d: +p[2], wd: d.getDay(), iso: iso };
  }
  function roman(n) {
    var out = '', r = [[1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'], [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'], [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']];
    r.forEach(function (x) { while (n >= x[0]) { out += x[1]; n -= x[0]; } });
    return out;
  }
  /* "the twelfth of June", or the language's own "12 juin" */
  function dayMonth(p) { return LOCAL ? T.date(p.iso, { day: 'numeric', month: 'long' }) : 'the ' + ORD[p.d] + ' of ' + MONTHS[p.m - 1]; }
  /* "Saturday, the twelfth of June", or "samedi 12 juin" */
  function fullDay(p) { return LOCAL ? T.date(p.iso, { weekday: 'long', day: 'numeric', month: 'long' }) : DAYS[p.wd] + ', ' + dayMonth(p); }
  /* "16:00", "4 pm", "4.30" -> hours and minutes, or null */
  function clock(s) {
    var m = String(s || '').trim().match(/^(\d{1,2})(?:[:.h](\d{2}))?\s*(a\.?m\.?|p\.?m\.?)?$/i);
    if (!m) return null;
    var h = +m[1], min = m[2] ? +m[2] : 0, ap = (m[3] || '').toLowerCase().charAt(0);
    if (ap === 'p' && h < 12) h += 12;
    if (ap === 'a' && h === 12) h = 0;
    if (h > 23 || min > 59) return null;
    return { h: h, m: min };
  }
  /* "four o'clock", "half past five"; anything else as the couple wrote it */
  function spoken(s, withPart) {
    var c = clock(s);
    if (LOCAL || !c) return txt(s);
    var hr = function (h) { return HOURS[h % 12]; }, w;
    if (c.m === 0) w = hr(c.h) + " o'clock";
    else if (c.m === 30) w = 'half past ' + hr(c.h);
    else if (c.m === 15) w = 'a quarter past ' + hr(c.h);
    else if (c.m === 45) w = 'a quarter to ' + hr(c.h + 1);
    else return txt(s);
    if (!withPart) return w;
    if (c.h === 12 && c.m === 0) return 'noon';
    return w + (c.h < 12 ? ' in the morning' : c.h < 17 ? ' in the afternoon' : ' in the evening');
  }

  var D = null, names = '', seatsMax = 6;

  function render(d) {
    D = d;
    LOCAL = T.lang !== 'en';
    var p1 = txt(d.partner1), p2 = txt(d.partner2), day = parts(d.date);
    names = p1 && p2 ? p1 + ' & ' + p2 : p1 || p2;
    setAll('[data-edit="partner1"],[data-follow="partner1"]', p1);
    setAll('[data-edit="partner2"],[data-follow="partner2"]', p2);
    setAll('[data-follow-names]', names);
    setAll('[data-roman]', day ? roman(day.y) : '');
    $$('[data-text]').forEach(function (e) { e.textContent = txt(d[e.getAttribute('data-text')]); });
    setAll('[data-edit="venueName"]', txt(d.venueName));
    setAll('[data-edit="venueAddress"]', txt(d.venueAddress));
    // a long pair of names is set smaller on the ribbon, never past its ends
    var rib = $('[data-ribbon]');
    if (rib) rib.style.fontSize = Math.min(62, Math.round(1150 / Math.max(8, names.length))) + 'px';

    if (day) {
      $('[data-dateline]').textContent = cap(dayMonth(day)) + ' · ' + roman(day.y);
      $('[data-when]').textContent = LOCAL ? T.t('on {date},', { date: fullDay(day) }) : 'on ' + fullDay(day) + ',';
      $('[data-day]').textContent = cap(fullDay(day));
    }
    var at = spoken(d.time, true);
    $('[data-at]').textContent = blank(at) ? '' : (LOCAL || !clock(d.time) ? T.t('at {time},', { time: at }) : 'at ' + at + ',');

    // the order of the day
    var order = $('[data-order]');
    (d.schedule || []).filter(function (s) { return !blank(s.title) || !blank(s.time); }).forEach(function (s, j) {
      var li = el('li'), w = el('span', 'w', txt(s.title)), t = el('span', 't', spoken(s.time));
      w.setAttribute('data-tf-own', '');
      if (!blank(s.venue)) { var sm = el('small', null, txt(s.venue)); w.appendChild(sm); }
      li.style.setProperty('--j', j);
      li.appendChild(w); li.appendChild(t); order.appendChild(li);
    });

    renderKnow(d);
    renderReply(d, day);
  }

  /* where to stay, getting there, children, gifts (and the registry): what the couple wrote */
  function renderKnow(d) {
    var know = $('[data-know]'), info = d.goodToKnow || {}, list = d.registry || [];
    function para(title) {
      var p = el('p'), b = el('b', null, T.t(title));
      p.appendChild(b); p.appendChild(document.createTextNode('. '));
      know.appendChild(p); return p;
    }
    function link(a, href, label) {
      if (!/^https?:\/\//i.test(href || '')) return;
      var x = el('a', null, T.t('View')); x.href = href; x.target = '_blank'; x.rel = 'noopener noreferrer';
      x.setAttribute('aria-label', T.t('View {name}', { name: label }));
      a.appendChild(document.createTextNode(' ')); a.appendChild(x);
    }
    if (info.stays && info.stays.length) {
      var p = para('Where to stay');
      info.stays.forEach(function (s) {
        var st = el('span', 'stay', txt(s.name)); st.setAttribute('data-tf-own', '');
        if (!blank(s.note)) st.appendChild(el('small', null, txt(s.note)));
        link(st, s.url, s.name); p.appendChild(st);
      });
    }
    [['travel', 'Getting there'], ['children', 'Children']].forEach(function (x) {
      if (blank(info[x[0]])) return;
      var q = para(x[1]), s = el('span', null, txt(info[x[0]])); s.setAttribute('data-tf-own', ''); q.appendChild(s);
    });
    (d.faq || []).forEach(function (f) {
      if (!f || blank(f.question) || blank(f.answer)) return;
      var q = el('p'), b = el('b', null, txt(f.question)), s = el('span', null, ' ' + txt(f.answer)); b.setAttribute('data-tf-own', ''); s.setAttribute('data-tf-own', '');
      q.appendChild(b); q.appendChild(s); know.appendChild(q);
    });
    if (!blank(info.gifts) || list.length) {
      var g = para('Gifts');
      if (!blank(info.gifts)) { var gs = el('span', null, txt(info.gifts)); gs.setAttribute('data-tf-own', ''); g.appendChild(gs); }
      else g.appendChild(document.createTextNode(T.t('Having you there is the gift. If you would like to give something more, these are things we would love.')));
      if (list.length) {
        var ul = el('ul', 'gift');
        list.forEach(function (it) {
          var li = el('li', it.given ? 'given' : null, txt(it.name)); li.setAttribute('data-tf-own', '');
          if (!blank(it.store)) li.appendChild(document.createTextNode(', ' + txt(it.store)));
          if (it.given) li.appendChild(document.createTextNode(' · ' + T.t('Given')));
          else link(li, it.url, it.name);
          ul.appendChild(li);
        });
        know.appendChild(ul);
      }
    }
    setAll('[data-edit="dressCode"]', txt(d.dressCode));
    setAll('[data-edit="dressCodeNote"]', txt(d.dressCodeNote));
  }

  function renderReply(d, day) {
    var by = parts(d.rsvpDeadline), byText = by ? dayMonth(by) : txt(d.rsvpDeadline);
    $('[data-reply-by]').textContent = byText ? T.t('Kindly reply by {date}', { date: byText }) : T.t('Kindly reply');
    $('[data-favour]').textContent = byText ? T.t('The favour of a reply is requested by {date}', { date: byText }) : T.t('The favour of a reply is requested');
    var note = $('[data-note-for]');
    note.placeholder = names ? T.t('A line for {names}', { names: names }) : T.t('A line for the two of us');
  }

  /* ------------------------------ the book ------------------------------ */
  var stage = $('.stage'), book = $('.book'), all = $$('#pages > .pg');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches, wide = window.matchMedia('(min-width: 1180px)');
  var EASE = 'cubic-bezier(.32,.72,.24,1)', ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'];
  var pg = {}; all.forEach(function (p) { pg[p.classList[1]] = p; });
  var entry = pg.entry, endPg = pg.thanks, ask = pg.ask, table = pg.table;
  var pages = [], order = [], leaves = [], n = 0, cur = 0, answered = false, replying = true;

  function idx(p) { return order.indexOf(p); }
  function leafOf(i) { return wide.matches ? Math.ceil(i / 2) : i; }
  function pageOf(leaf) { return wide.matches ? Math.max(0, leaf * 2 - 1) : leaf; }
  function maxLeaf() { return answered || !replying ? n - 1 : leafOf(idx(table)); }
  function seen(k) { var l = leaves[k]; if (l) $$('.pg', l).forEach(function (p) { p.classList.add('seen'); }); }

  // a phone shows one page per leaf; a wide screen prints on both sides, the plate facing the title
  function bind() {
    var at = order[pageOf(cur)];
    if (wide.matches) {
      order = pages.filter(function (p) { return p !== pg.blank; });
      // the reply and the table face each other: the reply on a left-hand page
      if (replying && idx(ask) % 2 === 0) order.splice(idx(ask), 0, pg.blank);
      if (order.length % 2) order.push(null);
    } else {
      order = pages.filter(function (p) { return p !== pg.blank && (p !== pg.finis || !replying); });
    }
    var sides = wide.matches ? order : order.reduce(function (a, p) { return a.concat([p, null]); }, []);
    book.textContent = ''; leaves = [];
    for (var i = 0; i < sides.length; i += 2) {
      var l = el('section', 'leaf');
      l.innerHTML = '<div class="face front"><div class="shade"></div><div class="cast"></div></div><div class="face back"><div class="cast"></div></div>';
      [sides[i], sides[i + 1]].forEach(function (p, k) {
        if (!p) return; var face = l.children[k]; face.insertBefore(p, face.firstChild);
        if (p === pg.cover) { face.classList.add('leather'); face.appendChild(el('div', 'edges')); }
        else face.appendChild(p._folio);
      });
      leaves.push(l); book.appendChild(l);
    }
    n = leaves.length;
    leaves.forEach(function (l, i) { if (i > 0 && i < n - 1) l.children[0].appendChild(el('div', 'curl')); });
    order.forEach(function (p, i) { if (p && p._folio) p._folio.textContent = i ? ROMAN[i - 1] || '' : ''; });
    // Made with Twofold, in the colophon of the last page
    var credit = document.getElementById('tf-credit'), last = order.filter(Boolean).pop(), slot = last && $('.credit-slot', last);
    if (credit && slot) slot.appendChild(credit);
    cur = Math.min(n - 1, at ? leafOf(Math.max(0, idx(at))) : 0);
    leaves.forEach(function (l, i) { l.style.transform = i < cur ? 'rotateY(-180deg)' : 'none'; });
    layout();
  }

  function layout() {
    leaves.forEach(function (l, i) {
      if (l._busy) return;
      if (i < cur) { l.classList.toggle('gone', !(wide.matches && i === cur - 1)); l.style.zIndex = 10 + i; }
      else { l.classList.toggle('gone', i > cur + 1); l.style.zIndex = n - i; }
    });
    seen(cur); if (wide.matches) seen(cur - 1);
    stage.classList.toggle('open', cur > 0); stage.classList.toggle('closed', cur === 0);
    if (cur >= 1) paint();
  }
  // a = 0 (flat) .. -180 (turned over to the left)
  function pose(i, a, ms, ease) {
    var E = ease || EASE, l = leaves[i], t = Math.min(1, -a / 180), next = leaves[i + 1], prev = leaves[i - 1];
    var tr = ms ? 'transform ' + ms + 'ms ' + E : 'none', op = ms ? 'opacity ' + ms + 'ms ' + E : 'none';
    l.classList.remove('gone'); l.style.zIndex = 10 + i; if (next) next.classList.remove('gone');
    l.style.transition = tr; l.style.transform = 'rotateY(' + a + 'deg)';
    var shade = $('.front .shade', l); shade.style.transition = op; shade.style.opacity = Math.sin(t * Math.PI / 2) * .9;
    if (next) { var c = $('.front .cast', next); c.style.transition = op; c.style.opacity = Math.sin(t * Math.PI) * .9; }
    if (prev && wide.matches) { var b = $('.back .cast', prev); b.style.transition = op; b.style.opacity = Math.sin(t * Math.PI) * .6; }
  }

  // ---- on a phone the pages are paper: they peel from the corner and fold over along a crease.
  // The leather cover is a board and swings rigid. P is where the page's corner has been carried to.
  function peels(i) { return !wide.matches && i >= 1; }
  function half(W, H, M, nx, ny, keep) {
    var pts = [[0, 0], [W, 0], [W, H], [0, H]], out = [];
    function side(p) { return ((p[0] - M[0]) * nx + (p[1] - M[1]) * ny) * keep; }
    for (var k = 0; k < 4; k++) {
      var a = pts[k], b = pts[(k + 1) % 4], sa = side(a), sb = side(b);
      if (sa >= 0) out.push(a);
      if ((sa >= 0) !== (sb >= 0)) { var t = sa / (sa - sb); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
    }
    return out.length < 3 ? 'polygon(0 0, 0 0, 0 0)' : 'polygon(' + out.map(function (q) { return q[0].toFixed(1) + 'px ' + q[1].toFixed(1) + 'px'; }).join(', ') + ')';
  }
  // a gradient across the crease, stops in px measured from it (positive = towards the corner)
  function across(W, H, M, nx, ny, stops) {
    var th = Math.atan2(nx, -ny), L = Math.abs(W * Math.sin(th)) + Math.abs(H * Math.cos(th));
    var pos = (M[0] - (W / 2 - nx * L / 2)) * nx + (M[1] - (H / 2 - ny * L / 2)) * ny;
    return 'linear-gradient(' + (th * 180 / Math.PI).toFixed(2) + 'deg, ' + stops.map(function (q) { return q[1] + ' ' + (pos + q[0]).toFixed(1) + 'px'; }).join(', ') + ')';
  }
  function peel(i, P, cy) {
    var l = leaves[i], next = leaves[i + 1], W = book.clientWidth, H = book.clientHeight;
    // the sheet is held at the spine: its corner can't be carried further than the page is wide
    var ax = P[0], ay = P[1] - cy, d = Math.hypot(ax, ay); if (d > W) P = [ax / d * W, cy + ay / d * W];
    var bx = P[0], by = P[1] - (H - cy), e = Math.hypot(bx, by), DG = Math.hypot(W, H); if (e > DG) P = [bx / e * DG, (H - cy) + by / e * DG];
    l._P = P; l._cy = cy;
    if (!l._fold) {
      var f = el('div', 'fold'); f.innerHTML = '<div class="fall"></div><div class="wrap"><div class="flap"></div></div>';
      l.appendChild(f); l._fold = f;
    }
    l.classList.remove('gone'); l.style.transition = 'none'; l.style.transform = 'none'; l.style.transformStyle = 'flat'; l.style.zIndex = 30;
    if (next) next.classList.remove('gone');
    var front = l.children[0], shade = $('.shade', front), fold = l._fold;
    var vx = W - P[0], vy = cy - P[1], v = Math.hypot(vx, vy);
    if (v < 1) { front.style.clipPath = ''; shade.style.background = ''; shade.style.opacity = 0; fold.classList.remove('on'); return; }
    var nx = vx / v, ny = vy / v, M = [(W + P[0]) / 2, (cy + P[1]) / 2], t = Math.min(1, v / (2 * W));
    front.style.clipPath = half(W, H, M, nx, ny, -1);
    // the page bends up towards the crease
    shade.style.transition = 'none'; shade.style.opacity = 1;
    shade.style.background = across(W, H, M, nx, ny, [[-Math.min(90, v * .6), 'rgb(40 22 10 / 0)'], [-6, 'rgb(40 22 10 / ' + (.1 + .12 * t) + ')'], [0, 'rgb(255 248 230 / .25)']]);
    fold.classList.add('on');
    var fall = fold.children[0], wrap = fold.children[1], flap = wrap.firstChild;
    // the lifted sheet's shadow on the page beneath
    fall.style.clipPath = half(W, H, M, nx, ny, 1);
    fall.style.background = across(W, H, M, nx, ny, [[0, 'rgb(30 15 5 / ' + (.42 - .2 * t) + ')'], [Math.min(70, 12 + v * .3), 'rgb(30 15 5 / 0)']]);
    // the back of the sheet, mirrored over the crease: darkest in the fold, catching light further out
    flap.style.clipPath = half(W, H, M, nx, ny, 1);
    var a = 1 - 2 * nx * nx, b = -2 * nx * ny, c = 1 - 2 * ny * ny;
    flap.style.transform = 'matrix(' + a + ',' + b + ',' + b + ',' + c + ',' + (M[0] - a * M[0] - b * M[1]) + ',' + (M[1] - b * M[0] - c * M[1]) + ')';
    flap.style.backgroundImage = across(W, H, M, nx, ny, [[0, 'rgb(60 35 15 / .3)'], [Math.min(26, v * .12), 'rgb(60 35 15 / .06)'], [v * .3, 'rgb(255 250 236 / .22)'], [v * .5 + 2, 'rgb(90 60 30 / .12)']]) + ", url('assets/paper.jpg')";
    wrap.style.filter = 'drop-shadow(' + (-nx * 3).toFixed(1) + 'px ' + (-ny * 3).toFixed(1) + 'px 5px rgb(40 22 10 / .22))';
  }
  function unpeel(i, turned) {
    var l = leaves[i], front = l.children[0], shade = $('.shade', front);
    l._busy = false; l._P = null; front.style.clipPath = ''; shade.style.background = ''; shade.style.opacity = 0;
    if (l._fold) l._fold.classList.remove('on');
    l.style.transformStyle = ''; l.style.transform = turned ? 'rotateY(-180deg)' : 'none';
    layout();
  }
  function peelTo(i, turned, ms) {
    var l = leaves[i], W = book.clientWidth, H = book.clientHeight, cy = l._P ? l._cy : H;
    var from = l._P || (turned ? [W, cy] : [-W, cy]), to = turned ? [-W, cy] : [W, cy];
    if (!ms) return unpeel(i, turned);
    var t0 = performance.now(), lift = (cy ? -1 : 1) * H * .07, fresh = !l._P;
    l._busy = true; cancelAnimationFrame(l._raf);
    (function frame(now) {
      var k = Math.min(1, (now - t0) / ms), q = fresh ? (k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2) : 1 - Math.pow(1 - k, 3);
      peel(i, [from[0] + (to[0] - from[0]) * q, from[1] + (to[1] - from[1]) * q + (fresh ? Math.sin(Math.PI * q) * lift : 0)], cy);
      if (k < 1) l._raf = requestAnimationFrame(frame); else unpeel(i, turned);
    })(t0);
  }
  // the cover is a heavy board: it lifts slowly, then falls open
  var COVER = 'cubic-bezier(.62,.02,.38,1)';
  function settle(i, turned, ms) {
    if (peels(i)) peelTo(i, turned, ms); else pose(i, turned ? -180 : 0, ms, i === 0 && ms > 700 ? COVER : null);
    if (ms) {
      if (i === 0) { if (turned) { tfSound.creak(ms / 1000 * .75); tfSound.thud(ms / 1000 * .84); } else tfSound.thud(ms / 1000 * .9); }
      else tfSound.rustle(turned ? 1 : .55, Math.min(.8, ms / 1000 * .7));
      setTimeout(function () { if (navigator.vibrate) navigator.vibrate(i === 0 ? 14 : 5); }, ms * (i === 0 ? .84 : .8));
    }
    if (!peels(i)) { clearTimeout(leaves[i]._t); leaves[i]._t = setTimeout(layout, ms + 30); }
  }
  function go(to, instant) {
    to = Math.max(0, Math.min(maxLeaf(), to)); if (to === cur) return;
    if (cur >= 2 || to >= 2) finish(); // leaving the coloured page early completes it
    seen(to); if (wide.matches) seen(to - 1);
    var ms = still || instant ? 0 : (cur === 0 ? 2000 : 900), step = to > cur ? 1 : -1, k = 0;
    while (cur !== to) {
      var i = step > 0 ? cur : cur - 1;
      (function (i, d) { setTimeout(function () { settle(i, step > 0, ms); }, d); })(i, ms ? k++ * 160 : 0);
      cur += step;
    }
    stage.classList.toggle('open', cur > 0); if (cur > 0) stage.classList.remove('closed');
  }
  function goPage(p, instant) { if (p && idx(p) >= 0) go(leafOf(idx(p)), instant); }

  var EXEMPT = 'input, button, label, a, textarea, form, [contenteditable="true"]';
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-to], [data-next]'); if (!b || b.closest('.tf-editable')) return;
    if (b.hasAttribute('data-next')) go(cur + 1); else goPage(pg[b.getAttribute('data-to')]);
  });
  document.addEventListener('keydown', function (e) {
    if (e.target.closest('input, textarea, [contenteditable="true"]')) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') go(cur + 1);
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') go(cur - 1);
  });

  // the page follows the thumb
  var drag = null, swallow = false;
  book.addEventListener('pointerdown', function (e) {
    if (e.target.closest(EXEMPT)) return;
    drag = { x: e.clientX, y: e.clientY, t: performance.now(), w: book.clientWidth, live: false };
  });
  window.addEventListener('pointermove', function (e) {
    if (!drag) return;
    var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!drag.live) {
      // a corner is lifted on a slant, so a diagonal pull still turns; a mostly vertical one doesn't
      if (Math.abs(dx) < 10 || Math.abs(dx) < Math.abs(dy) * .7) return;
      if (dx < 0 && cur < maxLeaf()) { drag.i = cur; drag.fwd = true; seen(cur + 1); }
      else if (dx > 0 && cur > 0) { drag.i = cur - 1; drag.fwd = false; }
      else { drag = null; return; }
      drag.live = true; try { book.setPointerCapture(e.pointerId); } catch (_) { /* fine */ }
      var r = book.getBoundingClientRect(); drag.cy = drag.y - r.top < r.height * .42 ? 0 : r.height;
      if (peels(drag.i)) { leaves[drag.i]._busy = true; cancelAnimationFrame(leaves[drag.i]._raf); }
      if (drag.i === 0 && drag.fwd) stage.classList.remove('closed');
    }
    var f = Math.max(0, Math.min(1, Math.abs(dx) / (drag.w * .9)));
    if (peels(drag.i)) {
      var W = drag.w, P = [(drag.fwd ? W : -W) + dx * 2.1, drag.cy + dy * .9];
      peel(drag.i, P, drag.cy); P = leaves[drag.i]._P;
      f = Math.max(0, Math.min(1, drag.fwd ? (W - P[0]) / (2 * W) : (P[0] + W) / (2 * W)));
    } else pose(drag.i, drag.fwd ? -180 * f : -180 * (1 - f), 0);
    drag.f = f; drag.v = Math.abs(dx) / (performance.now() - drag.t);
  });
  function end() {
    if (!drag) return;
    var d = drag; drag = null;
    if (!d.live) return;
    if (d.i >= 1) finish();
    if (d.i === 0 && cur === 0 && !(d.fwd && (d.f > .33 || d.v > .6))) stage.classList.add('closed');
    swallow = true; setTimeout(function () { swallow = false; }, 400);
    var done = d.f > .33 || d.v > .6, ms = still ? 0 : Math.round(260 + 520 * (1 - d.f));
    if (d.fwd) { if (done) cur++; settle(d.i, done, ms); }
    else { if (done) cur--; settle(d.i, !done, ms); }
    if (cur >= 1) paint();
    stage.classList.toggle('open', cur > 0); if (cur > 0) stage.classList.remove('closed');
  }
  window.addEventListener('pointerup', end); window.addEventListener('pointercancel', end);

  // a tap on the outer edge turns too
  book.addEventListener('click', function (e) {
    if (swallow || e.target.closest(EXEMPT)) return;
    if (cur === 0) return go(1);
    var r = book.getBoundingClientRect(), x = (e.clientX - r.left) / r.width;
    if (x > .78) go(cur + 1); else if (x < .14) go(cur - 1);
  });

  /* ---- the coloured plate: the bare engraving is coloured wash by wash, then the names are written.
     Only once the page shows (html.luma-loading lifted) and the guest has opened the cover. */
  function shown(fn) {
    var root = document.documentElement;
    if (!root.classList.contains('luma-loading')) return fn();
    var mo = new MutationObserver(function () {
      if (root.classList.contains('luma-loading')) return;
      mo.disconnect(); fn();
    });
    mo.observe(root, { attributes: true, attributeFilter: ['class'] });
  }
  var PICS = ['paper.jpg', 'leather.jpg', 'headpiece.jpg', 'stars.jpg', 'stars-mask.png', 'wreath.jpg', 'layers/wreath-leaves.jpg', 'layers/wreath-fruit.jpg', 'layers/wreath-ribbon.jpg',
    'layers/wash-fruit.jpg', 'layers/wash-leaves.jpg', 'layers/wash-ribbon.jpg', 'layers/wash-sky.jpg', 'layers/wash-villa.jpg', 'layers/wash-land.jpg'];
  var pics = PICS.map(function (u) { var im = new Image(); im.src = 'assets/' + u; return im.decode ? im.decode().catch(function () {}) : Promise.resolve(); });
  var loaded = Promise.all($$('#pages img').map(function (i) { return i.decode ? i.decode().catch(function () {}) : null; }).concat(document.fonts ? document.fonts.ready : [], pics.slice(0, 5)));
  var painted = false, done = false;
  function finish() { done = true; entry.classList.remove('painting'); entry.classList.add('done'); }
  function paint() {
    if (painted) return; painted = true;
    if (still || done) return finish();
    loaded.then(function () { shown(function () { if (done) return; entry.classList.add('painting'); setTimeout(finish, 6600); }); });
  }

  /* ------------------------------ the reply ------------------------------ */
  var form = document.getElementById('rsvp-form'), seats = 1;
  var party = $('.party'), numEl = $('.count .n'), nameIn = $('[name="guest_names"][form="rsvp-form"]');
  function first(s) { return String(s || '').trim().split(/\s+/)[0] || ''; }
  function setSeats(k) {
    seats = Math.max(1, Math.min(seatsMax, k));
    form.dataset.party = seats; // how many dishes the bridge asks for
    numEl.textContent = LOCAL ? String(seats) : WORDS[seats - 1];
    numEl.classList.remove('flip'); void numEl.offsetWidth; numEl.classList.add('flip');
    var rows = party.children;
    while (rows.length < seats - 1) {
      var p = el('p', 'mline'), inp = el('input');
      inp.type = 'text'; inp.maxLength = 60; inp.setAttribute('form', 'rsvp-form'); inp.name = 'guest-' + (rows.length + 2);
      inp.placeholder = T.t('and the name of your guest'); inp.setAttribute('aria-label', T.t('Your guest’s name'));
      p.appendChild(inp); party.appendChild(p);
    }
    while (rows.length > seats - 1) party.removeChild(party.lastChild);
    $('[data-step="-1"]').disabled = seats === 1; $('[data-step="1"]').disabled = seats === seatsMax;
  }
  document.addEventListener('click', function (e) { var s = e.target.closest('.step'); if (s) { setSeats(seats + +s.dataset.step); tfSound.rustle(.25, .2); } });
  document.addEventListener('change', function (e) {
    if (e.target.name === 'attending') { document.body.dataset.att = e.target.value; tfSound.rustle(.35, .35); $('[data-err]').textContent = ''; }
  });

  function playEnd(delay) {
    endPg.classList.remove('play', 'still-end');
    if (still) return endPg.classList.add('still-end');
    void endPg.offsetWidth; setTimeout(function () { endPg.classList.add('play'); }, delay);
  }
  function oops(msg, onAsk) {
    $('#rsvp-error').textContent = msg;
    $('[data-err]').textContent = msg;
    if (onAsk) goPage(ask);
  }
  var sending = false;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (sending) return;
    var att = (document.querySelector('[name="attending"]:checked') || {}).value;
    var name = nameIn.value.trim(), yes = att === 'yes';
    if (name.length < 2) { oops(T.t('Please write your name.'), true); nameIn.focus({ preventScroll: true }); return; }
    if (!att) { oops(T.t('Please say whether you can come.'), true); return; }
    var others = $$('input', party).map(function (i) { return i.value.trim(); }).filter(Boolean);
    var song = yes ? form.elements.song.value.trim() : '';
    var note = [$('[data-note-for]').value.trim(), song ? 'Song: ' + song : ''].filter(Boolean).join(' · ');
    // read every answer before the buttons are held
    var body = new URLSearchParams({
      'form-name': 'rsvp', guest_names: name, attending: yes ? 'yes' : 'no',
      guest_count: String(yes ? seats : 1), plusone_name: yes ? others.join(', ') : '',
      dietary: yes ? form.elements.dietary.value.trim() : '', notes: note
    });
    var buttons = $$('.send');
    sending = true; oops('');
    buttons.forEach(function (b) { b.setAttribute('aria-busy', 'true'); b.disabled = true; });
    // the bridge sends it on to Twofold (and runs the check against robots)
    window.fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: body.toString() })
      .then(function (res) {
        if (!res.ok) { oops($('#rsvp-error').textContent || T.t('Something went wrong sending your answer. Please try again.')); return; }
        thank(yes, first(name), others.length + 1);
      })
      .catch(function () { oops(T.t('Something went wrong sending your answer. Please try again.')); })
      .then(function () { sending = false; buttons.forEach(function (b) { b.removeAttribute('aria-busy'); b.disabled = false; }); });
  });

  function thank(yes, who, count) {
    var guest = $('[data-guest]', endPg);
    guest.textContent = who || T.t(yes ? 'dear friend' : 'all the same');
    guest.style.fontSize = Math.min(124, Math.round(880 / Math.max(4, guest.textContent.length))) + 'px';
    $('[data-head]', endPg).textContent = T.t(yes ? 'Received with Joy' : 'With Our Love');
    $('[data-thanks]', endPg).textContent = T.t(yes ? 'We cannot wait to celebrate with you.' : 'We shall miss you, and thank you for letting us know.');
    $('[data-kept]', endPg).textContent = !yes ? '' : count === 1 ? T.t('A seat is kept for you.')
      : T.t('{n} seats are kept.', { n: LOCAL ? String(count) : cap(WORDS[count - 1] || String(count)) });
    $('[data-ics]', endPg).style.display = yes && calendar() ? '' : 'none';
    answered = true; goPage(endPg); playEnd(cur === leafOf(idx(endPg)) ? 0 : 900);
    if (navigator.vibrate) navigator.vibrate([8, 60, 8]);
  }
  $('[data-change]').addEventListener('click', function () { answered = false; goPage(ask); });

  /* the day, for the guest's own calendar (made here, nothing is fetched) */
  function calendar() {
    var day = parts(D && D.date); if (!day) return false;
    var a = $('[data-ics]'), c = clock(D.time), pad = function (x) { return (x < 10 ? '0' : '') + x; };
    var ymd = day.y + pad(day.m) + pad(day.d), esc = function (s) { return String(s).replace(/([,;\\])/g, '\\$1').replace(/\n/g, ' '); };
    var place = [txt(D.venueName), txt(D.venueAddress)].filter(Boolean).join(', ');
    var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Twofold//Invitation//EN', 'BEGIN:VEVENT', 'UID:' + ymd + '-' + Date.now() + '@twofold',
      'DTSTAMP:' + new Date().toISOString().replace(/[-:]/g, '').slice(0, 15) + 'Z',
      c ? 'DTSTART:' + ymd + 'T' + pad(c.h) + pad(c.m) + '00' : 'DTSTART;VALUE=DATE:' + ymd,
      c ? 'DURATION:PT8H' : 'DURATION:P1D',
      'SUMMARY:' + esc(names ? T.t('The wedding of {names}', { names: names }) : T.t('The wedding')),
      place ? 'LOCATION:' + esc(place) : '', 'END:VEVENT', 'END:VCALENDAR'].filter(Boolean);
    if (a._url) URL.revokeObjectURL(a._url);
    a._url = URL.createObjectURL(new Blob([lines.join('\r\n')], { type: 'text/calendar' }));
    a.href = a._url; a.download = 'wedding.ics';
    return true;
  }

  /* ------------------------------ start ------------------------------ */
  var sw = $('.sound');
  function label() { sw.setAttribute('aria-pressed', String(tfSound.on)); sw.classList.toggle('off', !tfSound.on); }
  sw.addEventListener('click', function (e) { e.stopPropagation(); tfSound.on = !tfSound.on; label(); if (tfSound.on) tfSound.rustle(.6); });
  label();

  // the planner's preview opens straight onto the title page (luma-bridge clicks this with ?quiet=1)
  $('[data-skip-intro]').addEventListener('click', function () { finish(); painted = true; goPage(pg.title, true); });

  $$('.seq').forEach(function (q) { [].forEach.call(q.children, function (c, i) { c.style.setProperty('--i', i); }); });
  all.forEach(function (p) { p._folio = el('p', 'folio'); });

  window.lumaBoot.then(function (d) {
    if (!d) return;
    render(d);
    var editing = /[?&]edit=1(&|$)/.test(window.location.search);
    replying = d.rsvpOpen !== false;
    // a page with nothing on it is left out of the book (in the planner the couple can still write on it)
    var hasDay = $('[data-order]').children.length > 0;
    var hasKnow = $('[data-know]').children.length > 0 || !blank(d.dressCode) || !blank(d.dressCodeNote);
    if (blank(d.dressCode) && blank(d.dressCodeNote) && !editing) $('[data-dress]').hidden = true;
    pages = all.filter(function (p) {
      if (p === pg.day) return hasDay;
      if (p === pg['know-pg']) return hasKnow || editing;
      if (p === ask || p === table || p === endPg) return replying;
      return true;
    });
    if (!replying) $$('[data-reply-link]').forEach(function (b) { b.hidden = true; });
    // the bridge writes the guest's own name (from their personal link) into the form
    var pre = el('input'); pre.type = 'hidden'; pre.name = 'guest_names'; form.appendChild(pre);
    // its own sections (registry, good to know) are pages of this book instead
    var copy = {}; Object.keys(d).forEach(function (k) { copy[k] = d[k]; });
    copy.goodToKnow = null; copy.registry = null; copy.faq = null;
    window.lumaAfterRender(copy);
    var guest = pre.value.trim(); form.removeChild(pre);
    if (guest) {
      if (!nameIn.value) nameIn.value = guest;
      $('[data-for]').textContent = T.t('for {name}', { name: guest });
    }
    setSeats(1);
    bind();
    wide.addEventListener('change', bind);
    shown(function () { loaded.then(function () { book.classList.add('ready'); }); });
  });
})();
