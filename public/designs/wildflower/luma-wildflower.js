/* ============================================================
   WILDFLOWER on Twofold (window.lumaBoot)
   Up out of the grass into a meadow at noon (a film), and from there down through the couple's day:
   every hour has a field, a colour and a sky of its own, poppies in the afternoon to daisies under
   the stars, and its flowers grow up as the guest arrives. The reply: a flower picked for each of
   them, into a jam jar. Plumbing: _shared/kit.js; words and corner: _shared/gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T, body = document.body, root = document.documentElement, Q = '?v=1', shape = 'tall', stops = [];

/* ---------- the fields ---------- */
var KINDS = ['mixed', 'poppy', 'gold', 'cosmos', 'corn', 'daisy', 'sky'], GROWS = { mixed: ['cosmos-1', 'corn-2', 'poppy-3', 'daisy-1', 'gold-2'] }, land = {}, stage = $('fields'), before = null;
/* where a field's own flowers stand: how far across (%), how tall (% of the screen), how low */
var STAND = [[-13, 50, 9], [13, 40, 12], [58, 44, 13], [80, 54, 8], [36, 32, 15]];
KINDS.forEach(function (k) {
  var f = K.make('div', 'land ' + k), p = K.make('i', 'pic'); f.appendChild(p);
  if (k !== 'sky') STAND.forEach(function (s, n) { var i = K.make('i', 'fl'), name = GROWS[k] ? GROWS[k][n] : k + '-' + (n % 3 + 1); i.style.cssText = '--x:' + s[0] + '%;--h:' + s[1] + 'vh;--low:-' + s[2] + 'vh;--late:' + n * .09 + ';animation-delay:-' + n * 1.7 + 's;animation-duration:' + (5.4 + n * .7) + 's'; i.setAttribute('data-src', 'assets/' + name + '.webp' + Q); f.appendChild(i); });
  if (k === 'daisy') for (var n = 0; n < 22; n++) { var g = K.make('b'); g.style.cssText = 'left:' + (n * 37 % 100) + '%;top:' + (38 + n * 23 % 55) + '%;animation-delay:-' + (n * 1.3 % 9) + 's,-' + (n * .7 % 4) + 's'; f.appendChild(g); }
  stage.insertBefore(f, $('film')); land[k] = { box: f, pic: p, got: '' };
});
function want(k) { var l = land[k], u = 'url(assets/' + k + '-' + shape + '.webp' + Q + ')'; if (l.got === shape) return; l.got = shape; l.pic.style.backgroundImage = u; [].forEach.call(l.box.querySelectorAll('.fl'), function (i) { i.style.backgroundImage = 'url(' + i.getAttribute('data-src') + ')'; }); }
/* an hour's words come once its field is there, and are gone before the next one's come: two times never show at once */
function words() { if (K.EDIT) return; var H = innerHeight; K.all('#tlItems li', function (li) { var r = li.getBoundingClientRect(), v; if (r.bottom < -50 || r.top > H + 50) return; v = Math.min(smooth((H * .42 - r.top) / (H * .22)), smooth((r.bottom - H * .70) / (H * .28))); li.firstChild.style.opacity = v.toFixed(3); }); }
function smooth(v) { v = K.clamp(v, 0, 1); return v * v * (3 - 2 * v); }
function look() {
  corner(); words(); var mid = innerHeight * .55, at = stops.filter(function (s) { return s[0].offsetHeight; }).map(function (s) { return [s[0].getBoundingClientRect().top, s[1]]; }), i = 0; if (!at.length) return; while (i < at.length - 1 && at[i + 1][0] < mid) i++;
  /* a field gives way to the next while the next part comes up from the bottom of the screen to its middle */
  var A = at[i][1], nx = at[i + 1], B = nx ? nx[1] : A, f = nx ? K.clamp((innerHeight * 1.05 - nx[0]) / (innerHeight * .5), 0, 1) : 0, soon = at[i + 2]; if (B === A) f = 0; [A, B, soon ? soon[1] : A].forEach(want);
  KINDS.forEach(function (k) { var l = land[k], on = k === A ? 1 : k === B ? smooth(f * 1.15) : 0, up = k === A ? (B === A ? 1 : 1 - smooth(f * 1.6)) : k === B ? smooth(f * 1.5 - .45) : 0; l.box.style.opacity = on; l.box.style.visibility = on ? 'visible' : 'hidden'; l.box.style.zIndex = k === B && B !== A ? 2 : 1; l.box.style.setProperty('--up', up.toFixed(3)); });
  var now = f > .5 ? B : A; if (now !== before) { before = now; root.setAttribute('data-field', now); }
}
G.fit = function () {
  var W = innerWidth, s = W > innerHeight ? 'wide' : 'tall'; if (s !== shape || !root.getAttribute('data-shape')) { shape = s; root.setAttribute('data-shape', s); $('film').poster = 'assets/start-' + s + '.webp' + Q; want('mixed'); }
  K.all('.names', function (n) { n.style.fontSize = ''; var full = parseFloat(getComputedStyle(n).fontSize), w = 0; [].forEach.call(n.children, function (e) { w = Math.max(w, e.offsetWidth); }); if (getComputedStyle(n).flexDirection === 'row') w = n.scrollWidth; if (w > W - 36) n.style.fontSize = full * (W - 36) / w + 'px'; });
};
G.settle = function () { body.classList.remove('opening'); body.classList.add('settled', 'named'); wings(); };
G.open = function () {
  body.classList.add('opening'); G.fit(); var film = $('film'), t; function done() { clearInterval(t); G.settle(); setTimeout(function () { film.pause(); }, 900); }
  var stop = K.film(film, 'assets/open-' + shape + '.mp4' + Q, 4620, function () { t = K.at(film, 3100, function () { body.classList.add('named'); }); }, done); $('introSkip').onclick = function () { stop(false); };
};
/* common blues, over the fields that lie in daylight */
function blue(css) { var b = K.make('i', 'blue'), w = K.make('i', 'way'); w.style.cssText = css; b.appendChild(K.make('b')); b.appendChild(K.make('b')); w.appendChild(b); return w; }
function wings() { var a = $('air'); if (K.RM || K.EDIT || a.firstChild) return; [[12, 58, 19, .8], [78, 46, 23, .62], [44, 70, 27, 1], [90, 78, 21, .75], [26, 30, 31, .5]].forEach(function (w, n) { a.appendChild(blue('left:' + w[0] + '%;top:' + w[1] + '%;--s:' + w[3] + ';animation-duration:' + w[2] + 's;animation-delay:-' + n * 5 + 's')); }); }

