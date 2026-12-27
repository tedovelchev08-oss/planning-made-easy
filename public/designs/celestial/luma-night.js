/* ============================================================
   CELESTIAL
   ------------------------------------------------------------
   The observatory is dark; two shutters draw apart and there is their night, with
   their names in it. Scrolling takes the guest out through the dome. Then the sky as
   a chart, the evening as star trails (fifteen degrees an hour), and a star of the
   guest's own, brought into focus. The sky is computed by sky.js; plumbing is
   _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, S = window.Sky, $ = K.$, T = K.T, txt = K.txt, body = document.body, night = S.night(''), here = '', still = K.RM || K.EDIT, hours = [];
/* where the open slit lands in each render: its middle, how wide it is, and where the names hang */
var DOME = { tall: { ratio: 9 / 16, x: .475, y: .285, w: .45 }, wide: { ratio: 16 / 9, x: .476, y: .235, w: .29 } };

function clock(s) { var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(txt(s)); if (!m) return null; var h = +m[1], a = (m[3] || '').toLowerCase(); if (a === 'p' && h < 12) h += 12; if (a === 'a' && h === 12) h = 0; return h + (+(m[2] || 0)) / 60; }
function render(d) {
  var f = K.facts(d), set = K.set; night = S.night(f.iso); set('dayVenue', f.venue); set('dayAddr', f.address);
  set('phaseName', T.t(night.phase)); set('phaseLit', T.t('{n}% lit', { n: night.lit })); set('shower', night.shower ? T.t('And falling stars: {shower}', { shower: T.t(night.shower) }) : '');
  K.all('.moon', function (m) { m.style.backgroundPosition = night.frame % 6 * 20 + '% ' + (night.frame / 6 | 0) * 25 + '%'; }); S.chart($('chart'), night);
  set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); $('couple').hidden = !f.photo; if (f.photo) $('couple').firstChild.src = f.photo; var told = txt(d.story1) || txt(d.story2); K.off('story', !told && !f.photo); $('story').classList.toggle('untold', !told && !K.EDIT);
  var list = $('tlItems'), first = null, was = 0; list.textContent = ''; hours = []; K.off('schedule', !f.schedule.length);
  f.schedule.forEach(function (s) {
    var h = clock(s.time), li = K.make('li'); if (h != null) { if (first == null) first = h; while (h < was) h += 24; was = h; } var turn = h == null ? null : Math.round((h - first) * 15); hours.push(turn == null ? (hours[hours.length - 1] || 0) : turn);
    if (txt(s.time)) li.appendChild(K.make('b', '', txt(s.time))); li.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(K.make('small', '', txt(s.venue))); if (turn) li.appendChild(K.make('em', '', T.t('the sky has turned {n}°', { n: turn })));
    if (K.real(s.photo)) { var i = K.make('img'); i.src = s.photo; i.alt = txt(s.title); i.loading = 'lazy'; li.appendChild(i); } list.appendChild(li);
  });
  K.off('gallery', !f.gallery.length); var box = $('plates'); box.textContent = '';
  f.gallery.forEach(function (g, n) { var b = K.make('button', 'glass'), i = K.make('img'); b.type = 'button'; i.src = g.photo; i.alt = txt(g.caption) || T.t('A photograph of the two of you'); i.loading = 'lazy'; b.appendChild(i); b.appendChild(K.make('span', '', txt(g.caption) || 'No ' + (n + 1))); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); });
  set('hashtag', txt(d.hashtag)); $('hashtag').hidden = !txt(d.hashtag) && !K.EDIT;
}

/* ---------- the dome ---------- */
var scene = null;
function fit() {
  scene = K.cover($('stage'), $('plate'), DOME, function (s) { $('dome').src = 'assets/dome-' + s + '.webp'; $('shutL').src = 'assets/shut-l-' + s + '.webp'; $('shutR').src = 'assets/shut-r-' + s + '.webp'; }); if (!scene) return;
  var c = scene.scene, l = $('light'), W = $('stage').clientWidth, H = $('stage').clientHeight, x = W / 2 + (c.x - .5) * scene.w, room = Math.min(c.w * scene.w, 2 * Math.min(x, W - x)) - 20; l.style.left = x + 'px'; l.style.top = H / 2 + (c.y - .5) * scene.h + 'px'; l.style.width = room + 'px';
  $('plate').style.transformOrigin = c.x * 100 + '% ' + c.y * 100 + '%'; var names = l.querySelectorAll('.nm'), big = Math.min(room / 2.6, H * .13); [].forEach.call(names, function (n) { n.style.fontSize = big + 'px'; }); var least = big; [].forEach.call(names, function (n) { if (n.scrollWidth > room) least = Math.min(least, big * room / n.scrollWidth); }); [].forEach.call(names, function (n) { n.style.fontSize = Math.max(26, least) + 'px'; });
}
var timer = 0;
function settle() { clearTimeout(timer); body.classList.remove('opening', 'draw'); body.classList.add('settled'); body.style.overflow = ''; }
function open() { body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); setTimeout(function () { if (body.classList.contains('opening')) body.classList.add('draw'); }, 750); timer = setTimeout(settle, 6400); }
$('introSkip').addEventListener('click', settle);

