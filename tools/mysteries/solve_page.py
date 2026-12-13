"""Family Mysteries page: one tool for every archive (13 Dec 2026).

    python3 -I tools/mysteries/solve_page.py <archive-dir> [--check]

Reads tools/mysteries/solve-data.json in the archive and writes mysteries.html. The page starts from the
archive's own calendar.html head and header, so the header, branch pills and settings match the other pages,
then adds the shared mysteries-page.css and mysteries-page.js (identical in every archive) and the questions.
--check: exit 1 if mysteries.html would change (nothing is written).

Rules kept here, not in the data:
- Visitor text stays plain and short: no internal IDs or process notes.
- "Ask for the record" never sends anything. The visitor copies the words, or opens their own email with the
  letter filled in, and sends it themselves. The example archive's offices are made up and use example.org.
- Example answers that arrive one at a time appear only when the data says demo: true.
"""
import sys, os, re, json, html

TAG = '20261213p3'


def e(t):
    return html.escape(t or '', quote=True)


KEEP = (':root', '* {', 'body {', 'a {', 'header.top', 'nav.site-nav', '/* Same start', '#pills', '.pill', '@media (max-width:640px){ .pl-long')
DROP_BLOCKS = ('views-repass-8dec', 'ystrip-am-css', 'monthhead-wrap-css')

KIND = {'email': 'By email', 'form': 'Online form', 'post': 'By post', 'search': 'Online search'}


def cbox(uid, label, value, tpl=False, area=False):
    """A labelled box with a Copy button. tpl: the value holds [Your name] etc., filled in by mysteries.js."""
    if area:
        v = '<textarea class="val" id="%s" readonly rows="10" aria-labelledby="%s-l"%s>%s</textarea>' % (uid, uid, ' data-tpl="%s"' % e(value) if tpl else '', e(value))
    else:
        v = '<p class="val" id="%s"%s>%s</p>' % (uid, ' data-tpl="%s"' % e(value) if tpl else '', e(value))
    return ('<div class="cbox"><span class="lab2" id="%s-l">%s</span>%s<button type="button" class="cp" aria-controls="%s">Copy<span class="my-sr"> %s</span></button></div>'
            % (uid, e(label), v, uid, e(label.lower())))


def fields_html(aid, fields, n0=0):
    out = []
    for i, f in enumerate(fields):
        if f.get('skip'):
            out.append('<div class="cbox"><span class="lab2">%s</span><p class="val">%s</p></div>' % (e('Box: ' + f['label']), e(f['skip'])))
        else:
            out.append(cbox('%s-f%d' % (aid, n0 + i), 'Box: ' + f['label'], f['value'], tpl='[Your' in f['value']))
    return ''.join(out)


def practice_form(aid, form):
    rows = []
    for i, f in enumerate(form['fields']):
        rows.append('<label>%s<input type="text" name="f%d" autocomplete="off" /></label>' % (e(f['label']), i))
    return ('<form class="pf" id="%s-pf" hidden><p class="pf-tag">Practice form: looks like the office\'s own form, sends nothing</p>%s'
            '<button type="submit" class="btn main">Send request</button><p class="pf-said" role="status"></p></form>' % (aid, ''.join(rows)))


