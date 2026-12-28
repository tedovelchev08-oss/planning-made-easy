/* ============================================================
   THE TIDE
   ------------------------------------------------------------
   A wave runs up the beach and draws back, and there are their names. Every so
   often another one comes. Then the day, a letter out of a bottle, a line of foam
   for every moment, and the guest's own name in the sand: with a yes it is still
   there when the wave has gone, with a no the sea takes it.
   Letters and footprints are pressed by _shared/sand.js; plumbing is _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, N = window.Neon, S = window.Sand, $ = K.$, T = K.T, txt = K.txt, body = document.body, FPS = 20, LAST = 83;
/* where the sand for the names lands in each render, and how far down the picture the water's edge is in every frame (<shape>.json) */
var SHORE = {
  tall: { ratio: 9 / 16, at: [[0.14493, 0.49213], [0.85507, 0.49213], [1.13338, 0.72171], [-0.13338, 0.72171]], line: /*tall*/[0.4805,0.4964,0.5133,0.5315,0.551,0.5718,0.5941,0.6179,0.6433,0.6703,0.6991,0.7296,0.7617,0.7956,0.831,0.8678,0.9057,0.9446,0.9838,1.0231,1.0617,1.099,1.1344,1.1671,1.1964,1.2215,1.2421,1.2578,1.2683,1.2739,1.2752,1.2752,1.2752,1.2752,1.2752,1.2751,1.2701,1.258,1.2393,1.2151,1.1866,1.1546,1.1204,1.0848,1.0486,1.0124,0.9768,0.9421,0.9087,0.8768,0.8464,0.8177,0.7906,0.7652,0.7414,0.7191,0.6983,0.6789,0.6609,0.6441,0.6285,0.614,0.6005,0.5881,0.5765,0.5658,0.5559,0.5468,0.5383,0.5306,0.5235,0.517,0.5111,0.5058,0.501,0.4967,0.493,0.4897,0.4869,0.4847,0.4829,0.4816,0.4808,0.4805]/**/ },
  wide: { ratio: 16 / 9, at: [[0.33774, 0.58876], [0.66226, 0.58876], [0.77876, 0.88061], [0.22124, 0.88061]], line: /*wide*/[0.5734,0.5944,0.6166,0.6404,0.6657,0.6925,0.721,0.7513,0.7833,0.8172,0.8528,0.8902,0.9293,0.97,1.0121,1.0554,1.0995,1.144,1.1886,1.2325,1.2753,1.3162,1.3545,1.3895,1.4206,1.4471,1.4686,1.4849,1.4958,1.5015,1.5029,1.5029,1.5029,1.5029,1.5029,1.5028,1.4977,1.4851,1.4656,1.4403,1.4102,1.3762,1.3394,1.3006,1.2608,1.2206,1.1806,1.1412,1.1029,1.0659,1.0303,0.9964,0.9641,0.9335,0.9046,0.8774,0.8519,0.8279,0.8054,0.7844,0.7647,0.7464,0.7293,0.7134,0.6986,0.6848,0.672,0.6602,0.6493,0.6392,0.63,0.6215,0.6138,0.6067,0.6004,0.5948,0.5899,0.5856,0.5819,0.5789,0.5765,0.5748,0.5738,0.5734]/**/ }
}, WASH = /*wash*/[-0.197,-0.092,0.0087,0.1051,0.1973,0.2854,0.3693,0.4491,0.5248,0.5964,0.6641,0.7278,0.7876,0.8435,0.8955,0.9438,0.9883,1.0292,1.0664,1.1,1.1301,1.1568,1.1801,1.2001,1.2169,1.2306,1.2413,1.2491,1.2543,1.257,1.2576,1.2576,1.2576,1.2576,1.2576,1.2575,1.2552,1.2492,1.2398,1.2272,1.2114,1.1926,1.1711,1.1469,1.1202,1.0912,1.06,1.0267,0.9916,0.9548,0.9165,0.8767,0.8357,0.7936,0.7506,0.7068,0.6624,0.6176,0.5724,0.5271,0.4818,0.4367,0.3919,0.3476,0.3039,0.261,0.2191,0.1783,0.1387,0.1005,0.064,0.0291,-0.0038,-0.0348,-0.0635,-0.0898,-0.1136,-0.1348,-0.1532,-0.1685,-0.1807,-0.1896,-0.1951,-0.197]/**/, HAND = "italic 400 $ 'Cormorant Garamond', Georgia, serif", FIGURES = "italic 400 $ 'EB Garamond', Georgia, serif", here = '';
if (K.EDIT) body.classList.add('typing');

