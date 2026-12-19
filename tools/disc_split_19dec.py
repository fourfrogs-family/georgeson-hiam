#!/usr/bin/env python3
"""Discoveries split in two (Halley, 19 Dec 2026: "we're forcing 2 different pages into one page"; she picked
"New Collection tab beside Discoveries").

discoveries.html now holds two pages:
  - Discoveries (discoveries.html, no view): the Surprising Find, Explore & Play and the Family Mysteries row.
    No Photographs/Records/Stories/Newspapers tab row and no collection grid.
  - Collection (discoveries.html?view=all, plus ?view=album|records|stories|papers): the tab row
    All / Photographs / Records / Stories / Newspapers, the search and the collection grid.
The shared menu (engine explore v1.1.9) shows Collection and Discoveries as their own items.

Run AFTER finds_nav_13dec.py, album_records_13dec.py and finds_room_14dec.py (it edits what they write).
Identical in all three archives. Idempotent. --check exits 1 if the page is not split.
"""
import sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'discoveries.html'
M = 'DISC-SPLIT-19DEC'
CSS = ('<style id="disc-split-19dec">/* ' + M + ': tools/disc_split_19dec.py. Discoveries and Collection share this file */\n'
       '#view-cards[data-part="disc"] .fr-top,#view-cards[data-part="disc"] .fr-col{display:none!important}\n'
       '#view-cards[data-part="coll"] #fr-sur,#view-cards[data-part="coll"] .fr-sur,#view-cards[data-part="coll"] .fr-myst,#view-cards[data-part="coll"] .fr-play{display:none!important}\n'
       '#view-cards[data-part="disc"] .fr-play{margin-top:22px}\n'
       '</style>\n')
EDITS = [
    # the tab row belongs to Collection; its first tab is Collection's "All"
    ('<a href="discoveries.html" data-view="cards" class="site-tab">All<span class="ff-lg">&nbsp;finds</span></a>',
     '<a href="discoveries.html?view=all" data-view="all" class="site-tab">All</a>'),
    ('id="disc-sub" role="navigation" aria-label="Discoveries pages"', 'id="disc-sub" role="navigation" aria-label="Collection"'),
    ('id="switch" role="group" aria-label="Discoveries collection"', 'id="switch" role="group" aria-label="Collection: what to show"'),
    ('<label for="fr-q">Search the finds</label>', '<label for="fr-q">Search the collection</label>'),
    # routing: ?view=all is the Collection page (the room's search and grid), no view is Discoveries
    ("state.view = VIEWS[v] ? v : 'cards';",
     "state.view = VIEWS[v] ? v : v === 'all' ? 'all' : 'cards';   /* " + M + " */"),
    ("    var inside = state.view !== 'cards';\n",
     "    var inside = !!VIEWS[state.view];   /* " + M + ": 'all' (Collection) and 'cards' (Discoveries) both show the room */\n"),
    ("Object.keys(VIEWS).concat('cards').forEach(function (v) { document.getElementById('view-' + v).hidden = v !== state.view; });",
     "Object.keys(VIEWS).concat('cards').forEach(function (v) { document.getElementById('view-' + v).hidden = v !== state.view; });\n"
     "    /* " + M + " */ var vc = document.getElementById('view-cards'), coll = state.view === 'all' || /^(album|records|stories|papers)$/.test(state.view);\n"
     "    vc.hidden = !(state.view === 'cards' || state.view === 'all'); vc.setAttribute('data-part', state.view === 'all' ? 'coll' : 'disc');\n"
     "    var h1 = vc.querySelector('h1.sronly'); if (h1) h1.textContent = state.view === 'all' ? 'Collection' : 'Discoveries';\n"
     "    document.getElementById('disc-sub').hidden = !coll;"),
    ("document.title = inside ? VIEWS[state.view][0] + ': Discoveries' : 'Discoveries';",
     "document.title = inside ? VIEWS[state.view][0] + (/^(album|records|stories|papers)$/.test(state.view) ? ': Collection' : ': Discoveries') : state.view === 'all' ? 'Collection' : 'Discoveries';   /* " + M + " */"),
    ("function frUrl(q) { if (state.view === 'cards' && fr.q.trim())", "function frUrl(q) { if (state.view === 'all' && fr.q.trim())"),
    ("var h = history.state && history.state.fr; if (!h || state.view !== 'cards') return;",
     "var h = history.state && history.state.fr; if (!h || state.view !== 'all') return;"),
]

def run(check):
    s = P.read_text(encoding='utf-8')
    o = s
    for a, b in EDITS:
        if b in s: continue
        n = s.count(a)
        if n != 1: sys.exit('disc_split_19dec: expected 1 of %r, found %d' % (a[:70], n))
        s = s.replace(a, b)
    if 'id="disc-split-19dec"' not in s:
        a = '<style id="ff-counter-style">'
        if s.count(a) != 1: sys.exit('disc_split_19dec: no counter style anchor')
        s = s.replace(a, CSS + a)
    if check:
        print('disc_split_19dec: ' + ('OK' if s == o else 'NOT SPLIT')); sys.exit(0 if s == o else 1)
    if s != o: P.write_text(s, encoding='utf-8'); print('disc_split_19dec: split written')
    else: print('disc_split_19dec: already split')

if __name__ == '__main__':
    run('--check' in sys.argv)
