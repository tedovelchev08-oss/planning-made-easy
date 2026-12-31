/* ============================================================
   PALM SPRINGS: the ocean strip
   ------------------------------------------------------------
   Down a wet road between the hotels to an arch, where the names catch. Then a
   sun going into the bay, their story in a pool, and the hours: the page drives
   a pink car along the strip and every hotel lights its sign as it is passed.
   A guest replies by taking a seat in the car.
   Tubes are bent by _shared/neon.js; plumbing is _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, N = window.Neon, $ = K.$, T = K.T, txt = K.txt, body = document.body, PINK = '#ff2f7d', BLUE = '#45d4ff', WARM = '#ffb045';
/* where the arch and the strip under it land in each render, and the sign on a hotel's roof (<scene>.json) */
var SIGN = {
  tall: { ratio: 9 / 16, at: /*tall*/[[0.11357,0.36412],[0.88643,0.36412],[0.91742,0.52851],[0.08258,0.52851]], board: [[0.30735,0.56689],[0.69265,0.56689],[0.69524,0.59716],[0.30476,0.59716]]/**/ },
  wide: { ratio: 16 / 9, at: /*wide*/[[0.27144,0.19429],[0.72856,0.19429],[0.74436,0.50131],[0.25564,0.50131]], board: [[0.38749,0.5721],[0.61251,0.5721],[0.6138,0.62768],[0.3862,0.62768]]/**/ }
}, ROOF = /*front*/[[0.17548,0.16326],[0.82452,0.16326],[0.82657,0.31191],[0.17343,0.31191]]/**/, FACE = "italic 300 $ Newsreader, 'Cormorant Garamond', Georgia, serif", here = '';
if (K.EDIT) body.classList.add('typing');

/* ---------- neon ---------- */
function tubes(el, w, x, y, scale, colour, thick, k, pad) {                         /* dark glass, and over it the same glass alight */
  pad = pad || 60; [0, 1].forEach(function (lit) { var c = K.make('canvas', lit ? 'lit k' + k : 'glass'); c.setAttribute('aria-hidden', 'true'); N.draw(c, w, scale, pad, colour, lit, thick); c.style.left = x - pad + 'px'; c.style.top = y - pad + 'px'; el.appendChild(c); });
}
function clear(el) { [].slice.call(el.querySelectorAll('canvas')).forEach(function (c) { c.remove(); }); }
function hang(el) {                                                                /* one line under the arch, or two when the names are long */
  clear(el); if (K.EDIT) return;
  var a = N.word(txt(el.querySelector('.one').textContent), FACE, 300), b = N.word(txt(el.querySelector('.two').textContent), FACE, 300), and = N.word('&', FACE, 300); if (!a || !b || !and) { body.classList.add('typing'); return; }
  var gap = 62, one = Math.min(.92, 960 / (a.w + b.w + and.w * .72 + gap * 2)), two = Math.min(.60, 930 / Math.max(a.w, b.w)), s, x, y;
  if (one >= two * .74) { s = one; x = (1000 - (a.w + b.w + and.w * .72 + gap * 2) * s) / 2; y = 196 + 100 * s; tubes(el, a, x, y - a.base * s, s, PINK, 9, 1); x += (a.w + gap) * s; tubes(el, and, x, y - and.base * s * .72, s * .72, WARM, 7, 2); x += (and.w * .72 + gap) * s; tubes(el, b, x, y - b.base * s, s, PINK, 9, 3); return; }
  s = two; tubes(el, a, 30, 158 - a.base * s, s, PINK, 8, 1); tubes(el, b, 970 - b.w * s, 352 - b.base * s, s, PINK, 8, 3); if (30 + a.w * s + and.w * .5 < 960) tubes(el, and, 30 + a.w * s + 26, 158 - and.base * .5, .5, WARM, 6, 2);
}
function bend(h, px, room, colour, thick) {                                        /* one line in one tube, unless it is too long for that */
  clear(h); h.classList.remove('plain'); h.style.height = h.style.width = ''; if (K.EDIT || !h.offsetParent) return;
  var w = N.word(txt(h.textContent), FACE, 200), s = w ? Math.min(px / 200, room / w.w) : 0; if (s < Math.min(.2, px / 400)) { h.classList.add('plain'); return; }
  h.style.width = w.w * s + 'px'; h.style.height = w.h * s + 'px'; tubes(h, w, 0, 0, s, colour, thick, 9);
}