/* ---------- writing ---------- */
function press(el, w, x, y, scale, finger) { var c = K.make('canvas'); c.setAttribute('aria-hidden', 'true'); S.write(c, w, scale, 60, finger); c.style.left = x - 60 + 'px'; c.style.top = y - 60 + 'px'; el.appendChild(c); return c; }
function wipe(el) { [].forEach.call(el.querySelectorAll('canvas'), function (c) { c.remove(); }); }
/* the names one above the other in a box 1000 wide, the date below when there is one */
function names(el, finger) {
  var one = el.querySelector('.one'), two = el.querySelector('.two'), on = el.querySelector('.on'); wipe(el); if (K.EDIT || !txt(one.textContent) || !txt(two.textContent)) return;      /* the names may still be on their way */
  var a = N.word(txt(one.textContent), HAND, 300), b = N.word(txt(two.textContent), HAND, 300), and = N.word('&', HAND, 300); if (!a || !b || !and) { body.classList.add('typing'); return; }
  var row = 1240 / (a.w + b.w + 280), s = Math.min(1.12, 860 / a.w, 860 / b.w), mid = 500, y = 215;
  if (on && shape === 'wide' && row > .66) {                                          /* a wide shore has room for one line */
    row = Math.min(1.2, row); y = 330; var x = mid - (a.w + b.w + 280) * row / 2; press(el, a, x, y - a.base * row, row, finger); press(el, and, x + (a.w + 140) * row - and.w * .3, y - 10 - and.base * .6, .6, finger * .85); press(el, b, x + (a.w + 280) * row, y - b.base * row, row, finger); y += 45;
  } else { press(el, a, mid - a.w * s / 2, y - a.base * s, s, finger); y += Math.max(120, 150 * s); press(el, and, mid - and.w * .22, y - and.base * .44, .44, finger * .85); y += Math.max(150, 225 * s); press(el, b, mid - b.w * s / 2, y - b.base * s, s, finger); }
  if (on && txt(on.textContent)) { var d = N.word(txt(on.textContent), FIGURES, 200), q = Math.min(.50, 520 / d.w); press(el, d, mid - d.w * q / 2, y + 175 - d.base * q, q, finger * .40); }
}
function line(el, px, finger, room) {                                              /* one line in the page, or plain letters when it is too long to write */
  wipe(el); el.classList.remove('plain'); el.style.width = el.style.height = ''; if (K.EDIT || !el.offsetParent || !txt(el.textContent)) return;
  var say = txt(el.textContent), hand = /\d/.test(say) ? FIGURES : HAND, rows = [say], w = [N.word(say, hand, 200)], s = w[0] ? Math.min(px / 200, room / w[0].w) : 0, words = say.split(' ');
  if (s && s * 200 < px * .8 && words.length > 1) {                                  /* two rows, as even as they come */
    var cut = 1, best = 1e9; words.forEach(function (_, i) { if (!i) return; var d = Math.abs(words.slice(0, i).join(' ').length - words.slice(i).join(' ').length); if (d < best) { best = d; cut = i; } });
    rows = [words.slice(0, cut).join(' '), words.slice(cut).join(' ')]; w = rows.map(function (r) { return N.word(r, hand, 200); }); s = Math.min(px / 200, room / Math.max(w[0].w, w[1].w));
  }
  if (s * 200 < px * .55) { el.classList.add('plain'); return; }
  var wide = Math.max.apply(0, w.map(function (x) { return x.w; })) * s, step = 200 * s; el.style.width = wide + 'px'; el.style.height = step * w.length + step * .3 + 'px';
  w.forEach(function (x, i) { press(el, x, (wide - x.w * s) / 2, step * (i + .86) - x.base * s, s, Math.max(1.9, finger * s * 200 / px)); });
}

