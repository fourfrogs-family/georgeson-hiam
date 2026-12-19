"""Who to ask for records: every record the archive doesn't have, where we know who holds it (19 Dec 2026).

    python3 -I tools/mysteries/record_requests.py <archive-dir> [--check] [--list]

Halley 19 Dec 2026: "open records should be for everything we don't have and we know who to contact."
So the list under Family Mysteries is no longer only the offices a question needs. It now also lists, one row each,
every birth, marriage and death record the archive doesn't hold, when an office in record-offices.json holds that
place and year, plus the hand-written rows in record-extras.json (births at sea, records in Russia, founding papers).

How a record counts as missing: the person is on the public Wheel (never a private card), died or was born over 110
years ago, has the event with a date, and no source on their card is a vital or church record of that kind from
within two years. A keeper who has the record lists it under "have" in record-extras.json and the row goes.
A marriage shows once per couple. A record with no checked office is left off; nothing is guessed.

Rows keep the office rows' slots (cost, how, who) and their steps. Nothing is ever sent from the page: the visitor
prints a form, opens their own email, or opens the office's own page. The rows follow the branch pills and the
person search, like the questions. --list prints every row and the records with no office yet.

solve_page.py calls inject() when it rebuilds the page; this tool also puts the section into the page as it stands,
so pages with hand edits elsewhere keep them. Same file in every archive.
"""
import sys, os, re, json, html, copy
import importlib.util as _ilu

HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = {'Born': ('birth record', 'birth', r'birth|baptism|baptiz|christen|born'),
         'Married': ('marriage record', 'marriage', r'marriage|married|wedding|banns'),
         'Died': ('death record', 'death', r'death|died|burial')}
INTRO = ('Every record the archive doesn\'t have yet, where we know which office holds it, with the cost and the words to send. '
         'You contact them yourself, and they reply to you.')
NONE = 'No records to ask for in the branches picked.'


def e(t):
    return html.escape(t or '', quote=True)


def _solve():
    spec = _ilu.spec_from_file_location('ff_solve_page', os.path.join(HERE, 'solve_page.py'))
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _const(src, name):
    m = re.search(r'const %s = ' % name, src)
    return json.JSONDecoder().raw_decode(src, m.end())[0] if m else {}


def year(s):
    m = re.search(r'\b(1[5-9]\d\d|20\d\d)\b', s or '')
    return int(m.group(1)) if m else None


def county(place):
    m = re.search(r'([A-Z][\w.\' ]+? Co(?:\.|unty))', place or '')
    return m.group(1).replace(' Co.', ' County') if m else ''


def clean_place(place):
    """'Puyallup (Pierce Co., Washington)' -> 'Puyallup, Pierce County, Washington'."""
    p = re.sub(r'\s*\(', ', ', place or '').replace(')', '')
    p = re.sub(r'\bCo\.', 'County', p)
    parts = []
    for x in [x.strip() for x in p.split(',')]:
        if x and x not in parts:
            parts.append(x)
    return ', '.join(parts)


def load(repo):
    src = open(os.path.join(repo, 'wheel.html'), encoding='utf-8').read()
    A, S, PL = _const(src, 'ANCESTORS'), _const(src, 'SRC'), _const(src, 'PLACES')
    cal = open(os.path.join(repo, 'calendar.html'), encoding='utf-8').read()
    m = re.search(r'const BR = (\{[^\n]*?\});', cal)
    BR = json.loads(re.sub(r"(\w+):\[", r'"\1":[', m.group(1)).replace("'", '"'))
    offices = json.load(open(os.path.join(HERE, 'record-offices.json'), encoding='utf-8'))
    xp = os.path.join(HERE, 'record-extras.json')
    extras = json.load(open(xp, encoding='utf-8')) if os.path.exists(xp) else {'have': [], 'records': []}
    return A, S, PL, BR, offices, extras


def branch_key(p, BR):
    b = (p.get('branch') or '').strip().lower()
    for k, v in BR.items():
        if b == k or b == v[0].lower():
            return k
    return ''