function render(d) {
  var f = K.facts(d), set = K.set;
  set('inviteAbove', txt(d.inviteAbove)); set('inviteLine', txt(d.inviteLine));
  set('dayVenue', f.venue); set('dayAddr', f.address); $('the-day').classList.toggle('dateless', !f.iso);
  set('storyHeadline', txt(d.storyHeadline)); set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); $('couple').hidden = !f.photo; if (f.photo) $('couple').firstChild.src = f.photo;
  K.off('story', !txt(d.story1) && !txt(d.story2) && !txt(d.storyHeadline) && !f.photo);
  set('scheduleHeading', txt(d.scheduleHeading) || T.t('Itinerary')); var list = $('tlItems'); list.textContent = ''; $('trees').textContent = ''; K.off('schedule', !f.schedule.length);
  f.schedule.forEach(function (s, i) {
    var li = K.make('li'), kind = 'abc'[i % 3], bill = K.make('div', 'bill'); ['', 'on'].forEach(function (on) { var im = K.make('img', on); im.src = 'assets/front-' + kind + on + '.webp'; im.alt = ''; im.loading = 'lazy'; li.appendChild(im); });
    if (txt(s.time)) bill.appendChild(K.make('b', '', txt(s.time))); bill.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) bill.appendChild(K.make('small', '', txt(s.venue))); li.appendChild(bill);
    if (K.real(s.photo)) { var p = K.make('img', 'snap'); p.src = s.photo; p.alt = txt(s.title); p.loading = 'lazy'; li.appendChild(p); } list.appendChild(li);
  });
  for (var i = 0; i <= f.schedule.length; i++) { var t = K.make('img'); t.src = 'assets/tree.webp'; t.alt = ''; t.loading = 'lazy'; $('trees').appendChild(t); }
  set('galleryHeading', txt(d.galleryHeading) || T.t('A few of ours')); K.off('gallery', !f.gallery.length); var box = $('windows'); box.textContent = '';
  f.gallery.forEach(function (g) { var b = K.make('button'), i = K.make('img'); b.type = 'button'; i.src = g.photo; i.alt = txt(g.caption) || T.t('A photograph of the two of you'); i.loading = 'lazy'; b.appendChild(i); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); });
  set('replyHead', T.t('Hop in')); set('closingLine', txt(d.closingLine));
}

/* ---------- the arch, laid in the picture ---------- */
function fit() {
  [['hero', 'plate', 'sign', 'board'], ['closing', 'nightPlate', 'signNight', 'closingLine']].forEach(function (x, n) {
    var c = K.cover($(x[0]), $(x[1]), SIGN, function (s) { if (n) $('night').src = 'assets/late-' + s + '.webp'; else { $('offImg').src = 'assets/drive-' + s + '.webp'; $('onImg').src = 'assets/lit-' + s + '.webp'; $('bayImg').src = 'assets/bay-' + s + '.webp'; $('film').poster = 'assets/start-' + s + '.webp'; } }); if (!c) return;
    K.lay($(x[2]), c.scene.at, c.w, c.h, 1000, 392); var b = $(x[3]); K.lay(b, c.scene.board, c.w, c.h, 1000, 140); if (document.activeElement !== b) K.shrink(b, 940, 30);
  });
}
function lights() { hang($('sign')); hang($('signNight')); K.all('.tube', function (h) { bend(h, 88, Math.min(innerWidth - 44, 760), h.id === 'galleryHeading' ? BLUE : PINK, 3.4); }); bend($('num'), Math.min(230, innerWidth * .5), innerWidth * .7, '#ff5a3c', 6); }

/* ---------- the opening: a drive down the strip, and the arch buzzes, stutters and catches ---------- */
var film = $('film'), stop = null, timer = 0, driving = !(K.RM || K.QUIET || K.EDIT);
function settle() { clearTimeout(timer); if (stop) { var s = stop; stop = null; s(); } film.pause(); body.classList.remove('opening', 'driving', 'power'); body.classList.add('settled'); body.style.overflow = ''; if (driving) { driving = false; measure(); } else follow(); }
function power() { stop = null; if (!body.classList.contains('opening')) return; body.classList.remove('driving'); body.classList.add('power'); timer = setTimeout(settle, 4200); }
function open() { fit(); body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); stop = K.film(film, 'assets/drive-' + $('hero').getAttribute('data-shape') + '.mp4', 4250, function () { body.classList.add('driving'); }, power); }
$('introSkip').addEventListener('click', settle);

