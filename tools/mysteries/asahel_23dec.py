#!/usr/bin/env python3
# ASAHEL-23DEC: one conflicting-records question for Family Mysteries (Halley 23 Dec 2026 made both Asahel
# Hoisingtons public; Research Desk facts from Southington Genealogies p. cxxxvi, sheet Images row 753).
# Rule (Halley 14 Dec): when sources conflict, show both on Solve a mystery. Hand-applied like
# tools/mysteries/pair_a_mysteries_22dec.py (solve_page.py cannot rebuild the page). Idempotent.
# Usage: python3 tools/mysteries/asahel_23dec.py mysteries.html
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

NEW = block('two-asahels', 'georgeson', 'Did the first Asahel Hoisington die before his brother was given his name?',
  'A gravestone or church record', 'Two records disagree',
  [('Asahel Hoisington, born 30 November 1738', 'Southington Genealogies (page cxxxvi) prints his death as 6 February 1755.'),
   ('A second Asahel, born 3 December 1749', 'The same page lists another son named Asahel, born eleven years later to the same parents.')],
  'Families often gave a new baby the name of a child who had died. If that happened here, the first Asahel died before December 1749 and the printed 1755 may be a misprint. The book does not say.',
  'Does a gravestone, a church record or a family Bible give the first Asahel\u2019s death date?',
  ['Southington and Farmington church records of deaths, 1738 to 1755.', 'Gravestones in the old Southington burying grounds.'],
  [('wheel.html?person=P082', 'Their father, John Hoisington, on the Family Wheel'), ('wheel.html?person=P083', 'Their mother, Sarah Templer, on the Family Wheel')], 'P082')
if 'id="two-asahels"' in s:
    print('already applied')
else:
    end = s.rindex('</ul>', 0, s.index('id="dk-end"'))
    end = s.rindex('</li>', 0, end) + 5
    s = s[:end] + '\n\n      ' + NEW + s[end:]
    open(F, 'w', encoding='utf-8').write(s); print('written')
