#!/usr/bin/env python3
"""Site chat 6, 5 Dec 2026: the Newspapers chat's rounds 1 and 2 (Marian, Irene, George Dörfert),
from claude/note-for-site-chat-newspapers-marian-5dec.md and the Master Sheet export of 11:42 am
(Images rows matched by file name). Halley's go to pick it up: 11:41 am. Data-only edits to
wheel.html, storymap.html, calendar.html and calendar-data.js; every target is asserted, and it
refuses to run twice. Trial pages are not touched.

  python3 tools/newspapers_round_5dec.py          (from the repo root)

Left out on purpose, for Halley's call: Irene's later married name (her second marriage is
private in the sheet), Irene's 1937 birth card, and the sheet-cleanup chat's backfilled events
that a full Calendar rebuild would also bring in.
"""
import json, sys

dec = json.JSONDecoder()


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    open(p, 'w', encoding='utf-8').write(s)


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


def once(s, old, new, label):
    c = s.count(old)
    if c != 1:
        sys.exit(f'{label}: expected 1 match, found {c}')
    return s.replace(old, new)


SJ = 'Stevens Point Journal (Stevens Point, Wisconsin)'
IRENE = ['Irene Annie Rosenow', '']
MARIAN = ['Marian Rosenow', 'P005']
DONALD = ['Donald Dean Georgeson', 'P004']
JENNY = ['Johanna "Jenny" Margarete Raymann', 'P011']
GEORGE = ['Georg Otto Fritz Dörfert', '']
ELSE = ['Else (Elsie) Klante, née Rajman', '']
TX_1955 = ("Mr. and Mrs. Walter Rosenow, Almond, announce the marriage of their daughter, Marian, to Donald "
           "Georgeson, son of Mr. and Mrs. Clitus Georgeson, Waupaca. The brief double ring ceremony took place "
           "in Appleton on Sept. 17. The bride's sister, Miss Irene Rosenow, and Arnold Nowak were the attendants. "
           "The bride, formerly of Chicago, is employed by the Brady company in Appleton, while Mr. Georgeson is "
           "employed in Menasha. Mr. and Mrs. Georgeson are at home at 524 North Morrison street, Appleton.")

