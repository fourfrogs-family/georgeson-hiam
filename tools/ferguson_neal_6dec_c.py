#!/usr/bin/env python3
"""Site chat 6, 6 Dec 2026: fourteen more Ferguson / Hoisington clippings on the Wheel (Images rows 638-640 and
642-652), and row 632 brought up to date (the December 1900 death report was false). From
claude/change-request-ferguson-neal-images-6dec.md (founder's go on the request: 7:16 pm; push only at her "push").

Titles, captions, source lines, citations and highlight boxes are read from the Master Sheet export (columns R, S,
T, F and V), matched by file name, never retyped. A row must say Public_OK Yes and Publication Public, or the tool
stops. Row 641 (another Ella Hoisington, not public) is refused by name. All fourteen are Wheel-only (no Place ID,
no Map_Status), so only wheel.html changes. Refuses to run twice.

  python3 -I tools/ferguson_neal_6dec_c.py /path/to/sheet_tabs.json     (from the repo root; the export holds living
                                                                          people, so it stays outside the repo)
"""
import json
import re
import sys

dec = json.JSONDecoder()
SHEET = sys.argv[1]
MARG = ['Margaret Catherine Ferguson', 'P053']
ISAAC = ['Isaac Earl Hoisington', 'P052']
NEAL = ['Nelson S. Neal', '']
ALBERT = ['Albert S. Hoisington', '']
ELLA = ['Ella M. Hoisington Bobier', '']

# file name -> (printed headline shown as the viewer title, or None to use the display title; people in the record)
NEW = {
    'P053_Neal_alive-report_1901_CUSTER.jpg': (None, [NEAL, MARG]),
    'P053_Neal_death-report_1901_BISMUTH.jpg': ('No Mistake this Time', [NEAL, MARG]),
    'P053_Hoisington-Neal_marriage-license_1896_CUSTER.jpg': (None, [NEAL, MARG]),
    'P052-P053_Hoisington_son-injured_1883_BATTLE_CREEK.jpg': (None, [ISAAC, MARG]),
    'P052_Hoisington_sawmill_1884_BATTLE_CREEK.jpg': (None, [ISAAC]),
    'P052_Hoisington_bridge-lumber_1885_CUSTER.jpg': (None, [ISAAC]),
    'P052_Hoisington_sawmill-road-petition_1887_CUSTER.jpg': (None, [ISAAC]),
    'P052-P053_Hoisington-bridge_1889_CUSTER.jpg': (None, [ISAAC, MARG]),
    'P052-P053_Hoisington-sons_road-bills_1890_CUSTER.jpg': (None, [ISAAC, MARG]),
    'P052-P053_Hoisington_final-homestead-entry_1893_RAPID_CITY.jpg': ('Land Office', [MARG, ISAAC]),
    'P052-P053_Albert-Hoisington_foreclosure_1893_CUSTER.jpg': ('Foreclosure Notice', [ALBERT, ISAAC, MARG]),
    'P052-P053_Hoisington_land-patent_1894_RAPID_CITY.jpg': ('Land Office', [MARG, ISAAC]),
    'P052-P053_Ella-Hoisington-Bobier_marriage_1884_BATTLE_RIVER.jpg': ('Battle River Items', [ELLA, ISAAC, MARG]),
    'P052-P053_Ella-Bobier_probate-notice_1902_CUSTER.jpg': ('Notice of Application for Probate of Will', [ELLA, ISAAC, MARG]),
}
REFRESH = 'P053_Neal_death-report_1900_RAPID_CITY.jpg'   # row 632: corrected title and caption (4:25 am)
NEVER = 'P052-P053_Ella-Hoisington_marriage-license_1893_RAPID_CITY.jpg'   # row 641: not our family, not public


def block(h, marker):
    i = h.index(marker) + len(marker)
    while h[i] in ' \t\n':
        i += 1
    obj, n = dec.raw_decode(h[i:])
    orig = h[i:i + n]
    for ea in (False, True):
        for sep in ((', ', ': '), (',', ':')):
            if json.dumps(obj, ensure_ascii=ea, separators=sep) == orig:
                return obj, i, i + n, (lambda o, ea=ea, sep=sep: json.dumps(o, ensure_ascii=ea, separators=sep))
    sys.exit(marker + ': cannot reproduce its JSON style; stopping')


