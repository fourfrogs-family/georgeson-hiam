/* ff-heads.js: a picture that fills its frame never loses a head (Halley, 2 Jan 2027: "no bad cropping like this should happen").
   Same file in every archive. Source: tools/ff-heads.js, installed by tools/picture_heads_2jan.py with picture-heads-data.js
   (where the heads are, looked at by eye). A frame that already shows every head is left exactly as it is. Otherwise the picture
   slides inside its frame, just far enough; if the heads can't all fit, the whole picture is shown. The picture itself is never
   changed and the frame never changes size. Finds, the album and Home have their own frames (ff-pictures.js), which use the same marks. */
(function () {
  'use strict';
  var H = window.FF_HEADS || {};
  function heads(im) { var s = im.currentSrc || im.src || ''; s = s.split(/[?#]/)[0]; s = s.slice(s.lastIndexOf('/') + 1).replace(/\.\w+$/, ''); return H.hasOwnProperty(s) ? H[s] : null; }
  // where one side of the picture starts so that a..b (shares of its length) stays inside the frame; null = it can't
  function slide(at, frame, len, a, b, before, after) {
    if (len <= frame + 0.5) return at;
    for (var k = 1; k >= 0; k -= 0.5) {   // first with a little air around the heads, then without
      var lo = Math.max(frame - len, -len * Math.max(0, a - before * k)), hi = Math.min(0, frame - len * Math.min(1, b + after * k));
      if (lo <= hi + 0.5) return Math.min(Math.max(at, lo), hi);
    }
    return null;
  }
  // Less motion gives everything a very short transition, and a place read during one is the old place: none while measuring
  function fit(im) {
    var h = heads(im); if (!h || im.hasAttribute('data-ffsrc') || im.hasAttribute('data-turn')) return;
    var v = im.style.getPropertyValue('transition'), i = im.style.getPropertyPriority('transition');
    im.style.setProperty('transition', 'none', 'important');
    place(im, h); getComputedStyle(im).objectPosition;   // settle before the transition comes back
    if (v) im.style.setProperty('transition', v, i); else im.style.removeProperty('transition');
  }
  function place(im, h) {
    if (im.ffHeads) { im.style.objectPosition = im.ffHeads[0]; im.style.objectFit = im.ffHeads[1]; im.ffHeads = null; }   // start from the page's own choice
    var s = getComputedStyle(im), w = im.clientWidth, t = im.clientHeight; if (s.objectFit !== 'cover' || w < 3 || t < 3) return;
    // the picture's shape is known before it loads, so it is in its place the first time it is seen and never slides afterwards
    var dw = Math.max(w, t * h[4]), dh = dw / h[4], p = s.objectPosition.split(' ');
    var at = function (v, room) { return /%$/.test(v) ? room * parseFloat(v) / 100 : parseFloat(v) || 0; }, x = at(p[0], w - dw), y = at(p[1] || '50%', t - dh);
    var l = h[0] / 100, u = h[1] / 100, r = h[2] / 100, d = h[3] / 100;
    if (x + dw * l >= -0.5 && x + dw * r <= w + 0.5 && y + dh * u >= -0.5 && y + dh * d <= t + 0.5) return;   // every head is already in
    var nx = slide(x, w, dw, l, r, (r - l) * 0.15, (r - l) * 0.15), ny = slide(y, t, dh, u, d, (d - u) * 0.2, (d - u) * 0.1);
    im.ffHeads = [im.style.objectPosition, im.style.objectFit];
    if (nx === null || ny === null) im.style.objectFit = 'contain';
    else im.style.objectPosition = nx.toFixed(1) + 'px ' + ny.toFixed(1) + 'px';
  }
  // again whenever its frame gets a size or changes it: a card that opens, a panel that slides in, Bigger text, a turned phone
  var RO = window.ResizeObserver ? new ResizeObserver(function (es) { es.forEach(function (e) { fit(e.target); }); }) : null;
  function see(n) { if (n.nodeType !== 1) return; var a = n.tagName === 'IMG' ? [n] : n.getElementsByTagName('img'); for (var i = 0; i < a.length; i++) { if (RO) RO.observe(a[i]); fit(a[i]); } }
  new MutationObserver(function (ms) { ms.forEach(function (m) { m.addedNodes.forEach(see); }); }).observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener('load', function (e) { if (e.target && e.target.tagName === 'IMG') fit(e.target); }, true);
  see(document.documentElement);
})();
