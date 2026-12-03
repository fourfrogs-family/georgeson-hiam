"""Photo vs document counts on a StoryMap page (handoff-steady-viewer-and-photo-counts.md): "1 photo from here", "2 photos and 3 documents". Safe to run once per page.
Usage: python3 -I photo_counts.py IN.html OUT.html"""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
HELPER = """    // Photos are portraits, family photos and gravestones; everything else is a document.
    const PHOTO_KINDS = ['Portrait', 'Family Photo', 'Gravestone'];
    window.docWords = function (list) {
      let ph = 0, dc = 0;
      list.forEach((i) => { const d = typeof i === 'number' ? DOCS[i] : i; if (d && PHOTO_KINDS.includes(d.k)) ph++; else dc++; });
      const w = (n, one, many) => n + ' ' + (n === 1 ? one : many);
      if (!dc) return w(ph, 'photo', 'photos');
      if (!ph) return w(dc, 'document', 'documents');
      return w(ph, 'photo', 'photos') + ' and ' + w(dc, 'document', 'documents');
    };
"""
swaps = [
 ("    window.openDocs = function (list, pos) {", HELPER + "    window.openDocs = function (list, pos) {"),
 ("${list.length} ${list.length === 1 ? 'document' : 'documents'} from here", "${docWords(list)} from here"),
 ("docsBtn.textContent = `${n} ${n === 1 ? 'document' : 'documents'}`;", "docsBtn.textContent = docWords(lineDocList());"),
 ("docBadge.textContent = `${allDocs.size} ${allDocs.size === 1 ? 'document' : 'documents'} \\u2192`;",
  "docBadge.textContent = `${allDocs.size ? docWords([...allDocs]) : '0 documents'} \\u2192`;"),
]
for a, b in swaps:
    assert s.count(a) == 1, ('target not found once', a[:60], s.count(a))
    s = s.replace(a, b)
open(out, 'w', encoding='utf-8').write(s)
print('ok', out)
