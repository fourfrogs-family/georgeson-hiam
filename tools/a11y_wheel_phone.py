"""a11y Round 7b, item B2 (Halley's pick A, 3 Dec 2026): names on the phone Wheel are readable.

Before: on a phone the fan shrinks to fit the screen, so names drew about 3.5 px tall and dates about 2.5 px.
After, on a phone-width chart (under 640 px):
  - the Wheel opens on 4 generations (down to the 8 great-grandparents) instead of 6. A depth the visitor picks
    is kept as before; Depth + still goes deeper.
  - at 4 generations or fewer, every name is drawn at 12 px on screen (at the fitted size), on two lines
    (first name, then surname), following the curve of its ring; dates 10.5 px on the grandparents' ring where they fit.
    A name that is still too long for its wedge ends in "…".
  - "Private" and the "?" of empty wedges are 12 px too. A centre name is 12 px unless it is too wide for the centre
    (Clint's "Clint · John & Rachel"), then it shrinks just enough to fit.
  - a colouring no longer opens the wheel out past 4 generations by itself on a phone (Halley, 9:25 pm). When people
    it lights are further back, the key row starts with "N more in older generations · Show", which opens the wheel
    out (the §6 rule for that line, built here for the phone case; first in the row, not last, because the end of the
    row is past the fade on a phone).
Nothing changes on a computer, or on a phone once the visitor picks 5 or more generations (names there are as before;
the fix list's B2 note says why).

Run from the repo root after tools/a11y_round7.py (it uses getWedgeTextColor as Round 7a left it, but does not need it).
Safe to run again. Every step asserts it found its target. Patches wheel.html and wheel-trial-order.html where present.
    python3 -I tools/a11y_wheel_phone.py
"""
import os

def load(p): return open(p, encoding='utf-8').read()
def save(p, s): open(p, 'w', encoding='utf-8').write(s)
def swap(s, old, new, label):
    if new in s: print('  already:', label); return s
    n = s.count(old); assert n == 1, f'{label}: target found {n} times'
    print('  done:', label); return s.replace(old, new)

HELPERS = '''    // a11y B2 (Halley, 3 Dec 2026): on a phone the names on the Wheel are at least 12 px on screen. They were about
    // 3.5 px, because the fan shrinks to fit the screen. a11yPx(n) turns screen pixels into the chart's own units at
    // the fitted size (the same sum as fitChartToViewport); a11yPhone() is true on a phone-width chart.
    function a11yPhone() { const c = document.getElementById('chart-container'); return ((c && c.clientWidth) || 800) < 640; }
    function a11yFitScale() {
      const c = document.getElementById('chart-container'), w = (c && c.clientWidth) || 800, h = (c && c.clientHeight) || 600, R = 460;
      return state.geometry === '210' ? Math.min((w - 48) / (R * 2.02), (h - 56) / (R * 1.32), 1.15)
                                      : Math.min((w - 48) / (R * 2.08), (h - 48) / (R * 2.08), 1.05);
    }
    function a11yPx(n) { return n / a11yFitScale(); }
    function a11yPhoneNames() { return a11yPhone() && shownGen() <= 4; }
    // One person's name on a phone: first name and surname on two lines along the ring (dates under them on the
    // grandparents' ring when there is room), 12 px on screen, shortened with "…" only when the wedge is too narrow.
    function a11yPhoneLabel(labelG, d, p, rMid, textColor) {
      const fs = a11yPx(12), fsSmall = a11yPx(10.5);
      const norm = (((d.midAngle * 180 / Math.PI) % 360) + 360) % 360;
      const upright = !(norm > 90 && norm < 270);
      const lines = [];
      if (p.private) lines.push(['Private', fs, 600]);
      else {
        const first = (p.given || p.name || '').split(' ')[0];
        const last = p.surname || (p.name || '').split(' ').slice(1).join(' ');
        lines.push([first, fs, 600]); if (last) lines.push([last, fs, 600]);
        if (p.lifespan && effGen(d) <= 3) lines.push([p.lifespan, fsSmall, 400]);
      }
      const lh = (l) => l[1] * 1.12, depth = d.outerR - d.innerR;
      while (lines.length > 1 && lines.reduce((s, l) => s + lh(l), 0) > depth * 0.9) lines.pop();
      const total = lines.reduce((s, l) => s + lh(l), 0);
      const padAngle = Math.min(0.06, (d.endAngle - d.startAngle) * 0.08), a0 = d.startAngle + padAngle, a1 = d.endAngle - padAngle;
      const arcPath = (r) => { const from = upright ? a0 : a1, to = upright ? a1 : a0, big = (a1 - a0) > Math.PI ? 1 : 0;
        return `M ${r * Math.sin(from)} ${-r * Math.cos(from)} A ${r} ${r} 0 ${big} ${upright ? 1 : 0} ${r * Math.sin(to)} ${-r * Math.cos(to)}`; };
      const g = labelG.append('g').attr('class', 'wedge-label').attr('data-ahn', d.ahn);
      let top = 0;
      lines.forEach((l, i) => {
        const mid = top + lh(l) / 2; top += lh(l);
        const r = upright ? rMid + total / 2 - mid : rMid - total / 2 + mid;   // screen-up is outward on the top half
        const id = `a11yarc-${d.ahn}-${i}`;
        g.append('path').attr('id', id).attr('d', arcPath(r)).attr('fill', 'none').attr('stroke', 'none');
        const tp = g.append('text').attr('dominant-baseline', 'central').attr('fill', textColor)
          .attr('opacity', l[2] === 400 ? 0.9 : 1).attr('font-size', `${l[1]}px`).attr('font-weight', l[2])
          .attr('font-family', 'Inter, sans-serif')
          .append('textPath').attr('href', `#${id}`).attr('startOffset', '50%').attr('text-anchor', 'middle').text(l[0]);
        const room = (a1 - a0) * r, node = tp.node();
        const m = () => { try { return node.getComputedTextLength(); } catch (e) { return 0; } };
        let s = l[0];
        while (m() > room && s.length > 2) { s = s.slice(0, -1); tp.text(s.trim() + '\\u2026'); }
      });
    }

    function getRingRadii(maxGen) {'''

