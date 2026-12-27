#!/usr/bin/env python3
"""Builds family.html ("Everyone in the family tree") and whole-family-data.js from what the Family Wheel already
publishes, for an archive that has no GEDCOM of its own. Same page as Clint's (there the data comes from
tools/whole_family_gedcom.py). Identical in georgeson-hiam and mustermann-vandersample (27 Dec 2026: the archives
have the same pages wherever the data allows).

    python3 -I tools/whole_family_from_wheel.py            # from the repo root; safe to run again
    python3 -I tools/whole_family_from_wheel.py --check    # exit 1 if the data file is out of date

Who is listed: every named person on the Wheel (ANCESTORS) and every brother, sister and child its cards list (FAMILY).
Who is not: anyone the Wheel shows as Private, and, failing closed, any recent ancestor (great-grandparents and closer)
or relative off the Wheel with no death year who was born in the last 110 years or has no dates at all. Counts of people left out are never written anywhere.
Run after the Wheel's data changes, then: tools/wheel_whole_family_link.py, tools/family_search_24dec.py,
tools/site_search_26dec.js, tools/version_tags.py.
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEAR = 2026
CONF = {'Proven': 'records', 'Probable': 'probable', 'Educated Guess': 'guess', 'Working Theory': 'probable'}
wheel = open(os.path.join(ROOT, 'wheel.html'), encoding='utf-8').read()


def grab(name):
    i = wheel.index('const ' + name + ' = ') + len('const ' + name + ' = ')
    return json.JSONDecoder().raw_decode(wheel[i:])[0]


A = {int(k): v for k, v in grab('ANCESTORS').items()}
F = {int(k): v for k, v in grab('FAMILY').items()}


def norm(y):
    return re.sub(r'\s*[–-]\s*', '–', (y or '').strip())


def rid(seed):
    return 'h' + hashlib.md5(seed.encode('utf-8')).hexdigest()[:7]


def maybe_living(y):
    if re.search(r'\d{4}[^–]*–\s*(?:c\. |about |after |before )?\d{4}', y) or re.match(r'(?:d\.|died)', y): return False
    b = re.search(r'\d{4}', y)
    return not b or YEAR - int(b.group(0)) <= 110


def plain(place):   # a place label, without a research note in brackets
    return re.sub(r'\s+', ' ', re.sub(r'\s*\([^)]*\)', '', place or '')).strip(' ,;')


people, by_ahn, by_key = {}, {}, {}
for n, a in sorted(A.items()):
    if n == 1 or a.get('private') or a['name'] == 'Private': continue   # the centre is the family's own generation
    i = rid(a['pid'])
    by_ahn[n] = i
    if i in people: continue   # the same person in two places on the Wheel
    y = norm(a.get('lifespan'))
    if 1 < n < 16 and maybe_living(y): by_ahn.pop(n); continue   # a recent ancestor with no death year may be living
    p = {'id': i, 'n': a['name'], 'sx': a.get('sex') or ('M' if n > 1 and n % 2 == 0 else 'F' if n > 1 else ''), 'p': [], 'sp': [], 'k': [],
         'a': a['pid'], 'ahn': n, 'c': CONF.get(a.get('uncertainty'), 'sheet'), 'br': (a.get('branch') or '').lower()}
    if y: p['y'] = y
    for f, d, pl in (('b', 'birthDate', 'birthPlace'), ('d', 'deathDate', 'deathPlace')):
        v = [a.get(d) or '', plain(a.get(pl))]
        if v[0] or v[1]: p[f] = v
    people[i] = p
    by_key.setdefault((p['n'], y), i)


def add(e, br):
    """A brother, sister or child off the Wheel, once however many cards list them."""
    if e.get('a') in by_ahn: return by_ahn[e['a']]
    y = norm(e.get('y'))
    if e.get('a') or e['n'] == 'Private' or maybe_living(y): return None
    k = (e['n'], y)
    if k not in by_key:
        i = rid('%s|%s' % k)
        by_key[k] = i
        people[i] = {'id': i, 'n': e['n'], 'sx': '', 'p': [], 'sp': [], 'k': [], 'c': 'sheet', 'br': br}
        if y: people[i]['y'] = y
    return by_key[k]


def tie(child, parent):
    if child and parent and child != parent:
        if parent not in people[child]['p']: people[child]['p'].append(parent)
        if child not in people[parent]['k']: people[parent]['k'].append(child)


for n in by_ahn:
    for q in (2 * n, 2 * n + 1): tie(by_ahn[n], by_ahn.get(q))
    m = n + 1 if n % 2 == 0 else n - 1
    if n > 1 and m in by_ahn and by_ahn[m] != by_ahn[n]:
        s = people[by_ahn[n]]['sp']
        if not any(x['i'] == by_ahn[m] for x in s): s.append({'i': by_ahn[m], 'm': ''})
half = {}
for n, f in sorted(F.items()):
    br = (A.get(n, {}).get('branch') or '').lower()
    for e in f.get('k') or []: tie(add(e, br), by_ahn.get(n))
    for e in f.get('s') or []:
        i = add(e, br)
        for q in (2 * n, 2 * n + 1): tie(i, by_ahn.get(q))
        if i and not people[i]['p'] and n in by_ahn: half.setdefault(i, 'Sibling of ' + people[by_ahn[n]]['n'])
    for e in f.get('h') or []:
        i = add(e, br)
        if i and n in by_ahn: half.setdefault(i, 'Half-sibling of ' + people[by_ahn[n]]['n'])

for p in people.values():
    if p['p']: r = 'Child of ' + ' and '.join(people[q]['n'] for q in p['p'][:2])
    elif p['id'] in half: r = half[p['id']]
    elif p['k']: r = 'Parent of ' + people[p['k'][0]]['n']
    elif p['sp']: r = 'Married to ' + people[p['sp'][0]['i']]['n']
    else: r = 'In the family tree'
    p['r'] = r
    if p.get('br') in ('', 'all', 'paternal', 'maternal'): p.pop('br', None)
out = sorted(people.values(), key=lambda p: (p.get('ahn') or 10 ** 9, p['n']))
deepest = max(n.bit_length() for n in by_ahn)
order = [(A[n].get('branch') or '').lower() for n in (4, 5, 6, 7)]   # the archive's four families, in its order
data = {'meta': {'shown': len(out), 'deepest': deepest, 'order': order}, 'people': out}
text = ('/* Everyone in the family tree. Built by tools/whole_family_from_wheel.py from the Family Wheel (wheel.html). */\n'
        'window.FF_WHOLE_FAMILY = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
path = os.path.join(ROOT, 'whole-family-data.js')
if '--check' in sys.argv:
    ok = os.path.exists(path) and open(path, encoding='utf-8').read() == text
    print('whole-family-data.js is', 'up to date' if ok else 'OUT OF DATE'); sys.exit(0 if ok else 1)
open(path, 'w', encoding='utf-8').write(text)
print('wrote whole-family-data.js:', len(out), 'people,', sum(1 for p in out if p.get('ahn')), 'on the Wheel,', deepest, 'generations')
