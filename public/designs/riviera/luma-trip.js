/* ============================================================
   RIVIERA
   ------------------------------------------------------------
   A hand-made case opens on the stern of a boat under way; the poster of the place is
   pasted in its lid, with the couple's names on it. Then the sea itself: a lifebelt
   with the day in it, a postcard on the boards, a launch that follows the guest from
   one landing stage to the next, portholes, and the case again: a guest ties a label
   to its handle for each of them. Plumbing is _shared/kit.js, water _shared/shallows.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, $ = K.$, T = K.T, txt = K.txt, body = document.body, still = K.RM || K.EDIT;
/* where the poster's empty band lands in each render (open-<shape>.json) */
var CASE = {
  tall: { ratio: 9 / 16, at: /*tall*/[[0.20184,0.56316],[0.723,0.55896],[0.72333,0.60727],[0.20325,0.612]]/**/ },
  wide: { ratio: 16 / 9, at: /*wide*/[[0.36869,0.5767],[0.61818,0.57326],[0.61824,0.6467],[0.3691,0.6506]]/**/ }
}, LEATHER = ['tan', 'red', 'navy', 'green', 'red', 'tan'];

function render(d) {
  var f = K.facts(d), set = K.set, low = function (s) { return T.lang === 'en' ? s : s.charAt(0).toLowerCase() + s.slice(1); }; set('heroPlace', txt(d.heroPlace) || f.venue);
  set('dayVenue', f.venue); set('dayAddr', f.address); $('rowTime').hidden = !f.time; $('rowDress').hidden = !f.dress; $('belt').hidden = !f.iso;
  set('greeting', txt(d.postcardGreeting) || T.t('Dear you,')); set('note', txt(d.postcardNote) || T.t('We’re getting married{when}{where}. Come and celebrate with us by the sea.', { when: f.date ? T.t(' on {date}', { date: low(f.date) }) : '', where: f.venue ? T.t(', at {place}', { place: f.venue }) : '' }));
  $('couple').src = f.photo || 'assets/view.webp'; $('couple').alt = f.photo ? T.t('The two of you') : ''; var mark = $('mark'), p = txt(d.heroPlace) || f.venue; mark.textContent = ''; if (p) mark.appendChild(K.make('span', '', p)); if (f.iso) mark.appendChild(K.make('b', '', T.date(f.iso, { day: 'numeric', month: 'short' }))); mark.appendChild(K.make('span', '', f.year));
  set('storyP1', txt(d.story1)); set('storyP2', txt(d.story2)); $('letter').classList.toggle('luma-empty', !txt(d.story1) && !txt(d.story2) && !K.EDIT);
  var list = $('tlItems'); list.textContent = ''; K.off('schedule', !f.schedule.length);
  f.schedule.forEach(function (s, i) {
    var li = K.make('li', i % 2 ? 'right' : 'left'), im = K.make('img', 'stage'), m = K.make('div', 'paint'); im.src = 'assets/jetty-' + 'abc'[i % 3] + '.webp'; im.alt = ''; im.loading = 'lazy'; li.appendChild(im);
    if (txt(s.time)) m.appendChild(K.make('b', '', txt(s.time))); m.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) m.appendChild(K.make('small', '', txt(s.venue))); li.appendChild(m);
    if (K.real(s.photo)) { var g = K.make('img', 'snap'); g.src = s.photo; g.alt = txt(s.title); g.loading = 'lazy'; li.appendChild(g); } list.appendChild(li);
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
  stop = K.film(film, 'assets/open-' + $('hero').getAttribute('data-shape') + '.mp4', 4000, function () { $('still').style.visibility = ''; setTimeout(function () { if (body.classList.contains('opening')) body.classList.add('open'); }, 2500); }, settle);
}
$('introSkip').addEventListener('click', function () { if (stop) stop(); });

/* ---------- the label that hangs from the top ---------- */
var here = '', menu = K.menu($('label'), $('manifest'), function (name, i) { var a = K.make('a'); a.appendChild(K.make('b', '', String(i + 1))); a.appendChild(K.make('span', '', name)); return a; }, 92);
function follow() {
  var vh = innerHeight, now = ''; K.sections().forEach(function (x) { if (x[0].getBoundingClientRect().top < vh * .45) now = x[1]; }); if ($('closing').getBoundingClientRect().top < vh * .35) now = '';
  $('top').classList.toggle('up', !!now); if (!now) menu(false); else if (now !== here) { here = now; var w = $('labelWord'); K.set('labelWord', T.t(now)); w.style.fontSize = ''; var s = 17; while (s > 12 && (w.scrollWidth > w.clientWidth || w.scrollHeight > w.clientHeight + 2)) w.style.fontSize = --s + 'px'; $('label').classList.remove('swing'); void w.offsetWidth; $('label').classList.add('swing'); }
  sea(); sail();
}

/* ---------- the sea ---------- */
var W = null; if (window.Shallows) W = Shallows($('water'), { sand: 'assets/sand.webp', tile: 760, deep: [.03, .50, .60], reach: 900 }); body.classList.toggle('wet', !!W);
function sea() { if (!W) return; var on = [].some.call(document.querySelectorAll('.sea'), function (s) { var r = s.getBoundingClientRect(); return r.height && r.top < innerHeight && r.bottom > 0; }); W.edges(-420, innerHeight + 420, scrollY); if (K.RM) { W.run(false); if (on) W.draw(); } else W.run(on && !document.hidden); $('water').style.visibility = on ? '' : 'hidden'; }
document.addEventListener('visibilitychange', sea);
document.addEventListener('pointerdown', function (e) { if (W && e.target.closest && e.target.closest('.sea')) W.touch(e.clientX, e.clientY); });
$('belt').addEventListener('click', function () { var b = $('belt'); b.classList.remove('dunk'); void b.offsetWidth; b.classList.add('dunk'); });

/* ---------- the launch follows the guest from stage to stage ---------- */
var way = $('wakeA'), wash = $('wakeB'), long = 0, best = 0, speed = 0, stops = [];
function lay() {
  var box = $('course'), w = box.clientWidth, h = box.clientHeight, li = $('tlItems').children; long = 0; if (!w || !h || !li.length) return; $('chart').setAttribute('viewBox', '0 0 ' + w + ' ' + h); $('chart').style.height = h + 'px';
  var P = [[w * .5, 96]], lane = Math.min(w / 2 - 40, 380); [].forEach.call(li, function (e, i) { var x = w / 2 + (i % 2 ? -lane : lane); var y = $('tlItems').offsetTop + e.offsetTop; P.push([x, y + 10], [x, y + e.offsetHeight + 14]); });      /* down past the stage, and across only where the water is open */ P.push([w * .5, h + 40]); stops = P;
  var d = 'M' + P[0]; for (var i = 1; i < P.length; i++) { var a = P[i - 1], b = P[i], m = (b[1] - a[1]) * .52; d += 'C' + a[0] + ' ' + (a[1] + m) + ' ' + b[0] + ' ' + (b[1] - m) + ' ' + b[0] + ' ' + b[1]; } way.setAttribute('d', d); wash.setAttribute('d', d); if (!way.getTotalLength) return; long = way.getTotalLength(); [way, wash].forEach(function (p) { p.style.strokeDasharray = long + ' ' + long; });
}
function sail() {
  if (!long) return; var r = $('course').getBoundingClientRect(), y = K.clamp(innerHeight * .52 - r.top, 96, r.height), lo = 0, hi = long, k, p, q; if (r.top > innerHeight * 1.2 || r.bottom < -200) return;
  for (k = 0; k < 14; k++) { p = way.getPointAtLength((lo + hi) / 2); if (p.y < y) lo = (lo + hi) / 2; else hi = (lo + hi) / 2; } p = way.getPointAtLength(lo); q = way.getPointAtLength(Math.min(long, lo + 24)); var o = way.getPointAtLength(Math.max(0, lo - 24)), a = Math.atan2(q.x - o.x, -(q.y - o.y)) * 180 / Math.PI;
  $('boat').style.transform = 'translate(' + p.x.toFixed(1) + 'px,' + p.y.toFixed(1) + 'px) rotate(' + a.toFixed(1) + 'deg)'; var tail = Math.min(lo, 620); [way, wash].forEach(function (e) { e.style.strokeDasharray = tail + ' ' + long; e.style.strokeDashoffset = -(lo - tail); });
  if (W && !K.RM && Math.abs(lo - best) > 150) { best = lo; W.touch(r.left + p.x, r.top + p.y); }
  [].forEach.call($('tlItems').children, function (e) { e.classList.toggle('here', Math.abs($('tlItems').offsetTop + e.offsetTop + e.offsetHeight / 2 - y) < e.offsetHeight * .9); });
}
/* two notes of a brass horn, made here */
$('boat').addEventListener('click', function () { var A = window.AudioContext || window.webkitAudioContext; if (!A) return; try { var a = new A(), t = a.currentTime, g = a.createGain(), f = a.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 900; g.gain.setValueAtTime(.0001, t); [0, .42].forEach(function (s, i) { g.gain.linearRampToValueAtTime(.09, t + s + .05); g.gain.setValueAtTime(.09, t + s + (i ? .6 : .24)); g.gain.linearRampToValueAtTime(.0001, t + s + (i ? .85 : .34)); }); [233, 294].forEach(function (h) { var o = a.createOscillator(); o.type = 'sawtooth'; o.frequency.value = h; o.connect(f); o.start(t); o.stop(t + 1.4); }); f.connect(g); g.connect(a.destination); setTimeout(function () { a.close(); }, 1700); } catch (e) {} });

/* ---------- the postcard ---------- */
function over(yes) { $('card').classList.toggle('over', yes); $('turnover').textContent = T.t(yes ? 'See the picture' : 'Turn it over'); }
$('turnover').addEventListener('click', function () { over(!$('card').classList.contains('over')); }); $('card').addEventListener('click', function () { if (!K.EDIT) $('turnover').click(); });

if (!still && 'IntersectionObserver' in window) new IntersectionObserver(function (es, o) { if (!es[0].isIntersecting) return; o.disconnect(); setTimeout(function () { if (!$('card').classList.contains('over')) over(true); }, 1500); }, { threshold: .85 }).observe($('card'));

/* ---------- the reply: a label tied on for each guest ---------- */
var tags = $('tags'), tied = [], FAN = [-9, 10, -23, 24, 1, -36];
LEATHER.forEach(function (c, i) {
  var b = K.make('button', 'tag'); b.type = 'button'; b.classList.add(c); b.appendChild(K.make('span'));
  b.addEventListener('click', function () { var at = tied.indexOf(i); if (at >= 0) tied.splice(at, 1); else tied.push(i); if (!tied.length) return R.answer(''); R.said = 'yes'; R.bring(tied.length); R.answer('yes'); }); tags.appendChild(b);
});
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), i, free = 0;
  if (!yes) tied = []; else { while (tied.length > R.many()) tied.pop(); for (i = 0; tied.length < Math.min(R.many(), most) && i < most; i++) if (tied.indexOf(i) < 0) tied.push(i); }
  $('stand').style.setProperty('--n', most); [].forEach.call(tags.children, function (b, k) {
    var n = tied.indexOf(k), t = n >= 0, w = b.firstChild; b.hidden = k >= most; b.classList.toggle('tied', t); b.setAttribute('aria-pressed', String(t)); b.setAttribute('aria-label', T.t('Label {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent');
    b.style.setProperty('--i', k - (most - 1) / 2); b.style.setProperty('--fan', FAN[Math.max(0, n)] + 'deg'); b.style.setProperty('--lie', [-5, 4, -3, 6, -6, 3][k] + 'deg'); b.style.zIndex = t ? 10 - n : 1; w.textContent = t ? txt(party[n]).split(/\s+/)[0] : ''; K.shrink(w, w.clientWidth, 12);
  });
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'Can’t come? We’ll send you a postcard.'));
  K.set('say', T.t(R.said === 'no' ? 'We’ll write from the sea' : most > 1 ? 'Tie on a label for each of you who is coming' : 'Tie on your label to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send our regrets' : 'Bon voyage'));
}
var R = K.reply({ undecided: 'Tie on a label first, or tell us you can’t come.', change: draw, done: function (name, yes, r) { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'Your place aboard is kept. See you there.' : 'Thank you for telling us. We’ll write from the sea.')); $('gone').hidden = false; $('stand').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); follow(); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

/* ---------- start ---------- */
function measure() { fit(); lay(); follow(); }
K.onScroll(follow); K.onResize(measure); K.after = measure; if (still) body.classList.add('still');
K.start(function (d) { render(d); R.draw(); measure(); K.opening(open, settle); K.reveal('.rise'); });
})();
