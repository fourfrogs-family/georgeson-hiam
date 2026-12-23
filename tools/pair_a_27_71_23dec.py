#!/usr/bin/env python3
"""PAIR-A-27-71-23DEC: what Pair A continuations 27-71 (Halley's sheet, batches 4-7, written 23 Dec 2026 by the
Research frog and verified by the Research Desk) change on this site. Run from the archive root:
python3 tools/pair_a_27_71_23dec.py [--check]. Idempotent.

1. Captions: the Images S (display) and N (StoryMap) captions and the C423 title the Desk corrected, replaced
   wherever this site shows the old wording (records, StoryMap, Wheels, album, Mysteries).
2. The same corrected facts where the site repeats them in its own words (FACTS below).
3. People on pictures (Images col B adds): only people this site already shows (discoveries-data DISCOVERY_PEOPLE)
   are added, and on a branch-share Wheel only people that page already holds. The new Not public rows
   (P690-P698, P726, P727) and every other id without a profile here are not named.
4. Focus boxes (Images V121, V125, V421): the corrected single box. The viewer draws one box per picture, so the
   second focus targets asked for in the batch stay on the sheet only.
Nothing else in the batches reaches the site (People and Events notes the site does not show, Not public rows).
Held on purpose, as before: the Desk's held list (kept in the private Pair A notes, not here)."""
import glob, hashlib, json, os, re, sys

ROOT = os.getcwd()
CHECK = '--check' in sys.argv
changed = []

