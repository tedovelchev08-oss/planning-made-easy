/* ============================================================
   SUNRISE on Twofold (window.lumaBoot)
   The sun comes up behind a gate and doves fly out over the names. Below it the sky is the clock:
   its colours are the ones of the hour the guest has reached, read from the couple's own times.
   A dove leaves the rail at every hour, and one flies for each guest who says yes.
   Plumbing: _shared/kit.js, the gate: _shared/gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T, root = document.documentElement, stops = [];
/* the sky at an hour: top, middle, foot, and how much of the stars */
function rgb(h) { return [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
function sky(a, m, z, n) { return [rgb(a), rgb(m), rgb(z), n || 0]; }
var DAY = [[4, sky('#0b1038', '#2b1f5a', '#6d3f70', .6)], [5.6, sky('#7d1338', '#d8344a', '#ee8230')], [7, sky('#2f559f', '#8a6fae', '#e88a5e')], [9.5, sky('#1c5cb0', '#3b83cf', '#6aa9e0')], [14, sky('#155aae', '#2f7fce', '#78b2e8')], [16.5, sky('#285cb2', '#7d86cc', '#f0a48a')], [18.5, sky('#54397f', '#c65a5c', '#ee9440')], [20, sky('#34195a', '#a93358', '#e0632f')], [21.3, sky('#151a48', '#46306f', '#a34f68', .35)], [22.5, sky('#080d30', '#141b4c', '#343069', 1)], [28, sky('#0b1038', '#2b1f5a', '#6d3f70', .6)]];
function at(h) { if (h < 4) h += 24; var i = 0; while (i < DAY.length - 2 && DAY[i + 1][0] < h) i++; return G.mix(DAY[i][1], DAY[i + 1][1], K.clamp((h - DAY[i][0]) / (DAY[i + 1][0] - DAY[i][0]), 0, 1)); }
function hour(t) { var m = /(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(t || ''); if (!m) return null; var h = +m[1], p = (m[3] || '').toLowerCase(); if (p === 'p' && h < 12) h += 12; if (p === 'a' && h === 12) h = 0; return h + (+(m[2] || 0)) / 60; }

/* ---------- doves ---------- */
function rail(doves) { var r = K.make('div', 'rail'); r.setAttribute('aria-hidden', 'true'); (doves || []).forEach(function (x) { var d = K.make('i', 'dove' + (x[1] ? ' flip' : '')); d.style.left = x[0] + '%'; r.appendChild(d); }); return r; }
function away(li) { var d = li.querySelector('.dove'); if (!d || K.RM || K.EDIT || d.classList.contains('gonefly')) return; var w = K.make('div'), right = d.classList.contains('flip'); w.style.cssText = 'position:absolute;bottom:-22px;left:' + d.style.left + ';width:170px;height:170px;pointer-events:none' + (right ? ';transform:scaleX(-1)' : ''); var o = K.make('div', 'off'); o.style.bottom = '110px'; o.appendChild(K.make('i', 'wing')); w.appendChild(o); d.parentNode.appendChild(w); d.classList.add('gonefly'); setTimeout(function () { w.remove(); }, 4300); }

function render(d) {
  var f = G.words(d, 'Come and stand in the light with us.'), list = $('tlItems'), box = $('frames'), last = 12; $('medal').hidden = !f.iso; list.textContent = box.textContent = ''; stops = [[$('hero'), at(5.6)], [$('the-day'), at(7)], [$('story'), at(10)]];
  f.schedule.forEach(function (s, i) { var li = K.make('li'), h = hour(s.time); li.appendChild(G.hour(s)); if (K.real(s.photo)) li.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'stood')); li.appendChild(rail(i % 2 ? [[12, 1], [70, 0]] : [[62, 0], [22, 1]])); list.appendChild(li); if (h == null) h = last + 1; last = h; stops.push([li, at(h)]); });
  for (var i = 0; i < f.gallery.length; i += 2) { var row = K.make('div', 'leant'); f.gallery.slice(i, i + (innerWidth > 760 ? 2 : 1)).forEach(function (g) { row.appendChild(G.photo(g, 'frame')); }); if (innerWidth <= 760) i--; box.appendChild(row); box.appendChild(rail()); }
  stops.push([$('gallery'), at(22.5)], [$('rsvp'), at(6.4)]);
  if ('IntersectionObserver' in window && !K.RM) { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); setTimeout(function () { away(e.target.parentNode); }, 350); } }); }, { rootMargin: '0px 0px -22% 0px' }); K.all('#tlItems .rail', function (e) { io.observe(e); }); }
}

