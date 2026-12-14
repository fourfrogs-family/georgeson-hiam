#!/usr/bin/env python3
"""Finds menu + Big journeys on the Map of moves (Halley, 13 Dec 2026, option A step 1).

The same file lives in mustermann-vandersample, georgeson-hiam and harris-ledford-archive.
Run it from an archive's root:  python3 -I tools/finds_nav_13dec.py [--source ../mustermann-vandersample] [--check]

What it does (idempotent; a second run changes nothing):
  1. Every page: the menu tab "Discoveries" reads "Finds". The page and its address stay discoveries.html
     (site map destination S5 keeps its name and route).
  2. Every page: links to discoveries.html?view=migrations go to storymap.html#journeys.
  3. Journey pages (across, volga, highway, graveyards ...): the Map of moves tab is current, the Discoveries
     sub-row is gone, and Back goes to the Map of moves.
  4. discoveries.html: no "Migrations and maps" tab; ?view=migrations opens the Map of moves; the old front-page
     card points there; Newspapers is a tab in every archive.
  5. Family archives: the Newspapers view is copied from the example archive (--source), and papers-data.js is
     built from the archive's own clippings (Wheel sources of kind Obituary or Newspaper that have a picture
     on the site). Scans show as pictures with their caption and source underneath.
  6. storymap.html: a "Big journeys" button beside Places opens a list of this archive's journey maps and
     Graveyards. storymap.html#journeys opens it.
"""
import json, os, re, sys, html as H

ROOT = os.getcwd()
CHECK = '--check' in sys.argv
SRC_REPO = None
if '--source' in sys.argv:
    SRC_REPO = os.path.abspath(sys.argv[sys.argv.index('--source') + 1])
SITE = json.load(open(os.path.join(ROOT, 'site.json')))['site'] if os.path.exists(os.path.join(ROOT, 'site.json')) else os.path.basename(ROOT)
IS_EXAMPLE = os.path.exists(os.path.join(ROOT, 'papers-data.js')) and 'made up for the example family' in open(os.path.join(ROOT, 'papers-data.js')).read()
changed = []


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def wr(p, t):
    full = os.path.join(ROOT, p)
    old = open(full, encoding='utf-8').read() if os.path.exists(full) else None
    if old == t:
        return
    changed.append(p)
    if not CHECK:
        open(full, 'w', encoding='utf-8').write(t)


def one(t, old, new, what):
    n = t.count(old)
    if n != 1:
        raise SystemExit('finds_nav: expected one %s, found %d' % (what, n))
    return t.replace(old, new)


# ---------- 1-3: every page ----------
NAV_RE = re.compile(r'(<a href="discoveries\.html" class="site-tab[^"]*"[^>]*>)Discoveries(</a>)')
SUB_RE = re.compile(r'<div class="bar" id="disc-sub">.*?</span></div>\n?', re.S)
pages = sorted(f for f in os.listdir(ROOT) if f.endswith('.html'))
journey_pages = []
for f in pages:
    t = rd(f)
    o = t
    t = NAV_RE.sub(r'\1Finds\2', t)
    is_journey = f != 'discoveries.html' and (re.search(r'href="discoveries\.html\?view=migrations" class="site-tab is-current"', t)
                                              or 'class="jback" href="discoveries.html?view=migrations"' in t
                                              or 'class="jback" href="storymap.html#journeys"' in t
                                              or ('class="jback" href="discoveries.html"' in t and 'href="storymap.html" class="site-tab is-current"' in t))
    if is_journey:
        journey_pages.append(f)
        t = SUB_RE.sub('', t, count=1)
        t = re.sub(r'<a href="discoveries\.html" class="site-tab is-current"(?: aria-current="page")?>Finds</a>', '<a href="discoveries.html" class="site-tab">Finds</a>', t)
        t = re.sub(r'<a href="storymap\.html" class="site-tab">(<span class="ff-lg">Map of moves</span>)',
                   r'<a href="storymap.html" class="site-tab is-current" aria-current="page">\1', t, count=1)
        t = re.sub(r'(<a class="jback" href=")discoveries\.html(?:\?view=migrations)?(">)', r'\1storymap.html#journeys\2', t)
        t = t.replace('<a class="jback" href="storymap.html#journeys">&lsaquo; Back</a>', '<a class="jback" href="storymap.html#journeys">&lsaquo; Map of moves</a>')
    if f != 'discoveries.html':
        t = t.replace('discoveries.html?view=migrations', 'storymap.html#journeys')
    if t != o:
        wr(f, t)

