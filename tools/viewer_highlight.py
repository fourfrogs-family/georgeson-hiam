"""Highlight button in the picture viewers (rules §3; the image chat's handoff of 2 Dec, built 4 Dec 2026).

The record files stay plain scans. A record with a Highlight_Box (the `hb` field the viewer data already
carries from the master sheet: x, y, width, height as fractions of the image) gets a "Highlight" button,
last in the viewer's button row after Zoom in. Off when the viewer opens; on lays a translucent yellow
band over the family's lines. The choice holds while the visitor steps through pictures, for the visit.
The band sits inside the zoom box and follows the picture at any zoom. On a record without a box the
button keeps its place but is hidden, so nothing in the row moves from one picture to the next.

Run from the repo root: python3 -I tools/viewer_highlight.py wheel.html storymap.html [...]
Safe to run twice (replaces its own block).
"""
import re
import sys

BLOCK = r'''<style id="hl-css">
  .hl-band { position: absolute; z-index: 2; pointer-events: none; background: rgba(255, 221, 0, .32); mix-blend-mode: multiply; outline: 2px solid rgba(214, 170, 0, .85); border-radius: 2px; }
  .hl-btn[aria-pressed="true"] { background: #351f38 !important; border-color: #351f38 !important; color: #fff !important; }
  .hl-btn.hl-none { visibility: hidden; }
  .hl-btn { margin-left: auto; }   /* if the row wraps on a phone, Highlight stays at the right, under Zoom in */
  .zoom-btn[data-zoom-for] + .hl-btn { margin-left: 0; }
  @media (max-width: 640px) { .zoom-btn[data-zoom-for] + .hl-btn { margin-left: auto; } }
</style>
<script id="hl-js">
/* Highlight button (rules §3). tools/viewer_highlight.py */
(function () {
  const KEY = 'ff-highlight';
  let on = false; try { on = sessionStorage.getItem(KEY) === '1'; } catch (e) {}
  function item(img) {
    try { if (img.id === 'lb-img' && typeof state !== 'undefined' && state.lightboxImages) return state.lightboxImages[state.lightboxIndex]; } catch (e) {}
    try { if (img.id === 'lightbox-img' && typeof docLightbox !== 'undefined') { const raw = docLightbox.list[docLightbox.pos]; return typeof raw === 'number' ? DOCS[raw] : raw; } } catch (e) {}
    return null;
  }
  function boxFor(img) { const it = item(img); return it && Array.isArray(it.hb) && it.hb.length === 4 ? it.hb : null; }
  function place(img) {
    const zb = img.closest('.zoom-box'); if (!zb) return;
    let band = zb.querySelector('.hl-band');
    const hb = boxFor(img), btn = document.querySelector('.hl-btn[data-hl-for="' + img.id + '"]');
    if (btn) { btn.classList.toggle('hl-none', !hb); btn.setAttribute('aria-pressed', String(on && !!hb)); btn.tabIndex = hb ? 0 : -1; btn.setAttribute('aria-hidden', hb ? 'false' : 'true'); }
    if (!hb || !on || !img.naturalWidth || !img.offsetWidth) { if (band) band.style.display = 'none'; return; }
    if (!band) { band = document.createElement('div'); band.className = 'hl-band'; zb.appendChild(band); }
    // where the picture is drawn inside its element (object-fit: contain, with padding)
    const cs = getComputedStyle(img), ir = img.getBoundingClientRect(), zr = zb.getBoundingClientRect();
    const sc = img.offsetWidth ? ir.width / img.offsetWidth : 1;   // the picture may be scaled by a transform when zoomed
    const pl = parseFloat(cs.paddingLeft) || 0, pt = parseFloat(cs.paddingTop) || 0, bl = parseFloat(cs.borderLeftWidth) || 0, bt = parseFloat(cs.borderTopWidth) || 0;
    const cw = (img.clientWidth - pl - (parseFloat(cs.paddingRight) || 0)) * sc, ch = (img.clientHeight - pt - (parseFloat(cs.paddingBottom) || 0)) * sc;
    const k = Math.min(cw / img.naturalWidth, ch / img.naturalHeight), w = img.naturalWidth * k, h = img.naturalHeight * k;
    const left = ir.left - zr.left + zb.scrollLeft - zb.clientLeft + (bl + pl) * sc + (cw - w) / 2;
    const top = ir.top - zr.top + zb.scrollTop - zb.clientTop + (bt + pt) * sc + (ch - h) / 2;
    const [x, y, bw, bh] = hb;
    Object.assign(band.style, { display: 'block', left: (left + x * w) + 'px', top: (top + y * h) + 'px', width: (bw * w) + 'px', height: (bh * h) + 'px' });
  }
  function setup(imgId) {
    const img = document.getElementById(imgId), zoom = document.querySelector('.zoom-btn[data-zoom-for="' + imgId + '"]');
    if (!img || !zoom || document.querySelector('.hl-btn[data-hl-for="' + imgId + '"]')) return;
    const b = document.createElement('button'); b.type = 'button'; b.className = 'zoom-btn hl-btn hl-none'; b.dataset.hlFor = imgId;
    b.setAttribute('aria-pressed', 'false'); b.title = 'Highlight our family on this record';
    b.innerHTML = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 11l-5 5v4h4l5-5"/><path d="M14.5 5.5l4 4L11 17l-4-4z"/><path d="M15 21h6"/></svg>Highlight';
    // second in the row, after Read the text (viewer_row_order.py, 4 Dec 2026)
    const srcBtn = document.getElementById(imgId === 'lb-img' ? 'lb-src-btn' : 'lightbox-src-btn');
    if (srcBtn && srcBtn.parentNode === zoom.parentNode) srcBtn.insertAdjacentElement('beforebegin', b);
    else zoom.insertAdjacentElement('afterend', b);
    b.addEventListener('click', (e) => { e.stopPropagation(); on = !on; try { sessionStorage.setItem(KEY, on ? '1' : '0'); } catch (er) {} place(img); });
    img.addEventListener('load', () => requestAnimationFrame(() => place(img)));
    new MutationObserver(() => requestAnimationFrame(() => place(img))).observe(img, { attributes: true, attributeFilter: ['src', 'class', 'style'] });
    if (window.ResizeObserver) new ResizeObserver(() => place(img)).observe(img);
    window.addEventListener('resize', () => place(img));
    place(img);
  }
  function init() { ['lb-img', 'lightbox-img'].forEach(setup); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
</script>
'''

for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<style id="hl-css">.*?</script>\n', '', s, flags=re.S)
    assert s.count('</body>') == 1, p
    assert 'data-zoom-for=' in s, p + ': no viewer zoom button'
    s = s.replace('</body>', BLOCK + '</body>')
    open(p, 'w', encoding='utf-8').write(s)
    print(p, 'highlight button added')