# file, drive id, title, caption, citation, source line, type, date key, year, heading, top line, people, box, cards, StoryMap
NEW = [
    dict(f='P005-P512_Rosenow_county-fair-4H_1949_PORTAGE_CO_WI.jpg', id='17MfIX8yhGHmTzqK-s8F_kSCA1sEf6t02',
         title='Portage County fair results, 1949',
         caption='At the 1949 county fair Marian, 17, placed third with her yearling Guernsey and her little sister '
                 'Irene, 12, third with a yearling Holstein, both for the Lucky Clover 4-H club.',
         citation=SJ + ", 6 September 1949, p. 9, Portage County fair results ('22,000 Attend', continued); "
                       "Newspapers.com page image 1356655490",
         sx='Source: ' + SJ + ', 6 September 1949, p. 9 (Newspapers.com)', type='Homestead/Place',
         kd='6 September 1949', y=1949, hh='Portage County fair results', hk='Newspaper · 1949 · Portage County, Wisconsin',
         pp=[MARIAN, IRENE], hb=[0.01, 0.095, 0.98, 0.23], cards=['5'],
         sm=dict(b=['rosenow'], lk=['rosenow|Rosenow'], w=['almond'], n=['Marian Rosenow'], l='rosenow')),
    dict(f='P004-P005_Georgeson-Rosenow_marriage-announcement_1955_APPLETON.jpg', id='1AegDcaiZKPFHbhT5UemLoT7HbOEimNNF',
         title='Marriage announcement, Donald Georgeson and Marian Rosenow',
         caption='Walter and Jenny announced that Marian had married Donald Georgeson in a brief double-ring ceremony '
                 'in Appleton, with her sister Irene as an attendant.',
         citation=SJ + ", 30 September 1955, p. 8, 'Georgeson-Rosenow Marriage Announced'; Newspapers.com page image 250404986",
         sx='Source: ' + SJ + ', 30 September 1955, p. 8 (Newspapers.com)', type='Vital/Church Record',
         kd='30 September 1955', y=1955, hh='Donald Georgeson and Marian Rosenow',
         hk='Newspaper · 1955 · Appleton, Wisconsin', pp=[DONALD, MARIAN], hb=[0.02, 0.165, 0.96, 0.435],
         tx=TX_1955, cards=['4', '5'],
         sm=dict(b=['georgeson', 'rosenow'], lk=['georgeson|Georgeson', 'rosenow|Rosenow'], w=['waupaca'],
                 n=['Donald Dean Georgeson', 'Marian Rosenow'], l='georgeson rosenow')),
    dict(f='P512_Rosenow-Nowak_wedding_1956_WAUPACA.jpg', id='1Pw5YkzfpYhxyHNe6Vy6fct7QwH1WMe8R',
         title='Wedding report, Irene Rosenow and Arnold Nowak',
         caption='Irene married at Immanuel Evangelical Lutheran in Waupaca, with her sister Marian as matron of '
                 'honor in pink brocade.',
         citation=SJ + ", 1 June 1956, p. 8, 'Irene Rosenow Is Bride Of Arnold Nowak'; Newspapers.com page image 250434031",
         sx='Source: ' + SJ + ', 1 June 1956, p. 8 (Newspapers.com)', type='Vital/Church Record',
         kd='1 June 1956', y=1956, hh='Irene Rosenow and Arnold Nowak', hk='Newspaper · 1956 · Waupaca, Wisconsin',
         pp=[IRENE, MARIAN], hb=[0.02, 0.165, 0.96, 0.23], cards=['5'],
         sm=dict(b=['rosenow'], lk=['rosenow|Rosenow'], w=['almond'], n=['Marian Rosenow'], l='rosenow')),
    dict(f='P550_Dorfert_obituary_1966_ALMOND_WI.jpg', id='1MH4Koux4xH4eEx9QF0IpJK4nOFOJ9JUp',
         title='Obituary, George O. Dorfert',
         caption="Jenny's stepfather George fought for Germany in France, Russia and Belgium, then spent 22 years at "
                 "International Harvester in Chicago before farming near Almond.",
         citation=SJ + ", 20 July 1966, p. 12, 'George O. Dorfert'; Newspapers.com page image 250476298",
         sx='Source: ' + SJ + ', 20 July 1966, p. 12 (Newspapers.com)', type='Obituary',
         kd='20 July 1966', y=1966, hh='George O. Dorfert', hk='Obituary · 1966 · Town of Almond, Wisconsin',
         pp=[GEORGE, JENNY, ELSE], hb=[0.01, 0.665, 0.98, 0.12], cards=['11'],
         sm=dict(b=['rosenow'], lk=['rosenow|RaimannGroup'], w=['almond'], n=['Johanna "Jenny" Margarete Raymann'],
                 l='raimann')),
]

# ---------- Wheel ----------
h = read('wheel.html')
anc, a0, a1, ad = block(h, 'const ANCESTORS =')
src, s0, s1, sd = block(h, 'const SRC =')
pl, p0, p1, pd = block(h, 'const PLACES =')
if any(src[k].get('f') == NEW[0]['f'] for k in src):
    print('already done'); sys.exit(0)
nxt = max(int(k[1:]) for k in src if k[1:].isdigit()) + 1
for d in NEW:
    key = 's%d' % nxt; nxt += 1
    e = dict(id=d['id'], title=d['title'], year=str(d['y']), caption=d['caption'], citation=d['citation'],
             type=d['type'], f=d['f'], sx=d['sx'], kd=d['kd'], pp=d['pp'], hh=d['hh'], hk=d['hk'], hb=d['hb'])
    if d.get('tx'):
        e['tx'] = d['tx']
    src[key] = e
    for c in d['cards']:
        anc[c]['src'].append(key)
    d['key'] = key

m = anc['5']; assert m['pid'] == 'P005' and m['deathDate'] == '1967'
m['deathDate'] = '7 February 1967'
m['deathPlace'] = 'Anaheim (Orange Co., California)'
m['ageAtDeath'] = 35  # exact dates now: 10 December 1931 to 7 February 1967
assert m['notes'] == 'Dec 10 is her assumed birthday. Birthplace probably Chicago'
m['notes'] = ('Born in Chicago on 10 December 1931 (her 1967 obituary). Married Donald Georgeson on 17 September 1955 '
              'at Appleton; they moved to California about 1959. Died at Anaheim, California, aged 35.')
m['life'] += [['Married', '17 September 1955', 'OUTAGAMIE_WI'], ['Died', '7 February 1967', 'ANAHEIM']]

d4 = anc['4']; assert d4['pid'] == 'P004'
old = 'Remarried 10 November 1972'
assert d4['notes'].count(old) == 1
d4['notes'] = d4['notes'].replace(old, 'Married Marian Rosenow on 17 September 1955 at Appleton, and moved to '
                                       'California about 1959. ' + old)