# ---------- 4: discoveries.html ----------
D = 'discoveries.html'
t = rd(D)
t = t.replace('  <a href="discoveries.html?view=migrations" data-view="migrations" class="site-tab">Migrations and maps</a>\n', '')
if 'data-view="papers" class="site-tab"' not in t:
    t = one(t, '  <a href="discoveries.html?view=stories" data-view="stories" class="site-tab">Bookshelf</a>\n',
            '  <a href="discoveries.html?view=stories" data-view="stories" class="site-tab">Bookshelf</a>\n'
            '  <a href="discoveries.html?view=papers" data-view="papers" class="site-tab">Newspapers</a>\n', 'Bookshelf tab')
# the old front-page card: same picture, now opens the Map of moves
m = re.search(r'<a class="card" href="discoveries\.html\?view=migrations" data-view="migrations">(.*?)</a>', t, re.S)
if m:
    body = re.sub(r'<h2>[^<]*</h2>', '<h2>Big journeys</h2>', m.group(1), count=1)
    body = re.sub(r'<p>.*?</p>', '<p>The family&rsquo;s big journeys are on the Map of moves now.</p>', body, count=1, flags=re.S)
    body = re.sub(r'<span class="go">[^<]*</span>', '<span class="go">Open the Map of moves &rarr;</span>', body, count=1)
    t = t.replace(m.group(0), '<a class="card" href="storymap.html#journeys">' + body + '</a>')
t = re.sub(r"migrations: \['Migrations and maps', function \(\) \{\}\], ", '', t)
if 'FINDS-13DEC: old address' not in t:
    t = one(t, "    var q = new URLSearchParams(location.search), v = q.get('view'), b = q.get('branch');\n",
            "    var q = new URLSearchParams(location.search), v = q.get('view'), b = q.get('branch');\n"
            "    if (v === 'migrations') { location.replace('storymap.html#journeys'); return; }   // FINDS-13DEC: old address; the big journeys live on the Map of moves\n", 'read()')

# ---------- 5: Newspapers in the family archives ----------
def block(src, start, end, what):
    i = src.find(start)
    if i < 0:
        raise SystemExit('finds_nav: source has no ' + what)
    j = src.find(end, i)
    if j < 0:
        raise SystemExit('finds_nav: source block not closed: ' + what)
    return src[i:j + len(end)]


SCAN_CSS = """
/* FINDS-13DEC: a real clipping is a scanned picture; its caption and source sit under it as small plain notes */
.clip-scan { --z: 1; margin: 0; width: calc(460px * var(--z)); max-width: 100%; }
.clip-scan img { display: block; width: 100%; height: auto; background: #ece8de; filter: drop-shadow(0 2px 6px rgba(0,0,0,.35)); }
.pp-note { max-width: 460px; margin: 8px 0 0; font: 400 15px/1.5 Inter, system-ui, sans-serif; color: #f1e7cf; }
.pp-note.src { font-size: 13px; color: #e4dccf; }
.pp-bar .tb[hidden] { display: none; }
"""

