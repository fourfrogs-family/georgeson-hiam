#!/usr/bin/env python3
"""Captions stand alone (Halley, 25 Dec 2026: "who is 'She'?"). Same tool in both archives; the wording is in caption_alone.json.
  - A photo or record caption names its person in full the first time, and never opens with "She", "He" or a lone first name.
    The titles above captions don't count: a caption is also read on cards, maps and lists.
  - Names, places and full dates in a photo's caption are links, as they already are in records and newspapers.
Run before linker_25dec.py. Idempotent.   [--check]"""
import glob, html, json, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
PAIRS = json.load(open('tools/caption_alone.json', encoding='utf-8'))
def forms(t):   # as the pages may hold it: JSON text, JSON with \\u escapes, or page text
    return [json.dumps(t, ensure_ascii=False)[1:-1], json.dumps(t)[1:-1], html.escape(t), html.escape(t, quote=False)]
SWAP = {}
for a, b in PAIRS:
    for x, y in zip(forms(a), forms(b)):
        for l, r in (('"', '"'), ('>', '<')): SWAP[l + x + r] = l + y + r
VIEWER = {
 'discoveries.html': ("    cap.classList.toggle('pc', on);\n    if (!on) return;\n",
  "    cap.classList.toggle('pc', on);\n    if (!on) { if (d && d.c) cap.innerHTML = pcText(d.c, (d.pp || []).map(function (q) { return q[1]; }).filter(Boolean), d.y || (d.x && d.x.y)); return; }   // a photo's caption links its people, places and dates like every other caption\n"),
 'mysteries-page.js': ("$('#v-caption').textContent = d.c || '';",
  "if (window.FFLink && d.c) $('#v-caption').innerHTML = FFLink.html(d.c, (d.pp || []).map(function (q) { return q[1]; }).filter(Boolean)); else $('#v-caption').textContent = d.c || '';"),
}
changed = []
for f in sorted(glob.glob('*.html') + glob.glob('*.js')):
    s0 = s = open(f, encoding='utf-8').read()
    for a, b in SWAP.items():
        if a in s: s = s.replace(a, b)
    if f in VIEWER and VIEWER[f][1] not in s:
        assert s.count(VIEWER[f][0]) == 1, f; s = s.replace(*VIEWER[f])
    if s != s0:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(s)
print('up to date' if not changed else '%s %d files' % ('would change' if CHECK else 'updated', len(changed)))
sys.exit(bool(changed) and CHECK)
