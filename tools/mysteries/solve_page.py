"""Family Mysteries page: one tool for every archive (13 Dec 2026).

    python3 -I tools/mysteries/solve_page.py <archive-dir> [--check]
    then: python3 -I tools/plain_words_13dec.py <archive-dir>   (it trims guess wording in the photo questions)

Reads tools/mysteries/solve-data.json in the archive and writes mysteries.html. The page starts from the
archive's own calendar.html head and header, so the header, branch pills and settings match the other pages,
then adds the shared mysteries-page.css and mysteries-page.js (identical in every archive) and the questions.
--check: exit 1 if mysteries.html would change (nothing is written).

Rules kept here, not in the data:
- Visitor text stays plain and short: no internal IDs or process notes.
- "Ask for the record" never sends anything. The visitor copies the words, or opens their own email with the
  letter filled in, and sends it themselves. The example archive's offices are made up and use example.org.
- Example answers that arrive one at a time appear only when the data says demo: true.
- 14 Dec 2026 (Halley): each question opens with what is still missing and three helpers that keep the same place
  and size on every question: Share what you know, This doesn't look right, and Ask for it (an office's steps,
  opened right there). The records with a scan open in the site's picture viewer, with only this question's
  evidence. Nothing opens a new tab except outside resources. What a visitor sends goes to the archive's review
  list through the site's submissions script; nothing on the tree changes until a keeper checks it.
- Row rule (handbook standards/summary-rows.md): facts under a title sit in fixed slots, in a fixed order.
  Offices: cost, then how, then "For:". Questions: status, then branch, then how the tree has it.
"""
import sys, os, re, json, html

# Version tags: pages carry each local file's fingerprint (tools/version_tags.py), so this tool and that one agree.
import importlib.util as _ilu, os as _os
_vts = _ilu.spec_from_file_location('ff_version_tags', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'version_tags.py'))
_vtm = _ilu.module_from_spec(_vts); _vts.loader.exec_module(_vtm); stamp = _vtm.stamp

TAG = '20261214m8'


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
    forq = ', '.join(n for _, n in qnames)
    qattr = ' data-q="%s" data-for="%s"' % (e(' '.join(i for i, _ in qnames)), e(json.dumps(qnames, ensure_ascii=False)))
    return ('<li%s><details class="ask" id="%s"><summary><h3 class="who">%s</h3><span class="meta slots"><span class="s1"><b>%s</b></span><span class="s2">%s</span>%s</span>'
            '<span class="tog"><span class="o">How to request</span><span class="c">Hide steps</span></span></summary><div class="ask-body">%s<ol class="steps">%s</ol>%s</div></details></li>'
            % (qattr, aid, e(a['who']), e(a['costShort']), KIND[k], '<span class="s3">For: %s</span>' % e(forq) if forq else '', facts, ''.join(steps), src))


def answers_html(q):
    tpls = ''.join('<template><li><span class="n"></span><span class="from">%s</span>%s<span class="sure">%s</span></li></template>'
                   % (e(a['from']), e(a['t']), e(a['sure'])) for a in q['answers'])
    return ('<div class="ans" data-end="%s"><h3>Answers</h3><p class="hint">Try it: in a real archive, answers come in one at a time from record offices, '
            'relatives and new records. Here they are made up and come in seconds apart instead of days.</p>'
            '<div class="ans-btns"><button type="button" class="btn main ans-go">Look for answers</button><button type="button" class="btn ans-now" hidden>Show the rest now</button></div>'
            '<p class="ans-status" role="status" tabindex="-1"></p><ul class="ans-list" hidden></ul>%s</div>' % (e(q.get('answersEnd', '')), tpls))


def ev_item(o):
    """One picture for the viewer: file, title, kind, year, caption, source, people."""
    return {'f': o['f'], 't': o['t'], 'k': o.get('k', ''), 'kd': o.get('kd', ''), 'c': o.get('c', ''), 'sx': o.get('sx', ''), 'pp': o.get('pp', [])}


ICON = {
    'share': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/><path d="M12 8v5M9.500 10.500h5"/></svg>',
    'wrong': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 21V4"/><path d="M5 4h12l-2.500 4L17 12H5"/></svg>',
    # A certificate sliding into an envelope
    'ask': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 12V3h10v9"/><path d="M9.500 6h5M9.500 8.500h3"/><path d="M3 11.500h18V21H3z"/><path d="M3 11.500l9 6 9-6"/></svg>',
    'see': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg>',
}


