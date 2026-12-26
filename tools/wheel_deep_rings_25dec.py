#!/usr/bin/env python3
"""Room for the names at the deeper Depths (Halley, 25 Dec 2026: "generation by generation name review").
python3 tools/wheel_deep_rings_25dec.py [--check]    Same file in all three archives; edits wheel.html only. Idempotent.
From 7 generations on, an even split gave most of the Wheel to empty slices and left the names 4 to 6 px high. Now, from 7:
  slices  each person gets the angle their own name and the names behind them need; an empty slice stays beside a known parent, thin
  rings   a ring whose names stand out from the centre is deep enough for a name; a ring whose names run round is only as deep as two lines
  counts  two "+2" counts never sit on top of each other
3 to 6 generations keep their even slices. Replaces the layout of 10 generations and more (N15's buildCompactSlots).
Run after wheel_ring_direction_25dec.py, before secret_share.py pages. Check: tools/wheel_direction_check.js."""
import pathlib, re, sys

LAYOUT = """    // DEEP-RINGS-25DEC (Halley, 25 Dec 2026, "generation by generation name review"): from 7 generations on, rings and slices are
    // sized by the names in them. Rings 2 to 4 hold two lines round the ring; the others hold a name standing out from the centre.
    const FF_EVEN_DEPTH = 6, FF_RIM = 460;
    // How wide a name is at size 1, in the shortest whole form and on two lines.
    function ffNameWide(p) {
      let min = Infinity;
      for (const t of ffWholeNames(p)) { const w = t.split(' ');
        for (let i = Math.min(1, w.length - 1); i < Math.max(2, w.length); i++) min = Math.min(min, Math.max(ffTextW(w.slice(0, i).join(' '), 1, 600), ffTextW(w.slice(i).join(' '), 1, 600))); }
      return min === Infinity ? 5 : min;
    }
    let ffDeepMemo = {};
    function ffDeepRadii(n) {
      const key = [n, state.rootAhn, ffTextW('Margaret', 100, 600).toFixed(1)].join('|'); if (ffDeepMemo[key]) return ffDeepMemo[key];
      const wide = {}; Object.values(ANCESTORS).forEach((p) => { for (let r = 1, g = 1; g <= n; g++) { r = 1 << (g - 1); const top = p.ahn - absOf(r); if (top >= 0 && top < r) { (wide[g] = wide[g] || []).push(ffNameWide(p)); break; } } });
      const part = (g) => (g === 1 ? 3.2 : g <= 4 ? 3.3 : Math.max(4.5, Math.min(8, Math.max(0, ...(wide[g] || [])) / 0.88)));
      let all = 0; for (let g = 1; g <= n; g++) all += part(g);
      const r = [0]; for (let g = 1; g <= n; g++) r.push(r[g - 1] + FF_RIM * part(g) / all);
      return (ffDeepMemo[key] = r);
    }
"""
COMPACT = """    // The deeper Wheel gives each person the angle their own name needs, or the names behind them if those need more, and draws an
    // empty wedge only beside a known parent or in the first three rings.
    function buildCompactSlots() {
      const n = shownGen(), radii = getRingRadii(n), isArch = state.geometry === '210';
      const fanSpan = isArch ? (210 * Math.PI / 180) : (2 * Math.PI);
      const fanStart = isArch ? (-105 * Math.PI / 180) : (state.rotation * Math.PI / 180);
      const EMPTY = 0.3, memo = {}, slots = [];
      const kids = (rel) => {
        const g = getGen(rel); if (g >= n || !ANCESTORS[absOf(rel)]) return [];
        const k = [rel * 2, rel * 2 + 1];
        return g < 3 || k.some((x) => ANCESTORS[absOf(x)]) ? k : [];
      };
      // the width of the name round the ring, or two lines standing out
      const own = (g, p) => (g <= 4 ? Math.max(4, p && !p.private ? ffNameWide(p) : 0) * 1.45 : 2.4) * 2 / (radii[g - 1] + radii[g]);
      const need = (rel) => {
        if (memo[rel] !== undefined) return memo[rel];
        const o = own(getGen(rel), ANCESTORS[absOf(rel)]);
        return (memo[rel] = ANCESTORS[absOf(rel)] ? Math.max(o, kids(rel).reduce((t, k) => t + need(k), 0)) : o * EMPTY);
      };
      const place = (rel, a0, a1) => {
        const ahn = absOf(rel), gen = getGen(rel), person = ANCESTORS[ahn] || null;
        slots.push({ ahn, gen, startAngle: a0, endAngle: a1, midAngle: (a0 + a1) / 2, innerR: radii[gen - 1], outerR: radii[gen],
          person, branch: getBranchForSlot(ahn), hasDeeper: Boolean(gen === n && person && (ANCESTORS[ahn * 2] || ANCESTORS[ahn * 2 + 1])) });
        const k = kids(rel); if (!k.length) return;
        const tot = k.reduce((t, x) => t + need(x), 0); let a = a0;
        k.forEach((x) => { const b = a + (a1 - a0) * need(x) / tot; place(x, a, b); a = b; });
      };
      place(1, fanStart, fanStart + fanSpan);
      return slots;
    }

"""
APART = """      // DEEP-RINGS-25DEC: a "+2" that would sit on its neighbour moves outwards, clear of it
      { const seen = [], pad = 1;
        chartGroup.selectAll('.deeper-plus').each(function () {
          const t = this.querySelector('text'), dots = this.querySelector('circle'), d = Math.hypot(+t.getAttribute('x'), +t.getAttribute('y')) || 1, ux = +t.getAttribute('x') / d, uy = +t.getAttribute('y') / d;
          const fs = parseFloat(t.getAttribute('font-size')), w = ffTextW(t.textContent, fs, 700) / 2 + pad, h = fs * 0.5; let r = d;
          const hit = () => seen.some((q) => Math.abs(q.x - ux * r) < q.w + w && Math.abs(q.y - uy * r) < q.h + h);
          while (hit() && r < d + fs * 6) r += fs * 0.25;
          [t, dots].forEach((e) => { const c = e === dots ? 'c' : ''; e.setAttribute(c + 'x', ux * r); e.setAttribute(c + 'y', uy * r); });
          seen.push({ x: ux * r, y: uy * r, w, h });
        }); }

"""


