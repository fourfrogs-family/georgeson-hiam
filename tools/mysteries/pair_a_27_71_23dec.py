#!/usr/bin/env python3
# PAIR-A-27-71-MYST-23DEC: the Family Mysteries from Pair A continuations 27-71 (Research Desk verdicts, 23 Dec 2026,
# list D): seven new questions and an update to kirsten-children. Records are described in plain words; nobody without
# a profile here is linked. Hand-applied like tools/mysteries/asahel_23dec.py (solve_page.py cannot rebuild the page).
# Idempotent. Usage: python3 tools/mysteries/pair_a_27_71_23dec.py mysteries.html
import json, html, sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
E = lambda t: html.escape(t, quote=True).replace('&#x27;', '&#x27;')
COL = {'berg': '#8C5A2B', 'hiam': '#2E5E4E', 'georgeson': '#3B5B8C', 'rosenow': '#7A3E5C'}
FAM = {'berg': 'Berg family', 'hiam': 'Hiam family', 'georgeson': 'Georgeson family', 'rosenow': 'Rosenow family'}
SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/><path d="M12 8v5M9.500 10.500h5"/></svg>'
WRONG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 21V4"/><path d="M5 4h12l-2.500 4L17 12H5"/></svg>'

def block(id, b, q, s2, s3, recs, sug, need, nxt, links, person):
    rec = ''.join('<li><span class="rec"><span class="rec-tx"><b>%s</b>%s<span class="rec-none">No copy here yet</span></span></span></li>' % (E(t), E(x)) for t, x in recs)
    lk = ''.join('<p class="links"><a href="%s">%s</a></p>' % (E(h), E(t)) for h, t in links)
    data = json.dumps({"ev": [], "form": {"ask": need, "fields": [{"k": "note", "label": "What you know"}], "photo": False, "person": person}}, ensure_ascii=False)
    return ('''<li data-b="%s"><details class="my" id="%s" style="--c:%s">
      <summary>
        <h2 class="q">%s</h2>
        <span class="meta slots"><span class="s1"><b>%s</b></span><span class="s2">%s</span><span class="s3">%s</span></span>
        <span class="tog"><span class="o">Read question</span><span class="c">Close question</span></span>
      </summary>
      <div class="my-body">
        <div class="my-band">
          <div class="my-acts"><button type="button" class="act" data-act="share" aria-expanded="false">%s<span>Share what you know</span></button><button type="button" class="act" data-act="wrong" aria-expanded="false">%s<span>This doesn't look right</span></button></div>
          <div class="my-slot"></div>
          <p class="my-need"><span class="lab">What we need</span>%s</p>
        </div>
        <div class="my-cols">
          <div>
            <h3>What the records say</h3>
            <ul class="src">%s</ul>
          </div>
          <div>
            <h3>What that suggests <span class="tag">(not proof)</span></h3><p class="inf">%s</p>
            <h3>Records we're looking for</h3>
            <ul class="next">%s</ul>
          </div>
        </div>
        %s
        <script type="application/json" class="my-data">%s</script>
      </div>
    </details></li>''' % (b, id, COL[b], E(q), FAM[b], E(s2), E(s3), SHARE, WRONG, E(need), rec, E(sug), ''.join('<li>%s</li>' % E(n) for n in nxt), lk, data))


