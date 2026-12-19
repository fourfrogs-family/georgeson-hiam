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
/* the "fixed" rule: Family lines is the first thing in the bar on every page (Timeline, Places, Map of moves, Calendar, Discoveries) */
{S} :is(body > .bar, #disc-sub) > #ff-lines {{ order: -1 !important; }}
@media (min-width: 641px) {{ {S} :is(body > .bar:not(.plbar), #disc-sub):has(> #ff-lines) {{ padding-top: 2px !important; }} }}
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
{S} #ff-lines > .a11y-more.ff-more-row {{ flex: none !important; margin-left: 8px !important; }}
{S} #wh-lens-row > .a11y-more.ff-more-row {{ flex: none !important; margin-right: 4px !important; }}
{S} #ff-lines:has(> .ff-more-row) > #fl-chips {{ flex: 1 1 0 !important; min-width: 0 !important; }}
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
/* the Bookshelf: a wider case, so the shelves are fewer and the opening view ends on a whole shelf (Halley, 6:13 pm PT) */
{S} main#view-stories {{ padding-top: 8px !important; }}
{S} #view-stories .crown {{ padding-top: 4px !important; padding-bottom: 4px !important; }}
@media (min-width: 1100px) {{
  {S} main#view-stories {{ width: auto !important; max-width: min(1400px, calc(100% - 48px)) !important; margin-left: auto !important; margin-right: auto !important; }}
}}
/* Places */
{S} main#pl {{ padding-top: 12px !important; }}
{S} main#pl > h1 {{ font-size: 32px !important; line-height: 1.1 !important; margin-bottom: 2px !important; }}
{S} main#pl > p.lede {{ margin: 2px 0 8px !important; }}
{S} main#pl .idx > a {{ padding-top: 8px !important; padding-bottom: 8px !important; min-height: 44px; box-sizing: border-box; }}
/* Calendar */
{S} main#calmain {{ padding-top: 10px !important; }}
@media (min-width: 900px) {{ {S} #calmain #grid .day {{ height: 60px !important; min-height: 60px !important; aspect-ratio: auto !important; }} }}
/* the "fixed" rule (Halley, 14 Dec 6:14 pm PT): the month buttons keep one width and the grid always keeps six weeks of
   room, so Previous, Today, Next and everything under the grid stay put from month to month */
@media (min-width: 641px) {{ {S} .monthhead :is(#prev, #next) {{ min-width: 132px !important; justify-content: center; }} }}
@media (max-width: 640px) {{ {S} .monthhead :is(#prev, #next) {{ min-width: 118px !important; justify-content: center; }} }}
{S} #calmain #grid {{ grid-template-rows: auto repeat(6, minmax(50px, auto)) !important; }}
@media (min-width: 900px) {{ {S} #calmain #grid {{ grid-template-rows: auto repeat(6, 60px) !important; }} }}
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
{S} .mf-btn {{ min-height: 44px !important; }}
/* the 44 px arrows take their extra width from inside the name boxes, so both navigators fit one row as before;
   a long lens name wraps to two lines rather than being cut */
@media (min-width: 701px) {{
  {S} #wh-bar .lens-pick > #lens-btn {{ width: 306px !important; padding-left: 28px !important; padding-right: 6px !important; gap: 6px !important; }}
  {S} #wh-bar #lens-btn > span {{ white-space: normal !important; line-height: 1.15 !important; display: -webkit-box !important; -webkit-box-orient: vertical; -webkit-line-clamp: 2; text-overflow: clip !important; }}
  {S} #wh-bar .lens-pick > .whb-box {{ width: 192px !important; padding-left: 28px !important; padding-right: 6px !important; min-width: 0 !important; flex: 0 0 auto !important; }}
}}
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
    ("        row.scrollLeft = 0; }\n      }, 0);\n    }\n    function lensKey() {\n",
     "        row.scrollLeft = 0; }\n        ffMoreFit();\n      }, 0);\n    }\n"
     "    // SLIM-14DEC: if the button would make the Depth row wrap, it sits at the end of the Family lines row instead\n"
     "    function ffMoreFit() {\n"
     "      const b = document.querySelector('.a11y-more.ff-more-nav'), g = document.getElementById('gen-select'), nav = g && g.closest('.whb-box');\n"
     "      if (!b || !nav || !nav.nextElementSibling) return;\n"
     "      if (b.previousElementSibling !== nav.nextElementSibling) nav.nextElementSibling.after(b);\n"
     "      b.classList.remove('ff-more-row');\n"
     "      const fl = document.getElementById('ff-lines'), kr = document.getElementById('wh-lens-row');\n"
     "      const top0 = (document.querySelector('#wh-bar .lens-pick') || nav).getBoundingClientRect().top + 20;   // a wrapped row sits ~45 px lower; centred items differ by a few px\n"
     "      if (b.getBoundingClientRect().top <= top0 && ![].some.call((b.closest('.tlb-row') || b.parentElement).querySelectorAll(':scope > *, :scope > * > *'), (c) => c !== b && c.offsetParent && !/absolute|fixed/.test(getComputedStyle(c).position) && c.getBoundingClientRect().top > top0)) return;   // Halley 19 Dec: nothing else in the row (Edit Wheel) may wrap because of it\n"
     "      if (fl && fl.offsetParent) { fl.appendChild(b); b.classList.add('ff-more-row'); }   // end of the Family lines row\n"
     "      else if (kr && kr.offsetParent) { kr.prepend(b); kr.scrollLeft = 0; b.classList.add('ff-more-row'); }   // no Family lines row (Family Home navigation): first in the key row\n"
     "    }\n"
     "    window.addEventListener('resize', () => ffMoreFit());\n"
     "    window.ffMoreFit = ffMoreFit;   // ff-wheel-edit.js calls this after it adds Edit Wheel to the row\n"
     "    function lensKey() {\n"),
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

DISC = [
    ("    var h = Math.max(phone ? 140 : 150, Math.min(phone ? 192 : 200, 60 + Math.round(n * 7.2)));\n",
     "    var top = phone ? 192 : (shelf.hmax || 200);   // SLIM-14DEC: the tallest book follows the shelf height that fits the screen\n"
     "    var h = Math.max(Math.min(phone ? 140 : 150, top - 50), Math.min(top, 60 + Math.round(n * 7.2)));\n"),
    ("      return '<div class=\"shelfrow\">' + (state.draft",
     "      return '<div class=\"shelfrow\"' + (shelf.hmax ? ' style=\"height:' + (shelf.hmax + 16) + 'px\"' : '') + '>' + (state.draft"),
    ("    shelf.width = box.clientWidth;\n",
     "    shelf.width = box.clientWidth; shelf.vh = window.innerHeight;\n"
     "    if (shelfFit()) return;\n"),
    ("    if (state.view === 'stories' && document.getElementById('st-list').clientWidth !== shelf.width) packShelves();\n",
     "    if (state.view === 'stories' && (document.getElementById('st-list').clientWidth !== shelf.width || window.innerHeight !== shelf.vh)) packShelves();\n"),
    ("  function closeBook(refocus) {\n",
     "  /* SLIM-14DEC (Halley, 14 Dec 6:13 pm PT: the Bookshelf opened with a bit of the last shelf cut off): on a computer the\n"
     "     shelves take a height that makes the first screen end on a whole shelf, taller or shorter (books 150 to 260 px). */\n"
     "  function shelfFit() {\n"
     "    if (shelf.fitting || window.innerWidth <= 640 || document.documentElement.classList.contains('ff-big')) return false;\n"
     "    var rows = document.querySelectorAll('#st-list .shelfrow'); if (rows.length < 2) return false;\n"
     "    var cur = shelf.hmax || 200, rowH = rows[0].offsetHeight, over = rowH - cur;\n"
     "    var top = rows[0].getBoundingClientRect().top + window.scrollY, avail = window.innerHeight - top - 2;\n"
     "    if (rows.length * rowH <= avail) return false;\n"
     "    var k = Math.floor(avail / rowH), left = avail - k * rowH; if (k >= 1 && (left <= 6 || left >= rowH - 6)) return false;   // already ends on a shelf\n"
     "    var down = Math.floor(avail / (k + 1) - over), up = k >= 1 ? Math.floor(avail / k - over) : 0;\n"
     "    var want = down >= 150 ? down : (up && up <= 260 ? up : cur);\n"
     "    if (Math.abs(want - cur) < 4) return false;\n"
     "    shelf.hmax = want; shelf.fitting = true; try { packShelves(); } finally { shelf.fitting = false; }\n"
     "    return true;\n"
     "  }\n"
     "  window.addEventListener('load', function () { setTimeout(function () { var v = document.getElementById('view-stories'); if (v && !v.hidden) packShelves(); }, 250); });   // after the header and fonts settle\n"
     "  function closeBook(refocus) {\n"),
]

def apply_disc(check):
    out = []
    p = ROOT / "discoveries.html"
    if not p.exists(): return out
    s = p.read_text(); t = s
    for old, new in DISC:
        if new in t: continue
        if t.count(old) != 1: out.append(f"{p.name}: anchor not found once: {old[:60]!r}"); return out
        t = t.replace(old, new)
    return out + report(p, s, t, check)

# Halley's cards, 14 Dec 2026 6:38 pm PT: the menu calls the Wheel by its own name ("Family Wheel", "Wheel" on a phone),
# and birth, marriage and death use the "Tree of life" icons (a sprout, two joined branches, a falling leaf): no
# religious sign by default.
NAV = ('<span class="ff-lg">Family tree</span><span class="ff-sm">Tree</span>',
       '<span class="ff-lg">Family Wheel</span><span class="ff-sm">Wheel</span>')
ICONS = [
    ("""  Birth: IC('<path d="M12 21c4 0 7-3 7-7 0-5-4-6-7-11-3 5-7 6-7 11 0 4 3 7 7 7z" transform="rotate(180 12 12)"/><path d="M12 3v3"/>'),""",
     """  Birth: IC('<path d="M8 20h8M12 20v-7M12 13c0-3.5 2.5-6 6.5-6 0 3.8-2.6 6-6.5 6zM12 15c-.5-2.5-2.3-4-5-4 0 2.6 1.9 4 5 4z"/>'),   // Tree of life: a sprout"""),
    ("""  Marriage: IC('<circle cx="9" cy="13" r="5.500"/><circle cx="15" cy="13" r="5.500"/>'),""",
     """  Marriage: IC('<path d="M12 21v-6M12 15L7 9M12 15l5-6M7 9c-3 0-4-2-4-5 3 0 4.5 2 4 5zM17 9c3 0 4-2 4-5-3 0-4.5 2-4 5z"/>'),   // two branches joined"""),
    ("""  Death: IC('<path d="M12 4v16M7 9h10"/>'),""",
     """  Death: IC('<path d="M6 18c0-7 4-12 12-12 0 8-5 12-12 12zM6 18l6-6M4 21l2-3"/>'),   // a falling leaf"""),
]

def apply_names_icons(check):
    out = []
    for p in sorted(ROOT.glob("*.html")):
        if "trial" in p.name: continue
        s = p.read_text(); t = s.replace(NAV[0], NAV[1])
        if p.name == "calendar.html":
            for old, new in ICONS:
                if new in t: continue
                if t.count(old) != 1: out.append(f"{p.name}: icon anchor not found once: {old[:40]!r}"); break
                t = t.replace(old, new)
        out += report(p, s, t, check)
    return out

def report(p, s, t, check):
    if s == t: return []
    if check: return [f"{p.name}: SLIM-14DEC not applied"]
    p.write_text(t); print("wrote", p.relative_to(ROOT)); return []

if __name__ == "__main__":
    check = "--check" in sys.argv
    probs = apply_css(check) + apply_wheel(check) + apply_disc(check) + apply_names_icons(check)
    for x in probs: print(x)
    sys.exit(1 if probs else 0)
