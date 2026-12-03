#!/usr/bin/env python3
"""Build discoveries-data.js for discoveries.html from data the site already publishes.

Run from the repo root after the Wheel's people or dates change:

    python3 -I tools/build_discoveries.py --dry-run
    python3 -I tools/build_discoveries.py

It reads ANCESTORS from wheel.html (already masked for privacy) and FAMILY_LORE
from storymap.html (the family stories already shown there), and never the
Master Sheet, so nothing private can reach the page through it.

Left out, always:
  - anyone the Wheel marks private;
  - anyone who may be living: no death date and born within the last 110 years
    (or no death date and in generations 1 to 3 with no birth year).
Each person is written once, even when they sit on the Wheel twice.

"u" is how sure the person's place in the family tree is. The Wheel's rating on
a person describes the link from that person up to their parents, so a person's
own place rests on the ratings of everyone between them and the centre of the
Wheel. "u" is the weakest of those: '' proven, 'probable' or 'unproven'
(Working Theory and Educated Guess both count as unproven). Someone who sits on
the Wheel twice gets the stronger of the two paths.

Dates are parsed into {y, m, d, q}; q says how exact the record is:
  ''  as exact as given (day, month or year only, see m and d)
  'c' about ("c. 1828")      'a' after ("aft. 1880")      'b' before
"""
import datetime
import json
import os
import re
import sys

