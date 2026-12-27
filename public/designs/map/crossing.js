/* ============================================================
   THE CROSSING
   ------------------------------------------------------------
   A captain's desk by lamplight. The lantern catches, a compass opens, and
   the couple's names are written across the chart (the film is a Blender
   render; the names are real letters laid on it in the same perspective).
   Below, the evening is a passage on the chart, and a guest answers by
   pressing a seal on a letter. The bridge gives the couple's details
   (window.lumaBoot) and sends the reply.
   ============================================================ */
(function () {
'use strict';
var root = document.documentElement, q = new URLSearchParams(location.search);
var RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches), EDIT = q.get('edit') === '1', QUIET = q.get('quiet') === '1';
var T = window.twofoldText || {
  lang: 'en',
  t: function (s, v) { return s.replace(/\{(\w+)\}/g, function (m, k) { return v && v[k] != null ? v[k] : m; }); },
  date: function (iso, o) { var p = iso.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString('en-US', o); }
};
var D = {}, body = document.body;
function $(id) { return document.getElementById(id); }
function txt(v) { return v == null ? '' : String(v).trim(); }
function set(id, v) { var e = $(id); if (e) e.textContent = v; }
function pad(n) { return (n < 10 ? '0' : '') + n; }
function up(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
function make(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
function real(u) { return /^(https:|blob:)/.test(txt(u)); }
function all(s, fn) { [].forEach.call(document.querySelectorAll(s), fn); }
function off(id, empty) { $(id).classList.toggle('luma-empty', !!empty); }

/* ---------- the couple's details ---------- */
function render() {
  var d = D, one = txt(d.partner1), two = txt(d.partner2), iso = /^\d{4}-\d{2}-\d{2}$/.test(txt(d.date)) ? txt(d.date) : '', venue = txt(d.venueName), address = txt(d.venueAddress);
  var town = address.split(',').map(function (s) { return s.trim(); }).filter(Boolean).pop() || '', from = txt(d.fromPlace), to = txt(d.toPlace) || venue || town, whole = { day: 'numeric', month: 'long', year: 'numeric' };
  document.title = T.t('{a} and {b}', { a: one, b: two }) + (iso ? ', ' + T.date(iso, whole) : '');
  document.querySelector('[data-edit=partner1]').textContent = one; document.querySelector('[data-edit=partner2]').textContent = two;
  set('chartTitle', txt(d.chartTitle)); set('when', iso ? up(T.date(iso, whole)) : ''); set('fromPlace', from); set('toPlace', to);
  set('passageTo', from && to ? T.t('{from} to {to}', { from: '\u0001', to: '\u0002' }).replace(/^[\s\S]*\u0001|\u0002[\s\S]*$/g, '') : '');

  set('storyHeadline', txt(d.storyHeadline)); set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2));
  $('couple').hidden = !real(d.heroPhoto); if (real(d.heroPhoto)) $('couple').firstChild.src = d.heroPhoto;
  off('beginning', !txt(d.story1) && !txt(d.story2) && !txt(d.storyHeadline) && !real(d.heroPhoto));

  set('dWeek', iso ? up(T.date(iso, { weekday: 'long' })) : ''); set('dNum', iso ? String(+iso.slice(8)) : ''); set('dMonth', iso ? up(T.date(iso, { month: 'long' })) + ' ' + iso.slice(0, 4) : '');
  set('dTime', txt(d.time)); set('dVenue', venue); set('dAddr', address); set('dDress', [txt(d.dressCode), txt(d.dressCodeNote)].filter(Boolean).join('. '));
  var place = [venue, address].filter(Boolean).join(', '); $('venueLink').href = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place); $('venueLink').hidden = !place;

  set('scheduleHeading', txt(d.scheduleHeading) || 'The day, as a passage.'); set('scheduleLede', txt(d.scheduleLede));
  var list = $('tlItems'), stops = (Array.isArray(d.schedule) ? d.schedule : []).filter(function (s) { return s && (txt(s.title) || txt(s.time)); }); list.textContent = ''; off('schedule', !stops.length);
  stops.forEach(function (s, i) {
    var li = make('li', 'rise'); li.appendChild(make('i')); if (txt(s.time)) li.appendChild(make('b', '', txt(s.time))); li.appendChild(make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(make('small', '', txt(s.venue)));
    if (real(s.photo)) li.appendChild(pinned(s.photo, txt(s.title), i)); list.appendChild(li);
  });

  set('galleryHeading', txt(d.galleryHeading) || 'A few of ours.'); var run = $('run'), photos = (Array.isArray(d.gallery) ? d.gallery : []).filter(function (g) { return g && real(g.photo); }); run.textContent = ''; off('gallery', !photos.length);
  photos.forEach(function (g, i) { var b = make('button', 'rise'); b.type = 'button'; b.appendChild(pinned(g.photo, txt(g.caption) || T.t('A photograph of the two of you'), i)); b.addEventListener('click', function () { show(g, b); }); run.appendChild(b); });

  set('rsvpBy', txt(d.rsvpDeadline) ? T.t('Kindly reply by') + ' ' + (/^\d{4}-/.test(txt(d.rsvpDeadline)) ? T.date(txt(d.rsvpDeadline), whole) : txt(d.rsvpDeadline)) : '');
  set('footNames', T.t('{a} and {b}', { a: one, b: two }));
}
function pinned(src, alt, i) { var f = make('span', 'pinned'), m = make('img'); f.style.display = 'block'; f.style.setProperty('--r', [-1.8, 1.5, -.8, 2][i % 4] + 'deg'); m.src = src; m.alt = alt; m.loading = 'lazy'; f.appendChild(m); return f; }

/* ---------- writing on the picture ----------
   Where the chart's open sea lands in each render (desk-<shape>.json), so
   real letters lie on it as if they had been there when it was taken. */
var SEA = {
  tall: { ratio: 9 / 16, at: [[.10652, .31672], [.95792, .31915], [1.06396, .44414], [.00375, .44447]] },
  wide: { ratio: 16 / 9, at: [[.31239, .23082], [.66978, .22072], [.72292, .39044], [.27235, .41209]] }
}, LETTER = [[.1125, .5743], [.8875, .5743], [.9231, .7425], [.0769, .7425]], shape = '';
function lay(el, to, w, h, ew, eh) {
  var A = [], i, r, c, k, s;
  [[0, 0], [ew, 0], [ew, eh], [0, eh]].forEach(function (p, n) { var x = to[n][0] * w, y = to[n][1] * h; A.push([p[0], p[1], 1, 0, 0, 0, -x * p[0], -x * p[1], x], [0, 0, 0, p[0], p[1], 1, -y * p[0], -y * p[1], y]); });
  for (i = 0; i < 8; i++) {
    var m = i; for (r = i + 1; r < 8; r++) if (Math.abs(A[r][i]) > Math.abs(A[m][i])) m = r;
    s = A[i]; A[i] = A[m]; A[m] = s;
    for (r = 0; r < 8; r++) if (r !== i) { k = A[r][i] / A[i][i]; for (c = i; c < 9; c++) A[r][c] -= k * A[i][c]; }
  }
  m = A.map(function (r, n) { return r[8] / r[n]; });
  if (m.every(isFinite)) el.style.transform = 'matrix3d(' + [m[0], m[3], 0, m[6], m[1], m[4], 0, m[7], 0, 0, 1, 0, m[2], m[5], 0, 1].join(',') + ')';
}
function shrink(el, room, full, least) { el.style.fontSize = ''; if (el.scrollWidth > room) el.style.fontSize = Math.max(least, full * room / el.scrollWidth) + 'px'; }
function fit() {
  var hero = $('hero'), W = hero.clientWidth, H = hero.clientHeight; if (!W || !H) return;
  var now = W > H ? 'wide' : 'tall', c = SEA[now], w = Math.max(W, H * c.ratio), h = w / c.ratio, plate = $('plate');
  if (now !== shape) { shape = now; root.setAttribute('data-desk', now); $('deskStill').src = 'assets/desk-' + now + '.webp'; }
  plate.style.width = w + 'px'; plate.style.height = h + 'px'; lay($('ink'), c.at, w, h, 1000, 390);
  shrink(document.querySelector('.nm'), 780, 178, 54); all('.ink p', function (p) { shrink(p, 780, parseFloat(getComputedStyle(p).fontSize), 26); });
  var L = $('letter'); if (L.clientWidth) lay($('hand'), LETTER, L.clientWidth, L.clientHeight, 600, 150);
}

/* ---------- the opening ---------- */
var film = $('deskFilm'), timers = [], over = false;
function settle() {
  if (over) return; over = true; timers.forEach(clearTimeout); body.classList.add('writing', 'settled'); body.classList.remove('opening'); body.style.overflow = '';
  setTimeout(function () { try { film.pause(); } catch (e) {} film.hidden = true; }, 900); setTimeout(function () { body.classList.remove('writing'); }, 3400);
}
function open() {
  if (over) return; fit(); body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); $('deskStill').style.visibility = 'hidden'; var began = false;
  function on() { if (began) return; began = true; timers.push(setTimeout(settle, 3700)); }
  function no() { if (began) return; began = true; $('deskStill').style.visibility = ''; settle(); }          // a film that can't play: the desk as it stands
  film.addEventListener('playing', function () { $('deskStill').style.visibility = ''; }, { once: true });
  film.src = 'assets/desk-' + shape + '.mp4'; var p = film.play(); if (p && p.then) p.then(on, no); else on(); timers.push(setTimeout(no, 3000));
}
$('introSkip').addEventListener('click', settle);
function begin() {
  if (RM || QUIET || EDIT) return settle();
  if (!root.classList.contains('luma-loading')) return open();
  /* start once guests can see the page, not while their details load */
  var seen = new MutationObserver(function () { if (root.classList.contains('luma-loading')) return; seen.disconnect(); if ($('hero')) open(); });
  seen.observe(root, { attributes: true, attributeFilter: ['class'] });
}

