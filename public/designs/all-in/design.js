/* ============================================================
   ALL IN
   ------------------------------------------------------------
   A private table at night. The lamp catches, a King and a Queen are dealt
   out of the dark and chips rain round them (a film rendered in Blender);
   the couple is printed on the two blank cards. Then the evening is laid out
   on the felt, and the guest answers by pushing their chips over the line.
   The shared core owns `invitationData` and calls the render functions at the
   end of "the couple's details" by name; the bridge sends the reply.
   ============================================================ */
(function () {
'use strict';
var root = document.documentElement, body = document.body, q = new URLSearchParams(location.search);
var RM = matchMedia('(prefers-reduced-motion: reduce)').matches, EDIT = q.get('edit') === '1', QUIET = q.get('quiet') === '1';
function $(id) { return document.getElementById(id); }
function pad2(n) { n = +n; return (n < 10 ? '0' : '') + n; }
function txt(v) { return v == null ? '' : String(v).trim(); }
function setText(id, v) { var el = $(id); if (el && el.textContent !== v) el.textContent = v; }
function all(s, fn) { document.querySelectorAll(s).forEach(fn); }
function sync(key, v) { all('[data-sync="' + key + '"]', function (el) { el.textContent = v; }); }
function make(tag, cls, text) { var el = document.createElement(tag); if (cls) el.className = cls; if (text != null) el.textContent = text; return el; }
function data() { return typeof invitationData === 'object' && invitationData ? invitationData : {}; }
/* Words and dates in the invitation's language (luma-bridge.js); English without it. */
var T = window.twofoldText || {
  lang: 'en',
  t: function (s, v) { return s.replace(/\{(\w+)\}/g, function (m, k) { return v && v[k] != null ? v[k] : m; }); },
  date: function (iso, o) { var p = iso.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString('en-US', o); }
};
function up(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
var HEART = '♥\uFE0E', SPADE = '♠\uFE0E', DIAMOND = '♦\uFE0E', CLUB = '♣\uFE0E', SUITS = [HEART, SPADE, DIAMOND, CLUB];

/* ---------- cards land when the guest reaches them ---------- */
var io = null, watching = !(RM || EDIT || !('IntersectionObserver' in window));
if (watching) {
  body.classList.add('js');
  // a card waiting off the table is out of view itself: watch the place it will land
  io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); [].forEach.call(e.target.children, function (c) { c.classList.add('in'); }); e.target.classList.add('in'); } }); }, { threshold: .12, rootMargin: '0px 0px -8% 0px' });
}
function land(box) { if (watching && box) io.observe(box); }
all('.pair,#the-day,#story', land);

