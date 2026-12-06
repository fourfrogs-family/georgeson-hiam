#!/usr/bin/env python3
"""Site chat 6, 6 Dec 2026: three more clippings for Margaret Catherine Ferguson (P053), from
claude/change-request-ferguson-neal-images-6dec.md and Master Sheet Images rows 635-637 (read 6 Dec,
about 4:10 am; titles, captions, source lines and highlight boxes copied from columns R, S, T and V).
Data-only edits to wheel.html (SRC plus Margaret's card) and storymap.html (DOCS). Every target is
asserted, and it refuses to run twice. Also re-pins the 1902 homestead notice (s364) to the Black Hills stop. Trial pages, the Calendar and Margaret's sheet-only text
changes (C86, AM86, DAIL-E45) are left for the next rebuild, as the request says.

  python3 tools/ferguson_neal_6dec_b.py          (from the repo root)
"""
import json, sys

dec = json.JSONDecoder()


def read(p):
    return open(p, encoding='utf-8').read()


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


RCJ = 'Rapid City Journal (Rapid City, Dakota)'
CWC = 'Custer Weekly Chronicle (Custer, South Dakota)'
MARG = ['Margaret Catherine Ferguson', 'P053']
ISAAC = ['Isaac Earl Hoisington', 'P052']
NEAL = ['Nelson S. Neal', '']

NEW = [
    dict(f='P053_Hoisington_fair-premium_1888_RAPID_CITY.jpg', id='134VGRKeHjkWmDNvo1eg889HL7ethCEXI',
         title="Margaret's prize flowers, 1888",
         caption='Seven months after Isaac died, Margaret won first premium for her display of cut flowers at the 1888 '
                 "county fair in Rapid City. Her son James's mare, Queen, took a second premium.",
         citation=RCJ + ", 22 Sep 1888, p. 1, 'The Fair' (Plants and Flowers); Newspapers.com page image 351204023, "
                        "downloaded and cropped 6 Dec 2026. Same report: marrowfat beans, Mrs. [I.] E. Hoisington; mare "
                        "Queen, owned by James Hoisington, second premium (grade draft horses).",
         sx='Source: ' + RCJ + ', 22 September 1888, p. 1 (Newspapers.com)', type='Newspaper',
         kd='22 September 1888', y=1888, hh='The Fair', hk='Newspaper · 1888 · Rapid City, Dakota',
         pp=[MARG], hb=[0.0, 0.78, 1.0, 0.22], w=['black hills'], cards=['P053'], storymap=True),
    dict(f='P053_Neal_commissioner-nomination_1896_CUSTER.jpg', id='1BORTjAi44hB19bdOo9pmYa7ubEekfUl2',
         title='Nelson runs for commissioner, 1896',
         caption='Two months before he married Margaret, Nelson Neal was on the ballot for Custer County commissioner. '
                 "He won, and by January 1897 he was signing the board's orders.",
         citation=CWC + ", 24 Oct 1896, p. 4, 'Notice of Nominations'; Newspapers.com page image 888016488, downloaded "
                        "and cropped 6 Dec 2026. Reprinted 31 Oct 1896, p. 4. He won: the same paper, 30 Jan 1897, p. 4, "
                        "prints the commissioners' proceedings of 11 Jan 1897 signed by Nelson S. Neal.",
         sx='Source: ' + CWC + ', 24 October 1896, p. 4 (Newspapers.com)', type='Newspaper',
         kd='24 October 1896', y=1896, hh='Notice of Nominations', hk='Newspaper · 1896',
         pp=[NEAL, MARG], hb=[0.0, 0.80, 1.0, 0.20], cards=['P053'], storymap=False),   # no place ID: Wheel only
    dict(f='P052-P053_Oliver-Hoisington_marriage-notice_1901_KEYSTONE.jpg', id='1VKFt35r_4LOX8RHJhN9ps3CrL3vic89c',
         title='An Oliver Hoisington marries, 1901',
         caption='An Oliver Hoisington of Keystone married Miss Roda Harwood in January 1901. Margaret\'s son Oliver was '
                 'living next door at Hill City; whether this is him is still being checked.',
         citation=CWC + ", 19 Jan 1901, p. 4; Newspapers.com page image 888021446, downloaded and cropped 6 Dec 2026. "
                        "Conflict: 'The Fergusons' family doc gives Oliver Franklin's marriage as Maude A. Warren, "
                        "2 Dec 1900, Custer (source not found). Needs the South Dakota marriage record.",
         sx='Source: ' + CWC + ', 19 January 1901, p. 4 (Newspapers.com)', type='Newspaper',
         kd='19 January 1901', y=1901, hh='Married', hk='Newspaper · 1901 · Keystone, South Dakota',
         pp=[ISAAC, MARG], hb=[0.0, 0.0, 1.0, 1.0], cards=['P052', 'P053'], storymap=False),   # no place ID: Wheel only
]

# ---------- Wheel ----------
h = read('wheel.html')
anc, a0, a1, ad = block(h, 'const ANCESTORS =')
src, s0, s1, sd = block(h, 'const SRC =')
if any(v.get('f') == NEW[0]['f'] for v in src.values()):
    print('already done'); sys.exit(0)
bypid = {v.get('pid'): k for k, v in anc.items()}
assert anc[bypid['P053']]['name'] == 'Margaret Catherine Ferguson' and anc[bypid['P052']]['name'] == 'Isaac Earl Hoisington'
nxt = max(int(k[1:]) for k in src if k[1:].isdigit()) + 1
for d in NEW:
    key = 's%d' % nxt; nxt += 1
    src[key] = dict(id=d['id'], title=d['title'], year=str(d['y']), caption=d['caption'], citation=d['citation'],
                    type=d['type'], f=d['f'], sx=d['sx'], kd=d['kd'], pp=d['pp'], hh=d['hh'], hk=d['hk'], hb=d['hb'])
    for pid in d['cards']:
        anc[bypid[pid]]['src'].append(key)
    d['key'] = key
open('wheel.html', 'w', encoding='utf-8').write(splice(h, [(a0, a1, ad(anc)), (s0, s1, sd(src))]))

# ---------- StoryMap ----------
s = read('storymap.html')
docs, d0, d1, dd = block(s, 'const DOCS =')
for d in NEW:
    if not d['storymap']:
        continue
    docs.append(dict(u=d['f'], f=d['f'], t=d['title'], y=d['y'], c=d['caption'], s=d['sx'][len('Source: '):],
                     k=d['type'], h=False, b=['georgeson'], n=['Margaret Catherine Ferguson'],
                     l='ferguson hoisington ' + d['f'].lower(), w=d['w'], z=1, lk=['georgeson|NewEngland'],
                     sx=d['sx'], kd=d['kd'], pp=d['pp'], hh=d['hh'], hk=d['hk'], hb=d['hb']))
# The 1902 homestead notice (live since release 23) was pinned with 'city', which also matches Waupaca's stop
# ("farm 4 miles north of the city"), so it sat in Wisconsin. Pin it to the Black Hills stop, like the 1888 notice.
fix = [x for x in docs if x.get('f') == 'P053_Neal_final-proof-notice_1902_RAPID_CITY.jpg']
assert len(fix) == 1 and fix[0]['w'] == ['city', 'rapid'], fix
fix[0]['w'] = ['black hills']
open('storymap.html', 'w', encoding='utf-8').write(splice(s, [(d0, d1, dd(docs))]))
print('added', ', '.join(d['key'] + ' ' + d['f'] for d in NEW))
