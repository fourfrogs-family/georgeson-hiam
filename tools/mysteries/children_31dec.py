#!/usr/bin/env python3
"""Family Mysteries: two questions where the records disagree on how many children a mother had (31 Dec 2026).

    python3 -I tools/mysteries/children_31dec.py [--check]        from the archive's root; safe to run again

Halley's rule, 14 Dec 2026: the Wheel shows the best-supported number, and the disagreement goes here with every source.
Adds antonia-children and lucie-children after the last question. The words above the answer, and Kirsten's corrected
question, are in council_31dec.json. Then run council_31dec.py, wheel_solve_link.py and tools/version_tags.py.
"""
import html, json, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CHECK = '--check' in sys.argv
s0 = s = open('mysteries.html', encoding='utf-8').read()
C = json.load(open('tools/mysteries/council_31dec.json', encoding='utf-8'))['q']
A = open('album-records-data.js', encoding='utf-8').read()
E = lambda t: html.escape(t, quote=True)
ACTS = re.search(r'<div class="my-acts">.*?</div>', s, re.S)[0]
SEE = re.search(r'<span class="rec-see"><svg(?:(?!</span>).)*</svg> See it</span>', s, re.S)[0]

def record(f):   # the picture's own title, caption and source, as Family records shows them
    d = json.JSONDecoder().raw_decode(A, A.index('{"f": "%s"' % f))[0]
    return {'f': f, 't': d['t'], 'k': d['k'], 'kd': d['yl'], 'c': d['c'], 'sx': d['sx'], 'pp': [p[:2] for p in d['pp']]}

def block(i, b, fam, col, s2, rows, nxt, links, person):
    q, ev, li = C[i], [], ''
    for t, x, f in rows:
        if f:
            li += '<li><button type="button" class="rec" data-ev="%d"><span class="rec-img"><img src="%s" alt="" loading="lazy" /></span><span class="rec-tx"><b>%s</b>%s%s</span></button></li>' % (len(ev), f, E(t), E(x), SEE)
            ev.append(record(f))
        else:
            li += '<li><span class="rec"><span class="rec-tx"><b>%s</b>%s<span class="rec-none">No copy here yet</span></span></span></li>' % (E(t), E(x))
    data = json.dumps({'ev': ev, 'form': {'ask': q['q'], 'fields': [{'k': 'names', 'label': 'The children you know of'}], 'photo': False, 'person': person}}, ensure_ascii=False).replace('</', '<\\/')
    return '''<li data-b="%s"><details class="my" id="%s" style="--c:%s">
      <summary>
        <h2 class="q">%s</h2>
        <span class="meta slots"><span class="s1"><b>%s</b></span><span class="s2">%s</span><span class="s3">%s</span></span>
        <span class="tog"><span class="o">Read question</span><span class="c">Close question</span></span>
      </summary>
      <div class="my-body">
        <div class="my-band">
          %s
          <div class="my-slot"></div>
          <p class="my-need">%s</p>
        </div>
        <div class="my-cols">
          <div>
            <h3>What the records say</h3>
            <ul class="src">%s</ul>
          </div>
          <div>
            <h3>%s</h3><p class="inf">%s</p><p class="inf inf-alt"><b>%s:</b> %s</p>
            <h3>Records we're looking for</h3>
            <ul class="next">%s</ul>
          </div>
        </div>
        <p class="links">%s</p>
        <script type="application/json" class="my-data">%s</script>
      </div>
    </details></li>''' % (b, i, col, E(q['q']), E(fam), E(s2), E(q['s3']), ACTS, E(q['clue']), li, E(q['h']), E(q['inf']), E(q['alt'][0]), E(q['alt'][1]),
        ''.join('<li>%s</li>' % E(n) for n in nxt), ''.join('<a href="%s">%s</a>' % (E(h), E(t)) for t, h in links), data)

NEW = {
 'antonia-children': lambda: block('antonia-children', 'berg', 'Berg family', '#8C5A2B', "A family's list of children",
  [('Her death certificate, 1914', 'Says seven children, four of them living. Her daughter Anna Zeman gave the facts.', 'img-3s5kqfx4kw.jpg'),
   ('Her funeral record, 1914', 'Zoar Moravian Church also says seven children, four living. It names John, Joseph, Henry and Mrs. Frank Zeman.', None),
   ('1910 census, Waconia', 'Says eight children, five of them living.', 'img-u5hdhuigdq.jpg'),
   ('1900 census, Waconia', 'Says one child, and one living. She was living with that daughter, Anna.', 'img-m5u5wq2t2j.jpg')],
  ['Jimramov baptism registers, 1851 to 1875, Catholic and Evangelical. The daughters were baptized Catholic and the sons Evangelical.',
   'The original Zoar Moravian Church funeral book, Laketown, Minnesota.'],
  [('Antonia on the Family Wheel', 'wheel.html?person=P126'), ('Her husband Joseph', 'wheel.html?person=P125')], 'P126'),
 'lucie-children': lambda: block('lucie-children', 'hiam', 'Hiam family', '#2E5E4E', 'A brother and two sisters',
  [('1900 census, La Crosse', 'Says Lucy had one child, and one living. She was living with that daughter, Agnes.', 'img-8784qfhna2.jpg'),
   ('1880 census, Freeman', 'Lucy has Ida, Agnes and John at home. Anna is not listed.', 'img-pu2jqbrzsz.jpg'),
   ('Agnes’s baptism, 1870', 'Selje, Norway. Names her parents, Jon Jensen and Lucie Eriksdatter.', 'img-5th445at66.jpg'),
   ('Anna’s baptism, 1873', 'Selje, Norway. Anna Martine Petrine, three years younger than Agnes.', 'img-geizf4rn79.jpg'),
   ('John’s baptism, 1877', 'Freeman, Wisconsin. Son of John J. and Lucie Moldrem.', 'img-wm8biruyeh.jpg')],
  ['A burial record for Anna between 1873 and 1880, in Selje or in Crawford County, Wisconsin.',
   'Marriage or census records for Ida and John Moldrem after 1880.'],
  [('Lucie on the Family Wheel', 'wheel.html?person=P063'), ('Her husband Jon', 'wheel.html?person=P062')], 'P063'),
}
add = [f() for i, f in NEW.items() if 'id="%s"' % i not in s]
if add:
    end = s.rindex('</li>', 0, s.rindex('</ul>', 0, s.index('id="dk-end"'))) + 5
    s = s[:end] + ''.join('\n\n      ' + n for n in add) + s[end:]
print('mysteries.html', 'up to date' if s == s0 else 'would change' if CHECK else 'added %d' % len(add))
if s != s0 and not CHECK: open('mysteries.html', 'w', encoding='utf-8').write(s)
sys.exit(CHECK and s != s0)
