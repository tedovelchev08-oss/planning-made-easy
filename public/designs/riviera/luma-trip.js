/* ============================================================
   RIVIERA
   ------------------------------------------------------------
   A suitcase opens on a terrace: the poster of the place is pasted inside its lid,
   and the couple's names are on it. Then a first-class ticket, a postcard to turn
   over, a passport stamped at every stop, slides, and a pile of cases: a guest
   packs one for each of them. A departures board says where they are. Plumbing
   (details, calendar, sending) is _shared/kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, $ = K.$, T = K.T, txt = K.txt, body = document.body, still = K.RM || K.EDIT;
/* where the poster's empty band lands in each render (open-<shape>.json) */
var CASE = {
  tall: { ratio: 9 / 16, at: [[.17931, .46115], [.83503, .46249], [.83392, .52391], [.17973, .52236]] },
  wide: { ratio: 16 / 9, at: [[.36632, .44348], [.64755, .44816], [.64695, .53188], [.36607, .52639]] }
}, HIDE = ['olive', 'oxblood', 'tan', 'navy'];

function render(d) {
  var f = K.facts(d), set = K.set, low = function (s) { return T.lang === 'en' ? s : s.charAt(0).toLowerCase() + s.slice(1); }; set('heroPlace', txt(d.heroPlace) || f.venue);
  set('dayVenue', f.venue); set('dayAddr', f.address); $('rowTime').hidden = !f.time; $('rowDress').hidden = !f.dress; $('dayVenue').parentNode.hidden = !f.venue && !K.EDIT; $('dayAddr').parentNode.hidden = !f.address && !K.EDIT;
  set('greeting', txt(d.postcardGreeting) || T.t('Dear you,')); set('note', txt(d.postcardNote) || T.t('We’re getting married{when}{where}. Come and celebrate with us by the sea.', { when: f.date ? T.t(' on {date}', { date: low(f.date) }) : '', where: f.venue ? T.t(', at {place}', { place: f.venue }) : '' }));
  $('couple').src = f.photo || 'assets/view.webp'; $('couple').alt = f.photo ? T.t('The two of you') : ''; var mark = $('mark'), p = txt(d.heroPlace) || f.venue; mark.textContent = ''; if (p) mark.appendChild(K.make('span', '', p)); if (f.iso) mark.appendChild(K.make('b', '', T.date(f.iso, { day: 'numeric', month: 'short' }))); mark.appendChild(K.make('span', '', f.year));
  set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); $('letter').classList.toggle('luma-empty', !txt(d.story1) && !txt(d.story2) && !K.EDIT);
  var list = $('tlItems'); list.textContent = ''; K.off('schedule', !f.schedule.length);
  f.schedule.forEach(function (s, i) {
    var li = K.make('li', 'k' + i % 4), m = K.make('div', 'ink'); if (txt(s.time)) m.appendChild(K.make('b', '', txt(s.time))); m.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) m.appendChild(K.make('small', '', txt(s.venue))); li.appendChild(m);
    if (K.real(s.photo)) { var g = K.make('img'); g.src = s.photo; g.alt = txt(s.title); g.loading = 'lazy'; li.appendChild(g); } list.appendChild(li);
  });
  K.off('gallery', !f.gallery.length); var box = $('slides'); box.textContent = '';
  f.gallery.forEach(function (g, n) { var b = K.make('button', 'slide'), i = K.make('img'); b.type = 'button'; i.src = g.photo; i.alt = txt(g.caption) || T.t('A photograph of the two of you'); i.loading = 'lazy'; b.appendChild(i); b.appendChild(K.make('span', '', txt(g.caption) || String(n + 1))); b.addEventListener('click', function () { K.look(g, b); }); box.appendChild(b); });
  set('contact', txt(d.rsvpEmailText)); $('ask').hidden = !txt(d.rsvpEmailText) && !K.EDIT; set('hashtag', txt(d.hashtag)); $('hashtag').hidden = !txt(d.hashtag) && !K.EDIT; music(d.music || {});
}

