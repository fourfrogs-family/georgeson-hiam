#!/usr/bin/env python3
"""The name someone went by comes before their first name on the Wheel (Halley's rule, 13 Dec 2026: Margaret Ann Berg, known
as Peggy, is "Peggy Berg" when the full name doesn't fit).   python3 -I tools/known_as_30dec.py [--check]
Same file in every archive. The full recorded name still shows wherever it fits, nickname and all. When it doesn't, "Minnie
Jung" now comes before "Wilhelmina Jung". The centre of the Wheel uses the known-as name too. A nickname in brackets counts
when it is a usual short form of the first name ("Mary Ann (Polly) Thomas"). Cards, search and data are not touched.
Edits every wheel*.html drawn by wheel_ring_direction_25dec.py. Idempotent. Run after unknown_surname_29dec, before
version_tags; then secret_share.py pages."""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
MARK = 'KNOWN-AS-30DEC'
RAW = r"      const raw = ffKnownPart(p.name).replace(/\s+/g, ' ').trim(), q = raw.match(/[" + '"' + r"\u201C]([^" + '"' + r"\u201D]+)[" + '"' + r"\u201D]/);" + "\n"
LET, WORDS, FN = "      let known = q ? q[1].trim() : '';\n", "      const words = raw.replace(", "    // GOES-BY-25DEC: the name someone goes by"
OUT = "      const out = [raw.split(' ').filter((w) => !FF_TITLE.test(w)).join(' '), words.join(' ')];\n      if (known && last) out.push(known + ' ' + last);\n"
OUT_NEW = "      const out = [raw.split(' ').filter((w) => !FF_TITLE.test(w)).join(' ')];\n      if (known && last) out.push(known + ' ' + last);   // KNOWN-AS-30DEC: before the first name\n      out.push(words.join(' '));\n"
HUB_FIRST, HUB_FIRST_NEW = "(p.given || p.name || '').split(' ')[0];\n            const rest = ", "(p.goesBy || ffKnownAs(p) || p.given || p.name || '').split(' ')[0];\n            const rest = (p.goesBy ? p.goesBy.split(' ').pop() : '') || "
changed, bad = [], []


def once(s, a, b, what):
    if s.count(a) != 1:
        raise ValueError(f'{what}: found {s.count(a)}')
    return s.replace(a, b)


for f in sorted(glob.glob('wheel*.html')):
    s = open(f, encoding='utf-8').read()
    if 'WHEEL-RING-25DEC' not in s or MARK in s:
        continue
    try:
        i = s.index(LET); j = s.index(WORDS, i); block = s[i:j]
        s = s[:i] + "      const known = ffKnownAs(p);\n" + s[j:]
        fn = ("    // KNOWN-AS-30DEC: the name someone was known by, from the record: in quotes in the name, a usual short form in brackets,\n"
              "    // or a usual short form among the other names.\n"
              "    function ffKnownAs(p) {\n" + RAW + block +
              "      if (!known) { const b = raw.match(/\\(([^)\\s]+)\\)/); if (b && (FF_NICK[raw.split(' ')[0]] || []).includes(b[1])) known = b[1]; }\n"
              "      return known;\n    }\n")
        s = once(s, RAW, RAW.replace(", q = raw.match(/[\"\\u201C]([^\"\\u201D]+)[\"\\u201D]/);", ";"), 'raw')
        at = FN if FN in s else '    // UNKNOWN-SURNAME-29DEC'   # the share pages have no goes-by code
        s = once(s, at, fn + at, 'function')
        s = once(s, OUT, OUT_NEW, 'order')
        s = once(s, HUB_FIRST, HUB_FIRST_NEW, 'centre')
    except ValueError as e:
        bad.append(f'{f}: {e}'); continue
    changed.append(f)
    if not CHECK:
        open(f, 'w', encoding='utf-8').write(s)
if bad:
    sys.exit('not recognised: ' + '; '.join(bad))
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
