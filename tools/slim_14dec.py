#!/usr/bin/env python3
"""SLIM-14DEC (Halley, 14 Dec 2026, 5:39 pm PT: "please slim what can be slimmed while still passing my dad's clumsy
big thumb test"; 5:41 pm: "a site wide slim test"; 5:45 pm: the "X more in older generations" button moves up by the
generations navigator). Same file in all three archives. Idempotent: rerun after adding pages. --check reports drift.

Rule: every tap target stays at least 44 px with clear gaps; what shrinks is padding, bar heights, empty space and
oversized type. The Map of moves (its tool row, side panel and map labels) is left to the thread that is moving the
journey and graveyard maps onto it, so the two changes don't fight.
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "/* SLIM-14DEC", "/* /SLIM-14DEC */"
S = "html body:not(#ff-x):not(#ff-y)"

CSS = f"""/* SLIM-14DEC (Halley, 14 Dec 2026: "slim what can be slimmed while still passing my dad's clumsy big thumb test",
   site wide). tools/slim_14dec.py, same in all three archives. Targets stay 44 px or more with gaps of 6 px or more;
   padding, bar heights, empty space and oversized type shrink. The Map of moves is not touched here. */
/* the header: a little less air above, below and between its rows */
{S} header:has(nav.site-nav) {{ padding-top: 6px !important; padding-bottom: 6px !important; row-gap: 6px !important; }}
@media (max-width: 899px) {{
  {S} header:has(nav.site-nav), {S} .sitebar {{ row-gap: 6px !important; }}
  {S} :is(#pills, #branch-pills, [aria-label="Grandparent Branches"], .fam-phone) {{ gap: 6px !important; }}
}}
/* the bar under the header, on every page that has one */
{S} :is(#wh-bar, #tl-bar, #disc-sub, .bar.plbar, body > .bar, .bar.fl-bar) {{ padding-top: 4px !important; padding-bottom: 4px !important; }}
/* the one search spot follows the bar up */
{S} :is(#wh-bar .tlb-row > .relative:has(#search-input), #tl-search-box, #pl-sbox)[style], {S} :is(#wh-bar .tlb-row > .relative:has(#search-input), #tl-search-box, #pl-sbox) {{ top: 6px !important; }}
{S} :is(#tl-bar, #wh-bar) .tlb-row + .tlb-row {{ margin-top: 4px !important; padding-top: 4px !important; }}
{S} #disc-sub :is(.seg, nav, [role=tablist]):not(#ff-lines) {{ padding: 2px !important; }}
{S} #tl-bar .inline-flex.p-0\\.5 {{ padding: 0 !important; }}
/* the Wheel: on a wide screen Family lines joins the Colour by / Depth row (room is kept for the "older · Show" button,
   so the row never changes height), and the key row sits closer */
@media (min-width: 1380px) {{
  html:not(.ff-big) body:not(#ff-x):not(#ff-y) #wh-bar .tlb-row:has(> .tlb-right) {{ flex-wrap: nowrap !important; min-height: 44px !important; align-content: center !important; }}
  html:not(.ff-big) body:not(#ff-x):not(#ff-y) #wh-bar .tlb-row > #ff-lines {{ flex: 1 1 0 !important; min-width: 0 !important; width: auto !important; }}
}}
{S} #wh-bar #wh-row2 {{ margin-top: 4px !important; padding-top: 4px !important; }}
/* the "X more in older generations" button sits after the Depth arrows; the navigator itself keeps its size */
{S} .lens-pick .a11y-more.ff-more-nav {{ margin-left: 8px !important; }}
{S} .a11y-more {{ min-height: 44px !important; }}
/* the Timeline */
{S} #timeline-scroll {{ padding-top: 8px !important; }}
{S} #tl-top {{ margin-bottom: 8px !important; }}
{S} #share-tl-btn-top {{ min-height: 44px !important; padding-top: 0 !important; padding-bottom: 0 !important; display: inline-flex !important; align-items: center; }}
{S} #timeline-content .space-y-2\\.5 > * + * {{ margin-top: 8px !important; }}
{S} #timeline-content .rounded-xl.border.p-3\\.5 {{ padding: 10px 12px !important; }}
/* count chips: closer icons, one size down */
{S} :is(#line-people-btn, #line-docs-btn, #tl-docs-badge, #tl-count-badge).ff-counts {{ gap: 8px !important; padding-left: 8px !important; padding-right: 8px !important; font-size: 14px !important; }}
{S} :is(#line-people-btn, #line-docs-btn, #tl-docs-badge, #tl-count-badge) .ff-cnt-row {{ gap: 8px !important; }}
@media (max-width: 640px) {{
  {S} :is(#tl-docs-badge, #tl-count-badge).ff-counts {{ padding-left: 4px !important; padding-right: 4px !important; gap: 6px !important; }}
  {S} :is(#tl-docs-badge, #tl-count-badge) .ff-cnt-row {{ gap: 6px !important; }}
  {S} #tl-bar .tlb-row {{ column-gap: 6px !important; }}
  {S} #tl-key-btn {{ padding-left: 12px !important; padding-right: 12px !important; }}
}}
/* Discoveries: the fun-fact box and the three doors */
{S} main#view-cards {{ padding-top: 12px !important; }}
{S} #num-fact.factcard {{ padding: 8px 16px !important; margin: 0 0 14px !important; }}
{S} #view-cards .cards > a.card {{ padding: 18px !important; }}
/* Places */
{S} main#pl {{ padding-top: 12px !important; }}
{S} main#pl > h1 {{ font-size: 32px !important; line-height: 1.1 !important; margin-bottom: 2px !important; }}
{S} main#pl > p.lede {{ margin: 2px 0 8px !important; }}
{S} main#pl .idx > a {{ padding-top: 8px !important; padding-bottom: 8px !important; min-height: 44px; box-sizing: border-box; }}
/* Calendar */
{S} main#calmain {{ padding-top: 10px !important; }}
@media (min-width: 900px) {{ {S} #calmain #grid .day {{ height: 60px !important; min-height: 60px !important; aspect-ratio: auto !important; }} }}
{S} #calmain #day-list article.ev {{ padding: 10px 14px !important; margin-bottom: 8px !important; }}
/* Trading cards and journey pages: the title row */
{S} main#cd {{ padding-top: 8px !important; }}
{S} .cd-head {{ margin-bottom: 8px !important; }}
/* targets that were under 44 px */
{S} .fffb-open {{ min-height: 44px !important; }}
{S} :is(.lens-pick .arr, #wh-bar .arr) {{ min-width: 44px !important; }}
{S} #wh-toggle {{ min-height: 44px !important; }}
{S} .tl-toggle {{ min-height: 44px !important; }}
{S} :is(a.otd-all, #fact-next) {{ min-height: 44px !important; display: inline-flex !important; align-items: center; justify-content: center; }}
{S} .fl-more {{ min-width: 44px !important; }}
{END}"""

WHEEL = [
    ("        b.style.cssText = 'flex:none;min-height:36px;padding:0 14px;border:1px solid #2a1a2c;border-radius:999px;background:#fff;font:600 13px/1 Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer;white-space:nowrap';\n"
     "        b.textContent = n + (n === 1 ? ' more in an older generation' : ' more in older generations') + ' \\u00b7 Show';\n",
     "        b.style.cssText = 'flex:none;min-height:44px;padding:0 14px;border:1px solid #2a1a2c;border-radius:999px;background:#fff;font:600 13px/1 Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer;white-space:nowrap';\n"
     "        const full = n + (n === 1 ? ' more in an older generation' : ' more in older generations');\n"
     "        // SLIM-14DEC (Halley, 14 Dec 5:45 pm PT): on a computer it sits up by the Depth arrows as \"6 older · Show\"\n"
     "        const nav = a11yPhone() ? null : g.closest('.whb-box'), after = nav && nav.nextElementSibling;\n"
     "        b.textContent = after ? `${n} older \\u00b7 Show` : full + ' \\u00b7 Show';\n"
     "        if (after) { b.classList.add('ff-more-nav'); b.title = full; b.setAttribute('aria-label', full + '. Show them'); }\n"),
    ("        document.querySelectorAll('#wh-lens-row .a11y-more').forEach((x) => x.remove());\n",
     "        document.querySelectorAll('.a11y-more').forEach((x) => x.remove());\n"),
    ("        row.prepend(b);   // first in the row: at the end it would sit past the fade on a phone, out of sight\n"
     "        row.scrollLeft = 0;\n",
     "        if (b.classList.contains('ff-more-nav')) g.closest('.whb-box').nextElementSibling.after(b);\n"
     "        else { row.prepend(b);   // first in the row: at the end it would sit past the fade on a phone, out of sight\n"
     "        row.scrollLeft = 0; }\n"),
]

def apply_css(check):
    p = ROOT / "brand.css"; s = p.read_text()
    if START in s:
        i = s.index(START); j = s.index(END) + len(END); t = s[:i] + CSS + s[j:]
    else:
        t = s.rstrip("\n") + "\n" + CSS + "\n"
    return report(p, s, t, check)

def apply_wheel(check):
    out = []
    for p in sorted(x for x in ROOT.glob("wheel*.html") if "trial" not in x.name):   # trial pages are not published
        s = p.read_text(); t = s
        if "function a11yMoreButton" not in t: continue
        for old, new in WHEEL:
            if new in t: continue
            if t.count(old) != 1: out.append(f"{p.name}: anchor not found once: {old[:60]!r}"); break
            t = t.replace(old, new)
        out += report(p, s, t, check)
    return out

def report(p, s, t, check):
    if s == t: return []
    if check: return [f"{p.name}: SLIM-14DEC not applied"]
    p.write_text(t); print("wrote", p.relative_to(ROOT)); return []

if __name__ == "__main__":
    check = "--check" in sys.argv
    probs = apply_css(check) + apply_wheel(check)
    for x in probs: print(x)
    sys.exit(1 if probs else 0)