if not IS_EXAMPLE:
    if not SRC_REPO:
        raise SystemExit('finds_nav: a family archive needs --source ../mustermann-vandersample')
    S = open(os.path.join(SRC_REPO, D), encoding='utf-8').read()
    if 'id="papers-css"' not in t:
        css = block(S, '<style id="papers-css">', '</style>', 'papers CSS')
        t = one(t, '<style id="disc-sub-place-css">', css + '\n<style id="disc-sub-place-css">', 'disc-sub-place-css')
    if 'id="view-papers"' not in t:
        view = block(S, '<main id="view-papers" hidden>', '</main>', 'papers view')
        view = re.sub(r'\s*<p class="pp-fine">.*?</p>', '', view, flags=re.S)   # the example's "made up" line
        t = one(t, '<main id="view-crossings" hidden>', view + '\n\n<main id="view-crossings" hidden>', 'view-crossings')
    if 'data-view="papers">' not in t and 'FINDS-ROOM-14DEC' not in t:   # the room (finds_room_14dec.py) has no landing cards
        card = block(S, '<a class="card" href="discoveries.html?view=papers" data-view="papers">', '</a>', 'papers card')
        card = re.sub(r'<p>.*?</p>', '<p id="pp-card-say">The family in the papers.</p>', card, count=1, flags=re.S)
        mm = re.search(r'\n(\s*)<a class="card" href="discoveries\.html\?view=numbers" data-view="numbers">', t)
        if not mm:
            raise SystemExit('finds_nav: no Numbers card')
        t = t[:mm.start()] + '\n' + mm.group(1) + card + t[mm.start():]
    if 'papers-data.js' not in t:
        t = re.sub(r'(<script src="discoveries-data\.js\?v=[^"]*"></script>)', r'\1\n<script src="papers-data.js?v=20261213f"></script>', t, count=1)
    if 'var papers = {' not in t:
        js = block(S, '  /* ---- Newspapers (Halley, 7 Dec 2026)', "if (e.key === 'ArrowRight') turnPaper(1); });\n", 'papers JS')
        t = one(t, '  /* ---- pills, views, history ---- */\n', js + '\n  /* ---- pills, views, history ---- */\n', 'pills marker')
        t = one(t, "stories: ['Bookshelf', renderStories], ", "stories: ['Bookshelf', renderStories], papers: ['Newspapers', renderPapers], ", 'VIEWS stories')
        land = block(S, '  /* Newspapers opens on the clipping', "- cover - 6)); }\n", 'ppLand')
        t = one(t, "  function go(view, push) { state.view = view; if (push) history.pushState(null, '', url()); show(); window.scrollTo(0, 0); }\n",
                "  function go(view, push) { state.view = view; if (push) history.pushState(null, '', url()); show(); window.scrollTo(0, 0); ppLand(); }\n" + land, 'go()')
        rdl = "    state.paper = q.get('paper') !== null && q.get('paper') !== '' ? +q.get('paper') : null;\n"
        if rdl not in t:
            t = one(t, "    state.boat = q.get('boat') || null;\n", "    state.boat = q.get('boat') || null;\n" + rdl, 'read boat')
        if 'ppLand(); window.addEventListener' not in t:
            # same spot as the example: straight after the first show() at start-up
            t = one(t, "  } else show();\n})();\n</script>", "  } else show();\n  ppLand(); window.addEventListener('load', ppLand);\n})();\n</script>", 'start-up show()')

# both kinds of clipping (typeset example or real scan), in all three archives
if 'FINDS-13DEC scan' in t and 'scan && !x.tx' not in t:
    t = t.replace("document.getElementById('pp-txb').hidden = scan;", "document.getElementById('pp-txb').hidden = scan && !x.tx;")
    t = t.replace("    tx.hidden = true;\n    document.getElementById('pp-n').textContent = (papers.i + 1)", "    tx.innerHTML = x.tx ? '<h2>Transcript</h2><p>' + esc(x.tx) + '</p>' + (x.cite ? '<p class=\"src\">' + esc(x.cite) + '</p>' : '') : ''; tx.hidden = !(x.tx && papers.tx);\n    document.getElementById('pp-n').textContent = (papers.i + 1)")
