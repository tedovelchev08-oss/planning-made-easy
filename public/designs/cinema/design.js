/* ============================================================
   THE PICTURE HOUSE
   ------------------------------------------------------------
   A night at a gilded picture house. One unbroken shot (a film rendered in
   Blender) flies from the projector to the screen, where the couple's names are
   projected; the page then goes from the light table to the lobby, to the
   ticket slot, and back to the screen for the credits.
   The shared core owns `invitationData` and calls the render functions at the
   end of this file by name; the bridge sends the reply.
   ============================================================ */
(function () {
'use strict';
var root = document.documentElement, q = new URLSearchParams(location.search);
var RM = matchMedia('(prefers-reduced-motion: reduce)').matches, EDIT = q.get('edit') === '1', QUIET = q.get('quiet') === '1';
function $(id) { return document.getElementById(id); }
function clamp01(v) { return Math.max(0, Math.min(1, v)); }
function pad2(n) { n = +n; return (n < 10 ? '0' : '') + n; }
function txt(v) { return v == null ? '' : String(v).trim(); }
function setText(id, v) { var el = $(id); if (el && el.textContent !== v) el.textContent = v; }
function data() { return typeof invitationData === 'object' && invitationData ? invitationData : {}; }
/* Words and dates in the invitation's language (luma-bridge.js); English without it. */
var T = window.twofoldText || {
  lang: 'en',
  t: function (s, v) { return s.replace(/\{(\w+)\}/g, function (m, k) { return v && v[k] != null ? v[k] : m; }); },
  date: function (iso, o) { var p = iso.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString('en-US', o); }
};
function fmtDate(iso) { if (T.numeric) return T.numeric(iso, ' · '); var p = txt(iso).split('-'); return p.length === 3 ? p[2] + ' · ' + p[1] + ' · ' + p[0] : ''; }

/* ---------- the couple's details ---------- */
var programme = '', pictures = '';
function buildSchedule() {
  var list = $('scheduleList'), items = data().schedule || [];
  $('act3').style.display = items.length ? '' : 'none';
  var now = JSON.stringify(items); if (now === programme && list.children.length) return; programme = now;
  list.textContent = '';
  items.forEach(function (it) {
    var row = document.createElement('div'); row.className = 'row';
    [['b', it.time], ['span', String(it.title || '').replace(/^\s*scene\s+[ivxlcdm]+\s*(?:[—–-]\s*)?/i, '')], ['small', it.venue]].forEach(function (x) {
      if (!txt(x[1])) return; var el = document.createElement(x[0]); el.textContent = x[1]; row.appendChild(el);
    });
    list.appendChild(row);
  });
}
function buildGallery() {
  var track = $('filmTrack'), items = (data().gallery || []).filter(function (g) { return g && txt(g.photo); });
  $('gallery-stage').style.display = items.length ? '' : 'none';
  var now = JSON.stringify(items); if (now === pictures && track.children.length) return; pictures = now;
  track.textContent = '';
  items.forEach(function (it) {
    var b = document.createElement('button'), img = document.createElement('img');
    b.type = 'button'; img.src = it.photo; img.alt = it.caption || ''; img.loading = 'lazy';
    img.onerror = function () { b.remove(); };
    b.appendChild(img); b.addEventListener('click', function () { openLightbox(it, b); }); track.appendChild(b);
  });
}
function weddingStart() {
  var p = txt(data().date).split('-'); if (p.length < 3) return null;
  var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(txt(data().time)), h = m ? +m[1] : 16, mi = m ? +(m[2] || 0) : 0, ap = m ? (m[3] || '').toLowerCase() : '';
  if (ap === 'p' && h < 12) h += 12; if (ap === 'a' && h === 12) h = 0;
  var dt = new Date(+p[0], +p[1] - 1, +p[2], h, mi, 0); return isNaN(dt.getTime()) ? null : dt;
}
function buildContent() {
  var d = data(), p1 = txt(d.partner1), p2 = txt(d.partner2), iso = txt(d.date), start = weddingStart();
  document.querySelectorAll('[data-sync="one"]').forEach(function (el) { el.textContent = p1; });
  document.querySelectorAll('[data-sync="two"]').forEach(function (el) { el.textContent = p2; });
  document.querySelectorAll('[data-sync="date"]').forEach(function (el) { el.textContent = iso ? fmtDate(iso) : ''; });
  document.title = p1 + ' & ' + p2 + ' — The Picture House';
  setText('heroEyebrow', txt(d.heroEyebrow)); setText('storyP1', txt(d.story1)); setText('storyP2', txt(d.story2));
  var photo = txt(d.heroPhoto); root.classList.toggle('has-photo', !!photo);
  $('heroBg').style.backgroundImage = photo ? 'url("' + photo.replace(/"/g, '%22') + '")' : '';
  /* the poster: one great number, where two spotlights meet */
  setText('posterDay', iso ? String(+iso.split('-')[2]) : ''); setText('posterMonth', iso ? T.date(iso, { month: 'long', year: 'numeric' }) : '');
  var shown = start ? T.date(iso, { weekday: 'long' }).replace(/^./, function (c) { return c.toUpperCase(); }) : '';
  if (start && txt(d.time)) shown += '  ·  ' + T.t('Showtime {time}', { time: pad2(start.getHours()) + ':' + pad2(start.getMinutes()) });
  setText('showtime', shown);
  setText('venueName', txt(d.venueName)); setText('venueAddr', txt(d.venueAddress));
  var place = (txt(d.venueName) + ' ' + txt(d.venueAddress)).trim();
  $('venueLink').href = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place); $('venueLink').style.display = place ? '' : 'none';
  var dress = [txt(d.dressCode), txt(d.dressCodeNote)].filter(Boolean).join('. '); setText('dressLine', dress ? T.t('Dress code — {dress}', { dress: dress }) : '');
  setText('rsvpDeadlinePrefix', txt(d.rsvpDeadlinePrefix) || 'Kindly reply by'); setText('rsvpDeadlineText', txt(d.rsvpDeadline) ? T.date(d.rsvpDeadline, { day: 'numeric', month: 'long', year: 'numeric' }) : '');
  setText('rsvpNotesLabel', txt(d.rsvpNotesLabel) || 'Dietary requirements & notes');
  setText('crLocation', txt(d.venueName)); document.querySelectorAll('.cr-place').forEach(function (el) { el.style.display = txt(d.venueName) ? '' : 'none'; });
  buildSchedule(); buildGallery();
}
window.renderInvitationFromData = buildContent;
window.renderScheduleTimeline = buildSchedule;
window.renderGalleryPublic = buildGallery;
window.renderFaqPublic = function () {};

/* ---------- the names, as large as the screen allows ---------- */
function fitIn(h, room) {
  h.style.fontSize = '';
  var size = parseFloat(getComputedStyle(h).fontSize), most = 0, r = document.createRange();
  h.querySelectorAll('span').forEach(function (el) { el.style.whiteSpace = 'nowrap'; r.selectNodeContents(el); most = Math.max(most, r.getBoundingClientRect().width); });
  if (most > room) h.style.fontSize = Math.max(20, size * room / most) + 'px';
}
function fit() {
  fitIn(document.querySelector('.t-names'), document.querySelector('.house-screen').clientWidth * 0.94);
  fitIn(document.querySelector('.cr-names'), document.querySelector('.credits-window').clientWidth * 0.92);
}
window.pictureHouseReady = function () {
  fit(); tickets(); follow();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { fit(); measure(); });
};