MORE = """      // a11y B2 (Halley, 3 Dec 2026): on a phone the wheel doesn't open itself past 4 generations, so names stay
      // 12 px. The key then says how many more are lit further back, with a button that opens the wheel out.
      const to = a11yPhone() ? Math.min(pick, 4) : pick;
      if (to > +g.value) { lensAuto = true; g.value = String(to); g.dispatchEvent(new Event('change', { bubbles: true })); lensAuto = false; }
      if (to < pick) a11yMoreButton(lit.filter((p) => lensRing(p) > shownGen()).length, pick);
    }
    function a11yMoreButton(n, depth) {
      // after the key row is redrawn (lensKey runs right after this), so the button isn't wiped
      setTimeout(() => {
        document.querySelectorAll('#wh-lens-row .a11y-more').forEach((x) => x.remove());
        const row = document.getElementById('wh-lens-row'), g = document.getElementById('gen-select'); if (!row || !n || !g) return;
        const b = document.createElement('button'); b.type = 'button'; b.className = 'a11y-more';
        b.style.cssText = 'flex:none;min-height:36px;padding:0 14px;border:1px solid #1E2421;border-radius:999px;background:#fff;font:600 13px/1 Inter,system-ui,sans-serif;color:#1E2421;cursor:pointer;white-space:nowrap';
        b.textContent = n + (n === 1 ? ' more in an older generation' : ' more in older generations') + ' \\u00b7 Show';
        b.addEventListener('click', () => { b.remove(); g.value = String(depth); g.dispatchEvent(new Event('change', { bubbles: true })); });
        g.addEventListener('change', () => b.remove(), { once: true });   // gone once the depth changes another way
        row.prepend(b);   // first in the row: at the end it would sit past the fade on a phone, out of sight
        row.scrollLeft = 0;
      }, 0);
    }
"""

for p in ['wheel.html', 'wheel-trial-order.html']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = load(p); print(p)
    s = swap(s, '      maxGen: 6,\n',
                '      maxGen: (window.innerWidth < 640 ? 4 : 6),   // a11y B2: a phone opens on 4 generations, so names can be 12 px\n',
             'B2 phone opens on 4 generations')
    s = swap(s, '    function getRingRadii(maxGen) {', HELPERS, 'B2 helpers')
    s = swap(s, ".attr('font-size', d.gen <= 5 ? '10px' : '8px')",
                ".attr('font-size', a11yPhoneNames() ? a11yPx(12) + 'px' : (d.gen <= 5 ? '10px' : '8px'))",
             'B2 "?" on empty wedges 12 px')
    s = swap(s, ".attr('fill', '#4A514D')\n            .attr('font-size', '10px')",
                ".attr('fill', '#4A514D')\n            .attr('font-size', a11yPhoneNames() ? a11yPx(12) + 'px' : '10px')",
             'B2 centre "Private" 12 px')
    s = swap(s, ".attr('fill', textColor).attr('font-size', '9px');",
                ".attr('fill', textColor).attr('font-size', a11yPhoneNames() ? a11yPx(12) + 'px' : '9px');",
             'B2 centre name 12 px')
    s = swap(s, "            if (rest) hub.append('tspan').attr('x', 0).attr('dy', '1.15em').text(truncateLabel(rest, 14));\n",
                "            if (rest) hub.append('tspan').attr('x', 0).attr('dy', '1.15em').text(truncateLabel(rest, 14));\n"
                "            if (a11yPhoneNames()) { const box = hub.node().getBBox(), max = d.outerR * 1.6; if (box.width > max) hub.attr('font-size', (a11yPx(12) * max / box.width) + 'px'); }   // a11y B2: a long centre label (brothers and sisters) shrinks to fit the centre\n",
             'B2 centre name fits the centre')
    s = swap(s, "        const useTangential = d.gen <= 3 || (d.gen === 4 && shownGen() === 5);\n",
                "        const useTangential = d.gen <= 3 || (d.gen === 4 && shownGen() === 5);\n"
                "        if (a11yPhoneNames()) { a11yPhoneLabel(labelG, d, p, rMid, textColor); return; }   // a11y B2\n",
             'B2 phone names on two lines, 12 px')
    s = swap(s, "      if (pick > +g.value) { lensAuto = true; g.value = String(pick); g.dispatchEvent(new Event('change', { bubbles: true })); lensAuto = false; }\n    }\n",
                MORE, 'B2 phone stops opening out at 4, with a Show button')
    save(p, s)
print('B2 done. Check the Wheel at 393 and 360 px (4 generations) and at 1440 px (unchanged).')
