#!/usr/bin/env python3
"""Moves never show a death (or birth) year as the year someone moved. Same file in georgeson-hiam and harris-ledford-archive.

  python3 tools/move_years_31dec.py          apply
  python3 tools/move_years_31dec.py --check  exit 1 if anything is out of date

A move in storymap.html may carry `yt`, the words shown in place of its year ("After 1918") when no record gives the year.
MOVES below holds the corrected years and, where the old sentence claimed too much, the new sentence. The tool also keeps
the same moves right in map-explore-data.js and discoveries-data.js. Run tools/version_tags.py afterwards.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.path.basename(ROOT)
# id: (who, start of the destination, year used for order, words shown or None, new sentence or None, year on the Discoveries chart or None)
MOVES = {
    'georgeson-hiam': {
        'ZBYT-M09': ('Adam Julius Jung', 'Conrad', 1918, 'After 1918', None, None),
        'ZBYT-M07': ('William F. Zbytovsky', 'Fort Wayne', 1940, 'After 1940', None, None),
        'M28': ('Lucy (Moldrem) Kendall', 'Minneapolis', 1900, 'After 1900', None, None),
        'M23': ('Tore & Birgit Lee', 'Freeman', 1880, 'After 1880', None, None),
        'GEO-M11': ('Mary E. (Dailey) Georgeson', 'Holmdel', 1978, '1978–80', None, None),
        'HIAM-M02': ('George C. Hiam', 'Medicine Hat', 1931, 'After 1931',
                     'George was still farming at Eureka in 1931. He died at Medicine Hat in August 1934. The record gives his home as Grassy Lake.', None),
        'M04': ('Mary C. Sawyer', 'Sherburne', 1815, 'By 1815', None, 1815),
    },
    'harris-ledford-archive': {
        'M02': ('Harris family', 'Chelsea', 1634, 'By 1634', 'The family had crossed by 1634, when Thomas Harris died at Chelsea.', None),
        'M09': ('Harris family', 'College Hill', 1904, None,
                'Leonard Stenson Harris came home from Washington for the sheriff’s sale on 28 May 1904. He bought the old home place and stayed.', 1904),
        'M11': ('Stenson family', 'Niagara Falls', 1850, 'By 1850',
                'John William Stenson sailed first, in March 1848. His father, John, was on his way to join him when he died at Niagara Falls in September 1850.', None),
        'M13': ('Stenson family', 'Fairfield', 1889, None,
                'John William Stenson farmed in Kansas for thirteen years, then landed in Spokane on 4 March 1889.', 1889),
    },
}[ARCH]
CODE = [
    ("rest: m.yA && m.yA !== m.yL ? 'arrived ' + m.yA : ''", "yt: m.yt, rest: !m.yt && m.yA && m.yA !== m.yL ? 'there by ' + m.yA : ''", 1),
    ("`}\">${it.year}</span>", "`}\">${it.yt || it.year}</span>", 2),
    ("const yrStr = arc.yL === arc.yA ?", "const yrStr = arc.yt ? arc.yt : arc.yL === arc.yA ?", 1),
]
EXPLORE = [("{ y: m.yL || m.yA || null, n: w", "{ y: m.yt ? null : m.yL || m.yA || null, n: w", 1),
           ("{ y: m.yA || m.yL || null, n: w", "{ y: m.yt ? null : m.yA || m.yL || null, n: w", 1)]
out = {}
def read(p): return out.get(p) or open(os.path.join(ROOT, p), encoding='utf-8').read()
def code(p, pairs):
    s = read(p)
    for a, b, n in pairs:
        if s.count(b) == n and a not in s: continue
        assert s.count(a) == n, (p, a, s.count(a))
        s = s.replace(a, b)
    out[p] = s

code('storymap.html', CODE)
code('tools/map_explore_15dec.js', EXPLORE)

L = read('storymap.html').split('\n'); done = set()
for i, l in enumerate(L):
    m = re.search(r"\bid\"?: ?['\"]([\w-]+)['\"], \"?branch", l)
    if not m or m[1] not in MOVES or not re.search(r'\byL"?:', l): continue
    who, dest, y, yt, text, _ = MOVES[m[1]]
    assert who in l and dest in l, m[1]
    js = '"yL"' in l; k = (lambda s: '"%s"' % s) if js else (lambda s: s); q = '"' if js else "'"
    l = re.sub(r',? ?"?yt"?: ?([\'"]).*?\1', '', l)
    l, n = re.subn(r'"?yL"?: ?\d+, ?"?yA"?: ?\d+', '%s: %d, %s: %d' % (k('yL'), y, k('yA'), y) + (', %s: %s%s%s' % (k('yt'), q, yt, q) if yt else ''), l); assert n == 1
    if text:
        for f in ('storyNote', 'tl'):
            l = re.sub(r'(\b%s"?: ?)([\'"])(?:\\.|(?!\2).)*\2' % f, lambda g: g[1] + g[2] + text + g[2], l)
    L[i] = l; done.add(m[1])
assert done == set(MOVES), set(MOVES) - done
out['storymap.html'] = '\n'.join(L)

s = read('map-explore-data.js'); a = s.index('var S = ') + 8; S, n = json.JSONDecoder().raw_decode(s[a:])
for lay in S:
    if lay['id'] not in ('x-from', 'x-to'): continue
    for who, dest, y, yt, _, _ in MOVES.values():
        hit = 0
        for j in lay['journeys']:
            for r in j['rows']:
                if r.get('n') == who and (j['title'].startswith(dest) if lay['id'] == 'x-to' else r['t'].startswith('to ' + dest)):
                    # the same family can reach one place twice: only the row this list is about
                    if lay['id'] == 'x-to' and who == 'Harris family' and dest == 'College Hill' and 'from Rosalia' not in r['t']: continue
                    if lay['id'] == 'x-from' and who == 'Harris family' and dest == 'College Hill' and 'Rosalia' not in j['title']: continue
                    r['y'] = None if yt else y; hit += 1
        assert hit == 1, (lay['id'], who, dest, hit)
    for j in lay['journeys']:
        ys = [r['y'] for r in j['rows'] if r['y']]
        j['rows'].sort(key=lambda r: r['y'] or 9999)
        j['y0'] = min(ys) if ys else None; j['y1'] = max(ys) if ys else 0
        j['when'] = '' if not ys else str(ys[0]) if min(ys) == max(ys) else '%d to %d' % (min(ys), max(ys))
    lay['journeys'].sort(key=lambda j: j['y0'] or 9999)
out['map-explore-data.js'] = s[:a] + json.dumps(S, ensure_ascii=False, separators=(',', ':')) + s[a + n:]

s = read('discoveries-data.js')
for who, dest, y, yt, _, cy in MOVES.values():
    if not cy: continue
    pat = r'(\["\w+",)\d+(,\d+,"%s[^"]*","%s[^"]*","%s",\d\])' % ('Rosalia' if dest == 'College Hill' else '', dest, re.escape(who))
    s, n = re.subn(pat, lambda g: g[1] + str(cy) + g[2], s); assert n == 1, (who, dest, n)
out['discoveries-data.js'] = s

stale = [p for p, t in out.items() if t != open(os.path.join(ROOT, p), encoding='utf-8').read()]
if '--check' in sys.argv:
    print('out of date: ' + ', '.join(stale) if stale else 'move years up to date'); sys.exit(bool(stale))
for p in stale: open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(out[p])
print('wrote', stale)