/* ---------- the sky behind everything, turning as the guest reads ---------- */
function heavens() { var s = Math.ceil(Math.hypot(innerWidth, innerHeight + 120)); $('sky').style.width = $('sky').style.height = s + 'px'; S.paint($('sky'), s, s, night, { zoom: innerWidth < 700 ? .60 : .52, lines: true }); }
var top_ = $('top'), show = K.menu($('moonBtn'), $('stars'), function (name, i) { var a = K.make('a'); a.style.setProperty('--x', [6, 34, 14, 46, 22, 40, 10, 30][i % 8] + '%'); a.appendChild(K.make('span', '', name)); return a; }, 100);
$('moonBtn').addEventListener('click', function () {                               /* the sections are a constellation: a line from star to star */
  var n = $('stars'); if (n.hidden) return; var old = n.querySelector('svg'), g = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), l = document.createElementNS('http://www.w3.org/2000/svg', 'polyline'), o = n.getBoundingClientRect(); if (old) old.remove();
  l.setAttribute('points', [].map.call(n.querySelectorAll('a'), function (a) { var r = a.getBoundingClientRect(); return (r.left - o.left + parseFloat(getComputedStyle(a).paddingLeft) - 22) + ',' + (r.top - o.top + r.height / 2); }).join(' ')); g.appendChild(l); n.insertBefore(g, n.firstChild);
});
var shown = -1;
function follow() {
  var vh = innerHeight, y = scrollY, all = Math.max(1, document.documentElement.scrollHeight - vh), now = ''; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .5) now = x[1]; }); if ($('closing').getBoundingClientRect().top < vh * .35) now = '';
  if (!still) { var z = K.clamp(y / (vh * .8), 0, 1); $('plate').style.transform = 'translate(-50%,-50%) scale(' + (1 + z * z * 2.4) + ')'; $('plate').style.opacity = K.clamp((1 - z) * 5, 0, 1); $('light').style.opacity = K.clamp(1.25 - z * 1.7, 0, 1); $('sky').style.transform = 'translate(-50%,-50%) rotate(' + -y / all * 60 + 'deg)'; }
  var p = K.clamp((y - vh * .8) / Math.max(1, all - vh * 1.2), 0, 1), up = y > vh * (still ? .6 : .95) && !!now; top_.classList.toggle('up', up); if (!up) show(false); top_.style.setProperty('--p', p.toFixed(4)); top_.style.setProperty('--y', (1 - Math.sin(p * Math.PI)).toFixed(3)); top_.classList.toggle('late', p > .5);
  if (now && now !== here) { here = now; $('moonWord').textContent = T.t(now); }
  /* the trails grow with the hours */
  var box = $('schedule').getBoundingClientRect(); if (box.height && box.top < vh && box.bottom > 0) { var li = $('tlItems').children, deg = 1.2, i; for (i = 0; i < li.length; i++) { var m = li[i].getBoundingClientRect(), mid = m.top + m.height / 2 - vh * .62, a = hours[i], b = i ? hours[i - 1] : 0; deg = Math.max(deg, b + (a - b) * K.clamp(1 - mid / m.height, 0, 1)); } if (still) deg = Math.max(12, hours[hours.length - 1] || 0); deg = Math.min(200, Math.max(1.2, deg)); if (Math.abs(deg - shown) > .25) { shown = deg; S.trails($('trails'), innerWidth, $('trails').clientHeight || vh, deg); } }
}