if 'FINDS-13DEC scan' not in t:
    t = one(t, "  function paperList() { return (window.DISCOVERY_PAPERS || []).filter(function (x) { return has(x.b); }); }",
            "  function paperList() { return (window.DISCOVERY_PAPERS || []).filter(function (x) { var bs = x.bs || (x.b ? [x.b] : []); return bs.length ? bs.some(has) : (isAll() && !(window.FFShare && FFShare.on)); }); }   // FINDS-13DEC scan: a clipping with no branch shows only when everything is shown", 'paperList')
    old_render = "    var x = L[papers.i], head = 'The ' + x.mast + ', ' + x.date;\n"
    t = one(t, old_render, old_render +
            "    var scan = !!x.img; document.getElementById('pp-hl').hidden = scan; document.getElementById('pp-txb').hidden = scan && !x.tx;\n"
            "    if (scan) { renderScan(L, x, st, tx); return; }\n", 'renderPapers head')
    t = one(t, "  function turnPaper(d) {",
            "  function renderScan(L, x, st, tx) {   // FINDS-13DEC: a real clipping from the family's own papers\n"
            "    var ys = L.map(function (z) { return z.y; }).filter(Boolean);\n"
            "    document.getElementById('pp-say').textContent = L.length + ' clipping' + (L.length === 1 ? '' : 's') + (ys.length ? ', ' + ys[0] + (ys[ys.length - 1] !== ys[0] ? ' to ' + ys[ys.length - 1] : '') : '');\n"
            "    var who = (x.who || []).map(function (w) { var q = w[1] && PEOPLE.find(function (z) { return z.id === w[1]; }); return q ? '<a href=\"wheel.html?person=' + encodeURIComponent(w[1]) + '\">' + esc(w[0]) + '</a>' : esc(w[0]); });\n"
            "    var bs = x.bs || (x.b ? [x.b] : []);\n"
            "    st.innerHTML = '<figure class=\"clip-scan\" style=\"--z:' + papers.z + '\"><img src=\"' + esc(x.img) + '\" alt=\"' + esc('Newspaper clipping: ' + x.head) + '\" decoding=\"async\"></figure>' +\n"
            "      '<p class=\"pp-tag\">' + bs.map(function (b) { return '<span class=\"dot\" style=\"background:' + col(b) + '\"></span>'; }).join('') + '<b>' + esc(x.head) + '</b></p>' +\n"
            "      (x.cap ? '<p class=\"pp-note\">' + esc(x.cap) + '</p>' : '') + (who.length ? '<p class=\"pp-who\">In this clipping: ' + who.join(', ') + '</p>' : '') +\n"
            "      (x.cite ? '<p class=\"pp-note src\">' + esc(x.cite) + '</p>' : '');\n"
            "    tx.innerHTML = x.tx ? '<h2>Transcript</h2><p>' + esc(x.tx) + '</p>' + (x.cite ? '<p class=\"src\">' + esc(x.cite) + '</p>' : '') : ''; tx.hidden = !(x.tx && papers.tx);\n"
            "    document.getElementById('pp-n').textContent = (papers.i + 1) + ' of ' + L.length;\n"
            "    document.getElementById('pp-out').disabled = papers.z <= 0.8; document.getElementById('pp-in').disabled = papers.z >= 1.6;\n"
            "  }\n"
            "  function turnPaper(d) {", 'turnPaper')
    t = one(t, '<style id="papers-css">', '<style id="papers-css">' + SCAN_CSS, 'papers-css open')

