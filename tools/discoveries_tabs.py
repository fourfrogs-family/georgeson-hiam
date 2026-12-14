#!/usr/bin/env python3
"""Discoveries tab row: three tabs, the same on every page (Halley, 13 Dec 2026).

  "Graveyard and Subways can fall under Migrations and Migrations can become Migrations and Maps"
  "'family trading cards' were supposed to replace 'branch cards' on the charts and graphs page"

Same tool in all three archives. The row is always:

  Migrations and maps | Bookshelf | Graphs and charts
  (plus Newspapers after Bookshelf where the archive has a Newspapers view)

  - Migrations and maps opens the chooser (discoveries.html?view=migrations). The chooser holds every
    map page: Across the ocean, the historic maps, Graveyards (when the archive has graveyards.html)
    and the Subway map (carries data-view="subway", so it stays hidden while NOT_LIVE_YET holds it).
  - Graphs and charts: when the archive has cards.html, the "Branch trading cards" chart becomes a
    "Family trading cards" chip that opens cards.html (the binder already holds the branch cards).
    cards.html shows "Graphs and charts" as its current tab.
  - Map pages (across.html, graveyards.html, the historic maps) show "Migrations and maps" as current.

Run from anywhere:  python3 tools/discoveries_tabs.py [--check]
Safe to run again. tools/graveyards.py takes its row from row() here.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABS = [('migrations', 'discoveries.html?view=migrations', 'Migrations and maps'),
        ('stories', 'discoveries.html?view=stories', 'Bookshelf'),
        ('numbers', 'discoveries.html?view=numbers', 'Graphs and charts')]
PAPERS = ('papers', 'discoveries.html?view=papers', 'Newspapers')   # only where the archive has a Newspapers view (the example archive)
ROW_RE = re.compile(r'(<span class="dseg" id="switch"[^>]*>)(.*?)(</span></div>)', re.S)
MAP_PAGES = ['across.html', 'graveyards.html']


def row(current=None, views=False):
    """The row's inner HTML. current: 'migrations' or 'numbers' (or None); views: add data-view (discoveries.html)."""
    out = ''
    tabs = list(TABS)
    if 'id="view-papers"' in (ROOT / 'discoveries.html').read_text(encoding='utf-8'):
        tabs.insert(2, PAPERS)
    for key, href, label in tabs:
        dv = ' data-view="%s"' % key if views else ''
        cur = ' is-current" aria-current="page' if key == current else ''
        out += '\n  <a href="%s"%s class="site-tab%s">%s</a>' % (href, dv, cur, label)
    return out + '\n'


def set_row(s, inner):
    m = ROW_RE.search(s)
    if not m:
        return s
    return s[:m.start()] + m.group(1) + inner + m.group(3) + s[m.end():]


def historic_pages():
    hj = ROOT / 'tools' / 'historic_routes.json'
    if not hj.exists():
        return []
    import json
    data = json.loads(hj.read_text(encoding='utf-8'))
    maps = data.get('maps', data) if isinstance(data, dict) else data
    out = []
    for m in maps:
        slug = m.get('slug') if isinstance(m, dict) else None
        if slug and (ROOT / (slug + '.html')).exists():
            out.append(slug + '.html')
    return out


GRAVE_CARD = '''    <!--GRAVEYARDS-CARD-->
    <a class="card" href="graveyards.html">
      <svg viewBox="0 0 300 110" aria-hidden="true">
        <rect x="14" y="10" width="272" height="92" rx="10" fill="#EEF2F1"/>
        <path d="M14 90 H286" stroke="#8a8f88" stroke-width="2"/>
        <g fill="#E6DFD0" stroke="#4a4250" stroke-width="2.5"><path d="M70 90 V52 a18 18 0 0 1 36 0 V90 Z"/><path d="M132 90 V44 a22 22 0 0 1 44 0 V90 Z"/><path d="M204 90 V58 a16 16 0 0 1 32 0 V90 Z"/></g>
        <path d="M154 54 V74 M146 61 H162" stroke="#4a4250" stroke-width="2.5" stroke-linecap="round"/>
      </svg>
      <span class="eyebrow">Where they rest</span>
      <h2>Graveyards</h2>
      <p>The cemeteries where the family is buried, as far as the records show, on one map.</p>
      <span class="go">Open the map &rarr;</span>
    </a>
'''


