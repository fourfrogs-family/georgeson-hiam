"""Map of moves: the stop card follows the family line you pick (Halley, 13 Dec 2026).

Before, picking another line (or branch) left the last stop's card showing, so a Lee/Moldrem
story could sit beside the Wunder line. After setActiveLine runs, the card shows the first stop
of the new line. Same file in all three archives; idempotent. Run from the archive root:
    python3 tools/storymap/line_card_sync.py
"""
import pathlib, sys

P = pathlib.Path('storymap.html')
ANCHOR = "    window.highlightEra = function (idx) { const r = orig.apply(this, arguments); fillCard(idx); return r; };\n"
MARK = 'line-card-sync'
ADD = ("    // line-card-sync: a new line or branch starts its card at that line's first stop, never the last line's stop\n"
       "    const origLine = window.setActiveLine;\n"
       "    if (typeof origLine === 'function') window.setActiveLine = function () {\n"
       "      const r = origLine.apply(this, arguments);\n"
       "      try { [window.europeMap, window.americasMap, typeof europeMap !== 'undefined' && europeMap, typeof americasMap !== 'undefined' && americasMap].forEach((m) => m && m.closePopup && m.closePopup()); } catch (e) {}\n"
       "      const l = visibleIdx(); state.activeEraIndex = l.length ? l[0] : null; fillCard(l[0]);\n"
       "      return r;\n"
       "    };\n")

s = P.read_text(encoding='utf-8')
if MARK in s:
    print('line_card_sync: already in place'); sys.exit(0)
if s.count(ANCHOR) != 1:
    sys.exit('line_card_sync: highlightEra wrapper not found once in storymap.html')
P.write_text(s.replace(ANCHOR, ANCHOR + ADD), encoding='utf-8')
print('line_card_sync: added')