# 06 L-nv-d: Transcript starts closed on each clipping, says whether it is open, and is 44 px tall
if 'FINDS-13DEC-b' not in t:
    t = one(t, "  function turnPaper(d) { papers.i += d; renderPapers(); }",
            "  function turnPaper(d) { papers.i += d; papers.tx = false; renderPapers(); }   // FINDS-13DEC-b: each clipping opens without its transcript", 'turnPaper body')
    t = one(t, "    document.getElementById('pp-n').textContent = (papers.i + 1) + ' of ' + L.length;\n    document.getElementById('pp-out').disabled = papers.z <= 0.8; document.getElementById('pp-in').disabled = papers.z >= 1.6;\n  }\n  function renderScan",
            "    document.getElementById('pp-n').textContent = (papers.i + 1) + ' of ' + L.length;\n    document.getElementById('pp-out').disabled = papers.z <= 0.8; document.getElementById('pp-in').disabled = papers.z >= 1.6;\n    ppTxState(tx);\n  }\n  function ppTxState(tx) { var b = document.getElementById('pp-txb'); b.setAttribute('aria-pressed', !tx.hidden); b.setAttribute('aria-expanded', !tx.hidden); }\n  function renderScan", 'renderPapers tail')
    t = one(t, " tx.hidden = !(x.tx && papers.tx);\n    document.getElementById('pp-n').textContent = (papers.i + 1) + ' of ' + L.length;\n    document.getElementById('pp-out').disabled = papers.z <= 0.8; document.getElementById('pp-in').disabled = papers.z >= 1.6;\n  }",
            " tx.hidden = !(x.tx && papers.tx);\n    document.getElementById('pp-n').textContent = (papers.i + 1) + ' of ' + L.length;\n    document.getElementById('pp-out').disabled = papers.z <= 0.8; document.getElementById('pp-in').disabled = papers.z >= 1.6;\n    ppTxState(tx);\n  }", 'renderScan tail')
    t = one(t, ".pp-bar .tb[hidden] { display: none; }", ".pp-bar .tb[hidden] { display: none; }\n#view-papers .pp-bar .tb { min-height: 44px; }", 'scan css')
if '.pp-bar .tb { min-height: 44px; }' in t and '#view-papers .pp-bar .tb { min-height' not in t:
    t = t.replace('.pp-bar .tb { min-height: 44px; }', '#view-papers .pp-bar .tb { min-height: 44px; }')
wr(D, t)

