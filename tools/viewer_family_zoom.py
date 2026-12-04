"""Picture viewer, phone: a wide record (a census page) opens already zoomed onto the family's own lines.

Page QC 3 Dec 2026, H10.8 (Halley: "Open zoomed to the family"). The box is the master sheet's Images tab
"Highlight_Box" column (x, y, width, height as fractions of the picture). On a phone, when a picture is wider than
it is tall (more than 1.25 to 1) and has a box, the viewer opens zoomed so the box fills the screen's width, scrolled
to it. "Fit to window" shows the whole page as before. Computers and tall pictures are unchanged.

    python3 -I tools/viewer_family_zoom.py SHEET_EXPORT page.html [page.html ...]

SHEET_EXPORT is the sheet as downloaded (an .xlsx, or the text export with "## Sheet name:" blocks). It is read
only and never goes in the repo (it lists living people). Pictures are matched by file name (NFC). Safe to run
again: it refreshes the boxes and adds the code once.
"""
import sys, json, re, csv, io, unicodedata
nfc = lambda t: unicodedata.normalize('NFC', t or '')

def images_rows(path):
    if path.endswith('.xlsx'):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        rows = [['' if v is None else str(v) for v in r] for r in wb['Images'].iter_rows(values_only=True)]
    else:
        t = open(path, encoding='utf-8').read()
        parts = re.split(r'^## Sheet name: (.*)$', t, flags=re.M)
        tabs = {parts[i].strip(): parts[i + 1] for i in range(1, len(parts), 2)}
        rows = list(csv.reader(io.StringIO(tabs['Images'].strip('\n'))))
    h = rows[0]; return [dict(zip(h, r + [''] * (len(h) - len(r)))) for r in rows[1:]]

BOX = {}
for r in images_rows(sys.argv[1]):
    b = (r.get('Highlight_Box') or '').strip()
    if not b: continue
    try:
        x, y, w, hh = [float(v) for v in b.split(',')]
        assert 0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 and 0 < hh <= 1
    except Exception:
        print('  skipped a box that is not four fractions:', r.get('File name'), b); continue
    BOX[nfc(r['File name'])] = [round(x, 4), round(y, 4), round(w, 4), round(hh, 4)]
print('boxes in the sheet:', len(BOX))

CSS = '''<style id="family-zoom-css">
  /* Phone: a wide record opens zoomed onto the family's own lines (tools/viewer_family_zoom.py) */
  .zoomable.is-zoomed.zoom-family { width: var(--zf, 240%) !important; }
</style>
'''
JS = '''<script id="family-zoom-js">
/* Phone: a wide record with a Highlight_Box opens zoomed so the family's lines fill the width (page QC, 3 Dec 2026).
   "Fit to window" shows the whole page. tools/viewer_family_zoom.py */
(function () {
  function current(img) {
    try { if (img.id === 'lb-img' && typeof state !== 'undefined' && state.lightboxImages) return state.lightboxImages[state.lightboxIndex]; } catch (e) {}
    try { if (img.id === 'lightbox-img' && typeof docLightbox !== 'undefined') { const raw = docLightbox.list[docLightbox.pos]; return typeof raw === 'number' ? DOCS[raw] : raw; } } catch (e) {}
    return null;
  }
  document.addEventListener('load', function (e) {
    const img = e.target;
    if (!img || (img.id !== 'lb-img' && img.id !== 'lightbox-img')) return;
    if (window.innerWidth > 640) return;
    const it = current(img); if (!it || !it.hb) return;
    const key = it.f || it.url || it.u || '';
    if (img.dataset.zfDone === key) return;            // once per picture (the full scan loading later doesn't re-zoom)
    if (!img.naturalWidth || img.naturalWidth / img.naturalHeight <= 1.25) return;   // wide pages only
    img.dataset.zfDone = key;
    const [x, y, w, h] = it.hb;
    img.style.setProperty('--zf', Math.max(140, Math.min(480, 95 / w)) + '%');
    img.classList.add('zoom-family');
    setDocZoom(img.id, true);
    const box = img.closest('.zoom-box');
    requestAnimationFrame(() => requestAnimationFrame(() => {
      box.scrollLeft = img.offsetWidth * (x + w / 2) - box.clientWidth / 2;
      box.scrollTop = img.offsetHeight * (y + h / 2) - box.clientHeight / 2;
    }));
  }, true);
  // Back to normal when the visitor fits the picture or moves to another one
  const fit = new MutationObserver(function (ms) {
    ms.forEach(function (m) { const img = m.target; if (img.classList.contains('zoom-family') && !img.classList.contains('is-zoomed')) img.classList.remove('zoom-family'); });
  });
  ['lb-img', 'lightbox-img'].forEach(function (id) { const im = document.getElementById(id); if (im) fit.observe(im, { attributes: true, attributeFilter: ['class'] }); });
  document.addEventListener('click', function (e) {
    const b = e.target.closest && e.target.closest('#lb-next, #lb-prev, #photo-lightbox [aria-label="Next"], #photo-lightbox [aria-label="Previous"], #lb-close, #lightbox-close-btn');
    if (b) ['lb-img', 'lightbox-img'].forEach(function (id) { const im = document.getElementById(id); if (im) delete im.dataset.zfDone; });
  }, true);
})();
</script>
'''

for p in sys.argv[2:]:
    s = open(p, encoding='utf-8').read(); n = 0
    if 'const DOCS = ' in s:
        i = s.find('const DOCS = '); a = s.find('[', i); arr, end = json.JSONDecoder().raw_decode(s, a)
        for d in arr:
            d.pop('hb', None); b = BOX.get(nfc(d.get('f', '')))
            if b: d['hb'] = b; n += 1
        s = s[:a] + json.dumps(arr, ensure_ascii=False) + s[end:]
    elif 'const ANCESTORS = ' in s:
        i = s.find('const ANCESTORS = '); a = s.find('{', i); obj, end = json.JSONDecoder().raw_decode(s, a)
        for person in obj.values():
            if not isinstance(person, dict): continue
            for im in person.get('images', []) or []:
                im.pop('hb', None); b = BOX.get(nfc(im.get('f') or str(im.get('url', '')).split('/')[-1]))
                if b: im['hb'] = b; n += 1
        s = s[:a] + json.dumps(obj, ensure_ascii=False) + s[end:]
        i = s.find('const SRC = '); a = s.find('{', i); obj, end = json.JSONDecoder().raw_decode(s, a)
        for im in obj.values():
            im.pop('hb', None); b = BOX.get(nfc(im.get('f', '')))
            if b: im['hb'] = b; n += 1
        s = s[:a] + json.dumps(obj, ensure_ascii=False) + s[end:]
    else:
        sys.exit('not a StoryMap or Wheel page: ' + p)
    assert 'function setDocZoom(' in s, p + ': setDocZoom missing'
    if 'id="family-zoom-css"' not in s: s = s.replace('</head>', CSS + '</head>', 1)
    if 'id="family-zoom-js"' not in s:
        k = s.rfind('</body>'); s = s[:k] + JS + s[k:]
    open(p, 'w', encoding='utf-8').write(s); print('ok', p, '- pictures with a box:', n)
