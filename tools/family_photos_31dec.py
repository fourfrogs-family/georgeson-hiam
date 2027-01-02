#!/usr/bin/env python3
"""Photographs from the family's own list, on every page that shows pictures (Halley, 31 Dec 2026).

    python3 -I tools/family_photos_31dec.py            from the archive's root; safe to run again
    python3 -I tools/family_photos_31dec.py --check    exit 1 if anything is out of date

tools/family_photos_31dec.json holds each photograph's title, caption, source and people. This tool gives those words to the
picture on the Wheel, map, album, tags and picture-frame data, links it to each person named (a picture only, never an event),
adds a photograph the site doesn't have yet (preview and frame copies made once, the original never changed), and writes its
"who is in this photo" question in Family Mysteries. tools/mysteries/council_31dec.json holds the question's own words.
"records" are pages and covers kept as records, not photographs: they join the Wheel's sources, the map and the Records page.
Run after the builders and tools/copy_31dec.py, then mysteries/council_31dec.py, site_search_26dec.js, version_tags.py.
"""
import glob, html, json, os, re, sys

CHECK = '--check' in sys.argv
DATA = json.load(open('tools/family_photos_31dec.json', encoding='utf-8'))
PHOTOS, RECORDS, COPIES = DATA['photos'], DATA['records'], DATA['copies']['rows']
ASKS = [p for p in PHOTOS if p.get('question')]          # photographs with someone nobody has named
GROUPS = [p for p in PHOTOS if not p.get('solo')]        # never used whole as one person's profile picture
DEC, changed = json.JSONDecoder(), []
esc = lambda t: html.escape(t, quote=True)


def seen(p):
    """Who is in the picture. "about": it belongs with these people (their house), but nobody says they are in it."""
    return [] if p.get('about') else p['people']


def rd(p): return open(p, encoding='utf-8').read()


def wr(p, t):
    if rd(p) != t:
        changed.append(p)
        if not CHECK: open(p, 'w', encoding='utf-8').write(t)


def entry_at(t, i):
    q = i
    while True:
        q = t.rfind('{', 0, q)
        if q < 0: raise SystemExit('family_photos: no entry here')
        try: v, e = DEC.raw_decode(t, q)
        except ValueError: continue
        if e > i: return q, e, v


def dump(v, like): return json.dumps(v, ensure_ascii=False, separators=(', ', ': ') if re.match(r'\{"[^"]*": ', like) else (',', ':'))


def find(t, f, lo=0, hi=None):
    """The picture's own entry (url, u or f) between lo and hi, or None."""
    for m in re.compile('"%s"' % re.escape(f)).finditer(t, lo, len(t) if hi is None else hi):
        s, e, v = entry_at(t, m.start())
        if any(v.get(k) == f for k in ('url', 'u', 'f')): return s, e, v


def pictures():
    for p in PHOTOS + RECORDS:
        for d, long, q in (('thumbs', 360, 72),) + ((('frames', 720, 80),) if p in PHOTOS else ()) + ((('web', 2000, 82),) if max(p.get('size', [0])) > 2200 else ()):
            out = d + '/' + p['file']
            if os.path.exists(out): continue
            changed.append(out)
            if CHECK: continue
            from PIL import Image
            with Image.open(p['file']) as im: im = im.convert('RGB'); im.thumbnail((long, long)); im.save(out, 'JPEG', quality=q, **({'optimize': True, 'progressive': True} if d == 'web' else {}))


def wheel(t, p):
    m = re.search(r'const ANCESTORS = ', t)
    if not m: return t
    A = DEC.raw_decode(t, m.end())[0]
    for name, pid in p['people']:
        if not any(a.get('pid') == pid for a in A.values()): continue   # this Wheel leaves that person out
        a0 = re.compile(r'"pid":\s?"%s"' % pid).search(t, m.end()).start(); i0 = re.compile(r'"images":\s?(?=\[)').search(t, a0).end()
        nxt = re.compile(r'"pid":\s?"').search(t, a0 + 8); assert not nxt or i0 < nxt.start(), pid
        i1 = DEC.raw_decode(t, i0)[1]
        v = {'url': p['file'], 'title': p['title'], 'year': p['year'] or 'year-unknown', 'caption': p['caption'], 'citation': p['source'],
             'type': 'Family photo', 'hero': False, 'hh': p['title'], 'hk': ' · '.join(['Photo', p['year'] or 'year-unknown'] + ([p['place']] if p.get('place') else []))}
        got = find(t, p['file'], i0, i1)
        if got: t = t[:got[0]] + dump(v, '{"url": ') + t[got[1]:]
        else: t = t[:i1 - 1] + (', ' if t[i0:i1].strip('[] ') else '') + dump(v, '{"url": ') + t[i1 - 1:]
    return t


