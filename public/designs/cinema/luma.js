/*
 * The Picture House (Cinema) on Luma. Loaded after design.js.
 *
 * design.js replaces the shared engine's render outright, so the bridge's
 * after-render step (hide what's closed, prefill the guest's name, reveal
 * the page) is called from here. It also fills the stills on the film: a
 * frame the couple hasn't given a photo is left out, never shown empty.
 */
(function () {
  'use strict';
  var STILLS = { storyImgOne: 'storyPhotoOne', storyImgTwo: 'storyPhotoTwo', storyImgTogether: 'storyPhotoTogether' };

  function still(id, url) {
    var img = document.getElementById(id);
    if (!img) return;
    var want = url || 'none';
    if (img.dataset.lumaSrc === want) return;
    img.dataset.lumaSrc = want;
    var fig = img.closest('figure');
    if (fig) fig.hidden = !url;
    if (url) {
      img.onerror = function () { if (fig) fig.hidden = true; };
      img.src = url;
    }
  }

  var render = window.renderInvitationFromData;
  if (typeof render !== 'function') return;
  window.renderInvitationFromData = function () {
    render.apply(this, arguments);
    var d = typeof invitationData === 'object' ? invitationData : {};
    // no reply-by date yet: no "Kindly reply by" with nothing after it
    var by = document.querySelector('#rsvp .by');
    if (by) by.style.display = String(d.rsvpDeadline || '').trim() ? '' : 'none';
    Object.keys(STILLS).forEach(function (id) { still(id, d[STILLS[id]]); });
    if (typeof window.lumaAfterRender === 'function') window.lumaAfterRender(d);
    if (typeof window.pictureHouseReady === 'function') window.pictureHouseReady();
  };
})();
