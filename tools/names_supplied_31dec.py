#!/usr/bin/env python3
"""A two-part first name the family has given us stays whole on the Wheel (Council, 31 Dec 2026): with tools/goes_by.json saying
{"first": "Maria Clara", "name": "Maria Clara Santos"}, a small slice shows "Maria Clara", never "Maria". Nothing is guessed: a
name nobody has marked shortens as before.   python3 -I tools/names_supplied_31dec.py [--check]
Same file in every archive. Edits each wheel*.html that names_suffix_31dec.py has done and that has the goes-by code, and the
two scripts that call someone by their first name. Stops if a line it needs is missing. Idempotent. Run after
names_suffix_31dec, before version_tags; then secret_share.py pages. Test: node tools/names_lead_test.js"""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
MARK = 'NAMES-SUPPLIED-31DEC'
AT = "    // The same inside a sentence: with nothing but \"Wm.\" recorded, the whole name.\n"
FN = r'''    // NAMES-SUPPLIED-31DEC: the first name the family gave us, all of it ("Maria Clara"), or '' when nobody has said.
    function ffSupplied(p) { const g = String(p.given || '').trim().replace(/\s+/g, ' '); return p.goesBy && / /.test(g) && (p.goesBy + ' ').startsWith(g + ' ') ? g.replace(/ /g, '\u00A0') : ''; }
    function ffFirstOf(p) { return ffSupplied(p) || ffFirst(p.given || p.name, p.surname); }
'''
WHEEL = [
    (AT, FN + AT),
    ("function ffCalled(p) { const f = ffFirst(p.given || p.name, p.surname);", "function ffCalled(p) { const f = ffFirstOf(p);"),
    ("const w = p.goesBy.split(' '), f = ffFirst(p.goesBy, w[w.length - 1]); return [...new Set([p.goesBy, f + ' ' + w[w.length - 1], f])]; }",
     "const s = ffSupplied(p), w = p.goesBy.split(' '), last = w[w.length - 1], f = s || ffFirst(p.goesBy, last);\n"
     "        const alone = s ? ffFirst(p.given) + s.slice(ffFirst(p.given).length).replace(/\\u00A0/g, ' ') : f;   // \"Maria Clara\" may take two lines; \"Ma. Teresa\" never does\n"
     "        return [...new Set([s ? s + p.goesBy.slice(s.length) : p.goesBy, s && p.goesBy.length === s.length ? '' : f + ' ' + last, alone])].filter(Boolean); }"),
    ("ffFirst(p.goesBy || ffKnownAs(p) || p.given || p.name, p.surname);", "(ffSupplied(p) || ffFirst(p.goesBy || ffKnownAs(p) || p.given || p.name, p.surname));"),
    (".text(truncateLabel(first.length > 14 ? first.split('\\u00A0').pop() : first, 14));", ".text(ffSupplied(p) || truncateLabel(first.length > 14 ? first.split('\\u00A0').pop() : first, 14));"),
    ("ffFirst(q.given, q.surname) + (q.surname", "ffFirstOf(q) + (q.surname"),
    ("(p.given ? ffFirst(p.given, p.surname) : ''), c = {}", "(p.given ? ffFirstOf(p) : ''), c = {}"),
]
OTHER = {
    'wheel-card.js': [("ffCalled({ given: g, name: p.name || g, surname: p.surname })", "ffCalled({ given: g, name: p.name || g, surname: p.surname, goesBy: p.goesBy })")],
    'wheel-patterns.js': [("return typeof ffFirst === 'function' ? ffFirst(g, p.surname) :", "return g && typeof ffFirstOf === 'function' ? ffFirstOf(p) : typeof ffFirst === 'function' ? ffFirst(g, p.surname) :")],
}
changed, bad = [], []


def edit(f, edits):
    s = open(f, encoding='utf-8').read(); o = s
    for a, b in edits:
        if b in s:
            continue
        if s.count(a) != 1:
            bad.append(f'{f}: found {s.count(a)} of {a.strip()[:70]!r}')
        s = s.replace(a, b)
    if s != o:
        changed.append((f, s))


for f in sorted(glob.glob('wheel*.html')):
    t = open(f, encoding='utf-8').read()
    if 'NAMES-SUFFIX-31DEC' in t and 'GOES-BY-25DEC' in t and MARK not in t:
        edit(f, WHEEL)
for f, e in OTHER.items():
    edit(f, e)
if bad:
    sys.exit('not recognised, nothing written: ' + '; '.join(bad))
if not CHECK:
    for f, s in changed:
        open(f, 'w', encoding='utf-8').write(s)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(f for f, _ in changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
