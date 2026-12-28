/* ============================================================
   KIT: the plumbing behind the designs that draw themselves
   ------------------------------------------------------------
   Nothing here can be seen. It hands a design the couple's details, waits for
   the page to show before an opening starts, lays real letters on a picture in
   perspective, writes the calendar file, and sends the reply. How each of
   those looks is the design's own business. Load it after luma-bridge.js.
   ============================================================ */
(function () {
'use strict';
var root = document.documentElement, q = new URLSearchParams(location.search), K = window.Kit = {};
K.RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); K.EDIT = q.get('edit') === '1'; K.QUIET = q.get('quiet') === '1';
var T = K.T = window.twofoldText || {
  lang: 'en',
  t: function (s, v) { return s.replace(/\{(\w+)\}/g, function (m, k) { return v && v[k] != null ? v[k] : m; }); },
  date: function (iso, o) { var p = iso.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString('en-US', o); }
};
var $ = K.$ = function (id) { return document.getElementById(id); };
var txt = K.txt = function (v) { return v == null ? '' : String(v).trim(); };
K.set = function (id, v) { var e = $(id); if (e) e.textContent = v; };
var make = K.make = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
K.up = function (s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; };
K.real = function (u) { return /^(https:|blob:)/.test(txt(u)); };
K.all = function (s, fn) { [].forEach.call(document.querySelectorAll(s), fn); };
K.off = function (id, empty) { $(id).classList.toggle('luma-empty', !!empty); };
K.clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };

/* ---------- the details every design prints, each from the element that asks for them ---------- */
K.facts = function (d) {
  var one = txt(d.partner1), two = txt(d.partner2), iso = /^\d{4}-\d{2}-\d{2}$/.test(txt(d.date)) ? txt(d.date) : '', whole = { day: 'numeric', month: 'long', year: 'numeric' }, venue = txt(d.venueName), address = txt(d.venueAddress), place = [venue, address].filter(Boolean).join(', '), by = txt(d.rsvpDeadline);
  document.title = T.t('{a} and {b}', { a: one, b: two }) + (iso ? ', ' + T.date(iso, whole) : '');
  K.all('[data-edit=partner1]', function (e) { e.textContent = one; }); K.all('[data-edit=partner2]', function (e) { e.textContent = two; });
  var f = {
    one: one, two: two, iso: iso, both: T.t('{a} and {b}', { a: one, b: two }), date: iso ? K.up(T.date(iso, whole)) : '', week: iso ? K.up(T.date(iso, { weekday: 'long' })) : '', day: iso ? String(+iso.slice(8)) : '', month: iso ? K.up(T.date(iso, { month: 'long' })) : '', year: iso.slice(0, 4),
    time: txt(d.time), venue: venue, address: address, place: place, dress: [txt(d.dressCode), txt(d.dressCodeNote)].filter(Boolean).join('. '), map: 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place),
    by: by ? T.t('Kindly reply by') + ' ' + (/^\d{4}-/.test(by) ? T.date(by, whole) : by) : '', photo: K.real(d.heroPhoto) ? d.heroPhoto : '',
    schedule: (Array.isArray(d.schedule) ? d.schedule : []).filter(function (s) { return s && (txt(s.title) || txt(s.time)); }), gallery: (Array.isArray(d.gallery) ? d.gallery : []).filter(function (g) { return g && K.real(g.photo); })
  };
  K.all('[data-fact]', function (e) { e.textContent = f[e.getAttribute('data-fact')] || ''; });
  var v = $('venueLink'), c = $('ics-link'); if (v) { v.href = f.map; v.hidden = !place; } if (c) { c.hidden = !iso; c.onclick = function (e) { e.preventDefault(); K.calendar(d); }; }
  return f;
};
K.calendar = function (d) {
  var pad = function (n) { return (n < 10 ? '0' : '') + n; }, p = txt(d.date).split('-'); if (p.length < 3) return;
  var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(txt(d.time)), h = m ? +m[1] : 15, ap = m ? (m[3] || '').toLowerCase() : ''; if (ap === 'p' && h < 12) h += 12; if (ap === 'a' && h === 12) h = 0;
  var a = new Date(+p[0], +p[1] - 1, +p[2], h, m ? +(m[2] || 0) : 0), f = function (x) { return x.getFullYear() + pad(x.getMonth() + 1) + pad(x.getDate()) + 'T' + pad(x.getHours()) + pad(x.getMinutes()) + '00'; }, esc = function (s) { return s.replace(/([,;\\])/g, '\\$1'); };
  var ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Twofold//Invitation//EN', 'BEGIN:VEVENT', 'UID:' + Date.now() + '@twofold', 'DTSTAMP:' + f(new Date()), 'DTSTART:' + f(a), 'DTEND:' + f(new Date(a.getTime() + 36e6)), 'SUMMARY:' + esc(T.t('{a} and {b}', { a: txt(d.partner1), b: txt(d.partner2) })), 'LOCATION:' + esc([txt(d.venueName), txt(d.venueAddress)].filter(Boolean).join(', ')), 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
  var l = make('a'); l.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar' })); l.download = 'wedding.ics'; document.body.appendChild(l); l.click(); l.remove();
};