/* ---------- the reply: a star of their own, brought into focus ---------- */
var AT = [[.50, .47], [.30, .66], [.70, .30], [.72, .68], [.27, .32], [.52, .82]], focus = 0, want = 0, turnBy = 0, grab = null, moving = 0;
function look() {
  var c = $('view'), w = c.parentNode.clientWidth, g = w && S.size(c, w, w); if (!g) return; var R2 = R || { many: function () { return 1; }, said: '' }, n = R2.said === 'yes' ? R2.many() : 1, i, b = Math.pow(1 - focus, 1.3); g.fillStyle = '#060b1d'; g.fillRect(0, 0, w, w); g.globalCompositeOperation = 'lighter';
  for (i = 0; i < 90; i++) { var x = (Math.sin(i * 91.7) * 4375.5 % 1 + 1) % 1 * w, y = (Math.sin(i * 47.3) * 9341.7 % 1 + 1) % 1 * w, q = .8 + b * w * .045; g.fillStyle = 'rgba(205,218,255,' + (.75 * (1 - b) * (1 - b) + .035) * (.3 + i % 7 / 9) + ')'; g.beginPath(); g.arc(x, y, q, 0, 7); g.fill(); }
  if (n > 1) { g.strokeStyle = 'rgba(214,224,255,.42)'; g.lineWidth = 1; g.beginPath(); [4, 0, 2, 3, 1, 5].filter(function (k) { return k < n; }).forEach(function (k, j) { g[j ? 'lineTo' : 'moveTo'](AT[k][0] * w, AT[k][1] * w); }); g.stroke(); }
  for (i = 0; i < n; i++) { var px = AT[i][0] * w, py = AT[i][1] * w, r = 3.4 + b * w * .23, hue = i % 2 ? '206,222,255' : '255,232,190', s = g.createRadialGradient(px, py, 0, px, py, r * (b > .06 ? 1 : 9)); if (b > .06) { s.addColorStop(0, 'rgba(' + hue + ',' + (.30 + .5 * (1 - b)) + ')'); s.addColorStop(.86, 'rgba(' + hue + ',' + (.34 + .5 * (1 - b)) + ')'); s.addColorStop(1, 'rgba(' + hue + ',0)'); } else { s.addColorStop(0, 'rgba(255,255,255,1)'); s.addColorStop(.12, 'rgba(' + hue + ',.85)'); s.addColorStop(.35, 'rgba(' + hue + ',.16)'); s.addColorStop(1, 'rgba(' + hue + ',0)'); } g.fillStyle = s; g.beginPath(); g.arc(px, py, r * (b > .06 ? 1 : 9), 0, 7); g.fill(); if (b < .06) { g.strokeStyle = 'rgba(' + hue + ',.5)'; g.lineWidth = 1; g.beginPath(); g.moveTo(px - 30, py); g.lineTo(px + 30, py); g.moveTo(px, py - 30); g.lineTo(px, py + 30); g.stroke(); } }
  g.globalCompositeOperation = 'source-over'; $('ring').style.transform = 'rotate(' + turnBy.toFixed(1) + 'deg)';
}
function glide(to) { want = to; if (K.RM) { focus = to; return look(); } if (moving) return; moving = 1; (function step() { var d = want - focus; if (Math.abs(d) < .004) { focus = want; moving = 0; return look(); } focus += d * .09; turnBy += d * 16; look(); requestAnimationFrame(step); })(); }
function angle(e) { var b = $('scope').getBoundingClientRect(); return Math.atan2(e.clientY - b.top - b.height / 2, e.clientX - b.left - b.width / 2) * 180 / Math.PI; }
$('scope').addEventListener('pointerdown', function (e) { if (R.form.classList.contains('sent')) return; var b = this.getBoundingClientRect(), r = Math.hypot(e.clientX - b.left - b.width / 2, e.clientY - b.top - b.height / 2) / b.width; if (r < .27) return; grab = angle(e); this.setPointerCapture(e.pointerId); want = focus; });
$('scope').addEventListener('pointermove', function (e) { if (grab == null) return; var a = angle(e), d = (a - grab + 540) % 360 - 180; grab = a; turnBy += d; if (R.said === 'no') R.answer(''); focus = want = K.clamp(focus + d / 150, 0, 1); if (focus >= .97 && R.said !== 'yes') { focus = want = 1; R.answer('yes'); } else if (focus < .6 && R.said === 'yes') R.answer(''); look(); });
['pointerup', 'pointercancel'].forEach(function (n) { $('scope').addEventListener(n, function () { if (grab == null) return; grab = null; if (R.said === 'yes') glide(1); }); });
function draw(R) {
  var n = R.many(), yes = R.said === 'yes', box = $('labels'); $('clear').setAttribute('aria-pressed', String(yes)); $('clouded').setAttribute('aria-pressed', String(R.said === 'no'));
  $('less').disabled = n < 2; $('more').disabled = n >= Math.min(6, R.most()); K.set('manySay', n === 1 ? T.t('One star, for you') : T.t('{n} stars, one for each of you', { n: n }));
  K.set('say', T.t(R.said === 'no' ? 'Clouds have come over' : yes ? 'There you are' : 'Turn the ring until your star is sharp')); K.set('sendSay', T.t(R.said === 'no' ? 'Let us know' : 'Add it to our sky'));
  box.textContent = ''; if (yes) R.party().forEach(function (p, i) { if (!txt(p)) return; var s = K.make('span', '', txt(p)); s.style.left = AT[i][0] * 100 + '%'; s.style.top = AT[i][1] * 100 + '%'; box.appendChild(s); }); if (grab == null) glide(yes ? 1 : R.said === 'no' ? .55 : focus > .9 ? .25 : focus); look();
}
var R = K.reply({ undecided: 'Bring your star into focus first, or tell us you can’t make it.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); K.set('goneSay', T.t(yes ? 'Your star is in our sky now. See you under it.' : 'Thank you for telling us. We will look up and think of you.')); $('gone').hidden = false; $('scope').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); follow(); } });
$('clear').addEventListener('click', function () { R.answer(R.said === 'yes' ? '' : 'yes'); }); $('clouded').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });
$('less').addEventListener('click', function () { R.bring(R.many() - 1); }); $('more').addEventListener('click', function () { R.bring(R.many() + 1); });

/* ---------- start ---------- */
function measure() { fit(); shown = -1; follow(); look(); }
K.onScroll(follow); K.onResize(function () { heavens(); measure(); }); K.after = measure;
if (still) body.classList.add('still');
K.start(function (d) { render(d); R.draw(); heavens(); fit(); K.opening(open, settle); measure(); K.reveal('.rise'); });
})();
