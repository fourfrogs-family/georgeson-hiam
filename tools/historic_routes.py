#!/usr/bin/env python3
"""Historic migration maps: one page per migration, under Discoveries > Migrations (13 Dec 2026).

    python3 -I tools/historic_routes.py [--check]

Halley, 13 Dec 2026 (06:45Z), picked all six historic migrations offered (three for each family archive).
Same tool in every archive. It reads:
  tools/historic_routes.json - the maps and their moves, copied from the master sheet's Migrations tab
                               (Move ID, places, coordinates, years, solid or dotted), with the words visitors read;
  wheel.html                 - ANCESTORS: every pid on a move must be shown there as died and not private;
  across.html                - the page each map starts from (header, branch pills, family lines, shared engine).
It writes <slug>.html for each map, and adds each map's card to the Migrations chooser in discoveries.html
(and updates the landing card's line). Coordinates come only from the sheet (never a geocoder).
A map's "history" note is shown only once it is filled in (Research Desk checks the wording first).
--check: exit 1 if a file would change (nothing is written).
"""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = '<!--HISTORIC-START-->', '<!--HISTORIC-END-->'
CARD_SVG = ('<svg viewBox="0 0 300 110" aria-hidden="true"><rect x="14" y="10" width="272" height="92" rx="10" fill="#EEF2F1"/>'
            '<path d="M44 84 L120 60 L190 70 L258 30" fill="none" stroke="#6B4E9B" stroke-width="3" stroke-linecap="round" stroke-dasharray="1.5 7"/>'
            '<path d="M44 84 L120 60" fill="none" stroke="#2A7F86" stroke-width="3" stroke-linecap="round"/>'
            '<g fill="#fff" stroke="#2a1a2c" stroke-width="2.5"><circle cx="44" cy="84" r="6"/><circle cx="120" cy="60" r="5"/><circle cx="190" cy="70" r="5"/></g>'
            '<circle cx="258" cy="30" r="6" fill="#2a1a2c"/></svg>')


def e(t):
    return html.escape(t or '', quote=True)


def grab(page, name):
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', page)
    if not m:
        sys.exit('no ' + name + ' in wheel.html')
    return json.JSONDecoder().raw_decode(page[m.end():])[0]


def died(a):
    """Shown on the Wheel as died, or born so long ago (before 1880) that they cannot be living; never private."""
    if not a or a.get('private'):
        return False
    life = a.get('lifespan') or ''
    if a.get('deathDate') or re.search(r'–\s*(?:c\. )?\d{4}', life):
        return True
    b = re.search(r'\b(1[0-9]{3})\b', life)
    return bool(b and int(b.group(1)) < 1880)


BUILDER = r'''/* Historic migration map: one journey per move, from the page's own data (tools/historic_routes.py). */
(function () {
  var D = window.HISTORIC, L = window.DISCOVERY_LAND, CFG = window.ACROSS_CFG;
  function ll(lat, lng) { return [(lng - L.lng0) * L.k, L.lat1 - lat]; }
  // A move is a straight line (the move, not the road), cut into short stretches so the engine can tell land from sea
  // along it (v1.5.0). How they travelled is not recorded, so it is the plain moving dot on land and at sea; walkers only
  // where walking is documented (Research Desk, 13 Dec 2026: the Volga colonists went mostly by water).
  var N = 24;
  // A map may give the usual route of its time (m.route, m.modes from the map's "typical" block, sourced by the Research
  // Desk): then the vehicle changes by leg along it and the card says "Usually" (13 Dec 2026, To the Volga).
  var J = D.moves.map(function (m) {
    var a = ll(m.flat, m.flon), b = ll(m.tlat, m.tlon), pts = [];
    if (m.route) {
      pts = m.route.map(function (q) { return ll(q[0], q[1]); });
      return { id: 'mv-' + m.id.toLowerCase(), group: m.group, title: m.who, y0: m.y0, y1: m.y1,
        when: m.y0 === m.y1 ? String(m.y0) : m.y0 + ' to ' + m.y1, from: m.from, to: m.to,
        text: m.line, facts: m.how ? [['How', m.how]] : [], people: m.people, pids: m.people.map(function (p) { return p.pid; }),
        theory: true, pts: pts, modes: m.modes, art: m.y0 < 1800 ? { sail: m.y0 < 1700 ? 'w14' : 'w15' } : null, guess: m.modes.map(function () { return true; }) };
    }
    for (var k = 0; k <= N; k++) pts.push([a[0] + (b[0] - a[0]) * k / N, a[1] + (b[1] - a[1]) * k / N]);
    return { id: 'mv-' + m.id.toLowerCase(), group: m.group, title: m.who, y0: m.y0, y1: m.y1,
      when: m.y0 === m.y1 ? String(m.y0) : m.y0 + ' to ' + m.y1, from: m.from, to: m.to,
      text: m.line, facts: [], people: m.people, pids: m.people.map(function (p) { return p.pid; }),
      theory: m.dashed, pts: pts, ways: { land: m.way || 'mark', sea: 'mark' }, art: null,
      guess: pts.slice(1).map(function () { return m.dashed; }) };
  });
  var b = D.box, a = ll(b[3], b[0]), z = ll(b[2], b[1]);
  window.JM_DATA = { groups: CFG.groups, unit: 'move', journeys: J,
    base: { sea: true, land: L.d, ll: ll, landBox: [0, 0, L.w, L.h], bounds: [a[0], a[1], z[0], z[1]], labels: [] } };
})();

'''


