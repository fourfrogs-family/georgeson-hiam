"""One header row down to 1152 px (Halley, 4 Dec 2026: "the broken header with the pills dropping").

Since the Bigger text button joined the header, the branch pills dropped to a second row on every
computer window narrower than 1280 px. Now, from 1152 px up, "All branches" reads "All" (as on a phone)
and the pills are a little narrower, so Home, Bigger text, the pills and the page switch fit one row.
The two-row narrow layout only runs from 900 to 1151 px.

What it does, on every page with the shared header:
  - the narrow-header rules that ran to 1199 px now run to 1151 px (and their "1200 px and up" partners
    start at 1152 px);
  - the 1200-1279 px two-row block in brand.css is switched off;
  - a small block hides "branches" in the All pill and trims pill padding from 1152 to 1279 px.
Run from the repo root: python3 -I tools/header_one_row.py
Safe to run twice.
"""
import glob
import re

CSS = '''<style id="hdr-one-row">
  /* one header row from 1152 px (Halley, 4 Dec 2026): "All" for "All branches", slimmer pills */
  @media (min-width: 1152px) and (max-width: 1279px) {
    :is(.sitebar > .fam, #pills, #branch-pills, [aria-label="Grandparent Branches"]) .pl-long { display: none !important; }
    html :is(.sitebar > .fam a, #pills .pill, #branch-pills > button, .branch-tab, #all-branches-tab) { padding-left: 10px !important; padding-right: 10px !important; }
  }
</style>
'''

n = 0
for p in sorted(glob.glob('*.html')):
    s = open(p, encoding='utf-8').read()
    if 'nav class="site-nav' not in s and 'class="site-nav' not in s:
        continue
    t = re.sub(r'max-width:(\s*)1199px', r'max-width:\g<1>1151px', s)
    t = re.sub(r'min-width:(\s*)1200px', r'min-width:\g<1>1152px', t)
    t = re.sub(r'<style id="hdr-one-row">.*?</style>\n', '', t, flags=re.S)
    assert t.count('</head>') == 1, p
    t = t.replace('</head>', CSS + '</head>')
    if t != s:
        open(p, 'w', encoding='utf-8').write(t); n += 1; print(p, 'one header row from 1152 px')

b = open('brand.css', encoding='utf-8').read()
old = '@media (min-width: 1200px) and (max-width: 1279px) {'
new = '@media (max-width: 0px) { /* switched off 4 Dec 2026: one header row from 1152 px (tools/header_one_row.py) */'
if old in b:
    open('brand.css', 'w', encoding='utf-8').write(b.replace(old, new, 1)); print('brand.css: 1200-1279 two-row block switched off')
else:
    assert new in b; print('brand.css: already switched off')
print(n, 'pages changed')