/* ---------- music: a small record that turns while it plays ---------- */
function music(m) {
  var a = $('bg-music-audio'), b = $('music-toggle-btn'), src = m.track === 'couple' ? txt(m.coupleUrl) : /^(gnossienne|clairdelune)$/.test(m.track) ? '../_shared/audio/' + m.track + '.mp3' : ''; b.hidden = !m.enabled || !src; if (b.hidden) return a.pause();
  if (a.getAttribute('src') !== src) a.src = src; function shown() { b.classList.toggle('is-playing', !a.paused); b.setAttribute('aria-pressed', String(!a.paused)); } a.onplay = a.onpause = shown; a.onerror = function () { b.hidden = true; }; b.onclick = function () { if (a.paused) { var p = a.play(); if (p && p.catch) p.catch(function () {}); } else a.pause(); };
}

/* ---------- the suitcase ---------- */
var film = $('film'), stop = null;
function fit() {
  var c = K.cover($('hero'), $('plate'), CASE, function (s) { $('still').src = 'assets/open-' + s + '.webp'; }), n = $('names'); if (!c) return; K.lay(n, c.scene.at, c.w, c.h, 1000, 166); if (document.activeElement && n.contains(document.activeElement)) return;
  n.style.fontSize = ''; n.classList.remove('two'); var one = parseFloat(getComputedStyle(n).fontSize), k = 940 / n.scrollWidth; if (k < .56) { n.classList.add('two'); one = parseFloat(getComputedStyle(n).fontSize); k = 940 / n.scrollWidth; } if (k < 1) n.style.fontSize = one * k + 'px';
  var e = innerWidth > innerHeight ? 'wide' : 'tall'; K.cover($('closing'), $('endPlate'), CASE, function () { $('end').src = 'assets/end-' + e + '.webp'; });
}
function settle() { body.classList.remove('opening', 'open'); body.classList.add('settled'); body.style.overflow = ''; $('still').style.visibility = ''; setTimeout(function () { try { film.pause(); } catch (e) {} film.hidden = true; }, 900); }
function open() {
  fit(); body.classList.add('opening'); body.style.overflow = 'hidden'; scrollTo(0, 0); $('still').style.visibility = 'hidden';
  stop = K.film(film, 'assets/open-' + $('hero').getAttribute('data-shape') + '.mp4', 4300, function () { $('still').style.visibility = ''; setTimeout(function () { if (body.classList.contains('opening')) body.classList.add('open'); }, 2500); }, settle);
}
$('introSkip').addEventListener('click', function () { if (stop) stop(); });

/* ---------- the departures board: every letter is a flap ---------- */
var board = $('board'), here = '', turns = 0, menu = K.menu(board, $('departures'), function (name, i) { var a = K.make('a'); a.appendChild(K.make('b', '', String(i + 1))); a.appendChild(K.make('span', '', name)); return a; }, 92), ABC = 'ABCDEFGHIKLMNOPRSTUVZ';
function flaps(word) {
  var s = Array.from(word.toLocaleUpperCase(T.lang)), n = Math.max(11, Math.min(18, Math.max.apply(0, [s.length].concat(K.sections().map(function (x) { return T.t(x[1]).length; }))))), pad = Math.max(0, n - s.length) >> 1, mine = ++turns, step = 0; while (s.length < n) { if (pad-- > 0) s.unshift(''); else s.push(''); }
  while (board.children.length < n) board.appendChild(K.make('i')); while (board.children.length > n) board.lastChild.remove(); board.style.setProperty('--n', n);
  function put(c, v) { if (c.textContent === v) return; c.textContent = v; c.classList.remove('flip'); void c.offsetWidth; c.classList.add('flip'); }
  if (still) return s.forEach(function (v, k) { board.children[k].textContent = v; });
  (function turn() { if (mine !== turns) return; step++; var busy = false; s.forEach(function (v, k) { var end = 3 + k * .55; if (step < end) { busy = true; put(board.children[k], ABC[(k * 7 + step * 5) % ABC.length]); } else put(board.children[k], v); }); if (busy) setTimeout(turn, 62); })();
}
function follow() {
  var vh = innerHeight, now = ''; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .45) now = x[1]; }); if ($('closing').getBoundingClientRect().top < vh * .35) now = '';
  $('top').classList.toggle('up', !!now); if (!now) menu(false); else if (now !== here) { here = now; flaps(T.t(now)); }
}

