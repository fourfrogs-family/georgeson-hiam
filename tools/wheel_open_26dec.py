#!/usr/bin/env python3
"""A link to one person opens the Wheel where there is most to see (Halley, 26 Dec 2026).

Someone with no known parents used to open in the middle of empty rings. Halley: "the view with the most compelling
information". One rule for everyone: when a link opens a Wheel centred on a person with fewer than six known ancestors,
the centre steps down the family line, one child at a time, to the first person who has at least six. The person asked
for is picked out on that Wheel beside their husband or wife, with their own card open. People already on the Wheel as
it opens, and the "See ...'s ancestors" button on a card, work as before.

Edits wheel.html; `tools/secret_share.py pages` carries it to the shared copies. Identical in georgeson-hiam,
harris-ledford-archive and mustermann-vandersample.
Run from the archive root, after the other Wheel tools:  python3 -I tools/wheel_open_26dec.py [--check]
--check exits 1 if anything would change. Idempotent.
"""
import re
import sys

MARK = 'function wheelRootFor('
FN = '''    // WHEEL-OPEN-26DEC: the closest view of this person with enough family in it to be worth opening.
    const WHEEL_ENOUGH = 6;
    function wheelRootFor(ahn) {
      const known = (a) => { let n = 0, level = [a]; while (level.length && n < WHEEL_ENOUGH) { level = level.flatMap((x) => [x * 2, x * 2 + 1]).filter((x) => ANCESTORS[x]); n += level.length; } return n; };
      let root = ahn;
      while (root > WHEEL_HOME && (!ANCESTORS[root] || ANCESTORS[root].private || known(root) < WHEEL_ENOUGH)) root = Math.floor(root / 2);
      return root;
    }
    function openWheelOn(ahn, openCard = true) {
      const root = underHome(ahn) ? wheelRootFor(ahn) : ahn;
      centreWheelOn(root, openCard && root === ahn);
      if (root !== ahn) selectAncestor(ahn, openCard);
    }
'''
ANCHOR = '    function centreWheelOn(ahn, openCard = true, keepSeveral = false) {'
EDITS = [('selectAncestor(+wantAhn, true); else centreWheelOn(+wantAhn); }', 'selectAncestor(+wantAhn, true); else openWheelOn(+wantAhn); }'),
         ('if (centreAhn) centreWheelOn(+centreAhn, false);', 'if (centreAhn) openWheelOn(+centreAhn, false);')]

old = s = open('wheel.html', encoding='utf-8').read()
if MARK not in s:
    if s.count(ANCHOR) != 1:
        sys.exit('wheel_open: centreWheelOn not found once')
    s = s.replace(ANCHOR, FN + ANCHOR)
for a, b in EDITS:
    if a in s:
        s = s.replace(a, b)
    elif b not in s and re.search(r'\bcentreAhn\b' if 'centreAhn' in a else r'\bwantAhn\b', s):
        sys.exit('wheel_open: opening line not found: ' + a)
if s != old and '--check' not in sys.argv:
    open('wheel.html', 'w', encoding='utf-8').write(s)
print('up to date' if s == old else 'changed: wheel.html')
sys.exit(1 if '--check' in sys.argv and s != old else 0)
