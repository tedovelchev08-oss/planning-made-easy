/* ============================================================
   PALM SHADOW
   ------------------------------------------------------------
   The sun comes round until its light stands still on the wall and the names
   fall into place as shadow. Scrolling moves the afternoon on: patches of sun
   open as they are reached, a sundial's shadow walks from moment to moment,
   and a guest answers by opening the shutters, one pane for each of them.
   Plumbing (details, calendar, sending) is _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, $ = K.$, T = K.T, txt = K.txt, body = document.body;
/* where the lit part of the wall lands in each render (wall-<shape>.json) */
var WALL = {
  tall: { ratio: 9 / 16, at: [[.23288, .29556], [.75414, .2939], [.75603, .58888], [.23091, .58838]] },
  wide: { ratio: 16 / 9, at: [[.37498, .20694], [.61895, .20448], [.6201, .64112], [.37378, .64038]] }
}, PANES = 6, now = '';

function render(d) {
  var f = K.facts(d), set = K.set;
  set('cardAbove', txt(d.cardAbove)); set('storyHeadline', txt(d.storyHeadline)); set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2));
  $('couple').hidden = !f.photo; if (f.photo) $('couple').firstChild.src = f.photo;
  K.off('story', !txt(d.story1) && !txt(d.story2) && !txt(d.storyHeadline) && !f.photo);
  set('dayVenue', f.venue); set('dayAddr', f.address);
  set('scheduleHeading', txt(d.scheduleHeading) || T.t('The order of the day'));
  var list = $('tlItems'), marks = $('marks'), n = f.schedule.length; list.textContent = marks.textContent = ''; K.off('schedule', !n);
  f.schedule.forEach(function (s, i) {
    var li = K.make('li'), a = n > 1 ? 55 - 110 * i / (n - 1) : 0, r = a * Math.PI / 180, m = K.make('b', '', txt(s.time));
    if (txt(s.time)) li.appendChild(K.make('b', '', txt(s.time))); li.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) li.appendChild(K.make('small', '', txt(s.venue)));
    if (K.real(s.photo)) { var p = K.make('div', 'print'), img = K.make('img'); img.src = s.photo; img.alt = txt(s.title); img.loading = 'lazy'; p.appendChild(img); li.appendChild(p); }
    li.setAttribute('data-a', a); list.appendChild(li); m.style.setProperty('--mx', (-Math.sin(r) * .488).toFixed(4)); m.style.setProperty('--my', (Math.cos(r) * .605).toFixed(4)); marks.appendChild(m);
  });
  set('galleryHeading', txt(d.galleryHeading) || T.t('A few of ours')); K.off('gallery', !f.gallery.length); var box = $('prints'); box.textContent = '';
  f.gallery.forEach(function (g, i) { var b = K.make('button', 'print rise'), img = K.make('img'); b.type = 'button'; b.style.setProperty('--r', [-1.1, .8, 1.3, -.6][i % 4] + 'deg'); img.src = g.photo; img.alt = txt(g.caption) || T.t('A photograph of the two of you'); img.loading = 'lazy'; b.appendChild(img); b.appendChild(K.make('i', 'leaf ' + (i % 2 ? 'a' : 'b'))); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); });
  set('closingLine', txt(d.closingLine));
}

/* ---------- the names on the wall ---------- */
function fit() {
  [['hero', 'plate', 'still', 'wall-', 'cast'], ['closing', 'nightPlate', 'night', 'night-', 'castNight']].forEach(function (x) {
    var c = K.cover($(x[0]), $(x[1]), WALL, function (s) { $(x[2]).src = 'assets/' + x[3] + s + '.webp'; }), el = $(x[4]); if (!c) return;
    K.lay(el, c.scene.at, c.w, c.h, 1000, c.shape === 'wide' ? 1006 : 1000);
    [].forEach.call(el.querySelectorAll('.nm,.above,.when'), function (e) { if (e.isContentEditable && document.activeElement === e) return; if (!(e.classList.contains('when') && x[0] === 'closing')) K.shrink(e, 960, 40); });
  });
}

/* ---------- the opening ---------- */
var film = $('film'), stop = null;
function settle() { body.classList.remove('opening', 'arriving'); body.classList.add('settled'); body.style.overflow = ''; $('still').style.visibility = ''; setTimeout(function () { try { film.pause(); } catch (e) {} film.hidden = true; }, 900); }
function open() {
  fit(); body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); $('still').style.visibility = 'hidden';
  stop = K.film(film, 'assets/wall-' + $('hero').getAttribute('data-shape') + '.mp4', 3700, function () { $('still').style.visibility = ''; setTimeout(function () { if (body.classList.contains('opening')) body.classList.add('arriving'); }, 1150); }, settle);
}
$('introSkip').addEventListener('click', function () { if (stop) stop(); });

