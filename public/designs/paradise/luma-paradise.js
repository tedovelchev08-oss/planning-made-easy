/* ============================================================
   PARADISE on Twofold (window.lumaBoot)
   Roses climb the steps and the gate as it opens. They go on climbing both edges of the page while
   it is read, one opens at every hour, and a guest answers by touching a bud into bloom.
   Each rose is twenty renders of the same flower opening. Plumbing: _shared/kit.js, the gate: gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T, root = document.documentElement, TONE = ['coral', 'cream', 'red', 'blush'], calm = K.RM || K.EDIT;
function rose(tone, cls) { var i = K.make('i', 'rose' + (cls ? ' ' + cls : '')); i.setAttribute('data-tone', tone); i.setAttribute('aria-hidden', 'true'); return i; }

function render(d) {
  var f = G.words(d, 'Come in. Everything is in bloom.'), list = $('tlItems'), box = $('rounds'); $('wreath').hidden = !f.iso; list.textContent = box.textContent = '';
  f.schedule.forEach(function (s, i) { var li = K.make('li'), r = rose(TONE[i % 4]); r.setAttribute('data-bloom', ''); li.appendChild(r); var w = G.hour(s); if (K.real(s.photo)) w.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'stood')); li.appendChild(w); list.appendChild(li); });
  f.gallery.forEach(function (g) { var b = G.photo(g, 'round'), i = K.make('img', 'ring'); i.src = 'assets/wreath.webp?v=1'; i.alt = ''; b.appendChild(i); box.appendChild(b); });
}

/* ---------- what grows with the page ---------- */
var LIGHT = [['hero', '#8d4a9c', '#d9687e'], ['the-day', '#8a3f97', '#dd6a72'], ['story', '#b23c6c', '#ee7f5e'], ['schedule', '#7c1c52', '#c8455a'], ['gallery', '#43163f', '#8c2a50'], ['rsvp', '#251457', '#8a3f8c'], ['tf-know', '#45234f', '#a2476a'], ['luma-registry', '#6c3a84', '#cf6279'], ['closing', '#3b3fae', '#c56aa6']].map(function (l) { return [l[0], [1, 2].map(function (k) { return [1, 3, 5].map(function (i) { return parseInt(l[k].substr(i, 2), 16); }); })]; }), was = '';
function plant() {
  var v = $('vines'), top = innerHeight * .96, end = $('closing').offsetTop - top - 40, w = innerWidth >= 900 ? K.clamp(innerWidth * .095, 96, 170) : 96, h = w * 1800 / 520 * .93, n = Math.min(40, Math.ceil(end / h)); v._end = Math.max(0, end); if (v._n === n) return; v._n = n; v.textContent = '';
  for (var i = 0; i < n; i++) ['l', 'r'].forEach(function (s, k) { var m = K.make('img', s); m.src = 'assets/vine.webp?v=1'; m.alt = ''; m.loading = 'lazy'; m.style.top = (i * h + (k ? -h * .4 : 0)) + 'px'; m.style.transform = 'scale(' + ((i + k) % 2 ? -1 : 1) + ',' + (i % 3 === 1 ? -1 : 1) + ')'; v.appendChild(m); });
}
var grown = 0, corner = G.corner(function (name) { return K.make('a', '', name); }, function (p) { root.style.setProperty('--turn', p.toFixed(3)); G.cell($('bud'), 5, 4, 3 + p * 17); });
function look() {
  var H = innerHeight, s = G.along(LIGHT.map(function (l) { return [$(l[0]), l[1]]; })), a = s.map(function (c) { return c.map(Math.round).join(' '); }), v = $('vines'); if (a.join() !== was) { was = a.join(); root.style.setProperty('--a', a[0]); root.style.setProperty('--z', a[1]); }
  grown = Math.max(grown, scrollY + H * .80 - H * .96); v.style.height = Math.min(v._end || 0, calm ? 1e6 : Math.max(0, grown)) + 'px';
  K.all('[data-bloom]', function (e) { if (calm) return G.cell(e, 5, 4, 19); var r = e.getBoundingClientRect(); if (r.bottom < -100 || r.top > H + 100) return; G.cell(e, 5, 4, 19 * K.clamp((H * .98 - (r.top + r.height / 2)) / (H * .48), 0, 1)); }); corner();
}