CAPTIONS = [
    # Images S763
    ('Lucie with Agnes and her siblings, four years off the boat from Selje.',
     'In 1880 Lucy was living in Freeman with Ida, Agnes and John. The census lists Norway as the birthplace of both girls and Wisconsin as John’s.'),
    # Images N19
    ('The Dakota detour: in 1880 Tore, Birgit and Tom were homesteading in Richland County, Dakota Territory, before heading back to Wisconsin.',
     'In 1880 Tore, Birgit and Tom were farming in Richland County, Dakota Territory.'),
    # Images S19
    ('The Dakota detour: Tore, Birgit and Tom were homesteading in Richland County, Dakota Territory, before heading back to Wisconsin.',
     'In 1880 Tore, Birgit and Tom were farming in Richland County, Dakota Territory.'),
    # Images N145
    ('In 1900 Julius and Maria Jung farmed in Belle River Township, Douglas County, Minnesota, with a growing family that included their eldest daughter, Minnie.',
     'In 1900 Julius and Maria Jung farmed in Belle River Township, Douglas County, Minnesota, with a growing family that included their daughter Minnie.'),
    # Images S145
    ('Julius and Maria Jung farmed in Belle River Township, Douglas County, Minnesota, with a growing family that included their eldest daughter, Minnie.',
     'Julius and Maria Jung farmed in Belle River Township, Douglas County, Minnesota, with a growing family that included their daughter Minnie.'),
    # Images S161
    ('Frank and Minnie Zbytovsky, holding baby Edward, with Emily, her brothers Arthur, Alfred and "Buster" (Lewis), her sister Frances, and their Resvick neighbors near Doyon. The neighbors are not named.',
     'Frank and Minnie Zbytovsky, holding baby Edward, with Emily, her brothers Arthur, Alfred and "Buster" (Lewis), her sister Frances, and their Resvick neighbors near Doyon. The photo\'s caption names the Resvick neighbors too.'),
    # Images N196
    ('In 1940 Elmo and Emily Berg were renting at 621 Kirkwood Street in Waterloo, Iowa.',
     'In 1940 Elmo and Emily Berg were renting a home in Waterloo, Iowa.'),
    # Images S196
    ('Elmo and Emily Berg were renting at 621 Kirkwood Street in Waterloo, Iowa.',
     'Elmo and Emily Berg were renting a home in Waterloo, Iowa.'),
    # Images N223
    ('By 1950 Elmo and Emily Berg had settled in Fargo with their children, among them eight-year-old Margaret, and Elmo ran his own auto body and fender repair business.',
     'By 1950 Elmo and Emily Berg had settled in Fargo with their children, among them eight-year-old Margaret. Elmo worked as a body and fender man in car sales and repair.'),
    # Images S223
    ('Elmo and Emily Berg had settled in Fargo with their children, among them eight-year-old Margaret, and Elmo ran his own auto body and fender repair business.',
     'Elmo and Emily Berg had settled in Fargo with their children, among them eight-year-old Margaret. Elmo worked as a body and fender man in car sales and repair.'),
    # Images N250
    ("In 1940 George and Wilhelmina Dorfert owned their home at 3258 Avers Avenue on Chicago's Southwest Side, where George worked as a theater benchman.",
     "In 1940 George and Wilhelmina Dorfert owned their home at 3258 Avers Avenue on Chicago's Southwest Side. George was a benchman, and his obituary says he spent 22 years at International Harvester."),
    # Images S250
    ("George and Wilhelmina Dorfert owned their home at 3258 Avers Avenue on Chicago's Southwest Side, where George worked as a theater benchman.",
     "George and Wilhelmina Dorfert owned their home at 3258 Avers Avenue on Chicago's Southwest Side. George was a benchman, and his obituary says he spent 22 years at International Harvester."),
    # Images N253
    ('In 1950 Jenny was running a farm household in the Town of Buena Vista, Portage County, with her daughter Marian at home.',
     'In 1950 Jenny was running a farm household in the Town of Buena Vista, Portage County. Her daughter Marian, 18, was doing farm work, 48 hours that week.'),
    # Images S253
    ('Jenny was running a farm household in the Town of Buena Vista, Portage County, with her daughter Marian at home.',
     'Jenny was running a farm household in the Town of Buena Vista, Portage County. Her daughter Marian, 18, was doing farm work, 48 hours that week.'),
    # Images N260
    ('The 1860 census finds Irish-born Barney and Jane Dailey farming in the Town of St. Lawrence, Wisconsin, with their grown son Edward, 25. It is the first record of the Daileys in the county where the family would stay for a century.',
     'The 1860 census finds Irish-born Barney and Jane Dailey farming in the Town of St. Lawrence, Wisconsin. Edward, 25, was listed with Barney and Jane, along with John and Francis. It is the first record of the Daileys in the county where the family would stay for a century.'),
    # Images S260
    ('Irish-born Barney and Jane Dailey farming in the Town of St. Lawrence, Wisconsin, with their grown son Edward, 25. It is the first record of the Daileys in the county where the family would stay for a century.',
     'Irish-born Barney and Jane Dailey farming in the Town of St. Lawrence, Wisconsin. Edward, 25, was listed with Barney and Jane, along with John and Francis. It is the first record of the Daileys in the county where the family would stay for a century.'),
    # Images N300
    ('In 1810 Isaac and his growing family are among just 18 households in Sherburne, Vermont. His son Isaac Jr. is listed a few lines below.',
     'In 1810 Isaac and his growing family are among just 18 households in Sherburne, Vermont. Another Isaac is listed a few lines below.'),
    # Images N613
    ('The 1820 census finds Isaac Hoisington (written "Horsington") in Sherburne, now Killington, Vermont, with his son Isaac Jr. a few doors away.',
     'The 1820 census finds Isaac Hoisington (written "Horsington") in Sherburne, now Killington, Vermont, with his son Isaac Jr. on the same census page.'),
    # Images N396
    ('James A. and Mary Catherine Dain in the 1910 census of St. Lawrence. They told the enumerator all ten of their children were living, rare for the time.',
     'James A. and Mary Catherine Dain in the 1910 census of St. Lawrence. Mary reported that all ten of her children were living. Seven were listed with her, along with four grandchildren.'),
    # Images S396
    ('James A. and Mary Catherine Dain in St. Lawrence. They told the enumerator all ten of their children were living, rare for the time.',
     'James A. and Mary Catherine Dain in St. Lawrence. Mary reported that all ten of her children were living. Seven were listed with her, along with four grandchildren.'),
    # Images N411
    ('The 1950 census finds Clitus and Mary Georgeson farming in Waupaca County with their children, including 18-year-old Donald, who was working as a farm hand.',
     'In 1950 Clitus and Mary Georgeson were farming in Waupaca County with their children. The census lists Clitus as a farm operator and Donald, 18, as a farm helper. Both reported unusually long hours that week.'),
    # Images S411
    ('Clitus and Mary Georgeson farming in Waupaca County with their children, including 18-year-old Donald, who was working as a farm hand.',
     'The census lists Clitus as a farm operator and Donald, 18, as a farm helper. Both reported unusually long hours that week.'),
    # Images C423
    ('1880 census: Lars and Kate "Gorgenson" with their first three children',
     '1880 census: Lars and Kate "Gorgenson" with three children'),
    # Images N423
    ('By 1880 Lars and Kate ("Gorgenson") had a farm of their own in the Town of Waupaca and three small children.',
     'By 1880 Lars and Kate ("Gorgenson") were farming in the Town of Waupaca. Three children were listed with them.'),
    # Images S423
    ('Lars and Kate ("Gorgenson") had a farm of their own in the Town of Waupaca and three small children.',
     'Lars and Kate ("Gorgenson") were farming in the Town of Waupaca. Three children were listed with them.'),
    # Images N426
    ('In 1910 Lars and Kate owned their Town of Waupaca farm outright, and Kate reported 11 children born, all 11 still living.',
     'In 1910 Lars and Kate owned their Town of Waupaca farm outright. The household entry reads 11 children born and 11 living. Other records give different counts.'),
    # Images S426
    ('Lars and Kate owned their Town of Waupaca farm outright, and Kate reported 11 children born, all 11 still living.',
     'Lars and Kate owned their Town of Waupaca farm outright. The household entry reads 11 children born and 11 living. Other records give different counts.'),
    # Images N607
    ('Mary Mareš Zbytovsky is buried in Birchwood Cemetery at Pine City, like her husband John.',
     "Mary Mareš Zbytovsky's grave marker. The memorial record places her in Birchwood Cemetery at Pine City, like her husband John, but one funeral notice names Calvary."),
    # Images S745
    ('The Berg children recalled that all eleven came home to Doyon for Justin and Anna’s golden wedding in 1945.',
     "The Berg children remembered that Justin worked on a sister's farm near Grafton. They described the couple's first two-room home in Bartlett Township."),
    # Images S746
    ('Anna packed school lunches for 31 years. Justin took the children to school by horse, and all seven daughters became teachers, according to the children.',
     'Anna packed school lunches for 31 years and Justin took the children to school by horse. All seven daughters became teachers, and all eleven children came home for the 1945 anniversary, according to the children.'),
    # Images S780
    ('Edward and Mary Daily, both born in Ireland, still worked their St. Lawrence farm with their son Frank, then in his thirties and unmarried.',
     'Edward and Mary Daily, both born in Ireland, lived on their St. Lawrence farm with their son Frank. Edward was listed as a farmer and Frank as a farm laborer.'),
]