/* ---------- the couple's details ---------- */
var programme = '', pictures = '';
function buildSchedule() {
  var list = $('tlItems'), items = (data().schedule || []).filter(function (it) { return it && (txt(it.title) || txt(it.time)); });
  $('schedule').style.display = items.length ? '' : 'none';
  var now = JSON.stringify(items); if (now === programme && list.children.length) return; programme = now;
  list.textContent = '';
  items.forEach(function (it, i) {
    var li = make('li', 'pc dealt' + (i % 2 ? ' black' : '')), t = make('div', 't');
    li.style.setProperty('--x', [-5, 6, -2, 7, -6][i % 5] + 'px'); li.style.setProperty('--r', [-.8, .7, -.3, 1, -.6][i % 5] + 'deg'); li.style.transitionDelay = i * 130 + 'ms';
    t.appendChild(make('span', '', txt(it.time))); t.appendChild(make('s', '', SUITS[i % 4])); t.lastChild.setAttribute('aria-hidden', 'true');
    li.appendChild(t); li.appendChild(make('b', '', txt(it.title))); if (txt(it.venue)) li.appendChild(make('small', '', it.venue));
    if (i === items.length - 1) { var s = make('span', 'big', SUITS[i % 4]); s.setAttribute('aria-hidden', 'true'); li.appendChild(s); }
    list.appendChild(li);
  });
  land(list);
}
function buildGallery() {
  var box = $('spread'), items = (data().gallery || []).filter(function (g) { return g && txt(g.photo); });
  $('gallery').style.display = items.length ? '' : 'none';
  var now = JSON.stringify(items); if (now === pictures && box.children.length) return; pictures = now;
  box.textContent = '';
  items.forEach(function (it, i) {
    var b = make('button', 'shot'), turn = make('span', 'turn'), face = make('span', 'pc'), img = make('img');
    b.type = 'button'; b.style.setProperty('--r', [-2, 1.6, 1, -1.4][i % 4] + 'deg'); turn.style.setProperty('--d', i % 4 * .16 + 's');
    img.src = it.photo; img.alt = txt(it.caption); img.onerror = function () { b.remove(); };
    face.appendChild(img); turn.appendChild(face); turn.appendChild(make('span', 'bk')); b.appendChild(turn);
    b.addEventListener('click', function () { openLightbox(it, b); }); box.appendChild(b);
  });
  land(box);
}
function weddingStart() {
  var p = txt(data().date).split('-'); if (p.length < 3) return null;
  var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(txt(data().time)), h = m ? +m[1] : 16, mi = m ? +(m[2] || 0) : 0, ap = m ? (m[3] || '').toLowerCase() : '';
  if (ap === 'p' && h < 12) h += 12; if (ap === 'a' && h === 12) h = 0;
  var dt = new Date(+p[0], +p[1] - 1, +p[2], h, mi, 0); return isNaN(dt.getTime()) ? null : dt;
}
function first(s) { return Array.from(txt(s))[0] ? Array.from(txt(s))[0].toUpperCase() : ''; }
function buildContent() {
  var d = data(), p1 = txt(d.partner1), p2 = txt(d.partner2), iso = /^\d+-\d+-\d+/.test(txt(d.date)) ? txt(d.date) : '';
  sync('one', p1); sync('two', p2); sync('ini1', first(p1)); sync('ini2', first(p2)); sync('mono', txt(d.monogram) || first(p1) + '&' + first(p2));
  sync('dateWords', txt(d.dateWords) || (iso ? up(T.date(iso, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })) : ''));
  sync('day', iso ? String(+iso.split('-')[2]) : ''); sync('weekday', iso ? up(T.date(iso, { weekday: 'long' })) : ''); sync('month', iso ? up(T.date(iso, { month: 'long' })) : ''); sync('year', iso ? String(+iso.split('-')[0]) : '');
  document.title = p1 + ' & ' + p2 + ' — All In';
  setText('heroPlace', txt(d.heroPlace)); setText('introLine', txt(d.introCall) || 'You have been dealt a hand');
  setText('storyP1', txt(d.story1)); setText('storyP2', txt(d.story2));
  $('storyP1').parentNode.style.display = txt(d.story1) || EDIT ? '' : 'none'; $('storyP2').parentNode.style.display = txt(d.story2) || EDIT ? '' : 'none';
  setText('dayTime', txt(d.time)); setText('dayVenue', txt(d.venueName)); setText('dayAddr', txt(d.venueAddress)); setText('dayDress', [txt(d.dressCode), txt(d.dressCodeNote)].filter(Boolean).join('. '));
  var place = (txt(d.venueName) + ' ' + txt(d.venueAddress)).trim();
  $('venueLink').href = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place); $('venueLink').style.display = place ? '' : 'none';
  setText('rsvpDeadline', txt(d.rsvpDeadline) ? T.t(txt(d.rsvpDeadlinePrefix) || 'Kindly reply by') + ' ' + T.date(d.rsvpDeadline, { day: 'numeric', month: 'long', year: 'numeric' }) : '');
  setText('rsvpContact', txt(d.rsvpEmailText)); setText('footNames', p1 + ' & ' + p2); setText('footTag', txt(d.hashtag));
  buildSchedule(); buildGallery(); fit();
}
window.renderInvitationFromData = buildContent;
window.renderScheduleTimeline = buildSchedule;
window.renderGalleryPublic = buildGallery;
window.renderFaqPublic = function () {};
window.allInReady = function () { fit(); chips(); follow(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit); };

/* ---------- printing on the cards ----------
   Where the two cards' corners land in the render (deal-<shape>.json), so that
   real letters lie on them in the same perspective, whatever the screen. */
