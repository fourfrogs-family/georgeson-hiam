#!/usr/bin/env python3
"""Bring a family archive into the current Four Frogs Family look (Halley, 12 Dec 2026: "mine and clint's sites need
to be redone in the same style as the other pages").

"The other pages" = the example archive (mustermann-vandersample), which had these passes, each approved by Halley:
  PR 5   brand neutrals, self-hosted fonts/Tailwind/Leaflet/d3 (tools/brand_pass_7dec.py there)
  PR 8   menu in brand colours with the sitemap's names: Family tree, Map of moves (brand_pass_7dec_b.py there)
  PR 11  Round 3 tightening;  PR 22 Round 4 shared header + Map/Timeline/Calendar re-pass;  PR 23 phone folds
  PR 32  compact formatting pass (06, 11 Dec);  PR 37 Year by year branch row;  underline offsets (11 Dec)
This tool copies the CSS of those passes (and the two small pieces of markup/JS they need: StoryMap's "View options"
button and Year by year's "Jump to a decade" list) from an example-archive checkout into this archive. Example-only
parts are left out: the fictional-family strip, Newspapers, Mysteries, frog photos, wording about the example family.
Family data, branch colours, people, photos and page behaviour are not touched.

Run from the repo root:  python3 tools/brand_port_12dec.py --source ../mustermann-vandersample
Idempotent: a second run changes nothing.
"""
import argparse, pathlib, re, sys

ap = argparse.ArgumentParser()
ap.add_argument('--source', required=True, help='mustermann-vandersample checkout (main)')
ap.add_argument('--tag', default='20261212fam')
a = ap.parse_args()
ROOT = pathlib.Path.cwd()
SRC = pathlib.Path(a.source)
cfg = (ROOT / '_config.yml').read_text()
PAGES = [p.name for p in sorted(ROOT.glob('*.html')) if p.name not in cfg]   # served pages only (trial pages excluded)

NEUTRALS = {  # same table as the example archive's tools/brand_pass_7dec.py
    "1e2421": "2a1a2c", "3c4540": "4a4250", "3d4541": "4a4250", "545e58": "4a4250", "57605b": "4a4250",
    "6b736e": "6a5f6d", "f9f7f2": "f8f5ee", "faf8f4": "f8f5ee", "e5dfd3": "e4dccf", "e2ddd3": "e4dccf", "ddd6c8": "e4dccf",
}
MARK = '/* ==== Four Frogs look, ported from the example archive (12 Dec 2026, tools/brand_port_12dec.py) ==== */'


def brand_css():
    p = ROOT / 'brand.css'
    s = p.read_text()
    if MARK in s:
        return
    src = (SRC / 'brand.css').read_text()
    i = src.index('/* The menu in the brand\'s colours')
    blk = src[i:]
    # example-only: the fictional-family strip
    blk = re.sub(r'/\* the fictional-family note in the top strip.*?\n.*?\n', '', blk)
    assert 'demo-note' not in blk, 'example-only strip rule left in the block'
    p.write_text(s.rstrip('\n') + '\n\n' + MARK + '\n/* Brand pass (Halley, 7 Dec 2026): brand colours and the sitemap\'s menu names, compact. */\n' + blk)


def style_block(page, sid):
    m = re.search(r'<style id="%s">.*?</style>' % re.escape(sid), (SRC / page).read_text(), re.S)
    return m.group(0)