/* ---------- writing on a picture ----------
   to: four corners (fractions of w and h), clockwise from top left, onto which a box of ew by eh is laid */
K.lay = function (el, to, w, h, ew, eh) {
  var A = [], i, r, c, k, s, m;
  [[0, 0], [ew, 0], [ew, eh], [0, eh]].forEach(function (p, n) { var x = to[n][0] * w, y = to[n][1] * h; A.push([p[0], p[1], 1, 0, 0, 0, -x * p[0], -x * p[1], x], [0, 0, 0, p[0], p[1], 1, -y * p[0], -y * p[1], y]); });
  for (i = 0; i < 8; i++) {
    m = i; for (r = i + 1; r < 8; r++) if (Math.abs(A[r][i]) > Math.abs(A[m][i])) m = r;
    s = A[i]; A[i] = A[m]; A[m] = s;
    for (r = 0; r < 8; r++) if (r !== i) { k = A[r][i] / A[i][i]; for (c = i; c < 9; c++) A[r][c] -= k * A[i][c]; }
  }
  m = A.map(function (r, n) { return r[8] / r[n]; });
  if (m.every(isFinite)) el.style.transform = 'matrix3d(' + [m[0], m[3], 0, m[6], m[1], m[4], 0, m[7], 0, 0, 1, 0, m[2], m[5], 0, 1].join(',') + ')';
};
/* a line that must stay on one row: smaller only when it has to be */
K.shrink = function (el, room, least) { el.style.fontSize = ''; var full = parseFloat(getComputedStyle(el).fontSize); if (el.scrollWidth > room) el.style.fontSize = Math.max(least || 12, full * room / el.scrollWidth) + 'px'; };
/* the picture fills the first screen: scenes = { tall: {ratio, …}, wide: {…} } */
K.cover = function (hero, plate, scenes, changed) {
  var W = hero.clientWidth, H = hero.clientHeight, now = W > H ? 'wide' : 'tall', c = scenes[now], w = Math.max(W, H * c.ratio), h = w / c.ratio;
  if (!W || !H) return null; plate.style.width = w + 'px'; plate.style.height = h + 'px';
  if (hero.getAttribute('data-shape') !== now) { hero.setAttribute('data-shape', now); if (changed) changed(now); }
  return { shape: now, scene: c, w: w, h: h };
};

/* ---------- the opening ----------
   Runs once guests can see the page (html.luma-loading is gone), never while
   their details load, and never on the closed or missing page. */
K.opening = function (first, settle) {
  /* the first picture is put in place at once: without this what the opening hides would fade out before their eyes */
  function open() { var still = document.createElement('style'); still.textContent = '*,*::before,*::after{transition:none!important}'; document.head.appendChild(still); first(); void document.body.offsetWidth; requestAnimationFrame(function () { requestAnimationFrame(function () { still.remove(); }); }); }
  if (K.RM || K.QUIET || K.EDIT) return settle(true);
  if (!root.classList.contains('luma-loading')) return open();
  var seen = new MutationObserver(function () { if (root.classList.contains('luma-loading')) return; seen.disconnect(); if ($('hero')) open(); });
  seen.observe(root, { attributes: true, attributeFilter: ['class'] });
};
/* a film over the still it ends on; done(true) when it can't play */
K.film = function (film, src, ms, started, done) {
  var began = false, over = false, timers = [];
  function finish(failed) { if (over) return; over = true; timers.forEach(clearTimeout); done(failed); }
  function on() { if (began) return; began = true; started();
    /* counted on the film's own clock: while a slow phone waits for more of it, the opening waits too (four seconds at most) */
    var last = -1, still = 0; (function tick() { if (over) return; var t = film.currentTime * 1000; if (film.ended || t >= ms) return finish(); still = t > last ? 0 : still + 50; last = t; if (still >= 4000) return finish(true); timers.push(setTimeout(tick, 50)); })();
  }
  film.src = src; var p = film.play(); if (p && p.then) p.then(on, function () { finish(true); }); else on();
  timers.push(setTimeout(function () { if (!began) finish(true); }, 3000)); return finish;
};

