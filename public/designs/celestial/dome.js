/* CELESTIAL: the telescope before the stars.
   The dome is dark, its shutters draw apart, and the guest goes out through the slit into
   the opening this design has always had, which waits until then. Never in the planner's
   preview, never for someone who asked for less motion, and never while the page is hidden. */
(function () {
'use strict';
var root = document.documentElement, q = new URLSearchParams(location.search), box = document.getElementById('dome'), plate = document.getElementById('domePlate'), timers = [];
/* where the slit is in each picture */
var SCENES = { tall: [9 / 16, .475, .285], wide: [16 / 9, .476, .235] };
function gone() { timers.forEach(clearTimeout); root.classList.remove('dome-on', 'dome-open', 'dome-through'); if (box) box.remove(); box = null; removeEventListener('resize', fit); }
if (!box || q.get('quiet') === '1' || q.get('edit') === '1' || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return gone();
root.classList.add('dome-on');
var shape = '', left = 3, ready = false, seen = false;
function fit() {
  if (!box) return; var W = innerWidth, H = innerHeight, now = W > H ? 'wide' : 'tall', s = SCENES[now], w = Math.max(W, H * s[0]);
  plate.style.width = w + 'px'; plate.style.height = w / s[0] + 'px'; plate.style.transformOrigin = s[1] * 100 + '% ' + s[2] * 100 + '%';
  if (now !== shape) { shape = now; [['shutL', 'shut-l-'], ['shutR', 'shut-r-'], ['domeRoom', 'dome-']].forEach(function (p) { document.getElementById(p[0]).src = 'assets/' + p[1] + now + '.webp'; }); }
}
function play() {
  if (!ready || !seen || !box) return; ready = false;
  timers.push(setTimeout(function () { root.classList.add('dome-open'); }, 500), setTimeout(function () { root.classList.add('dome-through'); }, 3900), setTimeout(gone, 5900));
}
[].forEach.call(plate.children, function (i) { i.addEventListener('load', function () { if (!--left) { ready = true; play(); } }); i.addEventListener('error', gone); });
fit(); addEventListener('resize', fit); box.addEventListener('click', gone); document.addEventListener('keydown', function (e) { if (box && (e.key === 'Enter' || e.key === 'Escape' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); gone(); } }, true);
function show() { seen = true; play(); timers.push(setTimeout(function () { if (ready || left > 0) gone(); }, 5000)); }      /* pictures that never came don't keep a guest waiting */
if (!root.classList.contains('luma-loading')) show();
else { var o = new MutationObserver(function () { if (root.classList.contains('luma-loading')) return; o.disconnect(); if (document.getElementById('envelope-overlay')) show(); else gone(); }); o.observe(root, { attributes: true, attributeFilter: ['class'] }); }
})();
