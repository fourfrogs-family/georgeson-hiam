#!/usr/bin/env python3
"""Titles and captions in the voice Halley approved on 31 Dec 2026. Identical in every family archive; this archive's words
are in tools/copy_31dec.json. Safe to run again. Run from anywhere, after discoveries_steady_31dec.py and collection_31dec.py,
then site_search_26dec.js and version_tags.py:
    python3 -I tools/copy_31dec.py [--check]
- a picture's title and caption change wherever that picture is shown (Collection, Wheel, maps, calendar, mysteries);
- a newspaper's shown headline changes in papers-text.js; the headline kept in papers-data.js is a key and stays;
- Bookshelf titles, stories, facts and notes get curly quotes, nothing else;
- the headings above the lists stop repeating what the tab already says."""
import glob, html, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
SITE = json.load(open('tools/copy_31dec.json', encoding='utf-8'))
texts, bad = {}, []
js = lambda s: json.dumps(s, ensure_ascii=False)


def get(f):
    if f not in texts: texts[f] = [open(f, encoding='utf-8').read()] * 2
    return texts[f][1]


def rep(f, old, new):
    t = get(f)
    if new in t: return
    if t.count(old) != 1: bad.append('%s: %d places for %s' % (f, t.count(old), old[:70])); return
    texts[f][1] = t.replace(old, new)


def curl(s):
    s = re.sub(r'(^|[\s(\[\u2014\u2013])"', '\\1\u201c', s).replace('"', '\u201d')
    return re.sub(r"(^|[\s(\[\u2014\u2013\u201c])'", '\\1\u2018', s).replace("'", '\u2019')


def around(t, i):
    return (part for _, part in spans(t, i))


def spans(t, i):
    """the smallest {...} or [...] round position i, then the next ones out"""
    a = i
    for _ in range(3):
        d = 0
        while a > 0:
            a -= 1
            c = t[a]
            if c in '}]': d += 1
            elif c in '{[':
                if d == 0: break
                d -= 1
        b, d = a, 0
        while b < len(t):
            if t[b] in '{[': d += 1
            elif t[b] in '}]':
                d -= 1
                if d == 0: break
            b += 1
        yield a, t[a:b + 1]


PAGES = [f for f in sorted(glob.glob('*.html') + glob.glob('*.js') + glob.glob('tools/mysteries/solve-data.json')) if '-trial' not in f and f not in ('site-search-data.js', 'papers-data.js', 'papers-text.js')]
# ---- pictures: the title keys and caption keys the pages use; a person's name is under another key and is never touched ----
KEYS = {'t': 't|title|hh', 'c': 'c|caption|cap'}
olds = {'t': {}, 'c': {}}
for img, e in SITE['pictures'].items():
    for k in e: olds[k].setdefault(e[k][0], []).append((img, e[k][1]))
for head, e in SITE['papers'].items():   # the same clippings on the Wheel and the maps
    if 'img' in e: olds['t'].setdefault(head, []).append((e['img'], e['w']))
    if 'c' in e: olds['c'].setdefault(e['c'][0], []).append((e.get('img') or 'no picture', e['c'][1]))