var CARDS = {
  tall: { ratio: 9 / 16, Q: [[.10781, .49179], [.49543, .48695], [.5194, .79341], [.12022, .80419]], K: [[.443, .50047], [.84279, .50685], [.82208, .83257], [.40743, .81834]] },
  wide: { ratio: 16 / 9, Q: [[.37615, .4918], [.49856, .48697], [.50613, .79284], [.38007, .8036]], K: [[.482, .50047], [.60825, .50684], [.60171, .83192], [.47077, .81772]] }
}, shape = '';
function solve(A) {                                                       // Gauss, eight unknowns
  for (var i = 0; i < 8; i++) {
    var m = i; for (var r = i + 1; r < 8; r++) if (Math.abs(A[r][i]) > Math.abs(A[m][i])) m = r;
    var s = A[i]; A[i] = A[m]; A[m] = s;
    for (r = 0; r < 8; r++) if (r !== i) { var k = A[r][i] / A[i][i]; for (var c = i; c < 9; c++) A[r][c] -= k * A[i][c]; }
  }
  return A.map(function (r, n) { return r[8] / r[n]; });
}
function lay(el, to, w, h) {
  var from = [[0, 0], [300, 0], [300, 419], [0, 419]], A = [];
  from.forEach(function (p, i) { var x = to[i][0] * w, y = to[i][1] * h; A.push([p[0], p[1], 1, 0, 0, 0, -x * p[0], -x * p[1], x], [0, 0, 0, p[0], p[1], 1, -y * p[0], -y * p[1], y]); });
  var m = solve(A); if (m.every(isFinite)) el.style.transform = 'matrix3d(' + [m[0], m[3], 0, m[6], m[1], m[4], 0, m[7], 0, 0, 1, 0, m[2], m[5], 0, 1].join(',') + ')';
}
function wide(el) { var r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect().width; }
function fit() {
  var hero = $('hero'), W = hero.clientWidth, H = hero.clientHeight, now = W > H ? 'wide' : 'tall', c = CARDS[now]; if (!W || !H) return;
  if (now !== shape) { shape = now; root.setAttribute('data-table', now); $('tableStill').src = 'assets/table-' + now + '.webp'; }
  var w = Math.max(W, H * c.ratio), h = w / c.ratio, plate = $('plate'); plate.style.width = w + 'px'; plate.style.height = h + 'px';
  [['printQ', c.Q], ['printK', c.K]].forEach(function (x) {
    var el = $(x[0]), b = el.querySelector('b'); el.style.setProperty('--k', 1);
    if (b.scrollWidth > 208) el.style.setProperty('--k', Math.max(.42, 208 / b.scrollWidth)); lay(el, x[1], w, h);
  });
  var names = document.querySelector('.names'), most = 0; names.style.fontSize = '';
  all('.names>span', function (el) { most = Math.max(most, wide(el)); }); var one = now === 'wide' ? wide(names) : most, room = W - 40;
  if (one > room) names.style.fontSize = Math.max(26, parseFloat(getComputedStyle(names).fontSize) * room / one) + 'px';
}

/* ---------- the opening: the deal ---------- */
var film = $('dealFilm'), timers = [], over = false;
function later(ms, fn) { timers.push(setTimeout(fn, ms)); }
function settle() {
  if (over) return; over = true; timers.forEach(clearTimeout); timers = [];
  body.classList.remove('dealing'); body.classList.add('settled'); body.style.overflow = '';
  setTimeout(function () { try { film.pause(); } catch (e) {} film.hidden = true; }, 700);
}
function deal() {
  if (over) return; fit();
  body.classList.add('dealing'); body.style.overflow = 'hidden'; scrollTo(0, 0);
  var began = false;
  function on() { if (began) return; began = true; later(3420, settle); }
  function off() { if (began) return; began = true; settle(); }              // a film that can't play: the dealt table
  film.src = 'assets/deal-' + shape + '.mp4'; $('tableStill').style.visibility = 'hidden';
  film.addEventListener('playing', function () { $('tableStill').style.visibility = ''; }, { once: true });
  var p = film.play(); if (p && p.then) p.then(on, off); else on();
  later(3000, off);
}
$('introSkip').addEventListener('click', settle);
if (RM || QUIET || EDIT) settle();
else if (root.classList.contains('luma-loading')) {
  /* start once guests can see the page, not while their details load */
  var seen = new MutationObserver(function () { if (root.classList.contains('luma-loading')) return; seen.disconnect(); if ($('hero')) deal(); });
  seen.observe(root, { attributes: true, attributeFilter: ['class'] });
} else deal();
window.resetEnvelopeIntro = function () { over = false; film.hidden = false; body.classList.remove('settled'); deal(); };
window.resetEnvelopeIntroInstant = function () {};