function render(d) {
  var f = K.facts(d), set = K.set;
  set('cardAbove', txt(d.cardAbove) || T.t('Together with their families')); set('cardLine', txt(d.cardLine)); set('dayVenue', f.venue); set('dayAddr', f.address);
  set('storyHeadline', txt(d.storyHeadline)); set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); $('couple').hidden = !f.photo; if (f.photo) $('couple').firstChild.src = f.photo;
  var told = txt(d.story1) || txt(d.story2) || txt(d.storyHeadline); K.off('story', !told && !f.photo); $('story').classList.toggle('untold', !told && !K.EDIT);
  var first = f.schedule.length ? txt(f.schedule[0].time) : ''; set('scheduleHeading', txt(d.scheduleHeading) || (first ? T.t('From {time}, as the tide comes in', { time: first }) : T.t('As the tide comes in'))); K.off('schedule', !f.schedule.length); var list = $('tlItems'); list.textContent = '';
  f.schedule.forEach(function (s, i) {
    var li = K.make('li', 'rise'); li.style.setProperty('--x', (i * 37 % 100) + '%'); if (txt(s.time)) li.appendChild(K.make('b', 'when', txt(s.time))); li.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(K.make('small', '', txt(s.venue)));
    if (K.real(s.photo)) { var i2 = K.make('img'); i2.src = s.photo; i2.alt = txt(s.title); i2.loading = 'lazy'; li.appendChild(i2); } list.appendChild(li);
    if (i === Math.min(1, f.schedule.length - 1)) { var pass = K.make('li', 'pass'), boat = K.make('img'); pass.setAttribute('aria-hidden', 'true'); boat.id = 'boat'; boat.src = 'assets/boat.webp'; boat.alt = ''; pass.appendChild(boat); list.appendChild(pass); }      /* somebody rows by */
  });
  set('galleryHeading', txt(d.galleryHeading) || T.t('A few of ours')); K.off('gallery', !f.gallery.length); var box = $('prints'); box.textContent = '';
  f.gallery.forEach(function (g) { var b = K.make('button', 'print'), i = K.make('img'); b.type = 'button'; i.src = g.photo; i.alt = txt(g.caption) || T.t('A photograph of the two of you'); i.loading = 'lazy'; b.appendChild(i); if (txt(g.caption)) b.appendChild(K.make('span', '', txt(g.caption))); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); });
  set('closingLine', txt(d.closingLine) || T.t('We can’t wait to celebrate with you'));
}

/* ---------- a wave ----------
   What is written shows only where the water isn't: below its edge, frame by frame. */
function dry(el, y) { el.style.setProperty('--w', y * 100 + '%'); }
function wave(film, behind, src, table, seen, done) {
  var live = true, step = function () { if (!live) return; var i = K.clamp(film.currentTime * FPS, 0, LAST), a = Math.floor(i), b = Math.min(LAST, a + 1); if (table.length > 1) { dry(behind, table[a] + (table[b] - table[a]) * (i - a)); if (seen) seen(i); } requestAnimationFrame(step); };
  return K.film(film, src, (LAST + 1) / FPS * 1000 - 60, step, function (failed) { live = false; dry(behind, -1); done(failed); });
}

/* ---------- the opening, and every so often another wave ---------- */
var film = $('wave'), behind = $('behind'), next = 0, stop = null, shape = 'tall';
function again() { clearTimeout(next); if (K.RM || K.EDIT) return; next = setTimeout(function () { if (document.hidden || scrollY > innerHeight * .5 || body.classList.contains('opening')) return again(); run(again); }, 9000); }
function run(then) { body.classList.remove('washing'); stop = wave(film, behind, 'assets/shore-' + shape + '.mp4', SHORE[shape].line, null, function () { body.classList.remove('washing'); stop = null; then(); }); film.addEventListener('playing', function () { body.classList.add('washing'); }, { once: true }); }
function settle() { body.classList.remove('opening'); body.classList.add('settled'); body.style.overflow = ''; again(); }
function open() {
  body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); var up = false, line = SHORE[shape].line;
  dry(behind, 2); body.classList.remove('washing'); film.addEventListener('playing', function () { body.classList.add('washing'); }, { once: true });
  stop = wave(film, behind, 'assets/shore-' + shape + '.mp4', line, function (i) { if (i > 33) up = true; if (!up) dry(behind, 2); }, function () { body.classList.remove('washing'); stop = null; if (body.classList.contains('opening')) settle(); });
}
$('introSkip').addEventListener('click', function () { if (stop) stop(); else settle(); });

