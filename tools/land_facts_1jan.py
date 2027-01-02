#!/usr/bin/env python3
"""The same facts on every journey over land: who travelled, how they went, how long or how far, why (1 Jan 2027).

    python3 -I tools/land_facts_1jan.py [--check]

Halley, 1 Jan 2027: the facts on an ocean crossing "should be standard for every interesting crossing, atlantic or not".
Reads tools/land_facts.json ({page: {move id: [[label, words, link?]]}}) and puts the facts into each page's own data,
shown by the page's story card. What was usual then always starts with "At the time:". A move over the ocean links to its
page under Across the ocean instead. The moves themselves (heading, story, places, years, people) and the page's own title,
line and history come from tools/historic_routes.json (2 Jan 2027): a move may have no known start ("from" empty, no flat/flon)
or no known end; "plain" names people with no card of their own; "w" is the year in words; "via" lists the places between.
It also lets each move's address (?j=mv-...) follow the move that is open.
Run tools/map_layers_14dec.js and the version tags after it. --check: exit 1 if a page would change.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = 'window.HISTORIC = '


def esc(t):
    return html.escape(t, quote=False)


OLD = ("facts: m.how ? [['How', m.how]] : [], people", "facts: [], people")
NEW = "facts: m.facts || [], people"
READY = 'window.JM_READY = function (jm) { apply(jm); };'
ADDR = READY + """
  // each move has its own address: it follows the move that is open (1 Jan 2027)
  new MutationObserver(function () {
    var on = document.querySelectorAll('button[data-id][aria-pressed="true"]'), u = new URL(location.href);
    if (on.length !== 1 || u.searchParams.get('j') === on[0].dataset.id) return;
    ['trip', 'boat'].forEach(function (k) { u.searchParams.delete(k); }); u.searchParams.set('j', on[0].dataset.id); history.replaceState(null, '', u);
  }).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['aria-pressed'] });
  // on computers the page opens on its first story, like Across the ocean
  addEventListener('load', function () {
    if (innerWidth < 861 || /[?&](j|trip|boat)=/.test(location.search) || document.querySelector('button[data-id][aria-pressed="true"]')) return;
    var f = document.querySelector('#jlist li:not([hidden]) button[data-id]'); if (f) f.click();
  });"""

# on computers the list of moves sits under the map, beside the story, so no side of the page stays empty
CSS = ('<style id="land-side">@media (min-width:861px){.jmap .j-side{display:contents}.jmap{--r:3;grid-template-rows:auto auto auto auto 1fr}.jmap .j-stage{grid-column:1;grid-row:var(--r)}'
       '.jmap #card{grid-column:2;grid-row:var(--r)/span 3;align-self:start}.jmap #jlist{grid-column:1;grid-row:calc(var(--r) + 1);align-self:start}.jmap .j-fine{grid-column:1;grid-row:calc(var(--r) + 2)}}'
       '@media (min-width:1000px){.jmap{--r:2;grid-template-rows:auto auto auto 1fr}}'   # from here the history link sits beside the title and takes no row (brand.css)
       '@media (min-width:861px) and (min-height:760px){.jmap #card{position:sticky;top:calc(var(--ffh,0px) + 8px)}}</style>\n')

WORDS = {m['slug']: m for m in json.loads((ROOT / 'tools/historic_routes.json').read_text('utf-8'))['maps']}
FIELDS = ('group', 'who', 'from', 'flat', 'flon', 'to', 'tlat', 'tlon', 'y0', 'y1', 'dashed', 'w', 'via', 'plain')


def people(s):
    return json.JSONDecoder().raw_decode(s[re.search(r'const ANCESTORS\s*=\s*', s).end():])[0]


WHO = {a['pid']: re.sub(r'"[^"]*" ', '', a['name']) for a in people((ROOT / 'wheel.html').read_text('utf-8')).values() if not a.get('private')}
# a move with no known start stands on the place that is known
JS = [("var a = ll(m.flat, m.flon), b = ll(m.tlat, m.tlon), pts = [];", "var a = ll(m.flat == null ? m.tlat : m.flat, m.flon == null ? m.tlon : m.flon), b = ll(m.tlat == null ? m.flat : m.tlat, m.tlon == null ? m.flon : m.tlon), pts = [];"),
      ("when: m.y0 === m.y1 ?", "when: m.w ? m.w : m.y0 === m.y1 ?")]
stale = []
for page, moves in json.loads((ROOT / 'tools/land_facts.json').read_text('utf-8')).items():
    f = ROOT / (page + '.html')
    was = s = f.read_text('utf-8')
    i = s.index(DATA) + len(DATA)
    d, n = json.JSONDecoder().raw_decode(s[i:])
    W = WORDS[page]
    if {m['id'] for m in W['moves']} != set(moves):
        sys.exit(page + ': the moves in tools/historic_routes.json and in tools/land_facts.json differ')
    had = {m['id']: m for m in d['moves']}
    d['moves'] = []
    for x in W['moves']:
        m = had.get(x['id'], {'id': x['id']})
        for k in FIELDS:
            if k in x:
                m[k] = x[k]
            else:
                m.pop(k, None)
        m['line'] = x['line']
        m['people'] = [{'pid': p, 'n': WHO[p], 'href': 'wheel.html?person=' + p} for p in x.get('pids', [])]
        m['facts'] = moves[m['id']]
        d['moves'].append(m)
    s = s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + n:]
    for rx, t in ((r'<h1>[^<]*</h1><p>[^<]*</p></div>', '<h1>%s</h1><p>%s</p></div>' % (esc(W['title']), esc(W['sub']))),
                  (r'(<summary>The history behind these moves</summary>)<p>[^<]*</p>', r'\1<p>%s</p>' % esc(W['history']))):
        s, k = re.subn(rx, t, s)
        if k != 1:
            sys.exit(page + ': the page words were not found')
    for a, b in JS:
        s = s.replace(a, b)
        if b not in s:
            sys.exit(page + ': the map builder was not found')
    for o in OLD:
        s = s.replace(o, NEW)
    if s.count(NEW) != 2:
        sys.exit(page + ': the story card was not found')
    if 'button[data-id][aria-pressed="true"]' not in s:
        if s.count(READY) != 1:
            sys.exit(page + ': the place for the addresses was not found')
        s = s.replace(READY, ADDR)
    if 'id="land-side"' in s:
        s = s.replace(s[s.index('<style id="land-side">'):s.index('</style>\n', s.index('<style id="land-side">')) + 9], CSS, 1)
    else:
        s = s.replace('<style id="j-ctx-css">', CSS + '<style id="j-ctx-css">', 1)
    if s != was:
        stale.append(page)
        if '--check' not in sys.argv:
            f.write_text(s, 'utf-8')
print('land facts:', ('would change ' if '--check' in sys.argv else 'changed ') + ', '.join(stale) if stale else 'up to date')
sys.exit(1 if stale and '--check' in sys.argv else 0)
