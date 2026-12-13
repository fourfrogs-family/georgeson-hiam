"""Halley, 13 Dec 2026 ("clint's tree only tops out at 9 generations"): the Wheel's Depth stops at 9 rings, and anyone
further back than that had no way onto the Wheel (N23's "Show more generations" button only worked up to ring 9).
Now, for someone past the deepest Depth, the button re-centres the Wheel a few generations below them, so they are
drawn with up to four more generations behind them, and their card stays open. "Back to the whole family" works as
for any re-centred Wheel. The example archive already does this with "Centre the wheel here". Every family Wheel page.
    python3 -I tools/wheel_further_back.py      # from the repo root; safe to run again
"""
import glob, sys
OLD_MORE = """      return need <= top ? need : null;
    }"""
NEW_MORE = """      if (need <= top) return need;
      return ANCESTORS[ahn] ? top + 1 : null;   // past the deepest Depth: wheelShowMore re-centres instead
    }"""
OLD_SHOW = """      const need = wheelMoreRings(ahn), g = document.getElementById('gen-select'); if (!need || !g) return;
      g.value = String(need); g.dispatchEvent(new Event('change', { bubbles: true }));
      selectAncestor(ahn, true);"""
NEW_SHOW = """      const need = wheelMoreRings(ahn), g = document.getElementById('gen-select'); if (!need || !g) return;
      const top = Math.max(...[...g.options].map((o) => +o.value));
      if (need > top) {   // further back than any Depth: centre on the person four generations below, so they sit on ring 5
        const down = Math.min(4, Math.floor(Math.log2(ahn)));
        let root = ahn >> down; while (root > 1 && !ANCESTORS[root]) root >>= 1;
        centreWheelOn(root, false);
        g.value = String(top); g.dispatchEvent(new Event('change', { bubbles: true }));
        selectAncestor(ahn, true);
        return;
      }
      g.value = String(need); g.dispatchEvent(new Event('change', { bubbles: true }));
      selectAncestor(ahn, true);"""
n = 0
for f in sorted(glob.glob('wheel*.html')):
    t = open(f, encoding='utf-8').read()
    if NEW_MORE in t and NEW_SHOW in t: print(f, 'already done'); continue
    if OLD_MORE not in t or OLD_SHOW not in t: print(f, 'no N23 helpers, skipped'); continue
    assert t.count(OLD_MORE) == 1 and t.count(OLD_SHOW) == 1, f
    t = t.replace(OLD_MORE, NEW_MORE).replace(OLD_SHOW, NEW_SHOW)
    open(f, 'w', encoding='utf-8').write(t); n += 1; print(f, 'patched')
print(n, 'page(s) changed')