/* ---------- the opening ---------- */
var intro = $('intro'), film = $('houseFilm'), hero = $('hero'), timers = [], over = false;
var shape = innerWidth > innerHeight ? 'wide' : 'tall';
root.setAttribute('data-house', shape);
function later(ms, fn) { timers.push(setTimeout(fn, ms)); }
function finishIntro() {
  if (over) return; over = true;
  timers.forEach(clearTimeout); timers = [];
  intro.classList.add('done'); document.body.style.overflow = ''; hero.classList.add('on');
  setTimeout(function () { try { film.pause(); } catch (e) {} intro.hidden = true; }, 600);
}
function runIntro() {
  if (over) return;
  document.body.style.overflow = 'hidden'; scrollTo(0, 0);
  var began = false;
  function on() { if (began) return; began = true; later(3500, function () { intro.classList.add('near'); }); later(5850, finishIntro); }
  function off() { if (began) return; began = true; finishIntro(); }      // a film that can't play: straight to the screen
  film.poster = 'assets/first-' + shape + '.webp'; film.src = 'assets/theatre-' + shape + '.mp4';
  var p = film.play(); if (p && p.then) p.then(on, off); else on();
  later(3000, off);
}
$('skipBtn').addEventListener('click', finishIntro);
if (RM || QUIET || EDIT) finishIntro();
else if (root.classList.contains('luma-loading')) {
  film.poster = 'assets/first-' + shape + '.webp';
  /* start once guests can see the page, not while their details load */
  var seen = new MutationObserver(function () {
    if (root.classList.contains('luma-loading')) return;
    seen.disconnect(); if (intro.isConnected) runIntro();                 // a closed invitation shows a message instead
  });
  seen.observe(root, { attributes: true, attributeFilter: ['class'] });
} else runIntro();
window.resetEnvelopeIntro = function () { over = false; intro.hidden = false; intro.classList.remove('done', 'near'); hero.classList.remove('on'); runIntro(); };