def fix_discoveries(s, has_cards, has_graves):
    s = set_row(s, row(None, views=True))
    # landing card: "Migrations and maps"
    s = re.sub(r'(<a class="card" href="discoveries\.html\?view=migrations" data-view="migrations">.*?<h2>)Migrations(</h2>)',
               r'\1Migrations and maps\2', s, count=1, flags=re.S)
    s = s.replace('<span class="go">Open Migrations &rarr;</span>', '<span class="go">Open Migrations and maps &rarr;</span>')
    s = s.replace('<h1 class="sronly">Migrations</h1>', '<h1 class="sronly">Migrations and maps</h1>')
    s = s.replace("migrations: ['Migrations', function () {}]", "migrations: ['Migrations and maps', function () {}]")
    # the Subway card moves from the landing page into the Migrations chooser (still hidden while not live)
    sub = re.search(r'\n    <a class="card" href="discoveries\.html\?view=subway" data-view="subway">.*?</a>', s, re.S)
    mig = re.search(r'(<main id="view-migrations" hidden>.*?)(\n  </div>\n</main>)', s, re.S)
    if not mig:
        sys.exit('no Migrations chooser in discoveries.html')
    body = mig.group(1)
    add = ''
    if has_graves and 'href="graveyards.html"' not in body:
        add += '\n' + GRAVE_CARD.rstrip('\n')
    if sub and sub.start() < mig.start():
        add += sub.group(0)
    if add:
        s = s[:mig.start()] + body + add + mig.group(2) + s[mig.end():]
        if sub and sub.start() < mig.start():
            s = s[:sub.start()] + s[sub.end():]
    # Graphs and charts: the binder replaces the Branch trading cards chart
    if has_cards and "var CARDS_PAGE" not in s:
        a = "    ['cards', 'Branch trading cards', function () { return tradingCards(); }], ['miles',"
        if a not in s:
            sys.exit('no Branch trading cards chart in discoveries.html')
        s = s.replace(a, "    ['miles',", 1)
        b = "    document.getElementById('num-chooser').innerHTML = CHARTS.map(function (c) { return '<button type=\"button\" class=\"chip' + (c[0] === state.chart ? ' on' : '') + '\" data-chart=\"' + c[0] + '\" aria-pressed=\"' + (c[0] === state.chart) + '\">' + c[1] + '</button>'; }).join('');"
        if b not in s:
            sys.exit('chart chooser line not found in discoveries.html')
        s = s.replace(b, b[:-len(".join('');")] + ".join('').replace(/(<\\/button>)/, '$1' + CARDS_LINK);", 1)
        css = '  .chip.on { background:var(--ink); border-color:var(--ink); color:#fff; }\n'
        if css not in s:
            sys.exit('chip CSS not found in discoveries.html')
        s = s.replace(css, css + '  a.chip { display:inline-flex; align-items:center; text-decoration:none; }   /* the Family trading cards link sits in the chart row */\n', 1)
        c = '  function showChart(keepPlace) {\n'
        s = s.replace(c, "  /* Family trading cards (the binder, cards.html) replace the Branch trading cards chart (Halley, 13 Dec 2026).\n"
                         "     It opens as a chip in the chart row, second as before; an old ?chart=cards link goes to the binder. */\n"
                         "  var CARDS_PAGE = 'cards.html', CARDS_LINK = '<a class=\"chip\" href=\"' + CARDS_PAGE + '\">Family trading cards</a>';\n"
                         + c + "    if (state.chart === 'cards') { location.replace(CARDS_PAGE); return; }\n", 1)
    return s


def main():
    check = '--check' in sys.argv
    has_cards = (ROOT / 'cards.html').exists()
    has_graves = (ROOT / 'graveyards.html').exists()
    outs = {}
    d = (ROOT / 'discoveries.html').read_text(encoding='utf-8')
    outs['discoveries.html'] = fix_discoveries(d, has_cards, has_graves)
    for f in MAP_PAGES + historic_pages():
        p = ROOT / f
        if p.exists():
            outs[f] = set_row(p.read_text(encoding='utf-8'), row('migrations'))
    if has_cards:
        outs['cards.html'] = set_row((ROOT / 'cards.html').read_text(encoding='utf-8'), row('numbers'))
    changed = [f for f, v in outs.items() if (ROOT / f).read_text(encoding='utf-8') != v]
    if check:
        print('would change: ' + ', '.join(changed) if changed else 'up to date')
        sys.exit(1 if changed else 0)
    for f in changed:
        (ROOT / f).write_text(outs[f], encoding='utf-8')
    print('wrote ' + (', '.join(changed) or 'nothing'))


if __name__ == '__main__':
    main()
