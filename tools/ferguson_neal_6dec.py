#!/usr/bin/env python3
"""Site chat 6, 6 Dec 2026: three Neal clippings for Margaret Catherine Ferguson (P053), from
claude/change-request-ferguson-neal-images-6dec.md and Master Sheet Images rows 631-633 (read 6 Dec,
about 1 am; titles, captions, source lines and highlight boxes copied from columns R, S, T and V).
Data-only edits to wheel.html (SRC plus Margaret's card) and storymap.html (DOCS). Every target is
asserted, and it refuses to run twice. Trial pages, the Calendar and Margaret's sheet-only text
changes (C86, AM86, DAIL-E45) are left for the next rebuild, as the request says.

  python3 tools/ferguson_neal_6dec.py          (from the repo root)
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


RCJ = 'Rapid City Journal (Rapid City, South Dakota)'
MARG = ['Margaret Catherine Ferguson', 'P053']
NEAL = ['Nelson S. Neal', '']

NEW = [
    dict(f='P053_Hoisington-Neal_marriage-notice_1897_HERMOSA.jpg', id='1Ex9RCAEDIGmBjPCnP33Qa1eSBBzshPp6',
         title='Margaret marries again, 1896',
         caption='At 62, the widowed Margaret Hoisington married N. S. Neal, 75, at Hermosa on Christmas Eve 1896. '
                 'The paper joked that he had captured a wife and an office in three months.',
         citation=RCJ + ", 5 Jan 1897, p. 1, 'Keystone Notes'; Newspapers.com page image 351203121, downloaded and "
                        "cropped 6 Dec 2026",
         sx='Source: ' + RCJ + ', 5 January 1897, p. 1 (Newspapers.com)', type='Vital/Church Record',
         kd='5 January 1897', y=1897, hh='Keystone Notes', hk='Newspaper · 1897 · Hermosa, South Dakota',
         pp=[MARG, NEAL], hb=[0.0, 0.05, 1.0, 0.32], w=['hermosa'], storymap=True),
    dict(f='P053_Neal_death-report_1900_RAPID_CITY.jpg', id='1tc1bwz-eWCExD1nZXAoZvUBddqBywHK_',
         title='N. S. Neal dies, 1900',
         caption="Margaret's second husband, N. S. Neal, died at Etta Mine in December 1900. The paper remembered him "
                 "as an eyewitness to the robbery that ended with the lynching of the highwayman Lame Johnny.",
         citation=RCJ + ", 28 Dec 1900, p. 1, 'N. S. Neal Dead'; Newspapers.com page image 351212891, downloaded and "
                        "cropped 6 Dec 2026. Reprinted in the Custer Weekly Chronicle, 5 Jan 1901, p. 1.",
         sx='Source: ' + RCJ + ', 28 December 1900, p. 1 (Newspapers.com)', type='Obituary',
         kd='28 December 1900', y=1900, hh='N. S. Neal Dead', hk='Newspaper · 1900',
         pp=[MARG, NEAL], hb=[0.0, 0.0, 1.0, 0.27], storymap=False),   # no place ID: Wheel only
    dict(f='P053_Neal_final-proof-notice_1902_RAPID_CITY.jpg', id='10fq3nd16bpjRKYo_5GvhJKzE3l-ZN37a',
         title='Margaret proves up the homestead, 1902',
         caption='Widowed a second time, Margaret proved up the Neal homestead herself in 1902, with four neighbours '
                 'from Spokane, South Dakota, as witnesses.',
         citation=RCJ + ", 11 Jun 1902, p. 2, 'Notice for Publication' (Land Office at Rapid City, dated 9 Jun 1902); "
                        "Newspapers.com page image 350487449, downloaded and cropped 6 Dec 2026",
         sx='Source: ' + RCJ + ', 11 June 1902, p. 2 (Newspapers.com)', type='Homestead/Place',
         kd='11 June 1902', y=1902, hh='Notice for Publication', hk='Newspaper · 1902 · Rapid City, South Dakota',
         pp=[MARG, NEAL], hb=[0.0, 0.255, 1.0, 0.235], w=['city', 'rapid'], storymap=True),
]

# ---------- Wheel ----------
h = read('wheel.html')
anc, a0, a1, ad = block(h, 'const ANCESTORS =')
src, s0, s1, sd = block(h, 'const SRC =')
if any(v.get('f') == NEW[0]['f'] for v in src.values()):
    print('already done'); sys.exit(0)
card = [k for k, v in anc.items() if v.get('pid') == 'P053']
assert len(card) == 1 and anc[card[0]]['name'] == 'Margaret Catherine Ferguson', card
nxt = max(int(k[1:]) for k in src if k[1:].isdigit()) + 1
for d in NEW:
    key = 's%d' % nxt; nxt += 1
    src[key] = dict(id=d['id'], title=d['title'], year=str(d['y']), caption=d['caption'], citation=d['citation'],
                    type=d['type'], f=d['f'], sx=d['sx'], kd=d['kd'], pp=d['pp'], hh=d['hh'], hk=d['hk'], hb=d['hb'])
    anc[card[0]]['src'].append(key)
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
                     l='ferguson hoisington neal ' + d['f'].lower(), w=d['w'], z=1, lk=['georgeson|NewEngland'],
                     sx=d['sx'], kd=d['kd'], pp=d['pp'], hh=d['hh'], hk=d['hk'], hb=d['hb']))
open('storymap.html', 'w', encoding='utf-8').write(splice(s, [(d0, d1, dd(docs))]))
print('added', ', '.join(d['key'] for d in NEW), 'to card', card[0])