/* something that belongs at a moment of the film; clearInterval(what it returns) calls it off */
K.at = function (film, ms, fn) { var t = setInterval(function () { if (film.currentTime * 1000 < ms && !film.ended) return; clearInterval(t); fn(); }, 50); return t; };

/* ---------- where the guest is ---------- */
K.sections = function () {
  var out = [].map.call(document.querySelectorAll('[data-name]'), function (e) { return [e, e.getAttribute('data-name')]; }); [['tf-know', 'Good to know'], ['luma-registry', 'Our registry']].forEach(function (x) { if ($(x[0])) out.push([$(x[0]), x[1]]); });
  return out.filter(function (x) { return x[0].offsetHeight > 0; }).sort(function (a, b) { return a[0].compareDocumentPosition(b[0]) & 4 ? -1 : 1; });
};
K.go = function (section, above) { var h = section.querySelector('h2') || section; scrollTo({ top: (h.offsetHeight ? h : section).getBoundingClientRect().top + scrollY - (above || 90), behavior: K.RM ? 'auto' : 'smooth' }); };
/* a list of sections that opens from a button: item(section, name, i) makes each link */
K.menu = function (button, panel, item, above) {
  function show(yes) {
    if (panel.hidden === !yes) return; panel.textContent = '';
    if (yes) K.sections().forEach(function (x, i) { var a = item(T.t(x[1]), i); a.href = '#' + x[0].id; a.addEventListener('click', function (e) { e.preventDefault(); show(false); K.go(x[0], above); }); panel.appendChild(a); });
    panel.hidden = !yes; button.setAttribute('aria-expanded', String(yes));
  }
  button.addEventListener('click', function () { show(panel.hidden); }); document.addEventListener('click', function (e) { if (!panel.contains(e.target) && !button.contains(e.target)) show(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) { show(false); button.focus(); } }); return show;
};
/* fn(y, height) on every scroll, once a frame */
K.onScroll = function (fn) { var asked = false; addEventListener('scroll', function () { if (asked) return; asked = true; requestAnimationFrame(function () { asked = false; fn(scrollY, innerHeight); }); }, { passive: true }); };
K.onResize = function (fn) { var was = innerWidth, wait; addEventListener('resize', function () { if (innerWidth === was && innerHeight < innerWidth) return; was = innerWidth; clearTimeout(wait); wait = setTimeout(fn, 120); }); addEventListener('load', fn); };
K.reveal = function (sel) {
  if (K.RM || K.EDIT || !('IntersectionObserver' in window)) return; document.body.classList.add('js');
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); e.target.classList.add('in'); } }); }, { threshold: .16 }); K.all(sel, function (e) { io.observe(e); });
};
K.near = function (el, fn, margin) { if (!('IntersectionObserver' in window)) return fn(); new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { o.disconnect(); fn(); } }, { rootMargin: margin || '900px' }).observe(el); };

/* ---------- a photograph, large ---------- */
K.look = function (g, from) {
  var b = $('lightbox'); if (!b) { b = make('div'); b.id = 'lightbox'; b.setAttribute('role', 'dialog'); b.setAttribute('aria-modal', 'true'); b.setAttribute('aria-label', T.t('Photograph')); document.body.appendChild(b); }
  b.textContent = ''; var x = make('button', '', T.t('Close') + ' ×'), i = make('img'), p = make('p', '', txt(g.caption)); x.type = 'button'; i.src = g.photo; i.alt = txt(g.caption); [x, i, p].forEach(function (e) { b.appendChild(e); });
  function hide() { b.classList.remove('open'); document.body.style.overflow = ''; document.removeEventListener('keydown', key); if (from) from.focus(); } function key(e) { if (e.key === 'Escape') hide(); if (e.key === 'Tab') { e.preventDefault(); x.focus(); } }
  x.onclick = hide; b.onclick = function (e) { if (e.target === b) hide(); }; document.addEventListener('keydown', key); b.classList.add('open'); document.body.style.overflow = 'hidden'; x.focus();
};

