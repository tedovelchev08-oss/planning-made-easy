/* ============================================================
   CELESTIAL
   ------------------------------------------------------------
   The observatory is dark; two shutters draw apart and there is their night, with
   their names in it. Scrolling takes the guest out through the dome, and from there on
   nothing but stars stands behind the words. To say yes the guest taps one, and another
   for everyone they bring. The sky is computed by sky.js; plumbing is _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, S = window.Sky, $ = K.$, T = K.T, txt = K.txt, body = document.body, night = S.night(''), here = '', still = K.RM || K.EDIT;
/* where the open slit lands in each render: its middle, how wide it is, and where the names hang */
var DOME = { tall: { ratio: 9 / 16, x: .475, y: .285, w: .45 }, wide: { ratio: 16 / 9, x: .476, y: .235, w: .29 } };

function render(d) {
  var f = K.facts(d), set = K.set; night = S.night(f.iso); set('dayVenue', f.venue); set('dayAddr', f.address);
  set('phaseName', T.t(night.phase)); set('phaseLit', T.t('{n}% lit', { n: night.lit })); set('shower', night.shower ? T.t('And falling stars: {shower}', { shower: T.t(night.shower) }) : '');
  K.all('.moon', function (m) { m.style.backgroundPosition = night.frame % 6 * 20 + '% ' + (night.frame / 6 | 0) * 25 + '%'; });
  set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); $('couple').hidden = !f.photo; if (f.photo) $('couple').firstChild.src = f.photo; var told = txt(d.story1) || txt(d.story2); K.off('story', !told && !f.photo); $('story').classList.toggle('untold', !told && !K.EDIT);
  var list = $('tlItems'); list.textContent = ''; K.off('schedule', !f.schedule.length);
  f.schedule.forEach(function (s) {
    var li = K.make('li', 'rise');
    if (txt(s.time)) li.appendChild(K.make('b', '', txt(s.time))); li.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(K.make('small', '', txt(s.venue)));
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
function heavens() { var s = Math.ceil(Math.hypot(innerWidth, innerHeight + 120)); $('sky').style.width = $('sky').style.height = s + 'px'; S.paint($('sky'), s, s, night, { zoom: innerWidth < 700 ? .60 : .52 }); }
var top_ = $('top'), show = K.menu($('moonBtn'), $('stars'), function (name, i) { var a = K.make('a'); a.style.setProperty('--x', [6, 34, 14, 46, 22, 40, 10, 30][i % 8] + '%'); a.appendChild(K.make('span', '', name)); return a; }, 100);
$('moonBtn').addEventListener('click', function () {                               /* the sections are a constellation: a line from star to star */
  var n = $('stars'); if (n.hidden) return; var old = n.querySelector('svg'), g = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), l = document.createElementNS('http://www.w3.org/2000/svg', 'polyline'), o = n.getBoundingClientRect(); if (old) old.remove();
  l.setAttribute('points', [].map.call(n.querySelectorAll('a'), function (a) { var r = a.getBoundingClientRect(); return (r.left - o.left + parseFloat(getComputedStyle(a).paddingLeft) - 22) + ',' + (r.top - o.top + r.height / 2); }).join(' ')); g.appendChild(l); n.insertBefore(g, n.firstChild);
});
function follow() {
  var vh = innerHeight, y = scrollY, all = Math.max(1, document.documentElement.scrollHeight - vh), now = ''; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .5) now = x[1]; }); if ($('closing').getBoundingClientRect().top < vh * .35) now = '';
  if (!still) { var z = K.clamp(y / (vh * .8), 0, 1); $('plate').style.transform = 'translate(-50%,-50%) scale(' + (1 + z * z * 2.4) + ')'; $('plate').style.opacity = K.clamp((1 - z) * 5, 0, 1); $('light').style.opacity = K.clamp(1.25 - z * 1.7, 0, 1); $('sky').style.transform = 'translate(-50%,-50%) rotate(' + -y / all * 60 + 'deg)'; }
  var p = K.clamp((y - vh * .8) / Math.max(1, all - vh * 1.2), 0, 1), up = y > vh * (still ? .6 : .95) && !!now; top_.classList.toggle('up', up); if (!up) show(false); top_.style.setProperty('--p', p.toFixed(4)); top_.style.setProperty('--y', (1 - Math.sin(p * Math.PI)).toFixed(3)); top_.classList.toggle('late', p > .5);
  if (now && now !== here) { here = now; $('moonWord').textContent = T.t(now); }
}

/* ---------- the reply: a star for everyone who comes ---------- */
var AT = [[50, 46], [24, 62], [77, 30], [73, 74], [22, 24], [46, 84]], ORDER = [4, 1, 0, 2, 3, 5], wish = $('wish');
AT.forEach(function (p, i) {
  var b = K.make('button', 'star'); b.type = 'button'; b.style.left = p[0] + '%'; b.style.top = p[1] + '%'; b.style.setProperty('--d', i * .7 + 's'); b.appendChild(K.make('i')); b.appendChild(K.make('span')); wish.appendChild(b);
  b.addEventListener('click', function () { var n = R.said === 'yes' ? R.many() : 0; if (i >= n) { if (R.said !== 'yes') R.answer('yes'); R.bring(n + 1); } else if (n > 1) R.bring(n - 1); else R.answer(''); });
});
function draw(R) {
  var yes = R.said === 'yes', n = yes ? R.many() : 0, most = Math.min(6, R.most()), party = R.party();
  K.all('.star', function (b) { var i = [].indexOf.call(wish.querySelectorAll('.star'), b), on = i < n; b.hidden = i >= most; b.classList.toggle('lit', on); b.setAttribute('aria-pressed', String(on)); b.lastChild.textContent = on ? txt(party[i]) : ''; b.setAttribute('aria-label', on && txt(party[i]) || T.t('Star {n}', { n: i + 1 })); });
  wish.querySelector('polyline').setAttribute('points', ORDER.filter(function (k) { return k < n; }).map(function (k) { return AT[k].join(','); }).join(' ')); $('clouded').setAttribute('aria-pressed', String(R.said === 'no'));
  K.set('say', T.t(R.said === 'no' ? 'We will miss you' : !yes ? 'Tap a star to say you’re coming' : n < most ? 'Bringing someone? Tap a star for them too' : 'There you are')); K.set('sendSay', T.t(R.said === 'no' ? 'Let us know' : 'Add it to our sky'));
}
function shower() { if (K.RM) return; var box = K.make('div', 'shower'); for (var i = 0; i < 14; i++) { var m = K.make('i'); m.style.left = 20 + i * 37 % 95 + '%'; m.style.top = i * 23 % 60 - 5 + '%'; m.style.animationDelay = i * .23 + 's'; box.appendChild(m); } body.appendChild(box); setTimeout(function () { box.remove(); }, 6000); }
var R = K.reply({ undecided: 'Tap a star first, or tell us you can’t make it.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); K.set('goneSay', T.t(yes ? 'Your star is in our sky now. See you under it.' : 'Thank you for telling us. We will look up and think of you.')); $('gone').hidden = false; wish.scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); if (yes) shower(); follow(); } });
$('clouded').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

/* ---------- start ---------- */
function measure() { fit(); follow(); }
K.onScroll(follow); K.onResize(function () { heavens(); measure(); }); K.after = measure;
if (still) body.classList.add('still');
K.start(function (d) { render(d); R.draw(); heavens(); fit(); K.opening(open, settle); measure(); K.reveal('.rise'); });
})();
