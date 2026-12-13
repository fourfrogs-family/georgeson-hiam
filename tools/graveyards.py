#!/usr/bin/env python3
"""Family graveyards: a map of where the family is buried (13 Dec 2026).

    python3 -I tools/graveyards.py [--check]

Halley, 12 Dec 2026, 10:04 pm PT: "We can have a family graveyard map for sure ... but it doesn't belong in
migrations." So burials get their own page in Discoveries, graveyards.html, drawn by the shared journey-map
engine (journeys.js) as stops: one pin per place, one card per branch at that place.

Same tool in every archive. It reads:
  tools/graveyards.json - the hand-kept rows: person, place, the words visitors read (short and plain);
  wheel.html            - ANCESTORS (each person must be shown there as died, not private) and PLACES;
  across.html           - the page it starts from, so the header, branch pills, family lines and engine match.
It writes graveyards.html, and adds a "Graveyards" tab to the Discoveries page row in discoveries.html.

Places come only from the Wheel's PLACES or from a row's own "at" (copied from the master sheet's Places tab,
where places are set from evidence). Never a geocoder (place-integrity rule, 12 Dec 2026).
--check: exit 1 if a file would change (nothing is written).
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAB = '<a href="graveyards.html" class="site-tab">Graveyards</a>'


def e(t):
    return html.escape(t or '', quote=True)


def grab(page, name):
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', page)
    if not m:
        sys.exit('no ' + name + ' in wheel.html')
    return json.JSONDecoder().raw_decode(page[m.end():])[0]


def year(s):
    m = re.findall(r'\b(1[0-9]{3}|20[0-9]{2})\b', s or '')
    return int(m[-1]) if m else None


def build_data(cfg, A, P, groups):
    by = {}
    for a in A.values():
        by.setdefault(a['pid'], a)
    stops, seen = {}, set()
    for r in cfg['rows']:
        a = by.get(r['pid'])
        if not a or a.get('private') or not (a.get('deathDate') or re.search(r'\u2013\s*(?:c\. )?\d{4}', a.get('lifespan') or '')):
            sys.exit('not a person the Wheel shows as died: ' + r['pid'])
        if r['pid'] in seen:
            sys.exit('listed twice: ' + r['pid'])
        seen.add(r['pid'])
        if 'at' in r:
            lat, lon, name = r['at']
        elif r['place'] in P:
            lat, lon, name = P[r['place']]['lat'], P[r['place']]['lon'], P[r['place']]['n']
        else:
            sys.exit('place not on the Wheel and no "at": ' + r['place'])
        name = re.sub(r'\s*\(.*\)$', '', name)
        g = (a.get('branch') or '').lower()
        if g not in groups:
            g = next(iter(groups))
        k = r['place'] + '|' + g
        s = stops.setdefault(k, dict(id='gy-' + re.sub(r'[^a-z0-9]+', '-', k.lower()).strip('-'), group=g, place=name,
                                     lat=lat, lon=lon, town=False, people=[]))
        s['town'] = s['town'] or r.get('pin') == 'town'
        d = year(a.get('deathDate')) or year(a.get('lifespan'))
        s['people'].append(dict(pid=r['pid'], n=re.sub(r'"[^"]*" ', '', a['name']), text=r['text'], y=d,
                                sure=a.get('uncertainty') or '', link=r.get('link')))
    out = []
    for s in stops.values():
        s['people'].sort(key=lambda p: (p['y'] or 9999))
        ys = [p['y'] for p in s['people'] if p['y']]
        s['y0'], s['y1'] = (min(ys), max(ys)) if ys else (None, None)
        out.append(s)
    out.sort(key=lambda s: (s['y0'] or 9999, s['place']))
    return out


BUILDER = r'''/* Family graveyards: one stop per place and branch, from graveyards-data.js (tools/graveyards.py). */
(function () {
  var D = window.GRAVEYARDS, L = window.DISCOVERY_LAND, CFG = window.ACROSS_CFG;
  function ll(lat, lng) { return [(lng - L.lng0) * L.k, L.lat1 - lat]; }
  var SURE = { 'Working Theory': 'From a family tree', 'Probable': 'Probable' };
  var seen = {}; D.stops.forEach(function (s) { seen[s.place] = (seen[s.place] || 0) + 1; });
  var J = D.stops.map(function (s) {
    var n = s.people.length, facts = s.people.map(function (p) {
      var t = p.text + (SURE[p.sure] ? ' (' + SURE[p.sure].toLowerCase() + ')' : '');
      return [p.n + (p.y ? ', died ' + p.y : ''), t];
    });
    s.people.forEach(function (p) { if (p.link) facts.push([p.n, p.link[0], p.link[1]]); });
    return { id: s.id, group: s.group, title: s.place, y0: s.y0, y1: s.y1,
      when: !s.y0 ? '' : s.y0 === s.y1 ? String(s.y0) : s.y0 + ' to ' + s.y1,
      eyebrow: s.town ? 'Pin at the town, not the graveyard' : 'Pin at the graveyard', from: (seen[s.place] > 1 && CFG.groups[s.group] ? CFG.groups[s.group][0] + ' branch, ' : '') + (n === 1 ? 'one burial' : n + ' burials').replace(/^o/, seen[s.place] > 1 ? 'o' : 'O'), to: '',
      text: '', facts: facts, people: s.people.map(function (p) { return { n: p.n, href: 'wheel.html?person=' + p.pid }; }),
      pids: s.people.map(function (p) { return p.pid; }), theory: false, pts: [ll(s.lat, s.lon)], modes: [], art: null, guess: [] };
  });
  var b = D.box, a = ll(b[3], b[0]), z = ll(b[2], b[1]);
  window.JM_DATA = { groups: CFG.groups, unit: 'graveyard', journeys: J,
    base: { sea: true, land: L.d, bounds: [a[0], a[1], z[0], z[1]], labels: [] } };
})();

'''


def box(stops):
    lats = [s['lat'] for s in stops]
    lons = [s['lon'] for s in stops]
    pad = 3
    return [max(-118, min(lons) - pad), min(52, max(lons) + pad), min(lats) - pad, max(lats) + pad]


def build_page(tpl, cfg, data_tag, row):
    s = tpl
    t = cfg['title']
    s = re.sub(r'<title>[^<]*</title>', '<title>' + e(t) + '</title>', s, count=1)
    s = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*"', lambda m: m.group(1) + e(t) + '"', s)
    s = re.sub(r'(<meta (?:property|name)="(?:description|og:description|twitter:description)" content=")[^"]*"',
               lambda m: m.group(1) + e(cfg['sub']) + '"', s)
    # the Discoveries page row: discoveries.html's own row, with Graveyards as the current page
    s2 = re.sub(r'(<span class="dseg" id="switch"[^>]*>).*?(</span></div>)', lambda m: m.group(1) + row + m.group(2), s, count=1, flags=re.S)
    if s2 == s:
        sys.exit('no #switch row in across.html')
    s = s2
    # the ship drawings are not used here
    s = re.sub(r'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>.*?</defs></svg>\n', '', s, count=1, flags=re.S)
    cm = re.search(r'    <div class="j-ctl" role="group" aria-label="Map controls">.*?\n</div>', s, re.S)
    if not cm:
        sys.exit('no map controls in across.html')
    ctl = cm.group(0).replace('Replay the journey', 'Start again')
    main = '''<main class="jmap" id="jmap">
  <div class="jhead"><a class="jback" href="discoveries.html">&lsaquo; Back</a><h1>%s</h1><p>%s</p></div>
  <div class="j-stage">
    <div class="j-mapbox">
      <p id="year" aria-hidden="true" hidden></p>
      <svg id="map" tabindex="0" role="img" aria-roledescription="map" data-zoom="off" aria-label="Map of the places where family members are buried. Every place on it is also in the list."></svg>
      <div class="j-under"><ul class="j-key" aria-label="Map key"><li><svg width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="5.5" fill="#f1e7cf" stroke="#351f38" stroke-width="1.5"/></svg>A graveyard, or the town where it is</li></ul></div>
    </div>
%s
  </div>
  <div class="j-side">
    <div id="card" aria-live="polite" hidden></div>
    <h2 class="sr">Graveyards</h2>
    <p id="fstatus" class="sr" role="status"></p>
    <ul id="jlist"></ul>
    <p class="j-fine">%s</p>
  </div>
</main>''' % (e(t), e(cfg['sub']), ctl, e(cfg['intro']))
    s2 = re.sub(r'<main class="jmap" id="jmap">.*?</main>', lambda m: main, s, count=1, flags=re.S)
    if s2 == s:
        sys.exit('no <main class="jmap"> in across.html')
    s = s2
    # data: graveyards-data.js after the shared discoveries data (it holds the land outline)
    s = re.sub(r'(<script src="discoveries-data\.js[^"]*"></script>)',
               lambda m: m.group(1) + '\n<script src="graveyards-data.js?v=' + data_tag + '"></script>', s, count=1)
    # the page's own builder in place of the crossings builder; branch pills and family lines stay
    i = s.find('/* Across the ocean:')
    j = s.find('(function () {\n  var G = window.JM_DATA.groups', i)
    if i < 0 or j < 0:
        sys.exit('crossings builder not found in across.html')
    s = s[:i] + BUILDER + s[j:]
    s = s.replace("No crossings on the lines picked", "No graveyards on the lines picked")
    s = s.replace('if (window.FFShare) FFShare.drop(window.ACROSS_CFG.groups);   // branch-share.js',
                  'if (window.FFShare) FFShare.drop(window.ACROSS_CFG.groups);   // branch-share.js\nwindow.ACROSS_CFG.box = window.GRAVEYARDS.box;')
    s = re.sub(r"labels: \[\[[^\]]*\]\] \};", "labels: [] };", s, count=1)
    return s


def main():
    check = '--check' in sys.argv
    cfg = json.loads((ROOT / 'tools/graveyards.json').read_text(encoding='utf-8'))
    w = (ROOT / 'wheel.html').read_text(encoding='utf-8')
    tpl = (ROOT / 'across.html').read_text(encoding='utf-8')
    gm = re.search(r'groups: (\{[^}]*\})', tpl)
    groups = json.loads(re.sub(r"(\w+):", r'"\1":', gm.group(1)).replace("'", '"'))
    stops = build_data(cfg, grab(w, 'ANCESTORS'), grab(w, 'PLACES'), groups)
    data = dict(box=box(stops), stops=stops)
    js = '/* Family graveyards data: built by tools/graveyards.py from tools/graveyards.json and wheel.html. Do not edit. */\nwindow.GRAVEYARDS = ' + \
        json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    import hashlib
    tag = hashlib.sha1(js.encode()).hexdigest()[:8]
    disc = (ROOT / 'discoveries.html').read_text(encoding='utf-8')
    rowm = re.search(r'<span class="dseg" id="switch"[^>]*>(.*?)</span></div>', disc, re.S)
    if not rowm:
        sys.exit('no #switch row in discoveries.html')
    row = rowm.group(1)
    if 'graveyards.html' not in row:
        newrow = row.rstrip('\n') + '\n  ' + TAB + '\n'
        disc = disc.replace(row, newrow, 1)
        row = newrow
    cur = re.sub(r' data-view="[^"]*"', '', row).replace('class="site-tab is-current" aria-current="page"', 'class="site-tab"')
    cur = cur.replace(TAB, '<a href="graveyards.html" class="site-tab is-current" aria-current="page">Graveyards</a>')
    page = build_page(tpl, cfg, tag, cur)
    outs = {'graveyards-data.js': js, 'graveyards.html': page, 'discoveries.html': disc}
    changed = [f for f, v in outs.items() if not (ROOT / f).exists() or (ROOT / f).read_text(encoding='utf-8') != v]
    if check:
        print('would change: ' + ', '.join(changed) if changed else 'up to date')
        sys.exit(1 if changed else 0)
    for f in changed:
        (ROOT / f).write_text(outs[f], encoding='utf-8')
    print('%d places, %d people; wrote %s' % (len(stops), sum(len(s['people']) for s in stops), ', '.join(changed) or 'nothing'))


if __name__ == '__main__':
    main()
