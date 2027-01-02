#!/usr/bin/env python3
"""Each card in the Map's Ocean crossings list is a link to that journey's own page (Halley, 1 Jan 2027).

Reads "rows" in tools/across_accounts.json: who, from, to, and the journey the card opens. The look of the cards is made by
tools/crossings_list_31dec.py, which this builds on; once the cards are links, run this one instead of that one.
Run: python3 tools/crossings_links_1jan.py [--check]
"""
import json, pathlib, re, sys

PAGE = pathlib.Path(__file__).resolve().parent.parent / 'storymap.html'
ACC = PAGE.parent / 'tools' / 'across_accounts.json'
DATA = json.loads(ACC.read_text(encoding='utf-8'))
ROWS = DATA['rows']   # [who, from, to, the journey it opens]
CARD = re.compile(r'<button type="button" data-ov-wave="\$\{n\}" aria-pressed="false" style="(.*?);cursor:pointer">(.*?)</button>`\)\.join', re.S)


def links(s):
    slugs = {a['slug'] for a in DATA['accounts']}
    i = s.index('const OV_WAVES = ['); j = s.index('];', i); w = re.sub(r", j: '[^']*'", '', s[i:j])
    assert w.count('{ y0:') == len(ROWS), 'a crossing on the map has no journey in tools/across_accounts.json rows'
    for who, a, b, slug in ROWS:
        assert slug in slugs, slug
        k = f"who: '{who}', from: '{a}', to: '{b}'"
        assert w.count(k) == 1, k
        w = w.replace(k, k + f", j: '{slug}'")
    s = s[:i] + w + s[j:]
    s = CARD.sub(lambda m: '<a href="across.html?j=${w.j}" data-ov-wave="${n}" style="' + m[1] + ';box-sizing:border-box;text-decoration:none">' + m[2] + '</a>`).join', s)
    s = s.replace("querySelectorAll('[data-ov-wave]').forEach((b) => b.addEventListener('click', () => ovShowWave(", "querySelectorAll('button[data-ov-wave]').forEach((b) => b.addEventListener('click', () => ovShowWave(")
    s = s.replace(" if (b.tagName === 'BUTTON') b.setAttribute", ' b.setAttribute').replace(" b.setAttribute('aria-pressed', String(on));   // the left edge keeps", " if (b.tagName === 'BUTTON') b.setAttribute('aria-pressed', String(on));   // the left edge keeps")
    return s.replace('>Tap one to see it on the map</p>', '>Tap one to read its story</p>')


old = PAGE.read_text(encoding='utf-8')
new = links(old)
if '--check' in sys.argv:
    print('crossings links up to date' if new == old else 'crossings links out of date')
    sys.exit(new != old)
PAGE.write_text(new, encoding='utf-8')
print('crossings links written' if new != old else 'nothing to change')