/* ---------- the marquee ---------- */
var marquee = $('marquee'), menuBtn = $('navMenuBtn'), list = $('menuLinks'), asked = false;
function stops() {
  var out = [].slice.call(document.querySelectorAll('[data-name]')).map(function (el) { return [el, el.getAttribute('data-name')]; });
  [['tf-know', 'Good to know'], ['luma-registry', 'Our registry']].forEach(function (x) { if ($(x[0])) out.push([$(x[0]), x[1]]); });
  return out.filter(function (x) { return x[0].offsetHeight > 0; }).sort(function (a, b) { return a[0].compareDocumentPosition(b[0]) & 4 ? -1 : 1; });
}
function follow() {
  asked = false;
  var vh = innerHeight, on = scrollY > vh * 0.62, here = null;
  marquee.classList.toggle('up', on); if (!on) drop(false);
  stops().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * 0.45) here = x; });
  var what = here ? T.t(here[1]) : '';
  if (what && $('mqWhat').textContent !== what) { $('mqWhat').textContent = what; if (!RM) { marquee.classList.remove('change'); void marquee.offsetWidth; marquee.classList.add('change'); } }
  roll();
}
function drop(open) {
  if (list.hidden === !open) return;
  if (open) {
    list.textContent = '';
    stops().forEach(function (x) {
      var a = document.createElement('a'); a.href = '#' + x[0].id; a.textContent = T.t(x[1]);
      a.addEventListener('click', function (e) { e.preventDefault(); drop(false); scrollTo({ top: x[0].getBoundingClientRect().top + scrollY - (x[0].id === 'credits' ? 0 : 50), behavior: RM ? 'auto' : 'smooth' }); });
      list.appendChild(a);
    });
    var s = document.createElement('button'); s.type = 'button'; s.id = 'soundBtn'; s.setAttribute('aria-pressed', String(soundOn)); s.textContent = T.t('The projector’s hum'); s.addEventListener('click', hum); list.appendChild(s);
  }
  list.hidden = !open; menuBtn.setAttribute('aria-expanded', String(open));
}
menuBtn.addEventListener('click', function () { drop(list.hidden); });
document.addEventListener('click', function (e) { if (!marquee.contains(e.target)) drop(false); });
addEventListener('scroll', function () { if (!asked) { asked = true; requestAnimationFrame(follow); } }, { passive: true });

