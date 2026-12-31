/* ============================================================
   STARLIGHT on Twofold (window.lumaBoot)
   Steps go up through the night to a gate, it opens and the light runs down them. The same gate
   opens again on the day, each hour is a step whose lantern catches as you reach it, and a guest
   answers by lighting a star. Plumbing: _shared/kit.js, the gate: _shared/gate.js.
   ============================================================ */
(function () {
'use strict';
var K = window.Kit, G = window.Gate; if (!window.lumaBoot || !K || !G) return;
var $ = K.$, T = K.T;
function pic(name, cls) { var i = K.make('img', cls); i.src = 'assets/' + name + '.webp?v=1'; i.alt = ''; i.loading = 'lazy'; return i; }

function render(d) {
  var f = G.words(d, 'The gate is open. Come in.'), list = $('tlItems'), box = $('arches'); $('doors').hidden = !f.iso; list.textContent = box.textContent = '';
  f.schedule.forEach(function (s) { var li = K.make('li'); li.appendChild(pic('step-dark')); li.appendChild(pic('step-lit', 'lit')); if (K.real(s.photo)) li.appendChild(G.photo({ photo: s.photo, caption: s.title }, 'stood')); li.appendChild(G.hour(s)); list.appendChild(li); });
  if (!$('mist')) { var m = K.make('div'); m.id = 'mist'; m.setAttribute('aria-hidden', 'true'); m.appendChild(pic('cloud-d', 'cl')); $('schedule').appendChild(m); }
  f.gallery.forEach(function (g) { box.appendChild(G.photo(g, 'arch')); }); G.lit('#tlItems li', 34);
}

/* a long line goes smaller until it stays on its step */
function fitSteps() { K.all('#tlItems .said', function (s) { for (var k = 1; k > .58; k -= .06) { s.style.setProperty('--k', k.toFixed(2)); if (s.scrollHeight <= s.clientHeight + 1 && s.scrollWidth <= s.clientWidth + 1) break; } }); }

/* ---------- the sky: a rendered field of stars, some of which twinkle, and now and then one falls ---------- */
var sky = $('sky'), c = sky.getContext && sky.getContext('2d'), field = new Image(), W = 0, H = 0, D = 1, tw = [], fall = null, next = 4000;
function size() { W = innerWidth; H = sky.clientHeight || innerHeight; D = Math.min(1.6, window.devicePixelRatio || 1); sky.width = Math.round(W * D); sky.height = Math.round(H * D); tw = []; for (var i = 0; i < 46; i++) tw.push([Math.random(), Math.random(), .5 + Math.random() * 1.6, Math.random() * 6.3, .0006 + Math.random() * .0016, Math.random() < .2]); paint(0); }
function paint(t) {
  if (!c) return; c.setTransform(D, 0, 0, D, 0, 0); c.fillStyle = '#0c1536'; c.fillRect(0, 0, W, H);
  if (field.complete && field.naturalWidth) { var s = Math.max(W / field.naturalWidth, H * 1.25 / field.naturalHeight), w = field.naturalWidth * s, h = field.naturalHeight * s, y = -(h - H) * K.clamp(scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight), 0, 1); c.drawImage(field, (W - w) / 2, y, w, h); }
  tw.forEach(function (p) { var a = .5 + .5 * Math.sin(t * p[4] + p[3]), x = p[0] * W, y = ((p[1] * H - scrollY * .06) % H + H) % H, r = p[2] * (.7 + .5 * a); c.globalAlpha = .25 + .75 * a; c.fillStyle = p[5] ? '#ffe3b4' : '#e4ebff'; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); if (p[5]) { c.globalAlpha *= .5; c.fillRect(x - r * 5, y - .4, r * 10, .8); c.fillRect(x - .4, y - r * 5, .8, r * 10); } });
  if (fall) { var k = (t - fall[2]) / 900, x = fall[0] - k * W * .5, y = fall[1] + k * H * .22; if (k > 1) fall = null; else { var g = c.createLinearGradient(x, y, x + W * .24, y - H * .105); g.addColorStop(0, '#fff'); g.addColorStop(1, 'rgba(180,200,255,0)'); c.globalAlpha = Math.sin(k * 3.14); c.strokeStyle = g; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x + W * .24, y - H * .105); c.stroke(); } } else if (t > next) { fall = [W * (.5 + Math.random() * .6), H * Math.random() * .4, t]; next = t + 6000 + Math.random() * 7000; }
  c.globalAlpha = 1;
}
field.onload = function () { paint(0); }; field.src = 'assets/stars.webp?v=1';
function frame(t) { if (!document.hidden && scrollY > innerHeight * .4) paint(t); requestAnimationFrame(frame); }

