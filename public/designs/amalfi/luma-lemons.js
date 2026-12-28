/* ============================================================
   AMALFI
   ------------------------------------------------------------
   The film starts up among the lemons and comes down to a painted plate with the
   couple's names on it. The day is the label of a bottle, the story a wall of
   glazed tiles, the hours a menu under a lemon; and a guest's yes turns a tile
   in the wall, with their name painted on it. A street sign says where they are. Plumbing
   (details, calendar, sending) is _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, $ = K.$, T = K.T, txt = K.txt, body = document.body, still = K.RM || K.EDIT;
/* the square inside the plate's white middle, in each render (lunch-<shape>.json); the label's corners (bottle.json) */
var TABLE = {
  tall: { ratio: 9 / 16, at: [[.29854, .62803], [.69727, .62972], [.7401, .7887], [.24153, .78606]] },
  wide: { ratio: 16 / 9, at: [[.41666, .68896], [.5771, .6912], [.58842, .84648], [.39763, .84331]] }
}, LABEL = [[.24639, .15146], [.75361, .15146], [.74742, .9501], [.25258, .9501]],
TILE = { 'the-day': 0, story: 1, schedule: 2, gallery: 7, rsvp: 4, 'tf-know': 5, 'luma-registry': 6 };

function render(d) {
  var f = K.facts(d), set = K.set, told = txt(d.story1) || txt(d.story2); set('dayVenue', f.venue); set('dayAddr', f.address); $('dress').hidden = !f.dress;
  set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); K.off('story', !told && !f.photo); $('told').hidden = !told && !K.EDIT;
  $('mural').classList.toggle('drawn', !f.photo); $('couple').onload = function () { this.parentNode.style.setProperty('--rows', K.clamp(Math.round(4 * this.naturalHeight / this.naturalWidth), 2, 6)); }; $('couple').src = f.photo || 'assets/tiles.webp'; $('couple').alt = f.photo ? T.t('The two of you') : '';
  var list = $('tlItems'); list.textContent = ''; K.off('schedule', !f.schedule.length);
  f.schedule.forEach(function (s) { var li = K.make('li'); li.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(K.make('small', '', txt(s.venue))); if (txt(s.time)) li.appendChild(K.make('b', '', txt(s.time))); if (K.real(s.photo)) { var i = K.make('img'); i.src = s.photo; i.alt = txt(s.title); i.loading = 'lazy'; li.appendChild(i); } list.appendChild(li); });
  K.off('gallery', !f.gallery.length); var box = $('wall'); box.textContent = '';
  f.gallery.forEach(function (g) { var b = K.make('button', 'glazed'), i = K.make('img'); b.type = 'button'; i.src = g.photo; i.alt = txt(g.caption) || T.t('A photograph of the two of you'); i.loading = 'lazy'; b.appendChild(i); if (txt(g.caption)) b.appendChild(K.make('span', '', txt(g.caption))); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); });
  set('hashtag', txt(d.hashtag)); $('hashtag').hidden = !txt(d.hashtag) && !K.EDIT;
}

/* ---------- the plate: names as large as its white middle takes ---------- */
var film = $('film'), stop = null;
function paint(n) {
  if (document.activeElement && n.contains(document.activeElement)) return; var parts = [].filter.call(n.children, function (x) { return x.tagName === 'SPAN'; }), size = 300;
  n.style.fontSize = size + 'px'; parts.forEach(function (p) { size = Math.min(size, 300 * 900 / Math.max(1, p.scrollWidth)); }); n.style.fontSize = Math.max(90, size) + 'px';
}
function fit() {
  var c = K.cover($('hero'), $('plate'), TABLE, function (s) { $('still').src = 'assets/lunch-' + s + '.webp'; }); if (!c) return; K.lay($('names'), c.scene.at, c.w, c.h, 1000, 1000); paint($('names'));
  c = K.cover($('closing'), $('endPlate'), TABLE, function (s) { $('end').src = 'assets/night-' + s + '.webp'; }); K.lay($('endNames'), c.scene.at, c.w, c.h, 1000, 1000); paint($('endNames'));
  var b = $('bottle'), l = $('label'); K.lay(l, LABEL, b.clientWidth, b.clientHeight, 540, 1254); l.style.setProperty('--k', 1); if (l.scrollHeight > 1262) l.style.setProperty('--k', Math.max(.62, 1240 / l.scrollHeight));
}
function settle() { body.classList.remove('opening', 'open'); body.classList.add('settled'); body.style.overflow = ''; $('still').style.visibility = ''; setTimeout(function () { try { film.pause(); } catch (e) {} film.hidden = true; }, 900); }
function open() {
  fit(); body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); $('still').style.visibility = 'hidden';
  stop = K.film(film, 'assets/lunch-' + $('hero').getAttribute('data-shape') + '.mp4', 5200, function () { $('still').style.visibility = ''; setTimeout(function () { if (body.classList.contains('opening')) body.classList.add('open'); }, 2700); }, settle);
}
$('introSkip').addEventListener('click', function () { if (stop) stop(); });

