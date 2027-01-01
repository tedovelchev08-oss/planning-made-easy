/*
 * luma-bridge.js: connects one of the owner's own invitation designs to Luma
 * (Block 18). Load it BEFORE wedding-core.js.
 *
 *   - window.lumaBoot: a promise of the couple's invitationData, from
 *     /api/invitation (?slug= or ?token=). wedding-core.js awaits it instead
 *     of reading a Netlify short link or a URL hash. While it loads, the page
 *     stays hidden (html.luma-loading), so the design's sample couple never
 *     shows.
 *   - window.lumaAfterRender: after every render, hides what the couple
 *     hasn't filled in (story, dress code, schedule, hashtag, RSVP deadline)
 *     and the RSVP section when they don't collect answers.
 *   - RSVPs: the core POSTs the form to "/" (Netlify Forms). That one request
 *     is answered here instead: an invisible Turnstile check, then
 *     POST /api/rsvp, the same endpoint Luma's own invitation page uses.
 *   - ?preview=1: the couple's preview from the planner, read from
 *     localStorage "luma.designPreview"; nothing is sent from it.
 *   - Language (designs with <meta name="twofold-text"> only): the
 *     invitation's `locale` picks a dictionary in
 *     _shared/i18n/<lang>.js (English line -> that language), loaded before
 *     the design draws. Every text node and label that is exactly one of
 *     those lines is swapped, now and whenever the design writes it later;
 *     the couple's own words never are. Designs build dates and sentences
 *     with window.twofoldText (t, date) instead of 'en-US'.
 */
