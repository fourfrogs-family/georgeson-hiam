#!/usr/bin/env python3
"""Family Mysteries: evidence worth solving (Halley, 25 Dec 2026). Same code as Clint's site; the wording per question for this
archive was graded by the Research frog (Discovery lane) on 25 Dec, read back by the Research Desk.

  - "What that suggests (not proof)" becomes "What seems likely" where the records support a guess, with the reason, or
    "What we don't know" where they don't. A record that points the other way is said too ("Against it").
  - The repeated "What we need" label goes; the question to the family stays (FQC-034).
  - A record this site already holds is a link that opens it, not "No copy here yet".
  - Photo questions ask about that photo.
mysteries.html is the page's source here (solve-data.json is kept in step for the wording it holds). Discoveries and the
Wheel read their question from this page.
    python3 tools/mysteries_evidence_25dec.py [--check]
"""
import html, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
L, U = 'What seems likely', "What we don't know"
paper = lambda n: 'discoveries.html?view=papers&paper=%d' % n
rec = lambda f: 'discoveries.html?view=records&photo=images/' + f
A, R, S = 'Read the article', 'See the record', 'Read the story'
# id: head, text, optional against / need (graded for this archive, 25 Dec)
M = {
 'missing-fourteen': dict(h=U, t="The 1851 contract writes the total out in words as 237 gulden, but the 1970s translation's four amounts add up to 223. The contract lists five amounts, so the missing 14 is probably in the line the translation leaves out.",
   against=('Still unknown', 'What the fifth amount was for. Only the handwritten Czech pages can show it.')),
 'friedrich-rosenow-birth': dict(h=L, t="14 December 1824. His own sermon book of 1867 gives that day, and so does his gravestone.",
   against=('Against it', 'The printed Rosenow family history gives 14 December 1823, the same day a year earlier. None of the three was written when he was born.')),
 'george-mules': dict(h=U, t="The Fargo Forum says George bought a team of mules in March 1907, when he was farming near Fairview. It doesn't say what he used them for."),
 'dailey-sisters-georgeson-brothers': dict(h=L, t="Probably yes. Lucy Dailey's 1964 obituary names daughters Mrs. Clitus Georgeson and Mrs. Harry Georgeson, and Clitus's 1978 obituary names his brother Harry of Ogdensburg.",
   against=('Still missing', "Harry's marriage record, which would name his wife.")),
 'raimann-journeyman': dict(h=L, t="Probably as a travelling journeyman tinsmith. His 1841 marriage record says he was born in Police nad Metují, about 125 miles from Radnice, and journeymen moved from town to town for work.",
   against=('Still missing', 'No journeyman book or guild paper names the towns he worked in.')),
 'isaac-letters': dict(h=L, t="Probably Isaac's grandson, Isaac Earl Hoisington, who later lived in the Black Hills. The 1823 letter at Sherburne was for the older Isaac.",
   against=('Still unknown', 'The 1881 Deadwood list gives only "Horsington I.", so it could be another man.')),
 'bobier-bridge-lumber': dict(h=L, t="Probably Ella Hoisington's husband. He lived in Custer County, and no other Joseph Bobier is known there.",
   against=('Still unknown', "Whether he was paid and how many bridges were finished. The accounts list only the lumber.")),
 'dain-birth-date': dict(h=U, t="Only the 1931 Dain family book gives 24 February 1845. No record made at the time has been found.",
   against=('Still missing', 'His 1925 death record, which may give his age in years, months and days.')),
 'peggy-ribbon': dict(h=U, t="The Bremerton Sun lists Peggy Hiam among the blue-ribbon winners in handicrafts, but doesn't say what she made."),
 'amelia-potato-race': dict(h=U, t="The 1925 Fargo Forum says Amelia won the potato race for girls 13 and over, but not how the race was run."),
 'josef-song': dict(h=U, t="Josef wrote out the words on 4 July 1881, with no music on the page. Copying a song out doesn't make him its writer, and the page doesn't say whether the family sang it."),
 'fredrikson-parents': dict(h=U, t="Three censuses say both her parents were born in Denmark, but none names them. Lars and Josephine come only from the family tree.",
   against=('Still unknown', 'The "Mrs. Lars Fredrickson" in an 1893 Pewaukee paper. Nothing ties her to Bessie.')),
 'jung-parents': dict(h=L, t="Probably John and Mary Jung: same surname, same county, and they came in 1881, a year before Julius.",
   against=('Still missing', 'No record we have seen names his parents.')),
 'wunder-father': dict(h=U, t="His 1960 death certificate gives his father as \"Unknown\", and the details came from his son. Johannes comes only from the family tree.",
   against=('Still missing', 'The Hussenbach church books, which may name his parents.')),
 'hoium-graveyard': dict(h=L, t="Probably on the Hoium farm in Freeman Township, Crawford County, near Ferryville. The family notes say he was buried on his own farm, and he died in that township in 1893.",
   against=('Still unknown', 'Exactly where on the land, and whether the graves are still marked.')),
 'anna-maria-death-date': dict(h=L, t="2 January 1951. The death certificate, made at the time for the state, says she died at home near Doyon that day.",
   against=('Against it', 'The Fargo Forum obituary says Wednesday, 3 January, on the way to a hospital in Devils Lake.')),
 'amelia-birthday': dict(also=None, h=L, t="17 May 1911. Her father's 1916 papers, her 1999 death notice and Find a Grave all give it.",
   against=('Against it', "The family tree gave 19 May. None of the records is a birth record, and the 1916 list gives her sister 17 May too, which may be a clerk repeating a date.")),
 'carl-berg-arrival': dict(h=L, t="1893. The 1900 and 1930 censuses both say so.",
   against=('Against it', "The 1910 census says 1886, though on the same page Anna Maria's line still says 1893.")),
 'kirsten-children': dict(add=[("Irving's birth certificate, 1898", "Irving Victor Georgeson was born in 1898, after the 1895 count.", "discoveries.html?photo=img-uvjznhsthk.jpg", "See it")], h=L, t="Probably 14 born, with ten who grew up. Cassie's 1941 birth record counts 11 living and 2 dead by 1895, and Irving came in 1898. The 1900 census may read 14 born.",
   against=('Against it', 'The 1910 census says 11 born and 11 living, and her 1950 birthday story says 10. Those look like the children who grew up.')),
 'katherine-birthplace': dict(h=U, t="Her father's 1916 papers give 4 August 1909 at Quebec, nine days before the family landed there on 13 August.", also=None,
   against=("Doesn't fit", 'A Liverpool paper has the Lake Michigan sailing east on 3 August, which does not fit the crossing as told.')),
 'walter-arrival': dict(h=L, t="1923. It is his own answer in the 1930 census, and coming over at 19, as the family says, means between July 1922 and July 1923.",
   against=('Against it', 'His 1981 obituary says 1921.')),
 'jenny-father': dict(h=U),
 'jenny-arrival': dict(h=L, t="1925. It is her own answer in the 1930 census, and her mother reached New York in October 1925.",
   against=('Against it', 'Her 1997 obituary says 1926. No passenger list for her has been found.')),
 'raimann-spelling': dict(h=L, t="One name written different ways by different clerks. Raimann is on the oldest Czech registers, so we use it for the line.",
   against=('Still unknown', 'How the family wrote it themselves.')),
 'johan-wedding-day': dict(h=L, t="6 May 1842. The Sønder Alslev church book recorded the marriage at the time.",
   against=('Against it', 'A 1902 Waupaca anniversary story gives 5 May 1842, and the 1902 papers disagree about the day of the party.')),
 'antonia-birthday': dict(also="Her 1914 obituary gives 23 January 1824.", h=L, t="22 January 1824. Her baptism certificate, copied from the parish book in 1875, gives the 22nd for her birth and the 23rd for her baptism.",
   against=('Against it', 'Her 1914 obituary says 23 January, which is her baptism day.')),
 'john-zbytovsky-birth-year': dict(add=[("Hamburg emigrant list, July 1875", "It gives his age as 16.", "discoveries.html?view=records&photo=img-yr2at4dqdm.jpg", "See the record")], also=None, h=U, t="Three records give three answers. His 1875 passport gives 1857, the Hamburg emigrant list that July gives his age as 16, which means born in 1858 or 1859, and his gravestone gives 1860.",
   against=('Still missing', 'The Jimramov parish entry for his birth.')),
 'school-district-17': dict(h=U, t="The 1900 census puts both households in School District 17, Custer County: Ella and Joseph Bobier in dwelling 27, Margaret and Nelson Neal in dwelling 46. Dwelling numbers alone don't place the homes or show they were neighbours."),
 'berg-school-lunches': dict(h=U, t="Three of the children wrote that Anna packed school lunches for 31 years while Justin drove them to school by horse. They didn't say what was in the lunches."),
 'berg-golden-wedding': dict(h=U, t="The children's account says all eleven came home to Doyon in 1945 for a church service and a noon meal. Anything more is still to be remembered."),
 'peggy-lisbon-school': dict(h=U, t="Peggy's school cards show three years at Lisbon High, and a 1952 report links Clifford Hiam to Lisbon. Nothing shows they were there at the same time."),
 'three-family-spellings': dict(h=U, t="The same couple is Gorgeson in 1880, Yorkson in the 1902 papers and Georgson on their gravestone. None of these shows which spelling they used themselves."),
 'two-marys-name': dict(h=U, t="The 1880 and 1920 censuses show a Mary in two generations of Frank Dailey's family. They don't say why the name was chosen."),
 'clifford-balloon': dict(h=U, t="The 1952 Associated Press story says Clifford Hiam of Lisbon returned one of the cosmic-ray balloons sent up on 21 August. It doesn't say where he found it or whether he got the $10."),
 'ethel-husband-name': dict(h=L, t="Gorman Highum. Her 1929 marriage and her mother's 1960 obituary both give Gorman.",
   against=('Still unknown', 'Whether the Philip G. beside an Ethel in the 1930 census is the same man under his first name.')),
 'justin-grafton': dict(h=U, t="The family account says he worked three years on his sister's farm near Grafton, but doesn't name her. John Colson farmed just south of Grafton in 1910, and was probably married to one of Justin's older sisters.",
   against=('Still unknown', 'The 1910 atlas is too late to place Justin there.')),
 'hoisington-section-35': dict(h=U, t="Albert S. Hoisington's patent, the 1889 tax list and the 1893 foreclosure notice all describe land in section 35. In 1892 \"Jas.\" Hoisington is taxed for part of the same land, and no record shows a sale."),
 'hoisington-mill-boy': dict(h=L, t="Probably one of Isaac and Margaret's younger sons. The paper says a little son of Mr. Hoisington of Battle Creek, where the family's sawmill was.",
   against=('Still unknown', 'Which son. The paper gives no name.')),
 'jenny-photo-edge': dict(h=U, t="Part of someone shows at the edge of the first picture. Nothing on the copies we have names them."),
 'michael-wunder-parish': dict(h=U, t="A 1731 baptism at Lichtenau is indexed as Johann Michäel Wunders, but the Moor colony lists say Michael came from the Kurpfalz, the Palatinate. They may be two different men.",
   against=('Still missing', 'The original Lichtenau entries, with their witnesses.')),
 'two-asahels': dict(h=L, t="Probably yes. A second son was named Asahel in December 1749, and families often reused the name of a child who had died.",
   against=('Against it', 'Southington Genealogies prints the first Asahel\'s death as 6 February 1755, after his brother was born. It may be a misprint.')),
 'dailey-grandsons': dict(h=U, t="The 1880 census lists James, 13, and Barney, 11, as grandsons of Barney and Jane Dailey, born in Wisconsin, but names no parent. Barney and Jane had more than one son.",
   against=('Still unknown', "Whether the Barney, 12, in Edward and Mary Dailey's household next door is the same boy.")),
 'stanley-birth-year': dict(h=L, t="Late 1911 or early 1912, so 1911 fits. The family's entry gives 1911, and his ages in 1925 and 1940 fit a birth between April 1911 and April 1912.",
   against=('Against it', 'His age in the 1930 census points a year later.')),
 'james-hoisington-wife': dict(h=U, t="The 1931 Hoisington book says James married Della Poland. In 1900 his wife was Frances A., married 25 years, with ten children born. Frances may be Della under another name, or a second wife.",
   against=('Still missing', "The daughters' marriage records, which would name their mother.")),
 'georgsen-ship-children': dict(h=U, t="The 1863 Hamburg list names Johan and Gjertrud with nine younger Georgsens, and the page is cut off after them. The Danish censuses suggest ten children by then.",
   against=('Still missing', 'The next page of the Hamburg list.')),
 'georgsen-glasgow-ship': dict(h=U, t="The Hamburg list sent them by the Best Bower to Leith, and the family says they landed at Quebec in 1863. The ship from Glasgow hasn't been found."),
 'margaret-ferguson-arrival': dict(h=L, t="By 1852, when she married Isaac Hoisington in Iowa.",
   against=('Against it', 'A 1910 census entry that is probably hers seems to say 1865, which cannot be right if she married in Iowa in 1852.')),
 'maria-barbara-father': dict(h=L, t="Probably Johann Nickel Zimmermann. In 1798 the widower Nikolaus Zimmermann, 64, had a daughter Maria Barbara, 28, and Johann Nickel was baptized in 1734, which fits his age.",
   against=('Still unknown', 'His brother Georg Henrich is less likely but not ruled out. The full 1798 household is not in the index.')),
 'enid-retirement': dict(h=L, t="August 1963. Her daughter Audrey's 2005 obituary says so.",
   against=('Against it', "Enid's 1979 obituary says 1965, with Tom dying two years later. Tom died in October 1963, so that account can't be right on both counts.")),
 'bertie-birth-order': dict(h=U, t="A 1983 Butte paper calls her the seventh of 15 children, and a 1987 Salinas paper the fifth of 13. Both probably came from the family, and neither is better supported."),
 'peter-hiam-birthday': dict(h=L, t="23 April 1876. His baptism at Utica Lutheran Church was written down that year.",
   against=('Against it', 'His 1937 obituary, written 61 years later, says 12 April.')),
 'berg-wedding-year': dict(h=L, t="About 1894. The family's account gives 12 June 1894, and three censuses fit a wedding between June 1894 and March 1895.",
   against=('Against it', "The 1945 golden wedding notice and Justin's 1957 obituary both say 12 June 1895.")),
 'colsen-sister': dict(h=U, t="A 1912 notice calls Mrs. John Colsen of Grafton the sister of Mrs. N. C. Olson, also Justin's sister. Two older sisters had left the family page in Sweden, Ingeborg and Elin Christina, and no record gives Mrs. Colsen's first name."),
 'photo-89k98dgixm': dict(need="Kirsten sits with five of her daughters at her 90th birthday. Can you name one of them, counting from the left?"),
 'photo-b5uuexs9tm': dict(need="The seated couple may be Jan and Marie. Can you name anyone else, or say what's written on another copy?"),
 'photo-b8yvksch4e': dict(t="It may be Julius Jung, but nothing on the photo names him, and a uniform alone can't show that he served.", also=None, h=U, need="Is this Julius Jung? A date, a studio mark or writing on the back would help."),
 'photo-y86j3fn3d4': dict(need="The caption names two families. Can you point to one person by row and position, and say how you know them?"),
}
esc = lambda s: html.escape(s, quote=True)
SEE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg> '
NONE = '<span class="rec-none">No copy here yet</span>'
def link(h, lab): return '<a class="rec-see" data-me25 href="%s">%s%s</a>' % (esc(h), SEE, lab)
def books():
    s = open('discoveries-data.js', encoding='utf-8').read(); return s