/* ---------- the rail and the dealer's button ---------- */
var rail = $('rail'), dealer = $('dealer'), list = $('railList'), asked = false;
function stops() {
  var out = [].slice.call(document.querySelectorAll('[data-name]')).map(function (el) { return [el, el.getAttribute('data-name')]; });
  [['tf-know', 'Good to know'], ['luma-registry', 'Our registry']].forEach(function (x) { if ($(x[0])) out.push([$(x[0]), x[1]]); });
  return out.filter(function (x) { return x[0].offsetHeight > 0; }).sort(function (a, b) { return a[0].compareDocumentPosition(b[0]) & 4 ? -1 : 1; });
}
function follow() {
  asked = false; var vh = innerHeight, on = scrollY > vh * .62, here = null; rail.classList.toggle('up', on); if (!on) drop(false);
  var p = Math.max(0, Math.min(1, (scrollY - vh * .6) / Math.max(1, root.scrollHeight - vh * 1.6))), x = 8 + p * (rail.clientWidth - 76);
  dealer.style.transform = 'translate3d(' + x.toFixed(1) + 'px,0,0) rotate(' + (x * 1.1).toFixed(1) + 'deg)'; dealer.firstElementChild.style.transform = 'rotate(' + (-x * 1.1).toFixed(1) + 'deg)';      // it rolls; its letters stay upright
  rail.classList.toggle('far', p > .5);
  stops().forEach(function (s) { if (s[0].getBoundingClientRect().top < vh * .45) here = s; }); setText('railNow', here ? T.t(here[1]) : '');
}
function drop(open) {
  if (list.hidden === !open) return;
  if (open) {
    list.textContent = '';
    stops().forEach(function (x) {
      var a = make('a', '', T.t(x[1])); a.href = '#' + x[0].id;
      a.addEventListener('click', function (e) { e.preventDefault(); drop(false); scrollTo({ top: x[0].getBoundingClientRect().top + scrollY - 10, behavior: RM ? 'auto' : 'smooth' }); }); list.appendChild(a);
    });
  }
  list.hidden = !open; dealer.setAttribute('aria-expanded', String(open));
}
dealer.addEventListener('click', function () { drop(list.hidden); });
document.addEventListener('click', function (e) { if (!rail.contains(e.target)) drop(false); });
addEventListener('scroll', function () { if (!asked) { asked = true; requestAnimationFrame(follow); } }, { passive: true });
var seenW = innerWidth, wait; addEventListener('resize', function () { if (innerWidth === seenW && innerHeight < innerWidth) return; seenW = innerWidth; clearTimeout(wait); wait = setTimeout(function () { fit(); follow(); }, 120); });
addEventListener('load', function () { fit(); follow(); });

/* ---------- the photos ---------- */
var lightbox = $('lightbox'), last = null;
function openLightbox(it, from) { last = from; $('lbImg').src = it.photo; $('lbImg').alt = txt(it.caption); $('lbCap').textContent = txt(it.caption); lightbox.classList.add('open'); body.style.overflow = 'hidden'; $('lbClose').focus(); }
function closeLightbox() { lightbox.classList.remove('open'); body.style.overflow = ''; if (last) last.focus(); }
$('lbClose').addEventListener('click', closeLightbox); lightbox.addEventListener('click', function (e) { if (e.target === lightbox) closeLightbox(); });
document.addEventListener('keydown', function (e) { if (e.key !== 'Escape') return; if (lightbox.classList.contains('open')) closeLightbox(); else if (!list.hidden) { drop(false); dealer.focus(); } });