function render(d) {
  var f = G.words(d, 'See you among the flowers.'), list = $('tlItems'), box = $('frames'), n = f.schedule.length; list.textContent = box.textContent = ''; stops = [[$('hero'), 'mixed'], [$('the-day'), 'mixed'], [$('story'), 'poppy']];
  f.schedule.forEach(function (s, i) { var k = KINDS[n < 2 ? 3 : 1 + Math.round(4 * i / (n - 1))], li = K.make('li', 'hour k-' + k), w = G.hour(s); if (K.real(s.photo)) w.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'stood')); li.appendChild(w); list.appendChild(li); stops.push([li, k]); });
  f.gallery.forEach(function (g) { box.appendChild(G.photo(g, 'kept')); }); stops.push([$('gallery'), 'cosmos'], [$('rsvp'), 'sky']);
  [['tf-know', 'gold'], ['luma-registry', 'gold'], ['closing', 'mixed']].forEach(function (x) { if ($(x[0])) stops.push([$(x[0]), x[1]]); }); K.set('hoursHead', T.t(n === 5 ? 'One day, five fields' : 'Field by field'));
}
var blown = 0, corner = G.corner(function (name) { return K.make('a', '', name); }, function (p) { var k = Math.round(p * 8); G.cell($('clock'), 9, 1, k); if (k > blown && !K.RM) { var b = $('clock').parentNode; b.classList.remove('puff'); void b.offsetWidth; b.classList.add('puff'); } blown = k; });

/* ---------- the reply: a flower for each guest, into the jar ---------- */
var ROW = [['poppy-3', 7, 1], ['corn-1', 19, .92], ['cosmos-2', 31, 1.1], ['gold-1', 69, 1.02], ['daisy-1', 81, 1.02], ['cosmos-1', 93, 1.08]], FAN = [-4, 13, -19, 24, -31, 34], patch = $('patch'), picked = [], ledge = patch.querySelector('.glass');
ROW.forEach(function (r, i) { var b = K.make('button', 'stem'), s = K.make('i'); b.type = 'button'; b.style.cssText = '--x:' + r[1] + '%;--k:' + r[2]; s.style.backgroundImage = 'url(assets/' + r[0] + '.webp' + Q + ')'; s.style.animationDelay = '-' + i * 1.3 + 's'; b.appendChild(s); b.appendChild(K.make('span', 'away')); b.addEventListener('click', function () { var at = picked.indexOf(i); if (at >= 0) picked.splice(at, 1); else picked.push(i); if (!picked.length) return R.answer(''); R.said = 'yes'; R.bring(picked.length); R.answer('yes'); }); patch.insertBefore(b, ledge); });
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), order = [2, 3, 0, 5, 1, 4], i, tag = $('tag'); if (!yes) picked = []; else { while (picked.length > R.many()) picked.pop(); for (i = 0; picked.length < Math.min(R.many(), most) && i < 6; i++) if (order.indexOf(order[i]) < most && picked.indexOf(order[i]) < 0) picked.push(order[i]); }
  K.all('#patch .stem', function (b) { var k = [].indexOf.call(patch.querySelectorAll('.stem'), b), n = picked.indexOf(k), on = n >= 0; b.hidden = order.indexOf(k) >= most; b.classList.toggle('open', on); b.lastChild.textContent = on ? G.first(party[n]) : ''; b.style.setProperty('--r', (on ? FAN[n] : 0) + 'deg'); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', T.t('Flower {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent'); });
  tag.textContent = ''; if (yes) for (i = 0; i < picked.length; i++) { var name = G.first(party[i]); if (name) tag.appendChild(K.make('li', '', name)); } tag.hidden = !tag.firstChild; patch.classList.toggle('some', yes);
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'We will miss you in the meadow' : most > 1 ? 'Pick a flower for each of you who is coming' : 'Pick a flower to say yes')); K.set('sendSay', T.t(R.said === 'no' ? 'Send it' : 'Send the bunch'));
}
var R = K.reply({ undecided: 'Pick a flower first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) {
  if (yes && !K.RM) [[38, 14, .9], [60, 20, .75], [50, 4, 1.05], [30, 34, .65]].forEach(function (w, n) { patch.appendChild(blue('left:' + w[0] + '%;top:' + w[1] + '%;--s:' + w[2] + ';animation-delay:' + n * .35 + 's')).classList.add('come'); });
  r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'It’s on its way to us. See you there.' : 'It’s on its way to us. Thank you for telling us.')); $('gone').hidden = false; $('patch').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' });
} });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); }, look); K.onScroll(look);
})();
