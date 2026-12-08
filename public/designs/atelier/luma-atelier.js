/*
 * Atelier, written for Twofold. Loaded after luma-bridge.js.
 *
 * The couple's details arrive from Twofold (window.lumaBoot). The card lies
 * under tissue: the guest drags it aside (or taps), and the names are written
 * in ink, line by line, before the rest of the card settles.
 */
(function () {
  'use strict';

  /* ---------------- the same few helpers in every design written for Twofold ---------------- */

  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var params = new URLSearchParams(window.location.search);
  var quiet = params.get('preview') === '1' && params.get('quiet') === '1';

  function blank(v) { return !v || !String(v).trim(); }
  function txt(v, d) { v = v == null ? '' : String(v).trim(); return v || d || ''; }
  function byId(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  /* sets the words, and hides the element when there are none (the planner's
     editor shows a hidden line as a dashed "+ Add" slot) */
  function put(id, v) {
    var e = typeof id === 'string' ? byId(id) : id;
    if (!e) return;
    e.textContent = txt(v);
    e.hidden = blank(v);
  }
  function named(key, text) { var s = el('span', null, text); s.setAttribute('data-edit', key); return s; }
  function real(url) { return /^(https:|blob:)/.test(txt(url)); }

  function clock(t) {
    var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(txt(t));
    if (!m) return null;
    var h = +m[1], mi = +(m[2] || 0), ap = (m[3] || '').toLowerCase();
    if (ap === 'p' && h < 12) h += 12;
    if (ap === 'a' && h === 12) h = 0;
    return h < 24 && mi < 60 ? { h: h, mi: mi } : null;
  }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function hhmm(t) { var c = clock(t); return c ? pad(c.h) + ':' + pad(c.mi) : txt(t); }
  function dateParts(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(txt(iso));
    if (!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3];
    return { y: y, m: mo, d: d, weekday: DAYS[new Date(y, mo - 1, d).getDay()], month: MONTHS[mo - 1] };
  }
  /* the town: the last part of the address that isn't a postcode */
  function town(address, venue) {
    var parts = txt(address).split(',').map(function (p) { return p.replace(/\b\d[\d\s-]*\b/g, '').trim(); }).filter(Boolean);
    return parts.length ? parts[parts.length - 1] : txt(venue);
  }
  function hide(id) { var e = typeof id === 'string' ? byId(id) : id; if (e) e.classList.add('luma-empty'); }

  /* the day's details, a line each, only those the couple wrote */
  function facts(box, d) {
    if (!box) return;
    box.textContent = '';
    [['Where', txt(d.venueName), 'venueName'], ['Address', txt(d.venueAddress), 'venueAddress'],
     ['Dress', txt(d.dressCode), 'dressCode'], ['', txt(d.dressCodeNote), 'dressCodeNote'],
     ['Reply by', txt(d.rsvpDeadline), null]].forEach(function (f) {
      if (!f[1]) return;
      var row = el('div', 'fact');
      row.appendChild(el('dt', null, f[0]));
      var dd = el('dd', null, f[1]);
      if (f[2]) dd.setAttribute('data-edit', f[2]);
      row.appendChild(dd);
      box.appendChild(row);
    });
  }

  /* directions and the two calendars, from one date so they never disagree */
  function links(d) {
    var q = [txt(d.venueName), txt(d.venueAddress)].filter(Boolean).join(', ');
    var map = byId('venueLink');
    if (map) { if (q) map.href = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q); else map.hidden = true; }
    var dp = dateParts(d.date);
    var g = byId('gcal-link'), ics = byId('ics-link');
    if (!dp) { if (g) g.hidden = true; if (ics) ics.hidden = true; return; }
    var c = clock(d.time) || { h: 16, mi: 0 };
    var end = new Date(dp.y, dp.m - 1, dp.d, c.h + 8, c.mi);
    var s = '' + dp.y + pad(dp.m) + pad(dp.d) + 'T' + pad(c.h) + pad(c.mi) + '00';
    var e = '' + end.getFullYear() + pad(end.getMonth() + 1) + pad(end.getDate()) + 'T' + pad(end.getHours()) + pad(end.getMinutes()) + '00';
    var title = txt(d.partner1) + ' & ' + txt(d.partner2) + ', wedding';
    if (g) g.href = 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(title) +
      '&dates=' + s + '/' + e + '&location=' + encodeURIComponent(q);
    if (ics) ics.addEventListener('click', function (ev) {
      ev.preventDefault();
      var body = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Twofold//Invitation//EN', 'BEGIN:VEVENT',
        'UID:' + s + '-' + Math.random().toString(36).slice(2) + '@twofold', 'DTSTAMP:' + s, 'DTSTART:' + s, 'DTEND:' + e,
        'SUMMARY:' + title.replace(/[,;]/g, '\\$&'), 'LOCATION:' + q.replace(/[,;]/g, '\\$&'), 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([body], { type: 'text/calendar' }));
      a.download = 'wedding.ics';
      document.body.appendChild(a); a.click(); a.remove();
    });
  }

  function schedule(list, d, make) {
    var items = Array.isArray(d.schedule) ? d.schedule.filter(function (s) { return s && !blank(s.title); }) : [];
    if (list) { list.textContent = ''; items.forEach(function (s, i) { list.appendChild(make(s, i)); }); }
    return items;
  }
  function gallery(grid, d) {
    var items = Array.isArray(d.gallery) ? d.gallery.filter(function (g) { return g && real(g.photo); }) : [];
    if (grid) {
      grid.textContent = '';
      items.forEach(function (g) {
        var fig = el('figure');
        var im = el('img'); im.src = g.photo; im.alt = txt(g.caption, 'A photograph of the two of you'); im.loading = 'lazy';
        fig.appendChild(im);
        if (!blank(g.caption)) fig.appendChild(el('figcaption', null, txt(g.caption)));
        grid.appendChild(fig);
      });
    }
    return items;
  }
  function faq(list, d) {
    var items = Array.isArray(d.faq) ? d.faq.filter(function (f) { return f && !blank(f.question); }) : [];
    if (list) {
      list.textContent = '';
      items.forEach(function (f) {
        var det = el('details');
        det.appendChild(el('summary', null, txt(f.question)));
        det.appendChild(el('p', null, txt(f.answer)));
        list.appendChild(det);
      });
    }
    return items;
  }

  /* sections arrive as they come into view; never a blank page if the observer can't run */
  function reveals() {
    var all = [].slice.call(document.querySelectorAll('[data-reveal]'));
    function settle() { all.forEach(function (e) { e.classList.add('in'); }); }
    if (reduce || quiet || !('IntersectionObserver' in window)) return settle();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.08 });
    all.forEach(function (e) { io.observe(e); });
    setTimeout(function () { if (!document.querySelector('[data-reveal].in')) settle(); }, 4000);
  }

  /* the reply card */
  function rsvp(onSent) {
    var form = byId('rsvp-form'), done = byId('rsvp-confirmed'), err = byId('rsvp-error');
    if (!form) return;
    function declining() {
      var c = form.querySelector('input[name="attending"]:checked');
      form.classList.toggle('declining', !!c && c.value === 'no');
      form.querySelectorAll('.opt').forEach(function (o) { o.classList.toggle('on', o.querySelector('input').checked); });
    }
    form.addEventListener('change', declining);
    declining();
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (err) err.textContent = '';
      var name = form.querySelector('[name="guest_names"]');
      if (blank(name.value)) { if (err) err.textContent = 'Please write your name.'; name.focus(); return; }
      /* LUMA: the reply goes to /api/rsvp (luma-bridge.js answers this POST).
         The answers are read before the fields are disabled. */
      var body = new URLSearchParams(new FormData(form)).toString();
      var button = form.querySelector('button[type="submit"]');
      button.disabled = true;
      form.classList.add('sending');
      fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: body })
        .then(function (res) {
          if (!res || !res.ok) return;
          form.hidden = true;
          if (done) done.hidden = false;
          if (onSent) onSent(form);
        })
        .catch(function () { if (err) err.textContent = 'Something went wrong sending your answer. Please try again.'; })
        .then(function () { button.disabled = false; form.classList.remove('sending'); });
    });
    var again = byId('rsvpAgain');
    if (again) again.addEventListener('click', function () { form.hidden = false; if (done) done.hidden = true; });
  }

  function boot(render) {
    window.lumaBoot.then(function (d) {
      if (!d) return;
      function go() {
        render(d);
        if (typeof window.lumaAfterRender === 'function') window.lumaAfterRender(d);
      }
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go);
      else go();
    });
  }

  /* ---------------- the tissue ---------------- */

  function unwrap(dir) {
    var b = document.body;
    if (!b.classList.contains('wrapped')) return;
    var lift = byId('lift');
    if (lift) lift.disabled = true;
    if (reduce || quiet) {
      document.querySelectorAll('.tissue, .names .ln, .flourish path').forEach(function (e) { e.style.transition = 'none'; });
      b.classList.remove('wrapped');
      b.classList.add('written');
      return;
    }
    b.style.setProperty('--away', dir < 0 ? '-1' : '1');
    var t1 = byId('tissue');
    t1.style.transform = '';
    b.classList.remove('wrapped');
    b.classList.add('unwrapping');
    // the names are written once the tissue has cleared them
    setTimeout(function () { b.classList.add('writing'); }, 650);
    setTimeout(function () { b.classList.remove('unwrapping', 'writing'); b.classList.add('written'); }, 4200);
  }

  function drag() {
    var t1 = byId('tissue'), stage = byId('stage');
    var x0 = null, y0 = 0, dx = 0, moved = false;
    stage.addEventListener('pointerdown', function (e) {
      if (!document.body.classList.contains('wrapped')) return;
      x0 = e.clientX; y0 = e.clientY; dx = 0; moved = false;
      t1.style.transition = 'none';
      stage.setPointerCapture && stage.setPointerCapture(e.pointerId);
    });
    stage.addEventListener('pointermove', function (e) {
      if (x0 === null) return;
      dx = e.clientX - x0;
      if (Math.abs(dx) > 6) moved = true;
      t1.style.transform = 'translate(' + dx + 'px,' + ((e.clientY - y0) * 0.15) + 'px) rotate(' + (dx / 28) + 'deg)';
    });
    function end() {
      if (x0 === null) return;
      x0 = null;
      t1.style.transition = '';
      var w = stage.getBoundingClientRect().width;
      if (!moved || Math.abs(dx) > w * 0.22) unwrap(dx < 0 ? -1 : 1);
      else t1.style.transform = '';
    }
    stage.addEventListener('pointerup', end);
    stage.addEventListener('pointercancel', end);
  }

  function render(d) {
    var one = txt(d.partner1), two = txt(d.partner2);
    var dp = dateParts(d.date);
    var place = town(d.venueAddress, d.venueName);

    document.title = one + ' & ' + two + (dp ? ' · ' + dp.d + ' ' + dp.month + ' ' + dp.y : '');
    put('cardAbove', d.cardAbove);
    var h1 = byId('cardNames');
    h1.textContent = '';
    var a = el('span', 'ln'); a.appendChild(named('partner1', one));
    var amp = el('span', 'ln amp', '&');
    var b = el('span', 'ln'); b.appendChild(named('partner2', two));
    h1.appendChild(a); h1.appendChild(amp); h1.appendChild(b);
    put('cardWhen', dp ? dp.weekday + ', ' + dp.d + ' ' + dp.month + ' ' + dp.y + (clock(d.time) ? ' · ' + hhmm(d.time) : '') : '');
    var where = byId('cardWhere');
    where.textContent = '';
    if (!blank(d.venueName)) where.appendChild(named('venueName', txt(d.venueName)));
    if (place && place !== txt(d.venueName)) { if (where.childNodes.length) where.appendChild(document.createTextNode(' · ')); where.appendChild(el('span', null, place)); }
    put('cardLine', d.cardLine);

    var photo = byId('storyPhoto');
    if (real(d.heroPhoto)) { photo.src = d.heroPhoto; photo.parentNode.hidden = false; }
    put('storyHeadline', d.storyHeadline);
    put('story-text-1', d.story1);
    put('story-text-2', d.story2);
    if (blank(d.storyHeadline) && blank(d.story1) && blank(d.story2) && !real(d.heroPhoto)) hide('story');

    var big = byId('bigDate');
    big.textContent = dp ? dp.d + ' ' + dp.month : '';
    if (dp) big.appendChild(el('span', null, ' ' + dp.y));
    put('weekday', dp ? dp.weekday + (clock(d.time) ? ', ' + hhmm(d.time) : '') : hhmm(d.time));
    facts(byId('facts'), d);
    links(d);

    var items = schedule(byId('order'), d, function (s) {
      var li = el('li');
      li.appendChild(el('time', null, hhmm(s.time)));
      var w = el('div');
      w.appendChild(el('h3', null, txt(s.title)));
      if (!blank(s.venue)) w.appendChild(el('p', null, txt(s.venue)));
      li.appendChild(w);
      return li;
    });
    put('scheduleHeading', d.scheduleHeading || 'The order of the day');
    if (!items.length) hide('schedule');

    put('galleryHeading', d.galleryHeading || 'A few of ours');
    if (!gallery(byId('prints'), d).length) hide('gallery');
    if (!faq(byId('asks'), d).length) hide('faq');

    put('rsvp-deadline-text', blank(d.rsvpDeadline) ? '' : 'Please reply by ' + txt(d.rsvpDeadline));
    put('sentTo', 'Your answer is with ' + one + ' and ' + two + '.');
    put('closingLine', d.closingLine);
    put('footNames', one + ' & ' + two + (dp ? ' · ' + dp.y : ''));
  }

  boot(function (d) {
    render(d);
    rsvp();
    reveals();
    drag();
    byId('lift').addEventListener('click', function () { unwrap(1); });
    // the guest's own name, written on the tissue, from the name the bridge puts in the reply form
    setTimeout(function () {
      var n = byId('rsvpName');
      put('forLine', n && !blank(n.value) ? 'for ' + n.value.trim() : '');
    }, 0);
  });
})();
