#!/usr/bin/env python3
"""Story voice pass (Halley, 13 Dec 2026: "Yes, all stories"). Each Bookshelf story is rewritten in the
family's storytelling voice with the same facts: tools/stories/voice_13dec.json maps title -> {old, new}.
The tool replaces each story's whole text wherever it appears (discoveries-data.js, storymap.html,
wheel.html, in plain or JSON-escaped form). A story already showing its new text is left alone, so the
tool is safe to re-run. The sheet (Family Lore, column F) gets the same text first.
  python3 tools/stories/voice_13dec.py [--check]
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICE = json.load(open(os.path.join(ROOT, 'tools', 'stories', 'voice_13dec.json'), encoding='utf-8'))
FILES = ['discoveries-data.js', 'storymap.html', 'wheel.html']


def esc(t):
    return json.dumps(t, ensure_ascii=False)[1:-1]


def main():
    check = '--check' in sys.argv
    stale = []
    data = open(os.path.join(ROOT, 'discoveries-data.js'), encoding='utf-8').read()
    lost = [t for t, v in VOICE.items() if esc(v['old']) not in data and esc(v['new']) not in data]
    if lost:
        sys.exit('story text not found (changed since the voice pass was written): ' + ' | '.join(lost))
    for f in FILES:
        p = os.path.join(ROOT, f); s = open(p, encoding='utf-8').read(); n = s
        for v in VOICE.values():
            if v['old'] == v['new']:
                continue
            for x, y in ((esc(v['old']), esc(v['new'])), (v['old'], v['new'])):
                if y not in n:   # already applied (a new text may contain its old one)
                    n = n.replace(x, y)
        if n != s:
            stale.append(f)
            if not check:
                open(p, 'w', encoding='utf-8').write(n)
    print(('out of date: ' if check else 'updated: ') + ', '.join(stale) if stale else 'up to date')
    sys.exit(1 if check and stale else 0)


if __name__ == '__main__':
    main()
