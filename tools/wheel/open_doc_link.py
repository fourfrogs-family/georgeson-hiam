"""Wheel: open one picture straight in the viewer from a link (Places page round 2, 3 Dec 2026).
    wheel.html?person=P010&doc=FILE            opens Walter's card, then the viewer on that picture
    ...&from=places                            Back (or Esc, or a tap outside) returns to the page the visitor came from
Prev/Next still step through that person's pictures, as they do on the Wheel.
Run from the repo root:  python3 -I tools/wheel/open_doc_link.py wheel.html   (safe to run again; asserts its target)
"""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
if 'id="open-doc-link"' in s:
    sys.exit('Already done in ' + p)
anchor = "      if (wantAhn) { if (isOnWheel(+wantAhn)) selectAncestor(+wantAhn, true); else centreWheelOn(+wantAhn); }\n"
assert s.count(anchor) == 1, 'Wheel boot line not found exactly once; check the page'
add = anchor + """      // id="open-doc-link": ?doc=FILE opens that picture in the viewer; &from=places sends Back to the page before
      const wantDoc = new URLSearchParams(location.search).get('doc');
      if (wantAhn && wantDoc) {
        const docIdx = getImages(ANCESTORS[wantAhn]).findIndex((im) => (im.f || im.url) === wantDoc);
        if (docIdx >= 0) {
          openLightbox(+wantAhn, docIdx);
          const lbm = document.getElementById('lightbox-modal');
          if (new URLSearchParams(location.search).get('from') && history.length > 1) {
            new MutationObserver((r, o) => { if (lbm.classList.contains('hidden')) { o.disconnect(); history.back(); } })
              .observe(lbm, { attributes: true, attributeFilter: ['class'] });
          }
        }
      }
"""
s = s.replace(anchor, add)
open(p, 'w', encoding='utf-8').write(s)
print('open-doc-link added:', p)
