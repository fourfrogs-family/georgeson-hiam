#!/usr/bin/env python3
"""PAIR-A-LINKS-22DEC: the Research Desk's approved changes from the Pair A identity return (22 Dec 2026).

What it does, on the built files (rerun it after any rebuild of them; --check reports drift):
  * who-links: adds the Desk-approved person ids to Gazette papers, Bookshelf stories and crossings.
    Papers keep [name, id] pairs: a plain name already printed for that person gets its id; a new person
    is added with the name from the Desk's People tab. An id with no published profile shows as a plain
    name (discoveries.html pdWho), so no Wheel slot is forced.
  * the Suevia: crossings M34 and M35 (one voyage; John is linked on M35 only) name the ship from the
    Hamburg passenger list and the family's luggage receipt. M35 notes the obituary's 1876 as a variant.
  * M39: the Lake Michigan is kept "as reported" (the chronology of that crossing conflicts).
  * paper 27: the Desk's verified caption, in papers-data.js and every Wheel copy of source s299.
  * P121 born 26 January 1877 (Calendar, Places); P222 born 12 July 1911, died 19 November 1985 (cards, Places, Calendar).
  * 1850, 1860, 1870 and 1880 census captions (Images rows 14, 15, 16, 18), as written to the sheet.

Source: handbook inbox/to-claude/2026-12-22-from-pair-a-assistant-to-c1-c8-identity-return.md, points 1, 3, 4;
Research Desk approval 22 Dec 2026 (ids, ship, caption). Every id is Living = No and Share = Yes.
Usage: python3 tools/pair_a_links_22dec.py [--check]
"""
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv

NAMES = {   # the Desk's People tab (Name column) for each id added to a paper
    'P142': 'Johan Frederik Georgsen', 'P143': 'Gjertrud Hansdatter', 'P125': 'Joseph Zbytovsky',
    'P908': 'Josephine (Zbytovsky) Krušina', 'P909': 'Joseph Zbytovsky (Jr.)', 'P046': 'John Zbytovsky',
    'P910': 'Anna (Zbytovsky) Zeman', 'P911': 'Františka "Frances" Zbytovsky', 'P062': 'Jon Gabriel Jenssen (Moldrem)',
    'P063': 'Lucie Eriksdatter', 'P038': 'Thomas Edward Lee', 'P118': 'Russell Bertram Lee', 'P117': 'Ethel Lillian Lee',
    'P550': 'Georg Otto Fritz Dörfert', 'P551': 'Else (Elsie) Klante, née Rajman', 'P508': 'Albert Helmut Rosenow',
    'P509': 'Johanna Charlotte Rosenow', 'P510': 'Rudolf Rosenow', 'P133': 'Pauline Wunder', 'P047': 'Mary Mareš',
}
PAPERS = {20: ['P142', 'P143'], 22: ['P125', 'P908', 'P909', 'P046', 'P910', 'P911'], 27: ['P062', 'P063', 'P038', 'P118', 'P117'],
          28: ['P550', 'P551'], 29: ['P508', 'P509', 'P510'], 40: ['P133'], 44: ['P046'], 45: ['P046'], 46: ['P047']}
PAPER_HEADS = {20: 'Sixtieth anniversary', 22: 'Antonia Zbytovsky', 27: 'Agnes Lee', 28: 'George Dorfert', 29: 'Walter R. Rosenow obituary',
               40: 'Pauline Wunder', 44: 'Beroun column', 45: 'funeral in Beroun', 46: 'Mary Zbytovsky'}
STORIES = {7: ['P607'], 12: ['P725', 'P102'], 15: ['P080'], 22: ['P058', 'P059'], 28: ['P029'], 34: ['P020', 'P005'], 52: ['P127'],
           56: ['P125'], 61: ['P032'], 95: ['P906', 'P907', 'P909', 'P911', 'P938', 'P939'], 97: ['P908', 'P909', 'P910', 'P911'], 104: ['P118']}
