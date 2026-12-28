/* ============================================================
   PASSAGE on Twofold (window.lumaBoot)
   A rowing boat goes in under a curtain of wisteria (a film), and from there the page is the oar:
   every scroll takes the boat further down the tunnel, from noon to sunset and out on to the lake.
   The couple's words hang in the tunnel. The reply: a guest takes an oar for each of them.
   Plumbing: _shared/kit.js; words and corner: _shared/gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T, body = document.body, root = document.documentElement, Q = '?v=1', LAST = 71, shape = 'tall', stops = [];

/* ---------- the way: 72 pictures, and what lies between two of them ----------
   going forward, the flowers of one picture swell towards those of the next; the boat, which goes along, is laid over them unmoved */
var way = $('way'), ink = way.getContext && way.getContext('2d'), pics = {}, now = 0, want = 0, going = false, still, SWELL = .085;
var VIEW = { tall: { ratio: 9 / 16, eye: [.5, .60], hull: [[-.05, 1.05], [-.05, .872], [.20, .775], [.36, .715], [.485, .70], [.485, .652], [.55, .652], [.55, .70], [.66, .715], [.82, .775], [1.05, .872], [1.05, 1.05]] }, wide: { ratio: 16 / 9, eye: [.5, .55], hull: [[.22, 1.05], [.25, .97], [.38, .80], [.46, .72], [.485, .70], [.485, .645], [.52, .645], [.52, .70], [.56, .72], [.62, .80], [.75, .97], [.78, 1.05]] } };
function src(k) { return 'assets/' + shape + '-' + (k < 10 ? '0' : '') + k + '.webp' + Q; }
function has(k) { var p = pics[shape + k]; return p && p.naturalWidth ? p : null; }
function near(k) { for (var d = 0; d <= LAST; d++) { if (has(k - d)) return k - d; if (has(k + d)) return k + d; } return -1; }
function fetchAll() {
  var mine = shape, thrifty = navigator.connection && navigator.connection.saveData, order = [], busy = 0, step, k; [8, 4, 2, 1].forEach(function (s) { if (thrifty && s < 4) return; for (k = 0; k <= LAST; k += s) if (order.indexOf(k) < 0) order.push(k); if (s === 8) order.push(LAST); });
  function next() { while (busy < 4 && order.length && mine === shape) { step = order.shift(); if (pics[mine + step]) continue; busy++; (function (n) { var i = new Image(); pics[mine + n] = i; i.decoding = 'async'; i.onload = i.onerror = function () { busy--; if (Math.abs(n - now) < 9) paint(); next(); }; i.src = src(n); })(step); } } next();
}
function paint() {
  if (!ink || !way.width) return; var W = way.width, H = way.height, v = VIEW[shape], w = Math.max(W, H * v.ratio), h = w / v.ratio, x = (W - w) / 2, y = (H - h) * (shape === 'tall' ? .5 : .6), a = Math.floor(now), f = now - a, A = has(a), B = has(Math.min(LAST, a + 1)), ex = x + w * v.eye[0], ey = y + h * v.eye[1];
  if (!A) { a = near(Math.round(now)); if (a < 0) return; A = has(a); B = null; f = 0; }
  function put(i, s, o) { ink.globalAlpha = o; ink.drawImage(i, ex - (ex - x) * s, ey - (ey - y) * s, w * s, h * s); }
  var mix = f * f * (3 - 2 * f); put(A, 1 + SWELL * f, 1); if (B && f > .01) put(B, 1, mix);
  if (f > .01) { ink.save(); ink.beginPath(); v.hull.forEach(function (p, n) { ink[n ? 'lineTo' : 'moveTo'](x + w * p[0], y + h * p[1]); }); ink.closePath(); ink.clip(); put(A, 1, 1); if (B) put(B, 1, mix); ink.restore(); }
  ink.globalAlpha = 1;
}
function row() { var d = want - now; if (Math.abs(d) < .004) { now = want; going = false; paint(); return; } now += d * .13; paint(); requestAnimationFrame(row); }
function look() {
  var end = $('closing').getBoundingClientRect(), H = innerHeight, k = G.along(stops)[0]; if (end.top < H) k = Math.max(k, 50 + (LAST - 50) * K.clamp((H - end.top) / Math.max(1, end.height), 0, 1));
  want = K.EDIT && scrollY < 4 ? 0 : k; clearTimeout(still); still = setTimeout(function () { want = Math.round(want); if (!going) { going = true; requestAnimationFrame(row); } }, 170); corner(); if (K.RM) { now = Math.round(want); return paint(); } if (!going && Math.abs(want - now) > .004) { going = true; requestAnimationFrame(row); }
}
G.fit = function () {
  var W = innerWidth, H = $('ride').clientHeight || innerHeight, s = W > H ? 'wide' : 'tall', k = Math.min(1, 1000 / Math.max(1, Math.min(W, H) * 1.0)) * Math.min(1.6, window.devicePixelRatio || 1); way.width = Math.round(W * k); way.height = Math.round(H * k);
  if (s !== shape || !root.getAttribute('data-shape')) { shape = s; root.setAttribute('data-shape', s); $('film').poster = 'assets/start-' + s + '.webp' + Q; if (body.classList.contains('settled')) fetchAll(); }
  K.all('.names', function (n) { n.style.fontSize = ''; K.shrink(n, n.clientWidth || W - 36, 30); var full = parseFloat(getComputedStyle(n).fontSize), w = 0; [].forEach.call(n.children, function (e) { w = Math.max(w, e.offsetWidth); }); if (w > W - 36) n.style.fontSize = full * (W - 36) / w + 'px'; }); paint();
};
G.settle = function () { body.classList.remove('opening'); body.classList.add('settled', 'named'); fetchAll(); petals(); };
G.open = function () {
  body.classList.add('opening'); G.fit(); var film = $('film'), t, i = new Image(); i.onload = paint; i.src = src(0); pics[shape + 0] = i; function done() { clearInterval(t); G.settle(); setTimeout(function () { film.pause(); }, 900); }
  var stop = K.film(film, 'assets/open-' + shape + '.mp4' + Q, 4620, function () { t = K.at(film, 3000, function () { body.classList.add('named'); }); }, done); $('introSkip').onclick = function () { stop(false); };
};
/* petals come down whether or not anyone is rowing */
function petals() { var f = $('fall'); if (K.RM || K.EDIT || f.firstChild) return; for (var i = 0; i < 11; i++) { var p = K.make('i'); p.style.cssText = 'left:' + (i * 9 + 3) + '%;animation-duration:' + (9 + i * 37 % 8) + 's;animation-delay:-' + (i * 53 % 17) + 's;scale:' + (.6 + (i * 29 % 7) / 9); f.appendChild(p); } }

