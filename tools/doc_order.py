"""Pictures in every viewer and person's page run in date order, oldest first; undated ones last (owner, 3 Dec 2026).
usage: python3 doc_order.py storymap.html|wheel.html ...   (stops if a target is missing; safe to run twice)
- StoryMap: openDocs() sorts the list it is given by year, keeping the picture that was tapped.
- Wheel: getImages() sorts a person's records by year (shared-by-family photos still come after)."""
import sys
SM_A = "    window.openDocs = function (list, pos) {\n      docLightbox.list = list; docLightbox.pos = pos || 0;"
SM_B = ("    window.openDocs = function (list, pos) {\n"
        "      // date order, oldest first, undated last; keep the picture that was tapped (doc_order.py)\n"
        "      const yr = (i) => { const d = typeof i === 'number' ? DOCS[i] : i; const y = d && parseInt(d.y, 10); return Number.isFinite(y) ? y : 99999; };\n"
        "      const tapped = list[pos || 0]; list = list.slice().sort((a, b) => yr(a) - yr(b)); pos = Math.max(0, list.indexOf(tapped));\n"
        "      docLightbox.list = list; docLightbox.pos = pos || 0;")
WH_A = "      return all.filter(im => !im.shared).concat(all.filter(im => im.shared));"
WH_B = ("      // date order, oldest first, undated last (doc_order.py)\n"
        "      const yr = (im) => { const y = parseInt(im.year, 10); return Number.isFinite(y) ? y : 99999; };\n"
        "      const byYear = (a, b) => yr(a) - yr(b);\n"
        "      return all.filter(im => !im.shared).sort(byYear).concat(all.filter(im => im.shared).sort(byYear));")
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    if 'doc_order.py' in s: print('already', p); continue
    a, b = (SM_A, SM_B) if 'window.openDocs = function' in s else (WH_A, WH_B)
    if s.count(a) != 1: sys.exit('doc_order.py: target not found in ' + p)
    open(p, 'w', encoding='utf-8').write(s.replace(a, b)); print('ok', p)
