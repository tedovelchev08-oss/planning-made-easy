/* ============================================================
   ROSEWATER on Twofold (window.lumaBoot)
   A rosebud as big as a house stands on a lake at night. The film lights it; from there the page is the
   morning coming: every scroll opens the rose a little more, from the stars to a blue day.
   Names and hours stand in the sky and lie mirrored in the water. The reply: a guest pulls a petal for each of them.
   Plumbing: _shared/kit.js; words and corner: _shared/gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T, body = document.body, root = document.documentElement, Q = '?v=1', LAST = 71, shape = 'tall', stops = [];

/* ---------- the way: 72 pictures from one place, each melting into the next ---------- */
var way = $('way'), ink = way.getContext && way.getContext('2d'), pics = {}, now = 0, want = 0, going = false, still, RATIO = { tall: 9 / 16, wide: 16 / 9 }, SHORE = .665;
function src(k) { return 'assets/' + shape + '-' + (k < 10 ? '0' : '') + k + '.webp' + Q; }
function has(k) { var p = pics[shape + k]; return p && p.naturalWidth ? p : null; }
function near(k) { for (var d = 0; d <= LAST; d++) { if (has(k - d)) return k - d; if (has(k + d)) return k + d; } return -1; }
function fetchAll() {
  var mine = shape, thrifty = navigator.connection && navigator.connection.saveData, order = [], busy = 0, step, k; [8, 4, 2, 1].forEach(function (s) { if (thrifty && s < 4) return; for (k = 0; k <= LAST; k += s) if (order.indexOf(k) < 0) order.push(k); if (s === 8) order.push(LAST); });
  function next() { while (busy < 4 && order.length && mine === shape) { step = order.shift(); if (pics[mine + step]) continue; busy++; (function (n) { var i = new Image(); pics[mine + n] = i; i.decoding = 'async'; i.onload = i.onerror = function () { busy--; if (Math.abs(n - now) < 9) paint(); next(); }; i.src = src(n); })(step); } } next();
}
function paint() {
  if (!ink || !way.width) return; var W = way.width, H = way.height, w = Math.max(W, H * RATIO[shape]), h = w / RATIO[shape], x = (W - w) / 2, y = (H - h) / 2, a = Math.floor(now), f = now - a, A = has(a), B = has(Math.min(LAST, a + 1));
  if (!A) { a = near(Math.round(now)); if (a < 0) return; A = has(a); B = null; }
  ink.globalAlpha = 1; ink.drawImage(A, x, y, w, h); if (B && f > .01) { ink.globalAlpha = f; ink.drawImage(B, x, y, w, h); ink.globalAlpha = 1; }
  $('veil').style.background = 'linear-gradient(rgba(' + shade(now).map(function (v, i) { return i < 3 ? Math.round(v) : v.toFixed(3); }).join() + '),transparent 62%)'; $('fall').style.opacity = K.clamp((now - 24) / 14, 0, 1);
}
/* a deeper sky behind the words, in the colour of the hour */
var SHADE = [[0, [16, 10, 70, .30]], [16, [58, 24, 140, .50]], [30, [84, 30, 150, .66]], [42, [120, 44, 140, .66]], [54, [18, 92, 205, .74]], [71, [4, 58, 176, .80]]];
function shade(k) { var i = 0; while (i < SHADE.length - 2 && SHADE[i + 1][0] <= k) i++; var A = SHADE[i], B = SHADE[i + 1]; return G.mix(A[1], B[1], K.clamp((k - A[0]) / (B[0] - A[0]), 0, 1)); }
function row() { var d = want - now; if (Math.abs(d) < .004) { now = want; going = false; paint(); return; } now += d * .13; paint(); requestAnimationFrame(row); }
function look() {
  var end = $('closing').getBoundingClientRect(), H = innerHeight, k = G.along(stops)[0]; if (end.top < H) k = Math.max(k, 60 + (LAST - 60) * K.clamp((H - end.top) / Math.max(1, end.height), 0, 1));
  want = K.EDIT && scrollY < 4 ? 0 : k; clearTimeout(still); still = setTimeout(function () { want = Math.round(want); if (!going) { going = true; requestAnimationFrame(row); } }, 170); words(); corner(); if (K.RM) { now = Math.round(want); return paint(); } if (!going && Math.abs(want - now) > .004) { going = true; requestAnimationFrame(row); }
}
/* ---------- words in the sky: they light up where the sky is, go out before the next, and lie in the water upside down ---------- */
var said = [];
function words() {
  var H = innerHeight, line = H * SHORE, from = shape === 'wide' ? .15 : .28; said.forEach(function (w) {
    var r = w.box.getBoundingClientRect(), o = 1; if (w.stay && !K.EDIT) { o = K.clamp((H * from - r.top) / (H * .14), 0, 1) * K.clamp((r.bottom - H * .50) / (H * .13), 0, 1); w.say.style.opacity = o.toFixed(3); w.say.style.visibility = o < .02 ? 'hidden' : ''; }
    if (!w.back) return; var s = w.say.getBoundingClientRect(), on = o > .02 && s.bottom > -40 && s.top < line && !K.EDIT; w.back.style.display = on ? '' : 'none'; if (on) { w.back.style.opacity = o.toFixed(3); w.back.style.transform = 'translate(' + s.left.toFixed(1) + 'px,' + (2 * line - s.top).toFixed(1) + 'px) scaleY(-1)'; w.back.style.width = s.width + 'px'; }
  });
}
function reflect() {
  var m = $('mirror'); m.textContent = ''; said = [[$('hero'), $('words'), 0]].concat([].map.call(document.querySelectorAll('.sky'), function (b) { return [b, b.querySelector('.words'), 1]; }), [[$('closing'), document.querySelector('.last'), 0]]).map(function (a) {
    var c = null; if (!K.EDIT && !K.RM) { c = a[1].cloneNode(true); c.removeAttribute('id'); [].forEach.call(c.querySelectorAll('[id],[data-edit],[data-fact]'), function (e) { ['id', 'data-edit', 'data-edit-label', 'data-fact'].forEach(function (t) { e.removeAttribute(t); }); }); c.className = 'back ' + (a[1].id === 'words' ? 'first' : a[1].className); c.style.height = a[1].offsetHeight + 'px'; m.appendChild(c); } return { box: a[0], say: a[1], stay: a[2], back: c }; });
}
G.fit = function () {
  var W = innerWidth, H = $('lake').clientHeight || innerHeight, s = W > H ? 'wide' : 'tall', k = Math.min(1, 1000 / Math.max(1, Math.min(W, H) * 1.0)) * Math.min(1.6, window.devicePixelRatio || 1); way.width = Math.round(W * k); way.height = Math.round(H * k);
  if (s !== shape || !root.getAttribute('data-shape')) { shape = s; root.setAttribute('data-shape', s); $('film').poster = 'assets/start-' + s + '.webp' + Q; if (body.classList.contains('settled')) fetchAll(); }
  K.all('.names', function (n) { n.style.fontSize = ''; K.shrink(n, n.clientWidth || W - 36, 30); var full = parseFloat(getComputedStyle(n).fontSize), w = 0; [].forEach.call(n.children, function (e) { w = Math.max(w, e.offsetWidth); }); if (w > W - 36) n.style.fontSize = full * (W - 36) / w + 'px'; }); paint(); reflect(); words();
};
G.settle = function () { body.classList.remove('opening'); body.classList.add('settled', 'named'); fetchAll(); petals(); };
G.open = function () {
  body.classList.add('opening'); G.fit(); var film = $('film'), t, i = new Image(); i.onload = paint; i.src = src(0); pics[shape + 0] = i; function done() { clearInterval(t); G.settle(); setTimeout(function () { film.pause(); }, 900); }
  var stop = K.film(film, 'assets/open-' + shape + '.mp4' + Q, 4640, function () { t = K.at(film, 2900, function () { body.classList.add('named'); }); }, done); $('introSkip').onclick = function () { stop(false); };
};
/* petals come down once it is light */
function petals() { var f = $('fall'); if (K.RM || K.EDIT || f.firstChild) return; for (var i = 0; i < 8; i++) { var p = K.make('i'); p.style.cssText = 'left:' + (i * 12 + 4) + '%;animation-duration:' + (9 + i * 37 % 8) + 's;animation-delay:-' + (i * 53 % 17) + 's;scale:' + (.6 + (i * 29 % 7) / 9); f.appendChild(p); } }