/* ---------- add to calendar ---------- */
$('ics-link').addEventListener('click', function (e) {
  e.preventDefault(); var start = weddingStart(), d = data(); if (!start) return;
  function f(x) { return x.getFullYear() + pad2(x.getMonth() + 1) + pad2(x.getDate()) + 'T' + pad2(x.getHours()) + pad2(x.getMinutes()) + '00'; }
  var dress = [txt(d.dressCode), txt(d.dressCodeNote)].filter(Boolean).join('. ');
  var ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Twofold//All In//EN', 'BEGIN:VEVENT', 'UID:' + Date.now() + '@twofold', 'DTSTAMP:' + f(new Date()), 'DTSTART:' + f(start), 'DTEND:' + f(new Date(start.getTime() + 288e5)),
    'SUMMARY:' + d.partner1 + ' & ' + d.partner2 + ', wedding', dress ? 'DESCRIPTION:Dress code: ' + dress : '', 'LOCATION:' + [txt(d.venueName), txt(d.venueAddress)].filter(Boolean).join(', '), 'END:VEVENT', 'END:VCALENDAR'].filter(Boolean).join('\r\n');
  var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar' })); a.download = 'wedding.ics'; body.appendChild(a); a.click(); a.remove();
});

/* ---------- the chips ----------
   One for each guest. Pushing the pile over the line (by hand, or by pressing
   it) is the yes, folding is the no; until one of them the form can't be
   sent. The real fields underneath are set to match. */
var form = $('rsvp-form'), pile = $('pile'), count = $('rsvp-guest-count'), party = $('rsvp-plusone-name'), others = $('others'), KINDS = ['oxblood', 'black', 'ivory', 'green', 'oxblood', 'black'], said = '', sent = false, written = [];
function limit() { return Math.max(1, count.options.length); }
function many() { return Math.max(1, count.selectedIndex + 1); }
function names() { party.value = said === 'no' ? '' : [].map.call(others.children, function (i, n) { written[n] = i.value; return i.value.trim(); }).filter(Boolean).join(', '); }
function chips() {
  var n = many(), have = pile.children.length;
  while (pile.children.length < n) { var i = make('img', have ? 'drop' : ''), k = pile.children.length; i.src = 'assets/chip-' + KINDS[k % 6] + '.webp'; i.alt = ''; i.draggable = false; i.style.setProperty('--i', k); i.style.setProperty('--dx', [0, 2.2, -1.6, 1.2, -2.4, .8][k % 6] + '%'); i.style.setProperty('--d', (k - have) * .08 + 's'); pile.appendChild(i); }
  while (pile.children.length > n) pile.lastChild.remove();
  while (others.children.length < n - 1) { var o = make('input'); o.type = 'text'; o.maxLength = 60; o.autocomplete = 'off'; o.placeholder = T.t('Name of your guest'); o.setAttribute('aria-label', o.placeholder); o.value = written[others.children.length] || ''; o.addEventListener('input', names); others.appendChild(o); }
  while (others.children.length > n - 1) others.lastChild.remove();
  others.hidden = said === 'no'; names();
  $('seats').textContent = n === 1 ? T.t('Just me') : T.t('{n} of us', { n: n }); $('fewer').disabled = n <= 1; $('more').disabled = n >= limit(); $('bet').classList.toggle('only-one', limit() < 2);
  form.classList.toggle('undecided', !said); form.classList.toggle('in-pot', said === 'yes'); form.classList.toggle('folded', said === 'no');
  var say = T.t(said === 'yes' ? 'All in' : said === 'no' ? 'With regret' : 'Push your chips over the line'); setText('betSay', say); pile.setAttribute('aria-label', say); pile.setAttribute('aria-pressed', String(said === 'yes'));
  $('fold').textContent = T.t(said === 'no' ? 'Deal me back in' : 'I’ll have to fold'); $('sendLabel').textContent = T.t(said === 'no' ? 'Send my regrets' : 'Send reply');
}
function say(what) {
  said = what; $('rsvpError').textContent = ''; pile.style.removeProperty('--y');
  if (what) { var r = form.querySelector('[name="attending"][value="' + what + '"]'); r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); if (navigator.vibrate) try { navigator.vibrate(12); } catch (e) {} }
  chips();
}
function take(n) { n = Math.max(1, Math.min(limit(), n)); if (n === many()) return; count.selectedIndex = n - 1; count.dispatchEvent(new Event('change', { bubbles: true })); chips(); }
$('more').addEventListener('click', function () { take(many() + 1); }); $('fewer').addEventListener('click', function () { take(many() - 1); });
var held = null, moved = false;
pile.addEventListener('pointerdown', function (e) { held = { y: e.clientY, from: said === 'yes' ? -pile.offsetHeight * 1.72 : 0 }; moved = false; try { pile.setPointerCapture(e.pointerId); } catch (x) {} });
pile.addEventListener('pointermove', function (e) {
  if (!held) return; var by = e.clientY - held.y; if (Math.abs(by) > 5) moved = true; if (!moved) return;
  held.at = Math.max(-pile.offsetHeight * 1.9, Math.min(18, held.from + by)); pile.classList.add('held'); pile.style.setProperty('--y', held.at + 'px'); pile.style.setProperty('--z', 1 - .07 * Math.min(1, -held.at / pile.offsetHeight));
});
['pointerup', 'pointercancel'].forEach(function (n) { pile.addEventListener(n, function () { if (held && moved) { var over_ = held.at < -pile.offsetHeight * .7; pile.classList.remove('held'); pile.style.removeProperty('--y'); pile.style.removeProperty('--z'); say(over_ ? 'yes' : ''); } held = null; }); });
pile.addEventListener('click', function () { if (!moved) say(said === 'yes' ? '' : 'yes'); moved = false; });
$('fold').addEventListener('click', function () { say(said === 'no' ? '' : 'no'); });
count.addEventListener('change', chips); new MutationObserver(chips).observe(count, { childList: true });
if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { chips(); if (es[0].isIntersecting && !said) $('bet').classList.add('nudge'); }, { threshold: .5 }).observe($('bet'));      // the core may choose a number without telling anyone
$('rsvpName').addEventListener('input', function () { $('seat').classList.remove('bad'); $('rsvpError').textContent = ''; });
chips();

