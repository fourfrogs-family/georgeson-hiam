#!/usr/bin/env python3
"""A short name on the Wheel never ends up as an abbreviation or a title on its own (Halley's yes, 31 Dec 2026).
"Ma. Teresa Santos Reyes" (Ma. is short for Maria) used to shrink to "Ma."; now it goes "Ma. Teresa Reyes", "Teresa Reyes",
"Ma. Teresa", "Teresa". The same for "Wm.", "J. R." and "Sir". Every other name keeps the forms it had.
   python3 -I tools/names_lead_31dec.py [--check]
Same file in every archive. Edits each wheel*.html drawn by known_as_30dec.py, and the lines elsewhere that call someone by
their first word. Stops if a line it needs is missing. Idempotent. Run after known_as_30dec and share_wheels_30dec, before
version_tags; then secret_share.py pages, then version_tags. Test: node tools/names_lead_test.js"""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
MARK = 'NAMES-LEAD-31DEC'
NICK = "    const FF_NICK = {"
RULE = r'''    // NAMES-LEAD-31DEC: a word that never stands alone as someone's name: an initial, a shortened name ("Ma." for Maria, "Wm.") or
    // "Sir". It stays with the name after it, joined by a space that doesn't break, so the two also share a line.
    const FF_LEAD = /^(?:\p{L}|\p{L}[\p{L}.]*[.ªº]|Ma|Wm|Chas|Geo|Jas|Thos|Robt|Saml|Benj|Eliz|Md|Mohd|Sir|Dame|Lord|Lady)$/u;
    function ffLeads(w) { return FF_LEAD.test(w) || FF_TITLE.test(w); }
    // The name to call someone by: the first word, with what leads up to it ("Ma. Teresa"). sur = where the surname starts.
    function ffFirst(text, sur) {
      const w = String(text || '').trim().split(/\s+/), s = String(sur || '').trim().split(' ')[0]; let k = 0;
      while (k < w.length - 1 && ffLeads(w[k]) && w[k + 1] !== s) k++;
      return w.slice(0, k + 1).join('\u00A0');
    }
    // The same inside a sentence: with nothing but "Wm." recorded, the whole name.
    function ffCalled(p) { const f = ffFirst(p.given || p.name, p.surname); return ffLeads(f.split('\u00A0').pop()) ? p.name : f; }
'''
GOES = "if (p.goesBy) { const w = p.goesBy.split(' '); return [...new Set([p.goesBy, w[0] + ' ' + w[w.length - 1], w[0]])]; }"
GOES_NEW = "if (p.goesBy) { const w = p.goesBy.split(' '), f = ffFirst(p.goesBy, w[w.length - 1]); return [...new Set([p.goesBy, f + ' ' + w[w.length - 1], f])]; }"
OUT = "      const out = [raw.split(' ').filter((w) => !FF_TITLE.test(w)).join(' ')];\n"
OUT_NEW = r'''      // NAMES-LEAD-31DEC: "Ma. Teresa" is one name; only "Ma." recorded before the surname leaves the surname to stand alone
      const end = si > 0 ? si : words.length - (sur ? 0 : 1); let k = 0;
      while (k < end && FF_LEAD.test(words[k])) k++;
      const given = k && k < end ? words[k] : '', called = given ? words.slice(0, k + 1).join('\u00A0') : words.slice(0, Math.max(k, 1)).join(' ');
      const glue = (t) => (given ? t.replace(words.slice(0, k + 1).join(' '), called) : t);
      const out = [glue(raw.split(' ').filter((w) => !FF_TITLE.test(w)).join(' '))];
'''
WHEEL = [
    (NICK, RULE + NICK, True),
    (GOES, GOES_NEW, False),   # the share pages have no goes-by code
    ("      const first = words[0] || '', sur = String(p.surname || '').trim();\n", "      const sur = String(p.surname || '').trim();\n", True),
    (OUT, OUT_NEW, True),
    ("      out.push(words.join(' '));\n      if (first && last) out.push(first + ' ' + last);\n",
     "      out.push(glue(words.join(' ')));\n      if (called && last) out.push(called + ' ' + last);\n      if (given && last) out.push(given + ' ' + last);\n", True),
    ("      out.push(first);\n      return [...new Set(", "      if (k && !given) out.push(last || called); else out.push(called, given);\n      return [...new Set(", True),
    ("(p.goesBy || ffKnownAs(p) || p.given || p.name || '').split(' ')[0];", "ffFirst(p.goesBy || ffKnownAs(p) || p.given || p.name, p.surname);", False),
    ("(ffKnownAs(p) || p.given || p.name || '').split(' ')[0];", "ffFirst(ffKnownAs(p) || p.given || p.name, p.surname);", False),
    (".text(truncateLabel(first, 14));", ".text(truncateLabel(first.length > 14 ? first.split('\\u00A0').pop() : first, 14));", True),
    ("const who = escapeHtml((p.given || p.name || '').split(' ')[0]);", "const who = escapeHtml(ffCalled(p));", False),
    ("q.given.split(' ')[0] + (q.surname", "ffFirst(q.given, q.surname) + (q.surname", False),
    ("Copy link to ${escapeHtml((p.given || p.name).split(' ')[0])}<", "Copy link to ${escapeHtml(ffCalled(p))}<", False),
    (".map((c) => c.n.split(' ')[0]);", ".map((c) => ffFirst(c.n));", False),
    ("const first = (p) => String(p.given || '').split(' ')[0], c = {}", "const first = (p) => (p.given ? ffFirst(p.given, p.surname) : ''), c = {}", False),
]
# A sentence outside the Wheel page: with a title or an abbreviation in front, the whole name.
LEAD = r"/^(\S{1,4}\.|\S|Ma|Wm|Sir|Dame|Lord|Lady)\s/"
OTHER = {
    'wheel-card.js': [("return k ? k[1].trim() : (String((p.given || p.name || '').replace(/[\"“”]/g, '')).trim().split(/\\s+/)[0] || 'them'); };",
                       "if (k) return k[1].trim(); var g = String(p.given || p.name || '').replace(/[\"“”]/g, '').trim(); return (typeof ffCalled === 'function' ? ffCalled({ given: g, name: p.name || g, surname: p.surname }) : g.split(/\\s+/)[0]) || 'them'; };   // NAMES-LEAD-31DEC")],
    'wheel-patterns.js': [("function first(p) { return String(p.given || '').trim().split(/\\s+/)[0] || ''; }",
                           "function first(p) { var g = String(p.given || '').trim(); return typeof ffFirst === 'function' ? ffFirst(g, p.surname) : g.split(/\\s+/)[0] || ''; }   // NAMES-LEAD-31DEC: \"Ma. Teresa\", never \"Ma.\"")],
    'whole-family.js': [("p.n.split(' ')[0])", "(" + LEAD + ".test(p.n) ? p.n : p.n.split(' ')[0]))")],
    'places.html': [("who.n.split(' ')[0])", LEAD + ".test(who.n) ? who.n : who.n.split(' ')[0])")],
}
OTHER['tools/build_places.py'] = OTHER['places.html']   # it writes the page (georgeson-hiam)
changed, bad = [], []


def edit(f, edits):
    s = o = open(f, encoding='utf-8').read()
    for a, b, *need in edits:
        if b in s or (f.endswith('.js') and MARK in s):   # names_supplied_31dec has since rewritten part of it
            continue
        n = s.count(a)
        if n == 1:
            s = s.replace(a, b)
        elif n or not need or need[0]:
            bad.append(f'{f}: found {n} of {a[:70]!r}')
    if s != o:
        changed.append((f, s))


for f in sorted(glob.glob('wheel*.html')):
    t = open(f, encoding='utf-8').read()
    if 'KNOWN-AS-30DEC' in t and MARK not in t:
        edit(f, WHEEL)
for f, edits in OTHER.items():
    if os.path.exists(f):
        if f.startswith('tools/') and edits[0][0] not in open(f, encoding='utf-8').read():
            continue
        edit(f, edits)
if bad:
    sys.exit('not recognised, nothing written: ' + '; '.join(bad))
if not CHECK:
    for f, s in changed:
        open(f, 'w', encoding='utf-8').write(s)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(f for f, _ in changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
