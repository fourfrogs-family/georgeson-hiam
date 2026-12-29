#!/usr/bin/env python3
"""Wire "+ Add a child" and "+ Add a relative" into this archive's Wheel cards (engine v1.2.0).

Usage, from the repo root:  python3 -I tools/add_relative_install.py [--check]

Same file in georgeson-hiam, harris-ledford-archive and mustermann-vandersample (change all three
together). Per-archive settings are in tools/add_relative_site.json:
  {"endpoint": "<Apps Script /exec URL, or empty for a practice form>", "keeper": "<name or empty>",
   "email": "<fallback address>"}
It (1) puts FFAddRel.buttons(p, ahn) after the card's "+ Add a date" link and (2) loads
/assets/engine/<version>/add-relative.js with those settings. Idempotent: re-run after rebuilding
wheel.html. Pin the rest of the engine with the brand repo's tools/engine/pin_engine.py.
Halley 13 Dec 2026: add a child, mother, grandma, grandchild from a person's card, also when one of a
grandchild's parents is not known. Nothing publishes by itself: it is a suggestion to the keeper.
"""
import html, json, pathlib, re, sys

VERSION = 'v1.5.1'
root = pathlib.Path(__file__).resolve().parent.parent
check = '--check' in sys.argv
cfg = json.loads((root / 'tools' / 'add_relative_site.json').read_text(encoding='utf-8'))
page = root / 'wheel.html'
t = page.read_text(encoding='utf-8')
orig = t

HOOK = "${window.FFAddRel ? FFAddRel.buttons(p, ahn) : ''}"
if 'FFAddRel.buttons' not in t:
    m = re.search(r'(<a class="share-open-btn" href="add-date\.html\?person=[^\n]*?\+ Add an event</a>)', t)
    if not m:
        sys.exit('wheel.html: no "+ Add an event" link found in the card template')
    t = t[:m.end()] + '\n            ' + HOOK + t[m.end():]

attrs = ''.join(f' data-{k}="{html.escape(str(cfg.get(k) or ""), quote=True)}"' for k in ('endpoint', 'keeper', 'email') if cfg.get(k))
tag = f'<script src="/assets/engine/{VERSION}/add-relative.js" defer{attrs}></script>'
t = re.sub(r'<script src="/assets/engine/v[0-9.]+/add-relative\.js"[^>]*></script>\n?', '', t)
i = t.rfind('</body>')
if i < 0:
    sys.exit('wheel.html: no </body>')
t = t[:i] + tag + '\n' + t[i:]

if t == orig:
    print('wheel.html: already wired')
elif check:
    print('wheel.html: would change')
else:
    page.write_text(t, encoding='utf-8')
    print('wheel.html: wired', VERSION)