form.addEventListener('submit', function (e) {
  e.preventDefault(); if (sent) return; var name = $('rsvpName').value.trim(), error = $('rsvpError');
  if (!name) { $('seat').classList.add('bad'); error.textContent = T.t('Please add your name so we know who is replying.'); $('rsvpName').focus(); return; }
  if (!said) { error.textContent = T.t('Push your chips over the line first, or fold.'); return; }
  sent = true; error.textContent = ''; names();
  /* LUMA: the reply goes to /api/rsvp (luma-bridge.js answers this POST): read
     the answers before the fields are disabled, and wait for it, so a guest is
     never told it was sent when it wasn't. */
  var answers = new URLSearchParams(new FormData(form)).toString(), yes = said === 'yes', fields = form.querySelectorAll('input, textarea, button, select');
  fields.forEach(function (el) { el.disabled = true; }); form.classList.add('sending');
  function failed(m) { sent = false; form.classList.remove('sending'); fields.forEach(function (el) { el.disabled = false; }); chips(); error.textContent = m || T.t("That didn't send. Please try again."); }
  fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: answers })
    .then(function (res) { if (!res.ok) return res.json().then(function (b) { failed(b && b.error); }, function () { failed(); }); showdown(name, yes); })
    .catch(function () { failed(); });
});
function showdown(name, yes) {
  ['doneIx', 'doneIx2'].forEach(function (id) { $(id).textContent = yes ? 'A' : '2'; $(id).appendChild(make('s', '', yes ? HEART : CLUB)); });
  setText('doneName', name); $('doneName').setAttribute('data-tf-own', ''); setText('doneTitle', T.t('Thank you.')); setText('doneSub', T.t(yes ? 'Your reply is with us. See you at the table.' : 'Your reply is with us. You will be missed.'));
  form.hidden = true; $('done').hidden = false; $('rsvpTitle').scrollIntoView({ block: 'start', behavior: RM ? 'auto' : 'smooth' }); follow();
}
try { buildContent(); } catch (e) {}
follow();
})();