def ask_html(a, demo, qnames):
    aid = 'ask-' + a['id']
    steps = []
    if a.get('free'):
        fr = a['free']
        steps.append('<li><h4>Look for it free first</h4><p>%s</p><p><a class="btn" href="%s" target="_blank" rel="noopener">%s<span class="my-sr"> (opens in a new tab)</span></a></p></li>'
                     % (e(fr['t']), e(fr['url']), e(fr['label'])))
    k = a['kind']
    if k == 'email':
        m = a['email']
        steps.append('<li><h4>Let us write the email for you</h4><p>This opens your own email with everything filled in. Nothing is sent until you press Send there.</p>'
                     '<p><a class="btn main mailto" href="mailto:%s" data-to="%s" data-subject="%s" data-body="%s">Open my email with this filled in</a></p></li>'
                     % (e(m['to']), e(m['to']), e(m['subject']), e(m['body'])))
        steps.append('<li><h4>Or copy it in yourself</h4><p>If the button didn\'t open your email, start a new email and copy each part into the matching box.</p>%s%s%s</li>'
                     % (cbox(aid + '-to', 'To', m['to']), cbox(aid + '-sub', 'Subject', m['subject']), cbox(aid + '-msg', 'Message', m['body'], tpl=True, area=True)))
        steps.append('<li><h4>Check the square brackets, then press Send</h4><p>Anything still in [square brackets] is yours to fill in. Type your details at the top of this list and they go in for you.</p></li>')
    elif k == 'form':
        f = a['form']
        if demo:
            steps.append('<li><h4>Open their form</h4><p>In a real archive this opens the office\'s own page. Here it opens a practice copy, so you can try it.</p>'
                         '<p><button type="button" class="btn main pf-open" aria-expanded="false" aria-controls="%s-pf">Open the practice form</button></p>%s</li>'
                         % (aid, practice_form(aid, f)))
        else:
            steps.append('<li><h4>Open their form</h4><p>%s</p><p><a class="btn main" href="%s" target="_blank" rel="noopener">%s<span class="my-sr"> (opens in a new tab)</span></a></p></li>'
                         % (e(f.get('open', 'It opens in a new tab, so this page stays here for the next steps.')), e(f['url']), e(f.get('label', 'Open their form'))))
        steps.append('<li><h4>Fill in these boxes</h4><p>Each box below has the same name as the box on their form. Copy, then paste it in.</p>%s</li>' % fields_html(aid, f['fields']))
        if a.get('pay'):
            steps.append('<li><h4>Pay and send</h4><p>%s</p></li>' % e(a['pay']))
    elif k == 'post':
        p = a['post']
        if p.get('formUrl'):
            steps.append('<li><h4>Print their form</h4><p>%s</p><p><a class="btn main" href="%s" target="_blank" rel="noopener">%s<span class="my-sr"> (opens in a new tab)</span></a></p></li>'
                         % (e(p.get('formNote', '')), e(p['formUrl']), e(p.get('formLabel', 'Open the form to print'))))
        else:
            steps.append('<li><h4>Write the letter</h4><p>Copy this letter, print it, and sign it.</p>%s</li>' % cbox(aid + '-letter', 'Letter', p['letter'], tpl=True, area=True))
        if p.get('fields'):
            steps.append('<li><h4>Fill in these boxes</h4><p>Each line below has the same name as the box on the form.</p>%s</li>' % fields_html(aid, p['fields']))
        steps.append('<li><h4>Write a check</h4>%s%s</li>' % (cbox(aid + '-payee', 'Pay to the order of', p['payee']), cbox(aid + '-amt', 'Amount', p['amount'])))
        steps.append('<li><h4>Mail it</h4><p>Put the form and the check in an envelope with a stamp.</p>%s</li>' % cbox(aid + '-addr', 'Address', p['address']))
    elif k == 'search':
        s = a['search']
        steps.append('<li><h4>Open their search</h4><p>%s</p><p><a class="btn main" href="%s" target="_blank" rel="noopener">%s<span class="my-sr"> (opens in a new tab)</span></a></p></li>'
                     % (e(s.get('open', '')), e(s['url']), e(s.get('label', 'Open the search'))))
        steps.append('<li><h4>Type these in</h4>%s</li>' % fields_html(aid, s['fields']))
        if s.get('look'):
            steps.append('<li><h4>What to look for</h4><p>%s</p></li>' % e(s['look']))
    if a.get('next'):
        steps.append('<li><h4>What happens next</h4><p>%s</p></li>' % e(a['next']))
    facts = '<dl class="ask-facts"><dt>What they hold</dt><dd>%s</dd><dt>Why it helps</dt><dd>%s</dd><dt>Cost</dt><dd>%s</dd>%s</dl>' % (
        e(a['holds']), e(a['why']), e(a['cost']), '<dt>How long</dt><dd>%s</dd>' % e(a['time']) if a.get('time') else '')
    if demo:
        src = '<p class="src-note">An example office, made up for this sample. In a real archive, each cost, address and form here comes from the office\'s own page, with the date we checked it.</p>'
    else:
        src = '<p class="src-note">From %s, checked %s. Costs can change, so the office\'s own page has the final say.</p>' % (
            ' and '.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (e(s['url']), e(s['t'])) for s in a['sources']), e(a['checked']))
    forq = ', '.join(qnames)
    return ('<li><details class="ask" id="%s"><summary><h3 class="who">%s</h3><span class="meta"><span><b>%s</b></span><span>%s</span>%s</span>'
            '<span class="tog"><span class="o">Show the steps</span><span class="c">Close</span></span></summary><div class="ask-body">%s<ol class="steps">%s</ol>%s</div></details></li>'
            % (aid, e(a['who']), e(a['costShort']), KIND[k], '<span>For: %s</span>' % e(forq) if forq else '', facts, ''.join(steps), src))


