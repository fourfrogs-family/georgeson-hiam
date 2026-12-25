#!/usr/bin/env python3
# KITCHEN-25DEC: five conflicting-records questions for Family Mysteries, from the Kitchen shelf research
# (Research Desk facts: research-desk/verification-cooking-stories-25dec.md).
# Rule (Halley 14 Dec): show the better-supported date, and put both records on Solve a mystery.
# Hand-applied like tools/mysteries/asahel_23dec.py (solve_page.py cannot rebuild the page). Idempotent.
# Usage: python3 tools/mysteries/kitchen_25dec.py mysteries.html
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
    data = json.dumps({"ev": [], "form": {"ask": need, "fields": [{"k": "note", "label": "What you know"}], "photo": False, **({"person": person} if person else {})}}, ensure_ascii=False)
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

STORY = 'discoveries.html?view=stories&branch=%s&book=%d'
NEW = [
 block('enid-retirement', 'hiam', 'Did Enid Ham retire from Gamer\u2019s in 1963 or 1965?',
  'A work record or a family memory', 'Two records disagree',
  [('Her daughter Audrey\u2019s obituary, 2005', 'The Montana Standard, 8 October 2005, says Enid retired in August 1963.'),
   ('Enid\u2019s own obituary, 1979', 'The Montana Standard, 18 September 1979, says she retired in 1965 and that her husband, Tom, died two years later.'),
   ('Tom Ham\u2019s obituary, 1963', 'The Montana Standard, 28 October 1963, reports that he died on 27 October 1963.')],
  'We show August 1963. Tom died in October 1963, so the dates in Enid\u2019s obituary can\u2019t both be right.',
  'Do you have a union card, a retirement notice or a photograph from Enid\u2019s last day at Gamer\u2019s?',
  ['Women\u2019s Protective Union records in Butte, 1963 to 1965.', 'A Butte city directory for 1964 or 1965, which may give her job.'],
  [(STORY % ('hiam', 109), 'Read \u201cLittle pasties for a crowd\u201d')], None),
 block('bertie-birth-order', 'hiam', 'How many brothers and sisters did Bertie Curtis have?',
  'A census page from 1900 or 1910', 'Two accounts disagree',
  [('A Butte newspaper, 1983', 'The Montana Standard, 22 July 1983, calls her the seventh of 15 children.'),
   ('A California newspaper, 1987', 'The Californian, Salinas, 5 December 1987, calls her the fifth of 13.')],
  'Both numbers probably came from the family. Neither one is better supported yet.',
  'Does a family Bible or a letter list Bertie\u2019s brothers and sisters?',
  ['Her mother\u2019s entry in the 1900 or 1910 census, which asked how many children she had.'],
  [(STORY % ('hiam', 108), 'Read \u201cA window seat for Aunt Bertie\u201d')], None),
 block('peter-hiam-birthday', 'hiam', 'Was Peter Hiam born on 12 or 23 April 1876?',
  'A birth record from 1876', 'Two records disagree',
  [('His baptism record, 1876', 'Utica Lutheran Church gives his birth date as 23 April.'),
   ('His obituary, 1937', 'The Kickapoo Scout, 21 October 1937, says 12 April. The age it gives works out to the same day.')],
  'We go by 23 April, because the baptism was written down in 1876. The obituary came 61 years later.',
  'Does a family Bible or a birthday book give Peter\u2019s birthday?',
  ['A Crawford County, Wisconsin, birth record from 1876.', 'His gravestone, if it gives a full date.'],
  [('wheel.html?person=P036', 'His father, Christian Christophersen Hoium, on the Family Wheel')], 'P036'),
 block('berg-wedding-year', 'berg', 'Did Justin and Anna Berg marry in 1894 or 1895?',
  'Their marriage record', 'The records disagree',
  [('Ramsey County, North Dakota 1883\u20131983, volume 1, page 62', 'The family\u2019s account says they married on 12 June 1894 at Lakota, North Dakota.'),
   ('Three censuses, 1900 to 1930', 'The years they gave fit a wedding between June 1894 and March 1895.'),
   ('A golden wedding notice, 1945', 'The Grand Forks Herald, 21 June 1945, gives 12 June 1895.'),
   ('Justin\u2019s obituary, 1957', 'The Grand Forks Herald, 27 November 1957, also gives 12 June 1895.')],
  'We show about 1894. The censuses fit the family\u2019s account better than the newspapers.',
  'Do you have their marriage certificate, a wedding photograph or an anniversary card with a year on it?',
  ['A Nelson County, North Dakota, marriage record from June 1894 or June 1895.'],
  [('mysteries.html#berg-golden-wedding', 'What do you remember about the 1945 gathering?'), ('wheel.html?person=P024', 'Justin on the Family Wheel'), ('wheel.html?person=P025', 'Anna on the Family Wheel')], 'P024'),
 block('colsen-sister', 'berg', 'Which of Justin Berg\u2019s sisters married John Colsen?',
  'A marriage or census record', 'Two sisters could fit',
  [('A silver wedding, 1912', 'The Grand Forks Herald, 22 December 1912, calls Mrs. John Colsen of Grafton the sister of Mrs. N. C. Olson, who was also Justin\u2019s sister.'),
   ('The parish book in Sweden', 'Two older sisters had left the family\u2019s page at Bergerud: Ingeborg, born 10 November 1853, and Elin Christina, born 13 July 1856.')],
  'Earlier notes named Ingeborg, but no record we hold gives Mrs. Colsen\u2019s first name.',
  'Did anyone in the family know Mrs. Colsen\u2019s first name?',
  ['A marriage record from about December 1887.', 'The 1900 census for Grafton, North Dakota, which should give her name and the month and year she was born.'],
  [(STORY % ('berg', 116), 'Read \u201cA silver wedding just before Christmas\u201d'), ('mysteries.html#justin-grafton', 'Which sister took Justin in near Grafton?'), ('wheel.html?person=P024', 'Justin on the Family Wheel')], 'P024'),
]
IDS = ['enid-retirement', 'bertie-birth-order', 'peter-hiam-birthday', 'berg-wedding-year', 'colsen-sister']
add = [n for i, n in zip(IDS, NEW) if 'id="%s"' % i not in s]
if not add:
    print('already applied')
else:
    end = s.rindex('</ul>', 0, s.index('id="dk-end"'))
    end = s.rindex('</li>', 0, end) + 5
    s = s[:end] + ''.join('\n\n      ' + n for n in add) + s[end:]
    open(F, 'w', encoding='utf-8').write(s); print('written', len(add))