# papers-data.js for a family archive: the archive's own clippings
if not IS_EXAMPLE:
    W = rd('wheel.html')

    def const(name):
        i = W.index('const %s = ' % name) + len('const %s = ' % name)
        return json.JSONDecoder().raw_decode(W, i)[0]
    ANC, SRCS = const('ANCESTORS'), const('SRC')
    SM = rd('storymap.html') if os.path.exists(os.path.join(ROOT, 'storymap.html')) else ''
    img_dir = json.load(open(os.path.join(ROOT, 'site.json'))).get('img_dir', '') if os.path.exists(os.path.join(ROOT, 'site.json')) else ''
    if not img_dir:
        mm = re.search(r"IMG_DIR = '([^']*)'", W)
        img_dir = mm.group(1) if mm else ''
    private = {a.get('pid') for a in ANC.values() if a.get('private')}
    dp = rd('discoveries-data.js')
    people = json.loads(re.search(r'DISCOVERY_PEOPLE=(\[.*?\]);?\n', dp, re.S).group(1)) if 'DISCOVERY_PEOPLE=' in dp else []
    br = {p['id']: p.get('br') for p in people}
    items = []
    for s in list(SRCS.values()) + [im for a in ANC.values() if not a.get('private') for im in (a.get('images') or [])]:
        kind = s.get('type') or s.get('k')
        f = s.get('f') or (s.get('url') if str(s.get('url', '')).startswith('img-') else '')
        if kind not in ('Obituary', 'Newspaper') or not f or s.get('h'):
            continue
        pp = s.get('pp') or []
        if any(p[1] in private for p in pp if len(p) > 1):
            continue   # fail closed: anything about a private person stays off
        if not os.path.exists(os.path.join(ROOT, img_dir.lstrip('./'), f)):
            continue   # not on the site
        y = str(s.get('year') or '')   # never gy: that is the person's year on the Wheel, not the paper's
        if not y.isdigit():
            mm = re.search(r'\b(1[6-9]\d\d|20\d\d)\b', ' '.join(str(s.get(k) or '') for k in ('hk', 'kd', 'title')))
            y = mm.group(1) if mm else ''
        if not y.isdigit():   # the Map of moves' picture list carries the paper's year
            mm = re.search(r'"f": "' + re.escape(f) + r'", "t": "[^"]*", "y": (\d{4})', SM)
            y = mm.group(1) if mm else ''
        y = int(y) if y.isdigit() else None
        bs = []
        for p in pp:
            b = br.get(p[1]) if len(p) > 1 else None
            if b and b not in bs:
                bs.append(b)
        cite = s.get('sx') or ''
        items.append({'f': f, 'y': y, 'bs': bs, 'img': img_dir + f, 'head': s.get('title') or s.get('hh') or 'Newspaper clipping',
                      'cap': s.get('caption') or '', 'cite': cite, 'who': [[p[0], p[1] if len(p) > 1 else ''] for p in pp]})
    xp = os.path.join(ROOT, 'tools', 'papers_extra.json')
    if os.path.exists(xp):   # sheet rows marked Public that the Wheel doesn't carry yet
        for e in json.load(open(xp, encoding='utf-8'))['items']:
            if not os.path.exists(os.path.join(ROOT, img_dir.lstrip('./'), e['f'])):
                raise SystemExit('finds_nav: papers_extra picture missing: ' + e['f'])
            items.append({'f': e['f'], 'y': e.get('y'), 'bs': e.get('bs', []), 'img': img_dir + e['f'], 'head': e['head'],
                          'cap': e.get('cap', ''), 'cite': e.get('cite', ''), 'tx': e.get('tx', ''), 'who': e.get('who', [])})

    # Visitor text never shows sharers' member names (coordinator, 13 Dec 2026, under the visitor-text rule); the sheet keeps them.
    SHARER = [(r'Shared on Ancestry by member [^;.]+?(?:, \d{4})?; saved to [^.]+\.', 'Shared by an Ancestry member.'),
              (r'Shared on Ancestry by member [^;.]+?(?:, \d{4})?\.', 'Shared by an Ancestry member.'),
              (r'; uploaded to Ancestry by [^.;]+', '; shared by an Ancestry member'),
              (r'\s*\(image posted by [^)]+\)', ' (shared online)'),
              (r'(shared on Find a Grave) by [^.,;]+', r'\1'),
              (r"\s*\(date from Ancestry's index; to confirm\)", ''),   # process notes stay in the sheet
              (r'\s*Date still needed\.', ''),
              (r'[,\s]*"$', '')]   # a source line cut off at an opening quote
    MONTHS = r'(January|February|March|April|May|June|July|August|September|October|November|December)'
    def clean(it):
        for k in ('cite', 'cap'):
            v = it.get(k) or ''
            for a, b in SHARER:
                v = re.sub(a, b, v)
            if k == 'cite' and it.get('y') and re.search(MONTHS + r'$', v):
                v += ' ' + str(it['y'])   # a source line cut short after the month
            it[k] = v
        return it
    items = [clean(i) for i in items]
    seen, out = set(), []
    for it in sorted(items, key=lambda z: (z['y'] is None, z['y'] or 0, z['head'])):
        if it['f'] in seen:
            continue
        seen.add(it['f'])
        it.pop('f')
        if not it.get('tx'):
            it.pop('tx', None)
        out.append(it)
    js = ('/* Newspapers (Finds), built by tools/finds_nav_13dec.py from this archive\'s own clippings: Wheel sources of kind\n'
          '   Obituary or Newspaper with a picture on the site, nothing about a private person. Do not edit by hand. */\n'
          'window.DISCOVERY_PAPERS = [\n' + ',\n'.join('  ' + json.dumps(o, ensure_ascii=False) for o in out) + '\n];\n')
    wr('papers-data.js', js)
    print('clippings:', len(out), 'years', [o['y'] for o in out])

