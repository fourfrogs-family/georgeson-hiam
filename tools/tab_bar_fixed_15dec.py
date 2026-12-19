#!/usr/bin/env python3
"""Finds tab bar stays put on every Finds page (Halley, 15 Dec 2026; her "fixed" rule of 13 Dec).

Newspapers used to scroll the window down on arrival so its own tool bar sat at the top
(an older 7 Dec choice, from when the tab opened on one clipping). That pushed the Finds tab
bar up out of its place, so it jumped when you clicked from Records or Stories to Newspapers.
Every Finds page now opens at the top of the window, like its peers. Inside the paper,
turning a page or opening/closing a clipping still brings the paper's own bar into view,
below the header row that now stays at the top of the window (nav-shell v1.1.3).

Identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample.
Run from the repo root:  python3 -I tools/tab_bar_fixed_15dec.py [--check]
Idempotent. --check exits 1 if discoveries.html still scrolls on arrival.
"""
import sys, pathlib

PAGE = pathlib.Path('discoveries.html')
MARK = 'TAB-BAR-FIXED-15DEC'
EDITS = [
    # a card on All finds opening a view: open at the top, as the tab links do
    ("show(); window.scrollTo(0, 0); ppLand(); }",
     "show(); window.scrollTo(0, 0); }   /* " + MARK + ": every Finds page opens at the top, so the tab bar never moves */"),
    # arriving on the page (tab link, reload, deep link): no jump down to the paper's bar
    ("\n  ppLand(); window.addEventListener('load', ppLand);\n",
     "\n  /* " + MARK + ": no scroll on arrival; the Finds tab bar keeps the same place as on its peer pages */\n"),
]
# Phone: the Finds tabs used to move into the old page header, which the shared navigation hides, so on a phone
# there were no Finds tabs at all. With the shared navigation on the page they stay in their own row under it.
EDITS.append(("function place() { if (window.innerWidth < 900) {",
              "function place() { /* " + MARK + " */ if (window.innerWidth < 900 && !document.querySelector('script[src*=\"/assets/engine/explore/\"]')) {"))
# The paper's own bar (page < > Page N of M, sections, years): the page count is a fixed width, so changing section
# (Page 1 of 10 -> Page 1 of 3) never slides or rewraps the tabs; when it does not fit the bar wraps instead of panning
# sideways to the pressed tab.
# (19 Dec) The paper's old bar style (#pd-n fixed width, .pd-bar wrap) was retired by the Newspapers index redesign
# (Halley 15 Dec 11:56 am PT): its dateline now keeps its own place, so this tool no longer adds it.
# The Discoveries tab row is a navigation landmark of its own (06 L-nv-a: on phones it sat outside every landmark).
EDITS.append(('<div class="bar" id="disc-sub">',
              '<div class="bar" id="disc-sub" role="navigation" aria-label="Discoveries pages"><!-- ' + MARK + ' -->'))
# Turning a page of the paper still lands on the paper's own bar: allow for the header row that now stays at the
# top of the window (nav-shell v1.1.3, window.FFShell.cover), so the bar is not hidden under it. Two places.
COVER_A = "var h = document.querySelector('header.top'), cover = 0; if (h) { var cs = getComputedStyle(h); if (cs.position === 'sticky' || cs.position === 'fixed') cover = Math.max(0, h.offsetHeight"
COVER_B = "var h = document.querySelector('header.top'), cover = window.FFShell ? FFShell.cover() : 0; /* " + MARK + " */ if (h) { var cs = getComputedStyle(h); if (cs.position === 'sticky' || cs.position === 'fixed') cover = Math.max(cover, h.offsetHeight"



# Home: the photo album's cover took focus on a first visit, and the window scrolled down to it (with Bigger text the
# button sits below the fold), so Home opened with the header moved. Focus it without scrolling.
HOME = pathlib.Path('index.html')
HOME_A = "if (on) cover.querySelector('.fa-open').focus();"
HOME_B = "if (on) cover.querySelector('.fa-open').focus({ preventScroll: true });   /* " + MARK + " */"


def home(check):
    s = HOME.read_text(encoding='utf-8')
    if check:
        return HOME_A not in s and s.count(MARK) == 1
    if HOME_A in s:
        if s.count(HOME_A) != 1:
            sys.exit('index.html: expected one album cover focus')
        HOME.write_text(s.replace(HOME_A, HOME_B), encoding='utf-8')
    return True