# The corrected facts where this site words them itself (Desk items A7, A23, A50, B5 and Events R38/R502).
FACTS = [
    # A50: the 1950 census lists Elmo as a body and fender man in car sales and repair, not as owner of a business
    ('where Elmo ran his own body-and-fender business', 'where Elmo worked as a body-and-fender man in car sales and repair'),
    ('and Elmo ran his own auto body shop.', 'and Elmo worked as a body and fender man.'),
    # Events R38/S38: the obituary plans the cremation (future tense); it is not confirmed as carried out
    ('Cremated at Valhalla Cemetery, Milwaukee, after a funeral led by the pastor of St. John\'s Lutheran, Almond.',
     'Cremation planned at Valhalla Cemetery, Milwaukee (the obituary uses the future tense), after a funeral led by the pastor of St. John\'s Lutheran, Almond.'),
    ('Cremated at Valhalla Cemetery, Milwaukee (1962 obituary)', 'Cremation planned at Valhalla Cemetery, Milwaukee (1962 obituary, future tense)'),
    # Events R502: the passenger list shows 17 struck through and 18 written above
    ('Helmuth (18) and Johanna (23), servant,', 'Helmuth (17, changed to 18 on the list) and Johanna (23), servant,'),
    # B5/A23: the Hamburg list shows Johan, Gjertrud and nine younger Georgsens before the page is cut off
    ('On 23 May 1863 Johan, Gjertrud and ten of their children were listed at Hamburg',
     'On 23 May 1863 Johan, Gjertrud and at least nine of their children were listed at Hamburg'),
    # A7: the 1880 census shows the Lees farming in Richland County; it does not show a homestead
    ('were homesteading in Richland', 'were farming in Richland'),
    ('Tore and Birgit tried homesteading on the Red River prairie in 1880', 'Tore and Birgit were farming on the Red River prairie in 1880'),
    ('Tested homesteading on the newly opened Red River prairie in Dakota Territory.', 'Farmed for a time on the newly opened Red River prairie in Dakota Territory.'),
    # Desk (23 Dec): the 1880 census does not show a return or a failure; Tore's 1892 death registration shows them back
    ("It didn't last. The family went back to Wisconsin.", "By 1892 they were back in Wisconsin, where Tore's death was registered in Freeman, Crawford County."),
    ("It didn't last, and the family went back to Wisconsin.", "By 1892 they were back in Wisconsin, where Tore's death was registered in Freeman, Crawford County."),
    ("It didn\u2019t last, and the family went back to Wisconsin.", "By 1892 they were back in Wisconsin, where Tore\u2019s death was registered in Freeman, Crawford County."),
    # C423 title, also used on its own as the record's heading
    ('Lars and Kate "Gorgenson" with their first three children', 'Lars and Kate "Gorgenson" with three children'),
]