function render(d) {
  var f = G.words(d, 'Until then, with love.'), list = $('tlItems'), box = $('frames'), n = f.schedule.length; list.textContent = box.textContent = ''; stops = [[$('hero'), [0]], [$('the-day'), [9]], [$('story'), [17]], [$('skyHours'), [22]]];
  f.schedule.forEach(function (s, i) { var li = K.make('li', 'hour'), sky = K.make('div', 'sky'), w = G.hour(s); w.className += ' words'; sky.appendChild(w); li.appendChild(sky); if (K.real(s.photo)) li.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'afloat')); list.appendChild(li); stops.push([sky, [22 + 32 * (i + 1) / n]]); });
  f.gallery.forEach(function (g) { box.appendChild(G.photo(g, 'afloat')); }); stops.push([$('gallery'), [57]], [$('rsvp'), [60]]);
}
var corner = G.corner(function (name) { return K.make('a', '', name); }, function (p) { G.cell($('bud'), 4, 3, p * 11); });

/* ---------- the reply: a petal for each guest ----------
   six petals stand round the rose; a pulled one floats on the water below with its guest's name on it, and goes back if it is touched again */
var box = $('rose'), open = [], ring = [80, 280, 140, 220, 20, 340];
for (var n = 0; n < 6; n++) (function (i) { var b = K.make('button', 'pull'); b.type = 'button'; b.appendChild(K.make('i', 'leaf')); b.appendChild(K.make('span')); b.addEventListener('click', function () { var at = open.indexOf(i); if (at >= 0) open.splice(at, 1); else open.push(i); if (!open.length) return R.answer(''); R.said = 'yes'; R.bring(open.length); R.answer('yes'); }); box.appendChild(b); })(n);
function lay(b, i, at, count) {                                 /* all in hundredths of the rose's width */
  var a = ring[i] * Math.PI / 180, on = at >= 0, line = Math.floor(at / 3), inRow = Math.min(3, count - line * 3), x = on ? (at % 3 - (inRow - 1) / 2) * 32.5 : Math.sin(a) * 31, y = on ? 74 + line * 40 : -Math.cos(a) * 31;
  b.style.setProperty('--x', x.toFixed(2)); b.style.setProperty('--y', y.toFixed(2)); b.style.setProperty('--r', (on ? [-9, 6, -4, 8, -6, 10][at] : ring[i] > 180 ? ring[i] - 360 : ring[i]) + 'deg');
}
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), i; if (!yes) open = []; else { while (open.length > R.many()) open.pop(); for (i = 0; open.length < Math.min(R.many(), most) && i < most; i++) if (open.indexOf(i) < 0) open.push(i); }
  var seen = R.form.classList.contains('undecided') ? 0 : open.length; box.style.setProperty('--rows', Math.ceil(seen / 3)); K.all('#rose .pull', function (b) { var k = [].indexOf.call(box.querySelectorAll('.pull'), b), n = open.indexOf(k), on = n >= 0; b.hidden = false; b.classList.toggle('spare', k >= most); b.tabIndex = k >= most ? -1 : 0; lay(b, k, n, open.length); b.classList.toggle('open', on); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', T.t('Petal {n}', { n: k + 1 })); b.disabled = k >= most || R.form.classList.contains('sent'); b.lastChild.textContent = on ? G.first(party[n]) : ''; });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'We will miss you by the water' : most > 1 ? 'Pull a petal for each of you who is coming' : 'Pull a petal to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send it' : 'Let it float'));
}
var R = K.reply({ undecided: 'Pull a petal first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) { if (yes) box.classList.add('away-we-go'); setTimeout(function () { r.form.classList.add('sent'); draw(r); $('replyHead').hidden = true; K.set('goneSay', T.t(yes ? 'It’s on its way to us. See you there.' : 'It’s on its way to us. Thank you for telling us.')); $('gone').hidden = false; $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); }, K.RM || !yes ? 0 : 3400); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); }, look); K.onScroll(look);
})();