/* ---------- the stone that rolls along the tide line ---------- */
var top_ = $('top'), stone = $('stone'), show = K.menu(stone, $('shore'), function (name) { var a = K.make('a'); a.appendChild(K.make('span', '', name)); return a; }, 110);
function follow() {
  var vh = innerHeight, now = ''; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .5) now = x[1]; }); if ($('closing').getBoundingClientRect().top < vh * .4) now = '';
  var up = scrollY > vh * .6 && !!now, far = K.clamp((scrollY - vh * .6) / Math.max(1, document.documentElement.scrollHeight - vh * 2.1), 0, 1); top_.classList.toggle('up', up); if (!up) show(false);
  alive(vh); stone.style.setProperty('--p', far.toFixed(4)); if (now && now !== here) { here = now; $('stoneWord').textContent = T.t(now); K.shrink($('stoneWord'), 142, 13); }
}

/* ---------- what happens on the way down ----------
   Two people have walked here; the tide really comes in for the hours, with starfish on
   the bottom, little fish that scatter when the water is touched, and somebody rowing by;
   a gull's shadow crosses the sand. */
var tideIn = null, tideEnd = null, passed = {}, fish = [], swimming = false, wake = 0;
function flood() {
  if (!window.Shallows) return; var o = { sand: 'assets/sand.webp', tile: 660, deep: [.045, .47, .50], reach: 300 };
  tideIn = Shallows($('shallows'), o); body.classList.toggle('wet', !!tideIn); if (tideIn) tideEnd = Shallows($('deep'), { sand: 'assets/sand.webp', tile: 660, deep: [.03, .30, .36], reach: 520, light: .8 }); body.classList.toggle('sealive', !!tideEnd);
}
function walkers() {                                                              /* two rows of steps that draw together */
  var box = $('steps'), W = box.clientWidth, n = 7; if (!W || box.children.length) return;
  for (var i = 0; i < n; i++) for (var s = 0; s < 2; s++) { var c = K.make('canvas'), k = i / (n - 1), side = s ? 1 : -1, size = s ? 88 : 76; S.feet(c, size, true); c.style.width = size * .92 + 'px'; c.style.height = size + 'px'; c.style.left = W / 2 + side * (Math.min(W * .30, 220) * Math.pow(1 - k, 1.5) + 50) - size * .46 + 'px'; c.style.top = 3 + i * 13.2 + (s ? 3 : 0) + '%'; c.style.transform = 'rotate(' + side * (1 - k) * 15 + 'deg)'; box.appendChild(c); }
}
function hatch(w, h) { fish = []; for (var i = 0; i < 13; i++) fish.push({ x: w * (.2 + .6 * (i * .618 % 1)), y: h * (.25 + .5 * (i * .382 % 1)), a: i * .3, v: .5, f: i * 1.7, size: 13 + i * 7 % 9 }); }
function swim(now) {
  if (!swimming) return; var c = $('fish'), w = c.clientWidth, h = c.clientHeight, r = Math.min(2, devicePixelRatio || 1), g = c.getContext('2d'); if (c.width !== Math.round(w * r)) { c.width = Math.round(w * r); c.height = Math.round(h * r); hatch(w, h); } g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, w, h);
  var t = now / 1000, lead = [w * (.5 + .42 * Math.sin(t * .23)), h * (.5 + .36 * Math.sin(t * .31 + 1))], cx = 0, cy = 0; fish.forEach(function (f) { cx += f.x / fish.length; cy += f.y / fish.length; });
  fish.forEach(function (f, i) {
    var tx = lead[0] + Math.sin(i * 2.4) * 60 - f.x, ty = lead[1] + Math.cos(i * 2.4) * 46 - f.y, want = Math.atan2(ty, tx), d = Math.atan2(Math.sin(want - f.a), Math.cos(want - f.a)); f.a += d * .025 + Math.sin(t * 2 + i) * .006; f.v += ((.55 + Math.min(1.1, Math.hypot(tx, ty) / 260)) - f.v) * .03; f.x += Math.cos(f.a) * f.v; f.y += Math.sin(f.a) * f.v; f.f += .12 + f.v * .13;
    if (f.y < sea0 + 60 || f.y > sea1 - 60) return;
    [[7, 12, 'rgba(8,58,62,.24)'], [0, 0, 'rgba(18,64,72,.80)']].forEach(function (k) {      /* its shadow on the bottom, then the fish */
      g.save(); g.translate(f.x + k[0], f.y + k[1]); g.rotate(f.a); g.fillStyle = k[2]; var L = f.size, s = Math.sin(f.f) * L * .20; g.beginPath(); g.moveTo(L, 0); g.bezierCurveTo(L * .6, -L * .26, -L * .3, -L * .20, -L * .8, s * .6); g.lineTo(-L * 1.25, s - L * .22); g.lineTo(-L * 1.12, s); g.lineTo(-L * 1.25, s + L * .22); g.lineTo(-L * .8, s * .6); g.bezierCurveTo(-L * .3, L * .20, L * .6, L * .26, L, 0); g.fill(); g.restore();
    });
  }); requestAnimationFrame(swim);
}
var sea0 = 0, sea1 = 0;
$('schedule').addEventListener('pointerdown', function (e) {
  if (!tideIn) return; var b = $('shallows').getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; if (y < sea0 || y > sea1) return; tideIn.touch(x, y); fish.forEach(function (f) { var dx = f.x - x, dy = f.y - y, l = Math.hypot(dx, dy); if (l < 220) { f.a = Math.atan2(dy, dx); f.v = 5.5 - l / 60; } });
});
function glide(name, from) { if (passed[name] || K.RM || K.EDIT) return; passed[name] = 1; var g = $('gull').cloneNode(true); g.id = ''; g.className = 'gull ' + from; body.appendChild(g); setTimeout(function () { g.remove(); }, 6500); }
function alive(vh) {
  K.all('#steps canvas', function (c) { c.classList.toggle('in', K.RM || c.getBoundingClientRect().top < vh * .80); });
  if ($('story').getBoundingClientRect().top < vh * .55) glide('story', 'east'); if ($('rsvp').getBoundingClientRect().top < vh * .3) glide('reply', 'west');
  $('camp').style.setProperty('--m', K.clamp(($('camp').getBoundingClientRect().top + $('camp').offsetHeight / 2) / vh - .5, -1, 1).toFixed(3));
  if (tideIn) {
    var box = $('schedule').getBoundingClientRect(), c = $('shallows').getBoundingClientRect(), head = $('scheduleHeading').getBoundingClientRect(), on = box.height && box.top < vh && box.bottom > 0; sea0 = head.bottom + 90 - c.top; sea1 = box.bottom - 110 - c.top; tideIn.edges(sea0, sea1, scrollY + c.top);
    if (K.RM) { if (on) tideIn.draw(); } else { tideIn.run(!!on); if (on && !swimming) { swimming = true; requestAnimationFrame(swim); } if (!on) swimming = false; }
    var pass = $('boat') && $('boat').parentNode.getBoundingClientRect(); if (pass && on) { var k = K.clamp((vh - pass.top) / (vh + pass.height), 0, 1), w = $('boat').offsetWidth, x = -w * .8 + (innerWidth + w * .7) * k * 1.02; $('boat').style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + ((.5 - k) * 70).toFixed(1) + 'px,0) rotate(' + (Math.sin(k * 9) * 2.4).toFixed(2) + 'deg)'; if (Math.abs(k - wake) > .07) { wake = k; tideIn.touch(x + w * .16, pass.top + pass.height / 2 - c.top + 14); } }
  }
  if (tideEnd) { var s = $('sea').getBoundingClientRect(), near = s.top < vh && s.bottom > 0; tideEnd.edges(70, 99999, scrollY + s.top); if (K.RM) { if (near) tideEnd.draw(); } else tideEnd.run(near); }
}
document.addEventListener('visibilitychange', function () { if (document.hidden) { swimming = false; if (tideIn) tideIn.run(false); if (tideEnd) tideEnd.run(false); } else follow(); });

