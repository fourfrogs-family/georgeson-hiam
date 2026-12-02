"""Refresh the list of names that share.html suggests under "Who is in it?".

Reads the public (non-private) people from wheel.html and rewrites the block
between PEOPLE-START and PEOPLE-END in share.html. Run from the repo root
after the Wheel gains or renames people:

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

block = '/*PEOPLE-START*/' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '/*PEOPLE-END*/'
page = open('share.html', encoding='utf-8').read()
new, n = re.subn(r'/\*PEOPLE-START\*/.*?/\*PEOPLE-END\*/', lambda m: block, page, flags=re.S)
if n != 1:
    sys.exit('share.html: expected exactly one PEOPLE block, found %d' % n)
open('share.html', 'w', encoding='utf-8').write(new)
print('share.html: %d people' % len(rows))
