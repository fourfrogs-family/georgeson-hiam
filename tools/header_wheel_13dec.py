#!/usr/bin/env python3
"""Header and Wheel stay put (Halley, 13 Dec 2026, 12:27 pm PT). Same file in all three archives; safe to rerun.

  python3 tools/header_wheel_13dec.py          # apply
  python3 tools/header_wheel_13dec.py --check  # exit 1 if anything is not applied

What it does:
  1. Wheel: the grandparents' ring uses the same type as every other ring (it was Playfair Display).
  2. Wheel: one size whether or not a person's card is open. It is sized to fit beside the card, so opening a card
     only slides it sideways; it never grows, shrinks or moves up or down.
  3. brand.css block HDR-13DEC: one header on every page (the same rows and spots for Home, Bigger text, the menu,
     My account and the branch names), the branch row's height kept before the pills are drawn (no jump while the
     page loads), Discoveries' own tabs under the branch names, and one spot for search.
  4. brand.js block HDR-13DEC: the My account button and its list of the nine account sections (Halley's pick A),
     and the Wheel's branch pills in the key row (Halley, 15 Dec 2026).
  5. Every page's brand.css / brand.js tag moves to ?v=20261213hdr so browsers fetch the new files.
"""
import pathlib, re, sys

# Version tags: pages carry each local file's fingerprint (tools/version_tags.py), so this tool and that one agree.
import importlib.util as _ilu, os as _os
_vts = _ilu.spec_from_file_location('ff_version_tags', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'version_tags.py'))
_vtm = _ilu.module_from_spec(_vts); _vts.loader.exec_module(_vtm); stamp = _vtm.stamp

ROOT = pathlib.Path(__file__).resolve().parent.parent
TAG = "20261214y"
CHECK = "--check" in sys.argv
problems = []

# ---------------------------------------------------------------- 1 + 2: wheel pages
FONT_OLD = """            .attr('font-weight', d.gen === 3 ? '600' : '500')
            .attr('font-family', d.gen === 3 ? '"Playfair Display", Georgia, serif' : 'Inter, sans-serif')"""
FONT_NEW = """            .attr('font-weight', '500')
            .attr('font-family', 'Inter, sans-serif')   // HDR-13DEC: every ring in the same type (Halley, 13 Dec)"""

FIT_OLD = """    function fitChartToViewport(animate = true) {
      const container = document.getElementById('chart-container');
      const w = container.clientWidth || 800;
      const h = container.clientHeight || 600;
      const outerR = 460;
"""
FIT_NEW = """    // HDR-13DEC (Halley, 13 Dec 2026): the wheel stays put. On a wide screen (1200 px and up) the person's card takes a column
    // on the right, so the wheel is always sized to fit beside it: opening or closing a card only slides the wheel sideways,
    // it never grows, shrinks or moves up or down. Under 1200 px (phones and tablets) the card slides over the wheel,
    // so nothing moves and the wheel keeps its full size (06 F-hdr-a).
    function wheelFitBox() {
      const container = document.getElementById('chart-container');
      const panel = document.getElementById('dossier-panel');
      const w = container.clientWidth || 800;
      const h = container.clientHeight || 600;
      const beside = !!panel && getComputedStyle(panel).position !== 'absolute' && window.matchMedia('(min-width: 640px)').matches;
      if (!beside) return { w, h, cx: w / 2 };
      const open = !panel.classList.contains('dossier-closed');
      const cardW = open ? panel.offsetWidth : (window.matchMedia('(min-width: 1024px)').matches ? 420 : 390);
      const full = open ? w + cardW : w;
      return { w: Math.max(240, full - cardW), h, cx: open ? w / 2 : full / 2 };
    }
    // HDR-13DEC: if the space for the wheel changes height after it is drawn (the shared footer and header finish
    // loading after the wheel), fit again at once, so the wheel settles where it will stay instead of jumping later.
    let wheelBoxH = 0;
    function watchWheelHeight() {
      const c = document.getElementById('chart-container');
      if (!c || !window.ResizeObserver || c.dataset.ffWatch) return;
      c.dataset.ffWatch = '1'; wheelBoxH = c.clientHeight;
      new ResizeObserver(() => { if (c.clientHeight !== wheelBoxH) { wheelBoxH = c.clientHeight; fitChartToViewport(false); } }).observe(c);
    }
    function fitChartToViewport(animate = true) {
      watchWheelHeight();
      const box = wheelFitBox();
      const w = box.w;
      const h = box.h;
      const outerR = 460;
"""
FIT_TX_OLD = "        tx = w / 2;\n"
FIT_TX_NEW = "        tx = box.cx;\n"
A11Y_OLD = """      const c = document.getElementById('chart-container'), w = (c && c.clientWidth) || 800, h = (c && c.clientHeight) || 600, R = 460;"""
A11Y_NEW = """      const b = wheelFitBox(), w = b.w, h = b.h, R = 460;   // HDR-13DEC: the same box as fitChartToViewport"""