/* ---------- the reply: a name in the sand ---------- */
var feet = $('feet'), written = $('written'), last = '';
[1, 2, 3, 4, 5, 6].forEach(function (n) { var b = K.make('button'); b.type = 'button'; b.appendChild(K.make('canvas')); b.addEventListener('click', function () { R.bring(n); R.answer('yes'); }); feet.appendChild(b); });
function sign(R) {
  var who = R.party().map(txt).filter(Boolean).slice(0, R.said === 'no' ? 1 : 6), blank = !who.length, size = $('patch').clientWidth, key = who.join('|') + size; if (key === last || !size) return; last = key; written.textContent = ''; written.classList.toggle('ghost', blank); if (blank) who = [T.t('Your name')];
  var tall = size * .60 / Math.max(2, who.length), px = Math.min(tall * .80, size * .22), marks = who.map(function (n) { return N.word(n, HAND, 200); }), y = size / 2 - tall * who.length / 2;
  marks.forEach(function (w, i) { if (!w) { var p = K.make('p', '', who[i]); written.appendChild(p); return; } var s = Math.min(px / 130, size * .74 / w.w); press(written, w, size / 2 - w.w * s / 2, y + tall * (i + .72) - w.base * s, s, Math.max(3, size * .0125 * Math.min(1, s * 1.6))); });
}
function draw(R) {
  var most = Math.min(6, R.most()), n = R.said === 'yes' ? R.many() : 0; sign(R);
  [].forEach.call(feet.children, function (b, i) { b.hidden = i >= most; b.classList.toggle('on', i < n); b.setAttribute('aria-pressed', String(i === n - 1)); b.setAttribute('aria-label', String(i + 1)); });
  $('stay').setAttribute('aria-pressed', String(R.said === 'yes')); $('wane').setAttribute('aria-pressed', String(R.said === 'no'));
}
function after(yes) { var g = $('gone'); K.set('goneSay', T.t(yes ? 'The sea has left it there. See you on the shore.' : 'The sea has taken it, gently. You will be missed.')); g.hidden = false; follow(); }
var R = K.reply({ undecided: 'Choose first: leave your name there, or let the sea take it.', change: draw, done: function (name, yes, r) {
  r.form.classList.add('sent'); var patch = $('patch'), under = $('patchBehind'), gone = false; patch.scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' });
  function end() { patch.classList.remove('washing'); patch.classList.add('washed'); if (!yes) written.textContent = ''; after(yes); } if (K.RM) return end();
  setTimeout(function () { wave($('wash'), under, 'assets/wash.mp4', WASH, function (i) { patch.classList.add('washing'); if (i > 34 && !yes && !gone) { gone = true; written.textContent = ''; } }, end); }, 650);
} });
$('stay').addEventListener('click', function () { R.answer(R.said === 'yes' ? '' : 'yes'); }); $('wane').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