/* ---------- the compass: a bearing for every section ---------- */
var bearing = $('bearing'), compass = $('compass'), courses = $('courses'), WINDS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], turn = 0, asked = false;
function sections() {
  var out = [].map.call(document.querySelectorAll('[data-name]'), function (e) { return [e, e.getAttribute('data-name')]; }); [['tf-know', 'Good to know'], ['luma-registry', 'Our registry']].forEach(function (x) { if ($(x[0])) out.push([$(x[0]), x[1]]); });
  return out.filter(function (x) { return x[0].offsetHeight > 0; }).sort(function (a, b) { return a[0].compareDocumentPosition(b[0]) & 4 ? -1 : 1; });
}
function follow() {
  asked = false; var vh = innerHeight, on = scrollY > vh * .6, here = -1, s = sections(); bearing.classList.toggle('up', on); if (!on) unroll(false);
  s.forEach(function (x, i) { if (x[0].getBoundingClientRect().top < vh * .5) here = i; }); set('heading', here < 0 ? '' : T.t(s[here][1]));
  var to = (here < 0 ? 7 : here % 8) * 45, by = ((to - turn) % 360 + 540) % 360 - 180; if (by) { turn += by; compass.firstElementChild.style.setProperty('--to', turn + 'deg'); }
  sail();
}
function unroll(yes) {
  if (courses.hidden === !yes) return; courses.textContent = '';
  if (yes) sections().forEach(function (x, i) { var a = make('a'); a.href = '#' + x[0].id; a.appendChild(make('b', '', WINDS[i % 8])); a.appendChild(document.createTextNode(T.t(x[1]))); a.addEventListener('click', function (e) { e.preventDefault(); unroll(false); var h = x[0].querySelector('h2') || x[0]; scrollTo({ top: (h.offsetHeight ? h : x[0]).getBoundingClientRect().top + scrollY - 96, behavior: RM ? 'auto' : 'smooth' }); }); courses.appendChild(a); });
  courses.hidden = !yes; compass.setAttribute('aria-expanded', String(yes));
}
compass.addEventListener('click', function () { unroll(courses.hidden); }); document.addEventListener('click', function (e) { if (!bearing.contains(e.target)) unroll(false); });

