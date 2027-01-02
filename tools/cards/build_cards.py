"""Fills the family trading cards page (cards.html, live since 13 Dec 2026) with its cards, from what the Wheel already publishes.

    python3 -I tools/cards/build_cards.py wheel.html cards.html

Reads the Wheel's people (ANCESTORS), places (PLACES) and stories (STORY_PEOPLE), the words in
tools/cards/cards_text.py and the branch lines in site.json, and writes one data block between
/*CARDS-START*/ and /*CARDS-END*/. Stops if a photo is missing, a card names a living or private person,
or a [[PID|name]] link points at someone not on the Wheel. Added 4 Dec 2026 by the trading cards chat.
"""
import json, math, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import cards_text  # noqa: E402
from cards_text import CARDS, BRANCH_CARDS, ADD_STORY  # noqa: E402

wheel_path, out = sys.argv[1:3]
root = os.path.dirname(os.path.abspath(out))
s = open(wheel_path, encoding='utf-8').read()
dec = json.JSONDecoder()


def grab(name):
    i = s.index('const ' + name + ' = ') + len('const ' + name + ' = ')
    return dec.raw_decode(s[i:])[0]


A = grab('ANCESTORS')
P = grab('PLACES')
a = s.index('/*STORY-PEOPLE-START*/') + len('/*STORY-PEOPLE-START*/')
SP = json.loads(s[a:s.index('/*STORY-PEOPLE-END*/')])
site = json.load(open(os.path.join(root, 'site.json'), encoding='utf-8'))

BR = cards_text.BRANCHES   # each archive's own branch keys, labels and colours (13 Dec 2026: one builder for all three archives)


def living(p):
    # Private, no dates, notes that open with 'Living', or born after 1925 with no death year: kept off the cards.
    # (A note like 'Living in Wisconsin by 1932' is about where someone lived, so only the opening word counts.)
    notes, span = p.get('notes') or '', p.get('lifespan') or ''
    m = re.match(r'b\. (?:c\. )?(\d{4})$', span.strip())
    return (p.get('private') or not span or re.match(r'\s*Living\b', notes) or 'Living people' in notes
            or (m and int(m.group(1)) > 1925))


people = {p['pid']: p for p in A.values() if not living(p)}


def miles(a, b):
    a, b = P[a], P[b]
    la1, lo1, la2, lo2 = map(math.radians, [a['lat'], a['lon'], b['lat'], b['lon']])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 3958.8 * math.asin(math.sqrt(h))


def short_place(code):
    n = P[code]['n']
    parts = [x.strip() for x in n.split(',')]
    return parts[0] if len(parts) == 1 else parts[0] + ', ' + parts[-1]


# Places known only to a state or country: their map point is a centre, not a home, so they are not measured.
WIDE = {'Ohio', 'Kentucky', 'New York', 'Germany', 'Tennessee', 'Pennsylvania', 'Illinois', 'North Carolina', 'New Jersey',
        'Kansas', 'Washington', 'Virginia', 'Indiana', 'England', 'United States'}


def farthest(pid):
    """Farthest any recorded place in the person's life lies from the FIRST place recorded for them (usually, not
    always, where they were born). It is a straight line between two records, not a journey or a measure of what they
    called home, so the label says exactly that (Council 13 Dec). A place known only to its state or country is
    skipped, so the number is not stretched by a map centre."""
    life = [x for x in people[pid]['life'] if x[2] in P and P[x[2]]['n'] not in WIDE and ',' in P[x[2]]['n']]   # a one-part name is a state or country
    if len(life) < 2:
        return None
    d, code = max((miles(life[0][2], x[2]), x[2]) for x in life)
    return (round(d), short_place(code)) if d >= 25 else None


FAR_LABEL = 'Farthest from first known place'   # straight-line miles between two records, not a journey
NOT_ENOUGH = 'Not enough evidence yet'


def curly(name):
    return name.replace('"', '“', 1).replace('"', '”', 1)


def born_year(p):
    m = re.match(r'(?:c\. |b\. |b\. c\. )?(\d{4})', p['lifespan'])
    return int(m.group(1)) if m else None