# Images V: (picture, old box, new box) as x, y, w, h fractions
BOXES = [
    ('img-nsat7t3krt.jpg', [0.01, 0.262, 0.98, 0.168], [0.0101, 0.2617, 0.9798, 0.1416]),   # V121, family 54 only
    ('img-jq5z7svwxt.jpg', [0.03, 0.855, 0.93, 0.05], [0.029, 0.8725, 0.9375, 0.0575]),     # V125, Henry's full line
    ('img-s9rbdtdgvw.jpg', [0.03, 0.733, 0.75, 0.1], [0.03, 0.733, 0.75, 0.147]),           # V421, to .88
]

# sheet row: (picture on this site, ids the batch added that this site shows)
PICTURES = {
    15: ('img-a88xq74un7.jpg', ['P037']),                     # 1860 census, Freeman
    139: ('img-wgg9t5n4zn.jpg', ['P026', 'P027']),
    140: ('img-im3ebiwgsa.jpg', ['P048', 'P049', 'P026']),
    269: ('img-7r4mytueqi.jpg', ['P028']),
    271: ('img-budsa4azm7.jpg', ['P028', 'P029', 'P030', 'P031']),
    370: ('img-4vgynk5ujc.png', ['P019']),
    371: ('img-4bf4vu5kmf.png', ['P018', 'P019']),
    374: ('img-ik2mbzc6ec.png', ['P018', 'P019']),
    375: ('img-ykpv28vuhi.png', ['P018', 'P019']),
    439: ('img-ndgpram7br.jpg', ['P151']),
    613: ('img-9uhu33r3h2.jpg', ['P074']),
    629: ('img-rvydkwyagb.jpg', ['P020']),
}


def rd(f):
    return open(os.path.join(ROOT, f), encoding='utf-8').read()


def write(f, old, new):
    if old != new:
        changed.append(f)
        if not CHECK:
            open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(new)


def forms(s):
    """the ways a page can hold the same text: as written, inside a JSON string, or inside a single-quoted script string"""
    return [s, json.dumps(s, ensure_ascii=False)[1:-1], s.replace("'", "\\'"),
            s.replace('&', '&amp;').replace('"', '&quot;').replace("'", '&#x27;'),          # HTML text (Mysteries)
            json.dumps(s, ensure_ascii=False)[1:-1].replace("'", '&#x27;')]


PAIRS = sorted(CAPTIONS + FACTS, key=lambda p: -len(p[0]))   # longest first: an N caption holds its S caption


def retext(t):
    for o, n in PAIRS:
        for fo, fn in zip(forms(o), forms(n)):
            t = t.replace(fo, fn)
    return t


s = rd('discoveries-data.js')
m = re.search(r'DISCOVERY_PEOPLE\s*=\s*', s)
DP = {p['id']: p for p in json.JSONDecoder().raw_decode(s, m.end())[0]}


