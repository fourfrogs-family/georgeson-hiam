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
        write(f, s, n)


papers(); discoveries(); text_files()
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) if changed else 'nothing (unchanged)'))
