/* Highlight on every picture viewer (Halley, 25 Dec 2026: "highlight the related context in the image ... sitewide on
   image carousels"). This file serves the Wheel and StoryMap viewers (#lb-img, #lightbox-img); Stories and finds and
   Solve a mystery use their own Highlight button with the same boxes. A box comes from the Newspapers name boxes, or
   else from the master sheet's Highlight_Box (ff-highlight-boxes.js). The button keeps its place in the button row;
   a picture with nothing marked leaves the slot empty. Built by tools/highlight_boxes_25dec.py; do not edit by hand. */
(function () {
  var on = false;
  try { on = sessionStorage.getItem('ff-hl') === '1'; } catch (e) {}
  var css = document.createElement('style');
  css.textContent = '.ff-hl-layer{position:absolute;pointer-events:none;z-index:5}.ff-hl-layer[hidden]{display:none}' +
    '.ff-hl-layer i{position:absolute;background:rgba(250,214,46,.45);mix-blend-mode:multiply;border-radius:2px;box-shadow:0 0 0 2px rgba(250,214,46,.45)}' +
    '.ff-hl-btn[aria-pressed="true"]{background:#351f38!important;border-color:#351f38!important;color:#fff!important}.ff-hl-btn:disabled{visibility:hidden}' +
    '@media (forced-colors:active){.ff-hl-layer i{background:none;outline:3px solid Highlight}}';
  document.head.appendChild(css);
  function base(s) { s = String(s || '').split('?')[0].split('#')[0]; try { s = decodeURIComponent(s); } catch (e) {} return s.slice(s.lastIndexOf('/') + 1); }
  function boxesFor(img) {
    var b = base(img.getAttribute('src')), P = (window.FF_PAPER_TEXT || {}).boxes || {}, H = window.FF_HL_BOXES || {};
    var stem = b.replace(/\.[a-z0-9]+$/i, ''), keys = [b].concat(['.jpg', '.png', '.jpeg', '.webp'].map(function (e) { return stem + e; }));   // the Wheel shows web/….jpg copies of .png scans
    for (var i = 0; i < keys.length; i++) if (P[keys[i]] && P[keys[i]].length) return P[keys[i]];
    for (i = 0; i < keys.length; i++) if (H[keys[i]]) return [H[keys[i]]];
    return [];
  }
  var SVG = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h7M14.5 4.5l5 5L10 19H5v-5z"/></svg>';
  var all = [];
  function setup(img) {
    if (img.getAttribute('data-ff-hl')) return;
    img.setAttribute('data-ff-hl', '1');
    var modal = img.closest('#photo-lightbox, #lightbox-modal, [role="dialog"]') || img.parentElement;
    var zoom = document.querySelector('.zoom-btn[data-zoom-for="' + img.id + '"]'), row = zoom ? zoom.parentNode : modal && modal.querySelector('.viewer-row');
    if (!row) return;
    var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'zoom-btn ff-hl-btn'; btn.setAttribute('aria-pressed', 'false');
    btn.title = 'Highlight our family on this record'; btn.innerHTML = SVG + ' Highlight';
    var src = document.getElementById(img.id === 'lb-img' ? 'lb-src-btn' : 'lightbox-src-btn');   // before Source, as on the other Wheels
    if (src && src.parentNode === row) row.insertBefore(btn, src); else row.insertBefore(btn, row.firstElementChild);
    var layer = document.createElement('div'); layer.className = 'ff-hl-layer'; layer.hidden = true; layer.setAttribute('aria-hidden', 'true');
    var drawn = '';
    function place() {
      var bx = boxesFor(img);
      btn.style.visibility = bx.length ? '' : 'hidden'; btn.disabled = !bx.length; btn.setAttribute('aria-pressed', String(!!(on && bx.length)));
      var host = img.offsetParent;
      if (!(on && bx.length && host && img.complete && img.naturalWidth)) { layer.hidden = true; return; }
      if (layer.parentNode !== host) host.appendChild(layer);
      var r = img.getBoundingClientRect(), cs = getComputedStyle(img), n = function (k) { return parseFloat(cs[k]) || 0; };
      var x0 = r.left + n('borderLeftWidth') + n('paddingLeft'), y0 = r.top + n('borderTopWidth') + n('paddingTop');
      var w0 = r.width - n('borderLeftWidth') - n('paddingLeft') - n('borderRightWidth') - n('paddingRight');
      var h0 = r.height - n('borderTopWidth') - n('paddingTop') - n('borderBottomWidth') - n('paddingBottom'), w = w0, h = h0;
      if (cs.objectFit === 'contain' || cs.objectFit === 'scale-down') {
        var s = Math.min(w0 / img.naturalWidth, h0 / img.naturalHeight); if (cs.objectFit === 'scale-down') s = Math.min(s, 1);
        w = img.naturalWidth * s; h = img.naturalHeight * s; x0 += (w0 - w) / 2; y0 += (h0 - h) / 2;
      }
      var hr = host.getBoundingClientRect();
      layer.style.left = (x0 - hr.left - host.clientLeft + host.scrollLeft) + 'px'; layer.style.top = (y0 - hr.top - host.clientTop + host.scrollTop) + 'px';
      layer.style.width = w + 'px'; layer.style.height = h + 'px';
      var key = JSON.stringify(bx);
      if (key !== drawn) { drawn = key; layer.innerHTML = bx.map(function (b) { return '<i style="left:' + (b[0] * 100) + '%;top:' + (b[1] * 100) + '%;width:' + (b[2] * 100) + '%;height:' + (b[3] * 100) + '%"></i>'; }).join(''); }
      layer.hidden = false;
    }
    btn.addEventListener('click', function () { on = !on; try { sessionStorage.setItem('ff-hl', on ? '1' : '0'); } catch (e) {} all.forEach(function (f) { f(); }); });
    img.addEventListener('load', place);
    new MutationObserver(function () { requestAnimationFrame(place); }).observe(img, { attributes: true, attributeFilter: ['src', 'class', 'style'] });
    new MutationObserver(function () { requestAnimationFrame(place); }).observe(modal, { attributes: true, attributeFilter: ['class', 'style', 'hidden'] });
    if (window.ResizeObserver) new ResizeObserver(function () { place(); }).observe(img);
    all.push(place); place();
  }
  function init() { ['lb-img', 'lightbox-img'].forEach(function (id) { var im = document.getElementById(id); if (im) setup(im); }); }
  window.addEventListener('resize', function () { all.forEach(function (f) { f(); }); });
  document.addEventListener('scroll', function () { all.forEach(function (f) { f(); }); }, true);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