function render(d) {
  var f = G.words(d, 'Out into the evening, together.'), list = $('tlItems'), box = $('frames'), n = f.schedule.length; list.textContent = box.textContent = ''; stops = [[$('hero'), [0]], [$('the-day'), [6]], [$('story'), [14]]];
  f.schedule.forEach(function (s, i) { var li = K.make('li', 'lantern hang'), l = K.make('div', 'paper'); l.appendChild(G.hour(s)); li.appendChild(l); if (K.real(s.photo)) li.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'stood')); list.appendChild(li); stops.push([li, [20 + 22 * (i + 1) / n]]); });
  f.gallery.forEach(function (g) { box.appendChild(G.photo(g, 'pegged hang')); }); stops.push([$('gallery'), [46]], [$('rsvp'), [49]]);
  K.all('#rsvp', function (e) { e.style.setProperty('--n', n); }); G.lit('.lantern', 40);
}
var corner = G.corner(function (name) { return K.make('a', '', name); }, function (p) { root.style.setProperty('--row', (Math.sin(p * 90) * 24).toFixed(1) + 'deg'); });

/* ---------- the reply: an oar for each guest ---------- */
var AT = [27.3, 51, 75.6], box = $('boat'), open = [];
for (var n = 0; n < 6; n++) (function (i) { var b = K.make('button', 'seat ' + (i % 2 ? 'r' : 'l')); b.type = 'button'; b.style.top = AT[[1, 1, 0, 0, 2, 2][i]] + '%'; b.appendChild(K.make('i', 'oar')); b.appendChild(K.make('span')); b.addEventListener('click', function () { var at = open.indexOf(i); if (at >= 0) open.splice(at, 1); else open.push(i); if (!open.length) return R.answer(''); R.said = 'yes'; R.bring(open.length); R.answer('yes'); }); box.appendChild(b); })(n);
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), i; if (!yes) open = []; else { while (open.length > R.many()) open.pop(); for (i = 0; open.length < Math.min(R.many(), most) && i < most; i++) if (open.indexOf(i) < 0) open.push(i); }
  K.all('#boat .seat', function (b) { var k = [].indexOf.call(box.querySelectorAll('.seat'), b), n = open.indexOf(k), on = n >= 0; b.hidden = k >= most; b.classList.toggle('open', on); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', T.t('Oar {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent'); b.lastChild.textContent = on ? G.first(party[n]) : ''; });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'We will miss you in the boat' : most > 1 ? 'Take an oar for each of you who is coming' : 'Take the oar to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send it' : 'Cast off'));
}
var R = K.reply({ undecided: 'Take an oar first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) { if (yes) box.classList.add('away-we-go'); setTimeout(function () { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'It’s on its way to us. See you there.' : 'It’s on its way to us. Thank you for telling us.')); $('gone').hidden = false; $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); }, K.RM || !yes ? 0 : 3400); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); }, look); K.onScroll(look);
})();
