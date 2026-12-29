#!/usr/bin/env python3
"""No birth and death years on Wheel slices (Halley, 29 Dec 2026: "do the years need to be there for clitus mary walter
jenny etc?"). Only one ring ever had room for them. The years stay on each person's card, in the pop-up and in the list.
    python3 -I tools/wheel_no_years_29dec.py [--check]
Same file in every archive. Edits every wheel*.html that draws names (not the unlisted wheel-trial pages), and the text
inside wheel_ring_direction_25dec.py, so a rebuild doesn't bring the years back. Idempotent.
Run before version_tags; then secret_share.py pages."""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
# Without the years a name would sit further in, on a tighter curve, and lose a part. The ring sits where its names are fullest.
ROOM = """        // NO-YEARS-29DEC: the inner rings sit at the depth where their names are fullest, at the same size
        if (gen <= 3) {
          const full = (at) => ds.map((d) => ffBestFit(d, ffWholeNames(d.person), use.way, at, use.fs, use.fs)).reduce((n, b) => n + (b ? 100 + b.lines.reduce((t, x) => t + x.t.length, 0) : 0), 0);
          use.at = [use.at, 0, 0.25, 0.5, 0.75, 1].reduce((a, b) => (full(b) > full(a) ? b : a));
        }
"""
EDITS = [
    # the Wheel as drawn since 25 Dec
    (r"        // years under the name on the inner rings, only when every name in the ring has room for them\n        const years = gen <= 3 [^\n]*\n", ROOM),
    (r"Object\.assign\(\{ floor, years \}, use\)", "Object.assign({ floor }, use)"),
    (r"    function ffYears\(p\) \{[^\n]*\n", ""),   # in the tool this line follows the opening quotes
    (r"function ffPlace\(d, text, fs, way, at, years\)", "function ffPlace(d, text, fs, way, at)"),
    (r" if \(years\) lines\.push\(\{ t: years, [^\n]*?w: 400 \}\);", ""),
    (r"function ffBestFit\(d, names, way, at, max, min, years\)", "function ffBestFit(d, names, way, at, max, min)"),
    (r"ffPlace\(d, t, fs, way, at, years\)", "ffPlace(d, t, fs, way, at)"),
    (r", max, min, ring\.years \? ffYears\(p\) : ''\)", ", max, min)"),
    # the older drawing, still used by the share pages
    (r"      if \(p\.lifespan && !p\.private && effGen\(d\) <= 3\) \{ const more = [^\n]*\n", ""),
    (r"const twoLines = !!\(p\.lifespan && !p\.private && d\.gen === 3\);", "const twoLines = false;   // NO-YEARS-29DEC: the years are on the card"),
]
LEFT = re.compile(r"ffYears|ring\.years|if \(years\)|const twoLines = !!\(p\.lifespan|const more = pick\.concat\(\[\[String\(p\.lifespan")
changed, bad = [], []
for f in sorted(x for x in glob.glob('wheel*.html') if '-trial' not in x) + ['tools/wheel_ring_direction_25dec.py']:
    if not os.path.exists(f):
        continue
    old = new = open(f, encoding='utf-8').read()
    for a, b in EDITS:
        new = re.sub(a, lambda m: b, new)
    if LEFT.search(new):
        bad.append(f)
    if new != old:
        changed.append(f)
        if not CHECK:
            open(f, 'w', encoding='utf-8').write(new)
if bad:
    sys.exit('years are still drawn in: ' + ', '.join(bad))
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
