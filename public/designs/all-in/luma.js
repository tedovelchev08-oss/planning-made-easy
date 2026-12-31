/*
 * All In on Luma. Loaded after design.js.
 *
 * design.js replaces the shared engine's render outright, so the bridge's
 * after-render step (hide what's closed, prefill the guest's name, reveal
 * the page) is called from here. The Ace is the couple's photo; without a
 * real one there is no Ace, never a tile of initials.
 */
(function () {
  'use strict';
  var render = window.renderInvitationFromData;
  if (typeof render !== 'function') return;
  window.renderInvitationFromData = function () {
    render.apply(this, arguments);
    var d = typeof invitationData === 'object' ? invitationData : {};
    var photo = typeof d.heroPhoto === 'string' && /^(https:|blob:)/.test(d.heroPhoto) ? d.heroPhoto : '';
    var img = document.getElementById('storyImg');
    document.getElementById('aceFig').hidden = !photo;
    if (photo && img.getAttribute('src') !== photo) img.setAttribute('src', photo);
    if (typeof window.lumaAfterRender === 'function') window.lumaAfterRender(d);
    if (typeof window.allInReady === 'function') window.allInReady();
  };
})();
