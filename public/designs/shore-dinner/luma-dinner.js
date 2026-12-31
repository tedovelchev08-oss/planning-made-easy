/* ============================================================
   DINNER ON THE SHORE on Twofold (window.lumaBoot)
   The sun is down; the candles on a long table by the sea catch one after another, and there
   are their names, sewn into the cloth. The evening goes on as the guest scrolls: a menu on a
   plate, the sky going blue, a candle that burns down through the hours, and a seat to take.
   Plumbing is _shared/kit.js, the light lamps.js, the needlework _shared/carve.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit; if (!window.lumaBoot || !K) return;
var $ = K.$, txt = K.txt, T = K.T, body = document.body, Q = '?v=1', still = K.RM || K.EDIT;
/* where each flame stands and where words go, printed by art/blender/invitations/shore_dinner.py */
var SCENES = /*scenes*/{"end-tall":{"ratio":0.5625,"expo":{"dusk":0,"night":1.2,"a":0.2,"b":0.2,"c":0.2,"lamp":0.5},"flames":[[0.4632,0.4569,0.0148,"a"],[0.5322,0.4099,0.0131,"a"],[0.4716,0.4118,0.0115,"a"],[0.5254,0.4134,0.0103,"b"],[0.4768,0.3834,0.0095,"b"],[0.5212,0.3871,0.0086,"b"],[0.4805,0.3903,0.0079,"c"],[0.5181,0.3685,0.0074,"c"],[0.4831,0.3725,0.0069,"c"],[-0.1036,1.0152,0.0268,"lamp"],[1.1812,1.0774,0.0287,"lamp"],[-0.1069,0.6085,0.0124,"lamp"],[1.073,0.584,0.0114,"lamp"]],"words":{"names":[[0.174,0.6196],[0.826,0.6196],[0.8137,0.7769],[0.1863,0.7769]]},"sea":[0.325,0.325]},"end-wide":{"ratio":1.77866,"expo":{"dusk":0,"night":1.2,"a":0.2,"b":0.2,"c":0.2,"lamp":0.5},"flames":[[0.4825,0.3815,0.0224,"a"],[0.5155,0.3199,0.02,"a"],[0.4861,0.3305,0.0179,"a"],[0.5126,0.339,0.0162,"b"],[0.4885,0.2967,0.0149,"b"],[0.5106,0.3067,0.0137,"b"],[0.4902,0.3152,0.0127,"c"],[0.5092,0.2831,0.0119,"c"],[0.4914,0.292,0.0111,"c"],[-0.0623,0.9367,0.0317,"lamp"],[1.0683,0.8908,0.0298,"lamp"],[0.1915,0.6647,0.0201,"lamp"],[0.7928,0.6305,0.0186,"lamp"]],"words":{"names":[[0.3452,0.6214],[0.6548,0.6214],[0.6504,0.8646],[0.3496,0.8646]]},"sea":[0.235,0.235]},"sea-tall":{"ratio":0.5625,"expo":{"dusk":0,"blue":0.4,"night":1.2},"flames":[],"words":{},"sea":[0.517,0.665]},"sea-wide":{"ratio":1.77866,"expo":{"dusk":0,"blue":0.4,"night":1.2},"flames":[],"words":{},"sea":[0.495,0.735]},"place-tall":{"ratio":0.5625,"expo":{"dusk":0,"a":-0.3,"b":-0.2},"flames":[[-0.0249,-0.037,0.0599,"a"],[0.5914,-0.2139,0.065,"a"],[-0.4516,-0.2226,0.0599,"b"],[1.5218,-0.333,0.0642,"b"],[2.388,-0.0801,0.0605,"b"],[-1.4908,-0.1302,0.0657,"b"]],"words":{"menu":[[0.2387,0.4051],[0.7613,0.4051],[0.8184,0.8059],[0.1816,0.8059]]}},"place-wide":{"ratio":1.77866,"expo":{"dusk":0,"a":-0.3,"b":-0.2},"flames":[[0.2594,-0.2674,0.092,"a"],[0.5415,-0.5132,0.0987,"a"],[0.0723,-0.507,0.0892,"b"],[0.9581,-0.6619,0.0954,"b"],[1.3624,-0.3256,0.0924,"b"],[-0.4142,-0.4078,0.1013,"b"]],"words":{"menu":[[0.3797,0.3817],[0.6203,0.3817],[0.653,0.9649],[0.347,0.9649]]}},"seats":{"ratio":0.75,"expo":{"night":1.6,"s0":0,"s1":0,"s2":0,"s3":0,"s4":0,"s5":0},"flames":[[0.4644,0.175,0.0112,"s0"],[0.5355,0.175,0.0112,"s1"],[0.4601,0.3634,0.0114,"s2"],[0.5399,0.3634,0.0114,"s3"],[0.4546,0.604,0.0114,"s4"],[0.5454,0.604,0.0114,"s5"]],"words":{"n0":[[0.2667,0.3017],[0.4317,0.3017],[0.4308,0.3236],[0.2636,0.3236]],"n1":[[0.5683,0.3017],[0.7333,0.3017],[0.7364,0.3236],[0.5692,0.3236]],"n2":[[0.2385,0.5042],[0.4234,0.5042],[0.4223,0.5319],[0.2346,0.5319]],"n3":[[0.5766,0.5042],[0.7615,0.5042],[0.7654,0.5319],[0.5777,0.5319]],"n4":[[0.2025,0.7625],[0.4128,0.7625],[0.4114,0.7983],[0.1975,0.7983]],"n5":[[0.5871,0.7625],[0.7975,0.7625],[0.8025,0.7983],[0.5886,0.7983]]}}}/*end*/;
var LIT = { dusk: .55, night: 0, a: 1, b: 1, c: 1, lamp: 2.2, stars: 0 }, LATE = { dusk: 0, night: 1, a: 1.1, b: 1.1, c: 1.1, lamp: 2.2, stars: 1 };
function shape() { return innerWidth > innerHeight ? 'wide' : 'tall'; }