def wheel_page(path):
    s = path.read_text(encoding="utf-8")
    if "id=\"fan-svg\"" not in s:
        return
    t = s
    if FONT_OLD in t:
        t = t.replace(FONT_OLD, FONT_NEW)
    elif FONT_NEW not in t and "d.gen === 3 ? '\"Playfair Display\"" in t:
        problems.append(f"{path.name}: grandparent font line not in the expected form")
    if FIT_OLD in t:
        a = t.index(FIT_OLD)
        b = t.index("const t = d3.zoomIdentity.translate(tx, ty).scale(scale);", a)
        body = t[a:b].replace(FIT_OLD, FIT_NEW).replace(FIT_TX_OLD, FIT_TX_NEW)
        t = t[:a] + body + t[b:]
    elif "function wheelFitBox()" not in t:
        problems.append(f"{path.name}: fitChartToViewport not in the expected form")
    if A11Y_OLD in t:
        t = t.replace(A11Y_OLD, A11Y_NEW)
    if t != s:
        if CHECK:
            problems.append(f"{path.name}: wheel changes not applied")
        else:
            path.write_text(t, encoding="utf-8")


# ---------------------------------------------------------------- 3 + 4: shared blocks
CSS_BLOCK = r"""/* HDR-13DEC (Halley, 13 Dec 2026, 12:27 pm PT: "the menu is jumping around. we need it as consistent as possible across
   all pages"). tools/header_wheel_13dec.py, same in all three archives. One header on every page:
   computer: Home, Bigger text | branch names | the menu, My account. Phone: the branch names; Home, Bigger text,
   My account; the menu; then anything that belongs to the page (Discoveries' own tabs). The phone order follows the
   founder's 7 Dec call for scrolling pages (the branch names scroll away, Home and the menu stay on screen) and now
   holds on the Wheel, StoryMap and the archive home page too. Search: one spot on every page. */
/* the branch row keeps its height before the pills are drawn, so nothing below it jumps while the page loads */
html body header:has(nav.site-nav) :is(#pills, #branch-pills, [aria-label="Grandparent Branches"]) { min-height: 44px; }
/* the same dot in every pill, so the names wrap the same way on every page */
html body #branch-pills > button > span:first-child:not(:last-child), html body :is(.fam, .fam-phone) a i { width: 9px !important; height: 9px !important; flex: none; }
/* My account */
html body .ff-acct-w { position: relative; flex: none; }
html body .ff-acct { display: inline-flex; align-items: center; justify-content: center; gap: 7px; height: 44px; min-width: 44px;
  padding: 0 12px; border-radius: 999px; border: 1px solid #e4dccf; background: #fff; color: #2a1a2c; cursor: pointer;
  font: 500 15px/1 Inter, system-ui, sans-serif; box-sizing: border-box; }
html body .ff-acct svg { width: 18px; height: 18px; flex: none; }
html body .ff-acct[aria-expanded="true"] { background: #351F38; border-color: #351F38; color: #fff; }
html body .ff-acct-menu { position: absolute; right: 0; top: calc(100% + 6px); z-index: 60; width: 264px; max-width: calc(100vw - 16px);
  background: #fff; border: 1px solid #e4dccf; border-radius: 12px; box-shadow: 0 10px 28px rgba(42,26,44,.16); padding: 6px; box-sizing: border-box;
  font: 400 15px/1.3 Inter, system-ui, sans-serif; color: #2a1a2c; text-align: left; }
html body .ff-acct-menu[hidden] { display: none; }
html body .ff-acct-menu h2 { margin: 6px 10px 4px; font: 600 13px/1.2 Inter, system-ui, sans-serif; color: #4a4250; }
html body .ff-acct-menu ul { list-style: none; margin: 0; padding: 0; }
html body .ff-acct-menu :is(a, button, .ff-acct-soon) { display: flex; align-items: center; justify-content: space-between; gap: 8px; width: 100%;
  min-height: 44px; padding: 0 10px; border: 0; border-radius: 8px; background: none; color: inherit; font: inherit; text-align: left;
  text-decoration: none; box-sizing: border-box; cursor: pointer; }
html body .ff-acct-menu :is(a, button):hover { background: #f3efe6; }
html body .ff-acct-menu .ff-acct-soon { cursor: default; color: #4a4250; }
html body .ff-acct-menu .ff-acct-soon em { font: 500 13px/1 Inter, system-ui, sans-serif; font-style: normal; color: #4a4250;
  background: #f3efe6; border-radius: 999px; padding: 4px 8px; }
html body .ff-acct-menu .ff-acct-sep { height: 1px; background: #e4dccf; margin: 4px 6px; }
@media (min-width: 900px) {
  html body :is(header, .sitebar) .ff-acct-w { order: 4; }
}
/* the archive home page on a computer: its branch links sit in the header (never in a separate row under it) */
@media (min-width: 900px) {
  html body .fam.fam-phone { display: none !important; }
  html body .sitebar > .fam:not(.fam-phone) { display: flex !important; flex-wrap: wrap !important; gap: 6px !important; }
  html body .sitebar { height: auto !important; min-height: 60px !important; }
}
/* the archive home page on a computer: the branch links take the second row under Home, as the pills do on every page */
@media (min-width: 900px) and (max-width: 1359px) {
  html body .sitebar > .fam { order: 5 !important; flex: 0 0 calc(100% + 239px) !important; margin-left: -239px !important; flex-wrap: wrap; }
}
@media (max-width: 1099px) { html body .ff-acct { padding: 0; width: 44px; } html body .ff-acct .w { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; } }
@media (max-width: 899px) {
  /* the Wheel's header has two wrapper boxes the other pages don't: they step aside, so its rows land where every page's do */
  html body header:has(nav.site-nav) > div:has(nav.site-nav), html body header > div > div:has(> nav.site-nav) { display: contents !important; }
  html body header:has(nav.site-nav) { display: flex !important; flex-wrap: wrap !important; align-items: center !important; }
  html body header:has(nav.site-nav) > div > div:has(> #branch-emblem) { display: none !important; }
  html body :is(header, .sitebar) .site-home { order: -6 !important; }
  html body :is(header, .sitebar) .ff-textsize { order: -5 !important; margin-left: auto !important; }
  html body :is(header, .sitebar) .ff-acct-w { order: -4 !important; }
  html body :is(header, .sitebar) nav.site-nav { order: -2 !important; flex: 0 0 100% !important; }
  /* the archive home page: the same rows, and its branch links in the same spot as the pills */
  html body .sitebar { display: flex !important; flex-wrap: wrap !important; align-items: center !important; justify-content: flex-start !important;
    height: auto !important; padding: 8px 16px !important; row-gap: 8px !important; column-gap: 8px !important; }
  html body .sitebar .site-home { margin: 0 !important; }
  html body .fam-phone { display: flex !important; flex-wrap: wrap !important; justify-content: flex-start !important; gap: 6px !important;
    overflow: visible !important; padding: 8px 16px 0 !important; margin: 0 !important; min-height: 44px; align-content: flex-start; box-sizing: content-box; }
  html body .fam.fam-phone { padding-top: 8px !important; padding-bottom: 0 !important; border-bottom: 0 !important; }
  html body .sitebar { border-bottom: 1px solid #e4dccf !important; }
  html body .fam-phone a { flex: 1 1 auto !important; justify-content: center; padding: 0 10px !important; font-size: 15px !important; }
  html body .fam-phone .pl-long { display: none !important; }
  html body header:has(nav.site-nav) :is(#pills, #branch-pills, [aria-label="Grandparent Branches"]) { min-height: 44px; align-content: flex-start; order: -8 !important; }
  html body > header.top.top > .lead, html body > header.top.ffsh > .lead { order: -8 !important; }
  /* Discoveries' own tabs come after the branch names, so the names sit in the same spot on every page
     (Halley 13 Dec; was before them, owner 3 Dec C4) */
  html body > header.top.top > #disc-sub, html body > header.top.ffsh > #disc-sub { order: 6 !important; }
}
/* two rows of branch names are kept only where they can wrap (under 600 px); wider, one row, so the Wheel keeps its size */
@media (max-width: 599px) {
  html body .fam-phone, html body header:has(nav.site-nav) :is(#pills, #branch-pills, [aria-label="Grandparent Branches"]) { min-height: 94px; }
}
@media (max-width: 380px) { /* after the phone block, so it wins */ html body .sitebar { padding-left: 8px !important; padding-right: 8px !important; } html body .fam-phone { padding-left: 8px !important; padding-right: 8px !important; } }
/* Search: one spot on every page that has it (Family tree, Timeline, Places). Computer: the right end of the first row
   under the header. Phone, and Bigger text under 1100 px: the first row under the header, full width (06 F-hdr-b). */
html body :is(#wh-bar, #tl-bar, .plbar) { position: relative; }
html body :is(#wh-bar .tlb-row > .relative:has(#search-input), #tl-search-box, #pl-sbox) {
  box-sizing: border-box !important; height: 44px !important; margin: 0 !important; }
html body #wh-bar .tlb-row > .relative:has(#search-input) > div:first-child { width: 100% !important; max-width: none !important; }
html body :is(#wh-bar .tlb-row > .relative:has(#search-input) > div:first-child, #tl-search-box, #pl-sbox) {
  display: flex !important; align-items: center !important; height: 44px !important;
  box-sizing: border-box !important; padding: 0 12px !important; background: #fff !important; border: 1px solid #e4dccf !important; border-radius: 8px !important; }
html body :is(#search-input, #tl-search-input, #pl-q) { font: 400 15px/1.2 Inter, system-ui, sans-serif !important; min-width: 0; flex: 1 1 auto; height: 40px; border: 0 !important; background: transparent !important; }
@media (min-width: 701px) {
  html:not(.ff-big) body :is(#wh-bar .tlb-row > .relative:has(#search-input), #tl-search-box, #pl-sbox) {
    position: absolute !important; top: 10px !important; right: 24px !important; left: auto !important; width: 280px !important; }
  html:not(.ff-big) body :is(#wh-bar > .tlb-row:first-child, #tl-bar > .tlb-row:first-child, .plbar) { padding-right: 296px !important; min-height: 44px; }
}
@media (min-width: 1100px) {
  html.ff-big body :is(#wh-bar .tlb-row > .relative:has(#search-input), #tl-search-box, #pl-sbox) {
    position: absolute !important; top: 10px !important; right: 24px !important; left: auto !important; width: 280px !important; }
  html.ff-big body :is(#wh-bar > .tlb-row:first-child, #tl-bar > .tlb-row:first-child, .plbar) { padding-right: 296px !important; min-height: 44px; }
}
@media (max-width: 700px) {
  html body :is(#wh-bar .tlb-row > .relative:has(#search-input), #tl-search-box, #pl-sbox) {
    position: relative !important; order: -10 !important; flex: 0 0 100% !important; width: 100% !important; }
  html body :is(#wh-bar > .tlb-row:first-child, #tl-bar > .tlb-row:first-child, .plbar) { flex-wrap: wrap !important; }
  html body :is(#wh-bar, #tl-bar, .plbar) { padding-left: 16px !important; padding-right: 16px !important; }
}
/* Bigger text on screens under 1100 px: the search box takes the first row, full width, so nothing covers it (06 F-hdr-b) */
@media (min-width: 701px) and (max-width: 1099px) {
  html.ff-big body :is(#wh-bar .tlb-row > .relative:has(#search-input), #tl-search-box, #pl-sbox) {
    position: relative !important; order: -10 !important; flex: 0 0 100% !important; width: 100% !important; }
  html.ff-big body :is(#wh-bar > .tlb-row:first-child, #tl-bar > .tlb-row:first-child, .plbar) { flex-wrap: wrap !important; }
}
@media (max-width: 380px) { html body :is(#wh-bar, #tl-bar, .plbar) { padding-left: 8px !important; padding-right: 8px !important; } }
/* Wheel, 640-1199 px (06 F-hdr-a): the person's card slides over the wheel, as on a phone, so the wheel keeps its full
   size and nothing moves. From 1200 px the card takes its own column and the wheel is sized to fit beside it. */
@media (min-width: 640px) and (max-width: 1199px) {
  html body :has(> #dossier-panel) { position: relative; }
  html body #dossier-panel { position: absolute !important; top: 0; right: 0; bottom: 0; z-index: 30; box-shadow: -8px 0 24px rgba(42,26,44,.14); }
}
/* the Wheel's family-lines row is added a moment after the page draws: its room is kept from the start */
@media (min-width: 701px) { html:has(script[src*="family-lines.js"]) body #wh-bar > .tlb-row:first-child { min-height: 96px; align-content: flex-start; } }
@media (max-width: 640px) {
  html:has(script[src*="family-lines.js"]) body #wh-toggle-row { min-height: 90px; flex-wrap: wrap; align-content: flex-start; }
  /* the phone's "Search and filters" row is made by the page's script: its room is kept until it arrives */
  html body main:has(> #chart-container):not(:has(> #wh-toggle-row)) { padding-top: 32px; }
  html:has(script[src*="family-lines.js"]) body main:has(> #chart-container):not(:has(> #wh-toggle-row)) { padding-top: 90px; }
}
/* My account is added by brand.js a moment after the page draws: its room beside the menu is kept from the start */
@media (min-width: 900px) { html body :is(header, .sitebar) nav.site-nav:not(:has(.ff-acct-w)) { padding-right: 44px !important; } }
/* On a computer, My account is a person icon at the right end of the dark menu bar (Halley, 13 Dec 3:08 pm PT: as its own
   button it dropped to a row of its own on some screens). It takes 44 px, so it never wraps. Phones keep their row. */
@media (min-width: 900px) {
  html body nav.site-nav > .ff-acct-w { display: flex; align-items: center; order: 99; }
  html body nav.site-nav .ff-acct { width: 44px; padding: 0; border: 0; background: transparent; color: var(--ff-cream, #f6f1e7); }
  html body nav.site-nav .ff-acct:hover { background: rgba(255,255,255,.14); }
  html body nav.site-nav .ff-acct[aria-expanded="true"] { background: var(--ff-lime, #d4e157); color: #2a1a2c; }
  html body nav.site-nav .ff-acct svg { width: 20px; height: 20px; }
  html body nav.site-nav .ff-acct .w { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  html body nav.site-nav .ff-acct-menu { text-align: left; color: #2a1a2c; }
}
@media (max-width: 899px) { html body :is(header, .sitebar):not(:has(.ff-acct-w)) .ff-textsize { margin-right: 52px !important; } }
/* Brand pass, stage 2 (13 Dec): a person's name that links to their card looks like a link, in the text's own colour;
   the Bookshelf's "Sort the shelf" label meets the 13 px floor (a11y B3). */
html body a.ff-person { color: inherit; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: .2em; }
html body a.ff-person:hover { text-decoration-thickness: 2px; }
html body .sortlab { font-size: 13px !important; }
/* Journey maps (Halley, 13 Dec 3:00 pm PT: "this header is just still way too big ... use the real estate wisely"):
   Back, the title, the line under it and Map / Line diagram share one row; "The history behind these moves" sits at
   the right end of that row and opens as a panel over the map, so the map starts right under the site header. */
@media (min-width: 760px) {
  html body .jmap > .jhead { display: flex !important; align-items: center; flex-wrap: wrap; gap: 4px 12px; min-height: 44px; margin: 0 !important; }
  html body .jmap > .jhead h1 { font-size: 24px !important; line-height: 1.1 !important; margin: 0 !important; flex: 0 1 auto; }
  html body .jmap > .jhead > p { margin: 0 !important; font-size: 14px !important; line-height: 1.3; color: #4a4250; flex: 1 1 220px; min-width: 0; }
  html body .jmap > .jhead .j-views { flex: none !important; flex-basis: auto !important; margin: 0 !important; }
}
@media (min-width: 1000px) {
  html body .jmap:has(> .j-ctx) { position: relative; }
  html body .jmap:has(> .j-ctx) > .jhead { padding-right: 300px; }
  html body .jmap > .j-ctx { position: absolute; top: var(--ff-jtop, 12px); right: var(--ff-jright, 26px); margin: 0 !important; z-index: 20; max-width: none; }
  html body .jmap > .j-ctx summary { white-space: nowrap; padding: 0 4px; }
  html body .jmap > .j-ctx[open] { width: min(560px, calc(100vw - 48px)); background: #fff; border: 1px solid #e4dccf; border-radius: 12px;
    box-shadow: 0 12px 32px rgba(42,26,44,.18); padding: 0 14px 12px; max-height: 60vh; overflow: auto; }
}
/* Counts as number + icon in one compact row (Halley, 13 Dec 4:13 pm PT); brand.js HDR-13DEC writes the icons */
html body:not(#ff-x):not(#ff-y) :is(.ff-count-row, .ov-counts) { display: flex !important; flex-wrap: wrap; align-items: center; gap: 4px 6px; }
html body:not(#ff-x):not(#ff-y) :is(#line-people-btn, #line-docs-btn, #tl-docs-badge, #tl-count-badge, .ov-count).ff-counts {
  display: inline-flex !important; align-items: center; gap: 12px; min-height: 44px; min-width: 44px; margin: 0 !important;
  padding: 0 10px !important; border: 1px solid #e4dccf !important; border-radius: 999px !important; background: #fff !important;
  color: #2a1a2c !important; font: 600 15px/1 Inter, system-ui, sans-serif !important; text-decoration: none !important; white-space: nowrap; }
html body:not(#ff-x):not(#ff-y) #tl-count-badge.ff-counts { border-color: transparent !important; background: transparent !important; padding: 0 4px !important; }
html body:not(#ff-x):not(#ff-y) :is(#line-people-btn, #line-docs-btn, #tl-docs-badge, .ov-count).ff-counts:hover { border-color: #2a1a2c !important; }
html body .ff-cnt { display: inline-flex; align-items: center; gap: 4px; }
html body .ff-cnt-row { display: inline-flex; align-items: center; gap: 12px; }
html body .ff-cnt-sr { position: absolute !important; width: 1px !important; height: 1px !important; margin: -1px !important; padding: 0 !important; overflow: hidden !important; clip: rect(0 0 0 0) !important; white-space: nowrap !important; border: 0 !important; }
html body .ff-ic { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
/* The Wheel's colour key is always one row of the same height, with arrows at both ends, as on a phone (Halley, 13 Dec
   2:26 pm PT: Star signs pushed the Wheel down, Branch pulled it up). Before, the key wrapped on a computer (pick 2A,
   4 Dec), so its height changed with each colouring. Coloured by branch, the row holds a one-line note instead. */
html body #wh-bar #wh-row2 { min-height: 46px; }
html body #wh-bar #wh-row2#wh-row2#wh-row2:not(#ff-x) { display: flex !important; }   /* beats N22-PILLS, which closed it up when coloured by branch */
html body #wh-bar :is(#wh-lens-row, #wh-country-row.is-shown, .ff-keyrow) { height: 46px !important; box-sizing: border-box !important; }
@media (min-width: 641px) {
  html body #wh-bar :is(#wh-lens-row, #legend-items, #wh-country-row.is-shown) {
    flex-wrap: nowrap !important; overflow-x: auto !important; overflow-y: hidden !important; row-gap: 0; scrollbar-width: none; }
  html body #wh-bar :is(#wh-lens-row, #legend-items) > * { flex: 0 0 auto !important; }
  html body #wh-bar .ff-keyrow > .ff-key-arr { display: inline-flex !important; }
  html body #wh-bar :is(#cty-prev, #cty-next) { display: inline-flex !important; align-items: center; }
}
html body #wh-bar .ff-keyrow:has(> #wh-lens-row[style*="none"]) { display: none !important; }
html body #ff-branch-note { display: none; align-items: center; gap: 8px; min-height: 46px; margin: 0; min-width: 0; font: 400 14px/1.3 Inter, system-ui, sans-serif; color: #4a4250; }
html body #wh-keys:has(#wh-lens-row[style*="none"]):not(:has(#wh-country-row.is-shown)) #ff-branch-note { display: flex; }
/* the branch pills (Halley, 15 Dec 2026): the Origin pattern's pills and arrows, the same size and place */
html body #ff-branch-note .ff-bp-row { flex: 1 1 auto; min-width: 0; display: flex; align-items: center; gap: 6px; flex-wrap: nowrap; overflow-x: auto; overflow-y: hidden; scrollbar-width: none; scroll-behavior: smooth; }
html body #ff-branch-note .ff-bp-row::-webkit-scrollbar { display: none; }
html body #ff-branch-note .ff-bp-row.more { -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 36px), transparent); mask-image: linear-gradient(to right, #000 calc(100% - 36px), transparent); }
html body #ff-branch-note .ff-bp { flex: none; display: inline-flex; align-items: center; gap: 6px; padding: 4px 11px; border-radius: 999px; font: 600 12px/1.3 Inter, system-ui, sans-serif; border: 1px solid #E2DDD3; background: #fff; color: #1E2421; cursor: pointer; white-space: nowrap; transition: background-color .15s, border-color .15s; }
html body #ff-branch-note .ff-bp[aria-pressed="true"] { background: var(--ff-purple); border-color: var(--ff-purple); color: #fff; }
html body #ff-branch-note .ff-bp-sw { width: 18px; height: 18px; border-radius: 5px; border: 1px solid rgba(30,36,33,.25); flex-shrink: 0; }
html body #ff-branch-note .ff-bp[aria-pressed="true"] .ff-bp-sw { box-shadow: 0 0 0 1.5px #fff; }
html body #ff-branch-note .ff-bp-arr { display: inline-flex; align-items: center; }
html body #ff-branch-note .ff-bp-arr[aria-disabled="true"] { opacity: .35; cursor: default; }
@media (prefers-reduced-motion: reduce) { html body #ff-branch-note .ff-bp-row { scroll-behavior: auto; } html body #ff-branch-note .ff-bp { transition: none; } }
/* /HDR-13DEC */
"""