/* ---------- petals on the wind ---------- */
var cv = $('petals'), c = cv.getContext && cv.getContext('2d'), P = [], W = 0, H = 0, D = 1, then = 0, wind = 0, lastY = 0;
function petal(x, y, burst) { var tone = [['#ffd9d2', '#f2919a'], ['#ffb9ad', '#d8485c'], ['#fff0e2', '#f3bfa4'], ['#f07a86', '#a8122f']][Math.floor(Math.random() * 4)]; return { x: x, y: y, z: .5 + Math.pow(Math.random(), 2) * 1.2, a: Math.random() * 6.3, b: Math.random() * 6.3, va: (Math.random() - .5) * .04, vb: .02 + Math.random() * .03, vx: burst ? (Math.random() - .5) * 9 : .2, vy: burst ? -Math.random() * 9 : .6, t: tone, once: !!burst }; }
function size() { W = innerWidth; H = cv.clientHeight || innerHeight; D = Math.min(1.6, window.devicePixelRatio || 1); cv.width = Math.round(W * D); cv.height = Math.round(H * D); if (!P.length) for (var i = 0; i < (W > 900 ? 26 : 15); i++) P.push(petal(Math.random() * W, Math.random() * H)); }
function frame(t) {
  requestAnimationFrame(frame); if (document.hidden) { then = 0; return; } var dt = then ? Math.min(3, (t - then) / 16.7) : 1; then = t; wind += (K.clamp((scrollY - lastY) * .05, -3, 3) - wind) * .06; lastY = scrollY; c.setTransform(D, 0, 0, D, 0, 0); c.clearRect(0, 0, W, H); if (scrollY < H * .5 && !document.body.classList.contains('settled')) return;
  for (var i = P.length - 1; i >= 0; i--) {
    var p = P[i]; p.a += p.va * dt; p.b += p.vb * dt; p.vx += ((.5 + Math.sin(t * .0005 + p.z * 5) * .9) - p.vx) * .03 * dt; p.vy += ((.55 + p.z * .7 - wind) - p.vy) * .03 * dt; p.x += p.vx * dt; p.y += p.vy * dt; if (p.y > H + 30 || p.y < -60 && !p.once || p.x > W + 40) { if (p.once) { P.splice(i, 1); continue; } P[i] = petal(Math.random() * W * 1.1 - W * .15, wind > .8 ? H + 20 : -20); continue; }
    var s = 11 * p.z, f = Math.cos(p.b); c.save(); c.translate(p.x, p.y); c.rotate(p.a); c.scale(1, .18 + .82 * Math.abs(f)); c.globalAlpha = .94; var g = c.createLinearGradient(-s, 0, s, 0); g.addColorStop(0, p.t[f > 0 ? 1 : 0]); g.addColorStop(1, p.t[f > 0 ? 0 : 1]); c.fillStyle = g; c.beginPath(); c.moveTo(-s, 0); c.bezierCurveTo(-s * .5, -s * .95, s * .7, -s * .9, s, -s * .12); c.quadraticCurveTo(s * .82, 0, s, s * .16); c.bezierCurveTo(s * .6, s * .9, -s * .5, s * .8, -s, 0); c.fill(); c.restore();
  }
}
function burst(e, n) { if (K.RM || !c) return; var r = e.getBoundingClientRect(); for (var i = 0; i < n && P.length < 140; i++) P.push(petal(r.left + r.width * (.3 + Math.random() * .4), r.top + r.height * (.3 + Math.random() * .4), true)); }

/* ---------- the reply: a bud for each guest ---------- */
var AT = { 1: [[50, 50]], 2: [[30, 46], [70, 56]], 3: [[29, 24], [71, 36], [44, 74]], 4: [[28, 22], [71, 30], [32, 66], [73, 76]], 5: [[26, 20], [67, 17], [49, 50], [23, 78], [76, 76]], 6: [[25, 18], [68, 15], [44, 46], [81, 50], [22, 78], [65, 82]] };
var box = $('buds'), open = [], SHUT = 7;
for (var n = 0; n < 6; n++) (function (i) { var b = K.make('button', 'bud'); b.type = 'button'; b.appendChild(rose(TONE[(i * 3 + 1) % 4])); b.appendChild(K.make('span')); b._at = b._to = SHUT; b.addEventListener('click', function () { var at = open.indexOf(i); if (at >= 0) open.splice(at, 1); else { open.push(i); burst(b, 7); } if (!open.length) return R.answer(''); R.said = 'yes'; R.bring(open.length); R.answer('yes'); }); box.appendChild(b); })(n);
function turn(b, to) { if (K.RM) { b._at = to; b._to = to; return G.cell(b.firstChild, 5, 4, to); } if (b._to === to) return G.cell(b.firstChild, 5, 4, b._at); b._to = to; if (b._go) return; b._go = true; (function step() { var d = b._to - b._at; if (Math.abs(d) < .3) { b._at = b._to; b._go = false; return G.cell(b.firstChild, 5, 4, b._at); } b._at += K.clamp(d * .09, -.5, .5); G.cell(b.firstChild, 5, 4, b._at); requestAnimationFrame(step); })(); }
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), at = AT[most], i; if (!yes) open = []; else { while (open.length > R.many()) open.pop(); for (i = 0; open.length < Math.min(R.many(), most) && i < most; i++) if (open.indexOf(i) < 0) open.push(i); }
  box.setAttribute('data-n', most); [].forEach.call(box.children, function (b, k) { var n = open.indexOf(k), on = n >= 0; b.hidden = k >= most; if (k < most) { b.style.left = at[k][0] + '%'; b.style.top = at[k][1] + '%'; } b.classList.toggle('open', on); turn(b, on ? 19 : SHUT); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', T.t('Rosebud {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent'); b.lastChild.textContent = on ? G.first(party[n]) : ''; });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'The garden will miss you' : most > 1 ? 'Touch a bud for each of you who is coming' : 'Touch the bud to say yes')); K.set('sendSay', T.t('Send it on the wind'));
}
var R = K.reply({ undecided: 'Touch a bud first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) { burst($('rsvpSubmit'), 60); $('rsvpSubmit').classList.add('up'); setTimeout(function () { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'It’s on its way to us. See you there.' : 'It’s on its way to us. Thank you for telling us.')); $('gone').hidden = false; $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); }, K.RM ? 0 : 1500); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); if (!calm && c) requestAnimationFrame(frame); }, function () { size(); plant(); look(); }); K.onScroll(look);
})();
