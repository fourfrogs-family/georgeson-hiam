#!/usr/bin/env python3
"""Founder QC item 21 (24 Dec 2026): Wheel names never reverse direction between neighbouring slices.
Same file in all three archives; edits wheel.html only. Idempotent; --check exits 1 if anything would change.
Names across the ring turn round at a fixed angle (just left of the top, and just left of the bottom on the full
Wheel) so that none tips more than 10 degrees past upright (Halley, 14 Dec). Near that turn (the 30 degrees before it)
a name now lies along the ring instead, in whichever form of the name fits (smaller one-size names tried next); a name
that can't lie along the ring there is left off the ring and stays in the list, search and its card. So two names
standing across the ring never read in opposite directions side by side, including across empty slots."""
import sys, pathlib
MARK = 'WHEEL-DIR-24DEC'
EDITS = [
("    function ffRadialIn(a) { const x = ffDeg(a); return !(x > -10 && x <= 170); }    // text across the ring: run it inwards\n",
 "    function ffRadialIn(a) { const x = ffDeg(a); return !(x > -10 && x <= 170); }    // text across the ring: run it inwards\n"
 "    // WHEEL-DIR-24DEC (Founder QC item 21): the 30 degrees before each turn, where a name across the ring would read the\n"
 "    // opposite way to its neighbour past the turn. Names there lie along the ring, or stay in the list, search and card.\n"
 "    function ffSeamZone(a) { const x = ffDeg(a); return (x > -40 && x <= -10) || (x > 140 && x <= 170); }\n"),
("""      for (const [k, list] of tries) {
        for (const c of list) {
          const fs = a11yPx(px) * k;
          for (const l of layouts(c, fs)) {
            const lines = l.map((t) => [t, fs, W]), fa = fitsAlong(lines), fo = fitsOut(lines);""",
"""      const ffSeam = labelG && ffSeamZone(d.midAngle);
      if (ffSeam) for (const [k, list] of tries.filter((t) => t[0] >= low)) {   // WHEEL-DIR-24DEC: near the turn, along the ring first, in any form that fits at a readable size
        for (const c of list) { const fs = a11yPx(px) * k; for (const l of layouts(c, fs)) { const lines = l.map((t) => [t, fs, W]); if (fitsAlong(lines)) { pick = lines; along = true; break; } } if (pick) break; }
        if (pick) break;
      }
      if (!pick && ffSeam) return true;   // near the turn a name never stands across the ring and never shrinks: it stays in the list, search and card
      if (!pick) for (const [k, list] of tries) {
        for (const c of list) {
          const fs = a11yPx(px) * k;
          for (const l of layouts(c, fs)) {
            const lines = l.map((t) => [t, fs, W]), fa = fitsAlong(lines), fo = fitsOut(lines);"""),
("""      for (const c of choices) {
        const w = width(c), fa = w <= along, fr = w <= radial;
        if (fa || fr) {""",
"""      const seam = ffSeamZone(d.midAngle);   // WHEEL-DIR-24DEC: near the turn, any form of the name along the ring first
      if (seam) for (const c of choices) { if (width(c) <= along) { pick = c; useAlong = true; break; } }
      if (!pick && !seam) for (const c of choices) {   // near the turn: along the ring or not on the ring (still in the list, search and card)
        const w = width(c), fa = w <= along, fr = w <= radial;
        if (fa || fr) {"""),
]
def main():
    p = pathlib.Path(__file__).resolve().parent.parent / 'wheel.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        for a, b in EDITS:
            assert s.count(a) == 1, 'wheel.html changed near: ' + a.strip()[:60]
            s = s.replace(a, b)
    if s != o:
        if '--check' in sys.argv: print('would change wheel.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched wheel.html')
    else: print('wheel.html already up to date')
if __name__ == '__main__': main()
