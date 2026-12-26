#!/usr/bin/env python3
"""15 px text floor (Halley 26 Dec 2026, "Should the smallest text be 13 or 15 px?" -> "15"; Design Bible ch 03 §2).
No text on the site is set below 15 px. Raises every literal size under 15 px at its source: font-size in px or rem,
the size in a font shorthand, and fontSize strings in scripts, in served pages, stylesheets and scripts AND in the
builder sources under tools/ (so a rebuild keeps the floor). Same file in every archive.
    python3 tools/text_floor_26dec.py [--check]
Not touched: em and % sizes (relative to a parent that is 15 px or more), SVG font-size attributes (Wheel ring labels
fit their slice by dropping name parts), vendor files, this file. Run after the builders, before linker, version_tags
and secret_share pages."""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
FLOOR = 15.0
SKIP = re.compile(r'(^|/)(vendor|node_modules|images|_site|\.git)/|\.min\.(js|css)$|text_floor_26dec\.py$')
NUM = r'(\d*\.?\d+)'


def px(v, u): return float(v) * (16 if u == 'rem' else 1)


def lift(m):   # m[1] prefix, m[2] number, m[3] unit
    if px(m[2], m[3]) >= FLOOR - 1e-9 or float(m[2]) == 0: return m[0]   # 0 hides text on purpose
    if re.search(r'style\*=\s*["\']$', m.string[max(0, m.start() - 10):m.start()]): return m[0]   # a selector that matches old inline sizes
    return m[1] + ('15px' if m[3] == 'px' else '.9375rem')


PATS = [
    re.compile(r'(font-size\s*:\s*)' + NUM + r'(px|rem)\b'),                         # css, inline styles, strings
    re.compile(r'(\bfont\s*:\s*(?:(?:italic|normal|oblique|small-caps|bold|bolder|lighter|[1-9]00)\s+)*)' + NUM + r'(px|rem)(?=\s*[/ ])'),
    re.compile(r'(\bfontSize\s*[=:]\s*[\'"])' + NUM + r'(px|rem)'),                    # el.style.fontSize = '12px'
    re.compile(r'(\bfont(?:-size)?\s*:[^;{}"\'`]*?(?:clamp|max)\(\s*)' + NUM + r'(px|rem)\b'),     # clamp(12px, 1vw, 17px): the smallest step
    re.compile(r'(--(?:fs|font-size|text|size)-(?:xs|s|sm|small|tiny|label|meta|caption|micro|mini)\s*:\s*)' + NUM + r'(px|rem)\b'),  # size tokens
]


def files():
    out = set()
    for pat in ('*.html', '**/*.html', '*.css', '*.js', '**/*.css', '**/*.js', 'tools/*.py', 'tools/**/*.py', 'tools/**/*.json', 'tools/*.json'):
        out.update(glob.glob(pat, recursive=True))
    return sorted(f for f in out if os.path.isfile(f) and not SKIP.search(f))


changed, n = [], 0
# the map library's own stylesheet (vendor/leaflet, kept as shipped) sets 12 px for the map's controls and credits:
# brand.css, which every page loads after it, lifts them.
LEAFLET = ('\n/* text floor 26 Dec 2026: the map library\'s controls and credits at 15 px (vendor/leaflet/leaflet.css says 12) */\n'
           '.leaflet-container, .leaflet-container .leaflet-control-attribution, .leaflet-control-scale-line, .leaflet-popup-content-wrapper { font-size: 15px; }\n')
if os.path.exists('brand.css') and os.path.exists('vendor/leaflet/leaflet.css'):
    b0 = open('brand.css', encoding='utf-8').read()
    if 'text floor 26 Dec 2026: the map library' not in b0:
        changed.append('brand.css (map credits)')
        if not CHECK: open('brand.css', 'w', encoding='utf-8').write(b0.rstrip('\n') + '\n' + LEAFLET)
for f in files():
    s0 = open(f, encoding='utf-8', errors='surrogateescape').read()
    s = s0
    for p in PATS:
        s, k = p.subn(lift, s)
    if s != s0:
        n += sum(1 for a, b in zip(re.findall(r'\d*\.?\d+(?:px|rem)', s0), re.findall(r'\d*\.?\d+(?:px|rem)', s)) if a != b)
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8', errors='surrogateescape').write(s)
print(('%d file(s) %s' % (len(changed), 'need the floor: ' if CHECK else 'raised: ') + ', '.join(changed[:40]) + (' …' if len(changed) > 40 else '')) if changed else 'text floor: nothing under 15 px')
sys.exit(1 if CHECK and changed else 0)