/* ---------- the light ---------- */
var far = $('far'), was = '';
function stars() { var c = far.getContext && far.getContext('2d'), w = innerWidth, h = $('sky').clientHeight || innerHeight; if (!c) return; far.width = w; far.height = h; for (var i = 0; i < 190; i++) { var r = Math.pow(Math.random(), 4) * 1.5 + .4; c.globalAlpha = .35 + Math.random() * .65; c.fillStyle = Math.random() < .3 ? '#ffe9c9' : '#fff'; c.beginPath(); c.arc(Math.random() * w, Math.random() * h * .8, r, 0, 7); c.fill(); } }
var corner = G.corner(function (name) { return K.make('a', '', name); }, function (p) { root.style.setProperty('--turn', (p * 1.5).toFixed(3)); });
function look() {
  var more = ['tf-know', 'luma-registry'].map(function (id, i) { return [$(id), at(i ? 5.9 : 7.4)]; }).concat([[$('closing'), at(5.6)]]), s = G.along(stops.concat(more)), v = s.slice(0, 3).map(function (c) { return c.map(Math.round).join(' '); }), key = v.join() + s[3].toFixed(2);
  if (key !== was) { was = key; root.style.setProperty('--a', v[0]); root.style.setProperty('--m', v[1]); root.style.setProperty('--z', v[2]); root.style.setProperty('--n', s[3].toFixed(2)); } corner();
}

/* ---------- the reply: a dove for each guest ---------- */
var UP = [[22, 50], [64, 26], [42, 158], [82, 122], [16, 196], [62, 232]], box = $('flock'), open = [], base = rail(); box.appendChild(base);
for (var n = 0; n < 6; n++) (function (i) { var b = K.make('button', 'bird'); b.type = 'button'; b.appendChild(K.make('i', 'sit')); b.appendChild(K.make('i', 'wing')); b.appendChild(K.make('span')); b.addEventListener('click', function () { var at = open.indexOf(i); if (at >= 0) open.splice(at, 1); else open.push(i); if (!open.length) return R.answer(''); R.said = 'yes'; R.bring(open.length); R.answer('yes'); }); box.appendChild(b); })(n);
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), i; if (!yes) open = []; else { while (open.length > R.many()) open.pop(); for (i = 0; open.length < Math.min(R.many(), most) && i < most; i++) if (open.indexOf(i) < 0) open.push(i); }
  [].forEach.call(box.querySelectorAll('.bird'), function (b, k) { var n = open.indexOf(k), on = n >= 0; b.hidden = k >= most; b.style.left = (on ? UP[k][0] : most < 2 ? 50 : 14 + 72 * k / (most - 1)) + '%'; b.style.top = (on ? UP[k][1] : 288 + (k % 2) * 3) + 'px'; b.style.setProperty('--hit', K.clamp(Math.min(760, innerWidth) * .72 / Math.max(1, most - 1), 48, 112) + 'px'); b.classList.toggle('open', on); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', T.t('Dove {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent'); b.lastChild.textContent = on ? G.first(party[n]) : ''; });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'The sky will miss you' : most > 1 ? 'Let a dove fly for each of you who is coming' : 'Let the dove fly to say yes')); K.set('sendSay', T.t('Send it'));
}
var R = K.reply({ undecided: 'Let a dove fly first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) { $('rsvpSubmit').classList.add('up'); setTimeout(function () { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'It’s on its way to us. See you there.' : 'It’s on its way to us. Thank you for telling us.')); $('gone').hidden = false; $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); }, K.RM ? 0 : 1700); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); }, function () { stars(); look(); }); K.onScroll(look);
})();
