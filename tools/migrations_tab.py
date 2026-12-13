#!/usr/bin/env python3
"""Discoveries: one short "Migrations" tab instead of a tab per journey map (Halley, 13 Dec 2026:
"'up the road and home again' and 'crossing' belong together under something called 'migrations'
which can exist under discoveries but should not be super long like that").

Same tool in all three archives (harris, georgeson, mustermann). It works from whatever journey maps
the archive has: across.html (all three) and highway.html (Clint's only).

  discoveries.html  - the sub-tab row gets one "Migrations" tab where the map tabs were;
                      the landing page gets one Migrations card; a new view, ?view=migrations,
                      holds the original map cards (a short chooser).
  across.html       - its sub-tab row shows "Migrations" as the current tab; Back goes to the chooser.
  highway.html      - Back goes to the chooser.

Safe to run again: it stops early on a page that is already done.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPS = [('across.html', 'Across the ocean'), ('highway.html', 'Up the road and home again')]
CHOOSER = 'discoveries.html?view=migrations'


def present():
    return [(f, t) for f, t in MAPS if (ROOT / f).exists()]


def sub_tabs(s, current):
    """Replace the map tabs in the #switch row with one Migrations tab, where the first map tab was."""
    row = re.search(r'(<span class="dseg" id="switch"[^>]*>)(.*?)(</span></div>)', s, re.S)
    if not row:
        sys.exit('no #switch row')
    body = row.group(2)
    tabs = [m for m in re.finditer(r'\n?\s*<a href="(?:across|highway)\.html" class="site-tab[^"]*"[^>]*>[^<]*</a>', body)]
    if not tabs:
        return s
    if current:
        tab = '\n  <a href="' + CHOOSER + '" class="site-tab is-current" aria-current="page">Migrations</a>'
    else:
        tab = '\n  <a href="' + CHOOSER + '" data-view="migrations" class="site-tab">Migrations</a>'
    out = body[:tabs[0].start()] + tab
    last = tabs[0].end()
    for m in tabs[1:]:
        out += body[last:m.start()]
        last = m.end()
    out += body[last:]
    return s[:row.start(2)] + out + s[row.end(2):]


def discoveries():
    p = ROOT / 'discoveries.html'
    s = p.read_text()
    if 'id="view-migrations"' in s:
        print('discoveries.html: already done')
        return
    s = sub_tabs(s, False)
    cards = []
    for f, _ in present():
        m = re.search(r'\n    <a class="card" href="' + re.escape(f) + r'">.*?\n    </a>', s, re.S)
        if not m:
            sys.exit('no landing card for ' + f)
        cards.append(m.group(0))
    names = [re.search(r'<h2>(.*?)</h2>', c).group(1) for c in cards]
    svg = re.search(r'<svg .*?</svg>', cards[0], re.S).group(0)
    if len(names) == 1:
        blurb = 'How the family moved, on a map: ' + names[0] + '.'
    else:
        blurb = 'How the family moved, on ' + ('two' if len(names) == 2 else str(len(names))) + ' maps: ' + ', '.join(names[:-1]) + ', and ' + names[-1] + '.'
    card = ('\n    <a class="card" href="' + CHOOSER + '" data-view="migrations">\n      ' + svg +
            '\n      <span class="eyebrow">' + re.search(r'<span class="eyebrow">(.*?)</span>', cards[0]).group(1) + '</span>\n      <h2>Migrations</h2>\n      <p>' + blurb +
            '</p>\n      <span class="go">Open Migrations &rarr;</span>\n    </a>')
    # The landing page: one Migrations card where the first map card was; the others leave.
    first = s.index(cards[0])
    s = s[:first] + card + s[first + len(cards[0]):]
    for c in cards[1:]:
        s = s.replace(c, '', 1)
    # The chooser: the original map cards, unchanged.
    view = ('\n<main id="view-migrations" hidden>\n  <h1 class="sronly">Migrations</h1>\n  <div class="cards">' +
            ''.join(cards) + '\n  </div>\n</main>\n')
    i = s.index('<main id="view-stories"')
    s = s[:i] + view.lstrip('\n') + '\n' + s[i:]
    a = "var VIEWS = { "
    if a not in s:
        sys.exit('no VIEWS table')
    s = s.replace(a, a + "migrations: ['Migrations', function () {}], ", 1)
    p.write_text(s)
    print('discoveries.html: Migrations tab, card and chooser (' + ', '.join(names) + ')')


def map_page(f):
    p = ROOT / f
    s = p.read_text()
    t = s
    if 'id="switch"' in s:
        t = sub_tabs(t, True)
    t = t.replace('<a class="jback" href="discoveries.html">', '<a class="jback" href="' + CHOOSER + '">')
    if t != s:
        p.write_text(t)
        print(f + ': Migrations')
    else:
        print(f + ': already done')


if __name__ == '__main__':
    discoveries()
    for f, _ in present():
        map_page(f)
