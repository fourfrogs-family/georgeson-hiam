#!/usr/bin/env python3
"""Every ring of the Wheel faces one way (Halley, 25 Dec 2026: "Susan and William should face the same way").
Same file in all three archives; edits wheel.html only. Idempotent; --check exits 1 if anything would change.
Until now each slice chose for itself whether its name ran along the ring or out from the centre, so neighbours faced
different ways, and names near the top were shrunk to fit. Now the whole ring chooses once:
  - along the ring whenever its names can be read that way (on the fan nothing turns round, so neighbours always match);
  - out from the centre where the slices are too narrow for that; then the names turn round once, at the line between
    the two sides of the family, because a name must never be upside down.
Each ring has one text size. A name too long for it is set a little smaller; it is never cut.
This replaces the slice-by-slice rules of wheel_flat_upright_15dec, wheel_direction_24dec and wheel_whole_names_25dec:
don't run those again. Works whether or not they had been run."""
import pathlib, re, sys
MARK = 'WHEEL-RING-25DEC'
SIZE = """    // WHEEL-RING-25DEC (Halley, 25 Dec 2026): each ring chooses once how its names stand, and at what size, so two neighbours
    // never face different ways. 'along' = round the ring, 'out' = out from the centre; at = in the middle of the ring's depth
    // (0) or towards its outer edge (1), where a slice is widest. Every size here is in the chart's own units.
    function ffSizeRings(slots) {
      ffRingPx = {}; ffDrawnAt = a11yFitScale(); ffTurns = {};
      const ffGens = [...new Set(slots.filter((d) => d.person && d.gen > 1).map((d) => d.gen))].sort((a, b) => a - b);
      const floor = Math.min(ffDeepPx() * 0.6, a11yPx(4.5)), read = a11yPhoneNames() ? a11yPx(10.2) : floor;   // on a phone a whole name counts only where it can be read
      d3.group(slots.filter((d) => d.person && d.gen > 1), (d) => d.gen).forEach((ds, gen) => {
        const max = Math.max(a11yPx(a11yPhone() ? (gen <= 3 ? 14 : 12) : gen <= 3 ? 15 : 13), ffDeepPx());
        const plans = [['along', 0], ['along', 0.5], ['along', 1], ['out', 0], ['out', 0.5], ['out', 1]].map(([way, at]) => {
          const best = ds.map((d) => ffBestFit(d, ffWholeNames(d.person), way, at, max, read)).map((b) => (b ? b.fs : 0)).filter(Boolean).sort((a, b) => a - b);
          const q = best.length ? best[Math.floor(best.length * 0.15)] : 0;   // nearly every name at one size; if the longest is close, every name
          return { way, at, n: best.length, fs: best.length && best[0] >= q * 0.88 ? best[0] : q || max };
        });
        const pick = (a, b) => (b.n > a.n * 1.03 || (b.n >= a.n * 0.97 && b.fs > a.fs * 1.04) ? b : a);
        const along = plans.slice(0, 3).reduce(pick), out = plans.slice(3).reduce(pick);
        const use = along.n >= out.n * 0.97 && (along.fs >= a11yPx(10) || along.fs >= out.fs * 0.85) ? along : out;
        // NO-YEARS-29DEC: the inner rings sit at the depth where their names are fullest, at the same size
        if (gen <= 3) {
          const full = (at) => ds.map((d) => ffBestFit(d, ffWholeNames(d.person), use.way, at, use.fs, use.fs)).reduce((n, b) => n + (b ? 100 + b.lines.reduce((t, x) => t + x.t.length, 0) : 0), 0);
          use.at = [use.at, 0, 0.25, 0.5, 0.75, 1].reduce((a, b) => (full(b) > full(a) ? b : a));
        }
        ffRingPx[gen] = Object.assign({ floor }, use);
      });
      ffSetTurns(slots, 'out', ffGens.filter((g) => ffRingPx[g].way === 'out'));   // after the sizes, so they stay as they were
      if (state.geometry !== '210') ffSetAlongTurns(slots, ffGens.filter((g) => ffRingPx[g].way === 'along'));
    }
"""
FIT = """    function ffWholeNames(p) { const c = ffNameChoices(p), w = c.filter((x) => / /.test(x)); return w.length ? w : c; }
    const FF_LH = 1.12;
    function ffWeight(d) { return a11yPhone() || d.gen <= 3 ? 600 : 500; }
    // The lines of one name at one size, with the radius of each line, or null where they don't fit the slice.
    function ffPlace(d, text, fs, way, at) {
      const depth = d.outerR - d.innerR, span = d.endAngle - d.startAngle, W = ffWeight(d), pad = Math.min(0.05, span * 0.06), w = text.split(' ');
      const splits = [[text]];
      if (w.length > 1) {   // two lines, at the space that makes them most even
        let best = null, bw = Infinity;
        for (let i = 1; i < w.length; i++) { const l = [w.slice(0, i).join(' '), w.slice(i).join(' ')], m = Math.max(ffTextW(l[0], fs, W), ffTextW(l[1], fs, W)); if (m < bw) { bw = m; best = l; } }
        splits.push(best);
      }
      for (const l of splits) {
        const lines = l.map((t) => ({ t, fs, w: W }));
        const tall = lines.reduce((s, x) => s + x.fs * FF_LH, 0), wide = Math.max(...lines.map((x) => ffTextW(x.t, x.fs, x.w)));
        if (way === 'along') {
          if (tall > depth * 0.92) continue;
          const mid = (d.innerR + d.outerR) / 2, c = mid + at * Math.max(0, d.outerR - tall / 2 - fs * 0.35 - mid), up = !ffArcFlip(d); let top = 0;
          lines.forEach((x) => { const m = top + x.fs * FF_LH / 2; top += x.fs * FF_LH; x.r = up ? c + tall / 2 - m : c - tall / 2 + m; });
          if (lines.every((x) => ffTextW(x.t, x.fs, x.w) <= (span - 2 * pad) * x.r * 0.98 - x.fs * 0.25)) return lines;   // a straight letter leans over a short arc's end
        } else {
          if (d.twin === undefined) d.twin = !d.person.private && ffTwinsOf(d.ahn).length > 1;
          const inR = d.innerR + (d.twin ? 15 : 0), deep = d.outerR - inR;   // the diamond of someone on the Wheel twice keeps its own place
          if (wide > deep * 0.9) continue;
          const mid = (inR + d.outerR) / 2, c = mid + at * Math.max(0, d.outerR - deep * 0.05 - wide / 2 - mid);
          if (tall <= 2 * (c - wide / 2) * Math.tan(Math.min(span, 2.6) / 2) * 0.94) { lines.forEach((x) => { x.r = c; }); return lines; }
        }
      }
      return null;
    }
    // The first of these names that fits at the largest size from max down to min.
    function ffBestFit(d, names, way, at, max, min) {
      for (let fs = max; fs >= min * 0.999; fs *= 0.96) for (const t of names) { const lines = ffPlace(d, t, fs, way, at); if (lines) return { fs, lines }; }
      return null;
    }
    // Draws one person's name the way their ring stands. The fullest form that fits at the ring's size, then a little smaller,
    // then the first name alone, then smaller still. With no room at all the person stays in the list, search and card.
    function ffNameFit(d, p, ring) {
      if (!ring || !ring.fs) return null;
      const all = ffNameChoices(p), whole = ffWholeNames(p), one = all.filter((c) => !/ /.test(c)), fit = (n, max, min) => (n.length ? ffBestFit(d, n, ring.way, ring.at, max, min) : null);
      const low = Math.max(ring.floor, ring.fs * 0.6), got = fit(whole, ring.fs, Math.min(low, ring.fs)) || fit(one, ring.fs, Math.min(low, ring.fs)) || fit(whole, low, ring.floor) || fit(one, low, ring.floor);
      return got;
    }
    function ffRingName(labelG, d, p, textColor) {
      const ring = ffRingPx[d.gen], got = ffNameFit(d, p, ring);
      if (!got) return;
      const g = labelG.append('g').attr('class', 'wedge-label').attr('data-ahn', d.ahn);
      const style = (sel, x) => sel.attr('dominant-baseline', 'central').attr('fill', textColor).attr('opacity', x.w === 400 ? 0.9 : 1)
        .attr('font-size', `${x.fs}px`).attr('font-weight', x.w).attr('font-family', 'Inter, sans-serif').attr('text-anchor', 'middle');
      if (ring.way === 'along') {
        const up = !ffArcFlip(d), from = up ? d.startAngle : d.endAngle, to = up ? d.endAngle : d.startAngle, big = d.endAngle - d.startAngle > Math.PI ? 1 : 0;
        got.lines.forEach((x, i) => {
          const id = `ffring-${d.ahn}-${i}`;
          g.append('path').attr('id', id).attr('fill', 'none').attr('stroke', 'none')
            .attr('d', `M ${x.r * Math.sin(from)} ${-x.r * Math.cos(from)} A ${x.r} ${x.r} 0 ${big} ${up ? 1 : 0} ${x.r * Math.sin(to)} ${-x.r * Math.cos(to)}`);
          style(g.append('text'), x).append('textPath').attr('href', `#${id}`).attr('startOffset', '50%').text(x.t);
        });
      } else {
        const r = got.lines[0].r, tall = got.lines.reduce((s, x) => s + x.fs * FF_LH, 0); let top = -tall / 2;
        g.attr('transform', `translate(${r * Math.sin(d.midAngle)}, ${-r * Math.cos(d.midAngle)}) rotate(${d.midAngle * 180 / Math.PI - 90 + (ffRadialIn(d) ? 180 : 0)})`);
        got.lines.forEach((x) => { style(g.append('text'), x).attr('y', top + x.fs * FF_LH / 2).text(x.t); top += x.fs * FF_LH; });
      }
    }

"""
TURN = """    // WHEEL-RING-25DEC: along the fan nothing turns round, so a ring reads one way from end to end. On the full circle names turn
    // at the two sides. Names standing out from the centre turn at the top (and the bottom), and nowhere else.
    // COUPLES-30DEC (Halley, 30 Dec 2026): a couple's two names face the same way. The turn moves off 12 (6, 3, 9) o'clock to the
    // nearest gap between two couples, at most FF_TURN_MAX degrees away; a ring keeps the line of the ring inside it if it can.
    const FF_TURN_MAX = 30;
    let ffTurns = {};   // 'way|generation|o'clock in degrees' -> how far the turn has moved, in degrees
    // Names along the ring: turning one round puts its lines on other curves, so the line moves only where every name in the ring
    // keeps its words, and its size to within one step (4%).
    function ffSetAlongTurns(slots, gens) {
      gens.forEach((gen) => [90, -90].forEach((home) => {
        const ds = slots.filter((d) => d.gen === gen && d.person), fits = () => ds.map((d) => ffNameFit(d, d.person, ffRingPx[gen]));
        const was = ds.map((d) => ffArcFlip(d)), key = [['along', gen, home]].join();
        ffSetTurns(slots, 'along', [gen], [home]);
        const now = ds.map((d) => ffArcFlip(d)); if (!now.some((x, i) => x !== was[i])) return;
        const line = ffTurns[key], b = fits(); ffTurns[key] = 0; const a = fits(), words = (x) => (x ? x.lines.map((l) => l.t).join(' ') : '');
        if (ds.every((d, i) => words(a[i]) === words(b[i]) && (!b[i] || b[i].fs >= a[i].fs * 0.95))) ffTurns[key] = line;
      }));
    }
    function ffSetTurns(slots, way, gens, homes) {
      (homes || [0, 180]).forEach((home) => {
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
DRAW = """        ffRingName(labelG, d, p, textColor);   // WHEEL-RING-25DEC: every ring, at every size and Depth
        if (a11yPhoneNames() || (ffDeskNames() && d.gen <= 3)) return;   // a11y B2

        if (d.gen > 3) {
"""


def cut(s, a, b, new):   # from the line that starts with a, up to the line that starts with b
    assert s.count(a) == 1, (a[:60], s.count(a))
    i = s.index(a); j = s.index(b, i); return s[:i] + new + s[j:]


def build(s):
    if MARK in s: return s
    s = cut(s, "    // WHEEL-23DEC: on a computer too, names are sized for the screen, not for the drawing", "    let ffDrawnAt = 0", "")
    s = cut(s, "    function ffSizeRings(slots) {", "    // PHONE-22DEC: the width of a name, measured on a plain straight line.", SIZE)
    s = cut(s, "    // One person's name on a phone, 12 px on screen", "    // DEEPLBL-13DEC (Halley, 13 Dec 2026): at every Depth", FIT)
    s = cut(s, "    // DEEPLBL-13DEC (Halley, 13 Dec 2026): at every Depth", "    function ffDeepPx()", "")
    s = cut(s, "    // Every name reads left to right, or bottom to top where it stands nearly upright", "    function ffDeg(a)", "    // a = the slice's middle, in radians clockwise from the top of the screen; ffDeg gives it in degrees, -180 to 180.\n")
    s = cut(s, "    function ffArcFlip(a)", "    function getRingRadii(maxGen) {", TURN)
    s = cut(s, "        // Tangential orientation for Gen 2 & Gen 3", "          // Tiny archival dot near outer edge", DRAW)
    return s


p = pathlib.Path(__file__).resolve().parent.parent / 'wheel.html'
old = p.read_text(encoding='utf-8'); new = build(old)
if '--check' in sys.argv: print('up to date' if new == old else 'would change wheel.html'); sys.exit(new != old)
if new != old: p.write_text(new, encoding='utf-8')
print('changed: wheel.html' if new != old else 'up to date')