def missing(A, S, PL, have):
    """[(event, date, place, person, spouse)] for every record the archive doesn't hold."""
    by_ahn = {int(k): p for k, p in A.items() if str(k).isdigit()}
    out, seen = [], set()
    for k, p in A.items():
        if p.get('private') or not p.get('name') or p.get('name') == 'Private':
            continue
        by = year(p.get('birthDate'))
        if not p.get('deathDate') and not (by and by < 1916):
            continue  # possibly living: never listed
        mine = [s for sid, s in S.items() if sid in (p.get('src') or []) or any(isinstance(x, list) and len(x) > 1 and x[1] == p['pid'] for x in s.get('pp') or [])]
        evs = [list(ev) for ev in p.get('life') or [] if ev and ev[0] in TYPES]
        if not any(ev[0] == 'Born' for ev in evs) and p.get('birthDate'):
            evs.append(['Born', p['birthDate'], p.get('birthPlace') or ''])
        if not any(ev[0] == 'Died' for ev in evs) and p.get('deathDate'):
            evs.append(['Died', p['deathDate'], p.get('deathPlace') or ''])
        for ev in evs:
            y = year(ev[1])
            if not y:
                continue
            if '%s:%s:%s' % (p['pid'], ev[0], y) in have:
                continue
            got = False
            for s in mine:
                if s.get('type') != 'Vital/Church Record':
                    continue
                if not re.search(TYPES[ev[0]][2], (s.get('title') or '') + ' ' + (s.get('caption') or '')[:120], re.I):
                    continue
                sy = year(s.get('year') or s.get('kd') or s.get('title'))
                if sy is None or abs(sy - y) <= 2:
                    got = True
                    break
            if got:
                continue
            pl = PL.get(ev[2]) if isinstance(PL.get(ev[2]), dict) else None
            place = pl['n'] if pl else (ev[2] or '')
            spouse = None
            if ev[0] == 'Married' and str(k).isdigit():
                sp = by_ahn.get(int(k) ^ 1)
                # Only the partner whose own card has a marriage that year: a second marriage never names the wrong person.
                if sp and not sp.get('private') and sp.get('name') != 'Private' and any(
                        x and x[0] == 'Married' and year(x[1]) == y for x in sp.get('life') or []):
                    spouse = sp
                key = ('M', min(int(k), int(k) ^ 1), y)
                if key in seen:
                    continue
                seen.add(key)
            out.append({'type': ev[0], 'date': ev[1], 'year': y, 'place': place, 'p': p, 'ahn': k, 'spouse': spouse})
    return out


def rules(off):
    m = off['match']
    return m if isinstance(m, list) else [m]


def office_for(rec, offices):
    for off in offices:
        for r in rules(off):
            if rec['type'] in r['types'] and r['from'] <= rec['year'] <= r['to'] and re.search(r['place'], rec['place']):
                return off
    return None


def parents(A, ahn):
    if not str(ahn).isdigit():
        return '', ''
    f, m = A.get(str(int(ahn) * 2)), A.get(str(int(ahn) * 2 + 1))
    ok = lambda x: x and not x.get('private') and x.get('name') not in (None, '', 'Private')
    return (f['name'] if ok(f) else ''), (m['name'] if ok(m) else '')


def short_name(p):
    return re.sub(r'\s*\(.*?\)', '', p['name']).replace('  ', ' ').strip()