life = d4['life']; life.insert(2, ['Married', '17 September 1955', 'OUTAGAMIE_WI'])
pl.setdefault('ANAHEIM', {'n': 'Anaheim (Orange Co., California)', 'lat': 33.836, 'lon': -117.914})
write('wheel.html', splice(h, [(a0, a1, ad(anc)), (s0, s1, sd(src)), (p0, p1, pd(pl))]))

# ---------- StoryMap ----------
s = read('storymap.html')
docs, d0, d1, dd = block(s, 'const DOCS =')
for d in NEW:
    sm = d['sm']
    e = dict(u=d['f'], f=d['f'], t=d['title'], y=d['y'], c=d['caption'], s=d['sx'][len('Source: '):], k=d['type'],
             h=False, b=sm['b'], n=sm['n'], l=sm['l'] + ' ' + d['f'].lower(), w=sm['w'], z=1, lk=sm['lk'], sx=d['sx'],
             kd=d['kd'], pp=d['pp'], hh=d['hh'], hk=d['hk'], hb=d['hb'])
    if d.get('tx'):
        e['tx'] = d['tx']
    docs.append(e)
s = splice(s, [(d0, d1, dd(docs))])
# California, from the sheet (Migrations GEO-M09, GEO-M13, GEO-M10 on RT-GEO-05; Where & When rows 49 and 69).
s = once(s, "{ id: 'GEO-M09', branch: 'georgeson', who: 'Donald Georgeson', lines: 'Georgeson', from: 'Waupaca, WI', "
            "fLat: 44.358, fLng: -89.086, to: 'Anaheim, CA', tLat: 33.836, tLng: -117.914, yL: 1970, yA: 1972, st: 'solid', "
            "storyNote: 'Headed west to Orange County, California, where he married Geraldine Tsirnas in 1972.' },",
         "{ id: 'GEO-M09', branch: 'georgeson', who: 'Donald Georgeson', lines: 'Georgeson', from: 'Waupaca, WI', "
         "fLat: 44.358, fLng: -89.086, to: 'Santa Ana, CA', tLat: 33.746, tLng: -117.868, yL: 1951, yA: 1959, st: 'dashed', "
         "storyNote: 'Donald and Marian headed west to Santa Ana, Orange County, about 1959.' },\n"
         "      { id: 'GEO-M13', branch: 'georgeson', who: 'Donald Georgeson', lines: 'Georgeson', from: 'Santa Ana, CA', "
         "fLat: 33.746, fLng: -117.868, to: 'Anaheim, CA', tLat: 33.836, tLng: -117.914, yL: 1967, yA: 1978, st: 'dashed', "
         "storyNote: 'A short move north to neighbouring Anaheim.' },", 'GEO-M09')
s = once(s, "{ id: 'GEO-M10', branch: 'georgeson', who: 'Donald Georgeson', lines: 'Georgeson', from: 'Anaheim, CA', "
            "fLat: 33.836, fLng: -117.914, to: 'Roseburg, OR', tLat: 43.217, tLng: -123.342, yL: 1987, yA: 1987, st: 'solid',",
         "{ id: 'GEO-M10', branch: 'georgeson', who: 'Donald Georgeson', lines: 'Georgeson', from: 'Anaheim, CA', "
         "fLat: 33.836, fLng: -117.914, to: 'Roseburg, OR', tLat: 43.217, tLng: -123.342, yL: 1978, yA: 1987, st: 'dashed',",
         'GEO-M10')
old_era = ("{ branch: 'georgeson', era: '1972–1987', loc: 'Anaheim, Orange Co., California', anc: 'Donald Georgeson', "
           "lines: 'Georgeson', s: 1972, e: 1987, lat: 33.836, lng: -117.914,         bridge: 'A generation later, Grandpa "
           "Donald followed that same western pull to Southern California.',         hook: 'Living in Anaheim through the "
           "1970s and 1980s, Donald married Geraldine Tsirnas in Orange County in 1972, far from the dairy barns of Waupaca.' },")
