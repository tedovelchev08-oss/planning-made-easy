/* ============================================================
   UNDER THE SURFACE on Twofold (window.lumaBoot)
   The water climbs over the lens and there are their names, written in light. The page is a
   dive: a shoal draws the day, a manta crosses the hours as the blue goes dark, shells open on
   the sand with a pearl for each guest, and then up, through the surface, into the evening.
   Plumbing is _shared/kit.js, the water dive.js; what swims is drawn here.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit; if (!window.lumaBoot || !K) return;
var $ = K.$, txt = K.txt, T = K.T, body = document.body, wide = innerWidth > innerHeight, Q = '?v=1';
var RATIO = { tall: 9 / 16, wide: 16 / 9 }, HORIZON = { tall: .43, wide: .36 };
/* the water at each depth: its colour at the top and the foot of the screen, how much sun, how far into the dark */
var DEPTH = [['hero', [.34, .64, .69], [.16, .52, .60], 1, 0, 0], ['the-day', [.13, .50, .59], [.03, .35, .48], .85, 0, 6], ['story', [.05, .37, .50], [.015, .25, .40], .55, .1, 12], ['schedule', [.03, .28, .43], [.01, .16, .31], .32, .3, 18], ['deepest', [.01, .11, .22], [.004, .045, .12], .05, 1, 30], ['gallery', [.01, .11, .22], [.004, .06, .14], .06, .9, 32], ['rsvp', [.008, .155, .265], [.01, .20, .31], .22, .35, 34], ['tf-know', [.02, .27, .40], [.01, .19, .32], .4, .15, 16], ['luma-registry', [.05, .38, .50], [.02, .28, .41], .6, .05, 8], ['closing', [.20, .56, .63], [.06, .42, .52], .9, 0, 0]];

/* ---------- their words ---------- */
function render(d) {
  var f = K.facts(d); K.set('cardAbove', txt(d.cardAbove) || T.t('Together with their families')); K.set('storyHeadline', txt(d.storyHeadline)); K.set('storyP1', txt(d.story1 || d.story)); K.set('storyP2', txt(d.story2)); K.set('closingLine', txt(d.closingLine) || T.t('Come up for air. We’ll be there.'));
  K.set('dayVenue', f.venue); K.set('dayAddr', f.address); ['cardAbove', 'storyHeadline', 'storyP1', 'storyP2', 'dayVenue', 'dayAddr', 'rowTime', 'rowDress'].forEach(function (i) { $(i).hidden = !$(i).textContent && !K.EDIT; });
  $('school').hidden = !f.iso; K.off('story', !K.EDIT && !txt(d.storyHeadline) && !txt(d.story1 || d.story) && !txt(d.story2));
  var list = $('tlItems'); list.textContent = ''; f.schedule.forEach(function (s) { var li = K.make('li', 'rise'); if (txt(s.time)) li.appendChild(K.make('b', '', txt(s.time))); li.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(K.make('small', '', txt(s.venue))); if (K.real(s.photo)) { var g = K.make('img'); g.src = s.photo; g.alt = txt(s.title); g.loading = 'lazy'; li.appendChild(g); } list.appendChild(li); }); K.off('schedule', !f.schedule.length);
  var box = $('drops'); box.textContent = ''; f.gallery.forEach(function (g) { var b = K.make('button', 'drop bub'); b.type = 'button'; var i = K.make('img'); i.src = g.photo; i.alt = txt(g.caption) || T.t('Photograph'); i.loading = 'lazy'; b.appendChild(i); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); }); K.off('gallery', !f.gallery.length);
  var c = txt(d.rsvpEmailText); K.set('contact', c); $('ask').hidden = !c && !K.EDIT; $('hashtag').hidden = !txt(d.hashtag) && !K.EDIT; K.set('hashtag', txt(d.hashtag)); body.classList.toggle('no-date', !f.iso);
}