def name_for(pid, text):
    m = re.search(r'\[\s*"((?:[^"\\]|\\.)*)"\s*,\s*"' + pid + '"', text)   # the name this page already uses
    return json.loads('"' + m.group(1) + '"') if m else DP[pid]['n']


def enclosing(s, i):
    d, a = 0, i
    while a > 0:
        a -= 1
        if s[a] == '}': d += 1
        elif s[a] == '{':
            if d == 0: break
            d -= 1
    d, b = 0, i
    while b < len(s):
        if s[b] == '{': d += 1
        elif s[b] == '}':
            if d == 0: break
            d -= 1
        b += 1
    return a, b + 1


def entries(f, s, img):
    """(start, end, value, separators) of each JSON data entry for this picture"""
    pos = 0
    while True:
        i = s.find('"' + img + '"', pos)
        if i < 0: return
        a, b = enclosing(s, i)
        o = s[a:b]; pos = i + 1
        if not o.startswith('{') or len(o) > 5000: continue   # an <img> tag or a whole page block, not a data entry
        try:
            v = json.loads(o)
        except ValueError:
            continue
        sep = (', ', ': ') if '": ' in o else (',', ':')
        if json.dumps(v, ensure_ascii=False, separators=sep) != o:
            sys.exit('%s: %s does not round-trip; edit by hand' % (f, img))
        yield a, b, v, sep


def people(f, s):
    share = f.startswith('wheel-')   # a branch-share Wheel names only the people it already holds
    for row, (img, add) in PICTURES.items():
        pos = 0
        while True:
            hit = next(((a, b, v, sep) for a, b, v, sep in entries(f, s, img) if a >= pos and ('pp' in v or 'n' in v)), None)
            if not hit: break
            a, b, v, sep = hit
            for p in [p for p in add if p in DP and (not share or ('"' + p + '"') in s)]:
                nm = name_for(p, s)
                if 'pp' in v and not any(len(q) > 1 and q[1] == p for q in v['pp']):
                    three = any(len(q) == 3 for q in v['pp'])
                    v['pp'].append([nm, p, DP[p]['br']] if three else [nm, p])
                if 'n' in v and nm not in v['n']:
                    v['n'].append(nm)
            n = json.dumps(v, ensure_ascii=False, separators=sep)
            s = s[:a] + n + s[b:]; pos = a + len(n)
    return s


def boxes(f, s):
    for img, old, new in BOXES:
        pos = 0
        while True:
            hit = next(((a, b, v, sep) for a, b, v, sep in entries(f, s, img) if a >= pos and v.get('hb') in (old, new)), None)
            if not hit: break
            a, b, v, sep = hit
            v['hb'] = new
            n = json.dumps(v, ensure_ascii=False, separators=sep)
            s = s[:a] + n + s[b:]; pos = a + len(n)
    return s


for f in sorted(glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, '*.js')) +
                glob.glob(os.path.join(ROOT, 'x-*', '*.js'))):
    f = os.path.relpath(f, ROOT)
    s = rd(f)
    n = boxes(f, people(f, retext(s)))
    write(f, s, n)

# the builders that would write the old wording back on a rerun (06 L-pa-c)
for f in ('tools/mom_side_tree.py', 'tools/stories/voice_13dec.json', 'tools/cards/cards_text.py'):
    if os.path.exists(os.path.join(ROOT, f)):
        s = rd(f); write(f, s, retext(s))

# cache tags for the data files that changed
for f in [c for c in changed if c.endswith('.js')]:
    if CHECK: break
    tag = hashlib.sha256(rd(f).encode('utf-8')).hexdigest()[:8]
    base = os.path.basename(f)
    for h in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, os.path.dirname(f), '*.html')):
        t = open(h, encoding='utf-8').read()
        u = re.sub(re.escape(base) + r'\?v=[0-9a-f]+', base + '?v=' + tag, t)
        if u != t:
            open(h, 'w', encoding='utf-8').write(u); changed.append(os.path.relpath(h, ROOT) + ' (tag)')

print(('would change: ' if CHECK else 'changed: ') + (', '.join(sorted(set(changed))) or 'nothing (unchanged)'))
sys.exit(1 if CHECK and changed else 0)
