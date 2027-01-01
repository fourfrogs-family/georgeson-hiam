#!/usr/bin/env python3
"""The name someone goes by (Halley, 25 Dec 2026).   python3 tools/goes_by_25dec.py [--check]
Same file in every archive; the people are in tools/goes_by.json ({person id: {first, name}}). Idempotent.
Wheel: the slice shows that name when it fits, then its first and last name, then the first name alone (all of
"first", so a two-part one such as "Maria Clara" stays whole: names_supplied_31dec.py). Search finds the person by
either name. The card keeps the full name as its title, with "Goes by ..." under it.
Share and Add a date forms, and Choose who to explore: the other name is searchable too.
Run after any rebuild of the Wheel data, before linker, version_tags and secret_share pages."""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
WHO = json.load(open('tools/goes_by.json', encoding='utf-8')) if os.path.exists('tools/goes_by.json') else {}
DEC = json.JSONDecoder()
changed = []


def rd(f): return open(f, encoding='utf-8').read()


def wr(f, old, new):
    if new != old:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(new)


def js(v): return json.dumps(v, ensure_ascii=False)


# (text now, text wanted): the code half, the same in every archive
CODE = [
    ("    function ffNameChoices(p) {\n      if (!p) return [];\n      if (p.private) return ['Private'];\n",
     "    // GOES-BY-25DEC: the name someone goes by comes first on their slice; the full recorded name stays the card's title.\n"
     "    function ffCallName(p) { return p.goesBy ? `${p.goesBy} (${p.name})` : p.name; }\n"
     "    function ffNameChoices(p) {\n      if (!p) return [];\n      if (p.private) return ['Private'];\n"
     "      if (p.goesBy) { const w = p.goesBy.split(' '); return [...new Set([p.goesBy, w[0] + ' ' + w[w.length - 1], w[0]])]; }\n"),
    ("for (const word of d.person.name.split(/\\s+/)) {", "for (const word of ffCallName(d.person).split(/\\s+/)) {"),
    (".attr('aria-label', x => x.d.person.name).attr('data-slot'", ".attr('aria-label', x => ffCallName(x.d.person)).attr('data-slot'"),
    ("button.textContent = d.person.name;", "button.textContent = ffCallName(d.person);"),
    ("ttName.textContent = p.name;", "ttName.textContent = ffCallName(p);"),
    ("          p.name, p.surname, p.otherNames, p.birthPlace,", "          p.name, p.goesBy, p.surname, p.otherNames, p.birthPlace,"),
    ("""<div class="text-xs font-medium text-ink truncate">${escapeHtml(p.name)}</div>
                <div class="text-[10px] text-muted truncate">
                  ${p.lifespan""",
     """<div class="text-xs font-medium text-ink truncate">${escapeHtml(p.goesBy || p.name)}</div>
                <div class="text-[10px] text-muted truncate">
                  ${p.goesBy ? escapeHtml(p.name) + (p.lifespan || (p.country && p.country !== 'Unknown') ? ' &bull; ' : '') : ''}${p.lifespan"""),
]
s0 = s = rd('wheel.html')
for a, b in CODE:
    if b in s or ('GOES-BY-25DEC' in b and 'GOES-BY-25DEC' in s): continue   # the names tools of 31 Dec have since rewritten that part
    if s.count(a) != 1: sys.exit('wheel.html: expected once: ' + a[:70])
    s = s.replace(a, b)
for pid, w in WHO.items():
    m = re.search(r'\{"ahn":\d+,"gen":\d+,"pid":"%s"' % re.escape(pid), s)
    if not m: sys.exit(pid + ' is not on the Wheel')
    _, z = DEC.raw_decode(s[m.start():]); o = s[m.start():m.start() + z]
    o = re.sub(r'"goesBy":"(?:[^"\\]|\\.)*",', '', o)
    o = re.sub(r'"given":"(?:[^"\\]|\\.)*",', lambda _: '"goesBy":%s,"given":%s,' % (js(w['name']), js(w['first'])), o, count=1)
    s = s[:m.start()] + o + s[m.start() + z:]
wr('wheel.html', s0, s)

s0 = s = rd('wheel-card.js')   # the short card, under the full name
a, b = "tabindex=\"-1\">' + esc(p.name) + '</h2>' +", "tabindex=\"-1\">' + esc(p.name) + '</h2>' + (p.goesBy ? '<p style=\"margin:2px 0;font-size:15px\">Goes by ' + esc(p.goesBy) + '</p>' : '') +"
if b not in s and 'Goes by ' not in s:
    if s.count(a) != 1: sys.exit('wheel-card.js: expected once')
    s = s.replace(a, b)
wr('wheel-card.js', s0, s)

for f in ('share.html', 'add-date.html'):   # ["P003", name, years, branch, other names, rank]
    s0 = s = rd(f)
    for pid, w in WHO.items():
        s, n = re.subn(r'(\["%s","(?:[^"\\]|\\.)*","[^"]*","[^"]*",)"(?:[^"\\]|\\.)*"' % re.escape(pid), lambda m: m[1] + js(w['name']), s)
        if n != 1: sys.exit(f + ': ' + pid + ' not found')
    wr(f, s0, s)

s0 = s = rd('explore-people-data.js')
for pid, w in WHO.items():
    s, n = re.subn(r'(\{"id":"%s","n":"(?:[^"\\]|\\.)*",)(?:"aka":"(?:[^"\\]|\\.)*",)?' % re.escape(pid), lambda m: m[1] + '"aka":%s,' % js(w['name']), s)
    if n != 1: sys.exit('explore-people-data.js: ' + pid + ' not found')
wr('explore-people-data.js', s0, s)
print(('would change: ' if CHECK else 'changed: ') + ', '.join(changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