STORY_TITLES = {7: 'Baptized in her mother', 12: 'The colony called Zimmermann', 15: 'first framed house', 22: 'Two families, tied twice',
                28: 'Married in the cathedral', 34: 'A name kept', 52: 'Born on the way', 56: "Antonia's last service", 61: 'The door opens',
                95: 'Certificates carried from Moravia', 97: 'Suevia', 104: 'Two leap-day birthdays'}
CROSSINGS = {'DAIL-M04': ['P618'], 'DAIL-M02': ['P094', 'P615'], 'M01': ['P093'], 'HIAM-M03': ['P219'], 'DAIL-M11': ['P600', 'P601'],
             'DAIL-M12': ['P029'], 'M34': ['P126', 'P908', 'P909', 'P910', 'P911'], 'BERG-M01': ['P407'], 'BERG-M02': ['P400'],
             'ROS-M01': ['P508', 'P509'], 'ROS-M02': ['P510'], 'RAI-M02': ['P550']}

SUEVIA_PT = ('Sailed from Hamburg on the Suevia on 21 July 1875, bound for New York (Hamburg passenger list; '
             'the family\u2019s luggage receipt also names the ship). The passport\u2019s 15 June date is when it was issued, not the sailing.')
SUEVIA_SHIP = 'The Suevia, Hamburg to New York, named on the Hamburg passenger list and on the family\u2019s luggage receipt.'
M35_VARIANT = ' His 1928 obituary says he came in 1876, at 16.'
OLD_PT = 'Sailed from Hamburg on 21 July 1875 (passenger list). The port of arrival is not yet documented. The Hamburg steamers ran to New York.'
OLD_SHIP = "One of the Hamburg line's steamers: the passenger list gives the port and the date."
OLD_SHIP_P = "Probably one of the Hamburg line's steamers: the passenger list gives the port and the date."
M39_OLD = 'The Lake Michigan, named in the record of their arrival at Quebec on 13 August 1909.'
M39_NEW = 'The Lake Michigan, as reported in the record of their arrival at Quebec on 13 August 1909.'
CAP_OLD = "Agnes Lee's obituary closes a life that began in a fjord village and ended on a Minnesota farm ninety years later."
CAP_NEW = ('Agnes Lee died in May 1960 at the Johnson Hospital in Lanesboro, Minnesota, aged 89. Born Agnes Moldrem in Norway in 1870, '
           'she came to America at five and spent her last years with her daughter in Peterson.')

changed = []


def dump(v):
    return json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def write(f, old, new):
    if old != new:
        changed.append(f)
        if not CHECK:
            open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(new)


def add_ids(lst, ids):
    for i in ids:
        if i not in lst:
            lst.append(i)


def papers():
    f = 'papers-data.js'
    s = open(os.path.join(ROOT, f), encoding='utf-8').read()
    m = re.search(r'^window\.DISCOVERY_PAPERS = (.*);$', s, re.M)
    P = json.loads(m.group(1))
    for i, ids in PAPERS.items():
        x = P[i]
        assert PAPER_HEADS[i] in x['head'], ('paper', i, x['head'])
        who = x.setdefault('who', [])
        for pid in ids:
            if any(isinstance(w, list) and w[1] == pid for w in who) or pid in who:
                continue
            plain = [w for w in who if isinstance(w, list) and not w[1] and w[0] == NAMES[pid]]
            if plain:
                plain[0][1] = pid
            else:
                who.append([NAMES[pid], pid])
        if i == 27 and x.get('cap') == CAP_OLD:
            x['cap'] = CAP_NEW
    write(f, s, s[:m.start(1)] + dump(P) + s[m.end(1):])


