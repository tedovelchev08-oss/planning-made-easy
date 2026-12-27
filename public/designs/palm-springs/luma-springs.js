/* ============================================================
   PALM SPRINGS
   ------------------------------------------------------------
   The motel's sign is dark, buzzes, stutters and catches: their names, in neon.
   Then the arrow to the place, their story in the pool, a door that opens for
   every moment of the day, and a key taken off the rack for each guest.
   Tubes are bent by _shared/neon.js; plumbing is _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, N = window.Neon, $ = K.$, T = K.T, txt = K.txt, body = document.body, PINK = '#ff3f78', WARM = '#ffb45c';
/* where the sign and the strip under it land in each render (sign-<shape>.json) */
var SIGN = {
  tall: { ratio: 9 / 16, at: [[.3080, .3612], [.6999, .3569], [.6722, .5099], [.2598, .4883]], board: [[.3468, .5368], [.5919, .5401], [.5927, .5682], [.3454, .5655]] },
  wide: { ratio: 16 / 9, at: [[.3841, .2218], [.6207, .2135], [.6038, .5055], [.3552, .4643]], board: [[.4077, .5566], [.5554, .5629], [.5558, .6163], [.4069, .6112]] }
}, FACE = "italic 300 $ Newsreader, 'Cormorant Garamond', Georgia, serif", here = '';
if (K.EDIT) body.classList.add('typing');

/* ---------- neon ---------- */
function tubes(el, w, x, y, scale, colour, thick, k) {                              /* dark glass, and over it the same glass alight */
  [0, 1].forEach(function (lit) { var c = K.make('canvas', lit ? 'lit k' + k : 'glass'); c.setAttribute('aria-hidden', 'true'); N.draw(c, w, scale, 60, colour, lit, thick); c.style.left = x - 60 + 'px'; c.style.top = y - 60 + 'px'; el.appendChild(c); });
}
function hang(el) {
  K.all('#' + el.id + ' canvas', function (c) { c.remove(); }); if (K.EDIT) return;
  var a = N.word(txt(el.querySelector('.one').textContent), FACE, 300), b = N.word(txt(el.querySelector('.two').textContent), FACE, 300), and = N.word('&', FACE, 300); if (!a || !b || !and) { body.classList.add('typing'); return; }
  var s = Math.min(1.04, 640 / a.w, 860 / b.w), sa = Math.min(1, 660 / a.w, s * 1.35), sb = Math.min(1, 880 / b.w, s * 1.35), y1 = 262, y2 = 525;
  tubes(el, a, 64, y1 - a.base * sa, sa, PINK, 9, 1); tubes(el, and, Math.min(64 + a.w * sa + 34, 938 - and.w * .66), y1 - and.base * .66 - 6, .66, WARM, 7, 2); tubes(el, b, 940 - b.w * sb, y2 - b.base * sb, sb, PINK, 9, 3);
}
function heading(h) {                                                              /* a heading in one tube, unless it is too long for that */
  K.all('#' + h.id + ' canvas', function (c) { c.remove(); }); h.classList.remove('plain'); h.style.height = h.style.width = ''; if (K.EDIT || !h.offsetParent) return;
  var w = N.word(txt(h.textContent), FACE, 200), room = Math.min(innerWidth - 44, 760), s = w ? Math.min(.44, room / w.w) : 0; if (s < .2) { h.classList.add('plain'); return; }
  h.style.width = w.w * s + 'px'; h.style.height = w.h * s + 'px'; tubes(h, w, 0, 0, s, h.id === 'galleryHeading' ? '#58d6ff' : PINK, 3.4, 9);
}

