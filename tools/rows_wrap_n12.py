"""QC N12 (Halley's pick 2A, 4 Dec 2026), every family site: a row of pills or keys that doesn't fit wraps onto a
second row, so nothing hides off the side. No side fade, no paging arrows on those rows.
Rows: header branch pills (#branch-pills, #pills, Home's .fam) at every width; the Wheel's colour key (#wh-lens-row)
and Country key (#legend-items, whose More/back arrows go) from 641 px up. On a phone a wrapped Wheel key (Star signs:
14 pills, 6 rows) would leave no room for the wheel itself, so that row keeps its sideways scroll until Halley picks
the phone fallback.
    python3 -I tools/rows_wrap_n12.py     # from the repo root; safe to run again
"""
CSS = """
/* N12-WRAP (Halley's pick 2A, 4 Dec 2026; tools/rows_wrap_n12.py): rows that don't fit wrap; nothing hides off the side. */
html body :is(#branch-pills, #pills, .fam, .fam-phone) {
  flex-wrap: wrap !important; overflow: visible !important; row-gap: 8px; -webkit-mask-image: none !important; mask-image: none !important; }
@media (min-width: 641px) {
  html body :is(#wh-lens-row, #legend-items, #wh-bar #wh-country-row.is-shown) {
    flex-wrap: wrap !important; overflow: visible !important; height: auto !important; row-gap: 8px;
    -webkit-mask-image: none !important; mask-image: none !important; }
  html body :is(#wh-lens-row, #legend-items) > * { flex: 0 0 auto !important; }
  html body :is(#cty-prev, #cty-next) { display: none !important; }
}
/* /N12-WRAP */
"""
c = open('brand.css', encoding='utf-8').read()
if 'N12-WRAP' not in c: open('brand.css', 'a', encoding='utf-8').write(CSS); print('brand.css: N12 block added')
else:
    a = c.index('\n/* N12-WRAP'); b = c.index('/* /N12-WRAP */') + len('/* /N12-WRAP */\n')
    if c[a:b] != CSS: open('brand.css', 'w', encoding='utf-8').write(c[:a] + CSS + c[b:]); print('brand.css: N12 block updated')
    else: print('nothing to change')