/* ---------- start ---------- */
function fit() { var c = K.cover($('hero'), $('plate'), SHORE, function (s) { shape = s; $('beach').src = 'assets/shore-' + s + '.webp'; }); if (c) K.lay($('names'), c.scene.at, c.w, c.h, 1000, 640); K.all('#namesEnd', function (e) { e.style.transform = 'scale(' + Math.min(.72, innerWidth / 1000 * .98) + ')'; }); }
function pen() {
  names($('names'), 15); var room = Math.min(innerWidth - 40, 900), big = Math.min(1, innerWidth / 640); K.all('h2.line', function (h) { line(h, 62 + 26 * big, 4.6, room); }); line($('num'), Math.min(330, innerWidth * .66), Math.min(17, innerWidth * .034), innerWidth); K.all('.when', function (b) { if (tideIn) wipe(b); else line(b, 58, 3.6, 260); });
  names($('namesEnd'), 15); K.all('#feet canvas', function (c) { if (!c.width || c.width === 300) S.feet(c, 92); }); last = ''; sign(R);
}
function measure() { fit(); pen(); walkers(); follow(); }
K.onScroll(follow); K.onResize(measure); K.after = measure;
if (document.fonts && document.fonts.load) document.fonts.load("italic 40px 'EB Garamond'", "0123456789").then(function () { if (K.after) K.after(); }, function () {});
K.start(function (d) { flood(); render(d); R.draw(); fit(); K.opening(open, settle); measure(); K.reveal('.rise'); });
})();