def story(t, p):
    got = find(t, p['file']); br = 'rosenow'
    v = {'u': p['file'], 'f': p['file'], 't': p['title'], 'y': p['sort'], 'c': p['caption'], 's': p['source'], 'k': 'Family photo', 'h': False, 'b': [br],
         'n': [n for n, _ in p['people']], 'l': p['find'], 'w': sorted(set(re.findall(r'\w{3,}', p['title'].lower())) - {'the', 'and'}), 'la': None, 'lo': None,
         'sx': 'Source: ' + p['source'], 'pp': seen(p), 'hh': p['title'], 'hk': ' · '.join(x for x in ('Photo', p['year'], p.get('place')) if x), 'gy': p['gy']}
    if got: return t[:got[0]] + dump(v, t[got[0]:got[1]]) + t[got[1]:]
    s, e, _ = find(t, p['after']); return t[:e] + (', ' if t[e:e + 2] == ', ' else ',') + dump(v, t[s:e]) + t[e:]


def source(p):
    """A record as the Wheel's sources and the map hold it."""
    v = {'year': p['year'], 'type': p['type'], 'f': p['file'], 'sx': 'Source: ' + p['source']}
    if p.get('tx'): v['tx'] = p['tx']
    return dict(v, kd=p['year'], pp=p['people'], hh=p['title'], hk=' · '.join(x for x in (p['word'], p['year'], p['place']) if x))


def wheel_record(t, p):
    if '"s387":' not in t: return t   # this Wheel holds none of these sources
    v = source(p); v = dict({'id': '', 'title': p['title'], 'year': p['year'], 'caption': p['caption'], 'citation': p['source']}, **{k: x for k, x in v.items() if k != 'year'})
    m = re.search(r'"%s":\s?' % p['key'], t)
    if m: t = t[:m.end()] + dump(v, '{"id":') + t[DEC.raw_decode(t, m.end())[1]:]
    else:
        last = 's%d' % (int(p['key'][1:]) - 1); m = re.search(r'"%s":\s?' % last, t); e = DEC.raw_decode(t, m.end())[1]
        t = t[:e] + ',"%s":' % p['key'] + dump(v, '{"id":') + t[e:]
    a0 = re.search(r'const ANCESTORS = ', t).end()
    for _, pid in p['people']:
        m = re.compile(r'"pid":\s?"%s"' % pid).search(t, a0)
        if not m: continue
        m = re.compile(r'"src":\s?(?=\[)').search(t, m.end()); L, e = DEC.raw_decode(t, m.end())
        if p['key'] not in L: t = t[:m.end()] + json.dumps(L + [p['key']], separators=(',', ':')) + t[e:]
    return t


def story_record(t, p):
    v = source(p); v.pop('type'); v.pop('year'); v.pop('f')
    v = dict({'u': p['file'], 'f': p['file'], 't': p['title'], 'y': p['sort'], 'c': p['caption'], 's': p['source'], 'k': p['type'], 'h': False, 'b': ['rosenow'],
              'n': [n for n, _ in p['people']], 'l': p['find'], 'w': [p['place'].split(',')[0].lower()] if p['place'] else [], 'z': 1, 'lk': ['rosenow|Rosenow']}, **v)
    got = find(t, p['file'])
    if got: return t[:got[0]] + dump(v, t[got[0]:got[1]]) + t[got[1]:]
    s, e, _ = find(t, p['after'])
    return t[:s] + dump(v, t[s:e]) + ',' + t[s:] if p.get('before') else t[:e] + ',' + dump(v, t[s:e]) + t[e:]


def by_year(t, name, v):
    """Into the album or the records by year, undated last, as the builder does."""
    i = t.index('window.%s = [' % name) + len('window.%s = [\n  ' % name)
    while True:
        s, (o, n) = i, DEC.raw_decode(t, i)
        if o.get('y') is None or o['y'] > v['y']: break
        i = n + len(',\n  ')
    return t[:s] + dump(v, '{"f": ') + ',\n  ' + t[s:]


