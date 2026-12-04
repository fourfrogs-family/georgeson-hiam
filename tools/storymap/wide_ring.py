"""Wide ring for a stop pinned to a country, not a town (rules §18; Halley, 3-4 Dec 2026).

Same ring as the Harris site (tools/harris_copy_3dec.py): any era with `area: true` is drawn as a wide
hollow ring, and the Map key gets the line "Wide ring: only the country is known" when such a stop is on
the branch map. On this site the one country-only stop is Ireland (county unknown) on the Georgeson map.

Run from the repo root: python3 -I tools/storymap/wide_ring.py storymap.html [storymap-trial-mapfirst.html ...]
Safe to run twice.
"""
import sys

RING_CSS = '''    /* a stop pinned to a country, not a town (Halley, 3 Dec 2026): a wide hollow ring instead of a dot; the Map key says so */
    .era-pin-wrapper.era-pin-area .era-pin-dot { width: 30px; height: 30px; margin: -3px; background-color: transparent; border-width: 2.5px; box-shadow: 0 0 0 1px rgba(255,255,255,.9); }
    .era-pin-wrapper.era-pin-area.active .era-pin-dot { background-color: color-mix(in srgb, var(--pin, var(--branch-color)) 22%, transparent); transform: scale(1.3); }
    .era-pin-dot {'''
LEGEND = '''        <div id="legend-area-row" class="flex items-center gap-2" style="display:none">
          <span class="inline-block rounded-full" style="box-sizing:border-box;width:20px;height:20px;border:2.5px solid var(--branch-color)"></span>
          <span>Wide ring: only the country is known</span>
        </div>
        <div id="legend-lore-row"'''
FOREACH = '      branchEras.forEach((era, localIdx) => {\n        if (!Number.isFinite(era.lat) || !Number.isFinite(era.lng)) return;\n'
KEYJS = "      { const ar = document.getElementById('legend-area-row'); if (ar) ar.style.display = branchEras.some((e) => e.area) ? '' : 'none'; }   // wide ring key\n"


def once(s, old, new, label):
    if new in s:
        print('  already:', label); return s
    assert s.count(old) == 1, f'{label}: target found {s.count(old)} times'
    print('  done:', label); return s.replace(old, new)


for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read(); print(p)
    s = once(s, "loc: 'Ireland (county unknown)', ", "loc: 'Ireland (county unknown)', area: true, ", 'Ireland is a country-only stop')
    s = once(s, '    .era-pin-dot {', RING_CSS, 'ring style')
    s = once(s, 'era-pin-wrapper era-pin-idx-${localIdx}"', "era-pin-wrapper era-pin-idx-${localIdx}${era.area ? ' era-pin-area' : ''}\"", 'ring pin class')
    s = once(s, FOREACH, KEYJS + FOREACH, 'key line shows when a ring is on the map')
    s = once(s, '        <div id="legend-lore-row"', LEGEND, 'key line')
    open(p, 'w', encoding='utf-8').write(s)
