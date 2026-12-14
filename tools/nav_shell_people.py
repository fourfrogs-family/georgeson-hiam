#!/usr/bin/env python3
"""Nav shell prototype (14 Dec 2026): proto/nav-shell/people-data.js from the Wheel's ANCESTORS.
Only people the Wheel shows by name (private / living people are left out: fail closed).
Each row: id, name, ahnentafel number, branch key. Re-run after wheel.html changes."""
import json, re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'wheel.html').read_text(encoding='utf-8')
i = s.index('const ANCESTORS = ') + len('const ANCESTORS = ')
obj, end = json.JSONDecoder().raw_decode(s[i:])
rows = []
for k, p in obj.items():
    if p.get('private') or not p.get('pid') or not p.get('name') or p.get('name') == 'Private':
        continue
    br = str(p.get('branch') or '').strip().lower()
    rows.append({'id': p['pid'], 'n': p['name'], 'a': int(p['ahn']), 'b': br if br and br != 'all' else '', 'y': p.get('lifespan') or ''})
rows.sort(key=lambda r: r['a'])
out = ('/* Built by tools/nav_shell_people.py from wheel.html (people the Wheel names; private people left out). */\n'
       'window.FF_PEOPLE = ' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n')
dst = root / 'proto' / 'nav-shell' / 'people-data.js'
if '--check' in sys.argv:
    sys.exit(0 if dst.exists() and dst.read_text(encoding='utf-8') == out else 1)
dst.write_text(out, encoding='utf-8')
print(len(rows), 'people ->', dst.relative_to(root))