/* the poster's two spotlights swing in and meet */
var poster = document.querySelector('.poster');
if (RM || EDIT || !('IntersectionObserver' in window)) poster.classList.add('lit');
else new IntersectionObserver(function (es, io) { if (es.some(function (e) { return e.isIntersecting; })) { poster.classList.add('lit'); io.disconnect(); } }, { threshold: 0.5 }).observe(document.querySelector('.spots'));

/* ---------- the credits roll with the page ---------- */
var credits = $('credits'), inner = $('creditsInner'), tall = 0;
function measure() { tall = inner.offsetHeight; roll(); }
function roll() {
  if (RM || !tall) return;
  var r = credits.getBoundingClientRect(), box = inner.parentNode.clientHeight, p = clamp01(-r.top / Math.max(1, r.height - innerHeight));
  var end = inner.querySelector('.cr-end'), last = box * 0.5 - end.offsetTop - end.offsetHeight / 2;      // it stops on The End, mid screen
  inner.style.transform = 'translate3d(0,' + (box * 0.16 + (last - box * 0.16) * p).toFixed(1) + 'px,0)';
}
var width = innerWidth, wait;
addEventListener('resize', function () {
  if (innerWidth === width) return; width = innerWidth; root.setAttribute('data-house', innerWidth > innerHeight ? 'wide' : 'tall');
  clearTimeout(wait); wait = setTimeout(function () { fit(); measure(); follow(); }, 150);
});
addEventListener('load', measure);

/* ---------- the photos ---------- */
var lightbox = $('lightbox'), last = null;
function openLightbox(it, from) { last = from; $('lbImg').src = it.photo; $('lbImg').alt = it.caption || ''; $('lbCap').textContent = it.caption || ''; lightbox.classList.add('open'); document.body.style.overflow = 'hidden'; $('lbClose').focus(); }
function closeLightbox() { lightbox.classList.remove('open'); document.body.style.overflow = ''; if (last) last.focus(); }
$('lbClose').addEventListener('click', closeLightbox);
lightbox.addEventListener('click', function (e) { if (e.target === lightbox) closeLightbox(); });
document.addEventListener('keydown', function (e) {
  if (e.key !== 'Escape') return;
  if (lightbox.classList.contains('open')) closeLightbox(); else if (!list.hidden) { drop(false); menuBtn.focus(); }
});

/* ---------- add to calendar ---------- */
$('calBtn').addEventListener('click', function (e) {
  e.preventDefault(); var start = weddingStart(), d = data(); if (!start) return;
  function f(x) { return x.getFullYear() + pad2(x.getMonth() + 1) + pad2(x.getDate()) + 'T' + pad2(x.getHours()) + pad2(x.getMinutes()) + '00'; }
  var dress = [txt(d.dressCode), txt(d.dressCodeNote)].filter(Boolean).join('. ');
  var ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Twofold//The Picture House//EN', 'BEGIN:VEVENT', 'UID:' + Date.now() + '@twofold', 'DTSTAMP:' + f(new Date()), 'DTSTART:' + f(start), 'DTEND:' + f(new Date(start.getTime() + 288e5)),
    'SUMMARY:' + d.partner1 + ' & ' + d.partner2 + ', wedding', dress ? 'DESCRIPTION:Dress code: ' + dress : '', 'LOCATION:' + [txt(d.venueName), txt(d.venueAddress)].filter(Boolean).join(', '), 'END:VEVENT', 'END:VCALENDAR'].filter(Boolean).join('\r\n');
  var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar' })); a.download = 'wedding.ics'; document.body.appendChild(a); a.click(); a.remove();
});