def block(b, id):
    m = M[id]
    def one(o, n, c):
        assert c.count(o) == 1, (id, o[:60], c.count(o)); return c.replace(o, n)
    b = b.replace('<span class="lab">What we need</span>', '')
    if m.get('need'): b = re.sub(r'(<p class="my-need">).*?(</p>)', lambda x: x[1] + esc(m['need']) + x[2], b, count=1)
    if id.startswith('photo-'): b = b.replace(NONE, '')
    if m.get('h'):
        r = re.compile(r'<h3>(?:What that suggests <span class="tag">\(not proof\)</span>|What seems likely|What we don&#x27;t know)</h3><p class="inf">(.*?)</p>(?:<p class="inf inf-alt">.*?</p>)?', re.S)
        if not r.findall(b):   # a question with no guess section yet: "What remains open" becomes it, or it goes under the records
            sec = '<h3>%s</h3><p class="inf">%s</p>' % (esc(m['h']), esc(m['t']))
            if '<h3>What remains open</h3>' in b:
                b = re.sub(r'<h3>What remains open</h3><p>.*?</p>', lambda x: sec, b, count=1, flags=re.S)
            else:
                i = b.index('<h3>What the records say</h3>'); j = b.index('</ul>', b.index('<ul class="src"', i)) + 5
                b = b[:j] + sec + b[j:]
        assert len(r.findall(b)) == 1, id
        t = esc(m['t']) if m.get('t') else r.search(b)[1]
        alt = '<p class="inf inf-alt"><b>%s:</b> %s</p>' % (esc(m['against'][0]), esc(m['against'][1])) if m.get('against') else ''
        b = r.sub(lambda x: '<h3>%s</h3><p class="inf">%s</p>%s' % (esc(m['h']), t, alt), b)
    for k, v in (m.get('rows') or {}).items():
        if not v: continue
        i = b.index('<b>' + esc(k)); j = b.index('</li>', i); seg = b[i:j]
        new = re.sub(r'<span class="rec-none">No copy here yet</span>|<a class="rec-see" data-me25.*?</a>', lambda x: link(*v), seg)
        assert 'data-me25' in new, (id, k); b = b[:i] + new + b[j:]
    for k, v in (m.get('rowtext') or {}).items():
        b = re.sub(r'(<b>' + re.escape(esc(k)) + r'</b>).*?(<span class="rec-(?:see|none)")', lambda x: x[1] + esc(v) + x[2], b, count=1)
    b = re.sub(r'<li data-me25-add>.*?</li>', '', b, flags=re.S)
    add = ''
    for t, x, h, lab in m.get('add') or []:
        if h and h.startswith('STORY:'): h = 'discoveries.html?view=stories&book=%d' % BOOK[h[6:]]
        add += '<li data-me25-add><span class="rec"><span class="rec-tx"><b>%s</b>%s%s</span></span></li>' % (esc(t), esc(x), link(h, lab) if h else NONE)
    if add: i = b.index('<ul class="src">'); j = b.index('</ul>', i); b = b[:j] + add + b[j:]
    if 'also' in m:   # Desk 25 Dec: no repeat of the graded line under "What we've also found"
        sec = re.compile(r'<h3>What we’ve also found</h3><p class="inf">.*?</p>\s*', re.S)
        assert len(sec.findall(b)) <= 1, id
        b = sec.sub(lambda x: '' if m['also'] is None else '<h3>What we’ve also found</h3><p class="inf">%s</p> ' % esc(m['also']), b)
    if m.get('next'): b = re.sub(r'(<ul class="next">).*?(</ul>)', lambda x: x[1] + ''.join('<li>%s</li>' % esc(n) for n in m['next']) + x[2], b, count=1, flags=re.S)
    return b