/* ---------- their words ---------- */
function render(d) {
  var f = K.facts(d); K.set('cardAbove', txt(d.cardAbove) || T.t('Together with their families')); K.set('storyHeadline', txt(d.storyHeadline)); K.set('storyP1', txt(d.story1 || d.story)); K.set('storyP2', txt(d.story2)); K.set('closingLine', txt(d.closingLine) || T.t('Come hungry. Stay late.'));
  K.set('dayVenue', f.venue); K.set('dayAddr', f.address); ['cardAbove', 'storyHeadline', 'storyP1', 'storyP2', 'dayVenue', 'dayAddr', 'rowTime', 'rowDress'].forEach(function (i) { $(i).hidden = !$(i).textContent && !K.EDIT; }); $('menuDate').hidden = !f.iso;
  K.off('story', !K.EDIT && !txt(d.storyHeadline) && !txt(d.story1 || d.story) && !txt(d.story2));
  var list = $('tlItems'); list.textContent = ''; f.schedule.forEach(function (s) { var li = K.make('li', 'rise'); if (txt(s.time)) li.appendChild(K.make('b', '', txt(s.time))); li.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(K.make('small', '', txt(s.venue))); if (K.real(s.photo)) { var g = K.make('img'); g.src = s.photo; g.alt = txt(s.title); g.loading = 'lazy'; li.appendChild(g); } list.appendChild(li); }); K.off('schedule', !f.schedule.length);
  var box = $('prints'); box.textContent = ''; f.gallery.forEach(function (g) { var b = K.make('button', 'print rise'); b.type = 'button'; var i = K.make('img'); i.src = g.photo; i.alt = txt(g.caption) || T.t('Photograph'); i.loading = 'lazy'; b.appendChild(i); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); }); K.off('gallery', !f.gallery.length);
  var c = txt(d.rsvpEmailText); K.set('contact', c); $('ask').hidden = !c && !K.EDIT; $('hashtag').hidden = !txt(d.hashtag) && !K.EDIT; K.set('hashtag', txt(d.hashtag));
}

