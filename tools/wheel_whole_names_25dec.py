#!/usr/bin/env python3
"""Whole names near the turn of the Wheel (Halley, 25 Dec 2026: a slice near the top had no name, and the next one said
only "Mary"). Same file in all three archives; edits wheel.html only. Idempotent; --check exits 1 if anything would change.
Run after wheel_direction_24dec.py, which lays names in the 30 degrees before each turn along the ring. There a slice is
narrow, so a name too wide at the ring's size lost its surname or was left off. Now the whole name comes first: first name
over surname, placed where the slice is widest, at the largest size that fits (never above the ring's own size). Only
where that would be too small to read does a first name stand alone; a slice is left without a name only where nothing fits.
The direction rule does not change: nothing near the turn stands across the ring."""
import sys, pathlib
MARK = 'WHEEL-WHOLE-25DEC'
ONE = "[1, one], [low, one], [Math.min(low, 7 / px), one], [Math.min(low, 5.5 / px), one]]"
EDITS = [
("[[1, two], [Math.max(0.9, low), two], [low, two], " + ONE + ";", "[[1, two], [Math.max(0.9, low), two], [low, two], [0, two, 5.5], " + ONE[:-1] + ", [0, two, 4.5]];   // [0]: ffSeamName, down to the same smallest size as a first name alone; smaller only before no name at all"),
("""      const ffSeam = labelG && ffSeamZone(d.midAngle);
      if (ffSeam) for (const [k, list] of tries.filter((t) => t[0] >= low)) {   // WHEEL-DIR-24DEC: near the turn, along the ring first, in any form that fits at a readable size
""",
"""      const ffSeam = labelG && ffSeamZone(d.midAngle);
      if (ffSeam) for (const [k, list, least] of tries) {   // WHEEL-DIR-24DEC: near the turn, along the ring only
        if (!k) { if (ffSeamName(labelG, d, list, a11yPx(px) * low, a11yPx(least), W, textColor)) return true; continue; }   // WHEEL-WHOLE-25DEC: the whole name, smaller, before the first name alone
"""),
("""      if (!pick) for (const [k, list] of tries) {
""",
"""      if (!pick) for (const [k, list, least] of tries) {
        if (!k) { if (labelG && ffSeamName(labelG, d, list, a11yPx(px) * low, a11yPx(least), W, textColor)) return true; continue; }
"""),
("""      if (!pick && ffSeam) return true;   // near the turn a name never stands across the ring and never shrinks: it stays in the list, search and card
""",
"""      if (!pick && ffSeam) return true;   // near the turn a name never stands across the ring: with no room at all it stays in the list, search and card
"""),
("""    function ffDeepName(labelG, d, p, rMid, textColor, hasDot) {
""",
"""    // WHEEL-WHOLE-25DEC (Halley, 25 Dec 2026): the first name over the surname, along the ring, set towards the outer edge
    // where the slice is widest, at the largest size between min and max that fits. Draws it and says true, or draws nothing.
    function ffSeamName(labelG, d, choices, max, min, weight, textColor) {
      const up = !ffArcFlip(d.midAngle), span = d.endAngle - d.startAngle, pad = Math.min(0.04, span * 0.05), a0 = d.startAngle + pad, a1 = d.endAngle - pad;
      let best = null;
      choices.forEach((c) => {
        const w = c.split(' ');
        for (let i = 1; i < w.length; i++) {
          const l = [w.slice(0, i).join(' '), w.slice(i).join(' ')];
          for (let fs = max; fs >= min && (!best || fs > best.fs); fs *= 0.97) {
            if (fs * 2.9 > d.outerR - d.innerR) continue;
            const top = d.outerR - fs * 1.0, rs = up ? [top, top - fs * 1.12] : [top - fs * 1.12, top];
            if (l.every((x, j) => ffTextW(x, fs, weight) <= (a1 - a0) * rs[j] * 0.98 - fs * 0.25)) { best = { fs, l, rs }; break; }
          }
        }
      });
      if (!best) return false;
      const g = labelG.append('g').attr('class', 'wedge-label').attr('data-ahn', d.ahn);
      best.l.forEach((x, j) => {
        const r = best.rs[j], from = up ? a0 : a1, to = up ? a1 : a0, id = `ffseam-${d.ahn}-${j}`;
        g.append('path').attr('id', id).attr('fill', 'none').attr('stroke', 'none')
          .attr('d', `M ${r * Math.sin(from)} ${-r * Math.cos(from)} A ${r} ${r} 0 0 ${up ? 1 : 0} ${r * Math.sin(to)} ${-r * Math.cos(to)}`);
        g.append('text').attr('dominant-baseline', 'central').attr('fill', textColor).attr('font-size', `${best.fs}px`).attr('font-weight', weight).attr('font-family', 'Inter, sans-serif')
          .append('textPath').attr('href', `#${id}`).attr('startOffset', '50%').attr('text-anchor', 'middle').text(x);
      });
      return true;
    }
    function ffDeepName(labelG, d, p, rMid, textColor, hasDot) {
"""),
("""      if (seam) for (const c of choices) { if (width(c) <= along) { pick = c; useAlong = true; break; } }
""",
"""      if (seam) for (const c of choices) {
        if (!/ /.test(c) && choices.some((x) => / /.test(x)) && ffSeamName(labelG, d, choices.filter((x) => / /.test(x)), px, px * 0.6, 400, textColor)) { g.remove(); return; }   // WHEEL-WHOLE-25DEC
        if (width(c) <= along) { pick = c; useAlong = true; break; }
      }
"""),
]
WAS = [("a11yPhone() ? tries : [[1, two], [Math.max(0.9, low), two], [low, two], [0, two], " + ONE[:-1] + ", [0, two, 4.5]]", "tries"),   # the first version of this tool, only near the turn
       ("a11yPx(least || 7)", "a11yPx(least)")]
def main():
    p = pathlib.Path(__file__).resolve().parent.parent / 'wheel.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        for a, b in EDITS:
            assert s.count(a) == 1, 'wheel.html changed near: ' + a.strip()[:60]
            s = s.replace(a, b)
    elif '[0, two, 5.5]' not in s:
        for a, b in WAS + EDITS[:1] + [e for e in EDITS if e[0].startswith('      if (!pick) for (const [k, list]')]:
            assert s.count(a) == 1, 'wheel.html changed near: ' + a.strip()[:60]
            s = s.replace(a, b)
    if s != o:
        if '--check' in sys.argv: print('would change wheel.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched wheel.html')
    else: print('wheel.html already up to date')
if __name__ == '__main__': main()
