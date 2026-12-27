/* ff-pictures.js: one shared way to show a family picture in a small frame (Design Bible ch 04 §7a, 14 Dec 2026).
   Same file in every archive (georgeson-hiam, harris-ledford-archive, mustermann-vandersample). Written by tools/picture_frames_14dec.py.
   Do not edit by hand: change the tool, then run it in all three archives.

   Rules it carries out (Design Bible 04 §7a "Showing photos and documents"):
     F1 the original is never changed: frames show a preview, one tap opens the whole original;
     F2 a document (record, clipping, letter, typed page) is shown whole, never cropped to fill a frame;
     F3 a photo of people may be cropped only if every face stays in, with room above the heads;
        otherwise it is shown whole;
     F4 nothing is shown bigger than its own pixels (no blurry blow-ups);
     F5 a picture shown whole sits on a warm paper mount in the same frame, so the frame keeps its size;
     F6 the big "featured" seat goes only to a picture sharp enough to fill it (FFPic.big).
   It reads window.FF_FRAMES (picture-frames-data.js): { stem: [width, height, isDocument, faces|0, preview|0, override|0] }. */
(function () {
  'use strict';
  var D = window.FF_FRAMES || {};
  var SEL = '.fr-th img, .fr-sur-box img, .al-pic img, .rc-th img, .fa-cover-pic img, .fa-nthumb img, img[data-ffpic]';
  var BIG = '.fr-feat img';
  var css = document.createElement('style');
  css.id = 'ff-pictures';
  css.textContent =
    /* the picture sits in the middle of the frame and never sets the frame's size (the "fixed" rule) */
    '.ffp-mount { position:relative !important; background:#efe8da; }' +
    '.ffp-mount > img.ffp-whole { position:absolute !important; inset:0 !important; margin:auto !important; width:auto !important; height:auto !important;' +
    ' max-width:calc(100% - 12px) !important; max-height:calc(100% - 12px) !important; object-fit:contain !important; box-shadow:0 1px 3px rgba(42,26,44,.28); background:#fff; }' +
    '.ffp-mount.ffp-sm > img.ffp-whole { max-width:calc(100% - 4px) !important; max-height:calc(100% - 4px) !important; box-shadow:none; }';
  (document.head || document.documentElement).appendChild(css);

  function stem(src) { var b = String(src || '').split('?')[0].split('#')[0]; b = b.slice(b.lastIndexOf('/') + 1); return b.replace(/\.[a-z0-9]+$/i, ''); }
  function get(src) { var r = D[stem(src)]; return r ? { w: r[0], h: r[1], doc: !!r[2], faces: r[3] || null, pv: r[4] || null, ov: r[5] || null } : null; }

  /* Where a photo may be cropped to fill a frame of aspect fa (width / height), as an object-position, or null = show it whole. */
  function cropAt(p, fa, fw, fh) {
    if (p.doc || p.ov === 'whole') return null;
    var ia = p.w / p.h, vw, vh;
    if (ia > fa) { vh = p.h; vw = p.h * fa; } else { vw = p.w; vh = p.w / fa; }
    if (vw < fw * 0.98 || vh < fh * 0.98) return null;                  // F4: the cropped part would be blown up
    if (typeof p.ov === 'string' && p.ov.indexOf('%') > 0) return p.ov;  // a person picked the crop
    var f = p.faces;
    /* a "face" found low in the picture while the largest face is high up is nearly always a hand or a lap: leave it out */
    if (f && f.length > 1) { var hi = f.reduce(function (a, b) { return b[2] * b[3] > a[2] * a[3] ? b : a; }); if (hi[1] + hi[3] / 2 < p.h * 0.45) f = f.filter(function (b) { return b[1] + b[3] / 2 < p.h * 0.6; }); }
    if (!f || !f.length) {                                               // nobody found: crop only a little, from the middle
      return Math.abs(Math.log(ia / fa)) <= Math.log(1.3) ? '50% 35%' : null;
    }
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    f.forEach(function (b) { x0 = Math.min(x0, b[0]); y0 = Math.min(y0, b[1]); x1 = Math.max(x1, b[0] + b[2]); y1 = Math.max(y1, b[1] + b[3]); });
    var top = Math.max(0, y0 - (f[0][3] * 0.6)), bot = Math.min(p.h, y1 + (f[0][3] * 0.25));  // room for hair and chin
    var lft = Math.max(0, x0 - f[0][2] * 0.25), rgt = Math.min(p.w, x1 + f[0][2] * 0.25);
    if (rgt - lft > vw || bot - top > vh) return null;                  // F3: someone would lose their head
    var ox = 0, oy = 0;
    if (p.w > vw) { ox = Math.min(Math.max((lft + rgt) / 2 - vw / 2, 0), p.w - vw); }
    if (p.h > vh) { oy = Math.min(Math.max(top - (vh - (bot - top)) * 0.25, 0), p.h - vh); }  // heads sit in the upper part
    var px = p.w > vw ? Math.round(ox / (p.w - vw) * 100) : 50, py = p.h > vh ? Math.round(oy / (p.h - vh) * 100) : 50;
    return px + '% ' + py + '%';
  }

  /* PAGE-SPEED-27DEC: a small frame keeps its 360 px thumbnail when that is already sharp enough on this screen; the
     bigger preview is fetched only when it is needed, and only once the frame is near the screen. */
  var IO = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (!e.isIntersecting) return; IO.unobserve(e.target); sharp(e.target); });
  }, { rootMargin: '400px 0px' }) : null;
  function sharp(img) { var w = img.getAttribute('data-ffbig'); if (!w) return; img.removeAttribute('data-ffbig'); if (img.getAttribute('src') !== w) img.setAttribute('src', w); }
  function thumbNeed(p, tw, th, at, fw, fh) {   // device pixels wanted per thumbnail pixel (1 or less = the thumbnail is sharp)
    var k = at ? Math.max(fw / tw, fh / th) : Math.min(fw / tw, fh / th, p.w / tw);
    return { css: k, dev: k * (window.devicePixelRatio || 1) };
  }

  function frame(img) {
    var src = img.getAttribute('data-ffsrc') || img.getAttribute('src'), p = get(src);
    if (!p) return;
    var box = img.parentElement, big = img.matches(BIG);
    if (!img.getAttribute('data-ffsrc')) img.setAttribute('data-ffsrc', src);
    var want = big ? (p.pv && p.pv.o ? p.pv.o : src) : (p.pv && p.pv.m ? p.pv.m : src);
    var r = box.getBoundingClientRect(), fw = r.width, fh = r.height;
    if (fw < 2 || fh < 2) { img.setAttribute('data-ffwait', '1'); return; }
    img.removeAttribute('data-ffwait');
    var at = cropAt(p, fw / fh, fw, fh);
    if (at) {
      box.classList.remove('ffp-mount', 'ffp-sm'); img.classList.remove('ffp-whole');
      img.style.objectFit = 'cover'; img.style.objectPosition = at; img.style.maxWidth = ''; img.style.maxHeight = '';
    } else {
      box.classList.add('ffp-mount'); box.classList.toggle('ffp-sm', fw < 120); img.classList.add('ffp-whole');
      img.style.objectFit = ''; img.style.objectPosition = '';
      /* F4: never bigger than its own pixels (CSS px), and never past the mount */
      img.style.setProperty('max-width', 'min(calc(100% - ' + (fw < 120 ? 4 : 12) + 'px), ' + p.w + 'px)', 'important');
      img.style.setProperty('max-height', 'min(calc(100% - ' + (fw < 120 ? 4 : 12) + 'px), ' + p.h + 'px)', 'important');
    }
    if (!want || img.getAttribute('src') === want) return;
    if (!big && /(^|\/)thumbs\//.test(src) && want !== src && !img.hasAttribute('data-ffsmall')) {
      var s = Math.min(1, 360 / Math.max(p.w, p.h)), need = thumbNeed(p, p.w * s, p.h * s, at, fw, fh);
      if (!img.hasAttribute('data-ffchk')) {   // a few thumbnails are smaller than 360 px: those get the preview
        img.setAttribute('data-ffchk', '');
        var chk = function () { if (img.getAttribute('src') === src && img.naturalWidth && Math.max(img.naturalWidth, img.naturalHeight) < Math.max(p.w, p.h) * s * 0.9) { img.setAttribute('data-ffsmall', ''); img.setAttribute('src', want); } };
        if (img.complete && img.naturalWidth) chk(); else img.addEventListener('load', chk);
      }
      if (need.dev <= 1.1) { img.removeAttribute('data-ffbig'); if (IO) IO.unobserve(img); return; }
      if (need.css <= 1 && IO) { img.setAttribute('data-ffbig', want); IO.unobserve(img); IO.observe(img); return; }
    }
    img.removeAttribute('data-ffbig'); img.setAttribute('src', want);
  }
  function apply(root) {
    var list = (root && root.querySelectorAll) ? root.querySelectorAll(SEL) : [];
    for (var i = 0; i < list.length; i++) frame(list[i]);
    if (root && root.matches && root.matches(SEL)) frame(root);
  }
  /* Story cards with no picture: a page with the story's first words, never an empty colour block (F7). Built by the Finds room. */
  window.FFPic = {
    get: get,
    big: function (src, minW, minH) { var p = get(src); if (!p) return true; if (p.ov === 'nofeature') return false; return p.w >= (minW || 520) && p.h >= (minH || 300); },
    apply: apply
  };
  var mo = new MutationObserver(function (ms) {
    for (var i = 0; i < ms.length; i++) { var m = ms[i]; for (var j = 0; j < m.addedNodes.length; j++) if (m.addedNodes[j].nodeType === 1) apply(m.addedNodes[j]); }
  });
  mo.observe(document.documentElement, { childList: true, subtree: true });
  var t = 0;
  function again() { clearTimeout(t); t = setTimeout(function () { apply(document); }, 120); }
  window.addEventListener('resize', again);
  document.addEventListener('DOMContentLoaded', again);
  window.addEventListener('load', again);
  /* frames that were hidden when the picture arrived (a view switched on later) are done once they have a size */
  document.addEventListener('click', function () { setTimeout(function () { var w = document.querySelectorAll('img[data-ffwait]'); for (var i = 0; i < w.length; i++) frame(w[i]); }, 60); }, true);
  if (window.ResizeObserver) { new ResizeObserver(again).observe(document.documentElement); }
})();
