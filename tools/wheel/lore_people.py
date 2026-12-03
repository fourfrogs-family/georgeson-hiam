"""Carry the Person IDs from the Master Sheet's Family Lore tab (column "Person IDs") into the stories on the site.
lore_people.json holds title -> person IDs, as read from the sheet. Update that file when the sheet changes, then:
    python3 -I tools/wheel/lore_people.py            (writes "who" into FAMILY_LORE in storymap.html)
    python3 -I tools/wheel/add_lenses.py wheel.html wheel.html   (refreshes the Wheel)
A story that is in the sheet but not on the site (kept off by the owner) is left alone. Run from the repo root."""
import json, re, sys
want = json.load(open('tools/wheel/lore_people.json', encoding='utf-8'))
s = open('storymap.html', encoding='utf-8').read()
m = re.search(r'const FAMILY_LORE\s*=\s*', s)
lore, n = json.JSONDecoder().raw_decode(s[m.end():])
end = m.end() + n
if json.dumps(lore, ensure_ascii=False) != s[m.end():end]:
    sys.exit('FAMILY_LORE is not written the way this tool writes it; stopping so nothing else changes.')
done, blank, missing = 0, [], []
for x in lore:
    if x['title'] not in want: missing.append(x['title']); continue
    if want[x['title']]: x['who'] = want[x['title']]; done += 1
    else: x.pop('who', None); blank.append(x['title'])
s = s[:m.end()] + json.dumps(lore, ensure_ascii=False) + s[end:]
open('storymap.html', 'w', encoding='utf-8').write(s)
print('Stories with people:', done, '| no Person ID yet:', blank, '| on the site but not in the list:', missing)
print('In the list but not on the site:', [t for t in want if t not in set(x['title'] for x in lore)])