def answers_html(q):
    tpls = ''.join('<template><li><span class="n"></span><span class="from">%s</span>%s<span class="sure">%s</span></li></template>'
                   % (e(a['from']), e(a['t']), e(a['sure'])) for a in q['answers'])
    return ('<div class="ans" data-end="%s"><h3>Answers</h3><p class="hint">Try it: in a real archive, answers come in one at a time from record offices, '
            'relatives and new records. Here they are made up and come in seconds apart instead of days.</p>'
            '<div class="ans-btns"><button type="button" class="btn main ans-go">Look for answers</button><button type="button" class="btn ans-now" hidden>Show the rest now</button></div>'
            '<p class="ans-status" role="status" tabindex="-1"></p><ul class="ans-list" hidden></ul>%s</div>' % (e(q.get('answersEnd', '')), tpls))


def question_html(q, BR, asks, demo):
    c = BR[q['b']][1]
    recs = ''.join('<li><b>%s</b>%s</li>' % (e(r['b']), e(r['t'])) for r in q['records'])
    where = ''.join('<li>%s</li>' % e(w) for w in q['where'])
    cl = q.get('clue')
    clue = ''
    if cl:
        opts = ''.join('<button type="button" aria-pressed="false" data-k="%s">%s</button>' % (e(o['k']), e(o['t'])) for o in cl['opts'])
        says = ''.join(' data-say-%s="%s"' % (k, e(v)) for k, v in cl['say'].items())
        clue = ('<div class="clue"><h3>Solve a clue</h3><fieldset><legend>%s</legend><div class="opts">%s</div></fieldset><p class="said" aria-live="polite"%s></p></div>'
                % (e(cl['legend']), opts, says))
    ans = answers_html(q) if demo and q.get('answers') else ''
    asklinks = ''
    if q.get('asks'):
        asklinks = '<div class="my-asklinks">%s</div>' % ''.join(
            '<a class="btn" href="#ask-%s">Ask for the record: %s</a>' % (e(i), e(asks[i]['short'])) for i in q['asks'])
    links = ''.join('<a href="%s">%s</a>' % (e(l['href']), e(l['t'])) for l in q['links'])
    photo = ''
    if q.get('photo'):  # photo_mysteries.py: a photo with people who aren't named
        ph = q['photo']
        photo = ('<figure class="my-photo"><a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy" /></a>'
                 '<figcaption><a href="%s" target="_blank" rel="noopener">Open the whole photo<span class="my-sr"> (opens in a new tab)</span></a></figcaption></figure>'
                 % (e(ph['src']), e(ph['src']), e(ph['alt']), e(ph['src'])))
    treemeta = e(q['tree']) if q.get('photo') else 'On the tree as: ' + e(q['tree'])
    return ('''
    <li data-b="%s"><details class="my" id="%s" style="--c:%s">
      <summary>
        <h2 class="q">%s</h2>
        <span class="meta"><span><b>%s</b></span><span>%s</span><span>%s</span></span>
        <span class="tog"><span class="o">Open</span><span class="c">Close</span></span>
      </summary>
      <div class="my-body">
        %s<div class="my-cols">
          <div>
            <h3>What the records say</h3>
            <ul class="src">%s</ul>
          </div>
          <div>
            <h3>What that suggests <span class="tag">(not proof)</span></h3>
            <p class="inf">%s</p>
            <h3>Still missing</h3>
            <p class="gap">%s</p>
            <h3>Where could this be answered?</h3>
            <ul class="next">%s</ul>
          </div>
        </div>
        %s%s%s
        <p class="links">%s</p>
      </div>
    </details></li>
''' % (q['b'], q['id'], c, e(q['q']), e(q.get('status', 'Open question')), e(BR[q['b']][0] + ' branch'), treemeta,
       photo, recs, e(q['suggests']), e(q['missing']), where, clue, ans, asklinks, links))


ME = '''
    <div class="me">
      <h3>Your details, for the letters</h3>
      <p>Type them once and they go into every letter below. They stay on this page and are never sent or saved.</p>
      <div class="me-grid">
        <label for="me-name">Your name<input id="me-name" type="text" autocomplete="name" /></label>
        <label for="me-email">Your email<input id="me-email" type="email" autocomplete="email" /></label>
        <label for="me-addr">Your postal address<input id="me-addr" type="text" autocomplete="street-address" /></label>
      </div>
    </div>'''