def make_ask(rec, off, A, BR, checked, notes=None):
    """One row: an office's steps with this record's facts filled in."""
    p, t = rec['p'], rec['type']
    word, kindword = TYPES[t][0], TYPES[t][1]
    name = short_name(p)
    father, mother = parents(A, rec['ahn'])
    place = clean_place(rec['place'])
    cty = county(rec['place'])
    if t == 'Married' and rec['spouse']:
        title = '%s and %s\'s marriage record, %d' % (name, short_name(rec['spouse']), rec['year'])
    else:
        title = '%s\'s %s, %d' % (name, word, rec['year'])
    a = copy.deepcopy(off)
    a.pop('match', None)
    a['id'] = '%s-%s-%s-%d' % (off['id'], p['pid'].lower(), kindword, rec['year'])
    a['office'] = off['who']
    a['who'] = title
    a['pid'] = p['pid']
    a['pname'] = name
    a['also'] = [rec['spouse']['pid'], short_name(rec['spouse'])] if t == 'Married' and rec['spouse'] else None
    a['b'] = branch_key(p, BR)
    a['checked'] = checked
    facts = []
    if t == 'Married':
        facts.append(('Names', name + (' and ' + short_name(rec['spouse']) if rec['spouse'] else '')))
        facts.append(('Date of marriage', rec['date']))
        facts.append(('Place of marriage', place))
    elif t == 'Born':
        facts += [('Name at birth', name), ('Date of birth', rec['date']), ('Place of birth', place)]
        if father:
            facts.append(('Father', father))
        if mother:
            facts.append(('Mother', mother))
    else:
        facts += [('Name', name), ('Date of death', rec['date']), ('Place of death', place)]
    if cty and not any(cty in v for _, v in facts):
        facts.append(('County', cty))
    a['why'] = ('The archive doesn\'t have this record yet. It would confirm the date and place%s.'
                % (' and name the parents' if t == 'Born' else ' and name both families' if t == 'Married' else ''))
    who_can = (off.get('who_can') or {}).get(t, '')
    if who_can:
        a['why'] += ' ' + who_can
    # A keeper's note for one record, e.g. a second marriage filed under an earlier married name.
    note = (notes or {}).get('%s:%s:%d' % (p['pid'], t, rec['year']))
    if note:
        a['why'] += ' ' + note
    a['fields'] = [{'label': k, 'value': v} for k, v in facts]
    a['facts_text'] = '\n'.join('%s: %s' % kv for kv in facts)
    if a['kind'] == 'post':
        pp = a['post']
        amt = pp['amount'][t] if isinstance(pp.get('amount'), dict) else pp.get('amount', '')
        pp['amount'] = amt
        form = (pp.pop('form', None) or {}).get(t)
        if form:
            pp['formUrl'], fname = form
            pp['formLabel'] = 'Open the form to print'
            pp['formNote'] = pp.get('formNote', '').replace('{formName}', '"%s"' % fname).replace('{whoCan}', who_can).strip()
        elif not pp.get('formUrl'):
            pp.pop('formNote', None)
        if pp.get('letter') and not pp.get('formUrl'):
            pp['letter'] = pp['letter'].replace('{recordWord}', word).replace('{facts}', a['facts_text']).replace('{amount}', amt)
        else:
            pp.pop('letter', None)
        pp['fields'] = a['fields']
    elif a['kind'] == 'form':
        a['form'] = dict(a['form'], fields=a['form'].get('fields') or a['fields'])
    elif a['kind'] == 'search':
        a['search'] = dict(a['search'], fields=a['search'].get('fields') or a['fields'])
    elif a['kind'] == 'email':
        fill = lambda t_: t_.replace('{year}', str(rec['year'])).replace('{name}', name).replace('{facts}', a['facts_text'])
        a['email'] = {k: fill(v) for k, v in a['email'].items()}
    return a


def extra_ask(x, A, BR, checked):
    a = copy.deepcopy(x)
    p = next((q for q in A.values() if q.get('pid') == x['pid']), None)
    if not p or p.get('private'):
        return None
    a['office'] = x['who']
    a['who'] = x['title']
    a['pname'] = short_name(p)
    a['b'] = branch_key(p, BR)
    a['checked'] = x.get('checked', checked)
    a['id'] = 'rec-' + x['id']
    return a