def cut(s, a, b, new):
    assert s.count(a) == 1, (a[:60], s.count(a))
    i = s.index(a); return s[:i] + new + s[s.index(b, i):]


def once(s, a, b):
    assert s.count(a) == 1, (a[:60], s.count(a)); return s.replace(a, b)


def build(s):
    if 'DEEP-RINGS-25DEC' in s: return s
    s = cut(s, "    // Past 9 generations an even split leaves the oldest wedges thinner", "    function buildSlots() {", COMPACT)
    s = once(s, "    function getRingRadii(maxGen) {\n", LAYOUT + "    function getRingRadii(maxGen) {\n      if (maxGen > FF_EVEN_DEPTH) return ffDeepRadii(maxGen);\n")
    s = once(s, "      if (shownGen() > WHEEL_CLASSIC) return buildCompactSlots();", "      if (shownGen() > FF_EVEN_DEPTH) return buildCompactSlots();")
    s = once(s, "    // Up to WHEEL_CLASSIC the wheel splits each wedge in two; deeper, it uses the compact layout (buildCompactSlots).", "    // Up to FF_EVEN_DEPTH the wheel splits each wedge in two; deeper, it uses the compact layout (buildCompactSlots).")
    s = once(s, "      // Add subtle generation labels along the bottom rim of 210° arch\n", APART + "      // Add subtle generation labels along the bottom rim of 210° arch\n")
    return s


p = pathlib.Path(__file__).resolve().parent.parent / 'wheel.html'
old = p.read_text(encoding='utf-8'); new = build(old)
if '--check' in sys.argv: print('up to date' if new == old else 'would change wheel.html'); sys.exit(new != old)
if new != old: p.write_text(new, encoding='utf-8')
print('changed: wheel.html' if new != old else 'up to date')