/* ---------- the plate that follows the guest ---------- */
var tab = $('tab'), show = K.menu($('tabBtn'), $('rooms'), function (name) { var a = K.make('a'); a.appendChild(K.make('span', '', name)); return a; }, 96);
function follow() {
  var vh = innerHeight, now = ''; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .5) now = x[1]; }); if ($('closing').getBoundingClientRect().top < vh * .4) now = '';
  var up = scrollY > vh * .6 && !!now; tab.classList.toggle('up', up); if (!up) show(false); if (now && now !== here) { here = now; $('tabWord').textContent = T.t(now); K.shrink($('tabWord'), 108, 12); $('tabBtn').classList.remove('swap'); void tab.offsetWidth; $('tabBtn').classList.add('swap'); }
  if (body.classList.contains('settled') && !K.RM && !K.EDIT) { var k = K.clamp(scrollY / vh, 0, 1); $('plate').style.transform = 'translate(-50%,-50%) scale(' + (1 + .55 * k * k).toFixed(4) + ')'; }      /* on through the arch */
  drive();
}

/* ---------- along the strip ---------- */
var still = K.RM || K.EDIT, wide = 0, seen = -1, last = 0, lean = 0;
function street() {
  var box = $('cruise'), n = $('tlItems').children.length; box.classList.toggle('parked', still); if (!n) return; var h = $('view').clientHeight; wide = h * 1180 / 1990; if (still) wide = Math.min(innerWidth, 520);
  $('tlItems').style.setProperty('--w', wide + 'px'); box.style.height = still ? '' : h + (n - 1) * Math.max(420, h * .72) + 'px';
  [].forEach.call($('tlItems').children, function (li) { var b = li.querySelector('.bill'); K.lay(b, ROOF, wide, wide * 1990 / 1180, 1000, 392); var hour = b.querySelector('b'); if (hour) bend(hour, 138, 900, WARM, 6); K.all('.bill strong', function (s) { K.shrink(s, 940, 44); }); K.all('.bill small', function (s) { K.shrink(s, 940, 40); }); if (still) li.classList.add('open'); });
}
function drive() {
  if (still || !wide) return; var r = $('cruise').getBoundingClientRect(), n = $('tlItems').children.length, vh = $('view').clientHeight, W = $('view').clientWidth; if (r.top > vh * 1.2 || r.bottom < -vh * .2) return;
  var p = K.clamp(-r.top / Math.max(1, r.height - vh), 0, 1), into = K.clamp(-r.top / vh, -1, 0), out = K.clamp((vh - r.bottom) / vh, 0, 1), at = p * (n - 1), hold = Math.floor(at), q = at - hold, x = hold + q * q * q * (q * (q * 6 - 15) + 10);      /* it slows at every door */
  $('tlItems').style.transform = 'translate3d(' + (W / 2 - wide / 2 - x * wide).toFixed(1) + 'px,0,0)'; $('trees').style.transform = 'translate3d(' + (W / 2 - x * wide * 1.9).toFixed(1) + 'px,0,0)'; [].forEach.call($('trees').children, function (t, i) { t.style.left = (i - .5) * wide * 1.9 + 'px'; });
  lean = K.clamp((x - last) * 26, -1.2, 1.2); last = x; $('car').style.transform = 'translate3d(' + ((into + out * 1.15) * W * .95).toFixed(1) + 'px,' + (Math.sin(x * 21) * 1.2).toFixed(2) + 'px,0) rotate(' + (-lean * .5).toFixed(2) + 'deg)';
  var near = Math.round(x); if (into > -.55 && near !== seen) { seen = near; [].forEach.call($('tlItems').children, function (li, i) { if (i <= near) li.classList.add('open'); }); }
}

