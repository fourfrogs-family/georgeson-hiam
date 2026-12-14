#!/usr/bin/env python3
"""Wire the shared place-name rule (engine place-names.js, v1.3.0+) into this archive's pages.

Usage: python3 -I tools/place_names_install.py [repo-dir] [--check]

Same file in georgeson-hiam, harris-ledford-archive and mustermann-vandersample (change all three together).
Halley, 13 Dec 2026: place names on cards broke what should be sitewide rules ("Doyon / Bartlett Twp., ND").
The rule (Calendar/Places rule, now shared): one name, no "A / B"; Township, County and states spelled out;
the town, then its state (U.S.) or its country or region (elsewhere). Display only: data and sources keep
the record's own spelling.

What it does, idempotently:
  1. every page that uses the shared engine loads place-names.js in its <head>, before the page's own scripts
     (a copy lower in the page is moved up);
  2. a page that loads discoveries-data.js tidies it right after (FFPlace.tidyData: crossings, moves, story places);
  3. Wheel facts (Born, Died, Burial) and the Wheel's life-map places use FFPlace.full; Graveyards titles too;
     the Wheel's notes use FFPlace.prose (place words inside sentences); source lines stay as the record has them;
  4. StoryMap's modernizeText() hands places to FFPlace.full (titles only get FFPlace.spell);
  5. historic journey pages' last() (the "Sweden to North Dakota" eyebrow) reads the short form;
  6. the whole-family list (whole-family.js, where an archive has one) shows Born, Died and Buried places by the rule.
Then run tools/place_names_check.py (also run by 06) to see no rule-breaking place text is left on screen.
"""
import pathlib, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
repo = pathlib.Path(args[0] if args else '.')
check = '--check' in sys.argv
ENGINE_TAG = re.compile(r'/assets/engine/(v[0-9.]+)/')
DATA_TAG = re.compile(r'(<script src="discoveries-data\.js[^"]*"></script>)(?!\s*<script>if \(window\.FFPlace\) FFPlace\.tidyData)')

PATCHES = [
    # Wheel facts
    ('[p.birthDate, p.birthPlace]', '[p.birthDate, window.FFPlace ? FFPlace.full(p.birthPlace) : p.birthPlace]'),
    ('[p.deathDate, p.deathPlace]', '[p.deathDate, window.FFPlace ? FFPlace.full(p.deathPlace) : p.deathPlace]'),
    ("facts.push({ label: 'Burial', value: p.burial });", "facts.push({ label: 'Burial', value: window.FFPlace ? FFPlace.full(p.burial) : p.burial });"),
    ('escapeHtml(s.place.n)', 'escapeHtml(window.FFPlace ? FFPlace.full(s.place.n) : s.place.n)'),   # Wheel life map and its list
    # Wheel notes: place words inside sentences (FFPlace.prose); source lines are left as the record has them
    ('ffNoteHtml(p.notes)', 'ffNoteHtml(window.FFPlace ? FFPlace.prose(p.notes) : p.notes)'),
    ('ffNoteHtml(m.notes)', 'ffNoteHtml(window.FFPlace ? FFPlace.prose(m.notes) : m.notes)'),
    ('ffNoteHtml(p.proofNote)', 'ffNoteHtml(window.FFPlace ? FFPlace.prose(p.proofNote) : p.proofNote)'),
    # Graveyards
    ('return { id: s.id, group: s.group, title: s.place,', 'return { id: s.id, group: s.group, title: window.FFPlace ? FFPlace.full(s.place) : s.place,'),
    # whole-family list (whole-family.js, harris): Born, Died and Buried
    ("function place(a) { return a ? [a[0], a[1]].filter(Boolean).map(esc).join(', ') : ''; }",
     "function place(a) { return a ? [a[0], a[1] && window.FFPlace ? FFPlace.full(a[1]) : a[1]].filter(Boolean).map(esc).join(', ') : ''; }"),
    ("if (p.bu) f += '<dt>Buried</dt><dd>' + esc(p.bu) + '</dd>';",
     "if (p.bu) f += '<dt>Buried</dt><dd>' + esc(window.FFPlace ? FFPlace.full(p.bu) : p.bu) + '</dd>';"),
    ("(s.m ? ' <span class=\"muted\">(' + esc(s.m) + ')</span>' : '')",
     "(s.m ? ' <span class=\"muted\">(' + esc(window.FFPlace ? FFPlace.full(s.m) : s.m) + ')</span>' : '')"),
    # StoryMap
    ("function modernizeText(str) {\n      if (typeof str !== 'string' || !str) return str;\n",
     "function modernizeText(str) {\n      if (typeof str !== 'string' || !str) return str;\n      if (window.FFPlace) return FFPlace.full(str);   // shared place rule (engine place-names.js)\n"),
    ('h.title = modernizeText(h.title);', 'h.title = window.FFPlace ? FFPlace.spell(h.title) : modernizeText(h.title);'),
    # historic journey pages
    ("function last(s) { return s.split(', ').pop(); }",
     "function last(s) { if (window.FFPlace) s = FFPlace.short(s); return s.split(', ').pop(); }"),
]

changed = []
for p in sorted(repo.glob('*.html')) + sorted(repo.glob('whole-family.js')):
    t0 = t = p.read_text(encoding='utf-8')
    m = ENGINE_TAG.search(t)
    if not m and p.suffix == '.html':
        continue
    ver = m.group(1) if m else ''
    if p.suffix == '.html' and '</head>' in t:
        # it must load in the head, before the page's own scripts use it; a copy lower down is moved up
        tag = re.compile(r'[ \t]*<script src="/assets/engine/v[0-9.]+/place-names\.js"></script>\n?')
        head, _, body = t.partition('</head>')
        if not tag.search(head):
            body = tag.sub('', body)
            t = head + f'<script src="/assets/engine/{ver}/place-names.js"></script>\n</head>' + body
    t = DATA_TAG.sub(r'\1\n<script>if (window.FFPlace) FFPlace.tidyData();</script>', t)
    for a, b in PATCHES:
        if a in t and b not in t:
            t = t.replace(a, b)
    if t != t0:
        changed.append(p.name)
        if not check:
            p.write_text(t, encoding='utf-8')
print(('would change' if check else 'changed'), len(changed), 'pages:', ', '.join(changed))