def splice(h, parts):
    out, last = [], 0
    for st, en, txt in sorted(parts):
        out.append(h[last:st]); out.append(txt); last = en
    out.append(h[last:])
    return ''.join(out)


# ---------- sheet ----------
img = json.load(open(SHEET, encoding='utf-8'))['Images']
hd = img[0]; col = {n: i for i, n in enumerate(hd)}
rows = {}
for r in img[1:]:
    r = r + [''] * (len(hd) - len(r))
    rows.setdefault(r[col['File name']], []).append(r)


def get(f):
    assert f != NEVER, 'row 641 must never be built'
    hit = rows.get(f, [])
    assert len(hit) == 1, (f, len(hit))
    r = hit[0]; g = lambda n: r[col[n]].strip()
    assert g('Public_OK') == 'Yes' and g('Publication') == 'Public', (f, g('Public_OK'), g('Publication'))
    assert not g('Place ID') and not g('Map_Status'), (f, 'has a map pin; this tool is Wheel-only')
    m = re.match(r'Source: .*?, (\d{1,2} [A-Z][a-z]+ \d{4}), p\.', g('Display source line'))
    assert m, (f, g('Display source line'))
    hb = [float(x) for x in g('Highlight_Box').split(',')]
    assert len(hb) == 4 and all(0 <= x <= 1 for x in hb), (f, hb)
    did = re.search(r'/d/([\w-]+)', g('Drive link')).group(1)
    pids = re.findall(r'P\d{3}', g('Person IDs'))
    return dict(id=did, title=g('Display title'), year=g('Year'), caption=g('Display caption'), citation=g('Citation'),
                type=g('Visual_Type') or 'Newspaper', f=f, sx=g('Display source line'), kd=m.group(1),
                hk='%s · %s' % (g('Visual_Type') or 'Newspaper', g('Year')), hb=hb, pids=pids)


# ---------- Wheel ----------
h = open('wheel.html', encoding='utf-8').read()
anc, a0, a1, ad = block(h, 'const ANCESTORS =')
src, s0, s1, sd = block(h, 'const SRC =')
if any(v.get('f') in NEW for v in src.values()):
    print('already done'); sys.exit(0)
assert not any(v.get('f') == NEVER for v in src.values()), 'row 641 is on the Wheel'
bypid = {v.get('pid'): k for k, v in anc.items()}
assert anc[bypid['P053']]['name'] == MARG[0] and anc[bypid['P052']]['name'] == ISAAC[0]

# row 632: corrected wording, and the viewer title no longer repeats the false headline
old = [k for k, v in src.items() if v.get('f') == REFRESH]
assert len(old) == 1, old
d = get(REFRESH)
src[old[0]].update(title=d['title'], caption=d['caption'], citation=d['citation'], sx=d['sx'], hb=d['hb'], hh=d['title'])

nxt = max(int(k[1:]) for k in src if k[1:].isdigit()) + 1
added = []
for f, (headline, pp) in NEW.items():
    d = get(f)
    key = 's%d' % nxt; nxt += 1
    src[key] = dict(id=d['id'], title=d['title'], year=d['year'], caption=d['caption'], citation=d['citation'],
                    type=d['type'], f=f, sx=d['sx'], kd=d['kd'], pp=pp, hh=headline or d['title'], hk=d['hk'], hb=d['hb'])
    for pid in d['pids']:
        assert pid in ('P052', 'P053'), (f, pid)
        anc[bypid[pid]]['src'].append(key)
    added.append(key + ' ' + f)
open('wheel.html', 'w', encoding='utf-8').write(splice(h, [(a0, a1, ad(anc)), (s0, s1, sd(src))]))
print('row 632 refreshed:', old[0])
print('added:\n  ' + '\n  '.join(added))