JS_BLOCK = r"""/* HDR-13DEC (Halley, 13 Dec 2026, pick A): a My account button in every archive header, beside the menu. It opens the
   nine account sections from the site map. Tester sign-in and Preferences work today; the rest say Coming until they
   are built. tools/header_wheel_13dec.py, same in all three archives. */
(function () {
  var SECTIONS = [
    ["Sign-in and security"], ["My privacy"], ["Preferences", "settings"], ["Helping and helpers"], ["Spaces and roles"],
    ["Plan and billing"], ["Download everything"], ["Legacy and continuity"], ["Close account"]
  ];
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 20.5c1.6-3.6 4.6-5.5 8-5.5s6.4 1.9 8 5.5"/></svg>';
  function add() {
    var nav = document.querySelector("header nav.site-nav, .sitebar nav.site-nav");
    if (!nav || document.querySelector(".ff-acct")) return;
    var wrap = document.createElement("div"); wrap.className = "ff-acct-w";
    var b = document.createElement("button"); b.type = "button"; b.className = "ff-acct";
    b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-controls", "ff-acct-menu"); b.setAttribute("aria-label", "My account");
    b.innerHTML = ICON + '<span class="w">Account</span>';
    var m = document.createElement("div"); m.className = "ff-acct-menu"; m.id = "ff-acct-menu"; m.hidden = true;
    var rows = SECTIONS.map(function (s) {
      if (s[1] === "settings") return '<li><button type="button" class="ffcf-set">' + s[0] + "</button></li>";
      return '<li><span class="ff-acct-soon">' + s[0] + " <em>Coming</em></span></li>";
    }).join("");
    // signed out (Halley, 14 Dec 6:22 pm PT): create an account, or fund / upgrade; pricing stays out of the main menu
    m.innerHTML = '<h2>My account</h2><ul><li><a href="/your-family/#waitlist">Create an account</a></li>' +
      '<li><a href="/pricing/">Fund / upgrade</a></li><li><a href="/sandbox-preview/">Tester sign-in</a></li></ul>' +
      '<div class="ff-acct-sep" role="presentation"></div><ul aria-label="Account sections">' + rows + "</ul>";
    wrap.appendChild(b); wrap.appendChild(m);
    // a computer: inside the dark menu bar, at its right end; a phone: after the menu, beside Bigger text (brand.css)
    var wide = window.matchMedia("(min-width: 900px)");
    function place() { if (wide.matches) { if (wrap.parentElement !== nav) nav.appendChild(wrap); } else if (wrap.parentElement === nav || !wrap.parentElement) nav.insertAdjacentElement("afterend", wrap); }
    place();
    if (wide.addEventListener) wide.addEventListener("change", place); else if (wide.addListener) wide.addListener(place);
    // the archive home page: its phone row of branch links goes above Home, where every other page has its branch names
    var famP = document.querySelector(".fam-phone"), bar = document.querySelector(".sitebar");
    if (famP && bar && famP.compareDocumentPosition(bar) & Node.DOCUMENT_POSITION_PRECEDING) bar.insertAdjacentElement("beforebegin", famP);
    // the phone layout puts it beside Bigger text; on a computer it follows the menu (brand.css HDR-13DEC)
    function show(on) {
      m.hidden = !on; b.setAttribute("aria-expanded", String(on));
      if (on) { var f = m.querySelector("a, button"); if (f) f.focus(); }
    }
    b.addEventListener("click", function () { show(m.hidden); });
    m.addEventListener("click", function (e) { if (e.target.closest("a, button")) show(false); });
    document.addEventListener("click", function (e) { if (!m.hidden && !wrap.contains(e.target)) show(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !m.hidden) { show(false); b.focus(); } });
    wrap.addEventListener("focusout", function (e) { if (!m.hidden && e.relatedTarget && !wrap.contains(e.relatedTarget)) show(false); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", add); else add();
  // Wheel, coloured by branch: the key row is the branch pills, in the look of the Origin pattern's pills (Halley, 15 Dec
  // 2026: "branches need to become clickable pills"). One row, the same place and height as every other key row, with
  // the Origin row's arrows at both ends. All + one pill per branch, from FF_LINES_DATA: a ?share= link has already cut
  // that list (branch-share.js), so a pill can never bring back a branch the link leaves out, and All means everyone
  // the link shares. A pill changes the visitor's choice ("You're exploring", FFExplore) the way Change does; one pill
  // shows that branch alone, more pills show those branches together, All (or every pill) shows everyone. A page
  // without the explore shell gets the same by pressing its own hidden branch buttons.
  function branchNote() {
    var keys = document.getElementById("wh-keys");
    if (!keys) return false;
    if (document.getElementById("ff-branch-note")) return true;
    var n = document.createElement("div"); n.id = "ff-branch-note";
    var D = window.FF_LINES_DATA, B = D && D.branches ? D.branches.filter(function (b) { return b && b.key && b.name && b.color; }) : [];
    var O = window.FFShare && FFShare.known && FFShare.known.length ? FFShare.known : [];   // the archive's own family order
    B.sort(function (x, y) { var i = O.indexOf(x.key), j = O.indexOf(y.key); return (i < 0 ? 99 : i) - (j < 0 ? 99 : j); });
    if (!B.length) { n.textContent = "Each colour is a family branch."; keys.appendChild(n); return true; }
    var ALLK = B.map(function (b) { return b.key; }), NAME = {};
    B.forEach(function (b) { NAME[b.key] = b.name; });
    n.setAttribute("role", "group"); n.setAttribute("aria-label", "Family branches. The colours on the Wheel");
    var row = document.createElement("div"); row.className = "ff-bp-row";
    function arrow(id, txt, label) { var b = document.createElement("button"); b.type = "button"; b.id = id; b.className = "cty-arr ff-bp-arr"; b.textContent = txt; b.setAttribute("aria-label", label); b.title = label; return b; }
    var prev = arrow("ff-bp-prev", "‹", "Earlier branches"), next = arrow("ff-bp-next", "More ›", "More branches");
    function pill(k, name, color) {
      var b = document.createElement("button"); b.type = "button"; b.className = "ff-bp"; b.setAttribute("data-k", k);
      if (color) { var sw = document.createElement("span"); sw.className = "ff-bp-sw"; sw.style.background = color; sw.setAttribute("aria-hidden", "true"); b.appendChild(sw); }
      var t = document.createElement("span"); t.textContent = name; b.appendChild(t);
      b.addEventListener("click", function () { choose(k); });
      return b;
    }
    row.appendChild(pill("", "All"));
    B.forEach(function (b) { row.appendChild(pill(b.key, b.name, b.color)); });
    n.appendChild(prev); n.appendChild(row); n.appendChild(next);
    keys.appendChild(n);
    function nativeBtns() { var box = document.getElementById("branch-pills"); return box ? [].slice.call(box.querySelectorAll("button")) : []; }
    function nativeKey(el) {
      var t = (el.textContent || "").replace(/\s+/g, " ").trim().toLowerCase();
      if (/^all\b/.test(t)) return "";
      for (var i = 0; i < ALLK.length; i++) if (t.indexOf(NAME[ALLK[i]].toLowerCase()) === 0) return ALLK[i];
      return null;
    }
    // what is shown now: list = the branches picked (empty = everyone); exact = only whole branches are picked
    function current() {
      var X = window.FFExplore;
      if (X && X.state) {
        var st = X.state() || {}, list = (X.branches() || []).filter(function (k) { return ALLK.indexOf(k) >= 0; });
        var exact = !st.p && !st.l && !(st.cmp && st.cmp.some(function (k) { return String(k).indexOf("|") >= 0; }));
        return { list: list, exact: exact };
      }
      var on = []; nativeBtns().forEach(function (el) { var k = nativeKey(el); if (k && el.getAttribute("aria-pressed") === "true" && on.indexOf(k) < 0) on.push(k); });
      return { list: on.length >= ALLK.length ? [] : on, exact: true };
    }
    function choose(k) {
      var X = window.FFExplore;
      if (X && X.set) {
        if (!k) X.everyone();
        else {
          var c = current(), sel = c.exact ? c.list.slice() : [], i = sel.indexOf(k);
          if (i >= 0) sel.splice(i, 1); else sel.push(k);
          sel = ALLK.filter(function (x) { return sel.indexOf(x) >= 0; });
          if (!sel.length || sel.length >= ALLK.length) X.everyone();
          else if (sel.length === 1) X.set({ b: sel[0] });
          else X.set({ cmp: sel });
        }
      } else {
        var el = nativeBtns().filter(function (x) { return nativeKey(x) === k; })[0]; if (el) el.click();
      }
      paint(); setTimeout(paint, 300);
    }
    function paint() {
      var c = current(), all = !c.list.length;
      [].forEach.call(row.querySelectorAll(".ff-bp"), function (b) {
        var k = b.getAttribute("data-k"), on = k ? c.list.indexOf(k) >= 0 : all;
        b.setAttribute("aria-pressed", String(on));
        b.title = k ? (on ? "Take the " + NAME[k] + " branch off" : "Show the " + NAME[k] + " branch") : "Show the whole family";
      });
      ends();
    }
    function ends() {
      var s = row.scrollLeft < 4, e = row.scrollLeft + row.clientWidth >= row.scrollWidth - 4;
      prev.setAttribute("aria-disabled", String(s)); next.setAttribute("aria-disabled", String(e)); row.classList.toggle("more", !e);
    }
    var still = matchMedia("(prefers-reduced-motion: reduce)");
    prev.addEventListener("click", function () { if (prev.getAttribute("aria-disabled") !== "true") row.scrollBy({ left: -row.clientWidth * 0.8, behavior: still.matches ? "auto" : "smooth" }); });
    next.addEventListener("click", function () {
      if (next.getAttribute("aria-disabled") === "true") return;
      var r = row.getBoundingClientRect(), cut = [].filter.call(row.children, function (k) { return k.getBoundingClientRect().right > r.right - 30; })[0];
      row.scrollBy({ left: cut ? cut.getBoundingClientRect().left - r.left : row.clientWidth * 0.8, behavior: still.matches ? "auto" : "smooth" });
    });
    row.addEventListener("scroll", ends, { passive: true }); window.addEventListener("resize", ends);
    document.addEventListener("ff-family-change", paint);
    var nb = document.getElementById("branch-pills");
    if (nb && window.MutationObserver) new MutationObserver(function () { setTimeout(paint, 0); }).observe(nb, { subtree: true, childList: true, attributes: true, attributeFilter: ["aria-pressed"] });
    paint(); setTimeout(paint, 800); window.addEventListener("load", function () { setTimeout(paint, 1200); });
    return true;
  }
  if (!branchNote()) { var tries = 0, t = setInterval(function () { if (branchNote() || ++tries > 40) clearInterval(t); }, 250); }
  // Counts as one compact row of number + icon (Halley, 13 Dec 4:13 pm PT: "57 ancestors / 68 photos and documents
  // is taking up way too much room ... maybe 57 and then a person icon"; 4:14 pm: all pages, the Timeline too).
  // The page's own code keeps writing words ("57 ancestors"); this turns them into icons, and the words stay as the
  // control's accessible name, so screen readers still hear "57 ancestors".
  var IC = {
    person: '<path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm-7 8a7 7 0 0 1 14 0"/>',
    photo: '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    doc: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    place: '<path d="M12 21s-6-6.2-6-11a6 6 0 0 1 12 0c0 4.8-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>',
    event: '<path d="M6 21V4M6 4h11l-2 4 2 4H6"/>'
  };
  var KIND = { ancestor: "person", ancestors: "person", people: "person", person: "person", photo: "photo", photos: "photo",
    document: "doc", documents: "doc", record: "doc", records: "doc", place: "place", places: "place",
    milestone: "event", milestones: "event" };
  function svg(k) { return '<svg class="ff-ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + IC[k] + "</svg>"; }
  function iconise(el) {
    if (!el || el.dataset.ffBusy) return;
    var raw = el.textContent.replace(/\s+/g, " ").trim();
    var re = /(\d[\d,]*)\s+(ancestors?|people|person|photos?|documents?|records?|places?|milestones?)\b/gi, m, out = "";
    while ((m = re.exec(raw))) out += '<span class="ff-cnt">' + m[1] + svg(KIND[m[2].toLowerCase()]) + "</span>";
    if (!out) return;
    el.dataset.ffBusy = "1";
    // the words go in a visually hidden span, so screen readers read them on a button and on a plain span alike (06 F-bp-e)
    var words = raw.replace(/\s*[→›]\s*$/, "");
    if (!el.title) el.title = words;
    el.innerHTML = '<span class="ff-cnt-row" aria-hidden="true">' + out + '</span><span class="ff-cnt-sr"></span>';
    el.querySelector(".ff-cnt-sr").textContent = words; el.classList.add("ff-counts");
    delete el.dataset.ffBusy;
  }
  var COUNT_IDS = ["line-people-btn", "line-docs-btn", "tl-docs-badge", "tl-count-badge"];
  function watchCounts() {
    var found = false;
    COUNT_IDS.forEach(function (id) {
      var el = document.getElementById(id);
      if (!el || el.dataset.ffWatch) return;
      found = true; el.dataset.ffWatch = "1"; iconise(el);
      new MutationObserver(function () { if (!el.querySelector(".ff-cnt-sr")) iconise(el); })
        .observe(el, { childList: true, characterData: true, subtree: true });
    });
    var row = document.getElementById("line-people-btn");
    if (row && row.parentElement) row.parentElement.classList.add("ff-count-row");
    return found;
  }
  if (!watchCounts()) { var ct = 0, cti = setInterval(function () { if (watchCounts() || ++ct > 40) clearInterval(cti); }, 250); }
  // Map of moves, all branches: the overview writes its own count buttons (.ov-count) and rewrites them as the map changes
  function ovCounts() {
    // and a place count after them, which opens Places on the map (Halley: "XX places icon")
    document.querySelectorAll(".ov-counts").forEach(function (row) {
      if (row.querySelector(".ff-place") || typeof window.ovStops !== "function") return;
      var n = 0;
      try { var seen = {}; window.ovStops().forEach(function (e) { if (e && e.loc && !seen[e.loc]) { seen[e.loc] = 1; n++; } }); } catch (err) { return; }
      var go = document.getElementById("mf-places");
      if (!n || !go) return;
      var b = document.createElement("button"); b.type = "button"; b.className = "ov-count ff-place";
      b.title = "Show the places on the map"; b.textContent = n + (n === 1 ? " place" : " places");
      b.addEventListener("click", function () { var g = document.getElementById("mf-places"); if (g) g.click(); });
      row.appendChild(b);
    });
    document.querySelectorAll(".ov-count").forEach(function (el) { if (!el.querySelector(".ff-cnt-sr")) iconise(el); });
  }
  if (document.getElementById("line-filters") || document.querySelector(".ov-count")) {
    var ovT = 0;
    new MutationObserver(function () { if (!ovT) ovT = setTimeout(function () { ovT = 0; ovCounts(); }, 30); })
      .observe(document.body, { childList: true, subtree: true, characterData: true });
    ovCounts();
  }
})();
/* /HDR-13DEC */
"""