SURE = {'Probable': 'Likely, not proven', 'Working theory': 'Working theory', 'Proven by records': 'Proven by records'}
GENERIC_PHOTO = re.compile(r'probably family or close friends', re.I)


def neutral_photo(alt):
    """Council EV-07: a photo's description stays neutral; a suggested name is shown apart, as a suggestion."""
    m = re.match(r'(.*?)[,;]\s*(?:(the\s+.*?)\s+)?(?:possibly|looks like|probably)\s+(.*?)(?:\s*\(identities not confirmed\))?\s*$', alt, re.I)
    if not m:
        return alt, ''
    guess = re.sub(r'\s+in the portraits$', '', m.group(3))
    if m.group(2):
        guess = m.group(2)[0].upper() + m.group(2)[1:] + ': ' + guess
    return m.group(1).strip(), guess


def question_html(q, BR, asks, demo):
    c = BR[q['b']][1]
    ev, recs = [], []
    for r in q['records']:
        if q.get('photo') and r['b'] == q['photo']['alt']:
            r = dict(r, b=neutral_photo(r['b'])[0])
        imgs = r.get('img') or []
        if imgs:
            i0 = len(ev)
            ev.extend(ev_item(o) for o in imgs)
            thumb = '<img src="%s" alt="" loading="lazy" />' % e(imgs[0]['f'])
            more = ('<span class="rec-n">%d pages</span>' % len(imgs)) if len(imgs) > 1 and imgs[0]['t'].split(',')[0] == imgs[-1]['t'].split(',')[0] else (('<span class="rec-n">%d records</span>' % len(imgs)) if len(imgs) > 1 else '')
            recs.append('<li><button type="button" class="rec" data-ev="%d"><span class="rec-img">%s%s</span><span class="rec-tx"><b>%s</b>%s'
                        '<span class="rec-see">%s See %s</span></span></button></li>'
                        % (i0, thumb, more, e(r['b']), e(r['t']), ICON['see'], 'them' if len(imgs) > 1 else 'it'))
        else:
            recs.append('<li><span class="rec"><span class="rec-tx"><b>%s</b>%s<span class="rec-none">No copy here yet</span></span></span></li>' % (e(r['b']), e(r['t'])))
    where = ''.join('<li>%s</li>' % e(w) for w in q['where'])
    cl = q.get('clue')
    clue = ''
    if cl:
        opts = ''.join('<button type="button" aria-pressed="false" data-k="%s">%s</button>' % (e(o['k']), e(o['t'])) for o in cl['opts'])
        says = ''.join(' data-say-%s="%s"' % (k, e(v)) for k, v in cl['say'].items())
        clue = ('<details class="clue"><summary><span class="clue-h">Explore the clue</span> <span class="clue-t">Practice only. Nothing is sent.</span></summary>'
                '<fieldset><legend>%s</legend><div class="opts">%s</div></fieldset><p class="said" aria-live="polite"%s></p></details>'
                % (e(cl['legend']), opts, says))
    ans = answers_html(q) if demo and q.get('answers') else ''
    photo = ''
    guess = ''
    if q.get('photo'):  # photo_mysteries.py: a photo with people who aren't named
        ph = dict(q['photo'])
        ph['alt'], guess = neutral_photo(ph['alt'])
        ev.insert(0, {'f': ph['src'], 't': ph['alt'], 'k': 'Photo', 'kd': '', 'c': '', 'sx': '', 'pp': []})
        if FACES.get(ph['src']):  # JOURNEY-14DEC: numbered faces (tools/mysteries/photo-faces.json)
            ev[0]['faces'] = FACES[ph['src']]
        photo = ('<figure class="my-photo"><button type="button" class="ph-open" data-ev="0"><img src="%s" alt="%s" loading="lazy" /></button>'
                 '<figcaption><button type="button" class="linkish ph-open" data-ev="0">%s See the whole photo</button></figcaption></figure>'
                 % (e(ph['src']), e(ph['alt']), ICON['see']))
        if guess:
            photo += '<p class="ph-guess"><b>Someone suggested:</b> %s. Not confirmed.</p>' % e(guess)
    # Links to the tree. The old "share a memory" link is now the form on this page (which links to the full form).
    links = [l for l in q['links'] if not l['href'].startswith('share.html')]
    pids = [m.group(1) for m in (re.search(r'person=(P\d+)', l['href']) for l in q['links']) if m]
    linkhtml = ''.join('<a href="%s">%s</a>' % (e(l['href']), e(l['t'])) for l in links)
    hp = q.get('help') or {}
    form = {'ask': hp.get('ask') or ('Can you help? ' + q['missing']), 'fields': hp.get('fields', []), 'photo': bool(q.get('photo')),
            'person': pids[0] if pids else ''}
    acts = ('<button type="button" class="act" data-act="share" aria-expanded="false">%s<span>Share what you know</span></button>'
            '<button type="button" class="act" data-act="wrong" aria-expanded="false">%s<span>This doesn\'t look right</span></button>' % (ICON['share'], ICON['wrong']))
    acts += ''.join('<button type="button" class="act act-ask" data-act="ask" data-ask="ask-%s" aria-expanded="false" title="Ask %s for the record">%s<span>Request record<span class="my-sr"> from %s</span></span></button>'
                    % (e(i), e(asks[i]['short']), ICON['ask'], e(asks[i]['short'])) for i in q.get('asks', []))
    need = hp.get('need') or ('Names for faces' if q.get('photo') else q['missing'])
    treemeta = ('<span class="ph-what">%s</span>' % e(neutral_photo(q['photo']['alt'])[0])) if q.get('photo') else e(q.get('sure') or SURE.get(q['tree'], q['tree']))
    thumb = ('<img class="q-thumb" src="%s" alt="" loading="lazy" />' % e(q['photo']['src'])) if q.get('photo') else ''
    sugg = '' if (q.get('photo') and GENERIC_PHOTO.search(q['suggests'] or '')) or not q.get('suggests') else (
        '<h3>What that suggests <span class="tag">(not proof)</span></h3><p class="inf">%s</p>' % e(q['suggests']))
    data = json.dumps({'ev': ev, 'form': form}, ensure_ascii=False).replace('</', '<\\/')
    return ('''
    <li data-b="%s"><details class="my" id="%s" style="--c:%s">
      <summary%s>
        %s<h2 class="q">%s</h2>
        <span class="meta slots"><span class="s1"><b>%s</b></span><span class="s2">%s</span><span class="s3">%s</span></span>
        <span class="tog"><span class="o">Read question</span><span class="c">Close question</span></span>
      </summary>
      <div class="my-body">
        <div class="my-band">
          <div class="my-acts">%s</div>
          <div class="my-slot"></div>
          <p class="my-need"><span class="lab">What we need</span>%s</p>
        </div>
        %s<div class="my-cols">
          <div>
            <h3>What the records say</h3>
            <ul class="src">%s</ul>
          </div>
          <div>
            %s
            <h3>Records we're looking for</h3>
            <ul class="next">%s</ul>
          </div>
        </div>
        %s%s
        <p class="links">%s</p>
        <script type="application/json" class="my-data">%s</script>
      </div>
    </details></li>
''' % (q['b'], q['id'], c, ' class="has-thumb"' if thumb else '', thumb, e(q['q']), e(BR[q['b']][0] + ' family'), e(need), treemeta,
       acts, e(form['ask']), photo, ''.join(recs), sugg, where, clue, ans, linkhtml, data))


