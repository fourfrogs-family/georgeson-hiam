#!/usr/bin/env python3
"""An unknown surname is left off the Wheel slice (Halley, 29 Dec 2026: "should it just say Jane when unknown?").
    python3 -I tools/unknown_surname_29dec.py [--check]
Same file in every archive; edits every wheel*.html that draws names. Idempotent. "Jane (maiden name unknown)" shows as
"Jane" on her slice and in the centre; her card, the search and the data keep the full wording. A real or possible name in
brackets, such as "Maria (Hendricks?) Jung", is left as it is.
Run after goes_by_25dec, before version_tags; then secret_share.py pages."""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
HEAD = "    function ffNameChoices(p) {\n"
FN = ("    // UNKNOWN-SURNAME-29DEC: a slice leaves out \"(maiden name unknown)\"; the card says it.\n"
      "    function ffKnownPart(name) { return String(name || '').replace(/\\s*\\((?:maiden |birth |family |last )?(?:sur)?names? (?:is )?(?:unknown|not known)\\)/gi, '').trim(); }\n")
EDITS = [
    ("const raw = String(p.name || '').replace(/\\s+/g, ' ').trim()", "const raw = ffKnownPart(p.name).replace(/\\s+/g, ' ').trim()"),
    ("p.surname || (p.name || '').split(' ').slice(1).join(' ');", "p.surname || ffKnownPart(p.name).split(' ').slice(1).join(' ');"),
]
changed, bad = [], []
for f in sorted(glob.glob('wheel*.html')):
    old = new = open(f, encoding='utf-8').read()
    if HEAD not in new:
        continue
    if 'function ffKnownPart' not in new:
        new = new.replace(HEAD, FN + HEAD, 1)
    for a, b in EDITS:
        new = new.replace(a, b)
    if any(b not in new for _, b in EDITS):
        bad.append(f)
    if new != old:
        changed.append(f)
        if not CHECK:
            open(f, 'w', encoding='utf-8').write(new)
if bad:
    sys.exit('name code not recognised in: ' + ', '.join(bad))
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
