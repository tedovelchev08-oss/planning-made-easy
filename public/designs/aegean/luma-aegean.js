/* ============================================================
   AEGEAN on Twofold (window.lumaBoot)
   A bell rings over a white village and the film draws back until all of it is there. From then on the page
   walks down through its houses, and the day passes: noon, gold, dusk, and the windows light up one by one.
   Words are painted on the walls. The reply: a guest rings a bell for each of them.
   Plumbing: _shared/kit.js; words and corner: _shared/gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T, body = document.body, root = document.documentElement, Q = '?v=2', HOURS = ['noon', 'gold', 'dusk', 'night'], shape = 'tall', stops = [], houses = [], light = 0;
function url(n) { return 'url(assets/' + n + '.webp' + Q + ')'; }

/* ---------- houses ----------
   Each is one place rendered at four hours (aegean.py). Between two hours the later picture fades in over the earlier: walls turn, windows light.
   A wall is as long as the words on it: under the picture its last strip goes on. At its foot, flowers; then the sea again. */
function build(el, kind, least) {
  var s = K.make('div', 'stone ' + kind), h = { el: el, kind: kind, least: least || 0, layers: [], got: {} }; s.setAttribute('aria-hidden', 'true');
  HOURS.forEach(function (n, i) { if (i < h.least) return h.layers.push(null); var l = K.make('div', 'lay'); l.appendChild(K.make('i', 'roofs')); l.appendChild(K.make('i', 'wall')); if (kind === 'mill') l.appendChild(K.make('i', 'sails')); l.appendChild(K.make('i', 'edge')); s.appendChild(l); h.layers.push(l); });
  el.classList.add('house'); el.insertBefore(s, el.firstChild); h.stone = s; return h;
}
function fetch_(h, i) { var l = h.layers[i]; if (!l || h.got[i]) return; h.got[i] = 1; var n = HOURS[i]; l.children[0].style.backgroundImage = url(h.kind + '-' + n); l.children[1].style.backgroundImage = url(h.kind + '-wall-' + n); if (h.kind === 'mill') l.children[2].style.backgroundImage = url('sails-' + n); l.lastChild.style.backgroundImage = url('edge-' + n); }
/* in turn: the earlier hour whole, the later one over it */
function turn(list, L, least) { var a = Math.floor(L), f = L - a; if (L <= (least || 0)) { a = least || 0; f = 0; } list.forEach(function (l, i) { if (!l) return; var o = i === a ? 1 : i === a + 1 ? f : 0; if (l._o === o) return; l._o = o; l.style.opacity = o; l.style.visibility = o ? '' : 'hidden'; }); }

/* ---------- the sea behind ---------- */
var skies = [].slice.call(document.querySelectorAll('#sea .sky'));
function sky(i) { var e = skies[i]; if (e && e._s !== shape) { e._s = shape; e.style.backgroundImage = url('sea-' + shape + '-' + HOURS[i]); } }
/* most of the way through a house its hour stays; the change comes between two */
function held(v) { var a = Math.floor(v), f = K.clamp((v - a - .22) / .56, 0, 1); return a + f * f * (3 - 2 * f); }
function look() {
  dress(); var H = innerHeight, L = K.EDIT && scrollY < 4 ? 0 : held(G.along(stops)[0]), end = $('closing').getBoundingClientRect(), last = K.clamp((H * .9 - end.top) / (H * .6), 0, 1), day = $('the-day').getBoundingClientRect().top; light = L;
  [0, 1, 2, 3].forEach(function (i) { if (Math.abs(i - L) < 1.2) sky(i); }); turn(skies, L); $('first').style.opacity = $('veil').style.opacity = K.clamp((day + H * .30) / (H * .45), 0, 1); if (end.top < H * 2.5 && $('home')._s !== shape) { $('home')._s = shape; $('home').style.backgroundImage = url('home-' + shape); } $('home').style.opacity = last;
  $('sea').style.setProperty('--dim', (1 - .62 * K.clamp(L / 3, 0, 1)).toFixed(2)); $('boat').style.opacity = (1 - last) * (day < H * .2 ? 1 : 0);
  houses.forEach(function (h, n) {
    var r = h.el.getBoundingClientRect(); if (!r.height || r.top > H * 2 || r.bottom < -H) return; var a = Math.max(0, Math.floor(Math.min(at(houses[n - 1], h), h.hour))), b = Math.ceil(Math.max(at(houses[n + 1], h), h.hour)); for (var i = Math.max(a, h.least); i <= Math.min(3, b); i++) fetch_(h, i); turn(h.layers, L, h.least);
  });
  body.classList.toggle('dusk', L > 1.5); body.classList.toggle('night', L > 2.45); $('guide').style.setProperty('--sun', K.clamp(L / 3, 0, 1).toFixed(3)); $('guide').classList.toggle('moon', L > 2.3); corner();
}
function at(o, h) { return o ? o.hour : h.hour; }

