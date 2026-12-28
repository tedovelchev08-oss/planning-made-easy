/* ============================================================
   JACKPOT on Twofold (window.lumaBoot)
   One great slot machine. A neon heart lights, the bulbs run round, the reels fly and land on their names.
   From then on the page itself turns the reels: each stop is a day, an hour, a place, and the room takes another colour.
   The reply: a coin turned over for each guest, then the lever; a yes makes the machine pay out.
   Plumbing: _shared/kit.js; words and corner: _shared/gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T, body = document.body, root = document.documentElement, Q = '?v=2', shape = 'tall';
var HUES = ['ruby', 'amber', 'emerald', 'sapphire', 'fuchsia'], SIGNS = ['heart', 'seven', 'cherry', 'bell', 'gem', 'ring', 'clover'], STEP = 4;
/* where the three windows are in the pictures, as parts of them (jackpot.py prints these) */
var SIZE = { tall: [1080, 1920], wide: [1920, 1080] }, WINDOWS = { tall: [.2219, .7781], wide: [.400, .600] }, PRINT = { tall: [[.3475, .4505], [.4723, .5752], [.5970, .7000]], wide: [[.3358, .4528], [.4775, .5945], [.6192, .7362]] }, FOOT = { tall: .884, wide: .945 }, ROWS = PRINT.tall, cell = 100, stops = [], turned = 0;
function url(n) { return 'url(assets/' + n + '.webp' + Q + ')'; }

/* ---------- the room ----------
   the next colour comes down over the last, as a gauze does: a plain fade from red to green is brown halfway */
var walls = HUES.map(function (h) { var i = K.make('i', 'hue'); i.setAttribute('data-hue', h); $('room').insertBefore(i, $('film')); return i; });
function paint(h) { var e = walls[h]; if (e._s !== shape) { e._s = shape; e.style.backgroundImage = url('room-' + shape + '-' + HUES[h]); } }

/* ---------- the reels ----------
   Each reel is one long band of cells. Every fourth is a stop, with the couple's words if it has any; between them, and where there
   are none, the machine's own signs. v is where a reel stands, in cells. The signs are two cells a reel, dressed again as they come round. */
var signs = [0, 1, 2].map(function (r) { var w = K.make('div', 'win'), two = [0, 1].map(function () { var c = K.make('div', 'cell'); for (var i = 0; i < 3; i++) c.appendChild(K.make('i')); w.appendChild(c); return c; }); w.style.setProperty('--r', r); $('reels').appendChild(w); return two; });
function luck(k, r, i) { var x = Math.sin(k * 91.7 + r * 37.3 + i * 12.9) * 4373.5; return SIGNS[Math.floor((x - Math.floor(x)) * SIGNS.length)]; }
function put(e, d) { e.style.transform = 'translateY(' + (d * cell).toFixed(1) + 'px) scaleY(' + (1 - .16 * Math.min(1, d * d)).toFixed(3) + ')'; }
function reel(r, v) {
  var a = Math.floor(v);
  [a, a + 1].forEach(function (k) {
    var c = signs[r][((k % 2) + 2) % 2], d = v - k, s = k % STEP === 0 ? stops[k / STEP] : null, word = s && s.rows && s.rows[r];
    if (Math.abs(d) >= .98 || word && word._full) { c.style.visibility = 'hidden'; } else { c.style.visibility = ''; put(c, d); if (c._k !== k) { c._k = k; var three = s && s.win || s && s.last && r === 0; [].forEach.call(c.children, function (i, n) { i.className = 's-' + (three ? 'heart' : luck(k, r, n)); }); } }
  });
  stops.forEach(function (s, n) { var w = s.rows && s.rows[r], d = v - n * STEP; if (!w) return; if (Math.abs(d) < .98) { put(w.firstChild, d); w.classList.add('up'); } else if (w.classList.contains('up') || !w._put) { w._put = 1; w.classList.remove('up'); w.firstChild.style.transform = 'translateY(300vh)'; } });
}
/* a reel starts a little after the one above it, and falls a hair too far before it settles */
function land(f, r) { var t = K.clamp((f - .16 - .06 * r) / (.52 + .05 * r), 0, 1), e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; return e + (t > .72 && t < 1 ? .022 * Math.sin((t - .72) / .28 * Math.PI) : 0); }