def discoveries():
    f = 'discoveries-data.js'
    s = open(os.path.join(ROOT, f), encoding='utf-8').read()

    def sub(name, fn):
        nonlocal s
        m = re.search(r'^window\.' + name + r'=(.*);$', s, re.M)
        v = json.loads(m.group(1)); fn(v)
        s = s[:m.start(1)] + dump(v) + s[m.end(1):]

    def stories(S):
        for i, ids in STORIES.items():
            assert STORY_TITLES[i] in S[i]['t'], ('story', i, S[i]['t'])
            add_ids(S[i].setdefault('who', []), ids)

    def crossings(C):
        by = {c['id']: c for c in C}
        for cid, ids in CROSSINGS.items():
            add_ids(by[cid].setdefault('ppl', []), ids)
        for cid in ('M34', 'M35'):
            c = by[cid]
            if c.get('pt') == OLD_PT:
                c['pt'] = SUEVIA_PT + (M35_VARIANT if cid == 'M35' else '')
            if c['ship'].get('t') == OLD_SHIP:
                c['ship']['t'] = SUEVIA_SHIP; c['ship']['n'] = 1
        if by['M39']['ship'].get('t') == M39_OLD:
            by['M39']['ship']['t'] = M39_NEW
    old = s
    sub('DISCOVERY_STORIES', stories)
    sub('DISCOVERY_CROSSINGS', crossings)
    write(f, old, s)


def text_files():
    reps = {
        'map-layers-data.js': [(OLD_PT, SUEVIA_PT), (OLD_SHIP, SUEVIA_SHIP), (M39_OLD, M39_NEW)],
        'map-stories-data.js': [(OLD_PT, SUEVIA_PT), (OLD_SHIP_P, SUEVIA_SHIP), (M39_OLD, M39_NEW)],
    }
    for f in os.listdir(ROOT):
        if re.match(r'wheel(-[\w-]+)?\.html$', f) and 'trial' not in f:
            reps[f] = [(CAP_OLD, CAP_NEW)]
    for f, rr in reps.items():
        s = open(os.path.join(ROOT, f), encoding='utf-8').read(); n = s
        for a, b in rr:
            n = n.replace(a, b)
        if f == 'map-layers-data.js':   # John (M35) also carries his obituary's 1876 date, as in discoveries-data (06 L-pd-b)
            i = n.index('"M35"'); j = n.index(SUEVIA_PT, i) + len(SUEVIA_PT)
            if not n.startswith(M35_VARIANT, j):
                n = n[:j] + M35_VARIANT + n[j:]
        write(f, s, n)
    # The StoryMap's own sea-leg table (storymap.html and its two trial pages): the Hamburg list names New York as the
    # destination, so the arrival port is no longer a "usual route" guess (06 F-pd-a).
    SM_OLD = re.compile(r"('berg\|Zbytovsky\|\d+': \{ dep: 'Hamburg', )usual: \{ arr: 'New York' \}, note: '" + re.escape(OLD_PT) + "' \}")
    SM_NEW = lambda m: m.group(1) + "arr: 'New York', note: '" + SUEVIA_PT + "' }"
    for f in os.listdir(ROOT):
        if re.match(r'storymap(-[\w-]+)?\.html$', f):
            s = open(os.path.join(ROOT, f), encoding='utf-8').read()
            write(f, s, SM_OLD.sub(SM_NEW, s))


def p121():
    """P121 John (Jorgen) Moldrem was born 26 January 1877 (Desk: two readings of the 1877 baptism register; the sheet
    earlier read 20). Calendar (kept sorted by month, day, year), the baptism's note, and the Places timeline."""
    who = '"p":[["John (Jørgen) Moldrem",""]]'
    for f, name in (('calendar-data.js', 'window.FAMILY_EVENTS='), ('calendar.html', 'EVENTS = ')):
        s = open(os.path.join(ROOT, f), encoding='utf-8').read()
        i = s.index(name); j = s.index('[', i); v, end = json.JSONDecoder().raw_decode(s, j)
        for e in v:
            if e.get('y') == 1877 and e.get('p') == [['John (Jørgen) Moldrem', '']]:
                if e['e'] == 'Birth' and e['m'] == 1 and e['d'] == 20:
                    e['d'] = 26
                e['n'] = [n.replace('Born 20 January', 'Born 26 January') for n in e.get('n', [])]
        v.sort(key=lambda a: (a.get('m', 0), a.get('d', 0), a.get('y', 0)))   # stable: same-day events keep their order
        write(f, s, s[:j] + dump(v) + s[end:])
    f = 'places.html'
    s = open(os.path.join(ROOT, f), encoding='utf-8').read()
    write(f, s, s.replace('{"y":1877,"m":1,"d":20,"e":"Birth",' + who, '{"y":1877,"m":1,"d":26,"e":"Birth",' + who))


