#!/usr/bin/env python3
"""The Ocean crossings list beside the Map of moves (Halley, 31 Dec 2026). The same file in every family archive.

Each card: the route on top, then the years and the family names, so a long place never wraps under a gap.
Family archives: the title has its own line with the years under it (the crossings' own years, not the whole tree's),
and one short plain line above the list. The sample archive keeps its own title card.
1 Jan 2027 (Halley): where tools/across_accounts.json has "rows", each card is a link to that journey's own page,
and the list says so. An archive without that file keeps the cards that draw the crossing on the map.
Run: python3 tools/crossings_list_31dec.py [--check]
"""
import json, pathlib, re, sys

PAGE = pathlib.Path(__file__).resolve().parent.parent / 'storymap.html'
INTER = 'Inter,system-ui,sans-serif'

ROW = (r'<span style="display:block;font:600 15px/1\.35 Inter,system-ui,sans-serif;color:#2a1a2c"><span style="display:inline-block;'
       r'min-width:\d+px;margin-right:10px;font-variant-numeric:tabular-nums">\$\{(?P<yr>.*?)\}</span>'
       r'\$\{escAttr\(w\.from\)\} &rarr; \$\{escAttr\(w\.to\)\}</span>\n'
       r'(?P<ind> *)<span style="display:block;margin-top:2px;font:400 15px/1\.4 Inter,system-ui,sans-serif;color:#4a4250">\$\{escAttr\(w\.who\)\}</span>')


def row(m):
    return ('<span class="ovw-route" style="display:block;font:600 15px/1.35 ' + INTER + ';color:#2a1a2c">'
            '${escAttr(w.from.charAt(0).toUpperCase() + w.from.slice(1))} &rarr;&nbsp;${escAttr(w.to)}</span>\n' + m['ind'] +
            '<span class="ovw-who" style="display:block;margin-top:2px;font:400 15px/1.4 ' + INTER + ';color:#4a4250">'
            '<span style="white-space:nowrap">${' + m['yr'] + '}</span> &middot; ${escAttr(w.who)}</span>')


HEAD = '<h2 style="margin:0;font:700 20px/1.2 Georgia,serif;display:flex;align-items:center;gap:8px">Ocean crossings · ${OV.min}–${OV.max} <button'
HEAD_NEW = ('<div style="display:flex;align-items:center;gap:8px"><div style="flex:1;min-width:0">'
            '<h2 style="margin:0;font:700 20px/1.2 \'Playfair Display\',Georgia,serif;color:#2a1a2c">Ocean crossings</h2>'
            '${waves.length ? `<p id="ov-years" style="margin:4px 0 0;font:400 15px/1.4 ' + INTER + ';color:#4a4250">'
            '${[...new Set([Math.min(...waves.map((x) => x.w.y0)), Math.max(...waves.map((x) => x.w.y1))])].join(\'–\')}</p>` : \'\'}</div><button')
NOTE = re.compile(r'<div style="padding:4px 2px 0;font:600 15px Inter,system-ui,sans-serif;letter-spacing:\.08em;text-transform:uppercase;'
                  r'color:#4a4250">\$\{waves\.length === 1 [^}]*\}, oldest first &middot; tap one to see it</div>')
NOTE_NEW = '<p id="ov-hint" style="margin:0;padding:4px 2px 0;font:400 15px/1.4 ' + INTER + ';color:#4a4250">Tap one to see it on the map</p>'
PRESS = "   // the left edge keeps its branch colour b.setAttribute('aria-pressed', String(on));"
PRESS_NEW = " b.setAttribute('aria-pressed', String(on));   // the left edge keeps its branch colour"

# a tap switches the map to Everyone, which adds a row above the list: whatever scrolls (the side panel, or the page on a phone) follows, so the card stays under the finger
KEEP = [
    ("const w = OV_WAVES[n]; if (!w) return;\n",
     "const w = OV_WAVES[n]; if (!w) return;\n      const cardTop = () => { const c = document.querySelector(`[data-ov-wave=\"${n}\"]`); return c ? c.getBoundingClientRect().top : 0; }, top0 = cardTop();\n"),
    ("        const pan = document.getElementById('ov-panel'), top = pan.scrollTop, h0 = pan.scrollHeight;\n", ""),
    ("        pan.scrollTop = top + (pan.scrollHeight - h0);   // the list stays where the finger is\n", ""),
    ("      ovWaveMarks(); ovLink();\n    }\n    function ovWaveMarks",
     "      ovWaveMarks(); ovLink();\n"
     "      const pad = document.createElement('div'); pad.setAttribute('aria-hidden', 'true'); pad.style.margin = '0'; document.getElementById('ov-panel').appendChild(pad);\n"
     "      const hold = () => {   // the list stays where the finger is; a short list gets just enough room at its end\n"
     "        let d = cardTop() - top0; if (!pad.isConnected || Math.abs(d) < 1) return;\n"
     "        const z = (el) => (el.offsetHeight && el.getBoundingClientRect().height / el.offsetHeight) || 1;   // Bigger text enlarges the panel\n"
     "        if (d > 0) pad.style.height = pad.offsetHeight + Math.ceil(d / z(pad.parentElement)) + 'px';\n"
     "        let sc = pad.parentElement;\n"
     "        while (sc && !(/auto|scroll/.test(getComputedStyle(sc).overflowY) && sc.scrollHeight > sc.clientHeight + 1)) sc = sc.parentElement;\n"
     "        if (sc && sc !== document.scrollingElement && sc !== document.body) d /= z(sc); sc = sc || document.scrollingElement; sc.scrollTop += d;\n"
     "        pad.style.height = Math.max(0, pad.offsetHeight - Math.max(0, Math.floor(sc.scrollHeight - sc.clientHeight - sc.scrollTop))) + 'px';\n"
     "      };\n"
     "      hold(); requestAnimationFrame(hold);\n"
     "    }\n    function ovWaveMarks"),
]


def build(s):
    if 'class="ovw-route"' not in s:
        s, n = re.subn(ROW, row, s)
        assert n == 1, 'crossing card not found'
    if HEAD in s:
        i = s.index(HEAD)
        j = s.index('</button></h2>', i)
        s = s[:i] + HEAD_NEW + s[i + len(HEAD):j] + '</button></div>' + s[j + len('</button></h2>'):]
    s = NOTE.sub(lambda m: NOTE_NEW, s)
    if 'const cardTop' not in s:
        for a, b in KEEP:
            assert s.count(a) == 1, a
            s = s.replace(a, b)
    s = s.replace(PRESS, PRESS_NEW)
    return links(s) if ROWS else s


ACC = PAGE.parent / 'tools' / 'across_accounts.json'
DATA = json.loads(ACC.read_text(encoding='utf-8')) if ACC.exists() else {}
ROWS = DATA.get('rows')   # [who, from, to, the journey it opens]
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
new = build(old)
if '--check' in sys.argv:
    print('crossings list up to date' if new == old else 'crossings list out of date')
    sys.exit(new != old)
PAGE.write_text(new, encoding='utf-8')
print('crossings list written' if new != old else 'nothing to change')
