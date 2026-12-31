#!/usr/bin/env python3
"""Take in-copyright newspaper scans off the public archive, keeping their story in brief (15 Dec 2026).

Counsel (14 Dec): an in-copyright clipping cannot sit in a public repo. Halley (14 Dec 4:50 pm PT) picked
"swap to caption + citation" and, for the Newspapers rebuild, clippings from 1964 on show their story in
brief and citation, never the scan. tools/held_scans.json lists the scans, with the retelling (sheet Images
S, "Display caption") and citation (T, "Display source line") that stand in for each.

What it does, for every listed file:
  1. removes the picture and its copies (thumbs/, web/, frames/) from the tree (git history is not rewritten);
  2. in every page and data file of the site: a source or picture entry that is a newspaper or obituary
     keeps its words and loses its file ("held": true, caption and source from the sheet), which
     tools/finds_nav_13dec.py turns into a story in brief on Newspapers; any other list entry, map key or
     file-name list entry that points at the file is removed.
Run it, then tools/finds_nav_13dec.py, tools/papers_daily_15dec.py and tools/version_tags.py.
--check exits 1 if any listed file, or any newspaper/obituary scan from 1964 on, is still on the site.
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, 'tools', 'held_scans.json')
CHECK = '--check' in sys.argv
DEC = json.JSONDecoder()
SKIP_DIRS = {'.git', 'tools', 'vendor', 'fonts', 'node_modules'}


def site_files():
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in SKIP_DIRS]
        for f in fs:
            if f.endswith(('.html', '.js', '.json')):
                yield os.path.join(d, f)


def enclosing(t, i, end):
    """The smallest JSON object or array literal around t[i:end], as (start, stop, value), or None."""
    best = None
    k = i
    for _ in range(400):
        k = max(t.rfind('{', 0, k), t.rfind('[', 0, k))
        if k < 0:
            break
        try:
            v, stop = DEC.raw_decode(t, k)
        except ValueError:
            continue
        if stop >= end:
            best = (k, stop, v)
            break
    return best


def drop_span(t, a, b):
    """Remove t[a:b], a list entry or "key": value pair, with one neighbouring comma."""
    m = re.compile(r'\s*,\s*').match(t, b)
    if m:
        return t[:a] + t[m.end():]
    m = re.search(r',\s*$', t[:a])
    if m:
        return t[:m.start()] + t[b:]
    return t[:a] + t[b:]


def rewrite(t, f, info):
    stem = f.rsplit('.', 1)[0]
    n = 0
    while True:
        m = re.search(r'"((?:[^"\\]|\\.)*' + re.escape(stem) + r'(?:[^"\\]|\\.)*)"', t)
        if not m:
            return t, n
        n += 1
        a, b = m.start(), m.end()
        after = re.compile(r'\s*:\s*').match(t, b)
        if after:   # a map key ("img-x.png": "thumbs/..." or "img-x": [...]): drop the pair
            _, stop = DEC.raw_decode(t, after.end())
            t = drop_span(t, a, stop)
            continue
        box = enclosing(t, a, b)
        if box and isinstance(box[2], list):   # a plain list of file names
            t = drop_span(t, a, b)
            continue
        if not box:
            raise SystemExit('held_scans: %s: cannot read the data around %s' % (f, m.group(1)))
        s0, s1, obj = box
        kind = obj.get('type') or obj.get('k') or obj.get('Visual_Type') or ''
        if kind in ('Obituary', 'Newspaper') and ('title' in obj or 'head' in obj):
            for key in ('f', 'url', 'img', 'u', 'o', 'id'):   # the words stay, the scan and its Drive link go
                if key in obj and stem in str(obj[key]):
                    obj[key] = ''
            obj['held'] = True
            for key in ('caption', 'cap'):
                if key in obj:
                    obj[key] = info['cap']
            for key in ('sx', 'cite'):
                if key in obj:
                    obj[key] = info['cite']
            if 'citation' in obj:
                obj['citation'] = info['cite'].replace('Source: ', '', 1)
            if info.get('y'):
                for key in ('year', 'y', 'kd'):
                    if key in obj:
                        obj[key] = info['y'] if isinstance(obj[key], int) else str(info['y'])
            if 'hb' in obj:
                del obj['hb']
            t = t[:s0] + json.dumps(obj, ensure_ascii=False) + t[s1:]
            if stem in json.dumps(obj, ensure_ascii=False):
                raise SystemExit('held_scans: %s still names %s' % (f, stem))
        else:   # a picture list entry (map docs, story pictures, share items): the entry goes
            t = drop_span(t, s0, s1)


def family_keys():
    """Clippings kept in the private store and served by short-lived links (family-media-list.js, 21 Dec 2026)."""
    p = os.path.join(ROOT, 'family-media-list.js')
    if not os.path.exists(p):
        return set()
    m = re.search(r"keys:\s*'([^']*)'", open(p, encoding='utf-8').read())
    return set(m.group(1).split()) if m else set()


def late_scans():
    """Newspaper or obituary entries from 1964 on that still carry a file: the --check rule.
    A file kept in the private store is allowed, but it must not be in the tree."""
    bad = []
    fam = family_keys()
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x != '.git']
        for x in fs:
            m = re.match(r'(?:(?:thumbs|web|frames)--)?img-([a-z0-9]{10})\.jpg$', x)
            if m and m.group(1) in fam:
                bad.append('private-store file in the tree: ' + os.path.relpath(os.path.join(d, x), ROOT))
    for p in site_files():
        t = open(p, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'"type": "(Obituary|Newspaper)"', t):
            box = enclosing(t, m.start(), m.end())
            if not box or not isinstance(box[2], dict):
                continue
            o = box[2]
            y = str(o.get('year') or o.get('y') or '')
            fl = o.get('f') or (o.get('url') if str(o.get('url', '')).startswith('img-') else '')
            fk = re.search(r'img-([a-z0-9]{10})\.jpg', str(fl))
            if y.isdigit() and int(y) >= 1964 and fl and not o.get('held') and not (fk and fk.group(1) in fam):
                bad.append('%s: %s (%s)' % (os.path.relpath(p, ROOT), fl, y))
    return sorted(set(bad))


def main():
    cfg = json.load(open(CFG, encoding='utf-8'))['files']
    stems = {f.rsplit('.', 1)[0]: f for f in cfg}
    on_disk = [os.path.relpath(os.path.join(d, x), ROOT) for d, ds, fs in os.walk(ROOT) if '.git' not in d for x in fs
               if x.rsplit('.', 1)[0] in stems]
    refs = {}
    for p in site_files():
        t = open(p, encoding='utf-8', errors='replace').read()
        for st in stems:
            if st in t:
                refs.setdefault(os.path.relpath(p, ROOT), []).append(st)
    if CHECK:
        late = late_scans()
        for x in on_disk:
            print('still on the site: ' + x)
        for p, st in sorted(refs.items()):
            print('still named in %s: %s' % (p, ', '.join(st)))
        for x in late:
            print('scan from 1964 on still shown: ' + x)
        bad = bool(on_disk or refs or late)
        print('held_scans: ' + ('FAIL' if bad else 'ok'))
        return 1 if bad else 0
    for x in on_disk:
        subprocess.run(['git', 'rm', '-q', '--cached', '--ignore-unmatch', x], cwd=ROOT, check=True)
        os.remove(os.path.join(ROOT, x))
    changed = 0
    for p in site_files():
        t0 = open(p, encoding='utf-8').read()
        t = t0
        for f, info in cfg.items():
            if f.rsplit('.', 1)[0] in t:
                t, _ = rewrite(t, f, info)
        if t != t0:
            with open(p, 'w', encoding='utf-8') as fh:
                fh.write(t)
            changed += 1
    print('held_scans: %d files removed, %d pages and data files changed' % (len(on_disk), changed))
    return 0


if __name__ == '__main__':
    sys.exit(main())
