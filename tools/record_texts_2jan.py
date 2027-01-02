#!/usr/bin/env python3
"""The whole record in "Read the text" (Halley, 2 Jan 2027: "the entire thing should be transcribed, not just the relevant
part"). tools/record_texts.json holds the full typed text of each record that used to show only its family lines, by
picture file: "p" paragraphs, and for a record (not a newspaper) "k" heading and "n" note. This puts that text in every
place the site keeps it: each page or data file with a "tx" beside that picture, and the Newspapers texts
(tools/papers_text.json, papers-text.js). Same tool in all three archives.

A picture in the private store has no typed text in this repository, so it never goes in record_texts.json.
Run: python3 -I tools/record_texts_2jan.py [--check], then highlight_boxes_25dec.py and version_tags.py last.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
T = json.load(open(os.path.join(ROOT, 'tools', 'record_texts.json'), encoding='utf-8'))
DEC = json.JSONDecoder()
changed = []


def dump(new, old, was):   # in the same JSON spelling the file already uses
    for sep in ((',', ':'), (', ', ': ')):
        for asc in (False, True):
            if json.dumps(old, separators=sep, ensure_ascii=asc) == was:
                return json.dumps(new, separators=sep, ensure_ascii=asc)
    return json.dumps(new, separators=(',', ':'), ensure_ascii=False)


def swap_tx(t):
    out, at = [], 0
    for m in re.finditer(r'"tx"\s*:\s*(?=[{"])', t):
        if m.start() < at:
            continue
        names = re.findall(r'"(?:f|u|img)"\s*:\s*"(?:[^"]*/)?([^"/]+\.(?:jpg|png))"', t[max(0, m.start() - 1500):m.start()])
        e = T.get(names[-1]) if names else None
        if not e:
            continue
        old, end = DEC.raw_decode(t, m.end())
        if isinstance(old, str):
            new = '\n\n'.join(e['p'])
        else:
            new = {'k': e.get('k', old.get('k')), 'p': e['p'], 'n': e.get('n', old.get('n'))}
        if new != old:
            out += [t[at:m.end()], dump(new, old, t[m.end():end])]
            at = end
    return ''.join(out) + t[at:]


def swap_texts(t):   # "file.jpg": ["paragraph", ...] in the Newspapers texts
    for f, e in T.items():
        for m in re.finditer(r'(?m)^(\s*)"' + re.escape(f) + r'"\s*:\s*(?=\[)|"' + re.escape(f) + r'"\s*:\s*(?=\[)', t):
            old, end = DEC.raw_decode(t, m.end())
            if old and isinstance(old[0], str) and old != e['p']:
                was = t[m.end():end]
                if '\n' in was:
                    pad = m.group(1) or ''
                    new = json.dumps(e['p'], ensure_ascii=False, indent=1).replace('\n', '\n' + pad.lstrip('\n'))
                else:
                    new = dump(e['p'], old, was)
                t = t[:m.end()] + new + t[end:]
                break
    return t


files = sorted(f for f in os.listdir(ROOT) if f.endswith('.html') or f.endswith('-data.js')) + ['papers-text.js', 'tools/papers_text.json']
for f in files:
    p = os.path.join(ROOT, f)
    if not T or not os.path.isfile(p):
        continue
    t = open(p, encoding='utf-8').read()
    n = swap_texts(t) if 'papers_text' in f or f == 'papers-text.js' else swap_tx(t)
    if n != t:
        changed.append(f)
        if not CHECK:
            open(p, 'w', encoding='utf-8').write(n)
print('%d whole records; %s' % (len(T), ('would change: ' if CHECK else 'changed: ') + ', '.join(changed) if changed else 'already up to date'))
if CHECK and changed:
    sys.exit(1)