/* ---------- the reply: a seat for each guest ---------- */
var seats = $('seats'), taken = [];
[0, 1, 2, 3, 4, 5].forEach(function (i) {
  var b = K.make('button'); b.type = 'button'; b.style.setProperty('--c', i % 3 - 1); b.style.setProperty('--r', i / 3 | 0); b.style.setProperty('--hat', 'url(assets/hat' + (i % 2 ? '2' : '') + '.webp)'); b.style.setProperty('--turn', [12, -25, 40, -8, 30, -40][i] + 'deg'); b.appendChild(K.make('i')); b.appendChild(K.make('span'));
  b.addEventListener('click', function () { var at = taken.indexOf(i); if (at >= 0) taken.splice(at, 1); else taken.push(i); if (!taken.length) return R.answer(''); R.said = 'yes'; R.bring(taken.length); R.answer('yes'); }); seats.appendChild(b);
});
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), i;
  if (!yes) taken = []; else { while (taken.length > R.many()) taken.pop(); for (i = 0; taken.length < Math.min(R.many(), most) && i < 6; i++) if (taken.indexOf(i) < 0) taken.push(i); }
  [].forEach.call(seats.children, function (b, k) { var n = taken.indexOf(k), t = n >= 0; b.disabled = !t && taken.length >= most && most > 1 || R.form.classList.contains('sent'); b.classList.toggle('taken', t); b.setAttribute('aria-pressed', String(t)); b.setAttribute('aria-label', T.t('Seat {n}', { n: k + 1 })); b.lastChild.textContent = t ? txt(party[n]).split(/\s+/)[0] : ''; });
  $('without').setAttribute('aria-pressed', String(R.said === 'no')); K.set('without', T.t(R.said === 'no' ? 'Change your reply' : 'Can’t make it? Drive on without me.'));
  K.set('say', T.t(R.said === 'no' ? 'We’ll keep your seat warm' : most > 1 ? 'Tap a seat for each of you who is coming' : 'Tap a seat to say yes')); K.set('startSay', T.t(R.said === 'no' ? 'Let us know' : 'Start the engine'));
}
var R = K.reply({ undecided: 'Tap a seat first, or let us drive on without you.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'You’re in. See you on the strip.' : 'Thank you for telling us. You will be missed.')); $('ride').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); setTimeout(function () { r.form.classList.add('away-we-go'); }, K.RM ? 0 : 900); setTimeout(function () { $('gone').hidden = false; follow(); }, K.RM ? 0 : 1900); } });
$('without').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });
/* the engine turns over, catches and settles (made here: a low saw, chopped by its cylinders) */
$('rsvpSubmit').addEventListener('click', function () {
  var A = window.AudioContext || window.webkitAudioContext; if (!A || !R.name() || R.said !== 'yes') return;
  try { var a = new A(), t = a.currentTime, out = a.createGain(), low = a.createBiquadFilter(), o = a.createOscillator(), chop = a.createOscillator(), g = a.createGain(), deep = a.createGain(); low.type = 'lowpass'; low.frequency.setValueAtTime(260, t); low.frequency.linearRampToValueAtTime(620, t + 1); low.frequency.linearRampToValueAtTime(280, t + 3); o.type = 'sawtooth'; chop.type = 'square'; o.frequency.setValueAtTime(38, t); chop.frequency.setValueAtTime(9, t); chop.frequency.setValueAtTime(9, t + .55); chop.frequency.linearRampToValueAtTime(46, t + .95); chop.frequency.linearRampToValueAtTime(24, t + 1.5); chop.frequency.linearRampToValueAtTime(60, t + 3); o.frequency.setValueAtTime(38, t + .55); o.frequency.linearRampToValueAtTime(92, t + .95); o.frequency.linearRampToValueAtTime(54, t + 1.5); o.frequency.linearRampToValueAtTime(120, t + 3); g.gain.value = .5; deep.gain.value = .4; chop.connect(deep); deep.connect(g.gain); out.gain.setValueAtTime(.0001, t); out.gain.linearRampToValueAtTime(.16, t + .1); out.gain.setValueAtTime(.16, t + 2); out.gain.exponentialRampToValueAtTime(.0005, t + 3.4); o.connect(g); g.connect(low); low.connect(out); out.connect(a.destination); o.start(t); chop.start(t); o.stop(t + 3.5); chop.stop(t + 3.5); setTimeout(function () { a.close(); }, 3800); } catch (e) {}
});
R.draw();

/* ---------- start ---------- */
/* the glow of the tubes is heavy to draw, and drawing it all as the film starts holds the film up for two seconds:
   until the drive is over only the arch is hung, and the rest of the strip after it (nobody can scroll yet) */
function measure() { fit(); if (driving) return hang($('sign')); street(); lights(); seen = -1; follow(); }
K.onScroll(follow); K.onResize(measure); K.after = measure;
K.near($('story'), function () { if (K.RM) return; var w = $('water'); w.src = 'assets/water.mp4'; var p = w.play(); if (p) p.catch(function () {}); }, '300px');
K.start(function (d) { render(d); R.draw(); K.opening(open, settle); measure(); K.reveal('.rise'); });
})();
