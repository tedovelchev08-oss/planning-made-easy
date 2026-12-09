/*
 * Golden Hour, written for Twofold. Loaded after luma-bridge.js.
 *
 * The couple's details arrive from Twofold (window.lumaBoot). The sky behind
 * the page is one evening, and the guest's scroll moves it on: afternoon,
 * the sun on the sea line, dusk, then night with stars by the reply.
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

  /* ---------------- the evening ---------------- */

  // the sky at four moments of the evening: top of the sky, the middle, the
  // horizon, the sea near and far, and the light the sun throws
  var KEYS = [
    { at: 0.00, top: [44, 58, 92], mid: [176, 128, 128], low: [238, 178, 112], seaA: [92, 96, 112], seaB: [40, 50, 72], sun: [255, 232, 176], glow: 0.55 },
    { at: 0.30, top: [38, 48, 84], mid: [150, 104, 124], low: [236, 150, 92], seaA: [84, 74, 88], seaB: [32, 40, 60], sun: [255, 206, 140], glow: 0.7 },
    { at: 0.62, top: [22, 30, 54], mid: [62, 58, 92], low: [140, 92, 96], seaA: [36, 38, 56], seaB: [18, 24, 38], sun: [240, 150, 110], glow: 0.35 },
    { at: 1.00, top: [9, 13, 28], mid: [18, 26, 48], low: [38, 44, 70], seaA: [14, 18, 30], seaB: [8, 11, 20], sun: [220, 120, 100], glow: 0 },
  ];
  function mix(a, b, t) { return a.map(function (v, i) { return Math.round(v + (b[i] - v) * t); }); }
  function rgb(c) { return 'rgb(' + c.join(',') + ')'; }
  function at(p) {
    for (var i = 1; i < KEYS.length; i++) {
      if (p <= KEYS[i].at) {
        var a = KEYS[i - 1], b = KEYS[i], t = (p - a.at) / (b.at - a.at);
        t = t * t * (3 - 2 * t);
        var out = {};
        ['top', 'mid', 'low', 'seaA', 'seaB', 'sun'].forEach(function (k) { out[k] = mix(a[k], b[k], t); });
        out.glow = a.glow + (b.glow - a.glow) * t;
        return out;
      }
    }
    return KEYS[KEYS.length - 1];
  }

  function paint(p) {
    var s = at(p), r = document.documentElement.style;
    r.setProperty('--top', rgb(s.top));
    r.setProperty('--mid', rgb(s.mid));
    r.setProperty('--low', rgb(s.low));
    r.setProperty('--seaA', rgb(s.seaA));
    r.setProperty('--seaB', rgb(s.seaB));
    r.setProperty('--sun', rgb(s.sun));
    r.setProperty('--glow', s.glow.toFixed(3));
    // the sun touches the sea line at a third of the way, and is gone by half
    r.setProperty('--sunY', (Math.min(p, 0.55) / 0.55 * 22).toFixed(2) + 'vh');
    r.setProperty('--stars', Math.max(0, Math.min(1, (p - 0.45) / 0.4)).toFixed(3));
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = rgb(s.top);
  }

  function evening() {
    if (reduce) { paint(0.3); return; }
    var queued = false;
    function frame() {
      queued = false;
      var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      paint(Math.max(0, Math.min(1, window.scrollY / max)));
    }
    function ask() { if (!queued) { queued = true; requestAnimationFrame(frame); } }
    window.addEventListener('scroll', ask, { passive: true });
    window.addEventListener('resize', ask);
    frame();
    // the page grows as photos load
    setTimeout(frame, 800);
  }

  function render(d) {
    var one = txt(d.partner1), two = txt(d.partner2);
    var dp = dateParts(d.date);
    var place = town(d.venueAddress, d.venueName);

    document.title = one + ' & ' + two + (dp ? ' · ' + dp.d + ' ' + dp.month + ' ' + dp.y : '');
    var ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'];
    put('heroDate', dp ? dp.d + ' · ' + ROMAN[dp.m - 1] + ' · ' + dp.y : '');
    put('heroLine', d.heroLine);
    var h1 = byId('heroNames');
    h1.textContent = '';
    h1.appendChild(named('partner1', one));
    h1.appendChild(el('span', 'amp', '&'));
    h1.appendChild(named('partner2', two));
    // the sunset is the couple's to give (they know their evening); without it the line stays away
    byId('sunsetPlace').textContent = place || 'the venue';
    byId('sunsetTime').textContent = txt(d.sunsetTime);
    byId('sunsetLine').hidden = blank(d.sunsetTime);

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
    put('scheduleHeading', d.scheduleHeading || 'As the light goes');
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
    evening();
  });
})();
