"""Branch pills at the same height on every page in a narrow computer window (900 to 1199 px).
usage: python3 pills_1024.py page.html ...
At those widths the Calendar and Discoveries put the pills on the row under the section switch (y 59),
but the Wheel and StoryMap squeezed them into the top row and wrapped the last pill underneath, and the
home page's row sat 7 px lower. Clicking a branch on the home page made the bar hop (owner, 3 Dec 2026).
- Wheel and StoryMap: the pills take the second row, at the same spot as on the Calendar.
- Home: the pill row under the bar moves up to the same height.
Safe to run twice (the block is replaced). Check with tools/phone_test/header_positions.py MID=1."""
import sys, re
APP = """<style id="pills-1024-css">
  /* 900-1199 px: pills on the second row, level with the Calendar's (owner, 3 Dec 2026) */
  @media (min-width:900px) and (max-width:1199px) {
    body > header.shrink-0 { height:98px !important; box-sizing:border-box !important; }
    /* StoryMap */
    header.shrink-0:has(> .site-nav-spacer) { padding-right:24px !important; }
    body > header.shrink-0 > [role=tablist] { flex:0 0 auto !important; margin:50px 0 0 0 !important; flex-wrap:nowrap !important; }
    /* Wheel */
    body > header.shrink-0 #branch-pills { margin-top:50px !important; flex-wrap:nowrap !important; max-width:none !important; width:auto !important; flex:0 0 auto !important; }
    body > header.shrink-0 > div > div:has(> nav.site-nav) { display:contents !important; }
  }
</style>"""
HOME = """<style id="pills-1024-css">
  /* 900-1199 px: the pill row under the bar sits level with the other pages' (owner, 3 Dec 2026) */
  @media (min-width:900px) and (max-width:1199px) { .fam.fam-phone { padding-top:3px !important; } }
</style>"""
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<style id="pills-1024-css">.*?</style>\n?', '', s, flags=re.S)
    if 'class="sitebar"' in s and 'fam-phone' in s: block = HOME
    elif re.search(r'<header class="[^"]*shrink-0', s) and ('role="tablist"' in s or 'id="branch-pills"' in s): block = APP
    else: sys.exit('pills_1024.py: not a page it knows: ' + p)
    if s.count('</head>') != 1: sys.exit('pills_1024.py: no single </head> in ' + p)
    s = s.replace('</head>', block + '\n</head>', 1)
    open(p, 'w', encoding='utf-8').write(s); print('ok', p)
