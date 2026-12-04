"""a11y Round 7b, item B5 (Halley's pick A, 3 Dec 2026, about 10:55 pm): every Wheel name reads against its wedge.

Round 7a already picks near-black or white text, whichever reads better. A few wedge colours are mid-tones that
neither reaches 4.5:1 on (the mid-blue in Country, some Age at death and Star sign bands). Those colours are nudged,
lighter or darker, whichever is the smaller change, just until one of the two text colours reaches 4.5:1. Colours
that already pass are not touched. A colouring's own band colours are nudged once, so its key pills match the
wedges. Branch and Country fills, which fade by generation, are checked wedge by wedge. The "?" on an empty
wedge goes from 2.3:1 to 5.0:1.

Run from the repo root after tools/a11y_round7.py (it needs Round 7a's a11yRatio). Safe to run again; every step
asserts it found its target. Patches wheel.html and wheel-trial-order.html where present.
    python3 -I tools/a11y_wheel_colours.py
"""
import os

OLD = '    function getWedgeFill(slot) {\n      if (!slot.person) {'
NEW = '''    // a11y B5 (Halley, 3 Dec 2026): a wedge colour that neither near-black nor white text reads on at 4.5:1 is
    // nudged lighter or darker, whichever is the smaller change. Colours that pass are left exactly as they are.
    function a11yReadableFill(c) {
      const rgb = (x) => { x = String(x || '').trim(); let m;
        if ((m = x.match(/^#([0-9a-f]{6})/i))) return [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16));
        if ((m = x.match(/^#([0-9a-f]{3})$/i))) return m[1].split('').map((h) => parseInt(h + h, 16));
        if ((m = x.match(/^rgba?\\(([^)]+)\\)/i))) return m[1].split(',').slice(0, 3).map(parseFloat);
        return null; };
      const a = rgb(c); if (!a) return c;
      const hex = (v) => '#' + v.map((n) => Math.round(n).toString(16).padStart(2, '0')).join('');
      const ok = (v, t) => (a11yRatio(hex(v), t) || 0) >= 4.5;
      if (ok(a, '#1E2421') || ok(a, '#FFFFFF')) return c;
      const mix = (v, to, t) => v.map((n, i) => n + (to[i] - n) * t);
      for (let t = 0.02; t <= 1.0001; t += 0.02) {
        const l = mix(a, [255, 255, 255], t); if (ok(l, '#1E2421')) return hex(l);
        const d = mix(a, [30, 36, 33], t); if (ok(d, '#FFFFFF')) return hex(d);
      }
      return c;
    }
    let a11yBandsDone = false;   // a colouring's band colours are nudged once, so its key matches its wedges
    function a11yBandsOnce() {
      if (a11yBandsDone) return;
      try {
        if (typeof WHEEL_LENSES === 'undefined') return;
        WHEEL_LENSES.forEach((l) => (l.bands || []).forEach((b) => { if (b && typeof b[1] === 'string') b[1] = a11yReadableFill(b[1]); }));
        a11yBandsDone = true;
      } catch (e) { /* the colourings are not set up yet: try again on the next wedge */ }
    }
    function getWedgeFill(slot) { a11yBandsOnce(); return a11yReadableFill(getWedgeFillBase(slot)); }
    function getWedgeFillBase(slot) {
      if (!slot.person) {'''

# The "?" on an empty wedge was #A39B8D on #EFECE4 (2.3:1); #5E6661 reads at 5.0:1.
Q_OLD = ".attr('fill', '#A39B8D')"
Q_NEW = ".attr('fill', '#5E6661')   // a11y B5: 5.0:1, was 2.3:1"

for p in ['wheel.html', 'wheel-trial-order.html']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = open(p, encoding='utf-8').read(); print(p)
    if 'function a11yReadableFill' in s: print('  already: B5 readable wedge colours')
    else:
        assert 'function a11yRatio' in s, f'{p}: run tools/a11y_round7.py first (B5 needs a11yRatio)'
        assert s.count(OLD) == 1, f'{p}: B5 target found {s.count(OLD)} times'
        s = s.replace(OLD, NEW); print('  done: B5 readable wedge colours')
    if Q_NEW in s: print('  already: B5 "?" on empty wedges')
    else:
        assert s.count(Q_OLD) == 1, f'{p}: B5 "?" target found {s.count(Q_OLD)} times'
        s = s.replace(Q_OLD, Q_NEW); print('  done: B5 "?" on empty wedges')
    open(p, 'w', encoding='utf-8').write(s)
print('B5 done. Step through every colouring on the Wheel at phone and computer width.')