/* ---------- the tickets ----------
   One for each guest. Pulling the strip sets the real list
   underneath; the names written on the others go into the one field the reply
   has for them. New tickets come out of the slot, so the first stays lowest. */
var form = $('rsvp-form'), strip = $('strip'), count = $('rsvp-guest-count'), others = $('rsvp-plusone-name'), pull = $('pull'), sent = false, written = [];
function limit() { return Math.max(1, count.options.length); }
function many() { return Math.max(1, count.selectedIndex + 1); }
function going() { return form.querySelector('[name="attending"]:checked').value === 'yes'; }
function names() { others.value = [].map.call(strip.querySelectorAll('.tk-other input'), function (i, n) { written[n] = i.value; return i.value.trim(); }).filter(Boolean).join(', '); }
function tickets() {
  var yes = going(), want = yes ? many() : 1, have = strip.children.length;
  while (have < want) {
    var t = document.createElement('div'), i = document.createElement('input'), b = document.createElement('span'), w = document.createElement('span'), x = document.createElement('button'); have++;
    t.className = 'tk tk-other'; b.className = 'tk-admit'; b.textContent = T.t('Admit one');
    i.type = 'text'; i.maxLength = 60; i.autocomplete = 'off'; i.placeholder = T.t('Name of your guest'); i.setAttribute('aria-label', T.t('Name of your guest')); i.addEventListener('input', names);
    i.value = written[have - 2] || '';                                     // a ticket pulled back and out again keeps its name
    w.className = 'tk-no'; w.textContent = $('rowName').querySelector('.tk-no').textContent; x.type = 'button'; x.className = 'tk-back'; x.textContent = T.t('Hand it back'); x.addEventListener('click', function () { back(t_(this)); });
    t.appendChild(w); t.appendChild(i); t.appendChild(b); t.appendChild(x); strip.appendChild(t);
  }
  while (strip.children.length > want) strip.lastChild.remove();
  names(); form.classList.toggle('missing', !yes);
  setText('pullSay', T.t(many() >= limit() ? 'That’s everyone' : many() > 1 ? 'Pull again for one more' : 'Pull for one more')); $('booth').classList.toggle('all-out', many() >= limit()); $('booth').classList.toggle('only-one', limit() < 2);
  $('tearLabel').textContent = T.t(yes ? 'Tear off and send' : 'Send my regrets'); $('miss').textContent = T.t(yes ? 'I’ll have to miss this one' : 'I can come after all');
}
function take(n) {
  n = Math.max(1, Math.min(limit(), n)); if (n === many()) return;
  var was = strip.offsetHeight; count.selectedIndex = n - 1; count.dispatchEvent(new Event('change', { bubbles: true })); tickets();
  var by = was - strip.offsetHeight;
  if (!RM && strip.animate) strip.animate([{ transform: 'translateY(' + by + 'px)' }, { transform: 'none' }], { duration: 520, easing: 'cubic-bezier(.2,.9,.25,1)' });
}
function t_(b) { return [].indexOf.call(strip.children, b.parentNode); }
function back(n) { names(); written.splice(n - 1, 1); [].forEach.call(strip.querySelectorAll('.tk-other input'), function (i, k) { i.value = written[k] || ''; }); take(many() - 1); }        // that guest's ticket goes, the others keep their names
var from = null, moved = false;
pull.addEventListener('pointerdown', function (e) { from = e.clientY; moved = false; pull.setPointerCapture(e.pointerId); });
pull.addEventListener('pointermove', function (e) {
  if (from === null) return; var by = e.clientY - from; if (Math.abs(by) > 5) moved = true;
  if (by > 74 && many() < limit()) { take(many() + 1); from = e.clientY; by = 0; } else if (by < -74 && many() > 1) { take(many() - 1); from = e.clientY; by = 0; }
  $('booth').style.setProperty('--pull', Math.max(-14, Math.min(46, by)) + 'px');
});
['pointerup', 'pointercancel'].forEach(function (n) { pull.addEventListener(n, function () { from = null; $('booth').style.setProperty('--pull', '0px'); }); });
pull.addEventListener('click', function () { if (!moved) take(many() + 1); moved = false; });
$('miss').addEventListener('click', function () {
  var r = form.querySelector('[name="attending"][value="' + (going() ? 'no' : 'yes') + '"]'); r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); tickets();
});
count.addEventListener('change', tickets); new MutationObserver(tickets).observe(count, { childList: true });
if ('IntersectionObserver' in window) new IntersectionObserver(tickets).observe($('rsvp'));      // the core may choose a number without telling anyone
$('rsvpName').addEventListener('input', function () { $('rowName').classList.remove('bad'); $('rsvpError').textContent = ''; });
tickets();

