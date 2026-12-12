#!/usr/bin/env python3
"""Three small leftovers after the Family lines row (06 I-55c, I-59a, I-54a), the same in every archive. 12 Dec 2026.
- StoryMap, phone + Bigger text: the map-style switch (Canvas / Terrain / Satellite) fits its row instead of running a few px off the edge.
- Across the ocean: with lines picked and no crossing on them, the count says "No crossings on the lines picked" (not "Showing 0 crossings").
- Timeline: the gold "history" year badges use a darker gold (#94621F, white text 5.2:1) and every year badge picks its text colour
  by contrast (readableOn), as in the Mustermann archive. Inline styles only: the Tailwind file is prebuilt.
Idempotent. Usage: leftovers.py <repo>
"""
import os, re, sys

MAPS_CSS = ('<style id="mf-maps-fit-css">/* phone + Bigger text: the map-style switch fits its row (06 I-55c) */'
            '@media (max-width:1023px){#mf-tools .mf-maps{max-width:100%;min-width:0;box-sizing:border-box}'
            '#mf-tools .mf-maps .basemap-btn{flex:1 1 0;min-width:0;padding-left:6px;padding-right:6px;text-align:center;white-space:nowrap}}</style>\n')

BADGE = ("${it.isDoc ? 'bg-ink text-white' : ''}\" style=\"${it.isDoc ? '' : `color:${readableOn(it.isHist ? '#94621F' : it.col)};background:${it.isHist ? '#94621F' : it.col}`}\">${it.year}</span>")

def storymap(p):
    s = open(p, encoding='utf-8').read()
    if 'id="mf-maps-fit-css"' not in s:
        i = s.index('</head>'); s = s[:i] + MAPS_CSS + s[i:]
    # year badges: Mustermann form and Harris/Georgeson form -> one form
    pat = re.compile(r"\$\{it\.isHist \? 'bg-\[#B47B2B\](?: text-white)?' : it\.isDoc \? 'bg-ink text-white' : '(?:text-white)?'\}\" style=\"[^\"]*\">\$\{it\.year\}</span>")
    s, n = pat.subn(lambda m: BADGE, s)
    assert n == 2 or (n == 0 and s.count(BADGE) == 2), 'badges: %d' % n
    open(p, 'w', encoding='utf-8').write(s)

def across(p):
    s = open(p, encoding='utf-8').read()
    old = "  function apply(jm) { lines(); jm.filter(sel.length ? sel.slice() : Object.keys(G)); }\n"
    new = ("  function apply(jm) { lines(); jm.filter(sel.length ? sel.slice() : Object.keys(G));\n"
           "    var st = document.getElementById('fstatus'); if (st && window.FFLines && FFLines.active().length && /^Showing 0 /.test(st.textContent)) st.textContent = 'No crossings on the lines picked'; }   // 06 I-59a\n")
    if new not in s:
        assert s.count(old) == 1, 'across apply'
        s = s.replace(old, new)
    open(p, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    r = sys.argv[1]
    storymap(os.path.join(r, 'storymap.html'))
    if os.path.exists(os.path.join(r, 'across.html')): across(os.path.join(r, 'across.html'))
    print('ok', r)