function render(d) {
  var f = K.facts(d), set = K.set;
  set('inviteAbove', txt(d.inviteAbove)); set('inviteLine', txt(d.inviteLine));
  set('dayVenue', f.venue); set('dayAddr', f.address);
  set('storyHeadline', txt(d.storyHeadline)); set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); $('couple').hidden = !f.photo; if (f.photo) $('couple').firstChild.src = f.photo;
  K.off('story', !txt(d.story1) && !txt(d.story2) && !txt(d.storyHeadline) && !f.photo);
  set('scheduleHeading', txt(d.scheduleHeading) || T.t('Itinerary')); var list = $('tlItems'); list.textContent = ''; K.off('schedule', !f.schedule.length);
  f.schedule.forEach(function (s) {
    var li = K.make('li'), r = K.make('div', 'room'), door = K.make('button', 'door'); if (txt(s.time)) r.appendChild(K.make('b', '', txt(s.time))); r.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) r.appendChild(K.make('small', '', txt(s.venue)));
    if (K.real(s.photo)) { var i = K.make('img'); i.src = s.photo; i.alt = txt(s.title); i.loading = 'lazy'; r.appendChild(i); }
    door.type = 'button'; door.tabIndex = -1; door.setAttribute('aria-hidden', 'true'); door.appendChild(K.make('b', '', txt(s.time))); door.addEventListener('click', function () { li.classList.add('open'); }); li.appendChild(r); li.appendChild(door); list.appendChild(li);
  });
  set('galleryHeading', txt(d.galleryHeading) || T.t('A few of ours')); K.off('gallery', !f.gallery.length); var box = $('windows'); box.textContent = '';
  f.gallery.forEach(function (g) { var b = K.make('button'), i = K.make('img'); b.type = 'button'; i.src = g.photo; i.alt = txt(g.caption) || T.t('A photograph of the two of you'); i.loading = 'lazy'; b.appendChild(i); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); });
  set('replyHead', T.t('Take your key')); set('closingLine', txt(d.closingLine));
}

/* ---------- the sign, laid in the picture ---------- */
function fit() {
  [['hero', 'plate', 'sign', 'board'], ['closing', 'nightPlate', 'signNight', 'closingLine']].forEach(function (x, n) {
    var c = K.cover($(x[0]), $(x[1]), SIGN, function (s) { if (n) $('night').src = 'assets/off-' + s + '.webp'; else { $('offImg').src = 'assets/off-' + s + '.webp'; $('onImg').src = 'assets/on-' + s + '.webp'; if (body.classList.contains('settled')) roll(); } }); if (!c) return;
    K.lay($(x[2]), c.scene.at, c.w, c.h, 1000, 600); var b = $(x[3]); K.lay(b, c.scene.board, c.w, c.h, 1000, 206); if (document.activeElement !== b) K.shrink(b, 960, 30);
  });
}
function lights() { hang($('sign')); hang($('signNight')); K.all('.tube', heading); }

/* ---------- the opening ---------- */
var loop = $('loop'), timer = 0;
function roll() { if (K.RM || K.EDIT) return; body.classList.remove('playing'); loop.src = 'assets/on-' + $('hero').getAttribute('data-shape') + '.mp4'; var p = loop.play(); if (p && p.then) p.then(function () { body.classList.add('playing'); }, function () {}); }
function settle() { clearTimeout(timer); body.classList.remove('opening', 'power'); body.classList.add('settled'); body.style.overflow = ''; roll(); }
function open() { fit(); body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); setTimeout(function () { if (body.classList.contains('opening')) body.classList.add('power'); }, 700); timer = setTimeout(settle, 5000); }
$('introSkip').addEventListener('click', settle);

/* ---------- the little sign ---------- */
var tab = $('tab'), show = K.menu($('tabBtn'), $('rooms'), function (name, i) { var a = K.make('a'); a.appendChild(K.make('b', '', String(101 + i))); a.appendChild(K.make('span', '', name)); return a; }, 96);
function follow() {
  var vh = innerHeight, now = ''; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .5) now = x[1]; }); if ($('closing').getBoundingClientRect().top < vh * .4) now = '';
  var up = scrollY > vh * .6 && !!now; tab.classList.toggle('up', up); if (!up) show(false); if (now && now !== here) { here = now; $('tabWord').textContent = T.t(now); K.shrink($('tabWord'), 150, 12); $('tabBtn').classList.remove('swap'); void tab.offsetWidth; $('tabBtn').classList.add('swap'); }
}

