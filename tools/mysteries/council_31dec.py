#!/usr/bin/env python3
"""Family Mysteries: Council's review of 30 Dec 2026. Same file in all three archives.

    python3 -I tools/mysteries/council_31dec.py [--check]        from the archive's root; safe to run again

council_31dec.json holds, for each question: the one practical question asked above the answer (q), the source clue shown
under it (clue), its state label (s3), and only where Council's review corrected a fact, the new wording of the evidence.
This file wins over solve-data.json and tools/mysteries_evidence_25dec.py, which leaves the questions listed here alone.
"first", "order", "records", "later" and "merge" go into FF_MYST: mysteries-page.js puts the questions in that order and
sends an old link to the question it was merged into. The questions stay where they are in mysteries.html.
Run tools/mysteries/wheel_solve_link.py and tools/version_tags.py afterwards.
"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..', '..'))
CHECK = '--check' in sys.argv
C = json.load(open(os.path.join(HERE, 'council_31dec.json'), encoding='utf-8'))
esc = lambda s: html.escape(s, quote=True)
s0 = s = open('mysteries.html', encoding='utf-8').read()
STD = re.search(r'<button type="button" class="act" data-act="share".*?</button><button type="button" class="act" data-act="wrong".*?</button>', s, re.S)[0]

def sub1(rx, rep, b, what, flags=re.S):
    b, n = re.subn(rx, lambda m: rep(m) if callable(rep) else rep, b, count=1, flags=flags)
    assert n == 1, what
    return b

def standard(b, e):   # the three oldest questions had their own layout: give them the same one as the rest
    if 'class="my-need"' in b: return b
    g = lambda rx: re.search(rx, b, re.S)[1]
    ev, links, data = g(r'<ul class="src"><li>.*?</b>\s*(.*?)</span></li></ul>'), g(r'(<p class="links">.*?</p>)'), g(r'(<script type="application/json" class="my-data">.*?</script>)')
    head = b[:b.index('<summary>')]
    fam = re.search(r'data-b="([a-z]+)"[^>]*><details class="my" id="%s"' % re.escape(e['id']), s)[1]
    col = json.loads(re.search(r'FF_MYST = \{.*?"BR": (\{.*?\})', s, re.S)[1])[fam][1]
    if 'style=' not in head: head = head.replace('>', ' style="--c:%s">' % col, 1)
    return (head + '<summary>\n        <h2 class="q"></h2>\n        <span class="meta slots"><span class="s1"><b>%s</b></span><span class="s2"></span><span class="s3"></span></span>\n'
        '        <span class="tog"><span class="o">Read question</span><span class="c">Close question</span></span>\n      </summary>\n      <div class="my-body">\n        <div class="my-band">\n'
        '          <div class="my-acts">%s</div>\n          <div class="my-slot"></div>\n          <p class="my-need"></p>\n        </div>\n        <div class="my-cols">\n          <div>\n'
        '            <h3>What the records say</h3>\n            <ul class="src"><li><span class="rec"><span class="rec-tx"><b>What we have</b>%s</span></span></li></ul>\n          </div>\n          <div>\n'
        '            <h3>What we don&#x27;t know</h3><p class="inf">%s</p>\n          </div>\n        </div>\n        %s\n        %s\n      </div>\n    ') % (
        esc(e['s1']), STD, ev, g(r'<p class="inf">(.*?)</p>'), links, data)

INF = r'<h3>(?:What that suggests <span class="tag">\(not proof\)</span>|What seems likely|What we don&#x27;t know)</h3><p class="inf">(.*?)</p>((?:<p class="inf inf-alt">.*?</p>)?)'
def block(b, i):
    e = dict(C['q'][i], id=i)
    b = standard(b, e)
    b = sub1(r'(<h2 class="q">).*?(</h2>)', lambda m: m[1] + esc(e['q']) + m[2], b, i + ' q')
    b = sub1(r'(<p class="my-need">).*?(</p>)', lambda m: m[1] + esc(e['clue']) + m[2], b, i + ' clue')
    for k in ('s2', 's3'):
        if e.get(k): b = sub1(r'(<span class="%s">).*?(</span>)(?=<span class="s|</span>)' % k, lambda m: m[1] + esc(e[k]) + m[2], b, i + ' ' + k)
    if 'inf' in e:
        def rep(m):
            alt = m[2] if 'alt' not in e else '<p class="inf inf-alt"><b>%s:</b> %s</p>' % tuple(map(esc, e['alt'])) if e['alt'] else ''
            h = esc(e['h']) if e.get('h') else re.search(r'<h3>(.*?)</h3>', m[0])[1]
            return '<h3>%s</h3><p class="inf">%s</p>%s' % (h, esc(e['inf']), alt)
        b = sub1(INF, rep, b, i + ' inf')
        b = re.sub(r'<h3>What we’ve also found</h3><p class="inf">.*?</p>\s*', '', b, flags=re.S)
    for o, n in e.get('sub', []):
        if esc(n) not in b: assert b.count(esc(o)) == 1, (i, o); b = b.replace(esc(o), esc(n))
    for k, v in e.get('rows', {}).items():
        b = sub1(r'(<b>%s[^<]*</b>).*?(<span class="rec-(?:see|none)"|<a class="rec-see")' % re.escape(esc(k)), lambda m: m[1] + esc(v) + m[2], b, i + ' row ' + k)
    b = re.sub(r'<li data-c31>.*?</li>', '', b, flags=re.S)
    add = e.get('addrow') or []; add = [add] if add and isinstance(add[0], str) else add
    if add:
        t = ''.join('<li data-c31><span class="rec"><span class="rec-tx"><b>%s</b>%s</span></span></li>' % (esc(x), esc(y)) for x, y in add)
        a = b.index('<ul class="src">'); z = b.index('</ul>', a); b = b[:z] + t + b[z:]
    if e.get('next'): b = sub1(r'(<ul class="next">).*?(</ul>)', lambda m: m[1] + ''.join('<li>%s</li>' % esc(x) for x in e['next']) + m[2], b, i + ' next')
    if e.get('addnext'): b = sub1(r'(<ul class="next">.*?)(</ul>)', lambda m: m[1] + ''.join('<li data-c31>%s</li>' % esc(x) for x in e['addnext']) + m[2], b, i + ' addnext')
    if e.get('quiz') is False: b = re.sub(r'<details class="clue">.*?</details>', '', b, count=1, flags=re.S)
    for o, n in e.get('quizfix', []):
        o = esc(html.unescape(o)); n = esc(html.unescape(n))
        if n not in b: assert b.count(o) >= 1, (i, 'quiz', o); b = b.replace(o, n)
    if e.get('credit'): b = sub1(r'(<p class="source-credit">).*?(</p>)', lambda m: m[1] + esc(e['credit']) + m[2], b, i + ' credit')
    b = re.sub(r'\s?<a data-c31 .*?</a>', '', b, flags=re.S)
    if e.get('links'):
        t = ''.join(' <a data-c31 href="%s">%s</a>' % (esc(h), esc(x)) for x, h in e['links'])
        b = sub1(r'(<p class="links">.*?)(</p>)', lambda m: m[1] + t + m[2], b, i + ' links') if '<p class="links">' in b else b.replace('<script type="application/json" class="my-data">', '<p class="links">%s</p>\n        <script type="application/json" class="my-data">' % t.strip(), 1)
    def data(m):
        d = json.loads(m[2]); d0 = json.dumps(d)
        if d.get('form'): d['form']['ask'] = e['q']
        for x in d.get('ev', []):
            if x.get('f') in e.get('caps', {}): x['c'] = e['caps'][x['f']]
        return m[0] if json.dumps(d) == d0 else m[1] + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + m[3]
    return sub1(r'(<script type="application/json" class="my-data">)(.*?)(</script>)', data, b, i + ' data')

ids, gone, fams = [], C.get('merge', {}), {}
def one(m):
    ids.append(m[2]); fams[m[2]] = m[1]
    return m[0] if m[2] in gone or m[2] not in C['q'] else m[0][:m[0].index('<details class="my"')] + block(m[0][m[0].index('<details class="my"'):], m[2])
s = re.sub(r'<li data-b="([^"]*)"[^>]*><details class="my" id="([^"]+)".*?(?=</details></li>\s*(?:<li data-b=|</ul>|<!--))', one, s, flags=re.S)
for i in gone:   # a merged question leaves the page; its old link opens the one it joined
    s = re.sub(r'[ \t]*<li data-b="[^"]*"[^>]*><details class="my" id="%s".*?</details></li>(?=\s*(?:<li data-b=|</ul>|<!--))\n*' % re.escape(i), '', s, flags=re.S)
miss = [i for i in C['q'] if i not in ids]; assert not miss, miss
none = [i for i in ids if i not in C['q'] and i not in gone]

if C.get('order'):
    live = [i for i in ids if i not in gone]
    def spread(a):   # the same family twice in a row only when nothing else is left
        a, out = list(a), []
        while a:
            n = next((x for x in a if not out or fams[x] != fams[out[-1]]), a[0]); a.remove(n); out.append(n)
        return out
    late = set(C['records']) | set(C['later'])
    order = list(C['order']) + spread([i for i in live if i not in C['order'] and i not in late]) + spread(C['records']) + spread(C['later'])
    assert sorted(order) == sorted(live), set(order) ^ set(live)
    m = re.search(r'(window\.FF_MYST = \{)("first": "[^"]*", )((?:"order": \[.*?\], )?(?:"merge": \{.*?\}, )?)', s)
    s = s[:m.start()] + m[1] + '"first": %s, "order": %s, ' % (json.dumps(C['first']), json.dumps(order)) + ('"merge": %s, ' % json.dumps(gone) if gone else '') + s[m.end():]

print('mysteries.html', 'up to date' if s == s0 else 'would change' if CHECK else 'updated', '|', len(ids), 'questions |', 'not in council_31dec.json: ' + ', '.join(none) if none else 'all covered')
if s != s0 and not CHECK: open('mysteries.html', 'w', encoding='utf-8').write(s)
sys.exit(CHECK and s != s0)
