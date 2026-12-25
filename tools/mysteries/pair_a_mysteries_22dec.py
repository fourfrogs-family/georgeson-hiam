#!/usr/bin/env python3
# PAIR-A-MYSTERIES-22DEC: the 17 Research-Desk-approved question drafts from the Pair A identity return (22 Dec 2026),
# hand-applied to mysteries.html (solve_page.py cannot rebuild the page: it fails on main). Six new questions; eleven
# existing ones get a "What we have also found" note and a new ask. Held on purpose: the 1940 five-year-old and
# Audrey's recipes (privacy), and missing-fourteen stays. Usage: python3 tools/mysteries/pair_a_mysteries_22dec.py mysteries.html
import re, json, html, sys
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
 block('ethel-husband-name', 'hiam', 'What full name did Ethel\u2019s husband use?', 'A wedding program or signed photo', 'Names that differ',
   [('Their marriage, December 1929', 'Ethel Lee married Gorman Highum.'),
    ('1930 census, Arendahl, Minnesota', 'An Ethel is listed beside a Philip G. in the family next to the Lees.'),
    ('Her mother\u2019s obituary, 1960', 'Names her as Mrs. Gorman (Ethel) Highum.')],
   'Philip G. and Gorman may be the same man, if Gorman was the name he went by. Nothing yet shows that.',
   'Are the Ethel and Philip G. of 1930 the newlyweds? A wedding program or a signed photograph showing both names would help.',
   ['A wedding program, invitation or announcement.', 'A signed photograph of the couple.'],
   [('wheel.html?person=P038', 'Ethel\u2019s father, Thomas Edward Lee, on the Family Wheel')], 'P038'),
 block('justin-grafton', 'berg', 'Which sister took Justin in near Grafton?', 'A letter or an address', 'No record names the household',
   [('Ramsey County, North Dakota 1883–1983, volume 1, page 62', 'The family’s account says Justin came in April 1885, took the train to Grafton and worked three years as a farmhand on his sister’s farm. It doesn’t name her.'),
    ('County atlas, 1910', 'Names John Colson on a farm just south of Grafton. He is probably the John Colsen who married one of Justin’s older sisters. The map is too late to place Justin there.')],
   'Justin may have lived near Grafton with his sister\u2019s household between 1885 and 1892. No record says so yet.',
   'Does a letter, an address or an account of his work name the household he lived with?',
   ['Letters or postcards addressed to Justin near Grafton.', 'A work record or church entry from Grafton, 1885 to 1892.'],
   [('wheel.html?person=P024', 'Carl Justin Berg on the Family Wheel')], 'P024'),
 block('hoisington-section-35', 'georgeson', 'Which members of the family signed for the land in section 35?', 'A deed or tax receipt', 'Two records overlap',
   [('Albert S. Hoisington\u2019s homestead, 1889 to 1893', 'His land patent, the 1889 tax list and the 1893 foreclosure notice all describe the same land in section 35.'),
    ('Tax list, 1892', 'Lists \u201cJas.\u201d Hoisington for land in section 35 that overlaps part of Albert\u2019s.')],
   'The land may have passed from Albert to James Hoisington, or the tax list may be mistaken. No record shows a sale.',
   'Does a tax receipt or a deed name who bought the land, and when?',
   ['Custer County deed records for section 35, 1887 to 1895.', 'Tax receipts kept by the family.'],
   [('wheel.html?person=P052', 'Isaac Earl Hoisington on the Family Wheel')], 'P052'),
 block('hoisington-mill-boy', 'georgeson', 'Who was the boy hurt at the mill on Battle Creek?', 'A letter or a family story', 'The paper gives no name',
   [('News item, October 1883', 'A little son of Mr. Hoisington, living on Battle Creek, was caught in a sawmill belt and broke his leg below the knee. The boy is not named.'),
    ('News item, June 1884', 'Mr. Hoisington finally had his sawmill running on Battle Creek.')],
   'He was probably one of Isaac and Margaret\u2019s younger sons. The paper does not say which.',
   'Can you match the injury to a family letter, a school absence or a story about his recovery?',
   ['Family letters from Battle Creek, 1883 and 1884.', 'A doctor\u2019s or school record from that autumn.'],
   [('wheel.html?person=P052', 'Isaac Earl Hoisington on the Family Wheel')], 'P052'),
 block('jenny-photo-edge', 'rosenow', 'Who is just inside the edge of Jenny\u2019s photograph?', 'A wider print', 'Only part of the person shows',
   [('Jenny\u2019s portraits', 'The first picture shows part of someone else at the edge. The portraits help to identify Jenny only.')],
   'Someone stood beside Jenny when the first picture was taken. Nothing on the copies we have names them.',
   'Could you share a wider print, or a note on the back, showing who stood beside her?',
   ['A wider print of the same picture.', 'Writing on the back of any copy.'],
   [('wheel.html?person=P011', 'Johanna \u201cJenny\u201d Raymann on the Family Wheel')], 'P011'),
 block('michael-wunder-parish', 'hiam', 'Which German parish did Michael leave for the Volga?', 'An older family paper', 'Two records may be two men',
   [('Baptism, Lichtenau, 1731', 'A baptism is indexed under the name Johann Michäel Wunders. Lichtenau then belonged to Hanau-Lichtenberg.'),
    ('Moor colony lists, 1767 to 1798', 'Report Michael at Moor as coming from the Kurpfalz, the Palatinate.')],
   'The Lichtenau baby and the Michael at Moor may be two different men.',
   'Does an older family paper name a parish, his parents or his wife before the journey?',
   ['The original Lichtenau baptism and marriage entries, with their witnesses.', 'Any family paper from before the move to the Volga.'],
   [('wheel.html?person=P023', 'Henry Wunder on the Family Wheel')], 'P023'),
]

