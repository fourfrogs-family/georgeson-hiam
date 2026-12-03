"""StoryMap map key in plain words. usage: python3 legend_words.py storymap.html
Drops the 'Core Era Stop (23)' count (it counted every stop in the branch, not the
pins on the map) and says what each mark means."""
import sys
SWAPS = [
 ('text-[10px] text-inkMuted mb-1">Map Legend</div>', 'text-[10px] text-inkMuted mb-1">Map key</div>'),
 ('aria-expanded="false">Legend</button>', 'aria-expanded="false">Map key</button>'),
 ('<span>Migration Route</span>', '<span>Their journey</span>'),
 ('<span>Fainter: probable, or ports not documented</span>', '<span>Paler line: likely route, or ports not on record</span>'),
 ('<span id="legend-era-label">Core Era Stop</span>', '<span id="legend-era-label">A place in their story</span>'),
 ('<span>Family lore story</span>', '<span>A family story</span>'),
 ('text-inkMuted">Click any stop, book or line for its story.</div>', 'text-inkMuted">Tap any place, book or line to read about it.</div>'),
 ("document.getElementById('legend-era-label').textContent = `Core Era Stop (${branchEras.length})`;", ''),
]
for p in sys.argv[1:]:
    s = open(p).read()
    for a, b in SWAPS:
        if a in s: s = s.replace(a, b, 1)
        else: assert b and b in s or not b, (p, a[:50])
    open(p, 'w').write(s); print('ok', p)