/* ---------- the sun goes over the page ---------- */
var bar = $('path'), sun = $('sun'), word = $('now'), close = K.menu(sun, $('louvres'), function (name, i) { var a = K.make('a', '', name); a.style.setProperty('--i', i); return a; }, 96);
function sky(t) { var W = innerWidth, x = 30 + (W - 60) * t; return [x, 58 - 30 * Math.sin(Math.PI * t)]; }
function draw() { var p = []; for (var i = 0; i <= 40; i++) p.push(sky(i / 40).map(function (n) { return n.toFixed(1); }).join(' ')); $('arc').setAttribute('d', 'M' + p.join('L')); }
function follow() {
  var vh = innerHeight, up = scrollY > vh * .7, most = document.documentElement.scrollHeight - vh, t = K.clamp((scrollY - vh * .5) / Math.max(1, most - vh * .5), 0, 1), p = sky(t), here = ''; bar.classList.toggle('up', up); if (!up) close(false);
  sun.style.setProperty('--x', p[0] + 'px'); sun.style.setProperty('--y', p[1] + 'px'); sun.style.setProperty('--disc', 'rgb(255,' + Math.round(218 - 80 * t) + ',' + Math.round(150 - 90 * t) + ')');
  body.classList.toggle('night', $('closing').getBoundingClientRect().top < vh * .55);
  K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .5) here = x[1]; }); if (body.classList.contains('night')) here = '';
  if (here !== now) { now = here; word.textContent = here ? T.t(here) : ''; } if (t < .5) { word.style.left = p[0] + 32 + 'px'; word.style.right = 'auto'; } else { word.style.right = innerWidth - p[0] + 32 + 'px'; word.style.left = 'auto'; }
  /* the sundial: the shadow stands on the moment being read */
  var items = $('tlItems').children; if (!items.length || !$('schedule').offsetHeight) return;
  var line = innerWidth < 900 ? Math.min(vh - 150, $('dial').getBoundingClientRect().bottom + 130) : vh * .5, on = 0; [].forEach.call(items, function (li, i) { if (li.getBoundingClientRect().top < line) on = i; });
  [].forEach.call(items, function (li, i) { li.classList.toggle('on', K.EDIT || i === on); $('marks').children[i].classList.toggle('on', i === on); }); $('gnomon').style.setProperty('--a', items[on].getAttribute('data-a') + 'deg');
}

/* ---------- the reply: one pane of sun for each guest ---------- */
var panes = $('panes'), shutters = $('blinds'), wait = 0;
function show(R) {
  var n = R.many(), most = Math.min(PANES, R.most()), party = R.party(), i;
  if (!panes.children.length) for (i = 0; i < PANES; i++) (function (k) { var b = K.make('button'); b.type = 'button'; b.setAttribute('role', 'radio'); b.addEventListener('click', function () { R.bring(k + 1 === R.many() && k ? k : k + 1); }); panes.appendChild(b); })(i);
  [].forEach.call(panes.children, function (b, k) { var here = k < n; b.classList.toggle('off', !here); b.hidden = k >= most; b.setAttribute('aria-checked', String(k === n - 1)); b.setAttribute('aria-label', String(k + 1) + (txt(party[k]) ? ', ' + party[k] : '')); b.textContent = here ? txt(party[k]) || (k ? '…' : '') : '+'; });
  K.set('say', T.t(R.said === 'yes' ? (most > 1 ? 'A pane of sun for each of you' : 'You are coming') : R.said === 'no' ? 'The shutters stay closed' : 'Open the shutters to say yes')); $('cord').setAttribute('aria-label', T.t('Open the shutters to say yes'));
  K.set('stay', T.t(R.said ? 'Change your reply' : 'I must stay in the shade')); K.set('rsvpSubmit', T.t(R.said === 'no' ? 'Send my regrets' : 'Send our reply'));
}
var R = K.reply({
  undecided: 'Open the shutters first, or stay in the shade.', change: show,
  done: function (name, yes, r) { r.form.classList.add('sent'); K.all('#panes button', function (b) { b.disabled = true; }); K.set('goneSay', T.t(yes ? 'Your light is on. See you there.' : 'Thank you for telling us. You will be missed.')); $('gone').hidden = false; $('window').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); follow(); }
});
$('cord').addEventListener('click', function () {
  R.answer('yes'); clearTimeout(wait); if (K.RM || !shutters.src) return; var form = R.form, end = function () { form.classList.remove('moving'); };
  shutters.currentTime = 0; var p = shutters.play(); if (p && p.then) p.then(function () { form.classList.add('moving'); wait = setTimeout(end, 1640); }, end);
});
$('stay').addEventListener('click', function () { R.form.classList.remove('moving'); R.answer(R.said ? '' : 'no'); });
K.near(R.form, function () { shutters.src = 'assets/blinds.mp4'; shutters.preload = 'auto'; });
R.draw();

/* ---------- start ---------- */
function measure() { fit(); draw(); follow(); }
K.onScroll(follow); K.onResize(measure); K.after = measure;
K.start(function (d) { render(d); R.draw(); K.opening(open, settle); measure(); K.reveal('.rise'); });
})();