(function () {
  'use strict';

  var params = new URLSearchParams(window.location.search);
  var token = params.get('token');
  var slug = params.get('slug');
  var preview = params.get('preview') === '1';
  /* ?quiet=1: the preview inside the planner. It reloads after every edit,
     so the design's opening (envelope, curtain, intro) is skipped there;
     "See it as a guest" opens the full page without it. */
  /* ?try=1: a design being looked at in the planner's showroom. It has a
     copy of its own, so the chosen design's preview is left alone. */
  var PREVIEW = params.get('try') === '1' ? 'luma.designTry' : 'luma.designPreview';
  var quiet = preview && params.get('quiet') === '1';
  /* ?edit=1 (with quiet): the planner's stage. The couple's words become
     editable on the design itself and every change is sent to the planner,
     which saves it. See makeEditable below. */
  var editing = quiet && params.get('edit') === '1';
  var lastEdit = 0;
  var SOURCES = ['link', 'whatsapp', 'instagram', 'messenger', 'email'];
  var source = SOURCES.indexOf(params.get('src')) >= 0 ? params.get('src') : 'link';

  var state = { slug: null, guest: null, siteKey: null };

  /* ------------------------------ language ------------------------------ */

  var BRIDGE_SRC = (document.currentScript && document.currentScript.src) || window.location.href;
  var LANGS = ['fr', 'de', 'es', 'it'];
  var dict = null; // English line -> the invitation's language
  function langOf(tag) {
    var l = String(tag || '').toLowerCase().split(/[-_]/)[0];
    return LANGS.indexOf(l) >= 0 ? l : 'en';
  }
  function norm(v) { return String(v).replace(/\s+/g, ' ').trim(); }
  function t(line, vars) {
    var out = (dict && dict[line]) || line;
    if (vars) out = out.replace(/\{(\w+)\}/g, function (m, k) { return vars[k] != null ? String(vars[k]) : m; });
    return out;
  }
  function loadDict(lang) {
    if (lang === 'en') return Promise.resolve(null);
    return new Promise(function (resolve) {
      var el = document.createElement('script');
      el.src = new URL('i18n/' + lang + '.js?v=23', BRIDGE_SRC).href;
      el.onload = function () { resolve(window.TWOFOLD_DESIGN_TEXT || null); };
      el.onerror = function () { resolve(null); }; // English, rather than no invitation
      document.head.appendChild(el);
    });
  }
  /* a yyyy-mm-dd date in the invitation's language; anything else as written */
  function formatDate(iso, opts) {
    var p = String(iso || '').split('-');
    if (p.length !== 3 || !/^\d{4}$/.test(p[0])) return iso || '';
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    var o = opts || { month: 'long', day: 'numeric', year: 'numeric' };
    try { return d.toLocaleDateString(tx.locale, o); } catch (e) { return d.toLocaleDateString('en-US', o); }
  }
  /* a yyyy-mm-dd date as two-digit numerals in the invitation's own order:
     ['06','12','2027'] for en-US, ['12','06','2027'] for en-GB and the rest.
     Designs that print a dotted date use this, so 12 · 06 never reads as
     the sixth of December to an American guest. */
  function numericParts(iso, shortYear) {
    var p = String(iso || '').split('-');
    if (p.length !== 3 || !/^\d{4}$/.test(p[0])) return [];
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    var o = { day: '2-digit', month: '2-digit', year: shortYear ? '2-digit' : 'numeric' };
    var f;
    try { f = new Intl.DateTimeFormat(tx.locale, o); } catch (e) { f = new Intl.DateTimeFormat('en-US', o); }
    return f.formatToParts(d).filter(function (x) { return x.type === 'day' || x.type === 'month' || x.type === 'year'; })
      .map(function (x) { return x.value; });
  }
  function formatNumeric(iso, sep, shortYear) {
    var parts = numericParts(iso, shortYear);
    return parts.length ? parts.join(sep == null ? ' · ' : sep) : (iso || '');
  }
  var tx = window.twofoldText = { lang: 'en', locale: 'en-US', t: t, date: formatDate, parts: numericParts, numeric: formatNumeric };

  /* Names, the registry and a line being typed are never swapped. Other
     editable lines are, when they are exactly a dictionary line: that is the
     design's English default, shown because the couple left it empty. */
  var KEEP = '[data-follow-names],[data-tf-whole],.tf-editable,[contenteditable="true"],script,style,textarea,#luma-registry ul,[data-tf-own]';
  var LABELS = ['placeholder', 'aria-label', 'title', 'alt'];
  // a field's own label and placeholder are the design's, even on a textarea
  var KEEP_LABELS = '[data-follow-names],.tf-editable,[contenteditable="true"],#luma-registry ul';
  function swapText(node) {
    var raw = node.nodeValue;
    var line = dict[norm(raw)];
    if (!line || norm(raw) === line) return;
    var p = node.parentElement;
    if (!p || p.closest(KEEP)) return;
    node.nodeValue = raw.match(/^\s*/)[0] + line + raw.match(/\s*$/)[0];
  }
  function swapLabels(el) {
    if (el.closest(KEEP_LABELS)) return;
    LABELS.forEach(function (a) {
      var v = el.getAttribute(a);
      var line = v && dict[norm(v)];
      if (line && line !== v) el.setAttribute(a, line);
    });
    if (el.tagName === 'INPUT' && (el.type === 'submit' || el.type === 'button') && dict[norm(el.value)]) el.value = dict[norm(el.value)];
  }
  /* A title split across an <em> ("The <em>Meeting</em>") is one line, not
     two words: articles change with the noun. Marked data-tf-whole, it is
     looked up whole and the translation's *…* becomes the <em>. */
  function swapWhole(el) {
    if (el.getAttribute('data-tf-done')) return;
    var line = dict[norm(el.textContent)];
    if (!line) return;
    el.setAttribute('data-tf-done', '1');
    var m = line.match(/^([^*]*)\*([^*]*)\*(.*)$/);
    var em = el.querySelector('em');
    if (m && em) {
      em.textContent = m[2];
      el.textContent = '';
      el.appendChild(document.createTextNode(m[1]));
      el.appendChild(em);
      el.appendChild(document.createTextNode(m[3]));
    } else {
      el.textContent = line.replace(/\*/g, '');
    }
  }
  function translateTree(root) {
    if (root.nodeType === 3) { swapText(root); return; }
    if (root.nodeType !== 1) return;
    if (root.hasAttribute('data-tf-whole')) swapWhole(root);
    root.querySelectorAll('[data-tf-whole]').forEach(swapWhole);
    var walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    var n;
    while ((n = walk.nextNode())) swapText(n);
    swapLabels(root);
    root.querySelectorAll('[placeholder],[aria-label],[title],[alt],input[type=submit],input[type=button]').forEach(swapLabels);
  }
  function startTranslating() {
    if (!dict) return;
    whenReady(function () {
      document.documentElement.lang = tx.lang;
      translateTree(document.body);
      new MutationObserver(function (changes) {
        changes.forEach(function (m) {
          if (m.type === 'characterData') swapText(m.target);
          else if (m.type === 'attributes') swapLabels(m.target);
          else m.addedNodes.forEach(translateTree);
        });
      }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: LABELS });
    });
  }
  /* the invitation's language, set up before the design sees its data */
  function speak(inv) {
    if (!inv) return inv;
    /* a design speaks other languages only once all its own lines are in the
       dictionary (<meta name="twofold-text">): half-translated would mix two
       languages on one invitation */
    if (!document.querySelector('meta[name="twofold-text"]')) return inv;
    tx.locale = String(inv.locale || 'en-US');
    tx.lang = langOf(tx.locale);
    return loadDict(tx.lang).then(function (d) {
      dict = d;
      startTranslating();
      labelEditing(); // the editor's labels were set before the dictionary arrived
      return inv;
    });
  }

  document.documentElement.classList.add('luma-loading');

  function whenReady(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  function show() {
    floorText(document.body);
    watchFloor();
    document.documentElement.classList.remove('luma-loading');
    if (quiet) setTimeout(skipOpening, 60);
  }

  /* No text a guest reads is smaller than 12px (design audit, 2026-12). Every
     element with its own text whose computed size is under 12px is raised to
     12px, at whatever width the page is: larger text is never touched, and a
     resize measures again from the design's own sizes. Lettering that is part
     of a drawing (a chart's soundings, a playing card's corner) is marked
     data-tf-art in the design and left as drawn. Hidden elements are measured
     too (a computed size doesn't need a box), so a thank-you shown later is
     already right; nodes a design adds later are measured as they arrive. */
  var FLOOR = 12;
  var FLOOR_SKIP = '[aria-hidden="true"],[data-tf-art],svg,script,style,noscript,template,#builder-bar,#studio-drawer';
  function ownText(el) {
    for (var n = el.firstChild; n; n = n.nextSibling) if (n.nodeType === 3 && n.nodeValue.trim()) return true;
    return false;
  }
  function floorText(root) {
    if (!root || root.nodeType !== 1) return;
    var els = [root].concat([].slice.call(root.getElementsByTagName('*')));
    var low = [];
    els.forEach(function (el) {
      if (el.hasAttribute('data-tf-floor') || !ownText(el) || el.closest(FLOOR_SKIP)) return;
      var size = parseFloat(window.getComputedStyle(el).fontSize);
      if (size && size < FLOOR - 0.05) low.push(el);
    });
    low.forEach(function (el) {
      el.setAttribute('data-tf-floor', el.style.getPropertyValue('font-size') || '');
      el.style.setProperty('font-size', FLOOR + 'px', 'important');
    });
  }
  function unfloor() {
    document.querySelectorAll('[data-tf-floor]').forEach(function (el) {
      var was = el.getAttribute('data-tf-floor');
      el.removeAttribute('data-tf-floor');
      if (was) el.style.setProperty('font-size', was); else el.style.removeProperty('font-size');
    });
  }
  function watchFloor() {
    if (watchFloor.on || !window.MutationObserver) return;
    watchFloor.on = true;
    var queued = [], frame = 0;
    new MutationObserver(function (list) {
      list.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.nodeType === 1) queued.push(n); else if (n.parentElement) queued.push(n.parentElement); }); });
      if (!frame && queued.length) frame = requestAnimationFrame(function () {
        frame = 0; var q = queued; queued = [];
        q.forEach(function (n) { if (n.isConnected) floorText(n); });
      });
    }).observe(document.body, { childList: true, subtree: true });
    var timer = 0;
    window.addEventListener('resize', function () {
      clearTimeout(timer);
      timer = setTimeout(function () { unfloor(); floorText(document.body); }, 150);
    });
  }

  /* Open the design straight onto the invitation: the shared envelope is put
     away without its animation, and a design with its own intro is skipped
     through its own Skip control, so it tidies up exactly as a guest's tap
     would. A design with neither keeps its opening. */
  function skipOpening() {
    var overlay = document.getElementById('envelope-overlay');
    var box = document.getElementById('envelope-box-el');
    if (overlay && box && !box.classList.contains('envelope-open')) {
      box.classList.add('envelope-open');
      overlay.classList.add('opacity-0', 'pointer-events-none', 'envelope-overlay-hidden');
      overlay.setAttribute('aria-hidden', 'true');
    }
    var skip = document.querySelector('#introSkip, #skipBtn, .skip-btn, [data-skip-intro]');
    if (skip && typeof skip.click === 'function') skip.click();
  }

  /* A quiet full-page message instead of the invitation (closed, missing,
     failed). The returned promise never settles, so the core never renders
     the sample invitation underneath. */
  function notice(title, body, retry) {
    var lang = langOf(navigator.language);
    tx.locale = navigator.language || 'en-US';
    tx.lang = lang;
    loadDict(lang).then(function (d) { dict = d; whenReady(paint); });
    function paint() {
      title = t(title);
      body = t(body);
      var wrap = document.createElement('div');
      wrap.className = 'luma-notice';
      wrap.setAttribute('role', 'status');
      var h = document.createElement('h1');
      h.textContent = title;
      var p = document.createElement('p');
      p.textContent = body;
      wrap.appendChild(h);
      wrap.appendChild(p);
      if (retry) {
        var a = document.createElement('a');
        a.href = window.location.href;
        a.textContent = t('Try again');
        wrap.appendChild(a);
      }
      document.body.innerHTML = '';
      document.body.className = '';
      document.body.appendChild(wrap);
      document.title = title;
      show();
    }
    return new Promise(function () {});
  }

  function load() {
    if (preview) {
      try {
        var saved = JSON.parse(window.localStorage.getItem(PREVIEW) || 'null');
        if (saved && saved.invitation) return Promise.resolve(saved.invitation);
      } catch (e) { /* storage blocked: fall through */ }
      return notice('Nothing to preview', 'Open the preview again from your planner.');
    }
    var q = token ? 'token=' + encodeURIComponent(token) : slug ? 'slug=' + encodeURIComponent(slug) : '';
    if (!q) return notice('This invitation link is incomplete', 'Please open the link exactly as the couple sent it.');

    // which design's page this is: a couple who has changed theirs sends the guest on to the new one
    var here = /\/designs\/([a-z0-9-]+)\//.exec(window.location.pathname);
    if (here) q += '&design=' + here[1];
    return fetch('/api/invitation?' + q, { headers: { Accept: 'application/json' } })
      .then(function (res) {
        if (res.status === 409) {
          // the couple uses one of Luma's own designs: show that page instead
          window.location.replace('/invite' + window.location.search);
          return new Promise(function () {});
        }
        if (res.status === 404) return notice('We couldn’t find this invitation', 'Please check the link the couple sent you.');
        if (!res.ok) return notice('The invitation couldn’t be loaded', 'Please check your connection and try again.', true);
        return res.json().then(function (body) {
          if (body.status === 'closed') return notice('This invitation isn’t open yet', 'The couple will open it soon. Please check back later.');
          state.slug = body.slug || null;
          state.guest = body.guest || null;
          state.siteKey = body.turnstileSiteKey || null;
          return body.invitation;
        });
      })
      .catch(function () {
        return notice('The invitation couldn’t be loaded', 'Please check your connection and try again.', true);
      });
  }

  window.lumaBoot = load().then(speak);

  // the planner rewrites the preview as the couple types: follow it, gently
  if (preview) {
    var reloadSoon = null;
    window.addEventListener('storage', function (e) {
      if (e.key !== PREVIEW) return;
      if (editing) {
        var a = document.activeElement;
        if ((a && a.classList && a.classList.contains('tf-editable')) || Date.now() - lastEdit < 2500) return;
      }
      clearTimeout(reloadSoon);
      reloadSoon = setTimeout(function () { window.location.reload(); }, 900);
    });
  }

  /* ------------------------- hide what's empty ------------------------- */

  function hide(el) { if (el) el.style.display = 'none'; }
  function hideLinksTo(hash) {
    document.querySelectorAll('a[href="' + hash + '"]').forEach(hide);
  }
  function blank(v) { return !v || !String(v).trim(); }

  /* A photo the couple added, still showing inside `sec`: not empty, not an
     initials placeholder (an SVG data URL), and not inside something hidden. */
  function shownPhoto(sec) {
    var imgs = sec.querySelectorAll('img');
    for (var i = 0; i < imgs.length; i++) {
      var src = imgs[i].getAttribute('src') || '';
      if (!src || src.indexOf('data:image/svg') === 0) continue;
      var n = imgs[i];
      while (n && n !== sec && !n.hidden && n.style.display !== 'none') n = n.parentElement;
      if (n === sec) return true;
    }
    return false;
  }

  /* the reply: #rsvp, or the section the form is in (Liquid Gold calls it s-rsvp) */
  function replySection() {
    var form = document.getElementById('rsvp-form');
    return document.getElementById('rsvp') || (form && form.closest('section'));
  }

  window.lumaAfterRender = function (d) {
    // date and place without a dangling bullet when the address is empty
    var place = d.venueAddress || d.venueName;
    document.querySelectorAll('[data-field="dateAndPlace"]').forEach(function (el) {
      el.textContent = formatDate(d.date) + (blank(place) ? '' : ' • ' + place);
    });

    if (blank(d.time)) document.querySelectorAll('[data-field="time"]').forEach(hide);

    // the story: without words, show the couple's photo alone (or nothing).
    // Not in the planner's editor: there the empty story is a place to write it.
    if (editing) {
      // left visible; makeEditable() offers it as "+ Add"
    } else if (blank(d.story1) && blank(d.story2)) {
      var story = document.getElementById('our-story');
      var hasPhoto = d.heroPhoto && d.heroPhoto.indexOf('data:image/svg') !== 0;
      if (story && hasPhoto) {
        var text = document.getElementById('story-text-1');
        if (text && text.parentElement) hide(text.parentElement);
        var grid = story.querySelector('.grid');
        if (grid) { grid.style.gridTemplateColumns = 'minmax(0, 28rem)'; grid.style.justifyContent = 'center'; }
      } else {
        hide(story);
        hideLinksTo('#our-story');
      }
      // designs with their own story section mark it data-luma-story, and its
      // words data-luma-story-text: the photo alone, or nothing
      document.querySelectorAll('[data-luma-story]').forEach(function (sec) {
        if (shownPhoto(sec)) {
          sec.querySelectorAll('[data-luma-story-text]').forEach(hide);
        } else {
          hide(sec);
          if (sec.id) hideLinksTo('#' + sec.id);
        }
      });
    } else {
      if (blank(d.story1)) hide(document.getElementById('story-text-1'));
      if (blank(d.story2)) hide(document.getElementById('story-text-2'));
      // words but no photo: the frame steps aside and the words stand in the
      // middle, instead of beside a big tile of initials
      var ours = document.getElementById('our-story');
      var print = ours && ours.querySelector('.grid > figure');
      if (print) {
        var bare = blank(d.heroPhoto) || d.heroPhoto.indexOf('data:image/svg') === 0;
        print.style.display = bare ? 'none' : '';
        print.parentElement.style.gridTemplateColumns = bare ? 'minmax(0, 36rem)' : '';
        print.parentElement.style.justifyContent = bare ? 'center' : '';
      }
    }

    // the dress code column of the banner
    if (blank(d.dressCode)) {
      var dc = document.getElementById('banner-dresscode');
      if (dc && dc.parentElement) {
        hide(dc.parentElement);
        var banner = dc.parentElement.parentElement;
        if (banner) {
          banner.classList.remove('md:grid-cols-3');
          banner.classList.add('md:grid-cols-2');
          var cols = banner.children;
          if (cols.length > 1) cols[1].classList.remove('md:border-r');
        }
      }
    } else if (blank(d.dressCodeNote)) {
      hide(document.getElementById('banner-dresscode-note'));
    }

    if (!d.schedule || !d.schedule.length) { hide(document.getElementById('schedule')); hideLinksTo('#schedule'); }
    if (blank(d.hashtag)) hide(document.getElementById('footer-hashtag'));
    if (blank(d.rsvpDeadline)) hide(document.getElementById('rsvp-deadline-text'));

    renderRegistry(d.registry);
    renderGoodToKnow(d.goodToKnow, d.faq);
    putNotesAway(d);
    renderQuestions(d.questions, d.menu);
    renderPlace(d);
    renderCredit();

    if (d.rsvpOpen === false) {
      var reply = replySection();
      hide(reply);
      if (reply && reply.id) hideLinksTo('#' + reply.id);
    } else if (state.guest && state.guest.name) {
      var nameInput = document.querySelector('#rsvp-form input[name="guest_names"]');
      if (nameInput && !nameInput.value) nameInput.value = state.guest.name;
    }

    if (editing) {
      makeEditable();
      // the planner's walk-through: tell it the page is ready to point at
      if (window.parent && window.parent !== window) window.parent.postMessage({ type: 'twofold:ready' }, window.location.origin);
    }
    show();
  };

  /* ------------------------- editing in place ------------------------- */

  /* Which words can be typed over, and what each one is called in the
     couple's details. Designs built on the shared engine mark them with
     data-field already; a design with its own markup adds data-edit="key"
     (a key from this list, "story", or one of the design's own text keys).
     Mirror images (aria-hidden) and the builder are never editable. */
  var EDIT_FIELDS = {
    partner1: 'First name', partner2: 'Second name', venueName: 'Venue', venueAddress: 'Address',
    dressCode: 'Dress code', dressCodeNote: 'Dress code note', hashtag: 'Hashtag',
    story1: 'Your story', story2: 'Your story, continued'
  };
  var MULTILINE = { story: true, story1: true, story2: true };

  function editKeyOf(el) {
    var k = el.getAttribute('data-edit');
    if (k) return k;
    k = el.getAttribute('data-field');
    if (k && EDIT_FIELDS[k]) return k;
    k = el.getAttribute('data-sync');
    if (k === 'personOne') return 'partner1';
    if (k === 'personTwo') return 'partner2';
    return null;
  }

  function sameKey(key) {
    var out = [];
    document.querySelectorAll('[data-edit],[data-field],[data-sync]').forEach(function (el) {
      if (editKeyOf(el) === key) out.push(el);
    });
    return out;
  }

  // The letters as typed. Not innerText: it applies CSS text-transform, so a
  // name shown in capitals would be saved in capitals. Line breaks come from
  // <br> and the blocks contenteditable makes on Enter.
  function plainText(node) {
    var out = '';
    [].forEach.call(node.childNodes, function (n) {
      if (n.nodeType === 3) out += n.nodeValue;
      else if (n.nodeName === 'BR') out += '\n';
      else if (n.nodeType === 1) {
        if (/^(DIV|P|LI)$/.test(n.nodeName) && out && out.slice(-1) !== '\n') out += '\n';
        out += plainText(n);
      }
    });
    return out;
  }

  function textOf(el, key) {
    var t = plainText(el);
    return MULTILINE[key] ? t.replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n') : t.replace(/\s+/g, ' ');
  }

  function send(key, value) {
    lastEdit = Date.now();
    if (window.parent && window.parent !== window) {
      window.parent.postMessage({ type: 'twofold:edit', key: key, value: value }, window.location.origin);
    }
  }

  /* lines that show both names, and the monogram letters, follow the names as
     they're typed (they aren't typed into themselves: "Maya & Theo" is two fields) */
  function followNames() {
    var one = sameKey('partner1')[0], two = sameKey('partner2')[0];
    var p1 = one ? (one.textContent || '').trim() : '', p2 = two ? (two.textContent || '').trim() : '';
    document.querySelectorAll('[data-field="coupleNames"]').forEach(function (el) { el.textContent = p1 + ' & ' + p2; });
    document.querySelectorAll('[data-follow-names]').forEach(function (el) { el.textContent = p1 + ' & ' + p2; });
    document.querySelectorAll('[data-field="initial1"]').forEach(function (el) { el.textContent = p1.charAt(0).toUpperCase(); });
    document.querySelectorAll('[data-field="initial2"]').forEach(function (el) { el.textContent = p2.charAt(0).toUpperCase(); });
  }

  /* A line a design hides when it is empty (the hidden attribute, an inline
     display:none, a :empty rule) is shown in the editor as a dashed "+ Add"
     slot, so the couple can write it where it will appear. Guests never get
     here. Only the line itself is shown: if what holds it is hidden (a section
     with nothing in it yet, a closed menu), it stays hidden. */
  var STORY_KEYS = { story: true, story1: true, story2: true, storyHeadline: true };
  function shown(el) { return !!el && el.getClientRects().length > 0; }
  function revealEmpty(el, key) {
    if (STORY_KEYS[key]) {
      var sec = el.closest('.luma-empty');
      if (sec && sec.querySelector('[data-edit="story1"],[data-edit="story"]')) sec.classList.remove('luma-empty');
    }
    var was = false;
    if (el.hidden) { el.hidden = false; was = true; }
    if (el.style.display === 'none') { el.style.display = ''; was = true; }
    if (!shown(el) && shown(el.parentElement) && window.getComputedStyle(el).display === 'none') {
      el.style.display = /^(SPAN|B|A|EM|I)$/.test(el.nodeName) ? 'inline-block' : 'block';
      was = true;
    }
    if (was || !(el.textContent || '').trim()) {
      el.classList.add('tf-add');
      el.setAttribute('data-tf-add', '1');
    }
    labelOne(el);
  }

  /* the editor's words for a line, in the invitation's language: kept in
     English on the element (data-tf-label), so they can be set again once the
     dictionary arrives */
  function labelOne(el) {
    var label = t(el.getAttribute('data-tf-label') || 'Text');
    el.setAttribute('aria-label', label);
    el.setAttribute('data-ph', el.getAttribute('data-tf-add')
      ? t('+ Add {what}', { what: tx.lang === 'en' ? label.charAt(0).toLowerCase() + label.slice(1) : label })
      : label);
  }
  function labelEditing() {
    document.querySelectorAll('.tf-editable[data-tf-label]').forEach(labelOne);
  }

  function makeEditable() {
    if (!document.getElementById('tf-edit-style')) {
      var css = document.createElement('style');
      css.id = 'tf-edit-style';
      css.textContent =
        '.tf-editable{border-radius:3px;outline:1px dashed transparent;outline-offset:4px;cursor:text;transition:outline-color .15s,background-color .15s}' +
        '.tf-editable:hover{outline-color:color-mix(in srgb,currentColor 50%,transparent)}' +
        '.tf-editable:focus{outline:1.5px solid color-mix(in srgb,currentColor 85%,transparent);background:color-mix(in srgb,currentColor 7%,transparent)}' +
        '.tf-editable:empty::before{content:attr(data-ph);opacity:.45;font-style:italic}' +
        '.tf-editable.tf-add:empty{display:inline-block;min-width:8em;padding:.15em .5em;outline:1px dashed color-mix(in srgb,currentColor 45%,transparent)}' +
        '.tf-editable.tf-add:empty::before{opacity:.6;font-style:normal}';
      document.head.appendChild(css);
    }
    document.querySelectorAll('[data-edit],[data-field],[data-sync]').forEach(function (el) {
      var key = editKeyOf(el);
      if (!key || el.classList.contains('tf-editable')) return;
      if (el.closest('[aria-hidden="true"], #builder-bar, #studio-drawer, #envelope-overlay, form, button')) return;
      el.classList.add('tf-editable');
      el.setAttribute('contenteditable', 'true');
      el.setAttribute('role', 'textbox');
      el.setAttribute('data-tf-label', EDIT_FIELDS[key] || el.getAttribute('data-edit-label') || 'Text');
      el.spellcheck = false;
      revealEmpty(el, key);
      el.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); });
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' || (e.key === 'Enter' && !MULTILINE[key])) { e.preventDefault(); el.blur(); }
      });
      el.addEventListener('paste', function (e) {
        e.preventDefault();
        var text = (e.clipboardData || window.clipboardData).getData('text');
        document.execCommand('insertText', false, MULTILINE[key] ? text : text.replace(/\s+/g, ' '));
      });
      el.addEventListener('input', function () {
        var v = textOf(el, key);
        sameKey(key).forEach(function (other) { if (other !== el) other.textContent = v; });
        // copies a design repeats but shouldn't be typed on (cards, credits): they follow
        document.querySelectorAll('[data-follow="' + key + '"]').forEach(function (other) { other.textContent = v; });
        if (key === 'partner1' || key === 'partner2') followNames();
        send(key, v);
      });
      el.addEventListener('blur', function () { send(key, textOf(el, key).trim()); });
    });
  }

  /* The planner's first-time walk-through points at one part of the design
     at a time: the first visible line with one of the given keys ("rsvp" is
     the reply section), scrolled to the middle and ringed. Sent from the
     planner page only; an empty list clears it. */
  function guideTo(keys, smooth) {
    document.querySelectorAll('.tf-guide').forEach(function (el) { el.classList.remove('tf-guide'); });
    if (!keys || !keys.length) return;
    if (!document.getElementById('tf-guide-style')) {
      var css = document.createElement('style');
      css.id = 'tf-guide-style';
      css.textContent =
        '.tf-guide{outline:1.5px solid color-mix(in srgb,currentColor 80%,transparent)!important;outline-offset:8px;border-radius:3px;animation:tf-guide 2.4s ease-in-out infinite}' +
        '@keyframes tf-guide{50%{outline-offset:12px;outline-color:color-mix(in srgb,currentColor 35%,transparent)}}' +
        '@media (prefers-reduced-motion:reduce){.tf-guide{animation:none}}';
      document.head.appendChild(css);
    }
    var found = [];
    keys.forEach(function (key) {
      var el = null;
      if (key === 'rsvp') {
        el = document.getElementById('rsvp');
        if (!shown(el)) el = null;
      } else {
        el = [].filter.call(document.querySelectorAll('.tf-editable'), function (x) { return editKeyOf(x) === key && shown(x); })[0] || null;
      }
      if (el) found.push(el);
    });
    found.forEach(function (el) { el.classList.add('tf-guide'); });
    if (!found[0]) return;
    var behavior = smooth && !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) ? 'smooth' : 'instant';
    var page = document.scrollingElement;
    // scrollIntoView would also scroll the planner around this frame, and hide its title
    if (page && page.scrollHeight > window.innerHeight + 1) {
      var at = found[0].getBoundingClientRect();
      window.scrollTo({ top: window.scrollY + at.top + at.height / 2 - window.innerHeight / 2, behavior: behavior });
    } else found[0].scrollIntoView({ block: 'center', behavior: behavior });
  }
  if (editing) {
    window.addEventListener('message', function (e) {
      if (e.origin !== window.location.origin || e.source !== window.parent) return;
      var m = e.data;
      if (m && m.type === 'twofold:guide' && Array.isArray(m.keys)) guideTo(m.keys.filter(function (k) { return typeof k === 'string'; }), !!m.smooth);
    });
  }

  /* "Made with Twofold" at the very end, as the built-in designs have it:
     small, on the design itself in its text colour, a link home for a guest who's curious.
     Built with textContent only; added once. */
  /* the footer's second line: where the wedding is (the town from the
     address, else the venue), never the design's own name, which guests
     read as a place ("Palm Springs") */
  function renderPlace(d) {
    var parts = String(d.venueAddress || '').split(',').map(function (x) { return x.replace(/\b\d[\d\s-]*\b/g, '').trim(); }).filter(Boolean);
    var place = parts.length ? parts[parts.length - 1] : String(d.venueName || '').trim();
    document.querySelectorAll('[data-tf-place]').forEach(function (el) { el.textContent = place; });
  }

  function rgb(c) { var m = /rgba?\(([^)]+)\)/.exec(c || ''); return m ? m[1].split(/[ ,\/]+/).map(Number) : null; }
  function light(c) {
    var v = c.slice(0, 3).map(function (x) { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
  }
  /* `ink` if it can be read on `ground`, else the page's own text colour, else
     near-black or ivory. A ground we don't know (a picture) keeps the ink. */
  function readable(ink, ground) {
    var g = rgb(ground);
    if (!g || g.length < 3 || g[3] === 0) return ink;
    var reads = function (c) {
      c = rgb(c);
      if (!c) return true;
      var a = light(c), b = light(g);
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05) >= 4.5;
    };
    if (reads(ink)) return ink;
    var body = window.getComputedStyle(document.body).color;
    return reads(body) ? body : light(g) > 0.18 ? '#1a1a1a' : '#f4f0e8';
  }
  /* The credit sits under the footer, on the page's own ground. A footer with
     a dark band of its own has pale type, which vanished on a pale page. */
  function creditInk() {
    var ink = window.getComputedStyle(document.querySelector('footer') || document.body).color;
    var ground = [document.body, document.documentElement].map(function (el) { return window.getComputedStyle(el).backgroundColor; })
      .filter(function (c) { return c && c !== 'transparent' && c !== 'rgba(0, 0, 0, 0)'; })[0];
    return readable(ink, ground);
  }

  function renderCredit() {
    if (document.getElementById('tf-credit')) return;
    var p = document.createElement('p');
    p.id = 'tf-credit';
    p.style.cssText = 'position:relative;z-index:5;margin:0;padding:1.6rem 1rem calc(1.6rem + env(safe-area-inset-bottom,0px));' +
      'text-align:center;font:500 12px/1.4 system-ui,-apple-system,sans-serif;letter-spacing:.24em;text-transform:uppercase;opacity:.7';
    p.style.color = creditInk();
    var a = document.createElement('a');
    a.href = window.location.origin + '/';
    a.target = '_blank';
    a.rel = 'noopener';
    a.style.cssText = 'color:inherit;text-decoration:none';
    a.textContent = t('Made with Twofold') + ' · ' + window.location.host;
    p.appendChild(a);
    document.body.appendChild(p);
  }

  /* A section of ours under the reply (the registry, "Good to know"), in the
     design's own colours and heading face. Built with textContent only. Each
     goes directly after the reply, so the last one added comes first. */
  function afterReply(id, title, css) {
    var old = document.getElementById(id);
    if (old) old.parentNode.removeChild(old);
    var anchor = replySection();
    var host = anchor && anchor.style.display !== 'none' ? anchor : document.querySelector('footer');
    var look = window.getComputedStyle(host || document.body);
    var heading = (anchor && anchor.querySelector('h2')) || document.querySelector('h2');

    if (!document.getElementById(id + '-style')) {
      var sheet = document.createElement('style');
      sheet.id = id + '-style';
      sheet.textContent =
        '#' + id + '{position:relative;z-index:5;isolation:isolate;padding:4.5rem 1.5rem;text-align:center}' +
        '#' + id + ' h2{font-size:clamp(1.9rem,6vw,2.6rem);font-weight:400;line-height:1.1;margin:0}' +
        '#' + id + ' a{color:inherit;font-size:.9rem;text-decoration:underline;text-underline-offset:4px;white-space:nowrap}' + css;
      document.head.appendChild(sheet);
    }
    var sec = document.createElement('section');
    sec.id = id;
    sec.setAttribute('aria-label', t(title));
    // its own ground, above the design's drawn decorations (a thread, stars)
    var ground = [host, document.body, document.documentElement].map(function (el) {
      return el ? window.getComputedStyle(el).backgroundColor : '';
    }).filter(function (c) { return c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent'; })[0];
    sec.style.color = readable(look.color, ground);
    if (ground) sec.style.backgroundColor = ground;
    var h = document.createElement('h2');
    h.textContent = t(title);
    h.style.fontFamily = heading ? window.getComputedStyle(heading).fontFamily : 'inherit';
    sec.appendChild(h);
    if (host && host.tagName !== 'FOOTER' && host.parentNode) host.parentNode.insertBefore(sec, host.nextSibling);
    else if (host && host.parentNode) host.parentNode.insertBefore(sec, document.getElementById('luma-registry') || host);
    else document.body.appendChild(sec);
    return sec;
  }

  function webLink(href, name) {
    var a = document.createElement('a');
    a.href = href;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.textContent = t('View');
    a.setAttribute('aria-label', t('View {name}', { name: name }));
    return a;
  }

  /* Where to stay, getting there, children, gifts: only what the couple wrote
     (toInvitationData has already dropped empty lines and unsafe links). Their own
     questions and answers go here too, unless the design has a place for them (#faq). */
  function renderGoodToKnow(info, faq) {
    var old = document.getElementById('tf-know');
    if (old) old.parentNode.removeChild(old);
    faq = document.querySelector('#faq, #faq-section') ? [] : (faq || []).filter(function (f) { return f && !blank(f.question) && !blank(f.answer); });
    if (!info && !faq.length) return;
    info = info || {};
    var sec = afterReply('tf-know', 'Good to know',
      '#tf-know .tk-list{margin:2.2rem auto 0;max-width:34rem;text-align:left}' +
      '#tf-know .tk-part{padding:1.1rem 0;border-top:1px solid color-mix(in srgb,currentColor 18%,transparent)}' +
      '#tf-know .tk-part:last-child{border-bottom:1px solid color-mix(in srgb,currentColor 18%,transparent)}' +
      '#tf-know h3{margin:0 0 .4rem;font-size:1.15rem;font-weight:500;line-height:1.3}' +
      '#tf-know p{margin:0;font-size:1rem;line-height:1.6;opacity:.82;white-space:pre-line;overflow-wrap:anywhere}' +
      '#tf-know ul{list-style:none;margin:0;padding:0}' +
      '#tf-know li{display:flex;align-items:baseline;gap:1rem;padding:.4rem 0}' +
      '#tf-know li>span{flex:1;min-width:0;font-size:1.05rem;overflow-wrap:anywhere}' +
      '#tf-know small{display:block;font-size:.88rem;opacity:.72;margin-top:.15rem;line-height:1.5}');
    var face = sec.firstChild.style.fontFamily;
    var list = document.createElement('div');
    list.className = 'tk-list';
    function part(title) {
      var box = document.createElement('div');
      box.className = 'tk-part';
      var h = document.createElement('h3');
      h.textContent = t(title);
      h.style.fontFamily = face;
      box.appendChild(h);
      list.appendChild(box);
      return box;
    }
    if (info.stays && info.stays.length) {
      var ul = document.createElement('ul');
      info.stays.forEach(function (s) {
        var li = document.createElement('li');
        var name = document.createElement('span');
        name.setAttribute('data-tf-own', '');
        name.textContent = s.name;
        if (s.note) {
          var note = document.createElement('small');
          note.textContent = s.note;
          name.appendChild(note);
        }
        li.appendChild(name);
        if (/^https?:\/\//i.test(s.url || '')) li.appendChild(webLink(s.url, s.name));
        ul.appendChild(li);
      });
      part('Where to stay').appendChild(ul);
    }
    [['travel', 'Getting there'], ['children', 'Children'], ['gifts', 'Gifts']].forEach(function (x) {
      if (blank(info[x[0]])) return;
      var p = document.createElement('p');
      p.setAttribute('data-tf-own', '');
      p.textContent = info[x[0]];
      part(x[1]).appendChild(p);
    });
    faq.forEach(function (f) {
      var p = document.createElement('p'), box = part('');
      p.setAttribute('data-tf-own', '');
      p.textContent = f.answer;
      box.firstChild.setAttribute('data-tf-own', '');
      box.firstChild.textContent = f.question;
      box.appendChild(p);
    });
    sec.appendChild(list);
  }

  /* The couple's registry, under the reply: a short list. */
  function renderRegistry(items) {
    var old = document.getElementById('luma-registry');
    if (old) old.parentNode.removeChild(old);
    if (!items || !items.length) return;
    var sec = afterReply('luma-registry', 'Our registry',
      '#luma-registry p.lr-lead{margin:.9rem auto 0;max-width:30rem;opacity:.72;font-size:.98rem;line-height:1.6}' +
      '#luma-registry ul{list-style:none;margin:2.2rem auto 0;padding:0;max-width:34rem;text-align:left}' +
      '#luma-registry li{display:flex;align-items:baseline;gap:1rem;padding:.95rem 0;border-top:1px solid color-mix(in srgb,currentColor 18%,transparent)}' +
      '#luma-registry li:last-child{border-bottom:1px solid color-mix(in srgb,currentColor 18%,transparent)}' +
      '#luma-registry .lr-name{flex:1;min-width:0;font-size:1.05rem}' +
      '#luma-registry .lr-store{display:block;font-size:.82rem;opacity:.62;margin-top:.15rem}' +
      '#luma-registry .lr-given{font-size:.85rem;font-style:italic;opacity:.6;white-space:nowrap}' +
      '#luma-registry li.is-given .lr-name{opacity:.55}');
    var lead = document.createElement('p');
    lead.className = 'lr-lead';
    lead.textContent = t('Having you there is the gift. If you would like to give something more, these are things we would love.');
    var ul = document.createElement('ul');
    items.forEach(function (it) {
      var li = document.createElement('li');
      if (it.given) li.className = 'is-given';
      var name = document.createElement('span');
      name.className = 'lr-name';
      name.textContent = it.name;
      if (it.store) {
        var st = document.createElement('span');
        st.className = 'lr-store';
        st.textContent = it.store;
        name.appendChild(st);
      }
      li.appendChild(name);
      if (it.given) {
        var g = document.createElement('span');
        g.className = 'lr-given';
        g.textContent = t('Given');
        li.appendChild(g);
      } else if (it.url && /^https?:\/\//i.test(it.url)) {
        li.appendChild(webLink(it.url, it.name));
      }
      ul.appendChild(li);
    });
    sec.appendChild(lead);
    sec.appendChild(ul);
  }

  /* ---------------- the couple's extra questions ---------------- */

  /* Drinks, the transfer and allergies, inside the design's own reply form,
     just before its note. Each question borrows the classes of a field the
     design already has, so its labels and lines look native; the choices are
     ours (reset with all:unset, or a design's own button and label rules
     would reach them). Shown only while the answer is yes. */
  var DRINKS = [['sparkling', 'Sparkling wine'], ['white', 'White wine'], ['red', 'Red wine'], ['beer', 'Beer'], ['spirits', 'Spirits'], ['none', 'Nothing alcoholic']];
  var asked = null; // { asks, drinks: [], transfer: null | true | false, allergies: input | null }

  function fieldOf(el, form) {
    var n = el && el.closest('.field,.f-row,.line-field,[class$="-field"]');
    return n && form.contains(n) ? n : null;
  }

  /* on the free plan the reply has no note */
  function putNotesAway(d) {
    var form = document.getElementById('rsvp-form');
    var notes = d.notes === false && form && form.querySelector('[name="notes"]');
    if (notes) hide(fieldOf(notes, form) || notes.closest('label') || notes);
  }

  function renderQuestions(asks, menu) {
    var form = document.getElementById('rsvp-form');
    menu = menu || [];
    if (!asks && menu.length) asks = {};
    if (!form || !asks || document.getElementById('tf-asks')) return;
    var notes = form.querySelector('[name="notes"]');
    var own = form.querySelector('[name="dietary"]');
    var textField = fieldOf(notes, form);
    var choiceField = fieldOf(form.querySelector('[name="attending"]'), form) || textField;
    asked = { asks: asks, drinks: [], transfer: null, allergies: null, meals: [], party: 1 };
    var ids = 0;

    if (!document.getElementById('tf-asks-style')) {
      var css = document.createElement('style');
      css.id = 'tf-asks-style';
      css.textContent =
        '#rsvp-form #tf-asks{display:contents}#rsvp-form #tf-asks[hidden]{display:none}' +
        '#rsvp-form .tf-ask{display:block}' +
        '#rsvp-form .tf-chips{display:flex;flex-wrap:wrap;gap:.5rem;margin:.7rem 0 .2rem}' +
        '#rsvp-form .tf-chip{all:unset;box-sizing:border-box;display:inline-flex;align-items:center;min-height:44px;padding:.35rem 1rem;' +
        'font-size:15px;line-height:1.25;letter-spacing:normal;text-transform:none;cursor:pointer;' +
        'border:1px solid color-mix(in srgb,currentColor 38%,transparent);border-radius:2px;transition:background-color .2s,border-color .2s}' +
        '#rsvp-form .tf-chip:hover{border-color:currentColor}' +
        '#rsvp-form .tf-chip[aria-pressed="true"]{border-color:currentColor;box-shadow:inset 0 0 0 1px currentColor;background:color-mix(in srgb,currentColor 12%,transparent)}' +
        '#rsvp-form .tf-chip:focus-visible{outline:2px solid currentColor;outline-offset:3px}';
      document.head.appendChild(css);
    }

    var box = document.createElement('div');
    box.id = 'tf-asks';
    // some designs drop the space above a form's first field; ours never is the first
    box.appendChild(document.createElement('div')).hidden = true;

    function field(like, title, forId, into) {
      var f = document.createElement('div');
      f.className = like ? like.className : '';
      f.classList.remove('two');
      // the field's own label, not the label around one of its radios
      var model = like && Array.prototype.filter.call(like.querySelectorAll('label,[class$="-label"],.label'), function (x) {
        return !x.querySelector('input');
      })[0];
      var l = document.createElement(forId ? 'label' : 'span');
      if (!forId && model && model.tagName === 'LABEL') l = document.createElement('label');
      if (model) l.className = model.className;
      if (forId) l.setAttribute('for', forId);
      else l.id = 'tf-ask-' + (++ids);
      l.textContent = title;
      f.appendChild(l);
      (into || box).appendChild(f);
      return f;
    }
    function centre(row) {
      if (window.getComputedStyle(row).textAlign === 'center') row.style.justifyContent = 'center';
    }
    function chips(title, options, pick, into) {
      var f = field(choiceField, title, null, into);
      f.classList.add('tf-ask');
      var row = document.createElement('div');
      row.className = 'tf-chips';
      row.setAttribute('role', 'group');
      row.setAttribute('aria-labelledby', f.firstChild.id);
      var all = options.map(function (o) {
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'tf-chip';
        b.textContent = o[1];
        b.setAttribute('aria-pressed', 'false');
        b.addEventListener('click', function () {
          var on = pick(o[0]);
          all.forEach(function (x, i) { x.setAttribute('aria-pressed', String(on(options[i][0]))); });
        });
        row.appendChild(b);
        return b;
      });
      f.appendChild(row);
      return row;
    }

    /* a dish for each person coming: a row more or less as the design's own
       count changes. The dishes are the couple's words, never translated. */
    if (menu.length) {
      var plates = document.createElement('div');
      plates.style.display = 'contents';
      box.appendChild(plates);
      var dishes = menu.map(function (m) { return [m, m]; });
      var plate = function (i) {
        var row = chips(i ? t('And for guest {n}?', { n: i + 1 }) : t('What would you like to eat?'), dishes, function (m) {
          asked.meals[i] = asked.meals[i] === m ? null : m;
          return function (x) { return asked.meals[i] === x; };
        }, plates);
        if (box.parentNode) centre(row);
      };
      var lay = function () {
        var count = form.querySelector('[name="guest_count"]'), other = form.querySelector('[name="plusone_name"]');
        var n = parseInt(form.dataset.party || (count && count.value) || '1', 10) || 1;
        if (other && other.value.trim()) n = Math.max(n, 2);
        n = Math.min(Math.max(n, 1), 10);
        asked.party = n;
        while (plates.childNodes.length > n) plates.removeChild(plates.lastChild);
        while (plates.childNodes.length < n) { asked.meals.length = plates.childNodes.length; plate(plates.childNodes.length); }
        asked.meals.length = Math.min(asked.meals.length, n);
      };
      lay();
      // a design may change the count from a tap anywhere on the page, without an event of its own
      var soon = function () { setTimeout(lay, 0); };
      ['click', 'change', 'input'].forEach(function (e) { document.addEventListener(e, soon); });
    }
    if (asks.drinks) chips(t('What would you like to drink?'), DRINKS.map(function (d) { return [d[0], t(d[1])]; }), function (d) {
      var at = asked.drinks.indexOf(d);
      if (at >= 0) asked.drinks.splice(at, 1);
      else asked.drinks = d === 'none' ? ['none'] : asked.drinks.filter(function (x) { return x !== 'none'; }).concat(d);
      return function (x) { return asked.drinks.indexOf(x) >= 0; };
    });
    if (asks.transfer) chips(t('Would you like a seat on the transfer?'), [[true, t('Yes, please')], [false, t('No, thank you')]], function (v) {
      asked.transfer = v;
      return function (x) { return asked.transfer === x; };
    });
    // a design with its own dietary line already asks this one
    if (asks.allergies && !own) {
      var f = field(textField, t('Any allergies?'), 'tf-allergies');
      var input = document.createElement('input');
      input.type = 'text';
      input.id = 'tf-allergies';
      input.maxLength = 200;
      input.autocomplete = 'off';
      // a design that floats its labels needs the blank placeholder its own fields have
      var ph = notes && notes.getAttribute('placeholder');
      input.placeholder = ph && !ph.trim() ? ph : t('Leave blank if there are none');
      f.appendChild(input);
      var line = textField && textField.querySelector('.field-underline,.field-line');
      if (line) f.appendChild(line.cloneNode(false));
      asked.allergies = input;
    }

    var before = textField || form.querySelector('button[type="submit"]');
    // a design whose fields lie on something of their own (a paper, a card) marks it data-tf-asks
    while (before && before.parentNode !== form && !(before.parentNode && (before.parentNode.id === 'rsvp-attending-extra-fields' || before.parentNode.hasAttribute('data-tf-asks')))) before = before.parentNode;
    if (before) before.parentNode.insertBefore(box, before); else form.appendChild(box);

    Array.prototype.forEach.call(box.querySelectorAll('.tf-chips'), centre);

    var follow = function () {
      var no = form.querySelector('input[name="attending"]:checked');
      box.hidden = !!no && no.value === 'no';
    };
    form.addEventListener('change', follow);
    follow();
  }

  /* the answers as /api/rsvp takes them, or null */
  function questionAnswers(party, dietary) {
    if (!asked) return null;
    var out = {}, some = false;
    if (asked.asks.drinks && asked.drinks.length) { out.drinks = asked.drinks; some = true; }
    if (asked.asks.transfer && asked.transfer !== null) { out.seats = asked.transfer ? party : 0; some = true; }
    var allergies = asked.allergies ? clip(asked.allergies.value, 200) : asked.asks.allergies ? dietary : null;
    if (allergies) { out.allergies = allergies; some = true; }
    return some ? out : null;
  }

  /* The guest's dish and their plus-one's have a place of their own in the
     reply. With more people, or one without a name, the couple also gets the
     whole count in the note: "Menu: 2 × Lamb, 1 × Sea bass". */
  function dishesChosen(plusOne) {
    var meals = asked ? asked.meals.slice(0, asked.party) : [], count = {}, order = [];
    meals.forEach(function (m) { if (m) { if (!count[m]) { count[m] = 0; order.push(m); } count[m]++; } });
    var named = !asked || asked.party <= (plusOne ? 2 : 1);
    return {
      meal: meals[0] || null, plusOne: plusOne && meals[1] || null,
      note: named || !order.length ? '' : 'Menu: ' + order.map(function (m) { return count[m] + ' × ' + m; }).join(', ')
    };
  }

  /* ------------------------------ RSVPs ------------------------------ */

  var turnstile = { id: null, token: null, loading: null };

  function loadTurnstile() {
    if (turnstile.loading) return turnstile.loading;
    if (window.turnstile) return (turnstile.loading = Promise.resolve(window.turnstile));
    turnstile.loading = new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      s.async = true;
      s.onload = function () { resolve(window.turnstile); };
      s.onerror = function () { reject(new Error('The check could not load')); };
      document.head.appendChild(s);
    });
    return turnstile.loading;
  }

  /* An invisible check: Cloudflare only shows it when it needs the guest to
     tick a box, and then inside the form, above the button. */
  function renderCheck() {
    if (!state.siteKey || turnstile.id !== null) return;
    var form = document.getElementById('rsvp-form');
    if (!form) return;
    loadTurnstile().then(function (ts) {
      if (turnstile.id !== null) return;
      var box = document.createElement('div');
      box.className = 'luma-check';
      var button = form.querySelector('button[type="submit"]');
      form.insertBefore(box, button);
      turnstile.id = ts.render(box, {
        sitekey: state.siteKey,
        appearance: 'interaction-only',
        size: 'flexible',
        callback: function (t) { turnstile.token = t; },
        'expired-callback': function () { turnstile.token = null; },
        'error-callback': function () { turnstile.token = null; }
      });
    }).catch(function () { /* the submit says so */ });
  }

  function humanToken() {
    var waited = 0;
    return new Promise(function (resolve) {
      (function poll() {
        if (turnstile.token) return resolve(turnstile.token);
        if (waited >= 10000) return resolve(null);
        waited += 200;
        setTimeout(poll, 200);
      })();
    });
  }

  function fail(message) {
    var el = document.getElementById('rsvp-error');
    if (el) el.textContent = t(message);
    return new Response(JSON.stringify({ error: message }), { status: 400, headers: { 'Content-Type': 'application/json' } });
  }

  function clip(v, max) {
    v = String(v || '').trim();
    return v ? v.slice(0, max) : null;
  }

  function sendRsvp(form) {
    if (preview) return Promise.resolve(fail('This is your preview: answers are only sent from your guests’ link.'));

    var answer = form.get('attending') === 'no' ? 'no' : 'yes';
    var seats = parseInt(form.get('guest_count') || '1', 10) || 1;
    var notes = clip(form.get('notes'), 800);
    // some designs ask for dietary needs in a field of their own
    var dietary = answer === 'yes' ? clip(form.get('dietary'), 200) : null;
    var plusOne = answer === 'yes' ? clip(form.get('plusone_name'), 120) : null;
    var details = answer === 'yes' ? questionAnswers(Math.min(Math.max(seats, plusOne ? 2 : 1), 12), dietary) : null;
    // counted with the other answers, so not repeated in the note
    if (details && details.allergies === dietary) dietary = null;
    var dishes = answer === 'yes' ? dishesChosen(plusOne) : { meal: null, plusOne: null, note: '' };
    var note = [answer === 'yes' && seats > 1 ? 'Party of ' + seats : '', dishes.note, dietary ? 'Dietary: ' + dietary : '', notes || '']
      .filter(Boolean).join(' · ');
    var name = clip(form.get('guest_names'), 120);
    if (!name || name.length < 2) return Promise.resolve(fail('Please write your name.'));

    renderCheck();
    return humanToken().then(function (human) {
      if (!human) return fail('We couldn’t confirm you’re not a robot. Please try again in a moment.');
      return window.__lumaRealFetch('/api/rsvp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          token: token, slug: state.slug, name: name, answer: answer,
          note: note || null,
          plusOne: plusOne,
          meal: dishes.meal, plusOneMeal: dishes.plusOne, details: details || undefined,
          source: source, turnstile: human
        })
      }).then(function (res) {
        // a check token works once
        turnstile.token = null;
        if (window.turnstile && turnstile.id !== null) window.turnstile.reset(turnstile.id);
        if (res.ok) return res;
        return res.json().catch(function () { return {}; }).then(function (b) {
          return fail(b.error || 'Something went wrong sending your answer. Please try again.');
        });
      });
    });
  }

  window.__lumaRealFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    var body = init && typeof init.body === 'string' ? init.body : '';
    if (input === '/' && init && init.method === 'POST' && /(^|&)form-name=rsvp(&|$)/.test(body)) {
      return sendRsvp(new URLSearchParams(body));
    }
    return window.__lumaRealFetch(input, init);
  };

  // start the check early, so it's usually done before the guest presses Send
  window.lumaBoot.then(function () { whenReady(renderCheck); });

  /* A design that draws itself may not call lumaAfterRender (its luma.js
     should). Whatever happens, a loaded invitation is never left hidden. */
  window.lumaBoot.then(function (data) {
    if (data) setTimeout(show, 2500);
  });
})();