/* the parts the bridge adds later (Good to know, the registry) get a house too */
function dress() { ['tf-know', 'luma-registry'].forEach(function (id, i) { var e = $(id); if (!e || e.querySelector(':scope > .stone')) return; houses = houses.filter(function (h) { return h.el !== e; }); var h = build(e, i ? 'dome' : 'table'); h.hour = 3; houses.push(h); order(); stops.push([e, [3]]); }); }
function order() { houses.sort(function (a, b) { return a.el.compareDocumentPosition(b.el) & 4 ? -1 : 1; }); }

G.fit = function () {
  var W = innerWidth, H = innerHeight, s = W > H ? 'wide' : 'tall'; root.style.setProperty('--u', Math.max(W / 8, Math.min(W / 2.75, 172)).toFixed(2) + 'px');
  if (s !== shape || !root.getAttribute('data-shape')) { shape = s; root.setAttribute('data-shape', s); $('film').poster = 'assets/start-' + s + '.webp' + Q; $('first').style.backgroundImage = url('first-' + s); }
  K.all('.names', function (n) { n.style.fontSize = ''; var full = parseFloat(getComputedStyle(n).fontSize), room = W - 36, w = 0; [].forEach.call(n.children, function (e) { w = Math.max(w, e.offsetWidth); }); if (getComputedStyle(n).flexDirection === 'row') w = n.scrollWidth; if (w > room) n.style.fontSize = full * room / w + 'px'; });
};
G.settle = function () { body.classList.remove('opening'); body.classList.add('settled', 'named'); };
G.open = function () {
  body.classList.add('opening'); G.fit(); var film = $('film'), t; function done() { clearInterval(t); G.settle(); setTimeout(function () { film.pause(); }, 900); }
  var stop = K.film(film, 'assets/open-' + shape + '.mp4' + Q, 4460, function () { t = K.at(film, 2700, function () { body.classList.add('named'); }); }, done); $('introSkip').onclick = function () { stop(false); };
};

/* what light an hour has: 0 noon, 1 gold, 2 dusk, 3 night */
function hourOf(s, before) { var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(K.txt(s.time)), h; if (!m) return before; h = +m[1] + (+(m[2] || 0)) / 60; if (/p/i.test(m[3] || '') && h < 12) h += 12; if (/a/i.test(m[3] || '') && h >= 12) h -= 12; return Math.max(before, h < 5 ? 3 : h < 15.5 ? 0 : h < 19 ? 1 : h < 21 ? 2 : 3); }
function render(d) {
  var f = G.words(d, 'Until the bells ring.'), list = $('tlItems'), box = $('frames'), now = 0, KINDS = ['table', 'mill', 'lights', 'vault', 'dome']; list.textContent = box.textContent = ''; houses = []; stops = [[$('hero'), [0]]]; K.all('.stone', function (s) { s.remove(); });
  function add(el, kind, hour, least) { var h = build(el, kind, least); h.hour = hour; houses.push(h); stops.push([el, [hour]]); }
  add($('the-day'), 'dome', 0); add($('story'), 'vault', 0);
  f.schedule.forEach(function (s, i) { var li = K.make('li', 'hour'), w = G.hour(s); now = hourOf(s, now); li.appendChild(w); if (K.real(s.photo)) li.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'hung')); list.appendChild(li); add(li, KINDS[i % 5], now); });
  now = Math.max(2, now); f.gallery.forEach(function (g) { box.appendChild(G.photo(g, 'hung')); }); add($('gallery'), 'lights', now); add($('rsvp'), 'bells', 3, 2);
}
var corner = G.corner(function (name) { return K.make('a', '', name); });

