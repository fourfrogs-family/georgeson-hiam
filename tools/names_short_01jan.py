#!/usr/bin/env python3
"""Which name stays when the whole one won't fit (Halley, 1 Jan 2027: "The short name the family chose"). tools/goes_by.json holds that
name and it is used first, as before. When nobody chose one, a slice shows only a part the record itself names:
  - no surname is made from the last word ("Rosina van de Caab", no surname recorded, never becomes "Rosina Caab");
  - a family name written first gives way to the person's own recorded name ("Yamada Hanako" -> "Hanako"), and the order is never turned round;
  - an initial with a vowel sign ("ரா.") never stands alone; one Chinese, Japanese or Korean character is a name, not an initial;
  - a chosen name keeps a surname of two words whole. Nothing is guessed from how a name looks.
python3 -I tools/names_short_01jan.py [--check]
Same file in every archive. Edits each wheel*.html that names_once_31dec.py has done. Stops if a line it needs is missing.
Idempotent. Run after names_once_31dec, before version_tags; then secret_share.py pages. Test: node tools/names_lead_test.js"""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
MARK = 'NAMES-SHORT-01JAN'
GOES = "w = p.goesBy.split(' '), last = w[w.length - 1], f = s || ffFirst(p.goesBy, last);\n"
EDITS = [   # (old, new, needed in every file)
    (r"const FF_LEAD = /^(?:\p{L}|\p{L}[\p{L}.]*[.ªº]|",
     "// NAMES-SHORT-01JAN: an initial may carry a vowel sign; one Chinese, Japanese or Korean character is a name.\n    "
     r"const FF_LEAD = /^(?:(?![\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}])\p{L}\p{M}*|\p{L}[\p{L}\p{M}.]*[.ªº]|", 1),
    ("return ffSupplied(p) || ffFirst(p.given || p.name, p.surname); }", "return ffSupplied(p) || (p.given || p.surname ? ffFirst(p.given || p.name, p.surname) : p.name); }", 0),
    ("const f = ffFirst(p.given || p.name, p.surname); return ffLeads", "const f = p.given || p.surname ? ffFirst(p.given || p.name, p.surname) : p.name; return ffLeads", 0),   # two share pages have no goes-by code
    (GOES, GOES.replace("last = w[w.length - 1]", "sn = String(p.surname || '').trim(), last = sn && p.goesBy.endsWith(' ' + sn) ? sn : w[w.length - 1]")
     + "        if (w.length < 2) return [p.goesBy];   // one chosen word is the whole label\n"
     "        if (sn && p.given && p.goesBy.startsWith(sn + ' ')) return [p.goesBy, ffFirst(p.given)];   // the family name first, as they gave it\n", 0),
    (": (sur || (words.length > 1 ? words[words.length - 1] : ''));", ": sur;   // never made from the last word", 1),
    ("const end = si > 0 ? si : words.length - (sur ? 0 : 1); let k = 0;", "const end = si > 0 ? si : words.length; let k = 0;", 1),
    ("const forms = [known && last ?", "const forms = [known && last && !opens ?", 1),
    ("given && last ? given + ' ' + last : ''].filter(Boolean);", "given && last && !has ? given + ' ' + last : ''].filter(Boolean);", 1),
    ("if (suf && last) out.push(", "if (suf && (last || words.length > 1)) out.push(", 1),
    ("      if (k && !given) out.push(last || called); else out.push(called, given);\n",
     "      if (has) { const one = own && ffFirst(own); out.push(!one ? sur : ffLeads(one) ? '' : one); }   // their own name, as recorded\n"
     "      else if (k && !given) out.push(last || called);\n"
     "      else if (sur || own || k || words.length < 2) out.push(called, given);   // two words and nobody has said which is which: both or neither\n", 1),
]
changed, bad = [], []
for f in sorted(glob.glob('wheel*.html')):
    s = open(f, encoding='utf-8').read()
    if 'NAMES-ONCE-31DEC' not in s or MARK in s:
        continue
    for a, b, need in EDITS:
        n = s.count(a)
        if n > 1 or (need and not n):
            bad.append(f'{f}: found {n} of {a.strip()[:70]!r}')
        s = s.replace(a, b)
    changed.append((f, s))
if bad:
    sys.exit('not recognised, nothing written: ' + '; '.join(bad))
if not CHECK:
    for f, s in changed:
        open(f, 'w', encoding='utf-8').write(s)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(f for f, _ in changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