ME = '''
    <div class="me">
      <h3>Your details, for the letters</h3>
      <p>Type them once and they go into the letters for you. They stay on this page and are never sent or saved.</p>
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
    # Retain the Christmas deep-link adapter when rebuilding from the calendar header.
    if '__ffOpenHash' not in head:
        head = head.replace('<script src="explore-people-data.js', '<script>(function(){var o=new URLSearchParams(location.search).get("open");if(o&&location.hash.length<2){window.__ffOpenHash=1;history.replaceState(history.state,"","#"+encodeURIComponent(o));}})();</script><script src="explore-people-data.js', 1)
        head = head.replace('/explore.js"></script>', '/explore.js"></script><script>if(window.__ffOpenHash)history.replaceState(history.state,"",location.pathname+location.search);</script>', 1)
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
    # Mysteries sits under Finds (same rule as tools/finds_nav_13dec.py), so the build and that tool agree.
    nav2 = re.sub(r'<a href="discoveries\.html" class="site-tab">', '<a href="discoveries.html" class="site-tab is-current" aria-current="page">', nav2)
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
            qnames.setdefault(i, []).append((q['id'], q['short']))
    qs = ''.join(question_html(q, BR, asks, demo) for q in data['questions'])
    askpart = ''
    if asks:
        askpart = ('''
  <section class="my-ask" id="ask" aria-labelledby="ask-h">
    <h2 id="ask-h">Who to ask for records</h2>
    <p>%s</p>%s
    <ul class="ask-list">%s
    </ul>
    <p class="ask-none" hidden>None of the questions shown need a record from an office.</p>
    <p class="my-sr" id="ask-live" aria-live="polite"></p>
  </section>''' % (e(data['askIntro']), ME if '[Your' in json.dumps(data['asks']) else '', ''.join('\n' + ask_html(a, demo, qnames.get(a['id'], [])) for a in data['asks'])))
    jump = '<a class="my-jump" href="#ask">Who to ask for records</a>' if asks else ''
    # People the visitor can pick when naming someone in a photo: only the archive's public list (DISCOVERY_PEOPLE),
    # the same people the Finds pages show. Anyone else is typed in as a name.
    people = []
    dd = os.path.join(repo, 'discoveries-data.js')
    if os.path.exists(dd):
        src = open(dd, encoding='utf-8').read()
        mm = re.search(r'window\.DISCOVERY_PEOPLE\s*=\s*', src)
        if mm:
            for pp in json.JSONDecoder().raw_decode(src, mm.end())[0]:
                by, dy = (pp.get('b') or {}).get('y'), (pp.get('d') or {}).get('y')
                people.append([pp['id'], pp['n'], ('%s\u2013%s' % (by or '', dy or '')) if (by or dy) else ''])
    cfg = {'first': data['first']} if data.get('first') else {}
    cfg.update({'BR': BR, 'P': people, 'archive': data.get('archive') or '', 'demo': demo})
    body = '''