def box(moves):
    lats = [v for m in moves for v in (m['flat'], m['tlat'])] + [q[0] for m in moves for q in m.get('route', [])]
    lons = [v for m in moves for v in (m['flon'], m['tlon'])] + [q[1] for m in moves for q in m.get('route', [])]
    pad = 2.5
    return [max(-118, min(lons) - pad), min(52, max(lons) + pad), min(lats) - pad, max(lats) + pad]


def page(tpl, cfg, mp, moves, groups):
    s = tpl
    t = mp['title']
    s = re.sub(r'<title>[^<]*</title>', '<title>' + e(t) + '</title>', s, count=1)
    s = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*"', lambda m: m.group(1) + e(t) + '"', s)
    s = re.sub(r'(<meta (?:property|name)="(?:description|og:description|twitter:description)" content=")[^"]*"', lambda m: m.group(1) + e(mp['sub']) + '"', s)
    # the vehicle drawings stay: the walkers carry overland moves (engine v1.5.0, 13 Dec 2026)
    # heading, history note, map label, key, list heading, fine print
    s2 = re.sub(r'<div class="jhead">.*?</div>', lambda m: '<div class="jhead"><a class="jback" href="discoveries.html?view=migrations">&lsaquo; Back</a><h1>%s</h1><p>%s</p></div>' % (e(t), e(mp['sub'])), s, count=1, flags=re.S)
    if s2 == s:
        sys.exit('no jhead in across.html')
    s = re.sub(r'\n\s*<details class="j-ctx" id="j-ctx">.*?</details>', '', s2, count=1, flags=re.S)
    if mp.get('history'):
        s = s.replace('</div>\n  <div class="j-stage">', '</div>\n  <details class="j-ctx" id="j-ctx"><summary>The history behind these moves</summary><p>%s</p></details>\n  <div class="j-stage">' % e(mp['history']), 1)
    s = re.sub(r'(<svg id="map"[^>]*aria-label=")[^"]*"', lambda m: m.group(1) + 'Map of the family moves in ' + e(t) + '. Every move on it is also in the list."', s, count=1)
    key = ''.join('<li><svg width="26" height="10" aria-hidden="true"><path d="M2 5h22" stroke="#4a2f4e" stroke-width="2.4"%s stroke-linecap="round"/></svg>%s</li>'
                  % (da, e(lab)) for da, lab, need in ((' ', cfg['keySolid'], any(not m['dashed'] for m in moves)),
                                                        (' stroke-dasharray="1.5 5"', cfg['keyDashed'], any(m['dashed'] for m in moves))) if need)
    s = re.sub(r'<ul class="j-key" aria-label="Map key">.*?</ul>', lambda m: '<ul class="j-key" aria-label="Map key">' + key.replace('stroke-width="2.4" stroke', 'stroke-width="2.4" stroke') + '</ul>', s, count=1, flags=re.S)
    s = s.replace('<h2 class="sr">Crossings</h2>', '<h2 class="sr">Moves</h2>', 1)
    s = re.sub(r'<p class="j-fine">.*?</p>', lambda m: '<p class="j-fine">' + e(cfg['fine']) + '</p>', s, count=1, flags=re.S)
    data = {'box': box(moves), 'moves': moves}
    js = 'window.HISTORIC = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    i = s.find('/* Across the ocean:')
    j = s.find('(function () {\n  var G = window.JM_DATA.groups', i)
    if i < 0 or j < 0:
        sys.exit('crossings builder not found in across.html')
    s = s[:i] + js + BUILDER + s[j:]
    s = s.replace('No crossings on the lines picked', 'No moves on the lines picked').replace('None of these crossings are', 'None of these moves are')
    s = re.sub(r"labels: \[\[[^\]]*\]\] \};", "labels: [] };", s, count=1)
    return s


def chooser(disc, cfg):
    cards = ''.join('\n    <a class="card" href="%s.html">\n      %s\n      <span class="eyebrow">%s</span>\n      <h2>%s</h2>\n      <p>%s</p>\n      <span class="go">Open the map &rarr;</span>\n    </a>'
                    % (m['slug'], CARD_SVG, e(m['kicker']), e(m['title']), e(m['blurb'])) for m in cfg['maps'])
    block = START + cards + '\n    ' + END
    i = disc.find('<main id="view-migrations"')
    if i < 0:
        sys.exit('no Migrations chooser in discoveries.html')
    j = disc.find('</main>', i)
    sec = disc[i:j]
    if START in sec:
        sec2 = re.sub(re.escape(START) + '.*?' + re.escape(END), lambda m: block, sec, count=1, flags=re.S)
    else:
        k = sec.rfind('</div>')
        sec2 = sec[:k].rstrip() + '\n    ' + block + '\n  ' + sec[k:]
    disc = disc[:i] + sec2 + disc[j:]
    # the landing card's line names every map
    disc = re.sub(r'(<a class="card" href="discoveries\.html\?view=migrations" data-view="migrations">.*?<h2>Migrations(?: and maps)?</h2>\s*<p>)[^<]*(</p>)',
                  lambda m: m.group(1) + e(cfg['landing']) + m.group(2), disc, count=1, flags=re.S)
    return disc


def main():
    check = '--check' in sys.argv
    cfg = json.loads((ROOT / 'tools/historic_routes.json').read_text(encoding='utf-8'))
    A = grab((ROOT / 'wheel.html').read_text(encoding='utf-8'), 'ANCESTORS')
    by = {}
    for a in A.values():
        by.setdefault(a['pid'], a)
    tpl = (ROOT / 'across.html').read_text(encoding='utf-8')
    groups = json.loads(re.sub(r"(\w+):", r'"\1":', re.search(r'groups: (\{[^}]*\})', tpl).group(1)).replace("'", '"'))
    outs, ids = {}, set()
    for mp in cfg['maps']:
        moves = []
        for m in mp['moves']:
            if m['id'] in ids:
                sys.exit('move listed twice: ' + m['id'])
            ids.add(m['id'])
            if m['group'] not in groups:
                sys.exit('unknown branch %s on %s' % (m['group'], m['id']))
            if max(m['y0'], m['y1']) > 1950:
                sys.exit('move after 1950 (living-person risk): ' + m['id'])
            ppl = []
            for p in m.get('pids', []):
                if not died(by.get(p)):
                    sys.exit('not a person the Wheel shows as died: %s on %s' % (p, m['id']))
                ppl.append({'pid': p, 'n': re.sub(r'"[^"]*" ', '', by[p]['name']), 'href': 'wheel.html?person=' + p})
            mm = {k: m[k] for k in ('id', 'group', 'who', 'from', 'flat', 'flon', 'to', 'tlat', 'tlon', 'y0', 'y1', 'dashed', 'line')}
            mm['who'] = re.sub(r'\s*\(P\d+\)', '', mm['who'])
            mm['people'] = ppl
            if m.get('way'):
                mm['way'] = m['way']
            ty = mp.get('typical')
            if ty and m.get('typical', True):
                # the usual route of the time: home, then each leg's points, then the move's own end; one mode per stretch
                route, modes = [[m['flat'], m['flon']]], []
                for leg in ty['via']:
                    pts = leg.get('pts') or ([leg['to']] if leg.get('to') else [[m['tlat'], m['tlon']]])
                    for q in pts:
                        route.append(q)
                        modes.append(leg['mode'])
                mm['route'], mm['modes'], mm['how'] = route, modes, ty['how']
            moves.append(mm)
        moves.sort(key=lambda m: (m['y0'], m['y1']))
        outs[mp['slug'] + '.html'] = page(tpl, cfg, mp, moves, groups)
    outs['discoveries.html'] = chooser((ROOT / 'discoveries.html').read_text(encoding='utf-8'), cfg)
    changed = [f for f, v in outs.items() if not (ROOT / f).exists() or (ROOT / f).read_text(encoding='utf-8') != v]
    if check:
        print('would change: ' + ', '.join(changed) if changed else 'up to date')
        sys.exit(1 if changed else 0)
    for f in changed:
        (ROOT / f).write_text(outs[f], encoding='utf-8')
    print('%d maps, %d moves; wrote %s' % (len(cfg['maps']), len(ids), ', '.join(changed) or 'nothing'))


if __name__ == '__main__':
    main()
