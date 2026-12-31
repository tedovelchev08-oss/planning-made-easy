/* ============================================================
   GATE: what Starlight, Sunrise and Paradise have in common
   ------------------------------------------------------------
   The flight up the steps to a golden gate (a film over the still it ends on), the names in the
   sky above it, the couple's words put in place, and a few small things for pictures that move
   with the page. How each page looks and how it is answered is its own. Load it after kit.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit; if (!K) return; var $ = K.$, txt = K.txt, T = K.T, body = document.body, G = window.Gate = {}, Q = '?v=1';
/* where the arch of the gate ends in the picture: the names stand above it */
var SCENES = { tall: { ratio: 9 / 16, crown: .252 }, wide: { ratio: 16 / 9, crown: .196 } }, shape = 'tall';

G.fit = function () {
  var c = K.cover($('hero'), $('plate'), SCENES, function (s) { shape = s; $('still').src = 'assets/end-' + s + '.webp' + Q; $('film').poster = 'assets/start-' + s + '.webp' + Q; var n = $('near'); if (n) K.near(n, function () { n.src = 'assets/near-' + s + '.webp' + Q; }); });
  if (c) $('hero').style.setProperty('--crown', c.h * c.scene.crown + 'px');
  K.all('.names', function (n) { n.style.fontSize = ''; var full = parseFloat(getComputedStyle(n).fontSize), room = innerWidth - 40, w = 0; [].forEach.call(n.children, function (e) { w = Math.max(w, e.offsetWidth); }); if (getComputedStyle(n).flexDirection === 'row') w = n.scrollWidth; if (w > room) n.style.fontSize = full * room / w + 'px'; });
  /* on a short phone the names give way, so the line above them stays on the screen */
  var box = $('words'), names = $('names'), size = parseFloat(getComputedStyle(names).fontSize), css = getComputedStyle(box), room = box.clientHeight - parseFloat(css.paddingTop) - parseFloat(css.paddingBottom), k = 1;
  function tall() { return [].reduce.call(box.children, function (h, e) { var m = getComputedStyle(e); return h + e.offsetHeight + parseFloat(m.marginTop) + parseFloat(m.marginBottom); }, 0); }
  while (room > 0 && k > .55 && tall() > room) { k -= .05; names.style.fontSize = size * k + 'px'; }
};