NEW = [
  block('dailey-grandsons', 'georgeson', 'Who were James and Barney\u2019s parents?',
    'A baptism record', 'An open question',
    [('1880 census, Barney and Jane Dailey\u2019s household, St. Lawrence', 'Lists two Wisconsin-born grandsons, James, 13, and Barney, 11. No parent is named for either boy.'),
     ('1880 census, Edward and Mary Dailey\u2019s household', 'On the next page, Edward and Mary have sons Frank, 13, and Barney, 12.')],
    'Barney and Jane had more than one son, so the boys could belong to Edward or to another son. The same name and a similar age in two households is not enough to say the two Barneys are one boy.',
    'Does a Wisconsin baptism record name the parents of James and Barney, the grandsons living with Barney and Jane Dailey in 1880?',
    ['Catholic baptism registers for St. Lawrence and Waupaca County, 1866 to 1870, which often name grandparents or godparents.'],
    [('wheel.html?person=P600', 'Barney Dailey on the Family Wheel'), ('wheel.html?person=P028', 'His son Edward')], 'P600'),
  block('stanley-birth-year', 'berg', 'Was Stanley Berg born in 1911 or 1912?',
    'A birth or baptism record', 'Two records disagree',
    [('Ramsey County history, 1983, page 63', 'The family\u2019s own entry for Stanley gives 1911.'),
     ('1925, 1930 and 1940 censuses', 'His ages in 1925 and 1940 fit a birth between April 1911 and April 1912. His age in 1930 points a year later.')],
    'Most of the records point to late 1911 or early 1912. The family account\u2019s 1911 fits them; the 1930 age looks like a slip.',
    'Does a birth certificate, baptism or family Bible give Stanley Berg\u2019s birth date?',
    ['North Dakota birth records for Ramsey County, 1911 and 1912.', 'Baptism registers of the Bergs\u2019 church near Doyon.'],
    [('wheel.html?person=P024', 'His father, Justin Berg, on the Family Wheel'), ('wheel.html?person=P025', 'His mother, Anna Maria Aronson')], 'P024'),
  block('james-hoisington-wife', 'georgeson', 'Was the mother of James Hoisington\u2019s children Della or Frances?',
    'A marriage or funeral record', 'Two records disagree',
    [('The Hoisington family book, 1931', 'Says James, the eldest son of Isaac and Margaret, married Della Poland.'),
     ('1900 census, South Dakota', 'Lists James M. Hoisington with his wife Frances A., married 25 years, and four children at home: Maude, Roy, Lilly and Elsie. Frances reported ten children born and nine living.')],
    'Frances may be Della under another name, a second wife, or the census may be wrong. Neither record settles which woman was the children\u2019s mother.',
    'Does a marriage or funeral record give Maude\u2019s mother as Frances, Della or another name?',
    ['Marriage records for Maude, Lillian and Elsie, which would name their parents.', 'A family Bible page with the girls\u2019 births.'],
    [('wheel.html?person=P052', 'His father, Isaac Earl Hoisington, on the Family Wheel'), ('wheel.html?person=P053', 'His mother, Margaret Ferguson')], 'P052'),
  block('georgsen-ship-children', 'georgeson', 'Were ten Georgsen children on one ship?',
    'The next page of the ship list', 'An open question',
    [('Hamburg emigrant list, 23 May 1863', 'Lists Johan and Gjertrud with nine younger Georgsens: Dorthe, Karen, Maren, Hans, Hanne, Ane, J\u00f8rgen, Niels and Johan. The page is cut off after them.'),
     ('Danish censuses, 1850 to 1860', 'Three households at S\u00f8nder Alslev and Karleby list nine children who are probably different people. With the Johan on the ship, that makes ten.')],
    'The family may have had ten children by 1863, but the records do not yet show all of them sailing together. Lars followed a year later.',
    'Does a confirmation, marriage or church entry give the Danish baptismal names of the Georgsen daughters known in America as Caroline, Dorothy and Mary?',
    ['The continuation of the Hamburg list after the Georgsen entries.', 'Danish confirmation registers, about 1860, for the older children.'],
    [('wheel.html?person=P142', 'Johan Frederik Georgsen on the Family Wheel'), ('wheel.html?person=P143', 'Gjertrud Hansdatter')], 'P142'),
  block('georgsen-glasgow-ship', 'georgeson', 'Which ship took the Georgsens on from Glasgow?',
    'A passenger list or letter', 'An open question',
    [('Hamburg emigrant list, 23 May 1863', 'Lists the family for the steamship Best Bower to Leith in Scotland, with New York written as the destination.'),
     ('Family anniversary account', 'Says they landed at Quebec in 1863 and came to Waupaca in 1864.')],
    'From Leith they went overland to Glasgow. The ship they took from there has not been found. New York on the Hamburg list was a planned destination, not proof of where they landed.',
    'Does anyone know which ship the Georgsens sailed on from Glasgow, or have a letter about the crossing?',
    ['Quebec passenger lists for summer 1863.', 'Sailings from Glasgow to Quebec, June and July 1863.'],
    [('wheel.html?person=P142', 'Johan Frederik Georgsen on the Family Wheel'), ('wheel.html?person=P140', 'His son Lars, who came a year later')], 'P142'),
  block('margaret-ferguson-arrival', 'georgeson', 'When did Margaret Ferguson come to the United States?',
    'An immigration or census record', 'Two records disagree',
    [('Iowa marriage index, 1852', 'Margaret C. Ferguson married Isaac Hoisington in Iowa on 18 August 1852.'),
     ('1910 census, California', 'An entry that is probably hers gives her year of arrival as what looks like 1865, thirteen years after that wedding.')],
    'The 1865 may be a misreading or a mistake by whoever answered. If the 1910 entry is hers, it cannot be right as written.',
    'Does an earlier census or a family record say when Margaret came from Canada?',
    ['The 1900 and 1920 censuses, which also asked the year of immigration.', 'Her death record, which may name her birthplace and parents.'],
    [('wheel.html?person=P053', 'Margaret on the Family Wheel'), ('wheel.html?person=P052', 'Her husband Isaac')], 'P053'),
  block('maria-barbara-father', 'hiam', 'Was Maria B. Zimmerman the daughter of Johann Nickel Zimmermann?',
    'The full 1798 census page', 'An open question',
    [('Moor colony census, 1798 (index)', 'The household of Nikolaus Zimmermann, a widower of 64, lists his daughter Maria Barbara, 28. Four other members of the household are not shown in the index.'),
     ('Simmern baptism register, 1734', 'Johann Nickel Zimmermann was baptized at Mutterschied on 11 April 1734, which fits a man of 64 in 1798.')],
    'The 1798 household points to Johann Nickel as her father. His brother Georg Henrich is less likely but not ruled out. Her marriage to Georg Peter Moor comes from a family tree only.',
    'We still need the full 1798 page and a record of Maria Barbara\u2019s marriage. Do you have either?',
    ['The complete 1798 Moor census household.', 'The Moor marriage records, or the 1811 Moor census.'],
    [], ''),
]