def data():
    for page in sorted(glob.glob('*.html')):
        t = rd(page)
        if '-trial' in page: continue   # not served
        for p in PHOTOS:
            t = wheel(t, p)
            if p.get('solo'): continue
            m = re.search(r'const FF_GROUP = ', t)
            if m:   # a group picture is never cut down to stand for one person by itself
                v, e = DEC.raw_decode(t, m.end())
                if p['file'] not in v and '"%s"' % p['file'] in t[:m.start()]: t = t[:m.end()] + json.dumps(sorted(v + [p['file']])) + t[e:]
        for p in RECORDS: t = wheel_record(t, p)
        if page == 'storymap.html':
            for p in PHOTOS: t = story(t, p)
            for p in RECORDS: t = story_record(t, p)
        if page == 'discoveries.html': t = links(t)
        wr(page, t)
    t = rd('album-records-data.js')
    for p in PHOTOS:
        got = find(t, p['file'])
        v = {'f': p['file'], 'th': 'thumbs/' + p['file'], 't': p['title'], 'c': p['caption'], 'sx': p['source'], 'y': p['sort'], 'yl': p['year'], 'pl': p.get('place', ''),
             'bs': ['rosenow'], 'pp': [[n, i, 'rosenow'] for n, i in seen(p)], 'k': 'Photo'}
        if got: t = t[:got[0]] + dump(v, '{"f": ') + t[got[1]:]; continue
        t = by_year(t, 'FF_ALBUM', v)
    for p in RECORDS:
        got = find(t, p['file'])
        v = {'f': p['file'], 'th': 'thumbs/' + p['file'], 't': p['title'], 'c': p['caption'], 'sx': 'Source: ' + p['source'], 'y': p['sort'], 'yl': p['year'], 'pl': p['place'],
             'bs': ['rosenow'], 'pp': [[n, i, 'rosenow'] for n, i in p['people']], 'kind': p['kind'], 'k': p['word'], **({'tx': p['tx']} if p.get('tx') else {})}
        t = t[:got[0]] + dump(v, '{"f": ') + t[got[1]:] if got else by_year(t, 'FF_RECORDS', v)
    wr('album-records-data.js', t)
    t = links(rd('photo-tags-data.js'))
    for p in PHOTOS:
        got = find(t, p['file'])
        if not got: continue   # only pictures with numbered faces or a question of their own are listed
        v = dict(got[2], t=p['title'], y=p['sort'], pp=[[n, i, 'rosenow'] for n, i in seen(p)])
        t = t[:got[0]] + dump(v, t[got[0]:got[1]]) + t[got[1]:]
    wr('photo-tags-data.js', t)
    t = rd('picture-frames-data.js'); m = re.search(r'window\.FF_FRAMES = ', t); v, e = DEC.raw_decode(t, m.end())
    for p in PHOTOS:   # where the heads are comes from tools/picture_heads_2jan.py; -1 = not looked at yet
        if p['new']: v[p['file'][:-4]] = p['size'] + [0, (v.get(p['file'][:-4]) or [0, 0, 0, -1])[3], {'m': 'frames/' + p['file'], 'o': p['file']}, 0]
    for p in RECORDS: v[p['file'][:-4]] = p['size'] + [1, 0, {'m': 'thumbs/' + p['file'], 'o': p['file']}, 0]
    wr('picture-frames-data.js', t[:m.end()] + json.dumps(dict(sorted(v.items())) if any(p['file'][:-4] not in t for p in PHOTOS + RECORDS) else v, ensure_ascii=False, separators=(',', ':')) + t[e:])
    t = rd('pictures-web.js'); m = re.search(r'window\.FF_WEB = ', t); v, e = DEC.raw_decode(t, m.end())
    v['names'] += [p['file'] for p in PHOTOS + RECORDS if max(p.get('size', [0])) > 2200 and p['file'] not in v['names']]
    wr('pictures-web.js', t[:m.end()] + json.dumps(v, ensure_ascii=False) + t[e:])
    f = 'tools/profile_photos.json'; v = json.loads(rd(f)); v['groups'] = sorted(set(v['groups']) | {p['file'] for p in GROUPS})
    wr(f, json.dumps(v, ensure_ascii=False, indent=1) + ('\n' if rd(f).endswith('\n') else ''))
    f = 'tools/whats_new_snapshot.json'; v = json.loads(rd(f))   # new words are not news; a new picture is, so it is not added here
    for p in PHOTOS:
        if p['file'] in v['items']: v['items'][p['file']].update(t=p['title'], n=[n for n, _ in p['people']], p=[i for _, i in p['people']])
    wr(f, json.dumps(v, ensure_ascii=False, separators=(',', ':')) + ('\n' if rd(f).endswith('\n') else ''))


def qid(p): return 'photo-' + p['file'][4:-4]


def links(t):
    """The list that takes a picture to its question."""
    def rep(m):
        v = json.loads(m[2]); v.update({p['file']: qid(p) for p in ASKS})
        return m[1] + json.dumps(dict(sorted(v.items())), separators=(',', ':'))
    return re.sub(r'((?:var JY_Q = |"?\w+"?\s*[:=]\s*))(\{"img-[a-z0-9]+\.jpg":\s?"photo-[^{}]*\})', rep, t)


