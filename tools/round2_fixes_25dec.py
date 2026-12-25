#!/usr/bin/env python3
"""Small layout and wording fixes from the 25 Dec release check. Same tool in every archive that has these pages.
  cards.html     Bigger text on a very small phone: the page heading wraps under its Back link, and the cards go one to a row,
                 so nothing runs off the side and the number never covers a name.
  wheel*.html    Depth: the whole box opens the list, not only the line of text in the middle.
  storymap.html  The Timeline view has its own page heading for screen readers (the StoryMap one is hidden there).
  papers-data.js  A held entry carries only its year.
  discoveries-data.js  Deborah Jennings died in December 1859; only the month is on record (the Calendar already says so).
After wheel*.html changes run linker_25dec.py, version_tags.py and secret_share.py pages.   [--check]"""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
CARDS = '''<style id="cards-small-big">.cd-head{flex-wrap:wrap;row-gap:6px}.cd-head h1{min-width:0;overflow-wrap:anywhere}
@media (max-width:340px){.sleeves{grid-template-columns:minmax(0,1fr)}}
@media (max-width:460px){html.ff-big .sleeves{grid-template-columns:minmax(0,1fr)}}</style>
'''
DEPTH = '''<style id="depth-box">html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick > .whb-box:has(> #gen-select){position:relative}
html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick > .whb-box:has(> #gen-select) > label{position:absolute!important;left:28px;top:7px;margin:0!important}
html body:not(#ff-x):not(#ff-y):not(#ff-z) #wh-bar span.lens-pick > .whb-box > #gen-select{position:absolute!important;inset:0!important;z-index:1;width:100%!important;height:100%!important;margin:0!important;padding:21px 6px 7px 28px!important;border-radius:0}</style>
'''
# Sarah Cowlan: her card shows the day the family tree gives, as the Calendar does (no year on record)
COWLAN = [('"birthDate":"21 November 1776","birthPlace":"England","deathDate":"","deathPlace":"Nottingham"', '"birthDate":"21 November 1776","birthPlace":"England","deathDate":"23 May, year not known","deathPlace":"Nottingham"'),
          ('["Married","4 August 1801","NOTTINGHAM"],["Died","","NOTTINGHAM"]', '["Married","4 August 1801","NOTTINGHAM"],["Died","23 May, year not known","NOTTINGHAM"]')]
TL = '<section id="view-timeline" class="hidden flex-1 flex-col overflow-hidden bg-[#FAF9F6]">'
def once(s, a, b, f):
    if b in s: return s
    assert s.count(a) == 1, (f, a[:60], s.count(a)); return s.replace(a, b)
changed = []
def held(s):
    dec, out, at, n = json.JSONDecoder(), [], 0, 0
    for m in re.finditer(r'"privacyHold":\s*true', s):
        a = s.rindex('{', 0, m.start()); d, z = dec.raw_decode(s[a:]); n += 1
        new = dict(d, id='held-%02d' % n, date='')
        if new != d: out += [s[at:a], json.dumps(new)]; at = a + z
    return ''.join(out) + s[at:]
for f in ['cards.html', 'storymap.html', 'discoveries-data.js', 'papers-data.js'] + sorted(glob.glob('wheel*.html')):
    if not os.path.exists(f): continue
    s0 = s = open(f, encoding='utf-8').read()
    if f == 'cards.html': s = once(s, '</head>', CARDS + '</head>', f)
    elif f == 'storymap.html': s = once(s, TL, TL + '\n    <h1 class="ff-sr-only">Timeline</h1>', f)
    elif f == 'discoveries-data.js': s = s.replace('"d":{"y":1859,"q":"","t":"24 December 1859","m":12,"d":24}', '"d":{"y":1859,"q":"","t":"December 1859","m":12}')
    elif f == 'papers-data.js': s = held(s)
    elif 'id="gen-select"' in s and 'trial' not in f:
        i = s.find('<style id="wheel-banner-25dec">'); i = i if i > 0 else s.index('</head>')
        for a, b in COWLAN:
            if s.count(a) == 1: s = s.replace(a, b)
        if 'id="depth-box"' not in s: s = s[:i] + DEPTH + s[i:]
    if s != s0:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(s)
print('up to date' if not changed else '%s %d files' % ('would change' if CHECK else 'updated', len(changed)))
sys.exit(bool(changed) and CHECK)
