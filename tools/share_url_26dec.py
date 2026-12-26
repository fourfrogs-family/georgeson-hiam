"""Discoveries keeps ?share= in its own address (QA F-su-a, 26 Dec 2026; identical in every family archive).

url() in discoveries.html builds the address from view, branch, chart and draft only, so every pushState/replaceState
on the papers path dropped ?share= (Surprise me landing on a newspaper lost the chosen family in the address bar).
The share scope also lives in this tab's sessionStorage (branch-share.js), but the address must carry it too, so a
copied or reloaded link stays in the same family. This keeps whatever ?share= the page was opened with.
    python3 -I tools/share_url_26dec.py [--check]
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'discoveries.html')
OLD = "return 'discoveries.html' + (q.length ? '?' + q.join('&') : ''); }"
NEW = ("/* SHARE-URL-26DEC */ var sh0 = new URLSearchParams(location.search).get('share'); "
       "if (sh0 && !q.some(function (x) { return /^share=/.test(x); })) q.push('share=' + encodeURIComponent(sh0)); " + OLD)
s = open(F, encoding='utf-8').read()
lines = s.split('\n')
hit = [i for i, l in enumerate(lines) if 'function url() { var q = [];' in l]
if len(hit) != 1:
    sys.exit('share_url: url() not found once (%d)' % len(hit))
l = lines[hit[0]]
if 'SHARE-URL-26DEC' not in l:
    if l.count(OLD) != 1:
        sys.exit('share_url: return of url() not found')
    lines[hit[0]] = l.replace(OLD, NEW)
new = '\n'.join(lines)
if '--check' in sys.argv:
    print('share_url: ' + ('up to date' if new == s else 'out of date')); sys.exit(new != s)
if new != s:
    open(F, 'w', encoding='utf-8').write(new)
print('share_url: ' + ('written' if new != s else 'no change'))