# ---------- 4b: plain labels under Finds (Council review 13 Dec 2026, via the coordinator): the page is called Finds
# wherever the menu says Finds, and the charts card no longer says "Family records" (the Records view is for census
# pages and other documents). Browsing needs no person picked first.
d = rd(D)
d2 = d.replace('<span class="eyebrow">Family records</span>', '<span class="eyebrow">Family statistics</span>')
d2 = d2.replace(': Family Discoveries\' : \'Family Discoveries\'', ': Finds\' : \'Finds\'')
d2 = re.sub(r'(<title>|<meta property="og:title" content=")(?:Family Discoveries|Discoveries)', r'\1Finds', d2)
d2 = d2.replace('<h1 class="sronly">Discoveries</h1>', '<h1 class="sronly">Finds</h1>')
if d2 != d:
    wr(D, d2)

# ---------- 6: Big journeys on the Map of moves ----------
d = rd(D)
mig = re.search(r'<main id="view-migrations"[^>]*>(.*?)</main>', d, re.S)
J = []
if mig:
    for c in re.finditer(r'<a class="card" href="([^"]+)"[^>]*>.*?<span class="eyebrow">([^<]*)</span>\s*<h2>([^<]*)</h2>', mig.group(1), re.S):
        href, eb, h2 = c.group(1), H.unescape(c.group(2)), H.unescape(c.group(3))
        J.append({'href': href, 'title': h2, 'sub': eb, 'held': 'view=subway' in href})
