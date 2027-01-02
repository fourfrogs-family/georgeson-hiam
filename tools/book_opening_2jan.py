"""How a book opens on the Bookshelf (Halley, 2 Jan 2027: "Your book, opened quickly"). The same file in all three archives.
Puts book-opening.css and .js on discoveries.html, hands the opening and closing to them, and takes out the old cover, endpaper and riffle.
Run after openbook_pages_31dec.py, then version_tags.py; safe to run again; --check changes nothing.
    python3 -I tools/book_opening_2jan.py [--check]"""
import os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P, CHECK = 'discoveries.html', '--check' in sys.argv
t = was = open(P, encoding='utf-8').read()


def cut(start, end, new, what):
    """Replaces from start up to (not including) end, once."""
    global t
    if t.count(start) != 1: sys.exit('book_opening_2jan: FAIL, %d places for %s' % (t.count(start), what))
    a = t.index(start); b = t.index(end, a + len(start)); t = t[:a] + new + t[b:]


if 'book-opening.js' not in t:
    at = t.index('</head>')
    t = t[:at] + '<link rel="stylesheet" href="book-opening.css">\n<script src="book-opening.js"></script>\n' + t[at:]
    OUT = re.search(r"b = (document\.querySelector\('\.book\.out[^)]*\))", t).group(1)
    cut('  function closeBook(refocus) {', '  // Soft blurred pages', """  // BOOK-OPENING-2JAN: book-opening.js draws a book coming off the shelf and going back; this says which book and when.
  // The reader's own "put it back" plays the way back; a change of page or the next book simply takes the old one away.
  function closeBook(refocus) {
    FF_BOOK.stop();
    var old = document.querySelector('.openbook'), b = %s, stage = document.getElementById('bookstage');
    function away() { if (old) old.remove(); if (stage) { stage.hidden = true; stage.inert = false; stage.classList.remove('putback'); } if (b) b.classList.remove('out'); }
    document.body.classList.remove('reading');
    shelf.open = -1;
    if (b) { b.setAttribute('aria-expanded', 'false'); if (refocus) b.focus(); }
    if (refocus && old && b && old.bko && FF_BOOK.can()) { stage.inert = true; stage.classList.add('putback'); FF_BOOK.close(stage, old, b, away); }
    else away();
  }
""" % OUT, 'closeBook')
    cut("  // On a computer the left half of the spread opens only behind", '  /*OPENBOOK-FLOW-JS*/', '', 'followCover')
    cut("    // A cloth-bound cover: spine on the left", "      '<div class=\"page\"><h3", "    el.innerHTML =\n", 'the cover')
    cut("    // The book comes off the shelf: it flies", "    var stage = document.getElementById('bookstage');\n    if (!stage)", "    // Stepping to the next book, a resize, or \"reduce motion\" skips the opening and just shows the open book.\n", 'the note on the flight')
    cut("    var still = quiet || shelf.stepping", "    if (!quiet) el.querySelector('h3').focus(", """    el.classList.add('opened'); FF_BOOK.dress(el, btn, x);
    if (!quiet && !shelf.stepping && FF_BOOK.can()) FF_BOOK.open(stage, el, btn);
""", 'the old opening')
    # the styles of the old cover, endpaper, riffle and flight
    OLD = re.compile(r'\.(cover|cv-[a-z]+|flyleaf|riffling|closedbk|settle)\b|\.openbook\.fly\b|\.pgturn\.riff\.keep\b')
    def prune(m):
        def rule(r):
            sels = re.sub(r'/\*.*?\*/', '', r.group(1), flags=re.S)
            if not OLD.search(sels): return r.group(0)
            keep = [s for s in sels.split(',') if not OLD.search(s)]
            return (','.join(keep).strip() + r.group(2)) if keep else ''
        css = m.group(2)
        css = re.sub(r'((?:/\*(?:(?!\*/).)*\*/|[^{}@/]|/(?!\*))*)(\{[^{}]*\})[ \t]*(?:/\*[^\n]*\*/)?', lambda r: rule(r) if OLD.search(re.sub(r'/\*.*?\*/', '', r.group(1), flags=re.S)) else r.group(0), css, flags=re.S)
        css = re.sub(r'@media[^{}]*\{\s*\}', '', css)
        return m.group(1) + css + m.group(3)
    t = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: prune(m) if OLD.search(m.group(2)) else m.group(0), t, flags=re.S)
    for a, b in ((r'  /\* The cover: cloth with a faint weave.*?\*/\n', ''), (r"  /\* computer: the cover is the right-hand page's size[^\n]*\*/\n", ''), (r'\n[ \t]*\n(?=[ \t]*/\* Page turn when)', '\n')): t = re.sub(a, b, t, flags=re.S)
if t != was:
    if CHECK: sys.exit('book_opening_2jan: out of date: ' + P)
    open(P, 'w', encoding='utf-8').write(t)
print('book_opening_2jan: ok' + (', wrote ' + P if t != was else ''))
