"""a11y Round 7b, item B6 (3 Dec 2026): the StoryMap's branch labels are one control, not a button inside a button.

On the shared map, each branch's label ("Hiam · Puyallup") is a Leaflet marker. Leaflet already makes a marker a
keyboard control (role="button", in the Tab order, Enter opens it), and the label's own <button> sat inside it, so
screen readers met two nested controls (axe "nested-interactive", serious) and keyboard users met two Tab stops for
one label. The inner <button> becomes a <span> with the same look, and the marker keeps the job. Leaflet only opens a
marker with Enter when it has a pop-up, so the marker gets its own Enter (and Space) handler, as the inner button had.
No visible change.

Run from the repo root; safe to run again. Patches storymap.html and storymap-trial-order.html where present.
    python3 -I tools/a11y_storymap_pins.py
"""
import os

OLD_START = 'const html = `<button type="button" style="transform:translate('
NEW_START = 'const html = `<span style="display:inline-block;transform:translate('   # a11y B6: one control (the marker), not two
OLD_END = '${ovName(h.c.b)} &middot; ${escAttr(ovShort(h.e.loc))}</button>`;'
OLD_KEY = "zIndexOffset: 600 }).on('click', () => ovOpenBranch(h.c.b)).addTo(OV.labels);"
NEW_KEY = ("zIndexOffset: 600 }).on('click', () => ovOpenBranch(h.c.b))"
           ".on('keypress', (e) => { const k = e.originalEvent && e.originalEvent.key; if (k === 'Enter' || k === ' ') ovOpenBranch(h.c.b); })"
           ".addTo(OV.labels);   // a11y B6: Enter opens the branch from the marker itself")
NEW_END = '${ovName(h.c.b)} &middot; ${escAttr(ovShort(h.e.loc))}</span>`;'

for p in ['storymap.html', 'storymap-trial-order.html']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = open(p, encoding='utf-8').read(); print(p)
    if NEW_START in s and NEW_END in s and NEW_KEY in s: print('  already: B6 branch labels are one control'); continue
    assert s.count(OLD_START) == 1 and s.count(OLD_END) == 1 and s.count(OLD_KEY) == 1, \
        f'{p}: B6 targets found {s.count(OLD_START)}/{s.count(OLD_END)}/{s.count(OLD_KEY)} times'
    s = s.replace(OLD_START, NEW_START).replace(OLD_END, NEW_END).replace(OLD_KEY, NEW_KEY)
    open(p, 'w', encoding='utf-8').write(s); print('  done: B6 branch labels are one control')
print('B6 done. Check the shared StoryMap: labels look the same, a tap and Enter open the branch.')