/* ---------- the passage: a course laid through every moment ---------- */
var course = $('course'), wake = $('wake'), long = 0;
function plot() {
  var box = $('track').getBoundingClientRect(), p = [].map.call(document.querySelectorAll('#tlItems li>i'), function (i) { var r = i.getBoundingClientRect(), li = i.parentNode, m = /matrix\(.*, ([-\d.]+)\)/.exec(getComputedStyle(li).transform); return [r.left + r.width / 2 - box.left, r.top + r.height / 2 - box.top - (m ? +m[1] : 0)]; });
  if (p.length < 2 || !box.width) { course.removeAttribute('d'); return; }
  var s = 'M' + p[0]; for (var i = 1; i < p.length; i++) { var a = p[i - 1], b = p[i], x = b[0] - a[0], c = x > 0 ? [a[0], b[1], a[0] + x * .35, b[1]] : [a[0] + x * .65, a[1], b[0], a[1]]; s += ' C' + c.concat(b).map(function (n) { return n.toFixed(1); }).join(' '); }
  course.setAttribute('d', s); wake.setAttribute('d', s); long = wake.getTotalLength ? wake.getTotalLength() : 0; wake.style.setProperty('--len', long); sail();
}
function sail() { if (!long) return; var r = $('track').getBoundingClientRect(), p = RM || EDIT ? 1 : Math.max(0, Math.min(1, (innerHeight * .66 - r.top) / r.height)); wake.style.setProperty('--off', long * (1 - p)); }

