"""StoryMap map key in plain words. usage: python3 legend_words.py storymap.html
- Drops the 'Core Era Stop (23)' count (it counted every stop in the branch,
  not the pins on the map) and says what each mark means.
- When several family lines are on the map, lists each line in the colour it
  is drawn in (the key used to show one blue line for all of them)."""
import sys

PAINT = '''        <span class="opacity-70">brighter = proven · fainter = probable</span>`;
      paintLegendLines();
    }
    function paintLegendLines() {
      const box = document.getElementById('legend-line-keys'), main = document.getElementById('legend-journey-row');
      if (!box || !main) return;
      const meta = BRANCH_META[state.branch], tints = lineTintsFor(state.branch);
      const real = meta.lineFilters.map((f) => f.key).filter((k) => k !== 'ALL');
      const keys = state.activeLine === 'MULTI' ? state.multiLines : (state.activeLine === 'ALL' ? real : [state.activeLine]);
      const one = keys.length < 2, sw = main.querySelector('.lgd-sw');
      sw.style.display = one ? '' : 'none';
      sw.style.background = one ? (tints[keys[0]] || meta.color) : '';
      main.querySelector('.lgd-tx').textContent = one ? 'Their journey' : 'Their journeys, one colour per family line:';
      box.classList.toggle('hidden', one);
      box.innerHTML = one ? '' : keys.map((k) => {
        const f = meta.lineFilters.find((x) => x.key === k);
        return '<div class="flex items-center gap-2 pl-1"><span class="w-5 inline-block rounded" style="height:3px;background:' + (tints[k] || meta.color) + '"></span><span>' + (f ? f.label : k) + '</span></div>';
      }).join('');
    }'''

SWAPS = [
 ('text-[10px] text-inkMuted mb-1">Map Legend</div>', 'text-[10px] text-inkMuted mb-1">Map key</div>'),
 ('aria-expanded="false">Legend</button>', 'aria-expanded="false">Map key</button>'),
 ('<div class="flex items-center gap-2">\n          <span class="w-5 h-0.5 bg-branch inline-block rounded"></span>\n          <span>Migration Route</span>',
  '<div id="legend-journey-row" class="flex items-center gap-2">\n          <span class="lgd-sw w-5 h-0.5 bg-branch inline-block rounded"></span>\n          <span class="lgd-tx">Their journey</span>\n        </div>\n        <div id="legend-line-keys" class="hidden space-y-1"></div>\n        <div class="hidden">'),
 ('<span>Fainter: probable, or ports not documented</span>', '<span>Paler line: likely route, or ports not on record</span>'),
 ('<span id="legend-era-label">Core Era Stop</span>', '<span id="legend-era-label">A place in their story</span>'),
 ('<span>Family lore story</span>', '<span>A family story</span>'),
 ('text-inkMuted">Click any stop, book or line for its story.</div>', 'text-inkMuted">Tap any place, book or line to read about it.</div>'),
 ('\n        <div id="legend-line-keys" class="hidden"></div>', ''),
 ("document.getElementById('legend-era-label').textContent = `Core Era Stop (${branchEras.length})`;", ''),
 ('        <span class="opacity-70">brighter = proven · fainter = probable</span>`;\n    }', PAINT),
]

for p in sys.argv[1:]:
    s = open(p).read()
    for a, b in SWAPS:
        if a in s:
            s = s.replace(a, b, 1)
        elif not (b and b in s):
            raise SystemExit('not found in %s: %s' % (p, a[:60]))
    open(p, 'w').write(s)
    print('ok', p)