/* ---------- the reply ----------
   The design shows whatever it likes; the real fields underneath follow, so the
   bridge, keyboards and screen readers keep working.
     o.change(R)          something was chosen: draw it
     o.undecided          what to say when nothing was chosen yet
     o.done(name, yes)    it was sent */
K.reply = function (o) {
  var form = $('rsvp-form'), count = $('rsvp-guest-count'), others = $('others'), plus = $('rsvp-plusone-name'), who = $('rsvpName'), written = [], sent = false, R = { said: '', form: form };
  R.name = function () { return who.value.trim(); }; R.most = function () { return Math.max(1, count.options.length); }; R.many = function () { return R.said === 'no' ? 1 : Math.max(1, count.selectedIndex + 1); };
  R.party = function () { return [R.name()].concat(written.slice(0, R.many() - 1)); };
  R.bring = function (n) { count.selectedIndex = K.clamp(n, 1, R.most()) - 1; count.dispatchEvent(new Event('change', { bubbles: true })); };
  R.answer = function (what) { R.said = what; K.set('rsvp-error', ''); if (what) { var r = form.querySelector('[name="attending"][value="' + what + '"]'); r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); } R.draw(); };
  R.draw = function () {
    var n = R.many(); form.classList.toggle('undecided', !R.said); form.classList.toggle('yes', R.said === 'yes'); form.classList.toggle('no', R.said === 'no'); form.classList.toggle('alone', R.most() < 2);
    while (others.children.length < n - 1) (function (k) { var i = make('input'); i.type = 'text'; i.maxLength = 60; i.autocomplete = 'off'; i.placeholder = T.t('Name of your guest'); i.setAttribute('aria-label', i.placeholder); i.value = written[k] || ''; i.addEventListener('input', function () { written[k] = i.value; R.draw(); }); others.appendChild(i); })(others.children.length);
    while (others.children.length > n - 1) others.lastChild.remove();
    plus.value = R.said === 'no' ? '' : written.slice(0, n - 1).map(txt).filter(Boolean).join(', '); o.change(R);
  };
  who.addEventListener('input', function () { K.set('rsvp-error', ''); R.draw(); }); count.addEventListener('change', R.draw); new MutationObserver(R.draw).observe(count, { childList: true });
  form.addEventListener('submit', function (e) {
    e.preventDefault(); if (sent) return; var name = R.name();
    if (!name) { K.set('rsvp-error', T.t('Please add your name so we know who is replying.')); who.focus(); return; }
    if (!R.said) { K.set('rsvp-error', T.t(o.undecided)); return; }
    sent = true; R.draw();
    /* LUMA: the reply goes to /api/rsvp (luma-bridge.js answers this POST): read the answers before
       the fields are disabled, and wait for it, so a guest is never told it was sent when it wasn't. */
    var answers = new URLSearchParams(new FormData(form)).toString(), yes = R.said === 'yes', fields = form.querySelectorAll('input, textarea, button, select'); K.set('rsvp-error', '');
    [].forEach.call(fields, function (f) { f.disabled = true; }); form.classList.add('sending');
    function failed(m) { sent = false; form.classList.remove('sending'); [].forEach.call(fields, function (f) { f.disabled = false; }); R.draw(); K.set('rsvp-error', m || T.t("That didn't send. Please try again.")); }
    fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: answers })
      .then(function (res) { if (!res.ok) return res.json().then(function (b) { failed(b && b.error); }, function () { failed(); }); form.classList.remove('sending'); o.done(name, yes, R); }).catch(function () { failed(); });
  });
  return R;
};

/* ---------- start: go(details) once they are here and the page is read ---------- */
K.start = function (go) {
  window.lumaBoot.then(function (d) {
    if (!d) return;
    function on() { go(d); if (typeof window.lumaAfterRender === 'function') window.lumaAfterRender(d); if (K.after) K.after(); if (document.fonts && document.fonts.ready && K.after) document.fonts.ready.then(K.after); }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', on); else on();
  });
};
})();
