/* ============================================================
   ART DECO: the lift doors
   ------------------------------------------------------------
   The opening is a film rendered in Blender: two brass doors slide apart
   and we walk through a stepped hall up to its end wall. The film's last
   picture is the first screen's own ground, so the page takes over without
   a cut, and the couple's names are inlaid there in gold (_shared/carve.js).
   wedding-core.js still owns the overlay; this only gives it a film to wait for.
   ============================================================ */
(function () {
  'use strict';
  var root = document.documentElement, q = new URLSearchParams(location.search);
  var quiet = q.get('quiet') === '1', reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var overlay = document.getElementById('envelope-overlay'), box = document.getElementById('envelope-box-el');
  var film = document.getElementById('decoFilm'), open = window.openEnvelope, going = false, names = [];
  var shape = innerWidth > innerHeight ? 'wide' : 'tall';
  root.setAttribute('data-hall', shape);

  if (film && !quiet) {
    film.poster = 'assets/shut-' + shape + '.webp';
    if (!reduce) film.src = 'assets/doors-' + shape + '.mp4';
  }

  function straightIn() { overlay.setAttribute('data-reveal-ms', '60'); open(); later(500); }
  function later(ms) { setTimeout(inlay, ms); }

  window.openEnvelope = function () {
    if (going || box.classList.contains('envelope-open')) return;
    going = true;
    if (reduce || !film || !film.src) { straightIn(); return; }
    var settled = false;
    function on() { if (settled) return; settled = true; open(); later(3350); }
    function off() { if (settled) return; settled = true; straightIn(); }
    try { film.currentTime = 0; } catch (e) {}
    var p = film.play();
    if (p && p.then) p.then(on, off); else on();
    setTimeout(off, 2500);                        // a film that never starts: straight in
  };

  /* ---------- the names, inlaid in gold ---------- */
  /* as large as the wall allows: the longer name sets the size */
  function fit() {
    var h = document.querySelector('.dc-names'); if (!h) return;
    h.style.fontSize = '';
    var size = parseFloat(getComputedStyle(h).fontSize), room = h.clientWidth, most = 0, r = document.createRange();
    [].forEach.call(h.children, function (el) { r.selectNodeContents(el); most = Math.max(most, r.getBoundingClientRect().width); });
    if (most > room) h.style.fontSize = Math.max(20, size * room / most * 0.985) + 'px';
  }
  function inlay(whole) {
    if (!window.Carve || q.get('edit') === '1') { fit(); root.classList.add('named'); return; }
    (document.fonts && document.fonts.ready || Promise.resolve()).then(function () {
      names.forEach(function (l) { l.remove(); }); fit();
      names = [].slice.call(document.querySelectorAll('.dc-names > span')).map(function (el) { return window.Carve(el); }).filter(Boolean);
      root.classList.add('named');
      names.forEach(function (l, i) {
        if (whole === true || reduce) { l.whole(); l.gild(0); return; }
        setTimeout(function () { if (l.live) l.cut(900).then(function () { if (l.live) l.gild(900); }); }, i * 380);
      });
    });
  }
  function ready() { if (!root.classList.contains('luma-loading')) { if (quiet) setTimeout(function () { inlay(true); }, 200); return true; } return false; }
  if (!ready()) { var see = new MutationObserver(function () { if (ready()) see.disconnect(); }); see.observe(root, { attributes: true, attributeFilter: ['class'] }); }

  var width = innerWidth, wait;
  addEventListener('resize', function () {
    if (innerWidth === width) return; width = innerWidth;
    root.setAttribute('data-hall', innerWidth > innerHeight ? 'wide' : 'tall');
    clearTimeout(wait); wait = setTimeout(function () { if (root.classList.contains('named')) inlay(true); }, 250);
  });

  /* ---------- the lintel: the dial's hand follows the page ---------- */
  var lift = document.querySelector('.dc-lift'), board = document.getElementById('dc-board'), floor = document.querySelector('.dc-floor');
  var links = board ? [].slice.call(board.querySelectorAll('a')) : [];
  function shown() {
    return links.filter(function (a) { var s = document.querySelector(a.getAttribute('href')), on = !!s && s.offsetHeight > 0; a.hidden = !on; a.style.display = on ? '' : 'none'; return on; });
  }
  function turn(i, n) { return n < 2 ? 0 : -68 + 136 * i / (n - 1); }
  var asked = false;
  function follow() {
    asked = false;
    root.classList.toggle('past-hall', scrollY > innerHeight * 0.72);
    var on = shown(), at = 0;
    on.forEach(function (a, i) { a.setAttribute('data-floor', i + 1); if (document.querySelector(a.getAttribute('href')).getBoundingClientRect().top < innerHeight * 0.45) at = i; });
    root.classList.toggle('on-reply', !!on[at] && on[at].getAttribute('href') === '#rsvp');
    links.forEach(function (a) { a.classList.toggle('here', a === on[at]); });
    if (lift) lift.style.setProperty('--turn', turn(at, on.length) + 'deg');
    if (floor && on[at] && floor.textContent !== on[at].textContent) floor.textContent = on[at].textContent;
  }
  addEventListener('scroll', function () { if (!asked) { asked = true; requestAnimationFrame(follow); } }, { passive: true }); follow();
  function drop(open) { if (!board) return; board.hidden = !open; lift.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  if (lift) {
    lift.addEventListener('click', function () { follow(); drop(board.hidden); });
    board.addEventListener('click', function (e) { if (e.target.closest('a')) drop(false); });
    document.addEventListener('click', function (e) { if (!e.target.closest('.dc-lintel')) drop(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !board.hidden) { drop(false); lift.focus(); } });
  }

  /* ---------- how many: a floor dial in front of the list, which stays the real field ---------- */
  var list = document.getElementById('rsvp-guest-count');
  if (list) {
    var dial = document.createElement('div'), hand = document.createElement('i'), was = '';
    dial.className = 'dc-dial'; dial.setAttribute('aria-hidden', 'true'); hand.className = 'dc-hand'; list.parentNode.insertBefore(dial, list);
    var point = function () {
      [].forEach.call(dial.querySelectorAll('button'), function (b, i) { b.classList.toggle('on', i === list.selectedIndex); });
      hand.style.setProperty('--turn', turn(list.selectedIndex, list.options.length) + 'deg');
    };
    var number = function () {
      var now = [].map.call(list.options, function (o) { return o.value; }).join(); if (now === was) return; was = now;
      dial.textContent = '';
      [].forEach.call(list.options, function (o, i) {
        var b = document.createElement('button'), a = turn(i, list.options.length) * Math.PI / 180;
        b.type = 'button'; b.tabIndex = -1; b.textContent = o.textContent;
        b.style.left = 50 + 33.5 * Math.sin(a) + '%'; b.style.top = 96.9 - 33.5 * 1.875 * Math.cos(a) + '%';
        b.addEventListener('click', function () { list.selectedIndex = i; list.dispatchEvent(new Event('change', { bubbles: true })); });
        dial.appendChild(b);
      });
      dial.appendChild(hand); point();
    };
    list.addEventListener('change', point); new MutationObserver(number).observe(list, { childList: true, subtree: true }); number();
    var set = document.querySelector('#rsvp'); if (set && 'IntersectionObserver' in window) new IntersectionObserver(function () { number(); point(); }).observe(set);   // the core may choose a number without telling anyone
  }
})();
