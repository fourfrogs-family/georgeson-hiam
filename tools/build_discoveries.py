#!/usr/bin/env python3
"""Build discoveries-data.js for discoveries.html from data the site already publishes.

Run from the repo root after the Wheel's people or dates change:

    python3 -I tools/build_discoveries.py --dry-run
    python3 -I tools/build_discoveries.py

It reads ANCESTORS from wheel.html (already masked for privacy) and FAMILY_LORE
and the moves and sea routes from storymap.html (the stories and crossings
already shown there), and never the Master Sheet, so nothing private can reach
the page through it. Needs node (to read the StoryMap's data) and
tools/discoveries_land.json (the coastline; see tools/discoveries_land.js).

Left out, always:
  - anyone the Wheel marks private;
  - anyone who may be living: no death date and born within the last 110 years
    (or no death date and in generations 1 to 3 with no birth year).
Each person is written once, even when they sit on the Wheel twice.

"u" is how sure the person's place in the family tree is. The Wheel's rating on
a person describes the link from that person up to their parents, so a person's
own place rests on the ratings of everyone between them and the centre of the
Wheel. "u" is the weakest of those: '' proven, 'probable' or 'unproven'
(Working Theory and Educated Guess both count as unproven). Someone who sits on
the Wheel twice gets the stronger of the two paths.

Dates are parsed into {y, m, d, q}; q says how exact the record is:
  ''  as exact as given (day, month or year only, see m and d)
  'c' about ("c. 1828")      'a' after ("aft. 1880")      'b' before
"""
import datetime
import json
import os
import re
import subprocess
import sys
import unicodedata