/* ---------- the pictures and their lights ---------- */
var LAYERS = [['endLight', 'end', { sky: ['dusk', 'night'], at: .82 }], ['placeLight', 'place', { sky: ['dusk'], at: .5 }], ['seaLight', 'sea', { sky: ['dusk', 'blue', 'night'], at: .5 }], ['seatLight', 'seats', { sky: ['night'], at: .5 }], ['lateLight', 'end', { sky: ['dusk', 'night'], at: .82 }]], light = {}, was = '';
function scene(name) { return SCENES[name + '-' + shape()] || SCENES[name] || null; }
function file(name, pass) { return 'assets/' + (SCENES[name] ? name : name + '-' + shape()) + '-' + pass + '.webp' + Q; }
function dress() {
  if (was === shape()) return; was = shape(); body.setAttribute('data-shape', was);
  LAYERS.forEach(function (x, n) { var s = scene(x[1]), c = $(x[0]); if (!s) return; var set = { ratio: s.ratio, expo: s.expo, flames: s.flames, sea: s.sea, sky: x[2].sky, at: x[2].at, still: still }; c.parentNode.style.setProperty('--plain', 'url("' + file(x[1], 'lit').replace('assets/', new URL('assets/', location.href).pathname) + '")'); if (!window.Lamps) return; if (!light[x[0]]) light[x[0]] = Lamps(c, set); else if (light[x[0]]) light[x[0]].scene(set); var L = light[x[0]]; if (!L) return;
    function go() { L.load(function (p) { return file(x[1], p); }, n === 0 ? function () { waiting.splice(0).forEach(function (f) { f(); }); loaded = true; } : null); } if (n === 0 || x[0] === 'seaLight') go(); else K.near(c, go, '1400px'); });
  var L = light; if (L.placeLight) L.placeLight.to({ dusk: .5, a: 2.1, b: 2.1 }); if (L.seatLight) L.seatLight.to({ night: 2.4 }); if (L.seaLight) L.seaLight.to({ dusk: 1, blue: 0, night: 0, stars: 0 }); if (L.lateLight) L.lateLight.to(LATE); if (L.endLight && lit) L.endLight.to(LIT);
}
var waiting = [], loaded = false, lit = false; function when(f) { if (loaded) f(); else waiting.push(f); }

/* ---------- words on cloth, card and paper ---------- */
function boxOf(id) { var c = $(id), s = scene(LAYERS.filter(function (x) { return x[0] === id; })[0][1]), W = c.clientWidth, H = c.clientHeight; if (!s || !W) return null; var w = Math.max(W, H * s.ratio), h = w / s.ratio, at = LAYERS.filter(function (x) { return x[0] === id; })[0][2].at; return { x: (W - w) / 2, y: (H - h) * at, w: w, h: h, words: s.words }; }
function on(el, b, quad, ew, eh) { el.style.left = b.x + 'px'; el.style.top = b.y + 'px'; el.style.width = ew + 'px'; el.style.height = eh + 'px'; K.lay(el, quad, b.w, b.h, ew, eh); }
function span(q, b) { return [Math.hypot((q[1][0] - q[0][0]) * b.w, (q[1][1] - q[0][1]) * b.h), Math.hypot((q[3][0] - q[0][0]) * b.w, (q[3][1] - q[0][1]) * b.h)]; }
var sewn = {};
function cloth(box, canvas) {
  var el = $(box), b = boxOf(canvas); if (!b) return; var q = b.words.names, d = span(q, b), n = el.querySelector('.sewn'); if (sewn[box]) { sewn[box].remove(); sewn[box] = null; } el.style.transform = 'none'; el.style.width = d[0] + 'px'; el.style.height = d[1] + 'px'; el.classList.remove('two'); n.style.fontSize = '';
  var full = parseFloat(getComputedStyle(n).fontSize); if (n.scrollWidth > d[0] * .98 && full * d[0] * .98 / n.scrollWidth < 40) el.classList.add('two'); full = parseFloat(getComputedStyle(n).fontSize); var w = 0; [].forEach.call(n.children, function (e) { w += e.offsetWidth; }); if (el.classList.contains('two')) w = Math.max(n.children[0].offsetWidth, n.children[1].offsetWidth + n.children[2].offsetWidth); if (w > d[0] * .88) n.style.fontSize = Math.max(18, full * d[0] * .88 / w) + 'px';
  if (window.Carve && !K.EDIT) { sewn[box] = Carve(n, 'stitch'); if (sewn[box] && (box !== 'sampler' || lit)) sewn[box].whole(); } on(el, b, q, d[0], d[1]);
}
function lay() {
  cloth('sampler', 'endLight'); cloth('sampler2', 'lateLight');
  var m = $('menu'), b = boxOf('placeLight'); if (b) { var d = span(b.words.menu, b), size = 19; do { m.style.fontSize = size + 'px'; m.style.width = d[0] + 'px'; m.style.height = d[1] + 'px'; size -= .5; } while (m.scrollHeight > d[1] + 1 && size > 12); on(m, b, b.words.menu, d[0], d[1]); }
  b = boxOf('seatLight'); if (b) [].forEach.call($('seats').children, function (s, i) { var q = b.words['n' + i], d = span(q, b), p = $('names6').children[i], r = [i % 2 ? .5 : 0, q[0][1] - .165, .5, .245]; on(p, b, q, d[0], d[1]); s.style.left = b.x + r[0] * b.w + 'px'; s.style.top = b.y + r[1] * b.h + 'px'; s.style.width = r[2] * b.w + 'px'; s.style.height = r[3] * b.h + 'px'; var t = p.firstChild; t.style.fontSize = Math.min(30, d[1] * 1.05 + 6) + 'px'; if (t.scrollWidth > d[0] - 6) t.style.fontSize = Math.max(12, parseFloat(t.style.fontSize) * (d[0] - 6) / t.scrollWidth) + 'px'; });
}