NEW = {e['t'][1]: img for img, e in SITE['pictures'].items() if 't' in e}
NEW.update({e['w']: e['img'] for e in SITE['papers'].values() if 'w' in e})
VALUE = re.compile(r'"(t|title|hh|c|caption|cap)"(: ?)("(?:[^"\\]|\\.)*")')
for f in PAGES:
    t = get(f)
    if not VALUE.search(t): continue
    out, last = [], 0
    for m in VALUE.finditer(t):
        k = 't' if m[1] in KEYS['t'].split('|') else 'c'
        try: v = json.loads(m[3])
        except ValueError: continue
        if k == 't' and f == 'discoveries-data.js' and re.match(r',"(?:b|pl|d|y)"', t[m.end():m.end() + 6]): continue   # a story's own title is never a picture's, even when its clipping had the same words
        L = olds[k].get(v) or olds[k].get(html.unescape(v))
        for extra, now in ((' (full page)', ', the full page'),):   # the whole register page beside a close-up
            if not L and k == 't' and v.endswith(extra) and v[:-len(extra)] in olds[k]: L = [('', n + now) for _, n in olds[k][v[:-len(extra)]]]
        if not L and k == 'c' and v.startswith('Restored copy. '): L = [(i, 'Restored copy. ' + n) for i, n in olds[k].get(v[15:], [])]
        if not L and k == 'c':   # the same caption with a sentence of its own after it, on the Wheel and in Mysteries: that sentence stays
            for o in olds[k]:
                if len(o) > 60 and v.startswith(o + ' '): L = [(i, n + curl(v[len(o):])) for i, n in olds[k][o]]; break
        if not L: continue
        hit = []
        for part in around(t, m.start()):
            hit = [n for img, n in L if img in part]
            if hit: break
        if len(set(hit)) != 1:
            if k == 'c' and len({n for _, n in L}) == 1: hit = [L[0][1]]   # a caption is a whole sentence: the words are enough
            else: continue
        w = js(hit[0])
        if '\\u0027' in m[3] or '\\u00' in m[3]: w = json.dumps(hit[0])
        if k == 't' and '&#x27;' in m[3]: w = js(html.escape(hit[0]))
        out += [t[last:m.start(3)], w]; last = m.end(3)
    if out: t = ''.join(out) + t[last:]
    # the short heading beside a changed title says the same words
    out, last = [], 0
    for m in re.finditer(r'"(?:t|title)"(: ?)("(?:[^"\\]|\\.)*")', t):
        try: v = json.loads(m[2])
        except ValueError: continue
        if html.unescape(v) not in NEW: continue
        a, part = next(spans(t, m.start()))
        if NEW[html.unescape(v)] not in part: continue
        h = re.search(r'"hh"(: ?)("(?:[^"\\]|\\.)*")', part)
        if h and h[2] != m[2] and a + h.start(2) >= last: out += [t[last:a + h.start(2)], m[2]]; last = a + h.end(2)
    if out: t = ''.join(out) + t[last:]
    # captions and titles written straight into a page
    for k in 'tc':
        for old, L in olds[k].items():
            if len(old) < 25 or len({n for _, n in L}) != 1: continue
            for q in {html.escape(old), html.escape(old, quote=False)}:
                n = html.escape(L[0][1], quote=False)
                for l, r in (('>', '<'), ('alt="', '"')): t = t.replace(l + q + r, l + n + r)
    texts[f][1] = t
R = 'album-records-data.js'
for img, e in SITE['pictures'].items():
    for k in e:
        if not re.search(r'"%s": ?%s' % (k, re.escape(js(e[k][1]))), get(R)): bad.append('%s not set: %s' % (k, img))
# ---- newspapers ----
P, X, T = 'papers-data.js', 'papers-text.js', 'tools/papers_text.json'
for f in (X, T):
    t = get(f); m = re.search(r'"heads": ?(\{(?:[^{}"]|"(?:[^"\\]|\\.)*")*\})', t)
    heads = json.loads(m[1]); had = dict(heads)
    for head, e in SITE['papers'].items():
        if 'h' not in e: continue
        i = get(P).find('"head":' + js(head)); obj = next(around(get(P), i)) if i > 0 else ''
        img = re.search(r'"img":"([^"]*)"', obj); img = img[1].split('/')[-1] if img else ''
        if img: heads[img] = e['h']
        if not img or 'head:' + head in heads: heads['head:' + head] = e['h']   # real_clippings_31dec.py copies this one over the picture's
    if heads == had: continue
    if f == T: J = json.loads(t); J['heads'] = heads; texts[f][1] = json.dumps(J, ensure_ascii=False, indent=1) + '\n'
    else: texts[f][1] = t[:m.start(1)] + json.dumps(heads, ensure_ascii=False, separators=(',', ':')) + t[m.end(1):]
