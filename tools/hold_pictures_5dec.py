#!/usr/bin/env python3
"""Take 30 held pictures off Halley's tree (go 1, Halley, 5 Dec 2026, 9:46 pm).

The Master Sheet's "Can share publicly?" says not to share these at all: they name living
relatives, need a Find a Grave photographer's permission, are copyrighted obituaries, or may show
living grandchildren (REVEAL-1 readiness, claude/reveal-1-readiness-cso-5dec.md).

For every data block in the served pages (const X = ..., window.X = ...) that this script can
re-serialize in its exact JSON style, it removes:
  - list items that are one of the file names, or objects whose"f", "u" or "url" is one of them;
  - dict entries whose value is such an object (a Wheel source, "s123"), then every mention of that
    entry's key in string lists (a person's source list).
Then it deletes the picture files (and their web/ copies). Old commits keep them (release §26).
It stops, writing nothing, if a file name is still mentioned anywhere served afterwards.

Run from the repo root:  python3 tools/hold_pictures_5dec.py --list PATH [--check]
"""
import json, os, re, sys

# The file names come from a list kept outside the repo (one per line), so this public file
# doesn't advertise which records were held: python3 tools/hold_pictures_5dec.py --list PATH [--check]
_arg = sys.argv[sys.argv.index('--list') + 1] if '--list' in sys.argv else None
HOLD = [l.strip() for l in open(_arg, encoding='utf-8') if l.strip()] if _arg else []
HS = set(HOLD)
PAGES = ['wheel.html', 'storymap.html', 'storymap-trial-cardbelow.html', 'storymap-trial-mapfirst.html',
         'places-trial.html', 'discoveries.html', 'discoveries-data.js', 'pictures-web.js', 'calendar.html',
         'calendar-data.js', 'index.html']
SKIP_FILES = {'tools/whats_new_snapshot.json'}   # a build snapshot of names, not served as a page
dec = json.JSONDecoder()


def styler(obj, orig):
    for ea in (False, True):
        for sep in ((', ', ': '), (',', ':')):
            if json.dumps(obj, ensure_ascii=ea, separators=sep) == orig:
                return lambda o, ea=ea, sep=sep: json.dumps(o, ensure_ascii=ea, separators=sep)
    return None


def blocks(h):
    """Yield (start, end, obj, dump) for every data block whose JSON style can be reproduced."""
    for m in re.finditer(r'(?:const|let|var)\s+[A-Za-z_][A-Za-z0-9_]*\s*=\s*|window\.[A-Za-z_][A-Za-z0-9_]*\s*=\s*', h):
        i = m.end()
        if i >= len(h) or h[i] not in '[{':
            continue
        try:
            obj, n = dec.raw_decode(h[i:])
        except ValueError:
            continue
        d = styler(obj, h[i:i + n])
        if d:
            yield i, i + n, obj, d


def held(v):
    if isinstance(v, str):
        return v in HS
    if isinstance(v, dict):
        return any(isinstance(v.get(k), str) and v.get(k) in HS for k in ('f', 'u', 'url'))
    return False


def strip(o, keys):
    if isinstance(o, list):
        return [strip(x, keys) for x in o if not held(x)]
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if isinstance(v, dict) and held(v):
                keys.add(k); continue
            out[k] = strip(v, keys)
        return out
    return o


def drop_keys(o, keys):
    if isinstance(o, list):
        return [drop_keys(x, keys) for x in o if not (isinstance(x, str) and x in keys)]
    if isinstance(o, dict):
        return {k: drop_keys(v, keys) for k, v in o.items()}
    return o


def main():
    check = '--check' in sys.argv
    new, keys = {}, set()
    for p in PAGES:
        if not os.path.exists(p):
            continue
        h = open(p, encoding='utf-8').read()
        parts = []
        for st, en, obj, d in blocks(h):
            k0 = set()
            o2 = strip(obj, k0)
            keys |= {k for k in k0 if re.fullmatch(r's\d+', k)}
            if o2 != obj:
                parts.append((st, en, o2, d))
        new[p] = (h, parts)
    # second pass: remove the dropped source keys from string lists
    report = {}
    for p, (h, parts) in new.items():
        out, last, edits = [], 0, 0
        allparts = []
        done = {st for st, *_ in parts}
        for st, en, obj, d in blocks(h):
            o = next((o2 for s2, e2, o2, _ in parts if s2 == st), obj)
            o = drop_keys(o, keys) if keys else o
            if o != obj:
                allparts.append((st, en, d(o)))
        for st, en, txt in sorted(allparts):
            out.append(h[last:st]); out.append(txt); last = en
        out.append(h[last:])
        txt = ''.join(out)
        report[p] = (len(allparts), txt)
    # anything still mentioning a held name?
    left = []
    for root, dirs, files in os.walk('.'):
        if '.git' in root:
            continue
        for fn in files:
            path = os.path.join(root, fn)[2:]
            if path in SKIP_FILES or fn in HS or path.startswith('web/') and fn in HS:
                continue
            if not fn.endswith(('.html', '.js', '.json', '.csv', '.txt', '.xml')):
                continue
            body = report[path][1] if path in report else open(path, encoding='utf-8', errors='ignore').read()
            for n in HOLD:
                if n in body:
                    left.append((path, n))
    files = [f for f in HOLD if os.path.exists(f)] + [os.path.join('web', f) for f in HOLD if os.path.exists(os.path.join('web', f))]
    print('source keys dropped:', sorted(keys, key=lambda k: int(k[1:])))
    for p, (n, _) in report.items():
        if n:
            print(f'{p}: {n} data block(s) changed')
    print('picture files to delete:', len(files))
    if left:
        for p, n in left:
            print('STILL MENTIONED:', p, n)
        sys.exit('stopping: some held names are still mentioned; nothing written')
    if check:
        return
    for p, (n, txt) in report.items():
        if n:
            open(p, 'w', encoding='utf-8').write(txt)
    for f in files:
        os.remove(f)
    print('written')


if __name__ == '__main__':
    main()