BOOK = {}
bk = open('discoveries.html', encoding='utf-8').read()
D = open('discoveries-data.js', encoding='utf-8').read()
mm = re.search(r'STORIES\s*=\s*(\[)|"stories":\s*(\[)', D)
def load_books():
    # the stories array in the order the page numbers them (?book=N)
    dec = json.JSONDecoder()
    for m in re.finditer(r'\[\{"y":', D):
        try: arr, _ = dec.raw_decode(D[m.start():])
        except ValueError: continue
        if len(arr) > 40 and 't' in arr[0]: return {x['t']: i for i, x in enumerate(arr)}
    raise SystemExit('stories not found')
BOOK = load_books() if any(t[2].startswith('STORY:') for m in M.values() for t in m.get('add') or [] if t[2]) else {}
CSS_A, CSS_Z = '/* MYST-EVIDENCE-25DEC */', '/* MYST-EVIDENCE-25DEC-END */'
CSS = CSS_A + ' .my .inf-alt{margin-top:.35em} .my a.rec-see{text-decoration:underline;text-underline-offset:2px;min-height:28px} ' + CSS_Z
s0 = s = open('mysteries.html', encoding='utf-8').read()
n = 0
MISSING = []
COUNCIL = json.load(open('tools/mysteries/council_31dec.json', encoding='utf-8'))['q'] if os.path.exists('tools/mysteries/council_31dec.json') else {}
def sub(x):
    global n
    if x[1] in COUNCIL: n += 1; return x[0]   # 31 Dec: worded by tools/mysteries/council_31dec.json
    if x[1] not in M:   # a mystery added after the wording file: left as it is, listed for Research
        MISSING.append(x[1]); return x[0]
    n += 1; return block(x[0], x[1])
s = re.sub(r'<details class="my" id="([^"]+)".*?</script>', sub, s, flags=re.S)
s = re.sub(re.escape(CSS_A) + '.*?' + re.escape(CSS_Z), '', s, flags=re.S)
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
out = {'mysteries.html': (s0, s)}
d0 = d = bk
d = d.replace("if (m.need) { var lb = document.createElement('b'); lb.textContent = 'What we need'; n.append(lb, document.createTextNode(m.need)); }", "if (m.need) n.textContent = m.need;   /* FQC-034 */")
out['discoveries.html'] = (d0, d)
p0 = p = open('mysteries-page.js', encoding='utf-8').read()
out['mysteries-page.js'] = (p0, p)
bad = 0
for f, (a, b) in out.items():
    if a != b:
        bad = 1
        if not CHECK: open(f, 'w', encoding='utf-8').write(b)
    print(f, 'up to date' if a == b else ('would change' if CHECK else 'updated'))
print(n, 'questions' + ('; no wording yet (left as is): ' + ', '.join(MISSING) if MISSING else '')); sys.exit(CHECK and bad)
