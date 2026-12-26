#!/usr/bin/env python3
"""One best-evidence date everywhere, and its conflict as a Family Mystery (Halley, 26 Dec 2026: one person had
several births). Research Desk verdicts, 26 Dec 2026.

tools/event_facts.json holds this archive's data:
  text      [[file or pattern, old words, new words], ...] exact wording on pages, in data files and in the tools that build them
  mysteries new entries for mysteries.html, each placed after the entry named in "near"
Run before tools/calendar_dupes_15dec.py, the linker and version_tags.py. Identical in all archives that use it.
Run from the archive root:  python3 -I tools/event_facts_26dec.py [--check]
--check exits 1 if anything would change. Idempotent.
"""
import glob
import html
import json
import re
import sys

CHECK = '--check' in sys.argv
D = json.load(open('tools/event_facts.json', encoding='utf-8'))


def E(t):
    return html.escape(t, quote=True)


SEE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg> '


def mystery(s, m):
    a = s.index('<div class="my-band">', s.index('id="%s"' % m['near'])); acts = s[s.index('<div class="my-acts">', a):s.index('<div class="my-slot">', a)].rstrip()
    li = []; n = 0
    for kind, f, b, t in m['recs']:
        tx = '<b>%s</b>%s' % (E(b), E(t))
        if kind == 'ev':
            li.append('<li><button type="button" class="rec" data-ev="%d"><span class="rec-img"><img src="%s" alt="" loading="lazy" /></span><span class="rec-tx">%s<span class="rec-see">%sSee it</span></span></button></li>' % (n, f, tx, SEE)); n += 1
        elif kind == 'rec':
            li.append('<li><span class="rec"><span class="rec-tx">%s<a class="rec-see" data-me25 href="discoveries.html?view=records&amp;photo=images/%s">%sSee the record</a></span></span></li>' % (tx, f, SEE))
        else: li.append('<li><span class="rec"><span class="rec-tx">%s<span class="rec-none">No copy here yet</span></span></span></li>' % tx)
    alt = '<p class="inf inf-alt"><b>%s:</b> %s</p>' % (E(m['alt'][0]), E(m['alt'][1])) if m['alt'] else ''
    data = {'ev': m['ev'], 'form': {'ask': m['need'], 'fields': [{'k': 'note', 'label': 'What you know'}], 'photo': False, 'person': m['person']}}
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
            <h3>%s</h3><p class="inf">%s</p>%s
            <h3>Records we're looking for</h3>
            <ul class="next">%s</ul>
          </div>
        </div>
        <p class="links">%s</p>
        <script type="application/json" class="my-data">%s</script>
      </div>
    </details></li>''' % (m['b'], m['id'], m['c'], E(m['q']), m['fam'], E(m['s2']), E(m['s3']), acts, E(m['need']), ''.join(li), E(m['h']), E(m['t']), alt,
                          ''.join('<li>%s</li>' % E(x) for x in m['nxt']), ''.join('<a href="%s">%s</a>' % (E(h), E(t)) for h, t in m['links']),
                          json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))


pages = {}


def page(f):
    if f not in pages:
        t = open(f, encoding='utf-8').read()
        pages[f] = [t, t]
    return pages[f]


for pattern, old, new in D['text']:
    files = sorted(glob.glob(pattern))
    if not files:
        sys.exit('event_facts: no file ' + pattern)
    for f in files:
        p = page(f)
        if old not in p[1] and new not in p[1] and '*' not in pattern:
            sys.exit('event_facts: neither wording is in %s: %s' % (f, old[:80]))
        if new not in p[1] or old not in new:
            p[1] = p[1].replace(old, new)
for m in D['mysteries']:
    p = page('mysteries.html')
    if 'id="%s"' % m['id'] not in p[1]:
        z = p[1].index('</details></li>', p[1].index('id="%s"' % m['near'])) + len('</details></li>')
        p[1] = p[1][:z] + '\n\n    ' + mystery(p[1], m) + p[1][z:]
changed = [f for f, (a, b) in pages.items() if a != b]
if not CHECK:
    for f in changed:
        with open(f, 'w', encoding='utf-8') as h:
            h.write(pages[f][1])
print('changed: ' + ', '.join(sorted({re.sub(r'wheel-[0-9a-z-]{8,}', 'wheel*', c) for c in changed})) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)