MONTHS = {m: i + 1 for i, m in enumerate(
    ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
BRANCHES = ('georgeson', 'rosenow', 'hiam', 'berg')
LIVING_WINDOW = 110


def parse_date(text):
    t = (text or '').strip()
    if not t:
        return None
    low = t.lower()
    q = ''
    m = re.match(r'^(c\.|ca\.|circa|abt\.?|about|aft\.?|after|bef\.?|before)\s*', low)
    if m:
        word = m.group(1)
        q = 'a' if word.startswith('af') else 'b' if word.startswith('be') else 'c'
        low = low[m.end():]
    m = re.match(r'^(?:(\d{1,2})\s+)?(?:([a-z]{3})[a-z]*\.?\s+)?(\d{4})$', low)
    if not m:
        return {'raw': t, 'bad': True}
    day, mon, year = m.groups()
    out = {'y': int(year), 'q': q, 't': t}
    if mon:
        if mon not in MONTHS:
            return {'raw': t, 'bad': True}
        out['m'] = MONTHS[mon]
        if day:
            out['d'] = int(day)
    elif day:
        return {'raw': t, 'bad': True}
    return out


def load_ancestors(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'const\s+ANCESTORS\s*=\s*', s)
    if not m:
        sys.exit('ANCESTORS not found in ' + path)
    data, _ = json.JSONDecoder().raw_decode(s[m.end():])
    return data


RANK = {'': 0, 'probable': 1, 'working theory': 2, 'educated guess': 2}
RANK_WORD = ['', 'probable', 'unproven']


def chain_ratings(anc):
    """Weakest link between each person and the centre, best path per person ID."""
    by_ahn = {int(a['ahn']): a for a in anc.values()}
    best = {}
    for ahn, a in by_ahn.items():
        worst, n = 0, ahn // 2
        while n >= 1:
            child = by_ahn.get(n)
            if child is None:
                worst = 2
                break
            key = (child.get('uncertainty') or '').strip().lower()
            if key not in RANK:
                sys.exit('Unknown rating "%s" on %s' % (child.get('uncertainty'), child.get('pid')))
            worst = max(worst, RANK[key])
            n //= 2
        pid = a.get('pid') or ''
        best[pid] = min(best.get(pid, 9), worst)
    return best


def load_stories(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'const\s+FAMILY_LORE\s*=\s*', s)
    if not m:
        sys.exit('FAMILY_LORE not found in ' + path)
    data, _ = json.JSONDecoder().raw_decode(s[m.end():])
    out, missing = [], []
    for x in data:
        if x.get('b') not in BRANCHES:
            continue
        st = {'y': x.get('year'), 't': x.get('title') or '', 'pl': x.get('mp') or x.get('place') or '',
              'b': x['b'], 'd': x.get('desc') or ''}
        pics = [f for f in [x.get('f')] + [(m_.get('f') if isinstance(m_, dict) else m_) for m_ in (x.get('more') or [])] if f]
        for f in pics:
            if not os.path.exists(f):
                missing.append('%s: picture %s is not in the repo, left off' % (st['t'], f))
        pics = [f for f in pics if os.path.exists(f)]
        if pics:
            st['f'] = pics
        out.append(st)
    out.sort(key=lambda z: (z['y'] or 0, z['t']))
    return out, missing


def main():
    dry = '--dry-run' in sys.argv
    this_year = datetime.date.today().year
    people, seen, skipped_living, bad_dates, private = [], set(), [], [], 0
    anc = load_ancestors('wheel.html')
    chain = chain_ratings(anc)
    for a in anc.values():
        if a.get('private'):
            private += 1
            continue
        pid = a.get('pid') or ''
        if not pid or pid in seen:
            continue
        seen.add(pid)
        b, d = parse_date(a.get('birthDate')), parse_date(a.get('deathDate'))
        for label, v in (('birth', b), ('death', d)):
            if v and v.get('bad'):
                bad_dates.append('%s %s: %s date "%s" not understood, left blank' % (pid, a['name'], label, v['raw']))
        b = None if (b and b.get('bad')) else b
        d = None if (d and d.get('bad')) else d
        maybe_living = d is None and (
            (b is not None and b['y'] > this_year - LIVING_WINDOW) or (b is None and a.get('gen', 99) <= 3))
        if maybe_living:
            skipped_living.append('%s %s' % (pid, a['name']))
            continue
        branch = (a.get('branch') or '').lower()
        if branch not in BRANCHES:
            continue
        given = re.sub(r'["“”(][^"“”)]*["“”)]', ' ', a.get('given') or '').split()
        country = a.get('country') or ''
        p = {'id': pid, 'n': a['name'], 'f': given[0] if given else '', 's': a.get('sex') or '',
             'br': branch, 'g': a.get('gen'), 'c': '' if country == 'Unknown' else country,
             'u': RANK_WORD[chain[pid]]}
        if b:
            p['b'] = b
        if d:
            p['d'] = d
        if a.get('emigrationYear'):
            p['em'] = int(a['emigrationYear'])
        people.append(p)

    people.sort(key=lambda p: p['id'])
    print('People written: %d (private on the Wheel and left out: %d)' % (len(people), private))
    print('Left out as possibly living: %s' % (', '.join(skipped_living) or 'nobody'))
    for line in bad_dates:
        print('  ' + line)
    print('With a birth year: %d; with a death year: %d; with both: %d' % (
        sum(1 for p in people if 'b' in p), sum(1 for p in people if 'd' in p),
        sum(1 for p in people if 'b' in p and 'd' in p)))
    print('Place in the tree: proven %d, probable %d, unproven %d' % tuple(
        sum(1 for p in people if p['u'] == w) for w in RANK_WORD))
    stories, missing = load_stories('storymap.html')
    print('Family stories written: %d (%d with a picture)' % (len(stories), sum(1 for z in stories if 'f' in z)))
    for line in missing:
        print('  ' + line)
    if dry:
        print('Dry run: nothing written.')
        return
    body = json.dumps(people, ensure_ascii=False, separators=(',', ':'))
    with open('discoveries-data.js', 'w', encoding='utf8') as f:
        f.write('/* Written by tools/build_discoveries.py from wheel.html. Do not edit by hand. */\n')
        f.write('window.DISCOVERY_PEOPLE=' + body + ';\n')
        f.write('window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('Wrote discoveries-data.js')


if __name__ == '__main__':
    main()
