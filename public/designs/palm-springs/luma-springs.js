/*
 * Palm Springs on Luma. Loaded after luma-bridge.js.
 *
 * The couple's details arrive from Luma (window.lumaBoot). This cuts their
 * names into the pool's edge, writes the invitation, the letterhead, the
 * itinerary and the reservation card, then starts page.js, which sets their
 * initials in the pool floor and moves the water and the light.
 */
(function () {
  'use strict';

  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var ONES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];

  /* In another language (luma-bridge.js): month and weekday names from the
     browser, times and years as numbers. The spelled-out English ("the
     twelfth of June", "four o'clock") has no faithful equivalent word for
     word, so other languages get the formatted date instead. */
  var T = window.twofoldText || { lang: 'en', t: function (s, v) { return s.replace(/\{(\w+)\}/g, function (m, k) { return v && v[k] != null ? v[k] : m; }); }, date: function (iso, o) { var p = String(iso || '').split('-'); return p.length === 3 ? new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString('en-US', o || { month: 'long', day: 'numeric', year: 'numeric' }) : (iso || ''); } };
  var LOCAL = false;
  function localise() { // at draw time: the language arrives with the couple's data
    LOCAL = T.lang !== 'en';
    if (!LOCAL || localise.done) return;
    localise.done = true;
    MONTHS = MONTHS.map(function (_, i) { return T.date('2027-' + (i < 9 ? '0' : '') + (i + 1) + '-15', { month: 'long' }); });
    DAYS = DAYS.map(function (_, i) { return T.date('2027-06-' + (13 + i), { weekday: 'long' }); }); // 13 June 2027 is a Sunday
  }

  function blank(v) { return !v || !String(v).trim(); }
  function txt(v, d) { v = v == null ? '' : String(v).trim(); return v || d || ''; }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function byId(id) { return document.getElementById(id); }
  function setText(id, v) { var e = byId(id); if (e) e.textContent = v; }

  function clock(t) {
    var m = /^(\d{1,2})[:.h]?(\d{2})?\s*([ap])?/i.exec(txt(t));
    if (!m) return null;
    var h = +m[1], mi = +(m[2] || 0), ap = (m[3] || '').toLowerCase();
    if (ap === 'p' && h < 12) h += 12;
    if (ap === 'a' && h === 12) h = 0;
    return { h: h, mi: mi };
  }
  /* 16:00 -> "four o'clock", 19:30 -> "half past seven" */
  function timeWords(t) {
    var c = clock(t);
    if (!c) return txt(t);
    if (LOCAL) return hhmm(t);
    var h12 = function (x) { x = x % 12; return ONES[x === 0 ? 12 : x]; };
    if (c.mi === 0) return h12(c.h) + ' o’clock';
    if (c.mi === 15) return 'quarter past ' + h12(c.h);
    if (c.mi === 30) return 'half past ' + h12(c.h);
    if (c.mi === 45) return 'quarter to ' + h12(c.h + 1);
    return txt(t);
  }
  function hhmm(t) {
    var c = clock(t);
    return c ? (c.h < 10 ? '0' : '') + c.h + ':' + (c.mi < 10 ? '0' : '') + c.mi : txt(t);
  }
  function dateParts(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(txt(iso));
    if (!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3];
    return { y: y, m: mo, d: d, weekday: DAYS[new Date(y, mo - 1, d).getDay()], month: MONTHS[mo - 1] };
  }
  function real(url) { return /^(https:|blob:)/.test(txt(url)); }
  function town(address, venue) {
    var parts = txt(address).split(',').map(function (p) { return p.replace(/\b\d[\d\s-]*\b/g, '').trim(); }).filter(Boolean);
    return parts.length ? parts[parts.length - 1] : txt(venue);
  }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  var ORD = ['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth',
    'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth',
    'twentieth', 'twenty-first', 'twenty-second', 'twenty-third', 'twenty-fourth', 'twenty-fifth', 'twenty-sixth',
    'twenty-seventh', 'twenty-eighth', 'twenty-ninth', 'thirtieth', 'thirty-first'];
  var TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
  var TEENS = ['ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
  /* 2027 -> "two thousand and twenty-seven" */
  function yearWords(y) {
    if (LOCAL) return String(y);
    var r = y % 100, t = Math.floor((y % 1000) / 100), out = '';
    var words = r === 0 ? '' : r < 10 ? ONES[r] : r < 20 ? TEENS[r - 10] : TENS[Math.floor(r / 10)] + (r % 10 ? '-' + ONES[r % 10] : '');
    if (y >= 2000 && y < 3000) out = 'two thousand' + (t ? ' ' + ONES[t] + ' hundred' : '') + (words ? ' and ' + words : '');
    return out || String(y);
  }
  function initial(s) { s = txt(s); return s ? s.charAt(0).toLocaleUpperCase() : ''; }

  function render(d) {
    localise();
    var one = txt(d.partner1), two = txt(d.partner2);
    var dp = dateParts(d.date);
    var sched = Array.isArray(d.schedule) ? d.schedule.filter(function (s) { return s && !blank(s.title); }) : [];
    var venue = txt(d.venueName), address = txt(d.venueAddress);
    var place = town(address, venue);
    var mono = initial(one) + '\u2009&\u2009' + initial(two);

    document.title = one + ' & ' + two + (dp ? ' · ' + T.date(txt(d.date), { day: 'numeric', month: 'long', year: 'numeric' }) : '');
    document.querySelectorAll('[data-mono]').forEach(function (e) { e.textContent = mono; });

    // cut into the travertine at the pool's edge
    setText('poolNames', one + ' & ' + two);
    setText('poolDate', dp ? T.date(txt(d.date), { day: 'numeric', month: 'long', year: 'numeric' }) + (place ? '  \u00b7  ' + place : '') : place);

    // the invitation
    setText('inviteAbove', txt(d.inviteAbove, 'Together with their families'));
    var names = byId('inviteNames');
    if (names) {
      names.textContent = '';
      var first = el('span', '', one), second = el('span', '', two);
      first.setAttribute('data-edit', 'partner1');
      second.setAttribute('data-edit', 'partner2');
      names.appendChild(first);
      names.appendChild(el('span', 'amp', ' & '));
      names.appendChild(second);
    }
    setText('inviteLine', txt(d.inviteLine, 'request the pleasure of your company, poolside'));
    setText('inviteDate', !dp ? '' : LOCAL ? cap(T.date(txt(d.date), { weekday: 'long', day: 'numeric', month: 'long' })) : dp.weekday + ', the ' + ORD[dp.d] + ' of ' + dp.month);
    setText('inviteTime', [dp ? yearWords(dp.y) : '', clock(d.time) ? T.t('at {time}', { time: timeWords(d.time) }) : ''].filter(Boolean).join(', '));
    setText('invitePlace', [venue, place !== venue ? place : ''].filter(Boolean).join('  \u00b7  '));

    // the letterhead
    setText('dayVenue', venue);
    setText('dayDate', dp ? cap(T.date(txt(d.date), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })) : '');
    setText('dayTime', clock(d.time) ? (LOCAL ? T.t('at {time}', { time: timeWords(d.time) }) : cap(timeWords(d.time))) : txt(d.time));
    setText('dayAddr', address);
    setText('dayDress', [txt(d.dressCode), txt(d.dressCodeNote)].filter(Boolean).join('. '));
    var vl = byId('venueLink');
    if (vl) {
      var q = [venue, address].filter(Boolean).join(', ');
      if (q) vl.href = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
      else vl.hidden = true;
    }

    // how it started
    var story = byId('story');
    var img = document.querySelector('#story img.couple');
    if (real(d.heroPhoto) && img) { img.src = d.heroPhoto; img.hidden = false; }
    else if (story) story.classList.add('nophoto');
    setText('storyHeadline', txt(d.storyHeadline));
    setText('storyP1', txt(d.story1));
    setText('storyP2', txt(d.story2));
    if (story && blank(d.story1) && blank(d.story2) && blank(d.storyHeadline) && !real(d.heroPhoto)) story.classList.add('luma-empty');

    // the itinerary
    setText('scheduleHeading', txt(d.scheduleHeading, 'Itinerary'));
    setText('sheetDay', !dp ? '' : T.date(txt(d.date), { weekday: 'long', day: 'numeric', month: 'long' }));
    var list = byId('tlItems');
    if (list) {
      list.textContent = '';
      sched.forEach(function (s) {
        var li = el('li');
        li.appendChild(el('span', 'at', hhmm(s.time)));
        var what = el('span', 'what');
        what.appendChild(el('span', 'title', txt(s.title)));
        if (!blank(s.venue)) what.appendChild(el('span', 'where', txt(s.venue)));
        li.appendChild(what);
        list.appendChild(li);
      });
    }
    if (!sched.length) { var ss = byId('schedule'); if (ss) ss.classList.add('luma-empty'); }

    // photographs, framed on the wall
    setText('galleryHeading', txt(d.galleryHeading, 'A few of ours'));
    var prints = document.querySelector('#gallery .prints');
    var gallery = Array.isArray(d.gallery) ? d.gallery.filter(function (g) { return g && real(g.photo); }) : [];
    if (prints) {
      prints.textContent = '';
      gallery.forEach(function (g) {
        var fig = el('figure', 'rv');
        var im = el('img'); im.src = g.photo; im.alt = txt(g.caption, 'A photograph of the two of you'); im.loading = 'lazy';
        fig.appendChild(im);
        if (!blank(g.caption)) fig.appendChild(el('figcaption', null, txt(g.caption)));
        prints.appendChild(fig);
      });
    }
    if (!gallery.length) { var gs = byId('gallery'); if (gs) gs.classList.add('luma-empty'); }

    // questions
    var asks = byId('faq-drawer-list');
    var faq = Array.isArray(d.faq) ? d.faq.filter(function (f) { return f && !blank(f.question); }) : [];
    if (asks) {
      asks.textContent = '';
      faq.forEach(function (f) {
        var det = el('details');
        det.appendChild(el('summary', null, txt(f.question)));
        det.appendChild(el('p', null, txt(f.answer)));
        asks.appendChild(det);
      });
    }
    if (!faq.length) { var fs = byId('faq'); if (fs) fs.classList.add('luma-empty'); }

    // the reservation card and the close
    setText('replyBy', blank(d.rsvpDeadline) ? '' : T.t('Kindly reply by') + ' ' + T.date(txt(d.rsvpDeadline)));
    setText('stampDate', dp ? (T.numeric ? T.numeric(txt(d.date), ' \u00b7 ') : pad(dp.d) + ' \u00b7 ' + pad(dp.m) + ' \u00b7 ' + dp.y) : '');
    setText('sentTo', T.t('To {names}', { names: one + ' & ' + two }));
    setText('closingNames', one + ' & ' + two);
    setText('closingLine', txt(d.closingLine, 'Until then'));
    setText('footNames', T.t('{a} and {b}', { a: one, b: two }) + (dp ? ', ' + dp.y : ''));

    // page.js sets the medallion and builds the calendar links from these
    var start = clock(d.time) || { h: 16, mi: 0 };
    window.__lumaSprings = {
      a: initial(one), b: initial(two),
      when: dp ? { y: dp.y, m: dp.m, d: dp.d, startH: start.h, startM: start.mi, hours: 9 } : null,
      title: one + ' & ' + two + ', wedding',
      where: [venue, address].filter(Boolean).join(', ')
    };
  }

  function start(src) {
    return new Promise(function (resolve) {
      var s = document.createElement('script');
      s.src = src; s.onload = resolve; s.onerror = resolve;
      document.body.appendChild(s);
    });
  }

  window.lumaBoot.then(function (d) {
    if (!d) return;
    function go() {
      render(d);
      if (typeof window.lumaAfterRender === 'function') window.lumaAfterRender(d);
      start('page.js?v=2');
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go);
    else go();
  });
})();