# Map (storymap.html), phones and small tablets with Bigger text: the page and the body both scrolled (brand.css sets a
# fixed body height for Bigger text), so the body's own scrollbar narrowed the header by 15 px. The page scrolls once.
MAP = pathlib.Path('storymap.html')
MAP_A = "    html, html body { height: auto !important; min-height: 100% !important; overflow-y: auto !important; }\n"
MAP_B = MAP_A + "    html.ff-big body.h-screen { height: auto !important; }   /* " + MARK + " */\n"


def storymap(check):
    s = MAP.read_text(encoding='utf-8')
    if check:
        return MAP_B in s
    if MAP_B not in s:
        if s.count(MAP_A) != 1:
            sys.exit('storymap.html: expected one short-screen rule')
        MAP.write_text(s.replace(MAP_A, MAP_B), encoding='utf-8')
    return True


# Trading cards (cards.html): fonts came from Google, so where Google is blocked the header's family name fell back to
# Georgia and the header sat differently. Use the archive's own self-hosted fonts like every other page.
CARDS = pathlib.Path('cards.html')
GF_A = ('<link rel="preconnect" href="https://fonts.googleapis.com" />\n'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet" />')
GF_B = '<link rel="stylesheet" href="fonts/fonts.css" /><!-- ' + MARK + ': self-hosted, as on every other page -->'


def cards(check):
    if not CARDS.exists():
        return True
    s = CARDS.read_text(encoding='utf-8')
    if check:
        return GF_A not in s and 'fonts.googleapis' not in s
    if GF_A in s:
        CARDS.write_text(s.replace(GF_A, GF_B), encoding='utf-8')
    return True


# Wheel: its thin archival scrollbar style applied to the window too, and a styled window scrollbar gets no reserved
# room, so the header sat wider than on pages that scroll. Keep the thin style for the Wheel's own panels only.
WHEEL = pathlib.Path('wheel.html')
SB = ['::-webkit-scrollbar {', '::-webkit-scrollbar-track {', '::-webkit-scrollbar-thumb {', '::-webkit-scrollbar-thumb:hover {']
SB_MARK = '    /* Custom subtle archival scrollbars */\n'
SB_NEW = '    /* Custom subtle archival scrollbars (' + MARK + ': inside the page only; the window keeps its own) */\n'


def wheel(check):
    if not WHEEL.exists():
        return True
    s = WHEEL.read_text(encoding='utf-8')
    if check:
        return SB_MARK not in s and SB_NEW in s
    if SB_MARK in s:
        i = s.index(SB_MARK); j = s.index('.wedge-path', i)
        blk = s[i:j]
        for x in SB:
            blk = blk.replace('    ' + x, '    body *' + x, 1)
        s = s[:i] + blk.replace(SB_MARK, SB_NEW) + s[j:]
        WHEEL.write_text(s, encoding='utf-8')
    return True


def main():
    check = '--check' in sys.argv
    hok = home(check) and storymap(check) and cards(check) and wheel(check)
    s = PAGE.read_text(encoding='utf-8')
    todo = [(a, b) for a, b in EDITS if b not in s]
    # every paper-bar landing allows for the header row (how many there are depends on the paper's version)
    want = len(EDITS)
    if check:
        done = len(EDITS) - len(todo) + (1 if COVER_B in s and COVER_A not in s else 0)
        bad = len(todo) or COVER_A in s or COVER_B not in s or not hok
        print(('FAIL' if bad else 'OK') + ': ' + str(done) + '/' + str(want + 1) + ' Discoveries fixes in place, Home + Map ' + ('ok' if hok else 'not fixed'))
        sys.exit(1 if bad else 0)
    if any(a not in s for a, b in todo):
        sys.exit('discoveries.html has changed where a fix goes; check by hand')
    for a, b in todo:
        if s.count(a) != 1:
            sys.exit('expected one match for: ' + a[:60])
        s = s.replace(a, b)
    s = s.replace(COVER_A, COVER_B)
    if COVER_B not in s:
        sys.exit('no paper-bar landing found; page has changed, check by hand')
    PAGE.write_text(s, encoding='utf-8')
    print('applied ' + str(len(todo)) + ', ' + str(len(EDITS) - len(todo)) + ' already in place')


if __name__ == '__main__':
    main()
