#!/usr/bin/env python3
"""The journeys over land and Family graveyards in the Across the ocean layout (2 Jan 2027).

    python3 -I tools/land_page_2jan.py [--check]

Halley, 2 Jan 2027, on "How should the land journeys and graveyard pages look?": "B. The same, with Play and Map style".
Each page keeps its own data (window.HISTORIC, or graveyards-data.js), its title, map key and history note; everything
else is the shared land-page.js and land-page.css over across-page.css, and the finer land of land-shapes.js (Natural
Earth 1:50m; a page with its own journey-local file uses that), the same files in every archive. The branch and
family-line script is the one on across.html. Run tools/land_facts_1jan.py before it and the version tags after it.
--check: exit 1 if a page would change.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN = '<main class="jmap" id="jmap">'


def one(rx, s, what, flags=re.S):
    m = re.search(rx, s, flags)
    if not m:
        sys.exit(what + ' was not found')
    return m.group(0)


def tag(s, name):   # the script or style tag as it stands, with its version stamp
    return one(r'<script src="[^"]*' + re.escape(name) + r'(\?v=[\w.-]*)?"[^>]*></script>', s, name, 0)


def main_html(title, key, unit, note, ctx):
    yard = unit == 'graveyard'
    return f'''{MAIN}
  <div class="jhead"><a class="jback" aria-label="Map of moves" href="storymap.html#journeys">&lsaquo; Map<i>&nbsp;of moves</i></a><h1>{title}</h1><button type="button" id="a-open" aria-expanded="false" aria-controls="a-list">{'Graveyards' if yard else 'Journeys'}</button></div>
  <p class="a-none" id="a-none" hidden>No {unit}s here yet. <button type="button">Show every family</button></p>
  <div class="a-body{' solo' if yard else ''}" id="a-body">
    <div class="a-left">
    <div class="a-map">
      <div class="j-mapbox">{'' if yard else '<p id="year" aria-hidden="true" hidden></p>'}<svg id="map" role="img" aria-label="Map"></svg>{'' if yard else '<button type="button" id="a-whole" hidden>Whole move</button>'}<div class="j-under">{key}</div></div>
      <div class="j-ctl a-ctl" role="group" aria-label="Map controls">{'' if yard else '<button type="button" id="a-play"><span aria-hidden="true">&#9654;</span><span>Play this move</span></button>'}</div>
    </div>
    <div class="a-where">
{'' if yard else '      <h2 class="sr">Places on the map</h2>' + chr(10) + '      <ol id="a-stops"></ol>' + chr(10)}      <p class="j-fine" id="a-fine">{note}</p>
    </div>
    </div>
    <div class="a-read" id="a-read">
      <div class="a-step" role="group" aria-label="One {unit} at a time"><button type="button" id="a-prev">&lsaquo; Previous</button><span id="a-pos"></span><button type="button" id="a-next">Next &rsaquo;</button></div>
      <div id="card"></div>
      <div id="a-list" role="region" aria-labelledby="a-list-h" hidden></div>
      <p id="fstatus" class="sr" role="status"></p>
    </div>
''' + ('' if yard else '''    <nav class="a-kin" id="a-kin" aria-labelledby="a-kin-h" hidden><h2 id="a-kin-h">More from this family</h2><ul></ul></nav>
    <section class="a-facts" id="a-facts" aria-label="Who, how and why"></section>
''') + '  </div>\n' + (f'  <div class="a-past">{ctx}</div>\n' if ctx else '') + '</main>'


def build(page, across):
    s = (ROOT / page).read_text('utf-8')
    a, b = s.index(MAIN), s.index('</body>')
    old, end = s[a:s.index('</main>', a)], s.index('</main>', a) + 7
    tail, yard = s[end:b], page == 'graveyards.html'
    title = re.search(r'<h1>(.*?)</h1>', old, re.S).group(1)
    key = ('<ul class="j-key" aria-label="Map key"><li><svg width="26" height="12" aria-hidden="true"><circle cx="13" cy="6" r="5" class="k-dot"/></svg>A graveyard, or the town where it is</li></ul>' if yard else one(r'<ul class="j-key".*?</ul>', old, page + ': the map key'))
    ctx = re.search(r'<details class="j-ctx".*?</details>', old, re.S)
    note = 'The pin is at the town, not the graveyard.' if yard else 'Each line joins the place a family left to the place they went.'
    head = s[:a]
    for sid in ('land-side', 'map-ctl-stable-23dec', 'j-ctx-css'):
        m = re.search(r'<style id="' + sid + r'">.*?</style>\n?', head, re.S)
        if m and sid != 'j-ctx-css':
            head = head.replace(m.group(0), '', 1)
    for css in ('across-page.css', 'land-page.css'):
        if css not in head:
            stamp = re.search(r'<link rel="stylesheet" href="' + re.escape(css) + r'[^>]*>', across)
            head = head.replace('</head>', (stamp.group(0) if stamp else f'<link rel="stylesheet" href="{css}" />') + '\n</head>', 1)
    data = ''
    if not yard:
        i = tail.index('window.HISTORIC = ')
        d, n = json.JSONDecoder().raw_decode(tail[i + 18:])
        data = '\n\nwindow.HISTORIC = ' + tail[i + 18:i + 18 + n] + ';'
    groups = re.search(r'window\.ACROSS_CFG = \{.*?groups: (\{.*?\]\s*\})', tail, re.S).group(1)
    pills = re.search(r'<script>\n\(function \(\) \{\n  var G = window\.JM_DATA\.groups, sel = \[\];.*?</script>', across, re.S).group(0)
    leaf = one(r'<link rel="stylesheet" href="vendor/leaflet/leaflet\.css[^>]*>', tail, page + ': leaflet', 0)
    local = re.search(r'<script src="journey-local-[^>]*></script>', tail)
    mine = re.search(r'<script src="land-page\.js[^>]*></script>', tail)
    shapes = local or re.search(r'<script src="land-shapes\.js[^>]*></script>', tail)
    linker = one(r'<script>/\*LINKER-25DEC.*?</script>', tail, page + ': the linking script')
    new = ('\n' + tag(tail, 'discoveries-data.js') + tag(tail, 'ff-linker-data.js') + tag(tail, 'ff-linker.js') + '\n' + leaf + '\n' + tag(tail, 'leaflet.js') + '\n'
           + tag(tail, 'journey-styles-1.0.1.js') + '\n<script>if (window.FFPlace) FFPlace.tidyData();</script>\n'
           + (tag(tail, 'graveyards-data.js') + '\n' if yard else '')
           + '<script>\nwindow.ACROSS_CFG = { groups: ' + groups + ' };\nif (window.FFShare) FFShare.drop(window.ACROSS_CFG.groups);   // branch-share.js' + data + '\n</script>\n'
           + (shapes.group(0) if shapes else '<script src="land-shapes.js"></script>') + '\n' + tag(tail, 'map-detail.js') + '\n' + (mine.group(0) if mine else '<script src="land-page.js"></script>') + '\n' + pills + '\n' + linker + '\n')
    return s, head + main_html(title, key, 'graveyard' if yard else 'move', note, ctx.group(0) if ctx else '') + new + s[b:]


def main():
    check, across, stale = '--check' in sys.argv, (ROOT / 'across.html').read_text('utf-8'), []
    pages = [p + '.html' for p in json.loads((ROOT / 'tools/land_facts.json').read_text('utf-8'))] + ['graveyards.html']
    for page in pages:
        was, now = build(page, across)
        if was != now:
            stale.append(page)
            if not check:
                (ROOT / page).write_text(now, 'utf-8')
    print('land pages:', (('would change ' if check else 'changed ') + ', '.join(stale)) if stale else 'up to date')
    sys.exit(1 if stale and check else 0)


main()
