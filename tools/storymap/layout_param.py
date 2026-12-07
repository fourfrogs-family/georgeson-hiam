#!/usr/bin/env python3
"""?layout=waterfall opens the StoryMap Timeline in its Waterfall layout (founder, 6 Dec 2026, 4:29 pm:
Silly Gilly's "See an example family archive" button goes to the Timeline in waterfall view).

Usage, from the repo root:  python3 -I tools/storymap/layout_param.py storymap.html
Pair it with ?view=timeline. Any other value, or none, leaves the default (Compact). Safe to run twice.
"""
import sys

PAGE = sys.argv[1]
s = open(PAGE, encoding='utf-8').read()
ANCHOR = "if (urlParams.get('view') === 'timeline') switchView('timeline');"
ADD = (ANCHOR + "\n    /* layout-param: ?layout=waterfall (tools/storymap/layout_param.py) */"
       "\n    if (urlParams.get('layout') === 'waterfall') { const wfb = document.querySelector('.tl-layout-btn[data-layout=\"waterfall\"]'); if (wfb) wfb.click(); }")
if 'layout-param:' in s:
    print('already there:', PAGE); sys.exit(0)
assert s.count(ANCHOR) == 1, 'view switch line not found once'
assert s.find('// Timeline Block Controls') < s.find(ANCHOR), 'layout buttons are wired after the view switch'
s = s.replace(ANCHOR, ADD, 1)
open(PAGE, 'w', encoding='utf-8').write(s)
print('added ?layout=waterfall:', PAGE)
