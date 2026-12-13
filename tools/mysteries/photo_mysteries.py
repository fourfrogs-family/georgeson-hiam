"""Family Mysteries from photos with people who aren't named: one tool for every archive (13 Dec 2026).

    python3 -I tools/mysteries/photo_mysteries.py <archive-dir> [--check]

Halley's standing rule, 13 Dec 2026 (all archives and customers): when a photo has people who aren't named,
it becomes a Family Mystery, "Who else is in this photo?". This tool finds every such photo in the archive's
wheel.html data (by its caption or title: "not named", "unnamed", "not yet identified", "isn't named",
"possibly ...") and writes one question per photo into tools/mysteries/solve-data.json, after the
hand-written questions. Re-run it whenever photos or captions change, then run solve_page.py.

To make a photo a mystery, its caption says so in the sheet ("The others are not named."), never a list here.
Per-photo wording or a skip goes in tools/mysteries/photo-mysteries.json: {"<file>": {"q": ..., "skip": true}}.
Visitor text stays plain: no internal IDs, no process notes. A photo that shows living people is never used:
those photos are not on the public site.
--check: exit 1 if solve-data.json would change.
"""
import sys, os, re, json

PAT = re.compile(r"\b(not (yet )?(named|identified)|unnamed|unidentified|isn't named|aren't named|possibly)\b", re.I)
PHOTO_TYPES = ('Portrait', 'Family Photo', 'Family photo', 'Photo')


def load(repo):
    s = open(os.path.join(repo, 'wheel.html'), encoding='utf-8').read()
    A = json.loads(re.search(r'const ANCESTORS = (\{.*?\});\n', s).group(1))
    S = json.loads(re.search(r'const SRC = (\{.*?\});\n', s).group(1))
    d = re.search(r"const IMG_DIR = '([^']*)'", s)
    return A, S, (d.group(1) if d else '')


def photos(A, S):
    """Every public photo once, with the people it is filed under."""
    byp = {p['pid']: p for p in A.values() if p.get('pid')}
    out = {}
    for k, v in S.items():
        if v.get('f'):
            out.setdefault(v['f'], {'v': v, 'pids': [x[1] for x in v.get('pp', []) if len(x) > 1 and x[1] in byp]})
    for p in A.values():
        if p.get('private'):
            continue
        for im in p.get('images') or []:
            f = im.get('url', '')
            if f and not f.startswith('http'):
                e = out.setdefault(f, {'v': im, 'pids': [x[1] for x in im.get('pp', []) if len(x) > 1 and x[1] in byp]})
                if p['pid'] not in e['pids']:
                    e['pids'].append(p['pid'])
    return out, byp


def first(name):
    return (name or '').replace('"', '').split(' ')[0]


def build(repo):
    A, S, img_dir = load(repo)
    data_path = os.path.join(repo, 'tools', 'mysteries', 'solve-data.json')
    data = json.load(open(data_path, encoding='utf-8'))
    over_path = os.path.join(repo, 'tools', 'mysteries', 'photo-mysteries.json')
    over = json.load(open(over_path, encoding='utf-8')) if os.path.exists(over_path) else {}
    cal = open(os.path.join(repo, 'calendar.html'), encoding='utf-8').read()
    BR = re.search(r'const BR = \{([^\n]*?)\};', cal).group(1)
    br_keys = re.findall(r'(\w+):\[', BR)
    allp, byp = photos(A, S)
    qs = []
    for f, e in allp.items():
        v = e['v']
        o = over.get(f, {})
        if o.get('skip') or v.get('type') not in PHOTO_TYPES or v.get('shared'):
            continue
        text = ' '.join([v.get('title', ''), v.get('caption', ''), v.get('hh', '')])
        if not PAT.search(text):
            continue
        people = [byp[x] for x in e['pids'] if not byp[x].get('private')]
        if any(p.get('private') for p in [byp[x] for x in e['pids']]):
            continue  # a living person is tagged: never on the public page
        br = next((p.get('branch', '').lower() for p in people if p.get('branch', '').lower() in br_keys), br_keys[0])
        title = v.get('hh') or v.get('title') or 'A family photo'
        possibly = re.search(r'\bpossibly\b', text, re.I) and not re.search(r'not (yet )?(named|identified)|unnamed|others', text, re.I)
        none_named = re.search(r'\bthe people (in it )?are not named\b|\bpeople are not named\b', text, re.I)
        q = o.get('q') or ('Who is the person in this photo?' if possibly else 'Who are the people in this photo?' if none_named else 'Who else is in this photo?')
        records = [{'b': title, 't': v.get('caption') or 'The people in it are not all named.'}]
        if v.get('citation') or v.get('sx'):
            records.append({'b': 'Where the photo came from', 't': v.get('citation') or v.get('sx')})
        if people:
            records.append({'b': 'Filed with', 't': ', '.join('%s (%s)' % (p['name'].replace('"', ''), p.get('lifespan', '').replace(' ', '')) if p.get('lifespan') else p['name'] for p in people) + '.'})
        names = [first(p.get('given') or p['name']) for p in people]
        if possibly and not o.get('suggests'):
            o = dict(o, suggests='It may be %s, but nothing on the photo names the sitter.' % (people[0]['name'].replace('"', '') if people else 'a relative'),
                     missing=o.get('missing') or 'A record or a relative who can say who the sitter is.')
        suggests = o.get('suggests') or ('The people in it are probably family or close friends of %s. That is only a guess until someone knows a face.' % (' and '.join(names[:2]) if names else 'the family'))
        links = [{'href': 'wheel.html?person=%s' % p['pid'], 't': '%s on the family tree' % p['name'].replace('"', '')} for p in people[:3]]
        links.append({'href': 'share.html?kind=memory' + ('&person=%s' % people[0]['pid'] if people else ''), 't': 'Know who is in it? Share a memory'})
        stem = re.sub(r'\.\w+$', '', f).replace('img-', '')
        qs.append({
            'id': 'photo-' + stem, 'auto': 'photo', 'short': 'Who is in this photo: ' + title, 'b': br, 'q': q,
            'tree': 'A photo', 'status': 'Open question',
            'photo': {'src': img_dir + f, 'alt': title},
            'records': records, 'suggests': suggests,
            'missing': o.get('missing') or 'Names for the people who are not named.',
            'where': o.get('where') or ['Relatives who have a copy of this photo, or who remember it.',
                                        'The back of the original print, if anyone has it. Names and dates were often written there.'],
            'links': links,
        })
    qs.sort(key=lambda q: (br_keys.index(q['b']) if q['b'] in br_keys else 99, q['id']))
    keep = [q for q in data['questions'] if q.get('auto') != 'photo']
    new = dict(data, questions=keep + qs)
    return data_path, data, new, qs


def main():
    repo = [a for a in sys.argv[1:] if not a.startswith('--')][0]
    path, old, new, qs = build(repo)
    if '--check' in sys.argv:
        same = old == new
        print('up to date' if same else 'solve-data.json would change')
        sys.exit(0 if same else 1)
    json.dump(new, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(path, 'a', encoding='utf-8').write('\n')
    print('%d photo mysteries:' % len(qs))
    for q in qs:
        print('  ', q['b'], q['photo']['src'], '|', q['q'])


if __name__ == '__main__':
    main()