def self_host(name, s):
    """Third-party files -> this repo's own copies (decision X2). Same rules as the example archive's brand pass."""
    s = re.sub(r'[ \t]*<!-- Google Fonts[^>]*-->\n', '', s)
    s = re.sub(r'[ \t]*<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>\n', '', s)
    s = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet" ?/?>', '<link rel="stylesheet" href="fonts/fonts.css" />', s)
    s = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?[^"]*" ?/?>', '<link rel="stylesheet" href="fonts/fonts.css" />', s)
    page = name[:-5]
    s = re.sub(r'<script src="https://cdn\.tailwindcss\.com"></script>\s*(<script src="https://cdn\.jsdelivr\.net/npm/d3@7"></script>\s*)?'
               r'(<link rel="stylesheet" href="https://cdn\.jsdelivr\.net/npm/leaflet@1\.9\.4/dist/leaflet\.css" />\s*)?'
               r'(<script src="https://cdn\.jsdelivr\.net/npm/leaflet@1\.9\.4/dist/leaflet\.js"></script>\s*)?'
               r'<script>\s*tailwind\.config = \{.*?\n\s*\};\s*</script>',
               lambda m: ('<link rel="stylesheet" href="vendor/tailwind-%s.css" />\n  ' % page)
               + ('<script src="vendor/d3.v7.min.js"></script>\n  ' if m.group(1) else '')
               + ('<link rel="stylesheet" href="vendor/leaflet/leaflet.css" />\n  ' if m.group(2) else '')
               + ('<script src="vendor/leaflet/leaflet.js"></script>' if m.group(3) else ''), s, flags=re.S)
    s = re.sub(r'<link rel="stylesheet" href="https://unpkg\.com/leaflet@1\.9\.4/dist/leaflet\.css"[^>]*/>', '<link rel="stylesheet" href="vendor/leaflet/leaflet.css" />', s)
    s = re.sub(r'<script src="https://unpkg\.com/leaflet@1\.9\.4/dist/leaflet\.js"[^>]*></script>', '<script src="vendor/leaflet/leaflet.js"></script>', s)
    s = s.replace('<!-- Tailwind CSS -->', '<!-- Tailwind (compiled, self-hosted) -->')
    return s


def page(name):
    p = ROOT / name
    s = o = p.read_text(encoding='utf-8')
    s = self_host(name, s)
    for x, y in NEUTRALS.items():
        s = re.sub('#' + x + r'\b', '#' + y, s, flags=re.I)
    # menu names from the sitemap (as on the example archive)
    s = re.sub(r'(class="site-tab[^"]*"[^>]*>)Wheel<', r'\1<span class="ff-lg">Family tree</span><span class="ff-sm">Tree</span><', s)
    s = re.sub(r'(class="site-tab[^"]*"[^>]*>)StoryMap<', r'\1<span class="ff-lg">Map of moves</span><span class="ff-sm">Map</span><', s)
    if name == 'index.html':
        s = s.replace('<h2>Wheel</h2>', '<h2>Family tree</h2>').replace('<span class="go">Open the wheel</span>', '<span class="go">Open the family tree</span>')
        s = s.replace('<h2>StoryMap</h2>', '<h2>Map of moves</h2>').replace('<span class="go">Open the StoryMap</span>', '<span class="go">Open the map</span>')
        s = s.replace('#disc.nofact { grid-template-columns: 1fr; }', '#disc.nofact { grid-template-columns: minmax(0, 1fr); }')
        s = s.replace('@media (max-width: 760px) { #disc { grid-template-columns: 1fr; }', '@media (max-width: 760px) { #disc { grid-template-columns: minmax(0, 1fr); }')
    # underlines sit clear of descenders at every text size (example archive, 11 Dec)
    s = re.sub(r'text-underline-offset: ?3px', 'text-underline-offset: .3em', s)
    # page re-pass blocks
    if name in ('calendar.html', 'storymap.html') and 'id="views-repass-8dec"' not in s:
        s = s.replace('</head>', style_block(name, 'views-repass-8dec') + '\n</head>', 1)
        if name == 'calendar.html':   # family data can start with a merged "Before 1500" bar: the next century label would sit on it
            s = s.replace('</head>', '<style id="ystrip-am-css">html body:not(#ff-r4):not(.ff-r4) .ystrip .yb.am em { display: none !important; }</style>\n</head>', 1)
    if name == 'storymap.html' and 'id="sm-opts-btn"' not in s:
        old = '<div class="p-4 border-b border-hairline bg-parchment/95 backdrop-blur-sm space-y-3 shrink-0">'
        assert s.count(old) == 1
        btn = re.search(r'<button type="button" id="sm-opts-btn".*?</button>', (SRC / name).read_text()).group(0)
        s = s.replace(old, old.replace('<div ', '<div id="sm-controls" ') + '\n        ' + btn)
    if name == 'calendar.html' and "getElementById('yrs-dlist')" not in s:
        src = (SRC / name).read_text()
        js = re.search(r"\n  // Phones \(Design, 8 Dec 2026\): the bars are too narrow.*?window\.__yrsPhFn = phoneStrip;", src, re.S).group(0)
        anchor = "j.querySelectorAll('.yb:not([disabled])').forEach((b) => b.addEventListener('click', () => document.getElementById(b.dataset.g).scrollIntoView({ behavior: 'smooth', block: 'start' })));"
        anchor2 = anchor.replace("{ behavior: 'smooth', block: 'start' }", "{ block: 'start' }")
        hit = anchor if anchor in s else anchor2
        assert s.count(hit) == 1, 'calendar anchor'
        s = s.replace(hit, anchor2 + js)   # jumps arrive at once (Design Bible ch 04 §8.11)
    # (the example archive's 06 W1 phone zoom move is left out: the family archives keep N13, Halley's 4 Dec top-left zoom)
    if name == 'calendar.html' and '<span class="nm">Previous</span>' not in s:
        # month arrows named for where they go, as on the example archive (re-pass 8 Dec)
        s = s.replace('<button class="navbtn" id="prev" aria-label="Previous month">&lsaquo;</button>',
                      '<button class="navbtn" id="prev"><span aria-hidden="true">&lsaquo;</span> <span class="nm">Previous</span></button>')
        s = s.replace('<button class="navbtn" id="next" aria-label="Next month">&rsaquo;</button>',
                      '<button class="navbtn" id="next"><span class="nm">Next</span> <span aria-hidden="true">&rsaquo;</span></button>')
        t = "  document.getElementById('month-title').textContent = MN[state.m - 1];\n"
        assert s.count(t) == 1 and '<span class="nm">Previous</span>' in s, 'calendar month buttons'
        s = s.replace(t, t + "  document.querySelector('#prev .nm').textContent = MN[(state.m + 10) % 12];   // named for where it goes (re-pass 8 Dec)\n"
                            "  document.querySelector('#next .nm').textContent = MN[state.m % 12];\n")
    s = re.sub(r'href="brand\.css(\?v=\w+)?"', 'href="brand.css?v=%s"' % a.tag, s)
    s = re.sub(r'src="brand\.js(\?v=\w+)?"', 'src="brand.js?v=%s"' % a.tag, s)
    if s != o:
        p.write_text(s, encoding='utf-8')
    left = sorted(set(re.findall(r'https?://(?:fonts\.googleapis|fonts\.gstatic|cdn\.tailwindcss|cdn\.jsdelivr|unpkg)\.[a-z]+', s)))
    print(f'{name:22} {"changed" if s != o else "unchanged"}  third-party left: {left or "none"}')


brand_css()
for n in PAGES:
    page(n)