def p222():
    """P222 Arthur J. Hiam: born 12 July 1911 (Englevale), died 19 November 1985 (his obituary prints "Art T. Hiam";
    the Desk keeps both forms, so no middle initial is picked). He has no Wheel profile: his years show on his
    parents' and brother's cards, the Places timeline and the Calendar. Nobody else from that obituary is added."""
    for f in os.listdir(ROOT):
        if re.match(r'wheel(-[\w-]+)?\.html$', f) and 'trial' not in f:
            s = open(os.path.join(ROOT, f), encoding='utf-8').read()
            n = s.replace('{"n":"Arthur J. Hiam","y":"b. 1911"}', '{"n":"Arthur J. Hiam","y":"1911–1985"}') \
                 .replace('{"n": "Arthur J. Hiam", "y": "b. 1911"}', '{"n": "Arthur J. Hiam", "y": "1911–1985"}')
            write(f, s, n)
    f = 'places.html'
    s = open(os.path.join(ROOT, f), encoding='utf-8').read()
    write(f, s, s.replace('{"y":1911,"m":0,"d":0,"e":"Birth","p":[["Arthur J. Hiam",""]]', '{"y":1911,"m":7,"d":12,"e":"Birth","p":[["Arthur J. Hiam",""]]'))
    add = [{"m": 7, "d": 12, "y": 1911, "e": "Birth", "p": [["Arthur J. Hiam", ""]], "pl": "Englevale, North Dakota", "b": "hiam", "t": ""},
           {"m": 11, "d": 19, "y": 1985, "e": "Death", "p": [["Arthur J. Hiam", ""]], "pl": "", "b": "hiam", "t": ""}]
    for f, name in (('calendar-data.js', 'window.FAMILY_EVENTS='), ('calendar.html', 'EVENTS = ')):
        s = open(os.path.join(ROOT, f), encoding='utf-8').read()
        i = s.index(name); j = s.index('[', i); v, end = json.JSONDecoder().raw_decode(s, j)
        for e in add:
            if not any(x.get('p') == e['p'] and x.get('e') == e['e'] for x in v):
                v.append(dict(e))
        v.sort(key=lambda a: (a.get('m', 0), a.get('d', 0), a.get('y', 0)))
        write(f, s, s[:j] + dump(v) + s[end:])


CENSUS = [   # Images rows 14, 15 (and S761), 16, 18: the Desk-graded captions written to the sheet on 22 Dec
    ("Three generations from Hallingdal under one Wisconsin roof: Tore, Birgit, the baby, and Tore's parents Jørgen and Randi in Primrose.",
     'In 1850 the census taker listed two Lee households one after the other in Primrose, Wisconsin. John and Amanda appear in dwelling 473. '
     'Tory and Betsey appear in dwelling 474 with two young children.'),
    ('Neighbors before they were family: the Lees and the Hiams were listed on the same census page in Freeman Township. '
     'Their descendants would marry two generations later.',
     'Tore Lee and his sister Elizabeth lived in separate households on the same Freeman census page. '
     'Years later Elizabeth\u2019s son George married Tore\u2019s granddaughter Thea.'),
    ('Young Tom Edward is on the family farm with his parents and his grandmother Randi.',
     'The census lists baby Thomas with his parents in dwelling 31. Amanda Lee is listed separately in dwelling 32.'),
    ('Lucie with Agnes and her siblings, four years off the boat from Selje.',
     'In 1880 Lucy was living in Freeman with Ida, Agnes and John. The census lists Norway as the birthplace of both girls and Wisconsin as John\u2019s.'),
]


def census():
    for f in sorted(os.listdir(ROOT)):
        if not re.search(r'\.(html|js)$', f) or 'trial' in f:
            continue
        s = open(os.path.join(ROOT, f), encoding='utf-8').read(); n = s
        for a, b in CENSUS:
            n = n.replace(a, b)
        write(f, s, n)


papers(); discoveries(); text_files(); p121(); p222(); census()
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) if changed else 'nothing (unchanged)'))