/* ---------- the evening goes on ---------- */
var here = '', swing = 0, pull = 0, lastY = 0, menu = K.menu($('lantern'), $('carte'), function (name) { return K.make('a', '', name); }, 130);
function part(id, a) { var e = $(id); if (!e || !e.offsetHeight) return 0; var r = e.getBoundingClientRect(); return K.clamp((innerHeight * (a || .6) - r.top) / Math.max(1, r.height), 0, 1); }
function follow() {
  var H = innerHeight, now = '', s = $('schedule'), k = part('story', .9), n = part('schedule', .8), L = light.seaLight, late = part('rsvp', .9) > 0 ? Math.min(1, part('rsvp', .9) * 3) : 0; pull += (scrollY - lastY) * .03; lastY = scrollY;
  if (!s.offsetHeight) n = part('rsvp', 1); if (L) L.to({ dusk: 1 - .85 * k - .15 * Math.min(1, n * 3), blue: Math.min(1, k * 1.1) * (1 - .92 * n), night: (.15 * k + .95 * n) * (1 - .38 * late), stars: Math.max(0, n * 1.6 - .35) }, still ? 0 : .06);
  if (s.offsetHeight) { var r = s.getBoundingClientRect(), p = K.clamp((H * .35 - r.top) / Math.max(1, r.height - H), 0, 1); s.style.setProperty('--gone', p.toFixed(4)); }
  K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < H * .5) now = x[1]; }); if ($('closing').getBoundingClientRect().top < H * .4) now = ''; $('top').classList.toggle('shown', !!now); if (!now) menu(false); else if (now !== here) { here = now; K.set('tag', T.t(now)); }
}
(function sway() { if (still) return; pull *= .9; swing += (Math.max(-16, Math.min(16, pull)) - swing) * .06; $('lantern').style.setProperty('--sway', (swing + Math.sin(performance.now() / 900) * 1.4).toFixed(2) + 'deg'); requestAnimationFrame(sway); })();
/* the flame of the candle that burns down beside the hours */
var fl = $('flame'), fc = fl.getContext && fl.getContext('2d'), inView = false;
function drop(x, y, w, h, lean, stops, blur) { var g = fc.createLinearGradient(0, y, 0, y - h); stops.forEach(function (s) { g.addColorStop(s[0], s[1]); }); fc.save(); if (blur && 'filter' in fc) fc.filter = 'blur(' + blur + 'px)'; fc.fillStyle = g; fc.beginPath(); fc.moveTo(x, y); fc.bezierCurveTo(x - w * 1.25, y - h * .10, x - w * .95 + lean * .4, y - h * .52, x + lean, y - h); fc.bezierCurveTo(x + w * .95 + lean * .4, y - h * .52, x + w * 1.25, y - h * .10, x, y); fc.fill(); fc.restore(); }
function burn(ms) {
  if (!fc) return; var t = (ms || 0) / 1000, k = 2; if (fl.width !== 240) { fl.width = 240; fl.height = 320; } fc.setTransform(k, 0, 0, k, 0, 0); fc.clearRect(0, 0, 120, 160); var lean = still ? 0 : 3.2 * Math.sin(t * 2.3) + 1.6 * Math.sin(t * 5.9), h = 66 + (still ? 0 : 3 * Math.sin(t * 7.1) + 2 * Math.sin(t * 11.3)); var g = fc.createRadialGradient(60, 105, 2, 60, 105, 58); g.addColorStop(0, 'rgba(255,190,100,.60)'); g.addColorStop(.35, 'rgba(255,150,60,.20)'); g.addColorStop(1, 'rgba(255,130,40,0)'); fc.fillStyle = g; fc.fillRect(0, 40, 120, 120);
  drop(60, 142, 13, h + 7, lean, [[0, 'rgba(70,110,255,.40)'], [.16, 'rgba(255,140,50,.55)'], [.7, 'rgba(255,170,70,.75)'], [1, 'rgba(255,150,50,0)']], 2.2); drop(60, 140, 9.6, h, lean * .9, [[0, 'rgba(90,120,255,.25)'], [.14, 'rgba(255,190,110,.75)'], [.36, 'rgba(255,238,190,1)'], [.78, 'rgba(255,226,150,1)'], [1, 'rgba(255,190,90,.2)']], .9); drop(60, 134, 5.2, h * .62, lean * .6, [[0, 'rgba(255,250,230,.4)'], [.4, 'rgba(255,255,248,1)'], [1, 'rgba(255,248,214,.2)']], 1.4);
  if (!still && inView) requestAnimationFrame(burn);
}