MONTHS = {m: i + 1 for i, m in enumerate(
    ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
BRANCHES = ('georgeson', 'rosenow', 'hiam', 'berg')
LIVING_WINDOW = 110


def parse_date(text):
    t = (text or '').strip()
    if not t:
        return None
    low = t.lower()
    q = ''
    m = re.match(r'^(c\.|ca\.|circa|abt\.?|about|aft\.?|after|bef\.?|before)\s*', low)
    if m:
        word = m.group(1)
        q = 'a' if word.startswith('af') else 'b' if word.startswith('be') else 'c'
        low = low[m.end():]
    m = re.match(r'^(?:(\d{1,2})\s+)?(?:([a-z]{3})[a-z]*\.?\s+)?(\d{4})$', low)
    if not m:
        return {'raw': t, 'bad': True}
    day, mon, year = m.groups()
    out = {'y': int(year), 'q': q, 't': t}
    if mon:
        if mon not in MONTHS:
            return {'raw': t, 'bad': True}
        out['m'] = MONTHS[mon]
        if day:
            out['d'] = int(day)
    elif day:
        return {'raw': t, 'bad': True}
    return out


# ---- Star signs -------------------------------------------------------------------------------------------
# Sun sign and Moon sign for everyone with a full birth date, worked out from where the Sun and Moon really
# were (tropical zodiac), not from a table of dates. No birth times are recorded, so:
#   * a sign is given as certain only if it holds for the whole of that day wherever the person was born;
#     otherwise both possible signs are kept (the Moon changes sign about every two and a half days);
#   * a rising sign cannot be worked out at all (it changes every two hours) and is never guessed.
# England and its American colonies used the old (Julian) calendar until September 1752, so earlier dates
# there are read as old-style dates; such people get os = 1. A date marked "about" gets no signs.
import math
OLD_STYLE_UNTIL = {'England': (1752, 9, 14), 'United States': (1752, 9, 14), 'Ireland': (1752, 9, 14), 'Canada': (1752, 9, 14)}
NORTH_AMERICA = ('United States', 'Canada')


def julian_day(y, m, d, old_style):
    if m <= 2:
        y, m = y - 1, m + 12
    b = 0 if old_style else 2 - y // 100 + y // 400
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5


def sun_longitude(jd):
    t = (jd - 2451545.0) / 36525.0
    l0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    m = math.radians(357.52911 + 35999.05029 * t - 0.0001537 * t * t)
    c = ((1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(m) + (0.019993 - 0.000101 * t) * math.sin(2 * m)
         + 0.000289 * math.sin(3 * m))
    return (l0 + c) % 360


def moon_longitude(jd):
    t = (jd - 2451545.0) / 36525.0
    lp = 218.3164477 + 481267.88123421 * t
    d = math.radians(297.8501921 + 445267.1114034 * t)
    m = math.radians(357.5291092 + 35999.0502909 * t)
    mp = math.radians(134.9633964 + 477198.8675055 * t)
    f = math.radians(93.2720950 + 483202.0175233 * t)
    terms = ((6.288774, mp), (1.274027, 2 * d - mp), (0.658314, 2 * d), (0.213618, 2 * mp), (-0.185116, m),
             (-0.114332, 2 * f), (0.058793, 2 * d - 2 * mp), (0.057066, 2 * d - m - mp), (0.053322, 2 * d + mp),
             (0.045758, 2 * d - m), (-0.040923, m - mp), (-0.034720, d), (-0.030383, m + mp),
             (0.015327, 2 * d - 2 * f), (-0.012528, mp + 2 * f), (0.010980, mp - 2 * f), (0.010675, 4 * d - mp),
             (0.010034, 3 * mp), (0.008548, 4 * d - 2 * mp), (-0.007888, 2 * d + m - mp), (-0.006766, 2 * d + m),
             (-0.005163, d - mp), (0.004987, d + m), (0.004036, 2 * d - m + mp))
    return (lp + sum(a * math.sin(x) for a, x in terms)) % 360


def star_signs(b, country):
    """[sun, moon, old_style]; each sign is 0-11 (Aries first) or a pair when the day could be either."""
    if not b or b.get('q') or 'm' not in b or 'd' not in b:
        return None
    lim = OLD_STYLE_UNTIL.get(country)
    old = bool(lim and (b['y'], b['m'], b['d']) < lim) or b['y'] < 1582
    jd = julian_day(b['y'], b['m'], b['d'], old)
    # the hours of Universal Time that this calendar day could cover, anywhere the family lived on that side of the ocean
    lo, hi = (4.5, 32.5) if country in NORTH_AMERICA else (-3.5, 24.5)
    out = []
    for fn in (sun_longitude, moon_longitude):
        a, z = int(fn(jd + lo / 24) // 30), int(fn(jd + hi / 24) // 30)
        out.append(a if a == z else [a, z])
    return out + [1 if old else 0]


def load_ancestors(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'const\s+ANCESTORS\s*=\s*', s)
    if not m:
        sys.exit('ANCESTORS not found in ' + path)
    data, _ = json.JSONDecoder().raw_decode(s[m.end():])
    return data


RANK = {'': 0, 'probable': 1, 'working theory': 2, 'educated guess': 2}
RANK_WORD = ['', 'probable', 'unproven']


def chain_ratings(anc):
    """Weakest link between each person and the centre, best path per person ID."""
    by_ahn = {int(a['ahn']): a for a in anc.values()}
    best = {}
    for ahn, a in by_ahn.items():
        worst, n = 0, ahn // 2
        while n >= 1:
            child = by_ahn.get(n)
            if child is None:
                worst = 2
                break
            key = (child.get('uncertainty') or '').strip().lower()
            if key not in RANK:
                sys.exit('Unknown rating "%s" on %s' % (child.get('uncertainty'), child.get('pid')))
            worst = max(worst, RANK[key])
            n //= 2
        pid = a.get('pid') or ''
        best[pid] = min(best.get(pid, 9), worst)
    return best


# ---- Crossings -------------------------------------------------------------

# Ports for a move, by the StoryMap's CROSSINGS entry for that line.
#   'doc'      the record names this move's own port(s); the StoryMap's note is shown.
#   'probable' no record for this move itself; the owner allows strong theories,
#              shown fainter and labelled. The sentence is ours, so keep it to
#              what the StoryMap note supports.
PORTS_FOR_MOVE = {
    # move id: (the StoryMap crossing it follows, how sure, a sentence of its own or '' to use the crossing's note)
    'M34': ('berg|Zbytovsky|25', 'doc', ''),
    'M35': ('berg|Zbytovsky|25', 'doc', ''),
    'GEO-M01': ('georgeson|Georgeson|13', 'doc', ''),
    'M01': ('georgeson|NewEngland|1', 'doc', ''),
    'ROS-M01': ('rosenow|Rosenow|40', 'doc', ''),
    'ROS-M03': ('rosenow|Rosenow|40', 'doc', ''),
    'M13': ('rosenow|Rosenow|40', 'probable',
            'Probably Bremen to New York, the way other Rosenows sailed in 1923 and 1925. His own passenger list is not yet found.'),
    'RAI-M02': ('rosenow|RaimannGroup|40', 'doc', ''),
    'M15': ('rosenow|RaimannGroup|40', 'probable',
            'Probably Hamburg to New York, the way Wilhelmine and Georg Dörfert sailed in October 1925. Her own passenger list is not yet found.'),
    'M39': ('hiam|WunderGroup|58', 'doc', ''),
    'M20': ('hiam|Lee|51', 'perhaps',
            'Perhaps Le Havre to New York: a passenger list of 22 August 1845 may be this family. Held until the Nes register settles the year.'),
    # no record yet: these follow the usual route of their time, as the StoryMap draws it
    'M16': ('hiam|Hiam|52', 'probable', ''),
    'HIAM-M03': ('hiam|Hiam|52', 'probable', ''),
    'M24': ('hiam|Moldrem|52', 'probable', ''),
    'M10': ('georgeson|DaileyGroup|11', 'probable', ''),
    'DAIL-M11': ('georgeson|DaileyGroup|12', 'probable', ''),
    'DAIL-M12': ('georgeson|DaileyGroup|12', 'probable', ''),
    'BERG-M01': ('berg|Berg|27', 'probable', ''),
    'M31': ('berg|Berg|27', 'probable', ''),
    'M32': ('berg|Aronson|27', 'probable', ''),
    'M33': ('berg|Aronson|27', 'probable', ''),
    'BERG-M02': ('berg|Aronson|27', 'probable', ''),
}


# The ship drawn for each crossing, and the line about it in the story.
#   kind: which drawing (see the symbols in discoveries.html)
#   named: True when a record names the ship; otherwise the line is an educated guess
#          (the owner allows these) and must read as one: "probably", "perhaps".
SHIPS = {
    'DAIL-M04': ('1600', False, 'Probably a small merchant ship, the kind that carried the Puritan migration to New England.'),
    'DAIL-M02': ('1600', False, 'Probably a small merchant ship, the kind that carried the Puritan migration to New England.'),
    'M01': ('1600', True, 'The Susan and Ellen, named in the family\'s records.'),
    'M20': ('brig', False, 'Probably a small brig: the Norwegian emigrant vessels of the 1840s were mostly small ships.'),
    'M10': ('bark', False, 'Probably a bark, the three-masted workhorse of the famine years.'),
    'M16': ('bark', False, 'Probably a bark; Norwegian emigrant ships were growing larger through the 1850s.'),
    'HIAM-M03': ('sail', False, 'Probably a full-rigged ship or a bark, as most Norwegian emigrant ships were by the 1860s.'),
    'DAIL-M11': ('sail', False, 'Probably a full-rigged sailing packet out of Liverpool, still the usual way across in the 1850s.'),
    'DAIL-M12': ('bark', False, 'Probably still under sail: steam did not overtake sail in the emigrant trade until later in the 1860s.'),
    # First leg documented 3 Dec 2026 (claude/georgsen-1863-hamburg-passenger-list.md); the ocean ship is still unknown.
    'GEO-M01': ('steam', False, 'The first leg is on record: the English steamship Best Bower left Hamburg on 23 May 1863 for Leith, and the family crossed Scotland to Glasgow. The ocean ship from Glasgow is not known. It was perhaps a steamer too, since the agent booked the whole journey as one passage.'),
    'GEO-M04': ('steam', False, 'Perhaps an early steamer: sail and steam shared the emigrant trade in 1864.'),
    'M12': ('steam', False, 'Probably a steamer from Bremen or Hamburg, as steam took over the German emigrant trade.'),
    'GEO-M06': ('steamb', False, 'Probably a steamship by way of England: sailing ships had left the main routes by 1873.'),
    'ZBYT-M03': ('steam', False, 'Probably a steamer from Bremen or Hamburg.'),
    'M34': ('steam', False, 'Probably one of the Hamburg line\'s steamers: the passenger list gives the port and the date.'),
    'M35': ('steam', False, 'Probably one of the Hamburg line\'s steamers: the passenger list gives the port and the date.'),
    'M24': ('steamb', False, 'Probably a steamship by way of England: the last emigrant sailing ships left Norway for Quebec in 1874.'),
    'ZBYT-M01': ('steam', False, 'Probably a steamer from Bremen or Hamburg.'),
    'ZBYT-M02': ('steamb', False, 'Probably a steamer from Bremen or Hamburg.'),
    'BERG-M01': ('steamb', False, 'Probably a steamship by way of Gothenburg and England, the usual Swedish route.'),
    'M31': ('steam2', False, 'Probably a mail steamer by way of Gothenburg and England.'),
    'M32': ('steam2', False, 'Probably a mail steamer by way of Gothenburg and England.'),
    'M33': ('steam2', False, 'Probably a mail steamer by way of Gothenburg and England.'),
    'BERG-M02': ('steam2', False, 'Probably a mail steamer by way of Gothenburg and England.'),
    'M39': ('liner1', True, 'The Lake Michigan, named in the record of their arrival at Quebec on 13 August 1909.'),
    'M13': ('liner', False, 'Probably a liner from Bremen, the way other Rosenows sailed. His own passenger list is not yet found.'),
    'ROS-M01': ('liner', False, 'A liner from Bremen in October 1923; the ship\'s name is not recorded here yet.'),
    'ROS-M02': ('liner1', False, 'Probably a liner from Bremen, the way other Rosenows sailed.'),
    'M15': ('liner3', False, 'Probably the SS Resolute, with Wilhelmine and Georg Dörfert. Her own passenger list is not yet found.'),
    'RAI-M02': ('liner3', True, 'The SS Resolute, Hamburg to New York, arriving on 16 October 1925.'),
    'ROS-M03': ('liner', True, 'The SS George Washington, Bremen to New York, arriving on 18 May 1925.'),
}


def era_ship(year):
    return '1600' if year < 1700 else 'sail' if year < 1870 else 'steam' if year < 1885 else 'steam2' if year < 1900 else 'liner'


def js_literal(src, name):
    """Read a JavaScript object or array literal from a page, by way of node."""
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', src)
    if not m:
        sys.exit(name + ' not found in storymap.html')
    i = j = m.end()
    opener = src[i]
    closer = {'[': ']', '{': '}'}[opener]
    depth, quote = 0, None
    while True:
        ch = src[j]
        if quote:
            if ch == '\\':
                j += 1
            elif ch == quote:
                quote = None
        elif ch in '\'"`':
            quote = ch
        elif ch == '/' and src[j + 1] == '/':
            j = src.index('\n', j)
        elif ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                break
        j += 1
    run = subprocess.run(
        ['node', '-e', 'console.log(JSON.stringify(eval("(" + require("fs").readFileSync(0, "utf8") + ")")))'],
        input=src[i:j + 1], capture_output=True, text=True)
    if run.returncode:
        sys.exit('node could not read %s: %s' % (name, run.stderr[:300]))
    return json.loads(run.stdout)


def name_tokens(text):
    t = unicodedata.normalize('NFKD', text or '').encode('ascii', 'ignore').decode().lower()
    return set(w for w in re.findall(r'[a-z]+', t) if len(w) > 2)


def sea_route(eu, am, dep, arr, via, ports, exits, approaches):
    """The course the StoryMap's seaRouteFor() draws, as [lat, lng] points. dep is a key of the StoryMap's EU_PATHS."""
    pts = [eu]
    northern = not dep and eu[0] > 57.5
    path = exits.get(dep) if dep else None
    if path:
        pts.extend([p[0], p[1]] for p in path['pts'])
        northern = bool(path.get('north'))
    elif northern:
        pts.extend([[59.7, -1.8], [57.8, -12]])
    elif eu[1] < -5.5 and eu[0] > 51:
        pts.append([51.2, -11])
    else:
        pts.append([49.5, -8])
    pts.append([53.5, -30] if northern else [49.5, -30])
    pts.append([47.8, -45])
    if arr:
        pts.extend(approaches[arr])
        pts.append(ports[arr])
    else:
        pts.append([44.3, -56])
    pts.extend(via or [])
    pts.append(am)
    return pts


def load_crossings(path, anc, people_ids):
    src = open(path, encoding='utf8').read()
    moves = js_literal(src, 'ALL_MIGRATIONS')
    a = src.index('    const PORTS = {')
    b = src.index('    // Round each corner a little', a)
    run = subprocess.run(['node', '-e', 'const block = require("fs").readFileSync(0, "utf8"); console.log(JSON.stringify(eval("(function(){" + block + "; return { cross: CROSSINGS, ports: PORTS, approaches: PORT_APPROACH, eu: EU_PATHS }; })()")))'],
                         input=src[a:b], capture_output=True, text=True)
    if run.returncode:
        sys.exit('node could not read the sea-route tables in storymap.html: ' + run.stderr[:300])
    sea = json.loads(run.stdout)
    cross, ports, approaches, exits = sea['cross'], sea['ports'], sea['approaches'], sea['eu']
    land = json.load(open('tools/discoveries_land.json', encoding='utf8'))

    def xy(p):
        return [round((p[1] - land['lng0']) * land['k'], 1), round(land['lat1'] - p[0], 1)]

    atl = [m for m in moves if m.get('branch') in BRANCHES and m['fLng'] > -30 and m['tLng'] < -30]
    ids = set(m['id'] for m in atl)
    for mid, (key, _, _) in PORTS_FOR_MOVE.items():
        if mid not in ids:
            sys.exit('PORTS_FOR_MOVE names move %s, which is no longer an Atlantic move on the StoryMap' % mid)
        if key not in cross:
            sys.exit('PORTS_FOR_MOVE names crossing %s, which is no longer in the StoryMap' % key)

    # Each Wheel emigrant goes with the one move that names them best, in the same branch and years.
    emig = {}
    for a in anc.values():
        if a.get('pid') in people_ids and a.get('emigrationYear'):
            emig[a['pid']] = a
    pairs, unmatched = {}, []
    for pid, a in sorted(emig.items()):
        given = name_tokens((a.get('given') or '').split()[0] if a.get('given') else '')
        sur = name_tokens(a.get('surname')) | name_tokens(a.get('otherNames'))
        best = None
        for m in atl:
            if m['branch'] != (a.get('branch') or '').lower():
                continue
            if not (m['yL'] - 1 <= a['emigrationYear'] <= m['yA'] + 1):
                continue
            who = name_tokens(m['who'])
            score = (1 if given & who else 0) + (1 if sur & who else 0)
            if not score:
                continue
            rank = (score, -abs(m['yL'] - a['emigrationYear']))
            if best is None or rank > best[0]:
                best = (rank, m['id'], score)
        if best:
            pairs.setdefault(best[1], []).append((pid, a['name'], best[2]))
        else:
            unmatched.append('%s %s (%s)' % (pid, a['name'], a['emigrationYear']))

    out, no_ship = [], []
    for mid in SHIPS:
        if mid not in ids:
            sys.exit('SHIPS names move %s, which is no longer an Atlantic move on the StoryMap' % mid)
    for m in sorted(atl, key=lambda z: (z['yL'], z['yA'], z['id'])):
        c = {'id': m['id'], 'b': m['branch'], 'who': m['who'], 'from': m['from'], 'to': m['to'],
             'yL': m['yL'], 'yA': m['yA'], 'note': m.get('storyNote') or ''}
        if m.get('st') != 'solid':
            c['st'] = (m.get('statusLabel') or 'Probable').capitalize()
        dep = arr = None
        via = None
        if m['id'] in PORTS_FOR_MOVE:
            key, kind, sentence = PORTS_FOR_MOVE[m['id']]
            info = cross[key]
            usual = info.get('usual') or {}
            dep = info.get('depPath') or info.get('dep') or usual.get('eu')
            arr, via = info.get('arr') or usual.get('arr'), info.get('via')
            c['pk'] = kind
            c['pt'] = sentence or info.get('note', '')
        if abs(m['tLat'] - (ports.get(arr) or [0, 0])[0]) < 0.3 and abs(m['tLng'] - (ports.get(arr) or [0, 0])[1]) < 0.3:
            via = None   # the move ends at the port itself
        line = sea_route([m['fLat'], m['fLng']], [m['tLat'], m['tLng']], dep, arr, via, ports, exits, approaches)
        c['path'] = [xy(p) for p in line]
        c['dots'] = [xy(ports[x]) for x in ((info.get('dep') if m['id'] in PORTS_FOR_MOVE else None) or dep, arr) if x and x in ports]
        c['ppl'] = [pid for pid, _, _ in pairs.get(m['id'], [])]
        if m['id'] in SHIPS:
            kind, named, line = SHIPS[m['id']]
            c['ship'] = {'k': kind, 't': line}
            if named:
                c['ship']['n'] = 1
        else:
            c['ship'] = {'k': era_ship(m['yL']), 't': ''}
            no_ship.append('%s %s (%s)' % (m['id'], m['who'], m['yL']))
        out.append(c)
    report = []
    if no_ship:
        report.append('  NEW crossings with no ship line yet (drawn by era; add them to SHIPS): ' + '; '.join(no_ship))
    for m in sorted(atl, key=lambda z: z['yL']):
        for pid, name, score in pairs.get(m['id'], []):
            report.append('  %s %s  ->  %s %s (%s)%s' % (pid, name, m['id'], m['who'], m['yL'],
                                                     '' if score == 2 else '   [one name only]'))
    return out, {'w': land['w'], 'h': land['h'], 'd': land['d'], 'lng0': land['lng0'], 'lat1': land['lat1'], 'k': land['k']}, report, unmatched


# DRAFT topics for "Sort the shelf: By topic" on the Bookshelf. One topic per story, by story title.
# These are the Discoveries chat's first guess (2 Dec 2026), not yet approved by the owner. The right home for them
# is a "Topic" column on the Family Lore tab of the Master Sheet, carried through the StoryMap like everything else;
# when that column exists, read it from the StoryMap and delete this table. A story not listed gets "Not sorted yet".
STORY_TOPICS = {
    'War and soldiers': [
        "Lancaster burns",
        "The sawmill captive",
        "Joab marches for Fort William Henry",
        "Colonel Joab's Rangers",
        "Home from Yorktown",
        "Lucian at Andersonville",
        "Richard at the Somme",
        "Home through Newport News",
        "Levi of the cavalry",
        "The Old Man's Draft",
    ],
    'On the move': [
        "Ashore from the Susan and Ellen",
        "The colony called Zimmermann",
        "The widow goes north",
        "The journeyman tinsmith",
        "The sermon book",
        "Sixteen and leaving Nysted",
        "Gold fever",
        "The Dakota detour",
        "Born on the way",
        "The door opens",
        "Sixty-one and starting over",
        "Farming alone in Alberta",
    ],
    'Weddings': [
        "Two families, tied twice",
        "Married in the cathedral",
        "Two valleys, one wedding",
        "The first waltz at 88",
        "The girl next door",
        "A wedding on her birthday",
        "Kept so quiet",
        "A wife and an office",
        "A third wedding at Eureka",
        "Two sisters, two brothers",
    ],
    'Home and land': [
        "The house Deacon John built",
        "The forty foot barn",
        "The first framed house on the Common",
        "Brothers next door",
        "Land in her own name",
        "The neighbors next door",
        "A new porch, then America",
        "The widow's patent",
        "Three spellings and a lost farm",
        "Ninety on Roosevelt Avenue",
        "The sawmill on Battle Creek",
        "Hoisington Bros.",
    ],
    'Children': [
        "Baptized in her mother's name",
        "Raised by another couple",
        "A name kept",
        "The last report card",
        "7:30 on a Sunday morning",
        "Jenny's father",
        "Eleven children, all living",
        "Twelve at Belle River",
        "Eleven children, nine living",
        "The potato race",
    ],
    'Goodbyes': [
        "Ninety-eight winters at Høyum",
        "A mother and son, one week",
        "Lost at sea",
        "Antonia's last service",
        "The Canadian mystery",
        "\"Waupaca Farmer Dies, Age of 108\"",
        "Brought home to Waupaca",
        "On her birthday",
    ],
    'In the records': [
        "Joseph's say in the matter",
        "One pewter platter",
        "\"Zacheus, a cripple\"",
        "A great story-teller",
        "From Gol to Wisconsin",
        "A letter never collected",
        "\"A Sneak Thief\"",
        "Born in McLeod County",
        "\"George Hiam has bought a team of mules\"",
        "A banker and a milkman",
        "The Z stood for Zbytovsky",
        "Sworn to, 46 years later",
        "The obituary that tied it together",
        "First prize for cut flowers",
        "The liveliest corpse",
        "The balloon that came back",
    ],
}
TOPIC_OF = {t: k for k, v in STORY_TOPICS.items() for t in v}

# "Surprise me" on the Bookshelf draws only from these, the most surprising or moving stories (draft picks by the
# Discoveries chat, 3 Dec 2026, for the owner to edit). Picked for drama, oddity, humour, mystery or a turn of fate,
# and mostly ones with a picture. Each becomes st: 1 on its story. If a branch has fewer than 3, Surprise me uses all of it.
STORY_STARS = [
    'One pewter platter', 'The house Deacon John built', 'The sawmill captive', 'A great story-teller',
    'The forty foot barn', "Colonel Joab's Rangers", 'Lost at sea', 'Lucian at Andersonville', 'Gold fever',
    '"A Sneak Thief"', 'The first waltz at 88', '"George Hiam has bought a team of mules"', 'Born on the way',
    "Jenny's father", 'Richard at the Somme', 'Sixty-one and starting over', '"Waupaca Farmer Dies, Age of 108"',
    'The Z stood for Zbytovsky', "The Old Man's Draft", 'On her birthday',
    'The liveliest corpse',
    'A wife and an office',
]


# A fun fact drawn from a family story: (number, the words after it, word above the number, is it a year).
# Each one says only what the story itself says. The page adds a link to the book.
STORY_FACTS = {
    'One pewter platter': (1, 'pewter platter, left in a will of 1617, is the line that proves who Mary White\'s parents were.', '', False),
    "Joseph's say in the matter": (2, 'of three people had to agree before Robert White\'s unmarried daughters could marry and keep their full portion. Joseph Loomis was one of the three.', '', False),
    'Ashore from the Susan and Ellen': (21, 'acres for a home lot: what Joseph Loomis was granted at Windsor the year after he came ashore.', '', False),
    'The house Deacon John built': (1688, 'is when Deacon John Loomis built the Loomis Homestead, one of the oldest houses in New England.', '', True),
    'The sawmill captive': (1, 'sawmill won Thomas Sawyer Jr. his freedom, after raiders carried him to Canada in 1705.', '', False),
    'A great story-teller': (100, 'years later, Southington still answered a tall tale with \u201cO, that is one of old Horsington\u2019s stories.\u201d', 'more than', False),
    'The forty foot barn': (40, 'feet of barn: Joab Hoisington\'s was claimed as the first framed building in Woodstock, and it stood a little over a hundred years.', '', False),
    'Ninety-eight winters at H\u00f8yum': (98, 'years: the age given for Peder Thorsen H\u00f8yum in 1744, in the oldest proven record on the Hiam line.', '', False),
    'The colony called Zimmermann': (1, 'on the first list of settlers was Georg Henrich Zimmermann\'s. He was mayor of the Volga colony, which was itself first called Zimmermann.', 'family no.', False),
    'Two families, tied twice': (2, 'weddings bound the same two families: Agathe and Christopher, and then, eight years later, her brother and his sister.', '', False),
    'The journeyman tinsmith': (125, 'miles from home: Franti\u0161ek Raimann probably arrived in Radnice as a travelling journeyman tinsmith, and stayed to marry.', 'about', False),
    'Land in her own name': (125, 'years of home ground followed the land patent Eleuthera Dain took out in her own name in 1855.', '', False),
    'The neighbors next door': (2, 'censuses in a row, 1860 and 1870, found the Lees and the Hiams living next door to each other.', '', False),
    'Sixteen and leaving Nysted': (16, 'was Kirsten Rasmussen\'s age when she registered to emigrate in April 1873.', '', False),
    'Gold fever': (1880, 'found Isaac Earl and Margaret Hoisington mining for gold at Rockerville in the Black Hills.', '', True),
    'Brothers next door': (1790, 'brought the first federal census, which found Isaac Hoisington living next door to his brother Bliss.', '', True),
    'The last report card': (13, 'was Wilhelmine\'s age when her last report card from the Radnice girls\' school came home, signed by her father.', '', False),
    'The sermon book': (1867, 'is the year Friedrich Wilhelm Rosenow signed his sermon book at Prenzlau and sailed for America as a widower.', '', True),
    "Jenny's father": (1909, 'is the year Jenny was born in her mother\'s apartment. The family story says her father was a Polish nobleman; it is a story, not proven.', '', True),
    'The first waltz at 88': (88, 'was John Yorkson\'s age when he danced the first waltz at his 60th wedding anniversary.', '', False),
    '"George Hiam has bought a team of mules"': (1, 'team of mules made the newspaper: The Fargo Forum reported George Hiam\'s purchase on 19 March 1907.', '', False),
    'Born on the way': (4, 'children left Hussenbach with Henry and Marie Wunder in 1909, and one more was born on the way: Katherine.', '', False),
    'Eleven children, all living': (11, 'children for Kirsten Georgson in the 1910 census, and all eleven were living.', '', False),
    'Twelve at Belle River': (12, 'children grew up on Julius and Maria Jung\'s 40-acre farm, and in 1910 all twelve were living.', '', False),
    "Antonia's last service": (36, 'days apart: the sailing date in Antonia Zbytovsky\'s obituary and the one on the Hamburg passenger list. The newspaper was probably working from memory.', '', False),
    'Levi of the cavalry': (2, 'cavalry troops for Levi Hoisington: Troop M of the 4th U.S. Cavalry and Troop E of the 3rd U.S. Volunteer Cavalry.', '', False),
    'The door opens': (56, 'years after Friedrich Wilhelm Rosenow left Prussia, his German grandchildren followed him to America.', '', False),
    'Sixty-one and starting over': (61, 'was Ernst Rosenow\'s age when he landed in New York in 1925 to start over.', '', False),
    'A wedding on her birthday': (19, 'candles and a wedding: Jenny Raymann married Walter Rosenow on her 19th birthday, 30 June 1928.', '', False),
    'A banker and a milkman': (2, 'witnesses when Wilhelmine became a citizen in 1933: a Czech banker and a Czech milkman.', '', False),
    'Three spellings and a lost farm': (3, 'spellings of one name on one farm: Georgsen, Yorkson and Georgeson.', '', False),
    'The Z stood for Zbytovsky': (1936, 'is when Frank Zbytovsky\'s youngest brother married as James Z. Marsh. The Z stood for Zbytovsky.', '', True),
    "The Old Man's Draft": (53, 'was Frank Zbytovsky\'s age when he had to register for the 1942 \u201cOld Man\u2019s Draft\u201d.', '', False),
    'Ninety on Roosevelt Avenue': (90, 'candles for Kate Georgson in 1946, in the house her son-in-law built.', '', False),
    'Sworn to, 46 years later': (46, 'years late: in 1941 Louie Georgson swore to his sister Cassie\'s 1895 birth, because she had no birth certificate.', '', False),
    'A wife and an office': (75, "was Nelson Neal's age, by the paper's count, when he married the widowed Margaret Hoisington on Christmas Eve 1896.", '', False),
    'Eleven children, nine living': (9, "of Margaret Hoisington's eleven children were living in 1900.", '', False),
    'Kept so quiet': (15, 'was Ella Hoisington\'s age when she married Joseph Bobier in 1884, in a wedding "kept so quiet" the paper heard of it late.', 'about', False),
    'First prize for cut flowers': (7, 'months after Isaac died, Margaret Hoisington took first prize for her cut flowers at the 1888 county fair.', '', False),
    'The liveliest corpse': (1, 'month after the papers reported him dead, Nelson Neal walked into Custer on business: "the liveliest corpse we ever saw."', '', False),
    'Two sisters, two brothers': (4, 'grandparents in common: the children of two Dailey sisters who very likely married two Georgeson brothers would be double first cousins.', '', False),
    'The potato race': (6, "points each for Amelia Wunder and Sarah Stroh, tied for the top score among Ransom County's one-room schools at the 1925 field day.", '', False),
    'The balloon that came back': (3, 'of the last eleven cosmic-ray research balloons sent up in summer 1952 had come back. Clifford Hiam of Lisbon found one of them.', '', False),
}


def load_stories(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'const\s+FAMILY_LORE\s*=\s*', s)
    if not m:
        sys.exit('FAMILY_LORE not found in ' + path)
    data, _ = json.JSONDecoder().raw_decode(s[m.end():])
    md = re.search(r'const\s+DOCS\s*=\s*', s)
    docs, _ = json.JSONDecoder().raw_decode(s[md.end():]) if md else ([], 0)
    by_file = dict((d.get('f'), d) for d in docs if not d.get('x'))
    out, missing = [], []
    for x in data:
        if x.get('b') not in BRANCHES:
            continue
        st = {'y': x.get('year'), 't': x.get('title') or '', 'pl': x.get('mp') or x.get('place') or '',
              'b': x['b'], 'd': x.get('desc') or ''}
        if x.get('who'):
            st['who'] = [w for w in x['who'] if w]
        pics = [f for f in [x.get('f')] + [(m_.get('f') if isinstance(m_, dict) else m_) for m_ in (x.get('more') or [])] if f]
        for f in pics:
            if not os.path.exists(f):
                missing.append('%s: picture %s is not in the repo, left off' % (st['t'], f))
        pics = [f for f in pics if os.path.exists(f)]
        if pics:
            # What the site's document viewer shows for each picture: title, kind and date,
            # caption, source line, transcript and the people in it (all from the StoryMap's DOCS).
            st['f'] = []
            for f in pics:
                d = by_file.get(f) or {}
                pic = {'f': f, 't': d.get('t') or st['t'], 'k': d.get('k') or '',
                       'kd': d.get('kd') if d.get('kd') is not None else (d.get('y') or ''), 'c': d.get('c') or ''}
                src = d.get('sx') if d.get('sx') is not None else ('Source: ' + d['s'] if d.get('s') else '')
                if src:
                    pic['sx'] = src
                if d.get('tx'):
                    pic['tx'] = d['tx']
                if d.get('pp'):
                    pic['pp'] = d['pp']
                if d.get('sh'):
                    pic['sh'] = 1
                if f not in by_file:
                    missing.append('%s: picture %s has no entry in the StoryMap documents, shown without caption or source' % (st['t'], f))
                st['f'].append(pic)
        out.append(st)
    out.sort(key=lambda z: (z['y'] or 0, z['t']))
    titles = set(z['t'] for z in out)
    for t in STORY_FACTS:
        if t not in titles:
            missing.append('STORY_FACTS names "%s", which is no longer a story on the StoryMap; its fact is left out' % t)
    for t in TOPIC_OF:
        if t not in titles:
            missing.append('STORY_TOPICS names "%s", which is no longer a story on the StoryMap' % t)
    for t in STORY_STARS:
        if t not in titles:
            missing.append('STORY_STARS names "%s", which is no longer a story on the StoryMap' % t)
    for z in out:
        z['tp'] = TOPIC_OF.get(z['t'], 'Not sorted yet')
        if z['t'] in STORY_STARS:
            z['st'] = 1
        if z['t'] in STORY_FACTS:
            n, words, pre, year = STORY_FACTS[z['t']]
            z['fact'] = {'n': n, 't': words}
            if pre:
                z['fact']['pre'] = pre
            if year:
                z['fact']['year'] = 1
    return out, missing


# ---- Countries: educated guesses for people the Wheel has no country for -----

EUROPE_WORDS = [('Norway', ['Norway', 'Vestland', 'Luster', 'Buskerud', 'Hallingdal']), ('England', ['England', 'Essex', 'Oxfordshire']),
                ('Denmark', ['Denmark', 'Lolland', 'Falster']), ('Sweden', ['Sweden', 'Värmland']),
                ('Germany', ['Germany', 'Prussia', 'Brandenburg']), ('Ireland', ['Ireland'])]


def guess_countries(anc):
    """Give a country to people the Wheel leaves as Unknown, from their own family, and say why.

    The owner allows educated guesses when they are labelled. Rules, applied over and over until nothing changes:
      1. they died in a place in Europe, so they lived there;
      2. their husband or wife and their child have the same country;
      3. their child's country is in Europe (the child was born there, so the parent lived there);
      4. both their parents have the same country.
    A child in the United States proves nothing about an immigrant parent, so that alone is never used.
    Returns {person ID: (country, reason)}.
    """
    by = dict((int(a['ahn']), a) for a in anc.values())
    known = {}
    for n, a in by.items():
        c = a.get('country') or ''
        if c and c != 'Unknown':
            known[n] = c
    guess = {}
    europe = set(k for k, _ in EUROPE_WORDS) | {'Czech Republic/Bohemia/Moravia', 'Russia/Volga'}
    changed = True
    while changed:
        changed = False
        for n, a in sorted(by.items()):
            if n in known or a.get('private'):
                continue
            c = lambda m: known.get(m)
            spouse, child, pa, ma = (n + 1 if n % 2 == 0 else n - 1), n // 2, 2 * n, 2 * n + 1
            got = None
            death = a.get('deathPlace') or ''
            for country, words in EUROPE_WORDS:
                if any(w in death for w in words):
                    got = (country, 'died there')
                    break
            if not got and c(spouse) and c(spouse) == c(child):
                got = (c(child), 'the same as their husband or wife and their child')
            if not got and c(child) in europe:
                got = (c(child), 'their child was born there')
            if not got and c(pa) and c(pa) == c(ma):
                got = (c(pa), 'the same as both parents')
            if got:
                known[n] = got[0]
                guess[a.get('pid')] = got
                changed = True
    return guess


# ---- Miles travelled -------------------------------------------------------------------------------------
# Every move the StoryMap draws, with its distance as the crow flies (great circle, miles). The sea route was
# longer, so the chart says "at least". [branch, year left, miles, from, to, who, dashed]
def load_moves(path):
    src = open(path, encoding='utf8').read()
    out = []
    for m in js_literal(src, 'ALL_MIGRATIONS'):
        if m.get('branch') not in BRANCHES or not m.get('yL'):
            continue
        la1, lo1, la2, lo2 = map(math.radians, (m['fLat'], m['fLng'], m['tLat'], m['tLng']))
        h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
        mi = round(2 * 3958.8 * math.asin(math.sqrt(h)))
        out.append([m['branch'], int(m['yL']), mi, m.get('from') or '', m.get('to') or '', m.get('who') or '', 1 if m.get('st') == 'dashed' else 0])
    out.sort(key=lambda r: r[1])
    return out


# ---- Subway map --------------------------------------------------------------------------------------------
# Each family line on the StoryMap (its ROUTES) is a subway line through its towns (ALL_ERAS), oldest first.
# Lines join where a wedding joined the families (JOINS, hand-kept: line, line it joins, the station on that line,
# the year, and the words shown). The branch lines meet at the end and run to one last stop, "The next generation":
# no living person is named (owner's privacy rule). Lane order top to bottom is SUBWAY_ORDER; the trunk of each
# branch sits next to the branch it meets.
SUBWAY_ORDER = ['georgeson|NewEngland', 'georgeson|Dain', 'georgeson|DaileyGroup', 'georgeson|Georgeson',
                'rosenow|Rosenow', 'rosenow|RaimannGroup', 'rosenow|MullerGroup',
                'hiam|WunderGroup', 'hiam|Moldrem', 'hiam|Lee', 'hiam|Hiam',
                'berg|Berg', 'berg|Aronson', 'berg|Zbytovsky', 'berg|JungGroup']
SUBWAY_TRUNK = {'georgeson': 'georgeson|Georgeson', 'rosenow': 'rosenow|Rosenow', 'hiam': 'hiam|Hiam', 'berg': 'berg|Berg'}
SUBWAY_MEET = [['georgeson', 'rosenow'], ['hiam', 'berg']]
JOINS = [
    # (line, joins this line, at its station (ALL_ERAS index), year or None, words)
    ('georgeson|NewEngland', 'georgeson|Dain', 12, 1878, 'James Addison Dain marries Mary Catherine Hoisington'),
    ('georgeson|Dain', 'georgeson|DaileyGroup', 12, 1905, 'Frank Dailey marries Lucy Dain'),
    ('georgeson|DaileyGroup', 'georgeson|Georgeson', 18, 1929, 'Clitus Georgeson marries Mary Dailey'),
    ('rosenow|MullerGroup', 'rosenow|Rosenow', 37, 1890, 'Ernst Rosenow marries Bertha Müller'),
    ('rosenow|RaimannGroup', 'rosenow|Rosenow', 40, 1928, 'Walter Rosenow marries Jenny Raymann'),
    ('hiam|Moldrem', 'hiam|Lee', 54, 1892, 'Tom Lee marries Agnes Moldrem'),
    ('hiam|Lee', 'hiam|Hiam', 57, 1909, 'George Hiam marries Thea Lee'),
    ('hiam|WunderGroup', 'hiam|Hiam', 57, 1929, 'Clifford Hiam marries Katherine Wunder'),
    ('berg|Aronson', 'berg|Berg', 27, None, 'Carl Justin Berg marries Anna Maria Aronson'),
    ('berg|JungGroup', 'berg|Zbytovsky', 27, 1912, 'Frank Zbytovsky marries Minnie Jung'),
    ('berg|Zbytovsky', 'berg|Berg', 27, 1937, 'Elmo Berg marries Emily Zbytovsky'),
]


def short_place(loc):
    t = re.split(r'[,;(]', loc)[0].strip()
    t = re.sub(r'^(Town|City) of ', '', t)
    return re.split(r' & | and ', t)[0].strip()


def load_subway(path):
    src = open(path, encoding='utf8').read()
    m = re.search(r'const\s+ROUTES\s*=\s*', src)
    routes, _ = json.JSONDecoder().raw_decode(src[m.end():])
    eras = js_literal(src, 'ALL_ERAS')
    labels = dict(re.findall(r"\{ key: '(\w+)', label: '([^']+)' \}", src))
    lines, used = [], set()
    for k in SUBWAY_ORDER:
        if k not in routes:
            sys.exit('Subway: route %s is not on the StoryMap any more; update SUBWAY_ORDER' % k)
        stops = sorted(((x['g'], x['y']) for x in routes[k]), key=lambda t: (t[1], t[0]))
        seen, clean = set(), []
        for g, y in stops:
            if g not in seen:
                seen.add(g); clean.append([g, y]); used.add(g)
        b, key = k.split('|')
        lines.append({'k': k, 'b': b, 'lab': labels.get(key, key), 'trunk': SUBWAY_TRUNK[b] == k, 'stops': clean})
    for r in sorted(set(routes) - set(SUBWAY_ORDER)):
        sys.exit('Subway: new StoryMap route %s; add it to SUBWAY_ORDER' % r)
    joins = []
    for f, t, g, y, words in JOINS:
        if not any(st[0] == g for ln in lines if ln['k'] == t for st in ln['stops']):
            sys.exit('Subway: join %s -> %s names station %s, which is not on %s' % (f, t, g, t))
        joins.append({'f': f, 't': t, 'g': g, 'y': y, 'w': words})
    st = {}
    for g in sorted(used):
        e = eras[g]
        st[g] = [short_place(e.get('loc') or ''), e.get('loc') or '', e.get('s'), e.get('e'), e.get('lines') or '', e.get('anc') or '']
    return {'st': st, 'ln': lines, 'jn': joins, 'meet': SUBWAY_MEET}


# ---- At your age ---------------------------------------------------------------------------------------
# What each ancestor did at what age, for the "At your age" chart: marriages, children in our line, crossings,
# citizenship, war service, land, milestones from the Calendar, and the family stories they are in.
# Births, baptisms, deaths and burials are left out on purpose (the owner wants the playful pages light on death).
# Each event: [age, kind, year, text, ref, about]. ref is a person ID (spouse or child) or a story index;
# about = 1 when the birth year is only an estimate. A spouse or child who is not on the public Wheel is not named.
CAL_KIND = {'Marriage': 'wed', 'Naturalization': 'citizen', 'Declaration of intention': 'citizen', 'Emigration': 'sea',
            'Immigration': 'sea', 'Military': 'war', 'Land': 'land', 'Milestone': 'mile'}


def life_events(people, anc, stories, cal_path='calendar-data.js'):
    byid = {p['id']: p for p in people}
    ev = {}

    def age_at(p, y, m=None, d=None):
        b = p.get('b')
        if not b or not y:
            return None
        a = y - b['y']
        if m and b.get('m') and (m, d or 1) < (b['m'], b.get('d') or 1):
            a -= 1
        return a if 0 <= a <= 110 else None

    def add(pid, y, kind, text, ref='', m=None, d=None):
        p = byid.get(pid)
        a = p and age_at(p, y, m, d)
        if a is None or (p.get('d') and y > p['d']['y']):   # a story told after their death is not something they did
            return
        lst = ev.setdefault(pid, [])
        if any(e[1] == kind and abs(e[2] - y) <= 1 for e in lst):
            return
        lst.append([a, kind, y, text, ref, 1 if p['b'].get('q') else 0])

    if os.path.exists(cal_path):
        src = open(cal_path, encoding='utf8').read()
        cal = json.loads(src[src.index('=') + 1:src.rindex(';')])
        for e in cal:
            kind = CAL_KIND.get(e.get('e'))
            if not kind:
                continue
            ids = [x[1] for x in e.get('p') or [] if len(x) > 1 and x[1]]
            for pid in ids:
                if kind == 'wed':
                    other = [x for x in ids if x != pid and x in byid]
                    add(pid, e['y'], 'wed', 'married ' + byid[other[0]]['n'] if other else 'married', other[0] if other else '', e.get('m'), e.get('d'))
                elif e.get('t'):
                    add(pid, e['y'], kind, e['t'].rstrip('.'), '', e.get('m'), e.get('d'))
    for p in people:
        if p.get('em'):
            add(p['id'], p['em'], 'sea', 'crossed the ocean')
    by_ahn = {int(a['ahn']): a for a in anc.values()}
    for n, a in by_ahn.items():
        child = by_ahn.get(n // 2) if n > 1 else None
        cp = child and byid.get(child.get('pid') or '')
        if cp and cp.get('b'):
            add(a.get('pid') or '', cp['b']['y'], 'child', 'had ' + cp['n'], cp['id'], cp['b'].get('m'), cp['b'].get('d'))
    for k, st in enumerate(stories):
        for pid in st.get('who') or []:
            if st.get('y'):
                add(pid, int(st['y']), 'story', st['t'], k)
    n = 0
    for pid, lst in ev.items():
        lst.sort()
        byid[pid]['ev'] = lst
        n += len(lst)
    return n


def main():
    dry = '--dry-run' in sys.argv
    this_year = datetime.date.today().year
    people, seen, skipped_living, bad_dates, private, guessed, still = [], set(), [], [], 0, [], []
    anc = load_ancestors('wheel.html')
    chain = chain_ratings(anc)
    cguess = guess_countries(anc)
    for a in anc.values():
        if a.get('private'):
            private += 1
            continue
        pid = a.get('pid') or ''
        if not pid or pid in seen:
            continue
        seen.add(pid)
        b, d = parse_date(a.get('birthDate')), parse_date(a.get('deathDate'))
        for label, v in (('birth', b), ('death', d)):
            if v and v.get('bad'):
                bad_dates.append('%s %s: %s date "%s" not understood, left blank' % (pid, a['name'], label, v['raw']))
        b = None if (b and b.get('bad')) else b
        d = None if (d and d.get('bad')) else d
        maybe_living = d is None and (
            (b is not None and b['y'] > this_year - LIVING_WINDOW) or (b is None and a.get('gen', 99) <= 3))
        if maybe_living:
            skipped_living.append('%s %s' % (pid, a['name']))
            continue
        branch = (a.get('branch') or '').lower()
        if branch not in BRANCHES:
            continue
        given = re.sub(r'["“”(][^"“”)]*["“”)]', ' ', a.get('given') or '').split()
        country = a.get('country') or ''
        p = {'id': pid, 'n': a['name'], 'f': given[0] if given else '', 's': a.get('sex') or '',
             'br': branch, 'g': a.get('gen'), 'c': '' if country == 'Unknown' else country,
             'u': RANK_WORD[chain[pid]]}
        if not p['c'] and pid in cguess:
            p['c'] = cguess[pid][0]
            p['cg'] = 1
            guessed.append('%s %s: %s (%s)' % (pid, a['name'], cguess[pid][0], cguess[pid][1]))
        elif not p['c']:
            still.append('%s %s' % (pid, a['name']))
        if b:
            p['b'] = b
            z = star_signs(b, p['c'])
            if z:
                p['z'] = z[:2]
                if z[2]:
                    p['os'] = 1
        if d:
            p['d'] = d
        if a.get('emigrationYear'):
            p['em'] = int(a['emigrationYear'])
        # Military: the war, and whether the record shows service (1) or only a draft card (0).
        # Entries that are only a note to go and look ("to check", "Possible") are left out.
        mil = []
        for m_ in a.get('military') or []:
            unit = (m_.get('unit') or '')
            if re.search(r'to check|Possible', unit):
                continue
            mil.append([m_.get('conflict') or '', 0 if re.search(r'Draft registration', unit) else 1])
        if mil:
            p['mil'] = mil
        people.append(p)

    people.sort(key=lambda p: p['id'])
    print('People written: %d (private on the Wheel and left out: %d)' % (len(people), private))
    print('Left out as possibly living: %s' % (', '.join(skipped_living) or 'nobody'))
    for line in bad_dates:
        print('  ' + line)
    print('With a birth year: %d; with a death year: %d; with both: %d' % (
        sum(1 for p in people if 'b' in p), sum(1 for p in people if 'd' in p),
        sum(1 for p in people if 'b' in p and 'd' in p)))
    zs = [p for p in people if 'z' in p]
    print('Star signs: %d people with a full birth date; Sun sign certain for %d, Moon sign certain for %d; read as old-style dates: %d' % (
        len(zs), sum(1 for p in zs if isinstance(p['z'][0], int)), sum(1 for p in zs if isinstance(p['z'][1], int)),
        sum(1 for p in zs if p.get('os'))))
    print('Place in the tree: proven %d, probable %d, unproven %d' % tuple(
        sum(1 for p in people if p['u'] == w) for w in RANK_WORD))
    print('Countries guessed from the family: %d' % len(guessed))
    for line in guessed:
        print('  ' + line)
    print('Still no country: %d: %s' % (len(still), '; '.join(still)))
    stories, missing = load_stories('storymap.html')
    print('Family stories written: %d (%d with a picture)' % (len(stories), sum(1 for z in stories if 'f' in z)))
    for line in missing:
        print('  ' + line)
    print('At your age: %d dated life events for %d ancestors' % (life_events(people, anc, stories), sum(1 for p in people if p.get('ev'))))
    subway = load_subway('storymap.html')
    print('Subway map: %d lines, %d stations, %d joins' % (len(subway['ln']), len(subway['st']), len(subway['jn'])))
    moves = load_moves('storymap.html')
    print('Moves for Miles travelled: %d, %d miles in all' % (len(moves), sum(r[2] for r in moves)))
    crossings, land, report, unmatched = load_crossings('storymap.html', anc, set(p['id'] for p in people))
    print('Atlantic crossings written: %d (%d with ports from a record, %d from a theory)' % (
        len(crossings), sum(1 for c in crossings if c.get('pk') == 'doc'),
        sum(1 for c in crossings if c.get('pk') in ('probable', 'perhaps'))))
    print('Wheel emigrants placed on a crossing, by name and year:')
    for line in report:
        print(line)
    print('Wheel emigrants not placed on any crossing: %s' % (', '.join(unmatched) or 'none'))
    if dry:
        print('Dry run: nothing written.')
        return
    # Dates the way people say them (date rules, D1 = A, 5 Dec 2026): full month names, full-year spans.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from full_month_names import fix as _fm
    _full = lambda o: json.loads(_fm(json.dumps(o, ensure_ascii=False))[0])
    people, crossings, stories, moves, subway = (_full(people), _full(crossings), _full(stories),
                                                 _full(moves), _full(subway))
    body = json.dumps(people, ensure_ascii=False, separators=(',', ':'))
    with open('discoveries-data.js', 'w', encoding='utf8') as f:
        f.write('/* Written by tools/build_discoveries.py from wheel.html. Do not edit by hand. */\n')
        f.write('window.DISCOVERY_PEOPLE=' + body + ';\n')
        f.write('window.DISCOVERY_CROSSINGS=' + json.dumps(crossings, ensure_ascii=False, separators=(',', ':')) + ';\n')
        f.write('window.DISCOVERY_LAND=' + json.dumps(land, separators=(',', ':')) + ';\n')
        # "Back then" history notes for stories (tools/stories/story_context.json, Research Desk-checked; story_people.py)
        _ctx_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stories', 'story_context.json')
        if os.path.exists(_ctx_path):
            _ctx = json.load(open(_ctx_path, encoding='utf-8')).get('stories', {})
            for _s in stories:
                _c = _ctx.get(_s.get('t'))
                if _c and _c.get('ctx'):
                    _s['ctx'] = _c['ctx']
                    _s['src'] = _c.get('src', [])
        # "Source" notes for stories (tools/stories/story_sources.json; story_sources.py)
        _so_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stories', 'story_sources.json')
        if os.path.exists(_so_path):
            _so = json.load(open(_so_path, encoding='utf-8')).get('stories', {})
            for _s in stories:
                if _so.get(_s.get('t')):
                    _s['so'] = _so[_s['t']]
        f.write('window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\n')
        f.write('window.DISCOVERY_MOVES=' + json.dumps(moves, ensure_ascii=False, separators=(',', ':')) + ';\n')
        f.write('window.DISCOVERY_SUBWAY=' + json.dumps(subway, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('Wrote discoveries-data.js')
    # The home page shows one fun fact a day. It gets its own small file so it does not have to load everything.
    home = []
    for k, z in enumerate(stories):
        if 'fact' in z:
            home.append({'n': z['fact']['n'], 't': z['fact']['t'], 'pre': z['fact'].get('pre', ''), 'year': z['fact'].get('year', 0),
                         'b': z['b'], 'href': 'discoveries.html?view=stories&book=%d' % k})
    with open('discoveries-home.js', 'w', encoding='utf8') as f:
        f.write('/* Written by tools/build_discoveries.py. Do not edit by hand. */\n')
        f.write('window.FAMILY_FUN_FACTS=' + json.dumps(home, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('Wrote discoveries-home.js (%d fun facts for the home page)' % len(home))


if __name__ == '__main__':
    main()