def build(repo):
    data = json.load(open(os.path.join(repo, 'tools', 'mysteries', 'solve-data.json'), encoding='utf-8'))
    cal = open(os.path.join(repo, 'calendar.html'), encoding='utf-8').read()
    head = cal[:cal.index('</header>') + len('</header>')]
    m = re.search(r'const BR = (\{[^\n]*?\});', cal)
    BR = json.loads(re.sub(r"(\w+):\[", r'"\1":[', m.group(1)).replace("'", '"'))
    demo = bool(data.get('demo'))
    title = (data['archive'] + ': ' if data.get('archive') else '') + 'Family Mysteries'
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(title), head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda mm: mm.group(1) + e(title) + mm.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda mm: mm.group(1) + e(data['description']) + mm.group(2), head, count=1)
    head = head.replace('calendar.html" />', 'mysteries.html" />', 1)
    head = re.sub(r'<meta name="description" content="[^"]*" />\n?', '', head)
    head = head.replace('<meta property="og:description"', '<meta name="description" content="%s" />\n<meta property="og:description"' % e(data['description']), 1)
    # The calendar tab is not this page: it becomes a plain link again.
    nav = re.search(r'<nav class="site-nav".*?</nav>', head, re.S).group(0)
    nav2 = re.sub(r'<span class="site-tab is-current" aria-current="page">Calendar</span>', '<a href="calendar.html" class="site-tab">Calendar</a>', nav)
    head = head.replace(nav, nav2)
    # Keep only the shared header rules of the calendar's first style block, and drop its calendar-only blocks.
    m1 = re.search(r'(</title>.*?<style>\n)(.*?)(</style>)', head, re.S)
    kept = [l for l in m1.group(2).split('\n') if l.strip().startswith(KEEP)]
    head = head[:m1.start(2)] + '\n'.join(kept) + '\n' + head[m1.end(2):]
    head = re.sub(r'<style id="(%s)">.*?</style>\n?' % '|'.join(DROP_BLOCKS), '', head, flags=re.S)
    head = head.replace('</head>', '<link rel="stylesheet" href="mysteries-page.css?v=%s" />\n</head>' % TAG, 1)
    asks = {a['id']: a for a in data.get('asks', [])}
    qnames = {}
    for q in data['questions']:
        for i in q.get('asks', []):
            qnames.setdefault(i, []).append(q['short'])
    qs = ''.join(question_html(q, BR, asks, demo) for q in data['questions'])
    askpart = ''
    if asks:
        askpart = ('''
  <section class="my-ask" id="ask" aria-labelledby="ask-h">
    <h2 id="ask-h">Who to ask for records</h2>
    <p>%s</p>%s
    <ul class="ask-list">%s
    </ul>
    <p class="my-sr" id="ask-live" aria-live="polite"></p>
  </section>''' % (e(data['askIntro']), ME if '[Your' in json.dumps(data['asks']) else '', ''.join('\n' + ask_html(a, demo, qnames.get(a['id'], [])) for a in data['asks'])))
    jump = '<p class="my-jump"><a href="#my-list">Open questions</a>%s</p>' % ('<a href="#ask">Who to ask for records</a>' if asks else '')
    body = '''
<div class="bar fl-bar" id="my-bar"></div>
<main class="my-wrap" id="main">
  <div class="my-head">
    <h1>Family Mysteries <span class="dl">Open questions the family is still working on</span></h1>
    <p>%s</p>
    %s
  </div>

  <ul class="my-list" id="my-list">%s
  </ul>
  <p class="my-none" id="my-none" hidden>No open questions in this branch.</p>%s
  <p class="my-foot">%s</p>
</main>
<script>window.FF_MYST = { BR: %s };</script>
<script src="mysteries-page.js?v=%s"></script>
</body>
</html>
''' % (data['intro'], jump, qs, askpart, e(data['foot']), json.dumps(BR, ensure_ascii=False), TAG)
    return head + body


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    repo = args[0]
    out = build(repo)
    path = os.path.join(repo, 'mysteries.html')
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    if '--check' in sys.argv:
        print('up to date' if old == out else 'mysteries.html would change')
        sys.exit(0 if old == out else 1)
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote', path, len(out), 'bytes')


if __name__ == '__main__':
    main()
