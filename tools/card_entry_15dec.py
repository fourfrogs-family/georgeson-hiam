#!/usr/bin/env python3
"""Christmas card entry (C1 brief "Christmas postcards and first visits", 15 Dec 2026). Same file in every archive.

1. Pins every page to engine explore v1.1.5 (explore.js keeps a card's starting choice for that visit only).
   After a card address (/hiam, /georgeson, /clint or a homepage family word) opened this archive in this tab, the
   "You're exploring" row on every page adds ONE control: "Show all four branches", then "Back to ...". Nobody else
   sees anything new. Locator only (RC03): it changes the view, never access.
2. The StoryMap's own copy of the family-lines row reads/writes the same visit copy (ff-visit:<key>) while one is set.

Usage: python3 -I tools/card_entry_15dec.py [--check]   (run from the archive root; idempotent)
"""
import pathlib, re, sys

CHECK = '--check' in sys.argv
ROOT = pathlib.Path('.')
VER = 'v1.1.5'
bad = []
changed = []

def put(p, t):
    if p.read_text(encoding='utf-8') != t:
        changed.append(str(p))
        if not CHECK:
            p.write_text(t, encoding='utf-8')

# 1. explore engine pin (v1.1.4 -> v1.1.5)
for p in sorted(ROOT.glob('*.html')):
    t = p.read_text(encoding='utf-8')
    put(p, t.replace('/assets/engine/explore/v1.1.4/', '/assets/engine/explore/%s/' % VER))

# 2. StoryMap family-lines copy: the visit copy first
s = ROOT / 'storymap.html'
t = s.read_text(encoding='utf-8')
OLD_W = "try { localStorage.setItem(KEY, JSON.stringify({ branches: fams(), lines: picks() })); } catch (e) {}"
NEW_W = "try { const v = JSON.stringify({ branches: fams(), lines: picks() }); if (visit()) sessionStorage.setItem('ff-visit:' + KEY, v); else localStorage.setItem(KEY, v); } catch (e) {}"
OLD_R = "function saved() { try { return JSON.parse(localStorage.getItem(KEY) || localStorage.getItem(OLDKEY) || 'null'); } catch (e) { return null; } }"
NEW_R = ("function visit() { try { return sessionStorage.getItem('ff-visit:' + KEY); } catch (e) { return null; } }   // a card's starting view, this visit only (C1, 15 Dec 2026)\n"
         "  function saved() { try { return JSON.parse(visit() || localStorage.getItem(KEY) || localStorage.getItem(OLDKEY) || 'null'); } catch (e) { return null; } }")
if NEW_R not in t:
    if OLD_R not in t or OLD_W not in t:
        bad.append('storymap.html: family-lines storage lines not found')
    else:
        put(s, t.replace(OLD_W, NEW_W, 1).replace(OLD_R, NEW_R, 1))

for b in bad:
    print('FAIL', b)
print(('would change' if CHECK else 'changed'), len(changed), 'files')
if CHECK and changed:
    print('NOT UP TO DATE:', ', '.join(changed[:6]))
sys.exit(1 if bad or (CHECK and changed) else 0)