BJ_START, BJ_END = '<!-- BIG-JOURNEYS-13DEC -->', '<!-- /BIG-JOURNEYS-13DEC -->'
BJ = BJ_START + """
<style>
#bj-wrap{position:relative;display:inline-flex}
#bj-btn{min-height:44px}
#bj-btn[aria-expanded="true"]{background:#2a1a2c;color:#fff;border-color:#2a1a2c}
#bj-menu{position:absolute;z-index:1200;top:calc(100% + 6px);left:0;width:min(330px,calc(100vw - 24px));max-height:min(70vh,520px);overflow:auto;margin:0;padding:6px;list-style:none;background:#fff;border:1px solid #e4dccf;border-radius:12px;box-shadow:0 10px 28px rgba(42,26,44,.22)}
#bj-menu[hidden]{display:none}
#bj-menu a{display:block;min-height:44px;padding:7px 10px;border-radius:8px;color:#2a1a2c;text-decoration:none;font:600 15px/1.3 Inter,system-ui,sans-serif}
#bj-menu a small{display:block;font-weight:400;font-size:13px;color:#4a4250}
#bj-menu a:hover,#bj-menu a:focus-visible{background:#f3eee4;outline:3px solid #cad942;outline-offset:-3px}
@media (max-width:600px){#bj-menu{position:fixed;left:12px;right:12px;top:auto;bottom:12px;width:auto;max-height:calc(100dvh - 24px)}}
</style>
<script>
(function () {   /* Big journeys (Halley, 13 Dec 2026): the family's journey maps open from the Map of moves */
  var J = __J__;
  if (/(^|\\.)fourfrogs\\.family$/.test(location.hostname)) J = J.filter(function (j) { return !j.held; });
  if (!J.length) return;
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  var wrap = document.createElement('span'); wrap.id = 'bj-wrap';
  wrap.innerHTML = '<button type="button" id="bj-btn" class="mf-btn" aria-expanded="false" aria-controls="bj-menu">Big journeys</button>' +
    '<ul id="bj-menu" hidden aria-label="Big journeys">' + J.map(function (j) { return '<li><a href="' + esc(j.href) + '">' + esc(j.title) + '<small>' + esc(j.sub) + '</small></a></li>'; }).join('') + '</ul>';
  var btn = wrap.firstChild, menu = wrap.lastChild;
  function open(on, focus) { menu.hidden = !on; btn.setAttribute('aria-expanded', on); if (on && focus) { var a = menu.querySelector('a'); if (a) a.focus(); } }
  btn.addEventListener('click', function () { open(menu.hidden, false); });
  document.addEventListener('click', function (e) { if (e.isTrusted && !wrap.contains(e.target)) open(false); });   // the map clicks its own controls while it starts up
  wrap.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !menu.hidden) { open(false); btn.focus(); }
    if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && !menu.hidden) { var L = [].slice.call(menu.querySelectorAll('a')), i = L.indexOf(document.activeElement); e.preventDefault(); L[(i + (e.key === 'ArrowDown' ? 1 : L.length - 1)) % L.length].focus(); }
  });
  var tries = 0;
  (function place() {   /* beside Places once the map's tool row is built; at the top of the map area until then */
    var places = document.getElementById('mf-places') || document.getElementById('ph-btn'), tools = document.getElementById('mf-tools');
    if (places && places.parentNode) places.parentNode.insertBefore(wrap, places);
    else if (tools) tools.appendChild(wrap);
    else if (++tries < 40) return setTimeout(place, 100);
    else (document.querySelector('main') || document.body).prepend(wrap);
    if (window.FF_BJ || location.hash === '#journeys') { open(true, true); try { wrap.scrollIntoView({ block: 'nearest' }); } catch (e) {} }
  })();
  window.addEventListener('hashchange', function () { if (location.hash === '#journeys') open(true, true); });
})();
</script>
""" + BJ_END
S2 = 'storymap.html'
if os.path.exists(os.path.join(ROOT, S2)) and J:
    s = rd(S2)
    blk = BJ.replace('__J__', json.dumps(J, ensure_ascii=False))
    HEAD = '<script>window.FF_BJ = location.hash === "#journeys";</script><!-- BIG-JOURNEYS-13DEC early: the page tidies its address before the button exists -->'
    if HEAD not in s:
        s = re.sub(r'(<head[^>]*>)', lambda m: m.group(1) + '\n' + HEAD, s, count=1)
    if BJ_START in s:
        s = re.sub(re.escape(BJ_START) + '.*?' + re.escape(BJ_END), lambda _: blk, s, flags=re.S)
    else:
        s = one(s, '</body>', blk + '\n</body>', '</body>')
    wr(S2, s)

# ---------- 7: Places opens on every place (Halley, 13 Dec 2026 2:29 pm: "wouldn't it simply drop the migration lines
# and pull up the dots with the numbers on a larger map view?"). Replaces the 4 Dec "five busiest places" opening. ----------
if os.path.exists(os.path.join(ROOT, S2)):
    s = rd(S2)
    OLD = re.compile(r"      // the map opens close on the five busiest places \(Halley, 4 Dec 2026\);[^\n]*\n"
                     r"      map\.fitBounds\(L\.latLngBounds\(PH\.slice\(0, TOP\)\.map\(\(p\) => \[p\.lat, p\.lng\]\)\), \{ padding: \[34, 34\] \}\);\n")
    NEW = ("      // Places opens on every place, the same wide view as the journeys (Halley, 13 Dec 2026; was the five busiest, 4 Dec)\n"
           "      map.fitBounds(L.latLngBounds(PH.map((p) => [p.lat, p.lng])), { padding: [34, 34], maxZoom: 7 });\n")
    if NEW not in s:
        s, n = OLD.subn(lambda _: NEW, s)
        if n != 1:
            raise SystemExit('finds_nav: Places opening line not found')
        wr(S2, s)

print('journey pages:', journey_pages)
print('big journeys:', [j['title'] for j in J])
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
if CHECK and changed:
    sys.exit(1)