def block(path, text, start, end):
    s = path.read_text(encoding="utf-8")
    if start in s:
        a = s.index(start)
        b = s.index(end, a) + len(end)
        t = s[:a] + text.strip("\n") + s[b:]
    else:
        t = s.rstrip("\n") + "\n\n" + text.strip("\n") + "\n"
    if t != s:
        if CHECK:
            problems.append(f"{path.name}: HDR-13DEC block missing or out of date")
        else:
            path.write_text(t, encoding="utf-8")


block(ROOT / "brand.css", CSS_BLOCK, "/* HDR-13DEC", "/* /HDR-13DEC */")
block(ROOT / "brand.js", JS_BLOCK, "/* HDR-13DEC", "/* /HDR-13DEC */")

# ---------------------------------------------------------------- pages
for page in sorted(ROOT.glob("*.html")):
    wheel_page(page)
    s = page.read_text(encoding="utf-8")
    t = stamp(s, str(ROOT))   # brand.css / brand.js carry their fingerprints (tools/version_tags.py), not a hand-set tag
    if t != s:
        if CHECK:
            problems.append(f"{page.name}: version tags out of date")
        else:
            page.write_text(t, encoding="utf-8")

if problems:
    print("\n".join(problems))
    sys.exit(1)
print("header_wheel_13dec: " + ("all applied" if CHECK else "applied"))
