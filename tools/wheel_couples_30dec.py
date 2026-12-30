#!/usr/bin/env python3
"""A couple's two names face the same way on the Wheel (Halley, 30 Dec 2026: "mary hoisington should face the same way as
her husband, not her in laws").   python3 -I tools/wheel_couples_30dec.py [--check]
Same file in every archive. Names standing out from the centre used to turn round at exactly 12 o'clock (and, on the full
circle, 6 o'clock; names along the ring at 3 and 9). Uneven slices put that line between a husband and wife. Now a ring turns
at the nearest gap between two couples, and the rings further out keep that line when it splits nobody. The line never moves
more than FF_TURN_MAX degrees, because no name may be upside down. Edits every wheel*.html drawn by
wheel_ring_direction_25dec.py, and that tool's own text, so a rebuild keeps this. Idempotent.
Run after wheel_no_years_29dec, before version_tags; then secret_share.py pages."""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
OLD_TURN = """    function ffArcFlip(a) { const x = ffDeg(a); return state.geometry !== '210' && !(x > -90 && x <= 90); }
    function ffRadialIn(a) { const x = ffDeg(a); return x > -180 && x <= 0; }
"""
NEW_TURN = """    // COUPLES-30DEC (Halley, 30 Dec 2026): a couple's two names face the same way. The turn moves off 12 (6, 3, 9) o'clock to the
    // nearest gap between two couples, at most FF_TURN_MAX degrees away; a ring keeps the line of the ring inside it if it can.
    const FF_TURN_MAX = 30;
    let ffTurns = {};   // 'way|generation|o'clock in degrees' -> how far the turn has moved, in degrees
    function ffSetTurns(slots, way, gens) {
      (way === 'out' ? [0, 180] : [90, -90]).forEach((home) => {
        const off = (a) => ffDeg(a - home * Math.PI / 180); let line = 0;
        gens.forEach((gen) => {
          const pairs = {}; slots.filter((d) => d.gen === gen && d.person).forEach((d) => (pairs[d.ahn >> 1] = pairs[d.ahn >> 1] || []).push(d));
          const near = Object.values(pairs).filter((c) => c.every((d) => Math.abs(off(d.midAngle)) < 90));
          const splits = (t) => near.some((c) => c.length === 2 && (off(c[0].midAngle) > t) !== (off(c[1].midAngle) > t));
          if (splits(line)) {
            const gaps = near.flatMap((c) => [off(Math.min(...c.map((d) => d.startAngle))), off(Math.max(...c.map((d) => d.endAngle)))])
              .filter((t) => Math.abs(t) <= FF_TURN_MAX && !splits(t)).sort((a, b) => Math.abs(a) - Math.abs(b));
            line = gaps.length ? gaps[0] : 0;
          }
          ffTurns[[way, gen, home]] = line;
        });
      });
    }
    const ffTurnAt = (way, d, home) => home + (ffTurns[[way, d.gen, home]] || 0);
    function ffArcFlip(d) { const x = ffDeg(d.midAngle); return state.geometry !== '210' && (x > 0 ? x > ffTurnAt('along', d, 90) : x <= ffTurnAt('along', d, -90)); }
    function ffRadialIn(d) { const x = ffDeg(d.midAngle); return Math.abs(x) <= 90 ? x <= ffTurnAt('out', d, 0) : (x > 0 ? x : x + 360) > ffTurnAt('out', d, 180); }
"""
EDITS = [
    (OLD_TURN, NEW_TURN),
    ("      ffRingPx = {}; ffDrawnAt = a11yFitScale();\n",
     "      ffRingPx = {}; ffDrawnAt = a11yFitScale(); ffTurns = {};\n"
     "      const ffGens = [...new Set(slots.filter((d) => d.person && d.gen > 1).map((d) => d.gen))].sort((a, b) => a - b); ffSetTurns(slots, 'along', ffGens);\n"),
    ("        ffRingPx[gen] = Object.assign({ floor }, use);\n      });\n    }\n",
     "        ffRingPx[gen] = Object.assign({ floor }, use);\n      });\n"
     "      ffSetTurns(slots, 'out', ffGens.filter((g) => ffRingPx[g].way === 'out'));\n    }\n"),
    ("ffArcFlip(d.midAngle)", "ffArcFlip(d)"),
    ("ffRadialIn(d.midAngle)", "ffRadialIn(d)"),
]
changed, bad = [], []
for f in sorted(glob.glob('wheel*.html')) + ['tools/wheel_ring_direction_25dec.py']:
    old = new = open(f, encoding='utf-8').read()
    if 'WHEEL-RING-25DEC' not in new:
        continue
    for a, b in EDITS:
        new = new.replace(a, b)
        if a in new or b not in new:
            bad.append(f + ': ' + b.strip()[:50])
    if new != old:
        changed.append(f)
        if not CHECK:
            open(f, 'w', encoding='utf-8').write(new)
if bad:
    sys.exit('not recognised in: ' + '; '.join(bad))
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