<main class="my-wrap" id="main">
  <div class="my-head">
    <h1>Family Mysteries</h1>
    <div class="bar fl-bar" id="my-bar"></div>
    %s
    <div class="my-view" role="group" aria-label="How to look through the questions"><button type="button" data-view="cards" aria-pressed="true">One at a time</button><button type="button" data-view="list" aria-pressed="false">List</button></div>
  </div>

  <div class="my-find" role="search"><label for="my-q">Search</label><input type="search" id="my-q" placeholder="A name, a place or a word" autocomplete="off" enterkeyhint="search" /><p class="my-person" id="my-person" hidden>Questions about <b></b> <button type="button" class="btn" id="my-person-x">Show all questions</button></p></div>
  <p class="dk-count" id="dk-count" hidden><span class="dk-n" aria-live="polite"></span><span class="dk-tip">Swipe left to skip, right if you can help.</span></p>
  <ul class="my-list" id="my-list">%s
  </ul>
  <div class="dk-end" id="dk-end" hidden tabindex="-1"><p>That's every question here. Thank you for looking.</p><div class="dk-row"><button type="button" class="btn" data-dk="again">Start again</button><button type="button" class="btn" data-dk="list">See them all as a list</button></div></div>
  <div class="dk-acts" id="dk-acts" hidden role="group" aria-label="Questions, one at a time">
    <button type="button" class="dk-b dk-prev" data-dk="prev"><span aria-hidden="true">&lsaquo;</span><span class="dk-w"> Back</span></button>
    <button type="button" class="dk-b dk-skip" data-dk="skip"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg> Skip</button>
    <button type="button" class="dk-b dk-help" data-dk="help"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg> I can help</button>
  </div>
  <p class="my-none" id="my-none" hidden>No open questions in this branch.</p>%s
  <p class="my-foot">%s</p>
</main>
<script>window.FF_MYST = %s;</script>
<script src="mysteries-page.js?v=%s"></script>
</body>
</html>
''' % (jump, qs, askpart, e(data['foot']), json.dumps(cfg, ensure_ascii=False).replace('</', '<\\/'), TAG)
    return head + body


FACES = {}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    repo = args[0]
    fp = os.path.join(repo, 'tools', 'mysteries', 'photo-faces.json')
    if os.path.exists(fp):
        FACES.update({k: v for k, v in json.load(open(fp, encoding='utf-8')).items() if not k.startswith('_')})
    out = build(repo)
    # Who to ask for records lists every record the archive doesn't have (record_requests.py, 19 Dec 2026).
    _rr = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'record_requests.py')
    if os.path.exists(_rr):
        _sp = _ilu.spec_from_file_location('ff_record_requests', _rr)
        _rm = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_rm)
        out = _rm.inject(out, repo)
    # Family Wheel naming (Halley's card 14 Dec): a link that opens the Wheel never says "family tree".
    out = re.sub(r'(<a [^>]*href="wheel\.html[^"]*"[^>]*>[^<]*?) on the family tree', r'\1 on the Family Wheel', out)
    path = os.path.join(repo, 'mysteries.html')
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    out = stamp(out, repo)
    if '--check' in sys.argv:
        print('up to date' if old == out else 'mysteries.html would change')
        sys.exit(0 if old == out else 1)
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote', path, len(out), 'bytes')


if __name__ == '__main__':
    main()
