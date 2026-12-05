"""QC N11 (Halley, 4 Dec 2026), every Wheel page on every site.
- Depth's < > arrows: at the fewest or most generations, that arrow fades and does nothing; it stays in place and is
  marked disabled for screen readers.
- The Country key's arrows: at either end the arrow fades in place instead of disappearing (nothing shifts).
(The colour key's phone arrows already do this: tools/wheel_key_arrows.py. Colour by's arrows go round in a circle,
so they have no end. The picture viewer also goes round in a circle; that's a question for Halley.)
    python3 -I tools/arrows_fade_n11.py     # from the repo root; safe to run again
"""
import glob
EDITS = [
 ("""        wrap.append(arrow(-1, 'Fewer generations', '&lsaquo;'), gbox, arrow(1, 'More generations', '&rsaquo;'));""",
  """        const fewer = arrow(-1, 'Fewer generations', '&lsaquo;'), more = arrow(1, 'More generations', '&rsaquo;');
        wrap.append(fewer, gbox, more);
        const ends = () => { fewer.setAttribute('aria-disabled', String(gen.selectedIndex <= 0)); more.setAttribute('aria-disabled', String(gen.selectedIndex >= gen.options.length - 1)); };   // N11: arrows fade at the end
        gen.addEventListener('change', ends); ends();"""),
 ("""        const paint = () => { prev.hidden = items.scrollLeft < 4; next.hidden = items.scrollLeft + items.clientWidth >= items.scrollWidth - 4; items.classList.toggle('more', !next.hidden); };""",
  """        const paint = () => { const s = items.scrollLeft < 4, e = items.scrollLeft + items.clientWidth >= items.scrollWidth - 4; prev.setAttribute('aria-disabled', String(s)); next.setAttribute('aria-disabled', String(e)); items.classList.toggle('more', !e); };   // N11: fade in place, don't vanish"""),
]
CSS = """
/* N11-FADE (Halley, 4 Dec 2026; tools/arrows_fade_n11.py): an arrow with nothing further that way fades and stays put. */
#wh-bar .lens-pick .arr[aria-disabled="true"], .cty-arr[aria-disabled="true"] { opacity: .35 !important; cursor: default !important; }
/* /N11-FADE */
"""
for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')):
    try: t = open(f, encoding='utf-8').read()
    except FileNotFoundError: continue
    n = 0
    for a, b in EDITS:
        if b in t: continue
        if a in t: t = t.replace(a, b, 1); n += 1
        else: print(f, 'MISSING:', a.strip()[:60])
    # a faded arrow does nothing
    g = "if (i < 0 || i >= gen.options.length) return;"
    if g in t and 'aria-disabled' in t: pass
    if n: open(f, 'w', encoding='utf-8').write(t)
    print(f, n, 'edits')
c = open('brand.css', encoding='utf-8').read()
if 'N11-FADE' not in c: open('brand.css', 'a', encoding='utf-8').write(CSS); print('brand.css: N11 block added')
