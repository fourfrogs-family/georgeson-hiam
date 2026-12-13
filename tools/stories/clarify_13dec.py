#!/usr/bin/env python3
"""Explain names, titles and old terms inside the stories themselves (Halley, 13 Dec 2026: "Squire
Capps: is that a person or a place?"). Each fix in tools/stories/clarify_13dec.json is [old, new], a
phrase inside one Bookshelf story. The tool finds the one story whose text holds the phrase, and
replaces that story's whole text wherever it appears (discoveries-data.js, storymap.html, wheel.html,
in plain or JSON-escaped form), so picture captions and other fields that share a phrase are untouched.
The sheet (Family Lore, column F) gets the same change first; --sheet-out writes the new texts by title.
  python3 tools/stories/clarify_13dec.py [--check] [--sheet-out FILE]
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIXES = json.load(open(os.path.join(ROOT, 'tools', 'stories', 'clarify_13dec.json'), encoding='utf-8'))
FILES = ['discoveries-data.js', 'storymap.html', 'wheel.html']


def stories():
    s = open(os.path.join(ROOT, 'discoveries-data.js'), encoding='utf-8').read()
    return json.loads(re.search(r'window\.DISCOVERY_STORIES=(\[.*?\]);\n', s, re.S).group(1))


def plan():
    S = stories(); pairs = {}; missing = []
    for old, new in FIXES:
        done = [x for x in S if new in pairs.get(x['t'], (x['d'], x['d']))[1]]
        hit = [x for x in S if old in pairs.get(x['t'], (x['d'], x['d']))[1]]
        if done:
            continue
        if len(hit) == 1:
            x = hit[0]; a, b = pairs.get(x['t'], (x['d'], x['d']))
            pairs[x['t']] = (a, b.replace(old, new))
        elif not done:
            missing.append(old)
    if missing:
        sys.exit('phrase not found in exactly one story: ' + ' | '.join(missing))
    return pairs


def esc(t):
    return json.dumps(t, ensure_ascii=False)[1:-1]


def main():
    check = '--check' in sys.argv
    pairs = plan(); stale = []
    for f in FILES:
        p = os.path.join(ROOT, f); s = open(p, encoding='utf-8').read(); n = s
        for a, b in pairs.values():
            for x, y in ((esc(a), esc(b)), (a, b)):
                n = n.replace(x, y)
        if n != s:
            stale.append(f)
            if not check:
                open(p, 'w', encoding='utf-8').write(n)
    if '--sheet-out' in sys.argv:
        out = sys.argv[sys.argv.index('--sheet-out') + 1]
        json.dump({t: {'old': a, 'new': b} for t, (a, b) in pairs.items()}, open(out, 'w'), ensure_ascii=False, indent=1)
    print(('out of date: ' if check else 'updated: ') + ', '.join(stale) if stale else 'up to date')
    sys.exit(1 if check and stale else 0)


if __name__ == '__main__':
    main()
