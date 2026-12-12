#!/usr/bin/env python3
"""Build across.html ("Across the ocean") for this archive, the same page the other two archives have (12 Dec 2026).

Halley, 11 Dec: no design differences between the three archives. The old in-page Crossings view on
discoveries.html gives way to across.html, drawn by the shared journeys engine (journeys.js + journeys.css,
byte-identical to the other archives) from this archive's own DISCOVERY_CROSSINGS (discoveries-data.js).
The page's head is this archive's discoveries.html head; the body is the Harris archive's across.html body,
with this archive's branches, years, map box and tabs. Run from the repo root (idempotent):
    python3 -I tools/across_page_12dec.py --source ../harris-ledford-archive
It also points discoveries.html at the new page (tab, card, links, and a redirect for old ?view=crossings links).
"""
import argparse, json, re, shutil, subprocess

GROUPS = "{ georgeson: ['Georgeson', '#3B5B8C'], rosenow: ['Rosenow', '#7A3E5C'], hiam: ['Hiam', '#2E5E4E'], berg: ['Berg', '#8C5A2B'] }"
BOX = '[-102, 26, 50, 70]'   # west, south, east, north: the Dakotas to the Volga
LABELS = "[[47, -38, 'Atlantic Ocean', 'sea'], [56.5, 3.5, 'North Sea', 'sea sm']]"
TITLE = 'Family Ancestry Archive: Georgeson, Rosenow, Hiam &amp; Berg'
FINE = ('Each route runs from the home town to the port by land, over the ocean, and on to where the family settled. '
        'Where a record names the ship or the ports, the line is solid; otherwise the route and the ship are our best guess '
        'for the time, drawn dotted. Each ship drawing shows the usual kind of ship for that year, not the ship itself. '
        'Press play for every crossing in turn.')
REDIRECT = '''<script>/* Crossings is now its own page, Across the ocean (12 Dec 2026, as on the other archives). Old links still land there. */
(function () { var q = new URLSearchParams(location.search); if (q.get('view') !== 'crossings') return; var p = [];
  if (q.get('branch')) p.push('branch=' + encodeURIComponent(q.get('branch'))); if (q.get('boat')) p.push('j=' + encodeURIComponent(q.get('boat')));
  location.replace('across.html' + (p.length ? '?' + p.join('&') : '')); })();</script>
'''


def years():
    out = subprocess.run(['node', '-e', 'global.window={};require("./discoveries-data.js");var C=window.DISCOVERY_CROSSINGS;'
                          'console.log(JSON.stringify([Math.min.apply(null,C.map(c=>c.yL)),Math.max.apply(null,C.map(c=>c.yA))]))'],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--source', required=True); a = ap.parse_args()
    src = a.source.rstrip('/')
    for f in ('journeys.js', 'journeys.css'):
        shutil.copyfile(src + '/' + f, f)   # the shared engine, byte-identical on every archive
    tpl = open(src + '/across.html', encoding='utf8').read()
    disc = open('discoveries.html', encoding='utf8').read()
    y0, y1 = years()

    # head: this archive's Discoveries head, without the redirect, plus the engine's stylesheet
    head = disc[:disc.index('</head>')].replace(REDIRECT, '')
    head = re.sub(r'<title>[^<]*</title>', '<title>Across the ocean: %s</title>' % TITLE, head, count=1)
    head = re.sub(r'<meta property="og:title" content="[^"]*" />', '<meta property="og:title" content="Across the ocean: %s" />' % TITLE, head, count=1)
    head = head.replace('georgeson-hiam/discoveries.html" />', 'georgeson-hiam/across.html" />', 1)
    jcss = re.search(r'<link rel="stylesheet" href="journeys\.css\?v=[^"]+" />', tpl).group(0)
    head = re.sub(r'(<link rel="stylesheet" href="brand\.css\?v=[^"]+" />)', jcss + '\n' + r'\1', head, count=1)

    body = tpl[tpl.index('</head>'):]
    tabs = ('<div class="bar" id="disc-sub"><span class="dseg" id="switch" role="group" aria-label="Discoveries pages">\n'
            '  <a href="across.html" class="site-tab is-current" aria-current="page">Across the ocean</a>\n'
            '  <a href="discoveries.html?view=stories" class="site-tab">Bookshelf</a>\n'
            '  <a href="discoveries.html?view=numbers" class="site-tab">Numbers</a>\n'
            '</span></div>')
    body = re.sub(r'<div class="bar" id="disc-sub">.*?</span></div>', lambda m: tabs, body, count=1, flags=re.S)
    body = re.sub(r'Every ocean crossing we know of, \d+ to \d+', 'Every ocean crossing we know of, %d to %d' % (y0, y1), body, count=1)
    body = re.sub(r'<p class="j-fine">[^<]*</p>', '<p class="j-fine">%s</p>' % FINE, body, count=1)
    body = re.sub(r"window\.ACROSS_CFG = \{ box: \[[^\]]*\],\n  groups: \{[^}]*\},\n  labels: \[.*?\] \};",
                  lambda m: "window.ACROSS_CFG = { box: %s,\n  groups: %s,\n  labels: %s };" % (BOX, GROUPS, LABELS), body, count=1, flags=re.S)
    assert 'georgeson:' in body and 'harris' not in body.lower().replace('harris-ledford', ''), 'template still names Harris'
    open('across.html', 'w', encoding='utf8').write(head + body)

    # discoveries.html: the tab, the card and the links go to the new page; old ?view=crossings links redirect
    d = disc
    if REDIRECT not in d: d = d.replace('<head>\n', '<head>\n' + REDIRECT + '\n', 1)
    d = d.replace('  <a href="discoveries.html?view=crossings" data-view="crossings" class="site-tab">Crossings</a>',
                  '  <a href="across.html" class="site-tab">Across the ocean</a>')
    d = d.replace('    <a class="card" href="discoveries.html?view=crossings" data-view="crossings">', '    <a class="card" href="across.html">')
    d = d.replace('      <h2>Crossings</h2>\n      <p>Every ocean crossing we know of, from',
                  '      <h2>Across the ocean</h2>\n      <p>Every ocean crossing we know of, from')
    d = d.replace('<span class="go">Open Crossings &rarr;</span>', '<span class="go">Open the map &rarr;</span>')
    d = d.replace('boats on the <a href="discoveries.html?view=crossings" data-view="crossings">Crossings</a> page, one for every family that sailed.',
                  'boats on the <a href="across.html">Across the ocean</a> map, one for every family that sailed.')
    d = d.replace('href="discoveries.html?view=crossings" data-view="crossings"', 'href="across.html"')
    if d != disc: open('discoveries.html', 'w', encoding='utf8').write(d)
    print('across.html built (%d to %d); discoveries.html points to it' % (y0, y1))


if __name__ == '__main__':
    main()