form.addEventListener('submit', function (e) {
  e.preventDefault(); if (sent) return;
  var name = $('rsvpName').value.trim(), yes = going(), error = $('rsvpError');
  if (!name) { $('rowName').classList.add('bad'); error.textContent = T.t('The ticket needs your name first.'); $('rsvpName').focus(); return; }
  sent = true; error.textContent = ''; names();
  /* LUMA: the reply goes to /api/rsvp (luma-bridge.js answers this POST): read
     the answers before the fields are disabled, and wait for it, so a guest is
     never told it was sent when it wasn't. */
  var body = new URLSearchParams(new FormData(form)).toString(), all = form.querySelectorAll('input, textarea, button, select');
  all.forEach(function (el) { el.disabled = true; }); form.classList.add('sending');
  function failed(m) { sent = false; form.classList.remove('sending'); all.forEach(function (el) { el.disabled = false; }); tickets(); error.textContent = m || T.t("That didn't send. Please try again."); }
  fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: body })
    .then(function (res) { if (!res.ok) return res.json().then(function (b) { failed(b && b.error); }, function () { failed(); }); torn(name, yes); })
    .catch(function () { failed(); });
});
function torn(name, yes) {
  setText('keptTitle', T.t(yes ? 'Admitted' : 'Rain check')); setText('keptName', name);
  setText('keptLine', T.t(yes ? 'Your name is in the credits now.' : 'The seat stays yours — come find us for the encore.'));
  setText('crGuest', T.t('{name} — and everyone in the audience', { name: name })); $('crGuest').setAttribute('data-tf-own', '');
  form.classList.add(yes ? 'torn' : 'put-away');
  setTimeout(function () { form.hidden = true; $('kept').hidden = false; $('rsvpHead').scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); measure(); follow(); }, RM ? 0 : 1000);
}

/* ---------- the projector's hum, only if asked for ---------- */
var amb = null, soundOn = false;
function hum() {
  var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
  if (!amb) {
    var ctx = new AC(), out = ctx.createGain(), len = ctx.sampleRate * 2, buf = ctx.createBuffer(1, len, ctx.sampleRate), ch = buf.getChannelData(0); out.gain.value = 0; out.connect(ctx.destination);
    for (var i = 0; i < len; i++) ch[i] = (Math.random() * 2 - 1) * (0.35 + 0.65 * Math.pow(1 - (i % (ctx.sampleRate / 24)) / (ctx.sampleRate / 24), 3));      // 24 frames a second through the gate
    var n = ctx.createBufferSource(), lp = ctx.createBiquadFilter(); n.buffer = buf; n.loop = true; lp.type = 'lowpass'; lp.frequency.value = 900; n.connect(lp); lp.connect(out); n.start(); amb = { ctx: ctx, out: out };
  }
  soundOn = !soundOn; if (soundOn) amb.ctx.resume(); amb.out.gain.linearRampToValueAtTime(soundOn ? .12 : 0, amb.ctx.currentTime + .8);
  $('soundBtn').setAttribute('aria-pressed', String(soundOn));
}
try { buildContent(); } catch (e) {}
follow();
})();