LINK = re.compile(r'\[\[(P\d+)\|([^\]]+)\]\]')
out_cards = []
for c in CARDS:
    pid = c.get('pid')
    if pid:
        assert pid in people, 'card %s names %s, who is living, private or not on the Wheel' % (c['id'], pid)
    for lp, _ in LINK.findall(c['back']):
        assert lp in people, 'card %s links %s, who is living, private or not on the Wheel' % (c['id'], lp)
    if c.get('photo'):
        assert os.path.exists(os.path.join(root, site['img_dir'].replace('./', '', 1), c['photo'])), 'missing photo ' + c['photo']
    assert c.get('photo') or c.get('art'), 'card %s has neither a photo nor a drawing' % c['id']
    stats = list(c['stats'])
    if pid:
        f = farthest(pid)
        if f:
            stats.append((FAR_LABEL, '{:,} miles ({})'.format(*f)))
    years = c.get('years') or people[pid]['lifespan'].replace(' – ', '–')
    out_cards.append({'id': c['id'], 'b': c['branch'], 'pid': pid, 'name': c['name'], 'years': years,
                      # photos sit in the site's own picture folder (site.json img_dir)
                      'photo': (site['img_dir'].replace('./', '', 1) + c['photo']) if c.get('photo') else None,
                      **({'doc': c['photo_doc']} if c.get('photo_doc') else {}),   # the whole photo a portrait was taken from
                      'py': c.get('photo_year', ''), 'art': c.get('art', ''),
                      'role': c.get('role', ''), 'fun': c['fun'], 'back': c['back'], 'stats': stats, 'src': c['src']})

# One card at the front of each deck for the branch itself, with numbers worked out from the Wheel.
decks = []
for k, (label, colour) in BR.items():
    mine = [p for p in people.values() if p['branch'] == label]
    # "Earliest born" and the farthest-record stat leave out ancestors the Wheel marks Working Theory (a link that rests
    # on a family tree alone), so a branch card never states a tree-only link as a fact. If nobody is left, the card
    # says so; it never quietly falls back to the Working Theory people (Council 13 Dec).
    sure = [p for p in mine if p.get('uncertainty') != 'Working Theory']
    # Birth year from the lifespan: '1857 – 1928', 'c. 1828 – 1931' or 'b. 1846'; a 'd. 1658' (death only) has none.
    born = [p for p in sure if born_year(p)]
    oldest = min(born, key=born_year) if born else None
    far = [(farthest(p['pid']), p) for p in sure]
    far = [x for x in far if x[0]]
    stories = sorted({t for p in mine for t in SP.get(p['pid'], [])})
    stats = [('On the Wheel', '%d ancestors' % len(mine)),
             ('Earliest born', ('%s, %s' % (curly(oldest['name']), ('about ' if oldest['lifespan'].startswith('c.') else '') + str(born_year(oldest))))
                               if oldest else NOT_ENOUGH)]
    if far:
        (d, place), p = max(far, key=lambda x: x[0][0])
        stats.append((FAR_LABEL, '%s, %s miles' % (curly(p['name']), '{:,}'.format(d))))
    else:
        stats.append((FAR_LABEL, NOT_ENOUGH))
    if stories:
        stats.append(('Family stories', str(len(stories))))
    cards = [c for c in out_cards if c['b'] == k]
    decks.append({'k': k, 'label': label, 'c': colour, 'line': site['branches'][label], 'fun': BRANCH_CARDS[k]['fun'],
                  'stats': stats, 'oldest': oldest['pid'] if oldest else None, 'cards': [c['id'] for c in cards], 'add': ADD_STORY.get(k)})

data = 'var BR = ' + json.dumps({k: list(v) for k, v in BR.items()}, ensure_ascii=False) + ';\nvar CARD_DECKS = ' + json.dumps(decks, ensure_ascii=False) + ';\nvar CARDS = ' + \
       json.dumps({c['id']: c for c in out_cards}, ensure_ascii=False) + ';'
page = open(out, encoding='utf-8').read()
a, b = page.index('/*CARDS-START*/') + len('/*CARDS-START*/'), page.index('/*CARDS-END*/')
open(out, 'w', encoding='utf-8').write(page[:a] + data + page[b:])
print('wrote', out, '-', len(out_cards), 'people cards,', len(decks), 'branch cards')
for d in decks:
    print(' ', d['label'], len(d['cards']), d['stats'])
