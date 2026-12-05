#!/usr/bin/env python3
"""Wheel data minimisation for private placeholders (LP-000 N10, Halley's go 4 Dec 2026).

Every page that embeds `const ANCESTORS = {...}` keeps, for an entry with `private: true`,
only: ahn, gen, pid, private, rel, branch, and name / given = "Private". Every other key
stays (so page code never meets a missing key) but holds an empty value of its own type
("" / [] / {} / false / null), and the `sex` key is removed. Deceased ancestors are not
touched: their `sex` feeds the card labels (Grandmother / Grandfather) and Discoveries'
first-name counts (Halley's call, 4 Dec 2026: keep sex for deceased ancestors).

The builder that first writes ANCESTORS is the build kit on the owner's computer (not in
any repo), and several repo tools re-dump the data, so run this after any rebuild and
before every push. It writes the JSON back in the page's own format, so nothing else in
the page changes. Safe to run twice.

    python3 -I tools/wheel/minimize_ancestors.py           # fix every page in the repo root
    python3 -I tools/wheel/minimize_ancestors.py --check   # pre-push gate: exit 1 if any
                                                           # private entry carries data
"""
import glob, json, re, sys

KEEP = ('ahn', 'gen', 'pid', 'private', 'rel', 'branch')
NAMED = {'name': 'Private', 'given': 'Private'}


def empty(v):
    if isinstance(v, str): return ''
    if isinstance(v, list): return []
    if isinstance(v, dict): return {}
    if isinstance(v, bool): return False
    return None


def is_empty(v):
    return v in ('', None, [], {}, False)


def dump_like(obj, raw):
    for kw in ({}, {'separators': (',', ':')}):
        if json.dumps(json.loads(raw), ensure_ascii=False, **kw) == raw:   # the page's own format
            return json.dumps(obj, ensure_ascii=False, **kw)
    sys.exit('STOP: ANCESTORS is in a JSON format this tool does not write back byte for byte')


def problems(entry):
    out = []
    if 'sex' in entry: out.append('sex')
    for k, v in entry.items():
        if k in KEEP or k == 'sex': continue
        if k in NAMED:
            if v != NAMED[k]: out.append(k)
        elif not is_empty(v):
            out.append(k)
    return out


def minimal(entry):
    m = {}
    for k, v in entry.items():
        if k == 'sex': continue
        m[k] = v if k in KEEP else NAMED.get(k, empty(v))
    return m


def main():
    check = '--check' in sys.argv
    bad = 0
    for page in sorted(glob.glob('*.html')):
        s = open(page, encoding='utf-8').read()
        m = re.search(r'const ANCESTORS\s*=\s*', s)
        if not m: continue
        obj, end = json.JSONDecoder().raw_decode(s, m.end())
        raw = s[m.end():end]
        vals = obj.values() if isinstance(obj, dict) else obj
        found = [(e.get('ahn'), problems(e)) for e in vals if e.get('private') and problems(e)]
        if check:
            for ahn, p in found:
                print(f'{page}: private entry ahn {ahn} carries {", ".join(p)}'); bad += 1
            continue
        if not found:
            print(f'{page}: private entries already minimal'); continue
        new = {k: (minimal(v) if v.get('private') else v) for k, v in obj.items()} if isinstance(obj, dict) \
            else [minimal(v) if v.get('private') else v for v in obj]
        text = dump_like(new, raw)
        open(page, 'w', encoding='utf-8').write(s[:m.end()] + text + s[end:])
        print(f'{page}: minimised {len(found)} private entries')
    if check:
        print(f'private Wheel entries carrying data: {bad}')
        return 1 if bad else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