def questions():
    t = rd('mysteries.html')
    fig = re.compile(r'<figure class="my-photo">.*?<div class="my-cols">.*?(?=<script type="application/json" class="my-data">)', re.S)
    for p in ASKS:
        q = p['question']; i = qid(p)
        if 'id="%s"' % i not in t:   # start from the question beside it
            a = t.rindex('    <li data-b=', 0, t.index('id="%s"' % q['after'])); z = t.index('</details></li>', a) + len('</details></li>\n\n')
            t = t[:z] + t[a:z].replace(q['after'], i).replace(q['after'][6:], i[6:]) + t[z:]
        a = t.index('id="%s"' % i); z = t.index('</details></li>', a); b = t[a:z]
        old = fig.search(b)[0]; svg = re.search(r'<svg.*?</svg>', old, re.S)[0]
        names = ', '.join(n for n, _ in p['people'])
        new = ('<figure class="my-photo"><button type="button" class="ph-open" data-ev="0"><img src="%s" alt="%s" loading="lazy" /></button><figcaption><button type="button" class="linkish ph-open" data-ev="0">%s See the whole photo</button></figcaption></figure><div class="my-cols">\n'
               '          <div>\n            <h3>What the family says</h3>\n            <ul class="src"><li><span class="rec"><span class="rec-tx"><b>%s</b>%s</span></span></li></ul>\n          </div>\n'
               '          <div>\n            <h3>What we’ve also found</h3><p class="inf">%s</p><p class="inf">%s</p>\n            <h3>Records we\'re looking for</h3>\n'
               '            <ul class="next"><li>Relatives who have a copy of this photo, or who remember it.</li><li>The back of the original print, if anyone has it. Names and dates were often written there.</li></ul>\n'
               '          </div>\n        </div>\n        <p class="links">%s</p>\n        ') % (
            p['file'], esc(q['alt']), svg, esc(p['title']), esc(p['caption']), esc(q['found']), esc(q['suggests']),
            ''.join('<a href="wheel.html?person=%s">%s on the Family Wheel</a>' % (k, esc(n)) for n, k in p['people']))
        b = b.replace(old, new)
        m = re.search(r'(class="my-data">)(.*?)(</script>)', b, re.S); d = json.loads(m[2])
        d['ev'] = [{'f': p['file'], 't': p['title'], 'k': 'Photo', 'kd': p['year'], 'c': p['caption'], 'sx': 'Source: ' + p['source'], 'pp': seen(p)}]
        d['form']['person'] = p['people'][0][1]
        b = b[:m.start(2)] + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + b[m.end(2):]
        t = t[:a] + b + t[z:]
        # the same question in the builder's own list
        f = 'tools/mysteries/solve-data.json'; raw = rd(f); S = json.loads(raw); Q = S['questions']
        n = {'id': i, 'auto': 'photo', 'short': 'Who is in this photo: ' + p['title'], 'b': 'rosenow', 'q': 'Who else is in this photo?', 'tree': 'A photo', 'status': 'Open question',
             'photo': {'src': p['file'], 'alt': q['alt']}, 'records': [{'b': p['title'], 't': p['caption']}, {'b': 'Filed with', 't': names + '.'}], 'suggests': q['suggests'],
             'missing': 'Names for the people who are not named.', 'where': ['Relatives who have a copy of this photo, or who remember it.', 'The back of the original print, if anyone has it. Names and dates were often written there.'],
             'links': [{'href': 'wheel.html?person=' + k, 't': n + ' on the Family Wheel'} for n, k in p['people']] + [{'href': 'share.html?kind=memory&person=' + p['people'][0][1], 't': 'Know who is in it? Share a memory'}]}
        at = next((k for k, x in enumerate(Q) if x['id'] == i), None)
        if at is None: Q.insert(next(k for k, x in enumerate(Q) if x['id'] == q['after']) + 1, n)
        else: Q[at] = n
        wr(f, json.dumps(S, ensure_ascii=False, indent=1) + ('\n' if raw.endswith('\n') else ''))
    for i, name, f in COPIES:   # a record a question already named, now with its picture
        a = t.index('id="%s"' % i); z = t.index('</details></li>', a)
        see = '<a class="rec-see" data-me25 href="discoveries.html?view=records&amp;photo=%s">%sSee the record</a>' % (f, re.search(r'class="rec-see"[^>]*>(<svg.*?</svg>)', t, re.S)[1] + ' ')
        t = t[:a] + re.sub(r'(<b>%s</b>[^<]*)(?:<span class="rec-none">.*?</span>|<a class="rec-see".*?</a>)' % re.escape(esc(name)), lambda m: m[1] + see, t[a:z], count=1, flags=re.S) + t[z:]
    wr('mysteries.html', t)


pictures(); data(); questions()
if CHECK:
    print('family_photos: ' + ('out of date: ' + ', '.join(sorted(set(changed))) if changed else 'up to date')); sys.exit(1 if changed else 0)
print('family_photos: %d files written' % len(set(changed)), *sorted(set(changed)))
