#!/usr/bin/env python3
"""The same facts on every journey over land: who travelled, how they went, how long or how far, why (1 Jan 2027).

    python3 -I tools/land_facts_1jan.py [--check]

Halley, 1 Jan 2027: the facts on an ocean crossing "should be standard for every interesting crossing, atlantic or not".
Reads tools/land_facts.json ({page: {move id: [[label, words, link?]]}}) and puts the facts into each page's own data,
shown by the page's story card. What was usual then always starts with "At the time:". A move over the ocean links to its
page under Across the ocean instead. The moves themselves (heading, story, places, years, people) and the page's own title,
line and history come from tools/historic_routes.json (2 Jan 2027): a move may have no known start ("from" empty, no flat/flon)
or no known end; "plain" names people with no card of their own; "w" is the year in words; "via" lists the places between; "born" names
a child of the story born once the family was there, who is left out of Who travelled.
The page itself is drawn by land-page.js (tools/land_page_2jan.py, 2 Jan 2027).
Run tools/land_page_2jan.py, tools/map_layers_14dec.js and the version tags after it. --check: exit 1 if a page would change.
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


WORDS = {m['slug']: m for m in json.loads((ROOT / 'tools/historic_routes.json').read_text('utf-8'))['maps']}
FIELDS = ('group', 'who', 'from', 'flat', 'flon', 'to', 'tlat', 'tlon', 'y0', 'y1', 'dashed', 'w', 'via', 'plain', 'born')


def people(s):
    return json.JSONDecoder().raw_decode(s[re.search(r'const ANCESTORS\s*=\s*', s).end():])[0]


WHO = {a['pid']: re.sub(r'"[^"]*" ', '', a['name']) for a in people((ROOT / 'wheel.html').read_text('utf-8')).values() if not a.get('private')}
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
    for rx, t in ((r'<h1>[^<]*</h1>', '<h1>%s</h1>' % esc(W['title'])),
                  (r'(<meta property="og:description" content=")[^"]*', r'\g<1>%s' % html.escape(W['sub'])),
                  (r'(<summary>The history behind these moves</summary>)<p>[^<]*</p>', r'\1<p>%s</p>' % esc(W['history']))):
        s, k = re.subn(rx, t, s)
        if k != 1:
            sys.exit(page + ': the page words were not found')
    if s != was:
        stale.append(page)
        if '--check' not in sys.argv:
            f.write_text(s, 'utf-8')
print('land facts:', ('would change ' if '--check' in sys.argv else 'changed ') + ', '.join(stale) if stale else 'up to date')
sys.exit(1 if stale and '--check' in sys.argv else 0)