for head, e in SITE['papers'].items():
    t = get(P); i = t.find('"head":' + js(head))
    if i < 0 or t.count('"head":' + js(head)) != 1: bad.append('article: ' + head); continue
    if 'c' in e:
        for part in around(t, i):
            new = part.replace('"cap":' + js(e['c'][0]), '"cap":' + js(e['c'][1])); break
        if '"cap":' + js(e['c'][1]) not in new: bad.append('caption moved: ' + head); continue
        texts[P][1] = t.replace(part, new)
# ---- stories, their facts and "Back then" notes: curly quotes and nothing else. A title is also a key on other pages, so
#      it changes on all of them together ----
S = 'discoveries-data.js'
flat = lambda v: v.replace('\u201c', '"').replace('\u201d', '"').replace('\u2018', "'").replace('\u2019', "'")
t = get(S); a = t.index('window.DISCOVERY_STORIES'); a = t.index('[', a)
st, n = json.JSONDecoder().raw_decode(t[a:])
curls = {}
for x in st:
    for v in [x['t'], x.get('d'), x.get('ctx'), (x.get('fact') or {}).get('t')] + [p.get(k) for p in x.get('f') or [] if isinstance(p, dict) for k in 'tc']:
        if not isinstance(v, str): continue
        for o in (v, flat(v)):
            if curl(o) == curl(v) != o: curls[js(o)] = js(curl(v))
big = sorted(curls, key=len, reverse=True)
MORE = sorted(glob.glob('tools/stories/*.json') + [f for f in ('tools/wheel/lore_people.json', 'tools/whats_new_snapshot.json', 'tools/home_album_site.json') if os.path.exists(f)])
for f in PAGES + MORE:
    t = get(f)
    for o in big:
        if o in t: t = t.replace(o, curls[o])
        if f.endswith('.html') and len(o) < 70:   # a title written straight into a page
            old, new = html.escape(json.loads(o)), html.escape(json.loads(curls[o]))
            for l, r in (('>', '<'), (': ', '"')): t = t.replace(l + old + r, l + new + r)
    texts[f][1] = t
# ---- the lines above the lists ----
D = 'discoveries.html'
rep(D, '<h2 class="fr-h" id="fr-col-h">From the family collection</h2>', '<h2 class="fr-h sronly" id="fr-col-h">From the family collection</h2>')
rep(D, "  function renderRoom(keep) {\n", "  function renderRoom(keep) {\n    document.getElementById('fr-col-h').classList.toggle('sronly', !frNorm(fr.q).trim());   // the page already says it; only a search needs the line (COPY-31DEC)\n")
rep(D, '<div class="ar-head"><h1>Family photo album</h1><p class="ar-say" id="al-say"', '<div class="ar-head"><h1 class="sronly">Family photo album</h1><p class="ar-say" id="al-say"')
rep(D, "document.getElementById('al-say').textContent = L.length ? L.length + ' photograph' + (L.length === 1 ? '' : 's') + selIn() + '.' : '';",
    "document.getElementById('al-say').textContent = L.length ? L.length + ' photograph' + (L.length === 1 ? '' : 's') + selIn() : '';")
rep('tools/site_search_26dec.js', "'papers-data.js', 'discoveries-data.js'", "'papers-data.js', 'papers-text.js', 'discoveries-data.js'")   # search shows the headline the page shows
for f, old, new in SITE.get('lines', []): rep(f, old, new)

stamp = re.compile(r'\?v=[0-9a-f]{8}(?=")')
dirty = [f for f, (a, b) in texts.items() if stamp.sub('', a) != stamp.sub('', b)]
if CHECK or bad:
    print('copy_31dec:', 'OK' if not dirty and not bad else 'NOT APPLIED %s %s' % (['wheel page' if f.startswith('wheel-') else f for f in dirty], bad)); sys.exit(1 if dirty or bad else 0)
for f in dirty: open(f, 'w', encoding='utf-8').write(texts[f][1])
print('copy_31dec: changed %d files' % len(dirty))