assert s.count(old_era.replace('         ', '\n        ')) + s.count(old_era) == 1, 'Anaheim era not found once'
real_old = old_era if old_era in s else old_era.replace('         ', '\n        ')
nl = '\n        ' if real_old != old_era else '         '
new_era = ("{ branch: 'georgeson', era: 'about 1959–1972', loc: 'Santa Ana, Orange Co., California', anc: 'Donald & Marian "
           "(Rosenow) Georgeson', lines: 'Georgeson; Rosenow', s: 1959, e: 1972, lat: 33.746, lng: -117.868," + nl +
           "bridge: 'A generation later, Grandpa Donald followed that same western pull to Southern California.'," + nl +
           "hook: 'From about 1959 Grandpa Donald and Grandma Marian made their home in fast-growing Santa Ana; Marian died "
           "in nearby Anaheim in February 1967, aged just 35.' },\n      "
           "{ branch: 'georgeson', era: '1972–1987', loc: 'Anaheim, Orange Co., California', anc: 'Donald Georgeson', "
           "lines: 'Georgeson', s: 1972, e: 1987, lat: 33.836, lng: -117.914," + nl +
           "bridge: 'Later the family moved a few miles north, to Anaheim.'," + nl +
           "hook: 'Grandpa Donald later lived in Anaheim, where he was living when his father died in 1978.' },")
s = once(s, real_old, new_era, 'Anaheim era')
assert 'Geraldine' not in s
write('storymap.html', s)

# ---------- Calendar (page and home data) ----------
ORD = {'Birth': 0, 'Baptism': 1, 'Engagement': 2, 'Marriage': 3}
ADD = [
    {"m": 9, "d": 17, "y": 1955, "e": "Marriage", "p": [DONALD, MARIAN], "pl": "Outagamie County, Wisconsin", "b": "georgeson",
     "t": "Donald Georgeson and Marian E. Rosenow married in a brief double-ring ceremony at Appleton, Wisconsin; her sister Irene was an attendant."},
    {"m": 5, "d": 19, "y": 1956, "e": "Marriage", "p": [IRENE], "pl": "Waupaca, Wisconsin", "b": "rosenow",
     "t": "Irene A. Rosenow married Arnold R. Nowak, son of Mr. and Mrs. William Nowak of rural Waupaca, at 7 pm at Immanuel Evangelical Lutheran church, Waupaca."},
    {"m": 7, "d": 19, "y": 1966, "e": "Death", "p": [GEORGE], "pl": "Waupaca, Wisconsin", "b": "rosenow",
     "t": "George O. Dorfert, 83, of Almond village, died at 9:30 pm at the Waupaca Riverside Hospital (the notice ran on Wednesday 20 July).", "n": ["Buried 22 July"]},
    {"m": 7, "d": 22, "y": 1966, "e": "Burial", "p": [GEORGE], "pl": "Town of Almond, Portage County, Wisconsin", "b": "rosenow",
     "t": "Funeral at the Goult-Patterson-Hardell Funeral Home, Almond, tentatively set for 2 pm; burial in the Almond Village Cemetery.", "q": "approximate date", "n": ["Died 19 July"]},
    {"m": 2, "d": 25, "y": 1978, "e": "Death", "p": [IRENE], "pl": "West Allis, Wisconsin", "b": "rosenow",
     "t": "Irene, 41, of Greenfield, died unexpectedly on a Saturday afternoon at West Allis Memorial Hospital, before her mother.", "n": ["Buried 1 March"]},
    {"m": 3, "d": 1, "y": 1978, "e": "Burial", "p": [IRENE], "pl": "Lind Center Cemetery, Wisconsin", "b": "rosenow",
     "t": "Funeral for Irene at the Holly Funeral Home, Waupaca (Rev. Eugene Gaurker); burial in the Lind Center Cemetery.", "q": "approximate date", "n": ["Died 25 February"]},
]
MARIAN_OLD = {"m": 2, "d": 7, "y": 1967, "e": "Death", "p": [MARIAN], "pl": "", "b": "rosenow", "t": "Marian E. Georgeson (née Rosenow) died"}
MARIAN_NEW = dict(MARIAN_OLD, pl="Anaheim, California",
                  t="Marian E. Georgeson (née Rosenow) died at Anaheim, California, aged 35; her funeral was held in Anaheim")


def fix_events(ev):
    i = ev.index(MARIAN_OLD)
    ev[i] = MARIAN_NEW
    ev.extend(ADD)
    ev.sort(key=lambda e: (e['m'], e['d'], e['y'] or 0, ORD.get(e['e'], 5)))
    return ev


c = read('calendar.html')
ev, e0, e1, ed = block(c, 'const EVENTS =')
write('calendar.html', splice(c, [(e0, e1, ed(fix_events(ev)))]))
c = read('calendar-data.js')
ev, e0, e1, ed = block(c, 'window.FAMILY_EVENTS=')
write('calendar-data.js', splice(c, [(e0, e1, ed(fix_events(ev)))]))
print('done:', ', '.join(d['key'] for d in NEW))
