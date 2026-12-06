"""Numbers: the Generation ladder comes off (founder, 3 Dec 2026, 5:09 pm, F30: it repeated the Wheel, which now has
the 'Age at becoming a parent' colouring). Six charts remain. Only the chart list changes; the drawing code stays,
unused, so the cut can be undone in one line. Refuses a second run.
    python3 -I tools/numbers_ladder_off.py
"""
import sys
p = 'discoveries.html'
s = open(p, encoding='utf-8').read()
old = " ['ladder', 'Generation ladder', function (P) { return ladder(P); }],"
if s.count(old) != 1:
    sys.exit('Generation ladder entry not found once (already run?)')
s = s.replace(old, '')
open(p, 'w', encoding='utf-8').write(s)
print('discoveries.html: Generation ladder off the Numbers chart list (6 charts)')