KIRSTEN = [
    ('<span class="s2">The name of a child who died young</span>', '<span class="s2">Children who died young</span>'),
    ('Does the family know the names of all of Kirsten&#x27;s children?', 'Does a baptism register, family Bible or cemetery list name children of Lars and Kirsten who died before 1900?'),
    ('"ask": "Does the family know the names of all of Kirsten\'s children?"', '"ask": "Does a baptism register, family Bible or cemetery list name children of Lars and Kirsten who died before 1900?"'),
    ('The number born is hard to read: 11 or 12.', 'The number born may read 14, but it needs a second reader.'),
    ('We count ten who grew up and probably eleven born. The 1900 census already says ten were living, and the same ten are named in 1930, so one child probably died young before 1900. The 1910 figure of eleven living looks like a slip. The 1950 story&#x27;s ten matches the ten who grew up.',
     'Ten children grew up: the 1900 census says ten were living, and the same ten are named in 1930. Cassie&#x27;s 1941 birth record counts 11 living and 2 who had died by her birth in 1895. If it was filled in as directed, Kirsten had 13 children by then and 14 once Irving was born in 1898, so four may have died young. That would fit a 1900 figure of 14 born. The later counts of ten and eleven look like the children who grew up, not every birth.'),
    ('<li>Waupaca County death records, 1874 to 1900.</li>', '<li>Waupaca County death records, 1874 to 1900.</li><li>Baptism registers of the Waupaca churches, 1874 to 1900.</li>'),
]
CASSIE_EV = {"f": "img-mca2jhbyh7.jpg", "t": "Delayed birth record of Cassie Elizabeth Georgson", "k": "Birth record", "kd": "1941",
             "c": "In 1941 Louie Georgson swore to his sister Cassie's birth to Lars Georgson and Kate Rasmussen of the Town of Waupaca, reporting 11 of Kate's children living and two who had died.",
             "sx": "Source: State of Wisconsin, Original Birth Record \u2014 Delayed, Form 121, Waupaca County, Town of Waupaca; sworn 11 August 1941.",
             "pp": [["Lars Hendrik Johansen Georgsen", "P140"], ["Kirsten \"Kate\" Rasmussen", "P141"]]}
SEE = '<span class="rec-see"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg> See it</span>'

done = 0
for id_, html_ in [(n.split('id="')[1].split('"')[0], n) for n in NEW]:
    if 'id="%s"' % id_ in s: done += 1; continue
    end = s.rindex('</ul>', 0, s.index('id="dk-end"'))
    end = s.rindex('</li>', 0, end) + 5
    s = s[:end] + '\n\n      ' + html_ + s[end:]

i = s.index('id="kirsten-children"'); a = s.rindex('<li', 0, i); b = s.index('</details></li>', i)
k = s[a:b]
if 'img-mca2jhbyh7.jpg' not in k:
    for o, n in KIRSTEN:
        if o not in k: sys.exit('kirsten-children: text not found: ' + o[:60])
        k = k.replace(o, n)
    li = ('<li><button type="button" class="rec" data-ev="4"><span class="rec-img"><img src="img-mca2jhbyh7.jpg" alt="" loading="lazy" /></span>'
          '<span class="rec-tx"><b>Cassie&#x27;s delayed birth record, sworn 1941</b>Her brother Louie gave 11 of Kate&#x27;s children living and 2 who had died, '
          'counted as of Cassie&#x27;s birth in 1895, as the form directs.' + SEE + '</span></button></li>')
    j = k.index('</ul>', k.index('<ul class="src">')); k = k[:j] + li + k[j:]
    m0 = k.index('<script type="application/json" class="my-data">') + len('<script type="application/json" class="my-data">')
    m1 = k.index('</script>', m0)
    d = json.loads(k[m0:m1]); d['ev'].append(CASSIE_EV)
    k = k[:m0] + json.dumps(d, ensure_ascii=False) + k[m1:]
    s = s[:a] + k + s[b:]
else:
    done += 1
if done == len(NEW) + 1: print('already applied')
else:
    open(F, 'w', encoding='utf-8').write(s); print('written')
