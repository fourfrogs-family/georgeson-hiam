"""QC N14 (Halley, 4 Dec 2026), every Wheel page on every site.
- The "Now showing only [name] and the N known ancestors behind her" line moves out from over the fan to a line
  just under the wheel, and wraps to fit the screen (nothing hides off the side).
- On a phone, Colour by and Depth are both the full width of the search box, so the controls line up.
    python3 -I tools/wheel_lines_n14.py     # from the repo root; safe to run again (after wheel_controls_n13.py)
"""
import glob
OLD = "        (document.getElementById('chart-container') || zoomBox.parentElement).after(dock);   // N13: a row under the wheel, never over the fan"
NEW = OLD + "\n        { const rb = document.getElementById('root-banner'), cc = document.getElementById('chart-container'); if (rb && cc) cc.after(rb); }   // N14: the 'Now showing only' line sits under the wheel, not over it"
CSS = """
/* N14-WHEEL (Halley, 4 Dec 2026; tools/wheel_lines_n14.py): the "Now showing only ..." line is under the wheel and wraps;
   on a phone Colour by and Depth are as wide as the search box. */
#root-banner { position: static !important; transform: none !important; translate: none !important; margin: 6px auto 0 !important; align-self: center; width: fit-content; max-width: calc(100% - 24px);
  white-space: normal !important; text-align: center; flex-wrap: wrap; justify-content: center; border-radius: 14px !important; font-size: 13px !important; line-height: 1.4; }
#root-banner.hidden { display: none !important; }
@media (max-width: 640px) {
  #wh-bar .lens-pick { display: flex !important; width: 100% !important; }
  #wh-bar .lens-pick > #lens-btn, #wh-bar .lens-pick > .whb-box { flex: 1 1 auto !important; width: auto !important; min-width: 0; }
}
/* /N14-WHEEL */
"""
for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')):
    try: t = open(f, encoding='utf-8').read()
    except FileNotFoundError: continue
    if NEW in t: print(f, 'already'); continue
    if OLD not in t: print(f, 'MISSING: run tools/wheel_controls_n13.py first'); continue
    open(f, 'w', encoding='utf-8').write(t.replace(OLD, NEW, 1)); print(f, 'line moved')
c = open('brand.css', encoding='utf-8').read()
if 'N14-WHEEL' not in c: open('brand.css', 'a', encoding='utf-8').write(CSS); print('brand.css: N14 block added')
else:
    a = c.index('\n/* N14-WHEEL'); b = c.index('/* /N14-WHEEL */') + len('/* /N14-WHEEL */\n')
    if c[a:b] != CSS: open('brand.css', 'w', encoding='utf-8').write(c[:a] + CSS + c[b:]); print('brand.css: N14 block updated')