/* ---------- the reply: a bell for each guest ----------
   three, two and one, in the arches; a rung bell keeps swinging and has its guest's name on the sign under it, and falls still if it is touched again */
var box = $('bells'), rung = [], WHERE = [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [0, 2]], USE = { 1: [5], 2: [3, 4], 3: [5, 3, 4], 4: [5, 3, 4, 1], 5: [5, 3, 4, 0, 2], 6: [5, 3, 4, 1, 0, 2] }, NOTE = [523.25, 587.33, 659.25, 783.99, 880, 1046.5], air;
function ring(i, late) {                                        /* a small bronze bell: a few partials that die away */
  try { air = air || new (window.AudioContext || window.webkitAudioContext)(); if (air.state === 'suspended') air.resume(); var t = air.currentTime + (late || 0), f = NOTE[i]; [[.5, .30, 2.6], [1, .5, 2.2], [1.19, .28, 1.5], [1.5, .16, 1.1], [2, .30, .9], [2.74, .12, .5], [4.1, .05, .25]].forEach(function (p) { var o = air.createOscillator(), g = air.createGain(); o.frequency.value = f * p[0]; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(p[1] * .11, t + .004); g.gain.exponentialRampToValueAtTime(.0001, t + p[2]); o.connect(g); g.connect(air.destination); o.start(t); o.stop(t + p[2] + .05); }); } catch (e) { /* no sound here: the bell still swings */ }
}
WHERE.forEach(function (p, i) {
  var b = K.make('button', 'bell'), n = [3, 2, 1][p[1]]; b.type = 'button'; b.style.setProperty('--x', (4 + (p[0] - (n - 1) / 2) * .8).toFixed(3)); b.style.setProperty('--y', (4.2 - .1125 - (p[1] * 1.04 + .875) * .974).toFixed(3)); b.appendChild(K.make('i', 'cast')); b.appendChild(K.make('span')); box.appendChild(b);
  b.addEventListener('click', function () { var at = rung.indexOf(i); if (at >= 0) rung.splice(at, 1); else { rung.push(i); ring(i); } if (!rung.length) return R.answer(''); R.said = 'yes'; R.bring(rung.length); R.answer('yes'); });
});
function draw(R) {
  var most = Math.max(1, Math.min(6, R.most())), can = USE[most], yes = R.said === 'yes', party = R.party(), i; if (!yes) rung = []; else { while (rung.length > R.many()) rung.pop(); for (i = 0; rung.length < Math.min(R.many(), most) && i < most; i++) if (rung.indexOf(can[i]) < 0) rung.push(can[i]); }
  var seen = !R.form.classList.contains('undecided'); K.all('#bells .bell', function (b) { var k = [].indexOf.call(box.children, b), n = seen ? rung.indexOf(k) : -1, name = n >= 0 ? G.first(party[n]) : ''; b.hidden = can.indexOf(k) < 0; b.classList.toggle('rung', n >= 0); b.classList.toggle('named', !!name); b.setAttribute('aria-pressed', String(n >= 0)); b.setAttribute('aria-label', T.t('Bell {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent'); b.lastChild.textContent = name; b.lastChild.style.fontSize = name.length > 7 ? Math.max(12, 116 / name.length) + 'px' : ''; });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'The bells will miss you' : most > 1 ? 'Ring a bell for each of you who is coming' : 'Ring the bell to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send it' : 'Ring it out'));
}
var R = K.reply({ undecided: 'Ring a bell first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) {
  if (yes) { box.classList.add('all'); box.scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); for (var k = 0; k < 9; k++) ring(rung[k % rung.length] || 0, .25 + k * .31); }
  setTimeout(function () { r.form.classList.add('sent'); draw(r); $('replyHead').hidden = true; K.set('goneSay', T.t(yes ? 'We heard you. See you there.' : 'It’s on its way to us. Thank you for telling us.')); $('gone').hidden = false; $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); }, K.RM || !yes ? 0 : 2600);
} });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); }, look); K.onScroll(look);
})();
