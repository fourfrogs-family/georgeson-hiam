#!/usr/bin/env python3
"""A family name is never drawn twice in one label (31 Dec 2026). When a record writes the family name first ("Yamada Hanako",
surname "Yamada"), a small slice offered "Yamada Yamada"; a name written as one word ("山田花子") had its family name added again.
The recorded surname field says which word it is; nothing is guessed from how a name looks. Which name leads is not decided here.
python3 -I tools/names_once_31dec.py [--check]
Same file in every archive. Edits each wheel*.html that names_suffix_31dec.py has done. Stops if a line it needs is missing.
Idempotent. Run after names_supplied_31dec, before version_tags; then secret_share.py pages. Test: node tools/names_lead_test.js"""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
MARK = 'NAMES-ONCE-31DEC'
END = "      const end = si > 0 ? si : words.length - (sur ? 0 : 1); let k = 0;\n"
CALLED = "called = given ? words.slice(0, k + 1).join('\\u00A0') : words.slice(0, Math.max(k, 1)).join(' ');"
FORMS = "glue(words.join(' ')), called && last ? called + ' ' + last : '',"
EDITS = [
    (END, r'''      // NAMES-ONCE-31DEC: the recorded surname already opens the name ("Yamada Hanako") or is inside its one word, so it isn't added again
      const own = String(p.given || '').trim(), opens = si === 0 && own !== sur && (words.join(' ') + ' ').startsWith(sur + ' ' + own);
      const has = opens || (sur && own && words.length === 1 && (words[0] === sur + own || words[0] === own + sur));
''' + END),
    (CALLED, CALLED.replace("called = given ?", "called = opens && !(k && k < end) ? sur : given ?")),
    (FORMS, FORMS.replace("called && last ?", "called && last && !has ?")),
]
changed, bad = [], []
for f in sorted(glob.glob('wheel*.html')):
    s = o = open(f, encoding='utf-8').read()
    if 'NAMES-SUFFIX-31DEC' not in s or MARK in s:
        continue
    for a, b in EDITS:
        if s.count(a) != 1:
            bad.append(f'{f}: found {s.count(a)} of {a.strip()[:70]!r}')
        s = s.replace(a, b)
    changed.append((f, s))
if bad:
    sys.exit('not recognised, nothing written: ' + '; '.join(bad))
if not CHECK:
    for f, s in changed:
        open(f, 'w', encoding='utf-8').write(s)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(f for f, _ in changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