/* the couple's words, and the parts they left out */
G.words = function (d, last) {
  var f = K.facts(d), story = txt(d.story1 || d.story); K.set('cardAbove', txt(d.cardAbove) || T.t('Together with their families')); K.set('storyHeadline', txt(d.storyHeadline)); K.set('storyP1', story); K.set('storyP2', txt(d.story2)); K.set('closingLine', txt(d.closingLine) || T.t(last)); K.set('dayVenue', f.venue); K.set('dayAddr', f.address);
  ['storyHeadline', 'storyP1', 'storyP2', 'dayVenue', 'dayAddr', 'rowTime', 'rowDress'].forEach(function (i) { $(i).hidden = !$(i).textContent && !K.EDIT; });
  body.classList.toggle('no-date', !f.iso); K.off('story', !K.EDIT && !txt(d.storyHeadline) && !story && !txt(d.story2)); K.off('schedule', !f.schedule.length); K.off('gallery', !f.gallery.length);
  var c = txt(d.rsvpEmailText); K.set('contact', c); $('ask').hidden = !c && !K.EDIT; K.set('hashtag', txt(d.hashtag)); $('hashtag').hidden = !txt(d.hashtag) && !K.EDIT; return f;
};
/* an hour as words: time, what, where */
G.hour = function (s) { var w = K.make('div', 'said'); if (txt(s.time)) w.appendChild(K.make('b', '', txt(s.time))); w.appendChild(K.make('strong', '', txt(s.title))); if (txt(s.venue)) w.appendChild(K.make('small', '', txt(s.venue))); return w; };
G.photo = function (g, cls) { var b = K.make('button', cls), i = K.make('img', 'pic'); b.type = 'button'; i.src = g.photo; i.alt = txt(g.caption) || T.t('Photograph'); i.loading = 'lazy'; b.appendChild(i); b.addEventListener('click', function () { K.look(g, b); }); return b; };
G.first = function (name) { return txt(name).split(/\s+/)[0] || ''; };
/* one cell of a sheet of pictures */
G.cell = function (e, cols, rows, k) { k = Math.max(0, Math.min(cols * rows - 1, Math.round(k))); if (e._k === k) return; e._k = k; e.style.backgroundPosition = (cols > 1 ? k % cols / (cols - 1) * 100 : 0) + '% ' + (rows > 1 ? Math.floor(k / cols) / (rows - 1) * 100 : 0) + '%'; };
G.mix = function (a, b, k) { return a.map(function (v, i) { return Array.isArray(v) ? G.mix(v, b[i], k) : v + (b[i] - v) * k; }); };
/* what the page's light is where the guest stands: stops = [[element, value], …], value a list of numbers */
G.along = function (stops) {
  var mid = innerHeight * .5, at = stops.filter(function (s) { return s[0] && s[0].offsetHeight; }).map(function (s) { var r = s[0].getBoundingClientRect(); return [r.top + Math.min(r.height / 2, innerHeight * .5), s[1]]; }).sort(function (a, b) { return a[0] - b[0]; }), i = 0;
  if (!at.length) return stops[0][1]; while (i < at.length - 1 && at[i + 1][0] < mid) i++; var A = at[i], B = at[Math.min(i + 1, at.length - 1)]; return A === B ? A[1] : G.mix(A[1], B[1], K.clamp((mid - A[0]) / (B[0] - A[0]), 0, 1));
};
/* does anything to read or to tap reach into this box of the screen? Line by line, so a short line in a wide paragraph doesn't count. */
G.busy = function (x0, y0, x1, y1) {
  function hits(r) { return r.width > 0 && r.height > 0 && r.right > x0 && r.left < x1 && r.bottom > y0 && r.top < y1; }
  return [].some.call(document.querySelectorAll('#main h2,#main h3,#main p,#main b,#main strong,#main small,#main label,#main li,#main li *,#luma-registry *,#tf-know *,#main a,#main button,#main input,#main textarea'), function (e) {
    if (!hits(e.getBoundingClientRect())) return false; if (/^(BUTTON|INPUT|TEXTAREA)$/.test(e.tagName)) return true;
    return [].some.call(e.childNodes, function (n) { if (n.nodeType !== 3 || !n.data.trim()) return false; var r = document.createRange(); r.selectNodeContents(n); return [].some.call(r.getClientRects(), hits); });
  });
};
/* the thing in the corner: which part the guest is in, and how far along the page (0 to 1) */
G.corner = function (item, moved) {
  var here = null, quiet, back, top = $('top'), guide = $('guide'), menu = K.menu(guide, $('index'), item, 96);
  /* it never covers words: it lifts out of their way at once, and comes down again when its place has been clear for a moment */
  function room() {
    var t = top.getBoundingClientRect(), say = $('guideSay').getBoundingClientRect(), it = guide.querySelector(':scope > :not(#guideSay)').getBoundingClientRect(), held = !$('index').hidden || guide.matches(':focus-visible');
    function under(r, pad) { return r.width && G.busy(r.left - 6, r.top - t.top - 12, r.right + 6, r.bottom - t.top + pad); }
    var away = !held && under(it, 26); top.classList.toggle('mute', !!under(say, 8)); clearTimeout(back); back = 0;
    if (away) top.classList.add('aside'); else if (held) top.classList.remove('aside'); else if (top.classList.contains('aside')) back = setTimeout(function () { top.classList.remove('aside'); }, 260);
  }
  guide.addEventListener('focus', room); guide.addEventListener('blur', room);
  return function () {
    var H = innerHeight, now = '', end = $('closing').getBoundingClientRect().top; K.sections().forEach(function (s) { if (s[0].getBoundingClientRect().top < H * .5) now = s[1]; }); if (end < H * .35) now = ''; if (now !== here) { here = now; $('top').classList.toggle('shown', !!now); if (now) { K.set('guideSay', T.t(now)); $('top').classList.add('says'); clearTimeout(quiet); quiet = setTimeout(function () { $('top').classList.remove('says'); }, 1900); } else menu(false); }
    if (now) room();
    if (moved) moved(K.clamp(scrollY / Math.max(1, document.documentElement.scrollHeight - H), 0, 1));
  };
};
G.lit = function (sel, at) { if (K.RM || K.EDIT || !('IntersectionObserver' in window)) return K.all(sel, function (e) { e.classList.add('on'); }); var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); e.target.classList.add('on'); } }); }, { rootMargin: '0px 0px -' + (at || 38) + '% 0px' }); K.all(sel, function (e) { io.observe(e); }); };

/* ---------- up the steps ---------- */
G.settle = function () { body.classList.remove('opening'); body.classList.add('settled', 'named'); };
G.open = function () {
  body.classList.add('opening'); G.fit(); var film = $('film'), t; function done() { clearInterval(t); G.settle(); setTimeout(function () { film.pause(); }, 900); }
  var stop = K.film(film, 'assets/gate-' + shape + '.mp4' + Q, 4600, function () { t = K.at(film, 2700, function () { body.classList.add('named'); }); }, done); $('introSkip').onclick = function () { stop(false); };
};
G.start = function (go, after) { K.after = function () { G.fit(); if (after) after(); }; K.onResize(K.after); K.start(function (d) { go(d); G.fit(); K.opening(G.open, G.settle); K.reveal('.rise'); }); };
})();