/* a stop's three lines: each in its window, over the ivory */
function rows(list) { list.forEach(function (w, r) { w.classList.add('win', 'row'); w.style.setProperty('--r', r); if (!w.firstElementChild || !w.firstElementChild.classList.contains('cell')) { var c = K.make('div', 'cell'); while (w.firstChild) c.appendChild(w.firstChild); w.appendChild(c); } }); return list; }
function size(w) { var c = w.firstChild, e = c.firstElementChild || c, s, room = w.clientWidth * .92, high = w.clientHeight * .84; w._full = !!e.textContent.trim() || K.EDIT && !!e.closest('#hero'); if (!w.clientWidth || !w._full) return; e.style.fontSize = ''; s = parseFloat(getComputedStyle(e).fontSize); while (s > 14 && (e.scrollWidth > room + 1 || e.offsetWidth > room + 1 || e.offsetHeight > high)) { s *= .94; e.style.fontSize = s + 'px'; } }

function where() {
  var mid = innerHeight * .5, at = stops.map(function (s, n) { var r = s.el.getBoundingClientRect(); return [r.top + r.height / 2, n, r.height]; }).filter(function (a) { return a[2]; }), i = 0; if (!at.length) return [0, 0, 0];
  while (i < at.length - 1 && at[i + 1][0] < mid) i++; var A = at[i], B = at[Math.min(i + 1, at.length - 1)]; return [A[1], B[1], A === B ? 0 : K.clamp((mid - A[0]) / (B[0] - A[0]), 0, 1)];
}
var spin = 0;                                                   /* cells still to go in the opening's own spin */
function look() {
  dress(); var w = where(), a = w[0], b = w[1], f = K.EDIT && scrollY < 4 ? 0 : w[2], A = stops[a], B = stops[b], k = K.clamp((f - .28) / .44, 0, 1); k = k * k * (3 - 2 * k);
  paint(A.hue); if (B.hue !== A.hue) paint(B.hue); walls.forEach(function (e, i) { var next = i === B.hue && B.hue !== A.hue && k > 0, m = next && k < 1 ? 'linear-gradient(#000 ' + (k * 125 - 25).toFixed(1) + '%,transparent ' + (k * 125).toFixed(1) + '%)' : ''; e.style.visibility = i === A.hue || next ? '' : 'hidden'; e.style.zIndex = next ? 1 : 0; if (e._m !== m) { e._m = m; e.style.webkitMaskImage = e.style.maskImage = m; } });
  for (var r = 0; r < 3; r++) reel(r, (a + (b - a) * land(f, r)) * STEP - Math.max(0, spin * (1 + .25 * r)));
  root.style.setProperty('--edge', K.clamp(1 - scrollY / (innerHeight * .1), 0, 1).toFixed(2)); turned = scrollY / Math.max(1, root.scrollHeight - innerHeight); G.cell($('purse'), 12, 1, Math.floor(turned * 47.9) % 12); corner();
}
function dress() { var n = 0; ['tf-know', 'luma-registry'].forEach(function (id, i) { var e = $(id); if (!e || e.classList.contains('slip')) return; e.classList.add('slip'); n++; stops.push({ el: e, hue: i ? 3 : 2 }); }); if (n) { stops.sort(function (a, b) { return a.el.compareDocumentPosition(b.el) & 4 ? -1 : 1; }); signs.forEach(function (t) { t.forEach(function (c) { c._k = null; }); }); } }

