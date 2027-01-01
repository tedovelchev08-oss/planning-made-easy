/* In Bloom: a livraison of Redouté's peonies. The couple's words are set into the printed wrapper
   and written into the plates' captions; the guest lifts the cover, and the loose sheets are taken
   off the top one by one. Each plate is a bare proof that colours itself in as it is reached.
   The reply goes to Twofold.

   Waits for window.lumaBoot (luma-bridge.js) for the couple's details, draws, then calls
   window.lumaAfterRender. Nothing moves until the guest lifts the cover, and nothing at all
   while html.luma-loading still hides the page. */
(function () {
  'use strict';

  /* ------------------------------ sound ------------------------------ */
  // Synthesised, not recorded: shaped noise for paper. Nothing plays before the guest's first touch.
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
    // a crisp paper rustle: bumps of noise, with the odd crackle
    function rustle(strength, sec, at, lo) {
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
      play(buf, [filt('highpass', lo || 450), filt('peaking', 3200, 1), filt('lowpass', 9000)], at || 0, .55 * strength);
    }
    return {
      get on() { return on; },
      set on(v) { on = v; try { window.localStorage.setItem('tf.sound', v ? 'on' : 'off'); } catch (e) { /* fine */ } },
      rustle: rustle,
      // a loose sheet drawn across the one beneath: a long soft hiss that rises and falls
      slide: function (sec, at) {
        if (!ready()) return; sec = sec || .6;
        var buf = buffer(sec, function (d) {
          var brown = 0;
          for (var i = 0; i < d.length; i++) {
            var x = i / d.length, env = Math.pow(Math.sin(Math.PI * x), 1.6) * (0.8 + 0.2 * Math.sin(x * 40));
            var w = Math.random() * 2 - 1; brown = brown * .96 + w * .04;
            d[i] = (w * .35 + brown * 3) * env;
          }
        });
        play(buf, [filt('bandpass', 1800, .6), filt('lowpass', 6000)], at || 0, .45);
      },
      // the wrapper's paper bending as the cover is lifted
      cover: function (sec) { rustle(1.1, sec * .5, 0, 300); rustle(.7, sec * .35, sec * .45, 600); }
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
  /* "the twelfth of June", or the language's own "12 juin" */
  function dayMonth(p) { return LOCAL ? T.date(p.iso, { day: 'numeric', month: 'long' }) : 'the ' + ORD[p.d] + ' of ' + MONTHS[p.m - 1]; }
  /* "Saturday, the twelfth of June", or "samedi 12 juin" */
  function fullDay(p) { return LOCAL ? T.date(p.iso, { weekday: 'long', day: 'numeric', month: 'long' }) : DAYS[p.wd] + ', ' + dayMonth(p); }
  /* the plate's caption, as an engraver would letter it: "June the 12th, 2027", or "12 juin 2027" */
  function plateDay(p) { return LOCAL ? T.date(p.iso, { day: 'numeric', month: 'long', year: 'numeric' }) : MONTHS[p.m - 1] + ' ' + p.d + ', ' + p.y; }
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
  /* the town, from the venue's address: its last part that isn't a postcode or a country code */
  function town(addr) {
    var bits = String(addr || '').split(/[,\n]/).map(function (s) { return s.replace(/\b\d[\d\s-]{2,}\b/g, '').trim(); }).filter(function (s) { return s && s.length > 1 && !/^[A-Z]{2}$/.test(s); });
    if (!bits.length) return '';
    return bits.length > 1 ? bits[bits.length - 1].length > 2 ? bits[bits.length - 1] : bits[bits.length - 2] : bits[0];
  }

  var D = null, names = '', seatsMax = 6;

  /* a caption written into a plate: never longer than the space the engraver left */
  function fitCaption(node, max, size) {
    node.style.fontSize = size + 'px';
    try {
      var w = node.getComputedTextLength();
      if (w > max) node.style.fontSize = Math.max(30, Math.floor(size * max / w)) + 'px';
    } catch (e) { /* not laid out yet */ }
  }

  function render(d) {
    D = d;
    LOCAL = T.lang !== 'en';
    var p1 = txt(d.partner1), p2 = txt(d.partner2), day = parts(d.date);
    names = p1 && p2 ? p1 + ' & ' + p2 : p1 || p2;
    setAll('[data-edit="partner1"],[data-follow="partner1"]', p1);
    setAll('[data-edit="partner2"],[data-follow="partner2"]', p2);
    setAll('[data-follow-names]', names);
    $$('[data-text]').forEach(function (e) { e.textContent = txt(d[e.getAttribute('data-text')]); });
    setAll('[data-edit="venueName"],[data-follow="venueName"]', txt(d.venueName));
    setAll('[data-edit="venueAddress"],[data-follow="venueAddress"]', txt(d.venueAddress));
    $('[data-cover-town]').textContent = town(d.venueAddress) || '';

    if (day) {
      $('[data-cover-day]').textContent = fullDay(day);
      $('[data-cap-day]').textContent = plateDay(day);
      $('[data-dateline]').textContent = cap(fullDay(day));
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
    renderReply(d);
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

  function renderReply(d) {
    var by = parts(d.rsvpDeadline), byText = by ? dayMonth(by) : txt(d.rsvpDeadline);
    $('[data-reply-by]').textContent = byText ? T.t('Kindly reply by {date}', { date: byText }) : T.t('Kindly reply');
    $('[data-favour]').textContent = byText ? T.t('The favour of a reply is requested by {date}', { date: byText }) : T.t('The favour of a reply is requested');
    $('[data-cap-by]').textContent = by ? T.t('by {date}', { date: LOCAL ? T.date(by.iso, { day: 'numeric', month: 'long' }) : MONTHS[by.m - 1] + ' ' + by.d }) : '';
    var note = $('[data-note-for]');
    note.placeholder = names ? T.t('A line for {names}', { names: names }) : T.t('A line for the two of us');
  }

  /* the couple's names, as big as the wrapper allows: on one line, or one name above the other */
  function fitCover() {
    var h = $('.cover .names'), panel = $('.cover .panel'); if (!h || !panel) return;
    var room = panel.clientWidth - 16; if (room <= 0) return;
    var spans = $$('span', h);
    h.classList.remove('stacked'); h.style.setProperty('--fs', '100px');
    var one = spans.reduce(function (w, s) { var r = s.getBoundingClientRect(), cs = getComputedStyle(s); return w + r.width + parseFloat(cs.marginLeft) + parseFloat(cs.marginRight); }, 0);
    var fs = Math.floor(100 * room / Math.max(1, one));
    if (fs < 32) {
      h.classList.add('stacked');
      var widest = Math.max.apply(null, spans.map(function (s) { return s.getBoundingClientRect().width; }));
      fs = Math.floor(100 * room / Math.max(1, widest));
    }
    h.style.setProperty('--fs', Math.min(h.classList.contains('stacked') ? 52 : 60, fs) + 'px');
  }

  /* the printed border, at the wrapper's own scale */
  function fitBorder() {
    var c = $('.cover'), w = c.getBoundingClientRect().width; if (!w) return;
    c.style.setProperty('--bw', (w * 123 / 1170).toFixed(1) + 'px');
  }

  /* ------------------------------ the sheets ------------------------------ */
  var liv = $('.livraison'), stack = $('.stack'), cover = $('.cover'), all = $$('#sheets > .sh');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var sh = {}; all.forEach(function (p) { sh[p.classList[1] === 'plate-sh' ? p.classList[2] : p.classList[1]] = p; });
  var endSh = sh.white, ask = sh.ask, table = sh['table-sh'];
  var sheets = [], cur = 0, isOpen = false, answered = false, replying = true;
  var ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'];

  function idx(p) { return sheets.indexOf(p); }
  // before an answer, the guest can't go past the table (the thanks waits for the reply)
  function maxSheet() { return answered || !replying ? sheets.length - 1 : idx(table); }

  function deal() {
    var at = sheets[cur];
    stack.textContent = '';
    sheets.forEach(function (p, i) {
      // each sheet lies a touch askew, as loose plates do
      var r = ((i * 37) % 11 - 5) * .12, dx = ((i * 53) % 7 - 3) * .7;
      p.style.setProperty('--r', (i === 0 ? 0 : r) + 'deg'); p.style.setProperty('--dx', dx + 'px');
      if (!p._folio) { p._folio = el('p', 'folio'); }
      p.appendChild(p._folio); p._folio.textContent = ROMAN[i] || '';
      stack.appendChild(p);
    });
    // Made with Twofold, in the colophon of the last sheet
    var credit = document.getElementById('tf-credit'), last = sheets[sheets.length - 1], slot = last && $('.credit-slot', last);
    if (credit && slot) slot.appendChild(credit);
    cur = at ? Math.max(0, idx(at)) : 0;
    layout(true);
  }
  function layout(instant) {
    sheets.forEach(function (p, i) {
      p.style.zIndex = String(100 - i);
      if (instant) { p.style.transition = 'none'; requestAnimationFrame(function () { p.style.transition = ''; }); }
      p.classList.toggle('off', i < cur);
      p.classList.toggle('hide', i > cur + 2 || (i < cur - 1));
      p.style.transform = '';
    });
    if (isOpen) reached(sheets[cur]);
  }
  function reached(p) {
    if (!p) return;
    p.classList.add('seen');
    if (p.classList.contains('plate-sh') && p !== endSh) paint(p);
  }
  function go(to, instant) {
    to = Math.max(0, Math.min(maxSheet(), to)); if (to === cur) return;
    var fwd = to > cur;
    if (!instant && !still) tfSound.slide(.55);
    if (!instant && navigator.vibrate) setTimeout(function () { navigator.vibrate(5); }, 380);
    // a plate left early is finished
    if (sheets[cur] && sheets[cur].classList.contains('painting')) finish(sheets[cur]);
    var from = cur; cur = to;
    sheets.forEach(function (p, i) { if (i >= Math.min(from, to) - 1 && i <= Math.max(from, to) + 2) p.classList.remove('hide'); });
    requestAnimationFrame(function () { layout(!!instant || still); });
    if (!fwd && cur === 0) { /* back on the first sheet: the wrapper can be closed again with a swipe right */ }
  }
  function goSheet(p, instant) { if (p && idx(p) >= 0) go(idx(p), instant); }

  function openCover(instant) {
    if (isOpen) return; isOpen = true;
    liv.classList.remove('closed'); $('.table').classList.add('inside');
    if (instant || still) { liv.classList.add('open', 'opened'); layout(true); return; }
    tfSound.cover(1.3);
    liv.classList.add('lifting');
    setTimeout(function () { liv.classList.remove('lifting'); liv.classList.add('open'); }, 260);
    setTimeout(function () { liv.classList.add('opened'); }, 1650);
    setTimeout(function () { reached(sheets[cur]); }, 700);
    if (navigator.vibrate) setTimeout(function () { navigator.vibrate(10); }, 900);
  }
  function closeCover() {
    if (!isOpen) return; isOpen = false;
    liv.classList.remove('opened'); $('.table').classList.remove('inside');
    requestAnimationFrame(function () { liv.classList.remove('open'); });
    setTimeout(function () { if (!isOpen) liv.classList.add('closed'); }, 1400);
    tfSound.cover(1);
  }

  var EXEMPT = 'input, button, label, a, textarea, form, [contenteditable="true"], .tf-editable';
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-to], [data-next], [data-open]'); if (!b || b.closest('.tf-editable')) return;
    if (b.hasAttribute('data-open')) { e.stopPropagation(); return openCover(); }
    if (b.hasAttribute('data-next')) go(cur + 1); else goSheet(sh[b.getAttribute('data-to')]);
  });
  cover.addEventListener('click', function (e) { if (!e.target.closest(EXEMPT)) openCover(); });
  document.addEventListener('keydown', function (e) {
    if (e.target.closest('input, textarea, [contenteditable="true"]')) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { if (!isOpen) openCover(); else go(cur + 1); }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') { if (isOpen && cur === 0) closeCover(); else go(cur - 1); }
  });

  // the sheet follows the thumb: pulled left it slides off; pulled right, the last one comes back
  var drag = null, swallow = false;
  stack.addEventListener('pointerdown', function (e) {
    if (e.target.closest(EXEMPT) || !isOpen) return;
    drag = { x: e.clientX, y: e.clientY, t: performance.now(), w: stack.clientWidth, live: false };
  });
  window.addEventListener('pointermove', function (e) {
    if (!drag) return;
    var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!drag.live) {
      if (Math.abs(dx) < 10 || Math.abs(dx) < Math.abs(dy) * .8) return;
      if (dx < 0 && cur < maxSheet()) { drag.p = sheets[cur]; drag.fwd = true; var nx = sheets[cur + 1]; if (nx) nx.classList.remove('hide'); }
      else if (dx > 0 && cur > 0) { drag.p = sheets[cur - 1]; drag.fwd = false; drag.p.classList.remove('hide'); }
      else { drag = null; return; }
      drag.live = true; drag.p.classList.add('lift');
      try { stack.setPointerCapture(e.pointerId); } catch (_) { /* fine */ }
    }
    var W = drag.w, x = drag.fwd ? Math.min(0, dx) : Math.max(0, dx) - W * 1.18;
    var k = Math.max(0, Math.min(1, -x / (W * 1.18)));
    drag.k = k; drag.v = Math.abs(dx) / (performance.now() - drag.t);
    drag.p.style.transform = 'translate(' + x + 'px, ' + (-2 * k) + '%) rotate(' + (-8 * k) + 'deg)';
  });
  function end() {
    if (!drag) return;
    var d = drag; drag = null;
    if (!d.live) return;
    swallow = true; setTimeout(function () { swallow = false; }, 400);
    d.p.classList.remove('lift'); d.p.style.transform = '';
    var done = d.fwd ? (d.k > .3 || d.v > .6) : (d.k < .7 || d.v > .6);
    if (done) { if (sheets[cur] && sheets[cur].classList.contains('painting')) finish(sheets[cur]); cur += d.fwd ? 1 : -1; tfSound.slide(.4); }
    layout();
  }
  window.addEventListener('pointerup', end); window.addEventListener('pointercancel', end);
  // a swipe right on the first sheet closes the wrapper again
  stack.addEventListener('pointerdown', function (e) { if (!isOpen || cur !== 0 || e.target.closest(EXEMPT)) return; stack._x0 = e.clientX; });
  stack.addEventListener('pointerup', function (e) { if (stack._x0 != null && cur === 0 && e.clientX - stack._x0 > 90) closeCover(); stack._x0 = null; });

  // a tap on the outer edge of a sheet takes it off (or brings the last one back)
  stack.addEventListener('click', function (e) {
    if (swallow || e.target.closest(EXEMPT) || !isOpen) return;
    var r = stack.getBoundingClientRect(), x = (e.clientX - r.left) / r.width;
    if (x > .8) go(cur + 1); else if (x < .12) go(cur - 1);
  });

  /* ---- the plates: the bare proof is coloured wash by wash, then its caption is written.
     Only once the page shows (html.luma-loading lifted) and the guest has lifted the cover. */
  function shown(fn) {
    var root = document.documentElement;
    if (!root.classList.contains('luma-loading')) return fn();
    var mo = new MutationObserver(function () {
      if (root.classList.contains('luma-loading')) return;
      mo.disconnect(); fn();
    });
    mo.observe(root, { attributes: true, attributeFilter: ['class'] });
  }
  function decodeAll(root) {
    var imgs = $$('img', root).map(function (i) { return i.decode ? i.decode().catch(function () {}) : null; });
    var washes = $$('.wash', root).map(function (w) {
      var m = /url\('([^']+)'\)/.exec(w.getAttribute('style') || ''); if (!m) return null;
      var im = new Image(); im.src = m[1]; return im.decode ? im.decode().catch(function () {}) : null;
    });
    return Promise.all(imgs.concat(washes, document.fonts ? [document.fonts.ready] : []));
  }
  function finish(p) { p.classList.remove('painting'); p.classList.add('done'); }
  function paint(p, force) {
    if (p._painted && !force) return; p._painted = true;
    if (still) return finish(p);
    p.classList.remove('done', 'painting');
    decodeAll(p).then(function () {
      shown(function () {
        if (p.classList.contains('done')) return;
        void p.offsetWidth; p.classList.add('painting');
        setTimeout(function () { if (p.classList.contains('painting')) finish(p); }, 7200);
      });
    });
  }
  function fitCaptions() {
    var cn = $('[data-cap-names]'); if (cn) fitCaption(cn, 330, 66);
    var cd = $('[data-cap-day]'); if (cd) fitCaption(cd, 240, 50);
    var ca = $('[data-cap-ask]'); if (ca) fitCaption(ca, 420, 62);
    var cb = $('[data-cap-by]'); if (cb) fitCaption(cb, 290, 52);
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

  function oops(msg, onAsk) {
    $('#rsvp-error').textContent = msg;
    $('[data-err]').textContent = msg;
    if (onAsk) goSheet(ask);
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
    var guest = $('[data-guest]', endSh);
    guest.textContent = who || T.t(yes ? 'dear friend' : 'all the same');
    fitCaption(guest, 360, 72);
    fitCaption($('[data-thanks-word]', endSh), 380, 64);
    $('[data-head]', endSh).textContent = T.t(yes ? 'Received with Joy' : 'With Our Love');
    $('[data-thanks]', endSh).textContent = T.t(yes ? 'We cannot wait to celebrate with you.' : 'We shall miss you, and thank you for letting us know.');
    $('[data-kept]', endSh).textContent = !yes ? '' : count === 1 ? T.t('A seat is kept for you.')
      : T.t('{n} seats are kept.', { n: LOCAL ? String(count) : cap(WORDS[count - 1] || String(count)) });
    $('[data-ics]', endSh).style.display = yes && calendar() ? '' : 'none';
    answered = true;
    goSheet(endSh);
    setTimeout(function () { paint(endSh, true); }, still ? 0 : 650);
    if (navigator.vibrate) navigator.vibrate([8, 60, 8]);
  }
  $('[data-change]').addEventListener('click', function () { answered = false; goSheet(ask); });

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

  // the planner's preview opens straight onto the title sheet (luma-bridge clicks this with ?quiet=1)
  $('[data-skip-intro]').addEventListener('click', function () {
    openCover(true);
    sheets.forEach(function (p) { if (p.classList.contains('plate-sh') && p !== endSh) { p._painted = true; finish(p); } });
    goSheet(sh.title, true);
  });

  $$('.seq, .tseq, .under').forEach(function (q) { [].forEach.call(q.children, function (c, i) { c.style.setProperty('--i', i); }); });

  window.lumaBoot.then(function (d) {
    if (!d) return;
    render(d);
    var editing = /[?&]edit=1(&|$)/.test(window.location.search);
    replying = d.rsvpOpen !== false;
    // a sheet with nothing on it is left out (in the planner the couple can still write on it)
    var hasDay = $('[data-order]').children.length > 0;
    var hasKnow = $('[data-know]').children.length > 0 || !blank(d.dressCode) || !blank(d.dressCodeNote);
    if (blank(d.dressCode) && blank(d.dressCodeNote) && !editing) $('[data-dress]').hidden = true;
    sheets = all.filter(function (p) {
      if (p === sh.day) return hasDay;
      if (p === sh['know-sh']) return hasKnow || editing;
      if (p === sh.red || p === ask || p === table || p === endSh) return replying;
      return true;
    });
    if (!replying) $$('[data-reply-link]').forEach(function (b) { b.hidden = true; });
    // the bridge writes the guest's own name (from their personal link) into the form
    var pre = el('input'); pre.type = 'hidden'; pre.name = 'guest_names'; form.appendChild(pre);
    // its own sections (registry, good to know) are sheets of this livraison instead
    var copy = {}; Object.keys(d).forEach(function (k) { copy[k] = d[k]; });
    copy.goodToKnow = null; copy.registry = null;
    window.lumaAfterRender(copy);
    var guest = pre.value.trim(); form.removeChild(pre);
    if (guest) {
      if (!nameIn.value) nameIn.value = guest;
      $('[data-for]').textContent = T.t('for {name}', { name: guest });
    }
    setSeats(1);
    deal();
    var refit = function () { fitBorder(); fitCover(); };
    refit(); window.addEventListener('resize', refit);
    shown(function () { refit(); fitCaptions(); if (document.fonts) document.fonts.ready.then(function () { refit(); fitCaptions(); }); });
  });
})();
