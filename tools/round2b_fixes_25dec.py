#!/usr/bin/env python3
"""Second set from the 25 Dec release check. Same tool in every archive that has these pages.
  discoveries.html  Newspapers: an article opened from the Front page or a section steps through that section only ("1 / 5"),
                    and Close goes back to it. A saved link still steps through every article.
                    Highlight names is offered only where names can be marked: on a scan the visitor can see, or in typed text.
                    An article with no typed text says so in its heading, not "Transcript".
                    A printed name nobody is matched to yet ("Which Taylor Ledford?") never links to a profile.
  calendar.html     Back from a place link returns the focus to that link, as it does for people.
  album-records-data.js  A restored copy says so in its title, so two copies of one photo read differently.
Idempotent.   [--check]"""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
EDITS = {'discoveries.html': [
 ("  function pdOpen(i, from) {\n    var x = (window.DISCOVERY_PAPERS || [])[i]; if (!x) return;\n    var L = pd.order.indexOf(x) >= 0 ? pd.order : pdList(),",
  "  function pdSecItems(x) {   // every article of the section on show, when the article is in it\n    var pg = pd.pages[pd.pg], out = []; if (!pg) return null;\n    pd.pages.forEach(function (p) { if (p.sec === pg.sec) p.items.forEach(function (y) { if (out.indexOf(y) < 0) out.push(y); }); });\n    return out.indexOf(x) >= 0 ? out : null;\n  }\n"
  "  function pdOpen(i, from, inSec) {\n    var x = (window.DISCOVERY_PAPERS || [])[i]; if (!x) return;\n    var L = (inSec && pdSecItems(x)) || (pd.order.indexOf(x) >= 0 ? pd.order : pdList()),"),
 ("if (s) pdOpen(+s.getAttribute('data-pp'), s); });", "if (s) pdOpen(+s.getAttribute('data-pp'), s, true); });"),
 ("      var w = -1; pd.pages.forEach(function (p, i) { if (w < 0 && p.sec !== 'front' && p.items.indexOf(x) >= 0) w = i; });\n      var onPage = pd.pages[pd.pg]",
  "      var w = -1, sec0 = (pd.pages[pd.pg] || {}).sec; pd.pages.forEach(function (p, i) { if (w < 0 && p.sec === sec0 && p.items.indexOf(x) >= 0) w = i; });   // the section it was opened from first\n      pd.pages.forEach(function (p, i) { if (w < 0 && p.sec !== 'front' && p.items.indexOf(x) >= 0) w = i; });\n      var onPage = pd.pages[pd.pg]"),
 ("    VHL.disabled = !(d.bx.length || d.tx || d.art); VHL.setAttribute('aria-pressed', String(pd.hl && !VHL.disabled));",
  "    pdCanMark();"),
 ("  function pdArt(d) { VART.innerHTML = d.art; if (pd.hl) pdMark(VART, d.names); }",
  "  function pdArt(d) { VART.innerHTML = d.art; if (pd.hl && !pdHeld(d.x)) pdMark(VART, d.names); }\n"
  "  function pdCanMark() {   // names can be marked on a scan on show, in typed text, or in the article's own words; never on a summary or on a scan that needs a sign-in\n"
  "    var d = viewer.list && viewer.list[viewer.pos]; if (!d || !d.np) return;\n"
  "    var seen = !d.art && !/^data:/.test(VIMG.src), words = (d.tx && !d.tx.none) || (d.art && !pdHeld(d.x));\n"
  "    VHL.disabled = !((seen && d.bx.length) || words); VHL.setAttribute('aria-pressed', String(pd.hl && !VHL.disabled));\n"
  "  }\n  VIMG.addEventListener('load', pdCanMark);"),
 ("    return { k: 'Transcript', p: [], none: true, n:", "    return { k: 'No typed text', p: [], none: true, n:"),
 ("    return (d.c ? pcText(d.c, ids, d.y || (d.x && d.x.y)) : '') + who + back;",
  "    var cap = d.c ? pcText(d.c, ids, d.y || (d.x && d.x.y)) : '', wh = d.x && d.x.which;\n"
  "    if (wh) cap = cap.replace(/<a class=\"pc-n[^>]*>([^<]*)<\\/a>/g, function (m, t) { return t.replace(/[\\u2019']s$/, '') === wh ? t : m; });   // a name nobody is matched to yet stays plain\n"
  "    return cap + who + back;"),
], 'calendar.html': [
 ("  const link = event.target.closest('a[href^=\"wheel.html?person=\"]');\n", "  const link = event.target.closest('a[href]:not([target])');\n"),
 ("    const links = document.querySelectorAll('#day-list a[href^=\"wheel.html?person=\"]');", "    const links = document.querySelectorAll('#day-list a[href]');"),
]}
changed = []
def put(f, a, b):
    if a != b:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(b)
for f, E in EDITS.items():
    s0 = s = open(f, encoding='utf-8').read()
    for a, b in E:
        if b in s: continue
        if s.count(a) != 1 and a.endswith('who + back;'):   # an archive whose caption also carries a story link
            a2, b2 = a[:-1] + ' + story;', b[:-len('cap + who + back;')] + 'cap + who + back + story;'
            if b2 in s: continue
            if s.count(a2) == 1: a, b = a2, b2
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    put(f, s0, s)
s = open('album-records-data.js', encoding='utf-8').read(); out = s
for m in re.finditer(r'"t":\s*"((?:[^"\\]|\\.)*)",\s*"c":\s*"((?:[^"\\]|\\.)*)"', s):
    if re.search(r'^Restored copy\.|\(restored copy\)', m[2]) and 'restored copy' not in m[1]:
        out = out.replace(m[0], m[0].replace('"' + m[1] + '"', '"' + m[1] + ', restored copy"', 1))
put('album-records-data.js', s, out)
print('up to date' if not changed else '%s %s' % ('would change' if CHECK else 'updated', ', '.join(changed)))
sys.exit(bool(changed) and CHECK)