/* ---------- the reply: a key for each guest ---------- */
var keys = $('keys'), hand = $('hand'), taken = [], COLS = ['coral', 'mustard', 'teal'], img = function (i) { return 'url(assets/key-' + COLS[i % 3] + '.webp)'; };
[0, 1, 2, 3, 4, 5].forEach(function (i) {
  var b = K.make('button'); b.type = 'button'; b.style.setProperty('--c', i % 3); b.style.setProperty('--r', i / 3 | 0); b.style.setProperty('--img', img(i)); b.appendChild(K.make('span', '', String(i + 1)));
  b.addEventListener('click', function () { var at = taken.indexOf(i); if (at >= 0) taken.splice(at, 1); else taken.push(i); if (!taken.length) return R.answer(''); R.said = 'yes'; R.bring(taken.length); R.answer('yes'); }); keys.appendChild(b);
});
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), i;
  if (!yes) taken = []; else { while (taken.length > R.many()) taken.pop(); for (i = 0; taken.length < Math.min(R.many(), most) && i < 6; i++) if (taken.indexOf(i) < 0) taken.push(i); }
  [].forEach.call(keys.children, function (b, k) { var t = taken.indexOf(k) >= 0; b.hidden = k >= most; b.classList.toggle('taken', t); b.setAttribute('aria-pressed', String(t)); b.setAttribute('aria-label', T.t('Key {n}', { n: k + 1 })); });
  while (hand.children.length > taken.length) hand.lastChild.remove(); taken.forEach(function (k, n) { var e = hand.children[n]; if (!e) { e = K.make('div', 'key'); e.appendChild(K.make('span')); hand.appendChild(e); } e.style.setProperty('--img', img(k)); e.firstChild.textContent = txt(party[n]) || String(k + 1); });
  $('vacancy').setAttribute('aria-pressed', String(R.said === 'no')); K.set('vacancySay', T.t(R.said === 'no' ? 'Change your reply' : 'Can’t make it? Light the NO.'));
  K.set('say', T.t(R.said === 'no' ? 'Your room will be empty' : most > 1 ? 'One key for each of you who is coming' : 'Take the key to say yes')); K.set('bellSay', T.t(R.said === 'no' ? 'Ring to let us know' : 'Ring to check in'));
}
var R = K.reply({ undecided: 'Take a key first, or light the NO.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); K.all('#keys button', function (b) { b.disabled = true; }); K.set('goneSay', T.t(yes ? 'You’re checked in. See you by the pool.' : 'Thank you for telling us. You will be missed.')); $('gone').hidden = false; (yes ? hand : $('vacancy')).scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); follow(); } });
$('vacancy').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });
/* the bell rings (made here: a struck brass dome is a few high notes dying away) */
$('rsvpSubmit').addEventListener('click', function () {
  var A = window.AudioContext || window.webkitAudioContext; if (!A || !R.name() || !R.said) return;
  try { var a = new A(), t = a.currentTime, out = a.createGain(); out.gain.value = .16; out.connect(a.destination); [[2093, 1, 1.9], [4310, .45, 1.1], [5588, .3, .8], [7902, .16, .4]].forEach(function (n) { var o = a.createOscillator(), g = a.createGain(); o.frequency.value = n[0]; g.gain.setValueAtTime(n[1], t); g.gain.exponentialRampToValueAtTime(.0005, t + n[2]); o.connect(g); g.connect(out); o.start(t); o.stop(t + n[2]); }); setTimeout(function () { a.close(); }, 2300); } catch (e) {}
});
R.draw();

/* ---------- start ---------- */
function measure() { fit(); lights(); follow(); }
K.onScroll(follow); K.onResize(measure); K.after = measure;
K.near($('story'), function () { if (K.RM) return; var w = $('water'); w.src = 'assets/water.mp4'; var p = w.play(); if (p) p.catch(function () {}); }, '300px');
K.start(function (d) {
  render(d); R.draw(); K.opening(open, settle); measure(); K.reveal('.rise');
  var doors = $('tlItems').children; if (K.RM || K.EDIT || !('IntersectionObserver' in window)) return [].forEach.call(doors, function (l) { l.classList.add('open'); });
  var io = new IntersectionObserver(function (es) { es.filter(function (e) { return e.isIntersecting; }).forEach(function (e, n) { io.unobserve(e.target); setTimeout(function () { e.target.classList.add('open'); }, 350 + n * 260); }); }, { threshold: .72 }); [].forEach.call(doors, function (l) { io.observe(l); });
});
})();