G.fit = function () {
  var W = innerWidth, H = $('hero').offsetHeight || innerHeight, s = W > H ? 'wide' : 'tall', z = SIZE[s], k, w, h, left, top, x = WINDOWS[s]; shape = s; ROWS = PRINT[s]; root.setAttribute('data-shape', s);
  k = Math.max(W / z[0], H / z[1]); w = z[0] * k; h = z[1] * k; left = (W - w) / 2; top = (H - h) / 2; cell = (ROWS[0][1] - ROWS[0][0]) * h;
  var st = root.style; st.setProperty('--pw', w + 'px'); st.setProperty('--ph', h + 'px'); st.setProperty('--px', left + 'px'); st.setProperty('--py', top + 'px'); st.setProperty('--wx', left + x[0] * w + 'px'); st.setProperty('--ww', (x[1] - x[0]) * w + 'px'); st.setProperty('--cell', cell + 'px'); st.setProperty('--w0', top + ROWS[0][0] * h + 'px'); st.setProperty('--gap', (ROWS[1][0] - ROWS[0][0]) * h + 'px'); st.setProperty('--foot-at', top + FOOT[s] * h + 'px');
  $('film').poster = 'assets/start-' + s + '.webp' + Q; stops.forEach(function (o) { if (o.rows) o.rows.forEach(size); }); signs.forEach(function (t) { t.forEach(function (c) { c._k = null; }); });
};
G.settle = function () { body.classList.remove('opening'); body.classList.add('settled', 'named'); };
/* the film ends with the reels still flying: ours take over and come to rest on the names */
function roll() { var t0 = performance.now(), ms = 1900; (function step(t) { var u = K.clamp((t - t0) / ms, 0, 1); spin = 11 * Math.pow(1 - u, 2.4); look(); if (u < 1) requestAnimationFrame(step); else spin = 0; })(t0); }
G.open = function () {
  body.classList.add('opening'); spin = 11; G.fit(); look(); var film = $('film'); function done(failed) { G.settle(); if (failed) { spin = 0; look(); } else roll(); setTimeout(function () { film.pause(); }, 900); }
  var stop = K.film(film, 'assets/open-' + shape + '.mp4' + Q, 4440, function () {}, done); $('introSkip').onclick = function () { stop(true); };
};

/* ---------- the page ---------- */
var three = rows([].slice.call(document.querySelectorAll('#names > .row'))), day = rows([].slice.call(document.querySelectorAll('#dayStop > .row'))), won = rows([].slice.call(document.querySelectorAll('#won > .row'))), last = rows([].slice.call(document.querySelectorAll('#endStop > .row')));
function render(d) {
  var f = G.words(d, 'Luck had nothing to do with it.'), list = $('tlItems'), box = $('frames'); list.textContent = box.textContent = ''; stops = [{ el: $('hero'), hue: 0, rows: three }];
  if (f.iso) stops.push({ el: $('dayStop'), hue: 1, rows: day }); $('dayStop').hidden = !f.iso; stops.push({ el: $('dayCard'), hue: 1 }, { el: $('story'), hue: 4 });
  f.schedule.forEach(function (s, i) { var li = K.make('li', 'hour'), stop = K.make('div', 'stop'), w = G.hour(s), by = {}; [].forEach.call(w.children, function (e) { by[e.tagName] = e; }); var r = ['B', 'STRONG', 'SMALL'].map(function (t) { var o = K.make('div'); if (by[t]) o.appendChild(by[t]); else o.appendChild(K.make('span')); stop.appendChild(o); return o; }); li.appendChild(stop); if (K.real(s.photo)) li.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'hung')); list.appendChild(li); stops.push({ el: stop, hue: [3, 2, 1, 4, 0][i % 5], rows: rows(r) }); });
  f.gallery.forEach(function (g) { box.appendChild(G.photo(g, 'hung')); }); stops.push({ el: $('gallery'), hue: 2 }, { el: $('board'), hue: 0 }, { el: $('won'), hue: 1, rows: won, win: true }, { el: $('gone'), hue: 1 }, { el: $('endStop'), hue: 0, rows: last, last: true });
  ['tf-know', 'luma-registry'].forEach(function (id) { var e = $(id); if (e) e.classList.remove('slip'); });
}
var corner = G.corner(function (name) { return K.make('a', '', name); });