/* ---------- a street sign, and a wall of tiles behind it ---------- */
function tile(el, id) { var i = TILE[id]; if (i == null) i = 3; el.style.setProperty('--i', i % 4); el.style.setProperty('--j', i / 4 | 0); return el; }
var here = '', menu = K.menu($('plaque'), $('tiles'), function (name, i) { var a = K.make('a'), s = K.sections()[i]; a.appendChild(tile(K.make('i', 'tile'), s && s[0].id)); a.appendChild(K.make('span', '', name)); return a; }, 90);
function follow() {
  var vh = innerHeight, now = null; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .45) now = x; }); if ($('closing').getBoundingClientRect().top < vh * .35) now = null;
  $('top').classList.toggle('up', !!now); if (!now) return menu(false); if (now[1] === here) return; here = now[1]; $('plaqueSay').textContent = T.t(here); tile($('plaqueTile'), now[0].id); var p = $('plaque'); p.classList.remove('turn'); void p.offsetWidth; p.classList.add('turn');
}

/* ---------- the reply: a tile for each guest ----------
   Six plain tiles in the wall. Tapping one turns it to its painted side with a guest's name;
   tapping it again turns it back. */
var wall = $('setting'), turned = [], FACES = [0, 1, 3, 6, 2, 7];
[0, 1, 2, 3, 4, 5].forEach(function (i) {
  var b = K.make('button', 'azulejo'), f = K.make('span', 'face'), w = K.make('span', 'name'), t = FACES[i]; b.type = 'button'; f.style.backgroundPosition = t % 4 * 100 / 3 + '% ' + (t > 3 ? 100 : 0) + '%'; f.appendChild(w); b.appendChild(K.make('span', 'plain')); b.appendChild(f); wall.appendChild(b);
  b.addEventListener('click', function () { var at = turned.indexOf(i); if (at >= 0) turned.splice(at, 1); else turned.push(i); if (!turned.length) return R.answer(''); R.said = 'yes'; R.bring(turned.length); R.answer('yes'); });
});
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', no = R.said === 'no', who = R.party(), k;
  if (!yes) turned = []; else { while (turned.length > R.many()) turned.pop(); for (k = 0; turned.length < Math.min(R.many(), most) && k < 6; k++) if (turned.indexOf(k) < 0) turned.push(k); }
  wall.className = 'setting of' + most;
  [].forEach.call(wall.children, function (b, i) {
    var at = turned.indexOf(i), t = at >= 0, w = b.querySelector('.name'); b.hidden = i >= most; b.classList.toggle('turned', t); b.setAttribute('aria-pressed', String(t)); b.setAttribute('aria-label', T.t('Tile {n}', { n: i + 1 })); b.disabled = R.form.classList.contains('sent');
    w.textContent = t ? txt(who[at]).split(/\s+/)[0] : ''; w.style.fontSize = ''; var room = b.clientWidth * .74; if (room && w.scrollWidth > room) w.style.fontSize = Math.max(12, parseFloat(getComputedStyle(w).fontSize) * room / w.scrollWidth) + 'px';
  });
  $('cant').setAttribute('aria-pressed', String(no)); K.set('cant', T.t(no ? 'Change your reply' : 'I can’t come'));
  K.set('say', T.t(no ? 'Then take a lemon, with our love' : !yes ? 'Tap a tile to say yes' : R.many() < most ? 'Turn another if there are more of you' : 'You’re on our wall')); K.set('sendSay', T.t(no ? 'Send our regrets' : R.many() > 1 ? 'Set them in the wall' : 'Set it in the wall'));
}
var R = K.reply({ undecided: 'Turn a tile first, or tell us you can’t come.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'You’re part of the wall now. Come hungry.' : 'Thank you for telling us. We’ll raise a glass to you.')); $('gone').hidden = false; wall.scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); follow(); } });
$('cant').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

/* ---------- start ---------- */
function measure() { fit(); follow(); }
K.onScroll(follow); K.onResize(function () { measure(); R.draw(); }); K.after = measure; if (still) body.classList.add('still');
K.start(function (d) { render(d); R.draw(); fit(); K.opening(open, settle); follow(); K.reveal('.rise, #tlItems li'); });
})();