/* ---------- the postcard ---------- */
function over(yes) { $('card').classList.toggle('over', yes); $('turnover').textContent = T.t(yes ? 'See the picture' : 'Turn it over'); }
$('turnover').addEventListener('click', function () { over(!$('card').classList.contains('over')); }); $('card').addEventListener('click', function () { if (!K.EDIT) $('turnover').click(); });

if (!still && 'IntersectionObserver' in window) new IntersectionObserver(function (es, o) { if (!es[0].isIntersecting) return; o.disconnect(); setTimeout(function () { if (!$('card').classList.contains('over')) over(true); }, 1500); }, { threshold: .85 }).observe($('card'));

/* ---------- the reply: a case for each guest ---------- */
function draw(R) {
  var n = R.said === 'yes' ? R.many() : 1, pile = $('pile'), who = R.party(); $('pack').setAttribute('aria-pressed', String(R.said === 'yes')); $('stay').setAttribute('aria-pressed', String(R.said === 'no'));
  while (pile.children.length < n) (function (i) { var c = K.make('div', 'case'), m = K.make('img'), l = K.make('span', 'label'); m.src = 'assets/case-' + HIDE[i % 4] + '.webp'; m.alt = ''; c.appendChild(m); c.appendChild(l); c.style.setProperty('--x', [0, -9, 8, -4, 10, -7][i % 6] + 'px'); c.style.setProperty('--r', [0, .8, -1, .6, -.7, 1][i % 6] + 'deg'); c.style.zIndex = i; pile.appendChild(c); })(pile.children.length);
  while (pile.children.length > n) pile.lastChild.remove(); [].forEach.call(pile.children, function (c, i) { c.lastChild.textContent = txt(who[i]); c.lastChild.hidden = !txt(who[i]); }); pile.style.setProperty('--n', n);
  $('less').disabled = R.many() < 2; $('more').disabled = R.many() >= Math.min(6, R.most()); K.set('manySay', n === 1 ? T.t('One case, for you') : T.t('{n} cases, one for each of you', { n: n }));
  K.set('say', T.t(R.said === 'no' ? 'We’ll send you a postcard' : R.said === 'yes' ? 'Packed, with your name on it' : 'Pack a case to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send our regrets' : 'Check it in'));
}
var R = K.reply({ undecided: 'Pack a case first, or tell us you can’t come.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); K.set('goneSay', T.t(yes ? 'Checked in, all the way. See you there.' : 'Thank you for telling us. We’ll write from the sea.')); $('gone').hidden = false; $('pile').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); follow(); } });
$('pack').addEventListener('click', function () { R.answer(R.said === 'yes' ? '' : 'yes'); }); $('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); }); $('pile').addEventListener('click', function () { if (R.said !== 'yes' && !R.form.classList.contains('sent')) R.answer('yes'); });
$('less').addEventListener('click', function () { R.bring(R.many() - 1); }); $('more').addEventListener('click', function () { R.bring(R.many() + 1); });

/* ---------- start ---------- */
function measure() { fit(); follow(); }
K.onScroll(follow); K.onResize(measure); K.after = measure; if (still) body.classList.add('still');
K.start(function (d) { render(d); R.draw(); fit(); K.opening(open, settle); follow(); K.reveal('.rise, #tlItems li'); });
})();