def blk(slug):
    i = s.find('id="%s"' % slug); assert i > 0, slug
    i = s.rfind('<li', 0, i); j = s.find('</details></li>', i) + 15
    return i, j

def enrich(slug, note, need, extra=None):
    global s
    i, j = blk(slug); b = s[i:j]; ob = b
    add = '<h3>What we\u2019ve also found</h3><p class="inf">%s</p>\n            ' % E(note)
    assert "<h3>Records we're looking for</h3>" in b, slug
    b = b.replace("<h3>Records we're looking for</h3>", add + "<h3>Records we're looking for</h3>", 1)
    if need:
        b = re.sub(r'(<p class="my-need"><span class="lab">What we need</span>).*?(</p>)', lambda m: m.group(1) + E(need) + m.group(2), b, count=1)
        m = re.search(r'<script type="application/json" class="my-data">(.*?)</script>', b, re.S)
        d = json.loads(m.group(1)); d['form']['ask'] = need
        sep = (', ', ': ') if '": ' in m.group(1) else (',', ':')
        b = b[:m.start(1)] + json.dumps(d, ensure_ascii=False, separators=sep) + b[m.end(1):]
    if extra: b = extra(b)
    assert b != ob
    s = s[:i] + b + s[j:]

if 'id="ethel-husband-name"' not in s:
    enrich('photo-y86j3fn3d4', 'The caption names people from two families. Two of them are called Edward, a generation apart.',
           'Please point to one person by row and position, and tell us how you recognize them. A census alone can\u2019t place a face.')
    enrich('photo-89k98dgixm', 'Kirsten sits with five of her daughters at her 90th birthday in 1946. That makes six places, and family ties alone can\u2019t tell us who sits where.',
           'Can you name one person, counting from the left, or share a second picture with names on it?')
    enrich('photo-b5uuexs9tm', 'Six people stand at the back, two are seated and two are in front. Jan Antonín Raimann and Marie Bolehovská are possible for the seated couple, not confirmed.',
           'Can you point out one person, or share what is written on another copy?')
    enrich('photo-b8yvksch4e', 'The young man may be Julius Jung. A uniform alone can\u2019t show who he was, or that he served.',
           'Can you share a date, a studio mark, an inscription or another signed portrait?')
    def kfix(b):
        b = b.replace('She was probably born during the crossing, nine days before the ship reached Quebec, and Quebec was written down as her birthplace because that was where the family landed.',
                      'Her papers give 4 August, nine days before the family landed at Quebec. Where the family was that day is still open.')
        b = b.replace('Right. She was born nine days before the ship reached Quebec, so probably at sea. The arrival list may say.',
                      'Right. She was born nine days before the family landed at Quebec. Where they were that day is the open question.')
        b = b.replace('She was born on 4 August and the ship landed on the 13th, so she was probably born on board.',
                      'She was born on 4 August and the family landed on the 13th. Where they were on the 4th is still open.')
        return b
    enrich('katherine-birthplace', 'A Liverpool newspaper of 4 August 1909 reports the Lake Michigan sailing east on 3 August, which does not fit the family\u2019s crossing. A Montreal Star of 20 July 1909 is worth comparing.',
           'Which date or ship was remembered differently? A ticket, an arrival stamp or a dated letter from Quebec could place the family.', kfix)
    enrich('antonia-birthday', 'Her 1914 obituary gives her birthday as 23 January 1824. Her baptism record gives 22 January for her birth and 23 January for her baptism.',
           'Do you have a prayer book or a family calendar that shows which day the family kept?')
    enrich('john-zbytovsky-birth-year', 'The Beroun reports of 27 January and 3 February 1928 and a later typed copy are not three separate accounts. Between them they give both 1857 and 1860.',
           'Can you share a dated birthday note with his age? We\u2019ll compare it with the parish entry before changing his birth year.')
    enrich('amelia-potato-race', 'In 1925 Amelia Wunder tied with Sarah Stroh on six points. The school and her age fit our Amelia, but the column doesn\u2019t name her parents.',
           'Can you share a class list or a school photo that names her family?')
    enrich('amelia-birthday', 'The family records now use 17 May 1911. 19 May is also recorded.',
           'Is there a family announcement or a birth entry that settles which day it was?')
    enrich('josef-song', 'The page shows who wrote the words out. That need not be the person who composed the song.',
           'Can you share a second copy with a heading, or the name of the tune?')
    enrich('johan-wedding-day', 'Johan and Gjertrud celebrated sixty years of marriage in Waupaca in May 1902. The accounts of that party disagree on the day of the week.', None)
    end = s.rindex('</ul>', 0, s.index('id="dk-end"'))   # last question of #my-list (06 F-my-a: not the "Who to ask" list below)
    end = s.rindex('</li>', 0, end) + 5
    s = s[:end] + '\n\n      ' + '\n\n      '.join(NEW) + s[end:]
    open(F, 'w', encoding='utf-8').write(s); print('written')
else:
    print('already applied')
