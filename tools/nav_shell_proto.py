#!/usr/bin/env python3
"""Nav shell PROTOTYPE installer (Council navigation review, 14 Dec 2026). Review copy only.
Wires proto/nav-shell/ (explore.js = one selection state; nav-shell.js = shells A/B/C) into the pages the
prototype covers. On these pages explore.js replaces the engine's family-lines.js (it keeps the FFLines API).
Idempotent: owns one marked block per page.  --check exits 1 if a page is not wired.  --remove takes it out."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
PAGES = ['index.html', 'wheel.html', 'storymap.html', 'discoveries.html', 'mysteries.html', 'calendar.html']
TITLE = {'georgeson-hiam': 'Family Ancestry Archive', 'harris-ledford-archive': 'Harris & Ledford Family Archive', 'mustermann-vandersample': 'Mustermann-Vandersample Family Archive'}
site = __import__('json').loads((root / 'site.json').read_text())['site']
A, B = '<!-- NAV-SHELL-PROTO-14DEC -->', '<!-- /NAV-SHELL-PROTO-14DEC -->'
FL = re.compile(r'<script src="/assets/engine/v[0-9.]+/family-lines\.js"></script>')
def block(has_data):
    return (A + ('' if has_data else '<script src="family-lines-data.js"></script>')
            + '<script>window.FF_SHELL_SITE={title:' + __import__('json').dumps(TITLE.get(site, 'Family Archive')) + '};</script>'
            + '<script src="proto/nav-shell/people-data.js"></script><script src="proto/nav-shell/explore.js"></script>'
            + '<script src="proto/nav-shell/nav-shell.js" defer></script>' + B)
bad = 0
for name in PAGES:
    f = root / name
    if not f.exists(): continue
    s = f.read_text(encoding='utf-8'); o = s
    s = re.sub(re.escape(A) + '.*?' + re.escape(B), '', s, flags=re.S)
    s = s.replace('<!-- NAV-SHELL-FL ', '').replace(' NAV-SHELL-FL -->', '')
    if '--remove' not in sys.argv:
        has_data = 'family-lines-data.js' in s
        # the old row's script stays in the page as a comment, so --remove puts it back exactly
        s = FL.sub(lambda m: '<!-- NAV-SHELL-FL ' + m.group(0) + ' NAV-SHELL-FL -->', s, count=1)
        anchor = s.find('<!-- NAV-SHELL-FL ')
        if anchor < 0:
            m = re.search(r'<script src="[^"]*branch-share\.js"[^>]*></script>', s)
            anchor = m.end() if m else s.find('</head>')
        else:
            anchor = s.find(' NAV-SHELL-FL -->', anchor) + len(' NAV-SHELL-FL -->')
        s = s[:anchor] + block(has_data and s.find('family-lines-data.js') < anchor) + s[anchor:]
    if '--check' in sys.argv:
        if s != o: print('not wired:', name); bad = 1
        continue
    if s != o: f.write_text(s, encoding='utf-8'); print('wired' if '--remove' not in sys.argv else 'removed', name)
sys.exit(bad)
