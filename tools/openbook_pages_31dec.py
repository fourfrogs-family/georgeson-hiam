"""The open book's pages (Halley, 31 Dec 2026: "needs better padding . formating / layout"). The same file in both family archives.
Pictures are drawn by bookshelf-spines.js, a missing date is left out instead of shown as a headline, and a story whose own words give
its year carries that year. Run after bookshelf_spines_31dec.py, then version_tags.py; safe to run again; --check changes nothing.
    python3 -I tools/openbook_pages_31dec.py [--check]"""
import os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK, bad, stale = '--check' in sys.argv, [], []


def work(path, swaps):
    t = was = open(path, encoding='utf-8').read()
    for old, new, where in swaps:
        if new in t: continue
        if t.count(old) != 1: bad.append('%s: %d places for %s' % (path, t.count(old), where)); continue
        t = t.replace(old, new)
    if t != was:
        stale.append(path)
        if not CHECK and not bad: open(path, 'w', encoding='utf-8').write(t)


t = open('discoveries.html', encoding='utf-8').read()
Y = "esc(x.y || 'Date not recorded')" if "<small>' + esc(x.y || 'Date" in t else 'esc(x.y)'   # the two archives word it differently
m = re.search(r"\(x\.f && x\.f\.length \? '<div class=\"pic\">' \+ x\.f\.map\(.*?\.join\('<br>'\) \+ '</div></div>'", t, re.S)
work('discoveries.html', [
    (m.group(0) if m else '\0', "(x.f && x.f.length ? FF_SPINES.pictures(x.f, esc, src)", 'the picture page'),
    ("<small>' + " + Y + " + ' &middot; ' + esc(BRNAME[x.b]) + '</small>", "<small>' + (x.y ? esc(x.y) + ' &middot; ' : '') + esc(BRNAME[x.b]) + '</small>", 'the cover'),
    ("<div class=\"pfoot k\">' + " + Y + " + ' &middot; ' + esc(BRNAME[x.b])", "<div class=\"pfoot k\">' + (x.y ? esc(x.y) + ' &middot; ' : '') + esc(BRNAME[x.b])", 'the date line'),
    ("'<div class=\"pic blank\"><div class=\"by\">' + " + Y + " + '</div><p>", "'<div class=\"pic blank' + (x.y ? '\"><div class=\"by\">' + esc(x.y) + '</div>' : ' noyear\">') + '<p>", 'the page with no picture'),
    ("    if (imgs.length && pic.offsetHeight > avail + 1) {   // the picture shrinks", "    if (pic.querySelector('.opx')) FF_SPINES.fit(pic, avail);\n    else if (imgs.length && pic.offsetHeight > avail + 1) {   // the picture shrinks", 'the picture size'),
    ("  function bookFlowRun(el) {\n", "  function bookFlowRun(el, snug) {\n    el.classList.toggle('snug', !!snug);\n", 'the long story, start'),
    ("    el.classList.remove('measuring');\n    Array", "    if (!snug && pic.offsetHeight > avail) return bookFlowRun(el, true);   // a very long story is set a little closer, so its button keeps its place\n    el.classList.remove('measuring');\n    FF_SPINES.keep(pic, avail);\n    Array", 'the long story, end')])
# The year is in each story's own text or its picture's date. Stories that give no year stay without one.
YEARS = {'A passport and a receipt for the Suevia': 1875, 'The field called Babka and a separate loan': 1870, 'Certificates carried from Moravia': 1875, 'News from home reached St. Paul': 1889}
d = open('discoveries-data.js', encoding='utf-8').read()
work('discoveries-data.js', [('{"y":0,"t":"%s"' % k, '{"y":%d,"t":"%s"' % (y, k), k) for k, y in YEARS.items() if '"t":"%s"' % k in d])
if bad: sys.exit('\n'.join(['openbook_pages_31dec: FAIL'] + bad))
if stale and CHECK: sys.exit('openbook_pages_31dec: out of date: ' + ', '.join(stale))
print('openbook_pages_31dec: ok' + (', wrote ' + ', '.join(stale) if stale else ''))
