"""Refresh the names and places that share.html and add-date.html suggest.

Reads the public (non-private) people and the places from wheel.html and
rewrites the PEOPLE and PLACES blocks in each page. Run from the repo root
after the Wheel gains or renames people or places:

    python3 -I tools/submissions/build_people.py
"""
import json
import re
import sys

wheel = open('wheel.html', encoding='utf-8').read()
start = wheel.index('const ANCESTORS = ') + len('const ANCESTORS = ')
ancestors, _ = json.JSONDecoder().raw_decode(wheel[start:])

rows = []
for a in ancestors.values():
    if a.get('private') or not a.get('pid') or not a.get('name') or a['name'] == 'Private':
        continue
    rows.append([a['pid'], a['name'], a.get('lifespan') or '', (a.get('branch') or '').lower(),
                 a.get('otherNames') or '', a.get('gen') or 99])
rows.sort(key=lambda r: (r[5], r[1]))

m = re.search(r'const PLACES\s*=\s*', wheel)
places_raw, _ = json.JSONDecoder().raw_decode(wheel[m.end():])
places = sorted([[k, v['n']] for k, v in places_raw.items() if v.get('n')], key=lambda r: r[1])


def js(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


for name in ('share.html', 'add-date.html'):
    try:
        page = open(name, encoding='utf-8').read()
    except FileNotFoundError:
        continue
    for tag, data in (('PEOPLE', rows), ('PLACES', places)):
        block = '/*%s-START*/%s/*%s-END*/' % (tag, js(data), tag)
        page, n = re.subn(r'/\*%s-START\*/.*?/\*%s-END\*/' % (tag, tag), lambda m: block, page, flags=re.S)
        if n != 1:
            sys.exit('%s: expected exactly one %s block, found %d' % (name, tag, n))
    open(name, 'w', encoding='utf-8').write(page)
    print('%s: %d people, %d places' % (name, len(rows), len(places)))