def build_asks(repo):
    A, S, PL, BR, offices, extras = load(repo)
    # "have": the keeper holds it. "asked": a question's own office row already asks for it.
    have = set(extras.get('have') or []) | set(extras.get('asked') or [])
    checked = offices.get('checked', '')
    rows, nooffice = [], []
    for rec in missing(A, S, PL, have):
        off = office_for(rec, offices['offices'])
        if off:
            rows.append(make_ask(rec, off, A, BR, checked, extras.get('searchAs')))
        else:
            nooffice.append(rec)
    for x in extras.get('records') or []:
        a = extra_ask(x, A, BR, checked)
        if a:
            rows.append(a)
    order = list(BR)
    rows.sort(key=lambda a: (order.index(a['b']) if a['b'] in order else 99, a['who']))
    return rows, nooffice, offices.get('demo', False)


def row_html(sp, a, demo):
    """The office row from solve_page.ask_html, re-labelled for one record: title = the record, s3 = the office."""
    pid = a['pid']
    h = sp.ask_html(dict(a, who=a['who']), demo, [])
    h = h.replace('<li data-q="" data-for="[]">', '<li data-rec="1" data-b="%s" data-p="%s">' % (e(a['b']), e(' '.join([pid] + ([a['also'][0]] if a.get('also') else [])))), 1)
    h = h.replace('</span></span><span class="tog">', '</span><span class="s3">%s</span></span><span class="tog">' % e(a.get('short') or a['office']), 1)
    # A link to the person, so the person search finds the row and the visitor can see who it is.
    link = '<a href="wheel.html?person=%s">%s on the Family Wheel</a>' % (e(pid), e(a['pname']))
    if a.get('also'):
        link = '<a href="wheel.html?person=%s">%s</a> and <a href="wheel.html?person=%s">%s</a> on the Family Wheel' % (e(pid), e(a['pname']), e(a['also'][0]), e(a['also'][1]))
    h = h.replace('<div class="ask-body">', '<div class="ask-body"><p class="ask-who">%s</p>' % link, 1)
    return h


def section(repo, page):
    sp = _solve()
    rows, _, demo = build_asks(repo)
    data = json.load(open(os.path.join(HERE, 'solve-data.json'), encoding='utf-8'))
    demo = demo or bool(data.get('demo'))
    qnames = {}
    for q in data['questions']:
        for i in q.get('asks', []):
            qnames.setdefault(i, []).append((q['id'], q['short']))
    qrows = ''.join('\n' + sp.ask_html(a, demo, qnames.get(a['id'], [])) for a in data.get('asks', []))
    rrows = ''.join('\n' + row_html(sp, a, demo) for a in rows)
    me = sp.ME if ('[Your' in json.dumps(data.get('asks', [])) or '[Your' in rrows) else ''
    return ('''
  <section class="my-ask" id="ask" aria-labelledby="ask-h">
    <h2 id="ask-h">Who to ask for records</h2>
    <p>%s</p>%s
    <ul class="ask-list">%s%s
    </ul>
    <button type="button" class="btn ask-more" hidden>Show all records</button>
    <p class="ask-none" hidden>%s</p>
    <p class="my-sr" id="ask-live" aria-live="polite"></p>
  </section>''' % (e(INTRO), me, qrows, rrows, e(NONE)))


def inject(page, repo):
    sec = section(repo, page)
    if '<section class="my-ask"' in page:
        return re.sub(r'\n  <section class="my-ask".*?</section>', lambda m: sec, page, count=1, flags=re.S)
    return page.replace('\n  <p class="my-foot">', sec + '\n  <p class="my-foot">', 1)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    repo = args[0]
    if '--list' in sys.argv:
        rows, nooffice, _ = build_asks(repo)
        for a in rows:
            print('%-8s %-34s %s' % (a['b'], a['office'][:34], a['who']))
        print('\n%d rows. %d missing records have no checked office yet:' % (len(rows), len(nooffice)))
        for r in nooffice:
            print('  %s %s %s %d %s' % (r['p']['pid'], short_name(r['p']), r['type'], r['year'], r['place']))
        return
    path = os.path.join(repo, 'mysteries.html')
    old = open(path, encoding='utf-8').read()
    out = inject(old, repo)
    if '--check' in sys.argv:
        print('up to date' if old == out else 'mysteries.html would change')
        sys.exit(0 if old == out else 1)
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote', path)


if __name__ == '__main__':
    main()