/* ---------- the water ---------- */
var S = window.Dive ? Dive($('water')) : null, shape = '', line = -200, lit = 0, plain = !S || K.EDIT; body.classList.toggle('dry', !S); body.classList.toggle('plain', plain);
function dress() { var now = innerWidth > innerHeight ? 'wide' : 'tall'; if (now === shape) return; shape = now; body.setAttribute('data-shape', now); if (S) { S.set({ ratio: RATIO[now], horizon: HORIZON[now] }); S.load({ over: 'assets/over-' + now + '.webp' + Q, under: 'assets/under-' + now + '.webp' + Q, bed: 'assets/bed-' + now + '.webp' + Q }); } }
function mix(a, b, k) { return a.map(function (v, i) { return v + (b[i] - v) * k; }); }
function depth() {
  var mid = innerHeight * .5, stops = [], i; DEPTH.forEach(function (x) { var e = $(x[0]); if (!e || !e.offsetHeight) return; var r = e.getBoundingClientRect(); stops.push([x[0] === 'deepest' ? r.top : r.top + Math.min(r.height * .5, innerHeight * .55), x]); }); stops.sort(function (p, q) { return p[0] - q[0]; });
  if (!stops.length) stops = [[0, DEPTH[0]]]; for (i = 0; i < stops.length - 1 && stops[i + 1][0] < mid; i++); var A = stops[i], B = stops[Math.min(i + 1, stops.length - 1)], k = A === B ? 0 : K.clamp((mid - A[0]) / (B[0] - A[0]), 0, 1); A = A[1]; B = B[1]; return { a: mix(A[1], B[1], k), b: mix(A[2], B[2], k), ray: A[3] + (B[3] - A[3]) * k, deep: A[4] + (B[4] - A[4]) * k, metres: Math.round(A[5] + (B[5] - A[5]) * k) };
}
var here = '', menu = K.menu($('bubble'), $('chart'), function (name) { return K.make('a', '', name); }, 100), metres = -1;
function look() {
  var H = innerHeight, x = depth(), bed = $('rsvp').getBoundingClientRect(), end = $('closing').getBoundingClientRect(), n = $('names').getBoundingClientRect(), up = K.clamp((H * .38 - end.top) / (H * .8), 0, 1), o = {}; up = up * up * (3 - 2 * up);
  if (S) { var by = bed.height ? Math.max(0, bed.top) : 1e5; if (bed.height && bed.bottom < H) by = (H - bed.bottom) * 1.15; /* leaving it, the bed sinks away under them */ if (S.at) o.at = [n.left + S.at[0], n.top + S.at[1], S.at[2], S.at[3]]; o.a = x.a; o.b = x.b; o.ray = x.ray; o.deep = x.deep; o.upY = -scrollY * .9; o.upH = H * 1.02; o.bedY = by; o.bedH = H; o.warm = up > 0 ? 1 : 0; o.line = up > 0 ? -90 + (H * .70 + 90) * up : line; o.name = lit; S.set(o); }
  body.classList.toggle('up', up > .55);
  var now = ''; K.sections().forEach(function (s) { if (s[0].getBoundingClientRect().top < H * .5) now = s[1]; }); if (end.top < H * .3) now = ''; $('top').classList.toggle('shown', !!now); if (!now) menu(false); else { if (now !== here) { here = now; K.set('bubbleSay', T.t(now)); K.shrink($('bubbleSay'), 78, 12); } if (x.metres !== metres) { metres = x.metres; K.set('metres', metres + ' m'); } }
}