/* ---------- photographs, calendar ---------- */
var box = $('lightbox'), last = null;
function show(g, from) { last = from; $('lbImg').src = g.photo; $('lbImg').alt = txt(g.caption); set('lbCap', txt(g.caption)); box.classList.add('open'); body.style.overflow = 'hidden'; $('lbClose').focus(); }
function hide() { box.classList.remove('open'); body.style.overflow = ''; if (last) last.focus(); }
$('lbClose').addEventListener('click', hide); box.addEventListener('click', function (e) { if (e.target === box) hide(); });
document.addEventListener('keydown', function (e) { if (e.key !== 'Escape') return; if (box.classList.contains('open')) hide(); else if (!courses.hidden) { unroll(false); compass.focus(); } });
$('ics-link').addEventListener('click', function (e) {
  e.preventDefault(); var p = txt(D.date).split('-'); if (p.length < 3) return; var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(txt(D.time)), h = m ? +m[1] : 15, ap = m ? (m[3] || '').toLowerCase() : ''; if (ap === 'p' && h < 12) h += 12; if (ap === 'a' && h === 12) h = 0;
  var a = new Date(+p[0], +p[1] - 1, +p[2], h, m ? +(m[2] || 0) : 0), f = function (x) { return x.getFullYear() + pad(x.getMonth() + 1) + pad(x.getDate()) + 'T' + pad(x.getHours()) + pad(x.getMinutes()) + '00'; }, esc = function (s) { return s.replace(/([,;\\])/g, '\\$1'); };
  var ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Twofold//The Crossing//EN', 'BEGIN:VEVENT', 'UID:' + Date.now() + '@twofold', 'DTSTAMP:' + f(new Date()), 'DTSTART:' + f(a), 'DTEND:' + f(new Date(a.getTime() + 36e6)), 'SUMMARY:' + esc(T.t('{a} and {b}', { a: txt(D.partner1), b: txt(D.partner2) })), 'LOCATION:' + esc([txt(D.venueName), txt(D.venueAddress)].filter(Boolean).join(', ')), 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
  var l = make('a'); l.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar' })); l.download = 'wedding.ics'; body.appendChild(l); l.click(); l.remove();
});

/* ---------- the reply ----------
   The guest's name is written on a letter; pressing the stamp into the wax is
   the yes, staying ashore is the no. The real fields underneath follow. */
