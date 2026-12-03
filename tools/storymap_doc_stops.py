#!/usr/bin/env python3
"""List which StoryMap stop every document sits on, and what changed between two builds.

Why: storymap.html files each photo and record on a stop by its own rule (a place word in the
document's `w` list, or else the stop of its family line nearest in years). That rule misfiles
a document whenever a person's record belongs to a place the direct line had already left, when
two stops cover the same year, or when the event came before the family reached the map.
Reading a list beats spotting them by eye: on the first customer site two misfiled records were
noticed by eye and this list found nine, then eight photos.

This is the page's own seedDocs() rule, re-done in Python, so it needs no browser.
It reads ALL_ERAS and DOCS out of a built storymap.html. It changes nothing.

Usage:
  python3 storymap_doc_stops.py storymap.html              # every document and its stop
  python3 storymap_doc_stops.py OLD.html NEW.html          # only the documents that moved
  python3 storymap_doc_stops.py storymap.html --records    # only files whose name starts zrec-

Read the list against each document's own place (its caption and citation) and pin the wrong
ones to the right stop. A pin is the stop's whole place name, lower-cased, in the document's `w`
list; stop place names must be unique within a branch for that to be exact.

Limits: it does not copy the page's coordinate rule (documents that carry `la` and `lo`). If a
site's DOCS use coordinates, check the list against the page in a browser as well.
"""
import json
import subprocess
import re
import sys


def js_array(s, name):
    """The text of `const NAME = [ ... ]`, found by bracket matching (strings and comments skipped)."""
    i = s.index('const %s = [' % name) + len('const %s = ' % name)
    depth, j, q = 0, i, None
    while j < len(s):
        c = s[j]
        if q:
            if c == '\\': j += 1
            elif c == q: q = None
        elif c in '\'"`': q = c
        elif s.startswith('//', j): j = s.index('\n', j)
        elif c == '[': depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0: return s[i:j + 1]
        j += 1
    raise ValueError('no end to ' + name)


def to_json(js):
    try:
        return json.loads(js)
    except ValueError:      # a JavaScript literal (unquoted keys, comments): let node read it
        out = subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify(eval(require("fs").readFileSync(0,"utf8"))))'],
                             input='(' + js + ')', capture_output=True, text=True, check=True).stdout
        return json.loads(out)


def load(path):
    s = open(path, encoding='utf-8').read()
    return to_json(js_array(s, 'ALL_ERAS')), to_json(js_array(s, 'DOCS'))


def line_match(lines, key):
    low = str(lines).lower()
    if key.endswith('Group'):            # a group key such as BurnsGroup: any of its names
        return key[:-5].lower() in low
    return key.lower() in low


def place(path):
    eras, docs = load(path)
    out = {}
    for d in docs:
        best, score, how = -1, 1e9, 'place'
        for g, e in enumerate(eras):
            if e['branch'] not in d['b']:
                continue
            y = d.get('y') or 0
            gap = (e['s'] - y if y < e['s'] else (y - e['e'] if y > e['e'] else 0)) if y else 0
            if not any(tok in str(e.get('loc', '')).lower() for tok in d.get('w', [])):
                continue
            sc = 100 + min(gap, 200) * 0.4
            if sc < score:
                score, best = sc, g
        if best < 0 and d.get('z') and d.get('y'):
            how = 'line and year'
            for g, e in enumerate(eras):
                if e['branch'] not in d['b']:
                    continue
                if not any(k.startswith(e['branch'] + '|') and line_match(e['lines'], k.split('|')[1]) for k in d.get('lk', [])):
                    continue
                y = d['y']
                gap = e['s'] - y if y < e['s'] else (y - e['e'] if y > e['e'] else 0)
                if gap < score:
                    score, best = gap, g
        stop = (eras[best]['loc'] + ' ' + str(eras[best].get('era', ''))) if best >= 0 else 'NO STOP'
        out[d['f']] = (d.get('y'), d.get('t', ''), stop, how)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    only_records = '--records' in sys.argv
    if not args:
        sys.exit(__doc__)
    a = place(args[0])
    if len(args) == 1:
        for f, (y, t, stop, how) in a.items():
            if only_records and not f.startswith('zrec-'):
                continue
            print(f'{y} | {t} | {stop} | by {how}')
        print(len(a), 'documents;', sum(1 for v in a.values() if v[2] == 'NO STOP'), 'on no stop')
        return
    b = place(args[1])
    moved = [(a[f][1], a[f][2], b[f][2]) for f in a if f in b and a[f][2] != b[f][2]]
    for t, old, new in moved:
        print(f'{t} | {old} -> {new}')
    print(len(moved), 'moved;', len(set(a) - set(b)), 'only in the first;', len(set(b) - set(a)), 'only in the second')


if __name__ == '__main__':
    main()