/* ---------- the reply: a coin for each guest, then the lever ---------- */
var purse = $('coins'), up = [], air;
function play(list) { try { air = air || new (window.AudioContext || window.webkitAudioContext)(); if (air.state === 'suspended') air.resume(); var t = air.currentTime; list.forEach(function (p) { var o = air.createOscillator(), g = air.createGain(); o.type = p[4] || 'sine'; o.frequency.value = p[0]; g.gain.setValueAtTime(0, t + p[1]); g.gain.linearRampToValueAtTime(p[2], t + p[1] + .003); g.gain.exponentialRampToValueAtTime(.0001, t + p[1] + p[3]); o.connect(g); g.connect(air.destination); o.start(t + p[1]); o.stop(t + p[1] + p[3] + .03); }); } catch (e) { /* no sound here */ } }
function clink() { var f = 3100 + Math.random() * 500; play([[f, 0, .035, .32], [f * 1.51, 0, .022, .22], [f * 2.3, .01, .012, .12], [f * 1.02, .09, .02, .3]]); }
for (var n = 0; n < 6; n++) (function (i) {
  var b = K.make('button', 'coin'), c = K.make('i', 'turn'), back; b.type = 'button'; c.appendChild(K.make('i', 'face')); back = K.make('i', 'back'); c.appendChild(back); back.appendChild(K.make('span')); b.appendChild(c); purse.appendChild(b);
  b.addEventListener('click', function () { var at = up.indexOf(i); if (at >= 0) up.splice(at, 1); else up.push(i); clink(); if (!up.length) return R.answer(''); R.said = 'yes'; R.bring(up.length); R.answer('yes'); });
})(n);
function draw(R) {
  var most = Math.max(1, Math.min(6, R.most())), party = R.party(), i; if (R.said !== 'yes') up = []; else { while (up.length > R.many()) up.pop(); for (i = 0; up.length < Math.min(R.many(), most) && i < most; i++) if (up.indexOf(i) < 0) up.push(i); }
  purse.setAttribute('data-of', most); K.all('#coins .coin', function (b) { var k = [].indexOf.call(purse.children, b), n = up.indexOf(k), s = b.querySelector('span'), name = n >= 0 ? G.first(party[n]) : ''; b.hidden = k >= most; b.setAttribute('aria-pressed', String(n >= 0)); b.setAttribute('aria-label', T.t('Coin {n}', { n: k + 1 })); s.textContent = name; s.style.fontSize = name.length > 5 ? Math.max(12, 108 / name.length) + 'px' : ''; });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'The table won’t be the same without you' : most > 1 ? 'Turn a coin for each of you who is coming' : 'Turn the coin to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send it' : 'Pull the lever'));
}
function pull(then) { var e = $('lever'), k = 0, t = setInterval(function () { k++; G.cell(e, 12, 1, k < 12 ? k : 23 - k); if (k === 11) play([[90, 0, .25, .18, 'triangle'], [140, .02, .12, .1, 'square']]); if (k >= 23) { clearInterval(t); then(); } }, 42); }
/* the machine pays: coins pour down the screen */
function pour() {
  if (K.RM) return; var c = $('pour'), x = c.getContext('2d'), P = Math.min(2, window.devicePixelRatio || 1), W = c.width = innerWidth * P, H = c.height = innerHeight * P, sheet = new Image(), all = [], t0, i; c.hidden = false;
  for (i = 0; i < 95; i++) all.push({ x: Math.random() * W, y: -Math.random() * H * 1.9 - 60 * P, s: (22 + Math.random() * 40) * P, v: (.55 + Math.random() * .4) * H, k: Math.random() * 12, w: 9 + Math.random() * 14, a: Math.random() * 6.28 });
  var S = [523, 659, 784, 1047, 1319], chime = []; for (i = 0; i < 26; i++) chime.push([S[i % 5] * (i > 14 ? 2 : 1), i * .085, .05, .35, 'triangle']); for (i = 0; i < 34; i++) chime.push([2900 + Math.random() * 1800, .5 + Math.random() * 2.6, .016, .16]); play(chime);
  sheet.onload = function () { requestAnimationFrame(function step(t) { t0 = t0 || t; var s = (t - t0) / 1000, busy = false; x.clearRect(0, 0, W, H); all.forEach(function (o) { var y = o.y + o.v * s * (1 + .28 * s); if (y > H + o.s) return; busy = true; if (y < -o.s) return; x.save(); x.translate(o.x, y); x.rotate(o.a + s * .6); x.drawImage(sheet, (Math.floor(o.k + s * o.w) % 12) * 160, 0, 160, 160, -o.s / 2, -o.s / 2, o.s, o.s); x.restore(); }); if (busy) requestAnimationFrame(step); else c.hidden = true; }); }; sheet.src = 'assets/spin.webp' + Q;
}
var R = K.reply({ undecided: 'Turn a coin first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) {
  function end() { r.form.classList.add('sent'); $('rsvp').classList.add('over'); K.set('goneSay', T.t(yes ? 'You’re in. See you there.' : 'It’s on its way to us. Thank you for telling us.')); $('gone').hidden = false; if (!yes) return $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); K.set('wonName', G.first(name)); $('won').hidden = false; G.fit(); $('won').scrollIntoView({ block: 'center', behavior: 'auto' }); if (!K.RM) roll(); look(); setTimeout(pour, K.RM ? 0 : 1500); }
  if (yes && !K.RM) pull(end); else end();
} });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); }, look); K.onScroll(look); if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (K.after) K.after(); });
})();