var form = $('rsvp-form'), letter = $('letter'), press = $('sealFilm'), count = $('rsvp-guest-count'), scale = $('scale'), others = $('others'), said = '', sent = false, written = [], pressing = 0;
function many() { return Math.max(1, count.selectedIndex + 1); }
function names() { $('rsvp-plusone-name').value = said === 'no' ? '' : [].map.call(others.children, function (i, n) { written[n] = i.value; return i.value.trim(); }).filter(Boolean).join(', '); }
function crew() {
  var n = many(), most = Math.max(1, count.options.length), i;
  if (scale.children.length !== most) { scale.textContent = ''; for (i = 1; i <= most; i++) (function (k) { var b = make('button', '', String(k)); b.type = 'button'; b.setAttribute('role', 'radio'); b.addEventListener('click', function () { count.selectedIndex = k - 1; count.dispatchEvent(new Event('change', { bubbles: true })); crew(); }); scale.appendChild(b); })(i); }
  [].forEach.call(scale.children, function (b, k) { b.classList.toggle('on', k < n); b.setAttribute('aria-checked', String(k === n - 1)); });
  while (others.children.length < n - 1) { var o = make('input'); o.type = 'text'; o.maxLength = 60; o.autocomplete = 'off'; o.placeholder = T.t('Name of your guest'); o.setAttribute('aria-label', o.placeholder); o.value = written[others.children.length] || ''; o.addEventListener('input', names); others.appendChild(o); }
  while (others.children.length > n - 1) others.lastChild.remove();
  $('crew').classList.toggle('one', most < 2 || said === 'no'); names();
}
function hand() { var b = $('hand').firstChild; b.textContent = $('rsvpName').value.trim(); b.style.fontSize = ''; if (b.scrollWidth > 540) b.style.fontSize = Math.max(24, 66 * 540 / b.scrollWidth) + 'px'; }
function reply() {
  form.classList.toggle('undecided', !said); form.classList.toggle('sealed', said === 'yes'); form.classList.toggle('folded', said === 'no');
  var s = T.t(said === 'yes' ? 'Sealed. You are coming.' : said === 'no' ? 'With regret' : 'Press your seal to say yes'); set('say', s); letter.setAttribute('aria-label', s); letter.setAttribute('aria-pressed', String(said === 'yes'));
  set('ashore', T.t(said ? 'Change your reply' : 'I must stay ashore')); set('rsvpSubmit', T.t(said === 'no' ? 'Send my regrets' : 'Send the letter')); crew();
}
function answer(what) {
  said = what; set('rsvp-error', ''); clearTimeout(pressing); form.classList.remove('pressing');
  if (what) { var r = form.querySelector('[name="attending"][value="' + what + '"]'); r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); }
  if (what === 'yes' && !RM) { var end = function () { form.classList.remove('pressing'); }; press.currentTime = 0; var p = press.play(); if (p && p.then) p.then(function () { form.classList.add('pressing'); pressing = setTimeout(end, 2260); if (navigator.vibrate) setTimeout(function () { try { navigator.vibrate(18); } catch (e) {} }, 640); }, end); }
  reply();
}
letter.addEventListener('click', function () { if (said !== 'yes') answer('yes'); }); $('ashore').addEventListener('click', function () { answer(said ? '' : 'no'); });
$('rsvpName').addEventListener('input', function () { hand(); set('rsvp-error', ''); }); count.addEventListener('change', crew); new MutationObserver(crew).observe(count, { childList: true });
if ('IntersectionObserver' in window) new IntersectionObserver(function (es, o) { if (!es[0].isIntersecting) return; o.disconnect(); press.src = 'assets/seal.mp4'; press.preload = 'auto'; crew(); fit(); hand(); }, { rootMargin: '900px' }).observe(form); else press.src = 'assets/seal.mp4';
form.addEventListener('submit', function (e) {
  e.preventDefault(); if (sent) return; var name = $('rsvpName').value.trim();
  if (!name) { set('rsvp-error', T.t('Please add your name so we know who is replying.')); $('rsvpName').focus(); return; }
  if (!said) { set('rsvp-error', T.t('Press your seal first, or stay ashore.')); return; }
  sent = true; names();
  /* LUMA: the reply goes to /api/rsvp (luma-bridge.js answers this POST): read
     the answers before the fields are disabled, and wait for it, so a guest is
     never told it was sent when it wasn't. */
  var answers = new URLSearchParams(new FormData(form)).toString(), yes = said === 'yes', fields = form.querySelectorAll('input, textarea, button, select'); set('rsvp-error', '');
  [].forEach.call(fields, function (f) { f.disabled = true; }); form.classList.add('sending');
  function failed(m) { sent = false; form.classList.remove('sending'); [].forEach.call(fields, function (f) { f.disabled = false; }); set('rsvp-error', m || T.t("That didn't send. Please try again.")); }
  fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: answers })
    .then(function (res) { if (!res.ok) return res.json().then(function (b) { failed(b && b.error); }, function () { failed(); }); away(name, yes); }).catch(function () { failed(); });
});
function away(name, yes) {
  $('goneName').setAttribute('data-tf-own', ''); set('goneName', name); set('goneSay', T.t(yes ? 'Your letter is on its way. Welcome aboard.' : 'Your letter is on its way. You will be missed.'));
  letter.disabled = true; letter.classList.add('away2'); $('gone').hidden = false; $('gone').parentNode.insertBefore(letter, $('gone')); if (yes) letter.parentNode.classList.add('sealed'); else letter.parentNode.classList.add('folded'); form.hidden = true;
  fit(); letter.scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); follow();
}
reply();

/* ---------- start ---------- */
addEventListener('scroll', function () { if (!asked) { asked = true; requestAnimationFrame(follow); } }, { passive: true });
var wasW = innerWidth, wait; function measure() { fit(); plot(); follow(); }
addEventListener('resize', function () { if (innerWidth === wasW && innerHeight < innerWidth) return; wasW = innerWidth; clearTimeout(wait); wait = setTimeout(measure, 120); }); addEventListener('load', measure);
window.lumaBoot.then(function (d) {
  if (!d) return;
  function go() {
    D = d; render(); reply(); begin();
    if (typeof window.lumaAfterRender === 'function') window.lumaAfterRender(d);
    hand(); measure(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
    if (!(RM || EDIT) && 'IntersectionObserver' in window) { body.classList.add('js'); var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); e.target.classList.add('in'); } }); }, { threshold: .15 }); all('.rise', function (e) { io.observe(e); }); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
});
})();
