"""QC N13 (Halley, 4 Dec 2026), every Wheel page on every site.
- Zoom in / Zoom out become a small stacked + / - pair (44 px each) in the top-left corner of the wheel area, off the
  fan; the words stay for screen readers and hover; Bigger text doesn't make them bigger.
- The 210/360 switch and Reset wheel sit on one row under the wheel (in the page flow, not floating over the fan),
  wholly on screen in both text sizes and above the phone's home strip.
    python3 -I tools/wheel_controls_n13.py     # from the repo root; safe to run again
"""
import glob
OLD = "        zoomBox.parentElement.appendChild(dock);"
NEW = "        (document.getElementById('chart-container') || zoomBox.parentElement).after(dock);   // N13: a row under the wheel, never over the fan"
CSS = """
/* N13-WHEEL (Halley, 4 Dec 2026; tools/wheel_controls_n13.py): the Wheel's zoom is a small + / - pair in the top-left
   corner, off the fan; the words are for screen readers. The Fan/Wheel switch and Reset wheel are a row under the wheel. */
#chart-container > :has(> #zoom-in) { top: 12px !important; bottom: auto !important; left: 12px !important; }
html.ff-big #chart-container > :has(> #zoom-in) { zoom: .8; }
#zoom-in, #zoom-out { width: 44px !important; min-width: 44px !important; padding: 0 !important; }
#zoom-in > span, #zoom-out > span { position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
#wh-dock { position: static !important; display: flex !important; flex-wrap: wrap; justify-content: center; align-items: center; gap: 8px;
  padding: 8px 12px calc(8px + env(safe-area-inset-bottom)) !important; }
html.ff-big #wh-dock { zoom: .8; }   /* like the header: one row in both text sizes */
/* /N13-WHEEL */
"""
for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')):
    try: t = open(f, encoding='utf-8').read()
    except FileNotFoundError: continue
    if NEW in t: print(f, 'already'); continue
    if OLD not in t: print(f, 'MISSING dock line'); continue
    open(f, 'w', encoding='utf-8').write(t.replace(OLD, NEW, 1)); print(f, 'dock moved')
    t2 = open(f, encoding='utf-8').read()
    for a, b in (('title="Zoom In"', 'title="Zoom in" aria-label="Zoom in"'), ('title="Zoom Out"', 'title="Zoom out" aria-label="Zoom out"')):
        t2 = t2.replace(a, b, 1)
    open(f, 'w', encoding='utf-8').write(t2)
c = open('brand.css', encoding='utf-8').read()
if 'N13-WHEEL' not in c: open('brand.css', 'a', encoding='utf-8').write(CSS); print('brand.css: N13 block added')
else:
    a = c.index('\n/* N13-WHEEL'); b = c.index('/* /N13-WHEEL */') + len('/* /N13-WHEEL */\n')
    if c[a:b] != CSS: open('brand.css', 'w', encoding='utf-8').write(c[:a] + CSS + c[b:]); print('brand.css: N13 block updated')