/* ---------- what swims ---------- */
var life = $('life'), c = life.getContext && life.getContext('2d'), pics = {}, fish = [], bubbles = [], W = 0, H = 0, D = 1, then = 0, formed = 0, scare = 0;
function pic(name) { var i = new Image(); i.src = 'assets/' + name + '.webp' + Q; pics[name] = i; return i; } function has(n) { return pics[n] && pics[n].complete && pics[n].naturalWidth; }
function size() { W = innerWidth; H = life.clientHeight || innerHeight; D = Math.min(1.75, window.devicePixelRatio || 1); life.width = Math.round(W * D); life.height = Math.round(H * D); }
/* where each fish belongs: the number, read back from its own letters */
function shoal() {
  var box = $('school'), w = box.clientWidth, h = box.clientHeight, day = $('dayNumber').textContent; if (!w || !h || !day || !c) return; var k = document.createElement('canvas'), x = k.getContext('2d', { willReadFrequently: true }), most = innerWidth < 700 ? 330 : 460, s = Math.min(h * .98, w * (day.length > 1 ? .80 : 1.1)), P = [], step = 8, i, j; k.width = w; k.height = h; x.font = '400 ' + s + 'px Marcellus, serif'; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; if ('letterSpacing' in x) x.letterSpacing = s * .05 + 'px'; x.lineWidth = s * .02; x.lineJoin = 'round'; x.strokeText(day, w / 2, h / 2 + s * .35); x.fillText(day, w / 2, h / 2 + s * .35); var px = x.getImageData(0, 0, w, h).data;
  do { P = []; step += .5; for (j = 0; j < h / (step * .82); j++) for (i = 0; i < w / (step * 1.25); i++) { var X = Math.round((i + (j % 2) * .5) * step * 1.25), Y = Math.round(j * step * .82); if (X < w && Y < h && px[(Y * w + X) * 4 + 3] > 120) P.push([X, Y]); } } while (P.length > most); 
  P.sort(function () { return Math.random() - .5; }); fish.length = Math.min(fish.length, P.length); P.forEach(function (p, n) { var a = Math.random() * 6.28, r = Math.sqrt(Math.random()), f = fish[n] || (fish[n] = { x: -80 - Math.random() * 260, y: h * Math.random(), vx: 3, vy: 0, a: 0 }); f.tx = p[0]; f.ty = p[1]; f.ox = Math.cos(a) * r * w * .42; f.oy = Math.sin(a) * r * h * .22; f.s = step * (2.35 + Math.random() * .6); f.p = Math.random() * 6.28; f.q = .7 + Math.random() * .6; });
}
function swim(t, dt) {
  var r = $('school').getBoundingClientRect(); if (!fish.length || r.bottom < -H * .4 || r.top > H * 1.5) return; var on = r.top < H * .62 && r.bottom > H * .12 && t > scare, w = r.width, h = r.height, cx = w * (.5 + .38 * Math.sin(t * .00042)), cy = h * (.5 + .16 * Math.sin(t * .00071)), dir = Math.cos(t * .00042) >= 0 ? 1 : -1, img = pics.fish, ok = has('fish'); formed += ((on ? 1 : 0) - formed) * .04;
  fish.forEach(function (f) {
    var X = on ? f.tx + Math.sin(t * .0016 * f.q + f.p) * 2.2 : cx + f.ox + Math.sin(t * .001 * f.q + f.p) * 16, Y = on ? f.ty + Math.cos(t * .0013 * f.q + f.p) * 1.5 : cy + f.oy, dx = X - f.x, dy = Y - f.y, d = Math.hypot(dx, dy) || 1, v = Math.min(t < scare ? 9 : 6.6, d * .055) * (.75 + .4 * f.q); f.vx += (dx / d * v - f.vx) * .085 * dt; f.vy += (dy / d * v - f.vy) * .085 * dt; f.x += f.vx * dt; f.y += f.vy * dt; var sp = Math.hypot(f.vx, f.vy), want = sp > .9 ? Math.atan2(f.vy, f.vx) : (on || dir > 0 ? 0 : Math.PI) + .10 * Math.sin(t * .002 * f.q + f.p), da = Math.atan2(Math.sin(want - f.a), Math.cos(want - f.a)); f.a += da * .13 * dt;
    if (!ok) return; var sx = r.left + f.x, sy = r.top + f.y; if (sy < -20 || sy > H + 20) return; c.save(); c.translate(sx, sy); c.rotate(f.a); var back = Math.cos(f.a) < 0 ? -1 : 1, sq = 1 + .07 * Math.sin(t * .018 * f.q + f.p); c.scale(-1, back); c.globalAlpha = .96; c.drawImage(img, -f.s / 2, -f.s * .22, f.s * sq, f.s * img.naturalHeight / img.naturalWidth); c.restore();
  });
}
function cell(name, n, x, y, s, a, al) { var i = pics[name]; if (!has(name)) return; var w = i.naturalWidth / 6, k = ((n % 24) + 24) % 24; c.save(); c.translate(x, y); c.rotate(a); c.globalAlpha = al; c.drawImage(i, k % 6 * w, Math.floor(k / 6) * w, w, w, -s / 2, -s / 2, s, s); c.restore(); }
var JELLY = [[.12, .46, .62, 0, .8], [.90, .60, .50, 9, .7], [.10, .76, .80, 15, .95], [.88, .90, .62, 4, .8], [.30, 1.02, .42, 20, .6]];
function beasts(t) {
  var s = $('schedule').getBoundingClientRect(), base = Math.min(W, 620); if (s.height) {
    var k = (H - s.top) / (s.height + H), m = K.clamp((k - .02) / .40, 0, 1); if (m > 0 && m < 1) { var z = Math.min(W * .95, 760); cell('manta', Math.floor(t / 95), W * 1.25 - m * W * 1.75, H * (.86 - m * .66) + Math.sin(t * .0007) * 8, z, -.95 + Math.sin(t * .0004) * .06, .92); }
    JELLY.forEach(function (j, n) { var q = base * j[2], y = s.top + s.height * j[1] - (H * .5 - (s.top + s.height * j[1])) * -.16 + Math.sin(t * .0005 + n) * 16; if (y > -q && y < H + q) cell('jelly', Math.floor(t / 88) + j[3], W * j[0] + Math.sin(t * .00033 + n * 2) * 14, y, q, Math.sin(t * .0004 + n) * .13, j[4]); });
  }
}
function burst(n, x, y, spread, up) { if (K.RM) return; for (var i = 0; i < n; i++) bubbles.push({ x: x + (Math.random() - .5) * spread, y: y + Math.random() * 90, r: 2 + Math.pow(Math.random(), 3) * 17, v: (1.1 + Math.random() * 2.2) * (up || 1), p: Math.random() * 6.28 }); if (bubbles.length > 260) bubbles.splice(0, bubbles.length - 260); }
var ball = (function () { var k = document.createElement('canvas'), x, g; k.width = k.height = 64; x = k.getContext && k.getContext('2d'); if (!x) return null; g = x.createRadialGradient(32, 32, 14, 32, 32, 31); g.addColorStop(0, 'rgba(255,255,255,.02)'); g.addColorStop(.75, 'rgba(210,255,250,.10)'); g.addColorStop(.93, 'rgba(235,255,252,.62)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); x.fillStyle = 'rgba(255,255,255,.92)'; x.beginPath(); x.ellipse(22, 19, 6.5, 3.8, -.7, 0, 7); x.fill(); x.fillStyle = 'rgba(255,255,255,.4)'; x.beginPath(); x.ellipse(43, 45, 4, 2.2, -.7, 0, 7); x.fill(); return k; })();
function froth(t, dt) { if (!ball) return; if (Math.random() < .008 * dt && line < 0) { var x = W * (.1 + Math.random() * .8); burst(2 + Math.random() * 4, x, H + 10, 26, .7); } for (var i = bubbles.length - 1; i >= 0; i--) { var b = bubbles[i]; b.y -= b.v * (1 + b.r * .06) * dt * 1.5; b.r *= 1.0006; if (b.y < -40 || (line > 0 && b.y < line)) { bubbles.splice(i, 1); continue; } var X = b.x + Math.sin(t * .004 + b.p) * (3 + b.r * .4); c.globalAlpha = .9; c.drawImage(ball, X - b.r, b.y - b.r, b.r * 2, b.r * 2 * (.93 + .06 * Math.sin(t * .011 + b.p))); } c.globalAlpha = 1; }
function frame(t) {
  if (document.hidden) { then = 0; return requestAnimationFrame(frame); } var dt = then ? Math.min(3, (t - then) / 16.7) : 1; then = t; if (S) { S.paced(t); look(); S.draw(t); }
  if (c) { c.setTransform(D, 0, 0, D, 0, 0); c.clearRect(0, 0, W, H); if (!body.classList.contains('up')) { beasts(t); swim(t, dt); } froth(t, dt); } requestAnimationFrame(frame);
}
$('school').addEventListener('pointerdown', function (e) { var r = $('school').getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; scare = performance.now() + 1500; fish.forEach(function (f) { var dx = f.x - x, dy = f.y - y, d = Math.hypot(dx, dy) + 12, k = Math.min(16, 900 / d); f.vx += dx / d * k; f.vy += dy / d * k; }); burst(7, e.clientX, e.clientY, 30); });

/* ---------- under ---------- */
function settle() { line = -200; lit = 1; body.classList.remove('opening'); body.classList.add('settled'); look(); if (S) S.draw(); }
function open() {
  var over = false, H0 = innerHeight; body.classList.add('opening'); line = H0 * .90; lit = 0; if (!S || K.RM) return settle(); $('introSkip').onclick = function () { over = true; settle(); }; var gone = false; function go() {
    if (gone || over) return; gone = true; var t0 = performance.now(), splashed = 0; (function step(t) { if (over) return; var s = (t - t0) / 1000, k = K.clamp((s - 1.0) / 2.3, 0, 1), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; line = H0 * (.90 - .035 * Math.sin(s * 2.2) * (1 - k)) - (H0 * .9 + 170) * e; if (k > .25 && splashed < 14) { splashed++; burst(9, innerWidth / 2, H0 * .98, innerWidth * 1.1, 1.5); } lit = K.clamp((s - 2.9) / 2.0, 0, 1); lit = lit * lit * (3 - 2 * lit); if (s > 3.7) body.classList.add('open'); if (s < 5) requestAnimationFrame(step); else { over = true; settle(); } })(t0);
  }
  S.ready(go); setTimeout(go, 2500);
}

/* ---------- the reply: a shell for each guest ---------- */
var shells = $('shells'), opened = [], KIND = ['a', 'b', 'c', 'c', 'a', 'b'];
KIND.forEach(function (k, i) { var b = K.make('button', 'shell'); b.type = 'button'; ['shut', 'pearl'].forEach(function (w) { var m = K.make('img', w); m.src = 'assets/shell-' + k + (w === 'pearl' ? '-open' : '') + '.webp' + Q; m.alt = ''; b.appendChild(m); }); b.appendChild(K.make('span')); b.addEventListener('click', function () { var at = opened.indexOf(i), r = b.getBoundingClientRect(); if (at >= 0) opened.splice(at, 1); else { opened.push(i); burst(9, r.left + r.width / 2, r.top + r.height * .3, r.width * .4); } if (!opened.length) return R.answer(''); R.said = 'yes'; R.bring(opened.length); R.answer('yes'); }); shells.appendChild(b); });
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), i;
  if (!yes) opened = []; else { while (opened.length > R.many()) opened.pop(); for (i = 0; opened.length < Math.min(R.many(), most) && i < most; i++) if (opened.indexOf(i) < 0) opened.push(i); }
  shells.setAttribute('data-n', most); [].forEach.call(shells.children, function (b, k) { var n = opened.indexOf(k), t = n >= 0, w = b.lastChild; b.hidden = k >= most; b.classList.toggle('open', t); b.setAttribute('aria-pressed', String(t)); b.setAttribute('aria-label', T.t('Shell {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent'); w.textContent = t ? txt(party[n]).split(/\s+/)[0] : ''; K.shrink(w, w.clientWidth, 13); });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'We’ll miss you down here' : most > 1 ? 'Open a shell for each of you who is coming' : 'Open the shell to say yes')); K.set('sendSay', T.t('Let it rise'));
}
var R = K.reply({ undecided: 'Open a shell first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) { var b = $('rsvpSubmit').getBoundingClientRect(); burst(70, b.left + b.width / 2, b.top, 150, 1.6); $('rsvpSubmit').classList.add('away-up'); setTimeout(function () { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'It’s on its way up to us. See you there.' : 'It’s on its way up to us. Thank you for telling us.')); $('gone').hidden = false; $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); }, K.RM ? 0 : 1100); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

/* ---------- start ---------- */
function measure() { dress(); size(); var n = $('names'); n.style.fontSize = ''; var w = 0; [].forEach.call(n.children, function (e) { w = Math.max(w, e.offsetWidth); }); var room = innerWidth > innerHeight ? 0 : innerWidth - 44; if (room && w > room) n.style.fontSize = parseFloat(getComputedStyle(n).fontSize) * room / w + 'px'; if (S && !plain) S.names(n); shoal(); look(); if (S && K.RM) S.draw(); }
if (!K.EDIT) ['fish', 'manta', 'jelly'].forEach(pic); body.classList.toggle('swims', !!c && !K.RM && !K.EDIT && !!S);
K.onResize(measure); K.after = measure; if (K.RM || !S) K.onScroll(function () { look(); if (S) S.draw(); });
K.start(function (d) { render(d); R.draw(); measure(); K.opening(open, settle); K.reveal('.rise'); if (!K.RM && S) requestAnimationFrame(frame); });
})();