/* ---------- as they come down the page ---------- */
var corner = G.corner(function (name) { return K.make('a', '', name); }, function (p) { $('flame').style.opacity = K.EDIT ? 1 : Math.min(1, .15 + p * 1.15); });
function look() { var r = $('doors').getBoundingClientRect(), o = K.RM || K.EDIT ? 1 : K.clamp((innerHeight * .74 - r.top) / (innerHeight * .60), 0, 1); $('doors').style.setProperty('--o', (o * o * (3 - 2 * o)).toFixed(3)); corner(); }

/* ---------- the reply: a star for each guest ---------- */
var AT = { 1: [[50, 46]], 2: [[30, 40], [70, 54]], 3: [[24, 30], [55, 62], [80, 26]], 4: [[20, 26], [47, 48], [79, 30], [66, 78]], 5: [[18, 24], [42, 44], [74, 20], [82, 60], [34, 80]], 6: [[17, 20], [43, 38], [77, 16], [84, 52], [55, 74], [18, 72]] }, NS = 'http://www.w3.org/2000/svg';
var box = $('stars'), lines = document.createElementNS(NS, 'svg'), open = []; lines.setAttribute('aria-hidden', 'true'); box.appendChild(lines);
for (var n = 0; n < 6; n++) (function (i) { var b = K.make('button', 'star'); b.type = 'button'; b.appendChild(K.make('i')); b.appendChild(K.make('span')); b.addEventListener('click', function () { var at = open.indexOf(i); if (at >= 0) open.splice(at, 1); else open.push(i); if (!open.length) return R.answer(''); R.said = 'yes'; R.bring(open.length); R.answer('yes'); }); box.appendChild(b); })(n);
function draw(R) {
  var most = Math.min(6, R.most()), yes = R.said === 'yes', party = R.party(), at = AT[most], i;
  if (!yes) open = []; else { while (open.length > R.many()) open.pop(); for (i = 0; open.length < Math.min(R.many(), most) && i < most; i++) if (open.indexOf(i) < 0) open.push(i); }
  box.setAttribute('data-n', most); [].forEach.call(box.querySelectorAll('.star'), function (b, k) { var n = open.indexOf(k), on = n >= 0; b.hidden = k >= most; if (k < most) { b.style.left = at[k][0] + '%'; b.style.top = at[k][1] + '%'; } b.classList.toggle('open', on); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', T.t('Star {n}', { n: k + 1 })); b.disabled = R.form.classList.contains('sent'); b.lastChild.textContent = on ? G.first(party[n]) : ''; });
  for (i = 0; i < open.length - 1; i++) { var a = at[open[i]], z = at[open[i + 1]], l = lines.childNodes[i] || lines.appendChild(document.createElementNS(NS, 'line')); l.setAttribute('pathLength', 1); [['x1', a[0]], ['y1', a[1]], ['x2', z[0]], ['y2', z[1]]].forEach(function (p) { l.setAttribute(p[0], p[1] + '%'); }); } while (lines.childNodes.length > Math.max(0, open.length - 1)) lines.lastChild.remove();
  $('stay').setAttribute('aria-pressed', String(R.said === 'no')); K.set('stay', T.t(R.said === 'no' ? 'Change your reply' : 'I can’t be there')); K.set('say', T.t(R.said === 'no' ? 'We’ll leave a light on for you' : most > 1 ? 'Light a star for each of you who is coming' : 'Light the star to say yes')); K.set('sendSay', T.t('Send it up'));
}
var R = K.reply({ undecided: 'Light a star first, or tell us you can’t be there.', change: draw, done: function (name, yes, r) { $('rsvpSubmit').classList.add('up'); setTimeout(function () { r.form.classList.add('sent'); draw(r); K.set('goneSay', T.t(yes ? 'Your light is with us. See you at the gate.' : 'Your light is with us. Thank you for telling us.')); $('gone').hidden = false; $('gone').scrollIntoView({ block: 'center', behavior: K.RM ? 'auto' : 'smooth' }); }, K.RM ? 0 : 1900); } });
$('stay').addEventListener('click', function () { R.answer(R.said === 'no' ? '' : 'no'); });

G.start(function (d) { render(d); R.draw(); if (!K.RM && c) requestAnimationFrame(frame); }, function () { size(); fitSteps(); look(); }); K.onScroll(function () { look(); if (K.RM) paint(0); });
})();
