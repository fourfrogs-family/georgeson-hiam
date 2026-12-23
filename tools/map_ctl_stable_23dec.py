#!/usr/bin/env python3
"""MAP-CTL-STABLE-23DEC (Founder QC 23 Dec item 17): on the journey maps (Across the ocean and the other
journey pages), the round map buttons keep their places. Buttons that only appear sometimes (Replay, and
Zoom in / Zoom out) go after the ones that are always there, so Surprise me, Home and the style button
never jump down when Replay shows up. Adds one small style block to every page with the map button rail.
Idempotent; --check exits 1 if it would change anything. Usage: python3 tools/map_ctl_stable_23dec.py [--check]"""
import sys, re, glob

CSS = ('<style id="map-ctl-stable-23dec">/* MAP-CTL-STABLE-23DEC (Founder QC item 17): buttons that come and go sit last */'
       '.j-ctl > #replay { order: 8; } .j-ctl > #zoomin { order: 9; } .j-ctl > #zoomout { order: 10; }'
       '@media (max-width: 640px) { .j-ctl > #replay[hidden] { display: inline-flex !important; visibility: hidden; } }</style>')

def apply(s):
    if 'class="j-ctl"' not in s: return s
    if 'id="map-ctl-stable-23dec"' in s: return re.sub(r'<style id="map-ctl-stable-23dec">.*?</style>', lambda m: CSS, s, flags=re.S)
    return s.replace('</head>', CSS + '\n</head>', 1)

def main():
    check = '--check' in sys.argv; changed = []
    for f in sorted(glob.glob('*.html')):
        s = open(f, encoding='utf-8').read(); t = apply(s)
        if t != s:
            changed.append(f)
            if not check: open(f, 'w', encoding='utf-8').write(t)
    if check: sys.exit(1 if changed else 0)
    print('updated', len(changed), ' '.join(changed))

if __name__ == '__main__': main()