/* ---------- the candles catch ---------- */
function settle() { lit = true; if (light.endLight) light.endLight.to(LIT); if (sewn.sampler) sewn.sampler.whole(); body.classList.remove('opening'); body.classList.add('settled'); }
function open() {
  var L = light.endLight, over = false, timers = []; body.classList.add('opening'); if (!L) return settle(); L.to({ dusk: 1, night: 0, a: 0, b: 0, c: 0, lamp: 0, stars: 0 }); function at(ms, f) { timers.push(setTimeout(function () { if (!over) f(); }, ms)); }
  $('introSkip').onclick = function () { over = true; timers.forEach(clearTimeout); settle(); }; var begun = false; function go() { if (begun || over) return; begun = true; at(700, function () { L.to({ a: 1.5 }, .10); }); at(1300, function () { L.to({ a: 1, b: 1.5, dusk: .8 }, .08); }); at(1900, function () { L.to({ b: 1, c: 1.6, dusk: .66 }, .08); }); at(2600, function () { L.to({ c: 1, lamp: 2.2, dusk: .55 }, .06); }); at(3000, function () { lit = true; body.classList.add('sewing'); if (sewn.sampler) sewn.sampler.cut(2100); }); at(4700, function () { body.classList.add('open'); }); at(5400, function () { over = true; settle(); }); }
  when(go); setTimeout(go, 3500);
}

/* ---------- the reply: take a seat ---------- */
var seats = $('seats'), taken = [], i;
for (i = 0; i < 6; i++) (function (i) { var b = K.make('button', 'seat'), p = K.make('div', 'strip'); b.type = 'button'; p.appendChild(K.make('span')); $('names6').appendChild(p); b.addEventListener('click', function () { var at = taken.indexOf(i); if (at >= 0) taken.splice(at, 1); else taken.push(i); if (!taken.length) return R.answer(''); R.said = 'yes'; R.bring(taken.length); R.answer('yes'); }); seats.appendChild(b); })(i);
var NEAR = [4, 5, 2, 3, 0, 1];
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), L = light.seatLight, to = { night: R.said === 'no' ? 1.6 : 2.4 }, k;
  if (!yes) taken = []; else { while (taken.length > R.many()) taken.pop(); for (k = 0; taken.length < Math.min(R.many(), most) && k < 6; k++) if (taken.indexOf(NEAR[k]) < 0) taken.push(NEAR[k]); }
  [].forEach.call(seats.children, function (b, n) { var at = taken.indexOf(n), t = at >= 0, w = $('names6').children[n].firstChild; b.hidden = NEAR.indexOf(n) >= most; b.classList.toggle('taken', t); b.setAttribute('aria-pressed', String(t)); b.setAttribute('aria-label', T.t('Seat {n}', { n: n + 1 })); b.disabled = R.form.classList.contains('sent'); w.textContent = t ? txt(party[at]).split(/\s+/)[0] : ''; $('names6').children[n].classList.toggle('lit', t); to['s' + n] = t ? 1.9 : 0; });
  if (L) L.to(to, .10); lay(); $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t come to dinner')); K.set('say', T.t(R.said === 'no' ? 'We’ll raise a glass to you' : most > 1 ? 'Take a seat for each of you who is coming' : 'Take your seat to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send our regrets' : R.many() > 1 ? 'Keep our seats' : 'Keep my seat'));
}
var R = K.reply({ undecided: 'Take a seat first, or tell us you can’t come.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'Your candle is lit. See you at the table.' : 'Thank you for telling us. We’ll raise a glass to you.')); $('gone').hidden = false; $('seatbox').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); follow(); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

/* ---------- start ---------- */
function measure() { dress(); lay(); follow(); }
K.onScroll(follow); K.onResize(measure); K.after = measure; if (still) body.classList.add('still');
if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { var v = e[e.length - 1].isIntersecting; if (v && !inView) { inView = true; requestAnimationFrame(burn); } inView = v; }).observe(fl); else burn();
K.start(function (d) { render(d); R.draw(); measure(); K.opening(open, settle); K.reveal('.rise'); });
})();
