#!/usr/bin/env python3
"""Finds menu + Big journeys on the Map of moves (Halley, 13 Dec 2026, option A step 1).

The same file lives in mustermann-vandersample, georgeson-hiam and harris-ledford-archive.
Run it from an archive's root:  python3 -I tools/finds_nav_13dec.py [--source ../mustermann-vandersample] [--check]

What it does (idempotent; a second run changes nothing):
  1. Every page: the menu tab reads "Discoveries" ("Discover" on a phone; Halley 14 Dec 2026 undid the 13 Dec "Finds").
     The page and its address stay discoveries.html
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

# Version tags: pages carry each local file's fingerprint (tools/version_tags.py), so this tool and that one agree.
import importlib.util as _ilu, os as _os
_vts = _ilu.spec_from_file_location('ff_version_tags', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'version_tags.py'))
_vtm = _ilu.module_from_spec(_vts); _vts.loader.exec_module(_vtm); stamp = _vtm.stamp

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
    if p.endswith('.html'): t = stamp(t, ROOT)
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
# Menu name (Halley 14 Dec 2026 12:23 pm PT, for Clint: back to "Discoveries"; "Discover" where the tab is short).
TAB = '<span class="ff-lg">Discoveries</span><span class="ff-sm">Discover</span>'
NAV_RE = re.compile(r'(<a href="discoveries\.html" class="site-tab[^"]*"[^>]*>)(?:Discoveries|Finds)(</a>)')
SUB_RE = re.compile(r'<div class="bar" id="disc-sub">.*?</span></div>\n?', re.S)
pages = sorted(f for f in os.listdir(ROOT) if f.endswith('.html'))
journey_pages = []
for f in pages:
    t = rd(f)
    o = t
    t = NAV_RE.sub(lambda m: m.group(1) + TAB + m.group(2), t)
    is_journey = f != 'discoveries.html' and (re.search(r'href="discoveries\.html\?view=migrations" class="site-tab is-current"', t)
                                              or 'class="jback" href="discoveries.html?view=migrations"' in t
                                              or 'class="jback" href="storymap.html#journeys"' in t
                                              or ('class="jback" href="discoveries.html"' in t and 'href="storymap.html" class="site-tab is-current"' in t))
    if is_journey:
        journey_pages.append(f)
        t = SUB_RE.sub('', t, count=1)
        t = re.sub(r'<a href="discoveries\.html" class="site-tab is-current"(?: aria-current="page")?>', '<a href="discoveries.html" class="site-tab">', t)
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
# its small line names what it is, short enough for one line (14 Dec: cards fit the screen)
t = re.sub(r'(<a class="card" href="storymap\.html#journeys">.*?<span class="eyebrow">)[^<]*(</span>)', lambda m: m.group(1) + 'Journey maps' + m.group(2), t, count=1, flags=re.S)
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
    own = {}   # a picture on a person's own list belongs to that person (papers_daily 15 Dec: cite + tagged person)
    for a in ANC.values():
        if not a.get('private'):
            for im in (a.get('images') or []):
                own[id(im)] = [a.get('name') or a.get('n') or '', a.get('pid') or '']
    for s in list(SRCS.values()) + [im for a in ANC.values() if not a.get('private') for im in (a.get('images') or [])]:
        kind = s.get('type') or s.get('k')
        f = s.get('f') or (s.get('url') if str(s.get('url', '')).startswith('img-') else '')
        held = bool(s.get('held'))   # tools/held_scans_15dec.py: an in-copyright clipping kept as its story in brief, no scan
        if kind not in ('Obituary', 'Newspaper') or (not f and not held) or s.get('h'):
            continue
        if held and not f:
            f = 'held:' + (s.get('title') or s.get('hh') or '')
        pp = s.get('pp') or []
        if any(p[1] in private for p in pp if len(p) > 1):
            continue   # fail closed: anything about a private person stays off
        if not held and not os.path.exists(os.path.join(ROOT, img_dir.lstrip('./'), f)):
            continue   # not on the site
        y = str(s.get('year') or '')   # never gy: that is the person's year on the Wheel, not the paper's
        if not y.isdigit():
            mm = re.search(r'\b(1[6-9]\d\d|20\d\d)\b', ' '.join(str(s.get(k) or '') for k in ('hk', 'kd', 'title')))
            y = mm.group(1) if mm else ''
        if not y.isdigit():   # the Map of moves' picture list carries the paper's year
            mm = None if held else re.search(r'"f": "' + re.escape(f) + r'", "t": "[^"]*", "y": (\d{4})', SM)
            y = mm.group(1) if mm else ''
        y = int(y) if y.isdigit() else None
        bs = []
        for p in pp:
            b = br.get(p[1]) if len(p) > 1 else None
            if b and b not in bs:
                bs.append(b)
        if not pp and id(s) in own and own[id(s)][1]:
            pp = [own[id(s)]]
            b = br.get(own[id(s)][1])
            if b:
                bs.append(b)
        cite = s.get('sx') or ('Source: ' + s['citation'] if s.get('citation') else '')
        it = {'f': f, 'y': y, 'bs': bs, 'img': '' if held else img_dir + f, 'head': s.get('title') or s.get('hh') or 'Newspaper clipping',
                      'cap': s.get('caption') or '', 'cite': cite, 'who': [[p[0], p[1] if len(p) > 1 else ''] for p in pp]}
        if held:
            it['held'] = True
        items.append(it)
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
for old in ("': Family Discoveries' : 'Family Discoveries'", "': Finds' : 'Finds'"):
    d2 = d2.replace(old, "': Discoveries' : 'Discoveries'")
d2 = re.sub(r'(<title>|<meta property="og:title" content=")(?:Family Discoveries|Finds)(?=[<":])', r'\1Discoveries', d2)
d2 = d2.replace('<h1 class="sronly">Finds</h1>', '<h1 class="sronly">Discoveries</h1>')
d2 = d2.replace('aria-label="Finds collection"', 'aria-label="Discoveries collection"')
d2 = d2.replace("'Finds for “'", "'Discoveries for “'")
if d2 != d:
    wr(D, d2)

# ---------- 4c: Finds cards fit the screen (Halley 14 Dec 6:13 pm PT: only the tops of the cards showed above the
# fold; slim thread's numbers: padding 18, picture at most 90 px, title 22 px, a short line, two rows at 1280x720) ----------
FC_START, FC_END = '<style id="finds-cards-14dec">', '</style><!-- /finds-cards-14dec -->'
FC = (FC_START + '.cards{gap:16px!important}.card{padding:18px!important}.card svg{height:80px!important;margin-bottom:10px!important}'
      '.card h2{margin:4px 0 6px!important;font-size:22px!important}'
      '.card p{flex:0 0 auto!important;margin:0 0 10px!important;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}'
      '.card .go{margin-top:auto}'
      # computers: the five cards in one row, a little wider than the text column so no word is cut
      '@media (min-width:1200px){html:not(.ff-big) .cards{grid-template-columns:repeat(5,1fr)!important;width:min(1232px,calc(100vw - 48px));position:relative;left:50%;transform:translateX(-50%)}}'
      # fixed rule: Family lines first in the bar, the same spot as on Map of moves, Timeline and Places
      'html body #disc-sub > #ff-lines{order:-1!important;margin-left:0!important}' + FC_END)
d = rd(D)
if FC_START in d:
    d2 = re.sub(re.escape(FC_START) + '.*?' + re.escape(FC_END), lambda _: FC, d, flags=re.S)
else:
    d2 = one(d, '</head>', FC + '\n</head>', 'discoveries </head>')
if d2 != d:
    wr(D, d2)

# ---------- 4d: Family Mysteries has a seat in Finds (Halley 14 Dec 6:22 pm PT: "family mysteries needs a place on the
# finds page"). A front card opens the existing mysteries.html, and that page now sits under Finds in the menu. ----------
MY_CARD = ('<a class="card" href="mysteries.html" data-finds="mysteries">\n'
           '      <svg viewBox="0 0 300 110" aria-hidden="true"><circle cx="128" cy="48" r="30" fill="none" stroke="#6B4E9B" stroke-width="9" opacity=".8"/>'
           '<path d="M150 70l34 30" stroke="#6B4E9B" stroke-width="11" stroke-linecap="round" opacity=".8"/>'
           '<text x="128" y="60" text-anchor="middle" font-family="Georgia,serif" font-size="34" font-weight="700" fill="#2A7F86">?</text></svg>\n'
           '      <span class="eyebrow">Open questions</span>\n'
           '      <h2>Family Mysteries</h2>\n'
           '      <p>Questions the family is still working on, with what the records say and what they only suggest.</p>\n'
           '      <span class="go">Open the Mysteries &rarr;</span>\n'
           '    </a>')
if os.path.exists(os.path.join(ROOT, 'mysteries.html')):
    d = rd(D)
    d2 = d.replace('aria-label="Finds pages"', 'aria-label="Discoveries pages"')
    d2 = re.sub(r'<a class="card" href="mysteries\.html" data-finds="mysteries">.*?</a>', lambda _: MY_CARD, d2, count=1, flags=re.S)
    if 'data-finds="mysteries"' not in d2:
        d2 = one(d2, '<a class="card" href="storymap.html#journeys">', MY_CARD + '\n    <a class="card" href="storymap.html#journeys">', 'Big journeys card')
    if d2 != d:
        wr(D, d2)
    m = rd('mysteries.html')
    m2 = m.replace('<a href="discoveries.html" class="site-tab">' + TAB, '<a href="discoveries.html" class="site-tab is-current" aria-current="page">' + TAB)
    if m2 != m:
        wr('mysteries.html', m2)

# ---------- 4e: the Wheel's name (Halley 14 Dec, header thread's card: "Family Wheel / Wheel"). Cards and links that open
# wheel.html say Family Wheel. "Family tree" as a source (someone's tree on Ancestry, the "Family tree" badge) stays. ----------
if os.path.exists(os.path.join(ROOT, 'index.html')):
    h = rd('index.html')
    h2 = re.sub(r'(<a class="card[^"]*" href="wheel\.html"[^>]*>.*?)<h2>Family tree</h2>(.*?)<span class="go">Open the family tree</span>',
                lambda m: m.group(1) + '<h2>Family Wheel</h2>' + m.group(2) + '<span class="go">Open the Family Wheel</span>', h, count=1, flags=re.S)
    if h2 != h:
        wr('index.html', h2)
if os.path.exists(os.path.join(ROOT, 'mysteries.html')):
    m0 = rd('mysteries.html')
    m1 = re.sub(r'(<a href="wheel\.html[^"]*">[^<]*?) on the family tree', r'\1 on the Family Wheel', m0)
    m1 = re.sub(r'(Open [^."<]{1,60}?) on the family tree', r'\1 on the Family Wheel', m1)
    if m1 != m0:
        wr('mysteries.html', m1)

# ---------- 6: Big journeys on the Map of moves ----------
d = rd(D)
mig = re.search(r'<main id="view-migrations"[^>]*>(.*?)</main>', d, re.S)
J = []
if mig:
    for c in re.finditer(r'<a class="card" href="([^"]+)"[^>]*>.*?<span class="eyebrow">([^<]*)</span>\s*<h2>([^<]*)</h2>', mig.group(1), re.S):
        href, eb, h2 = c.group(1), H.unescape(c.group(2)), H.unescape(c.group(3))
        J.append({'href': href, 'title': h2, 'sub': eb, 'held': 'view=subway' in href})
BJ_START, BJ_END = '<!-- BIG-JOURNEYS-13DEC -->', '<!-- /BIG-JOURNEYS-13DEC -->'
# Step 2 (Halley, 14 Dec 2026: "move onto the main map"): the menu is now "Show on map" from engine map-layers.js
# (v1.6.0+), which draws each journey map and the graveyards as a layer; the data is map-layers-data.js, written by
# tools/map_layers_14dec.js from the journey pages. This block only wires it; the engine version follows the page's
# other engine files (pin_engine.py), the data tag is kept as tools/map_layers_14dec.js last set it.
S2 = 'storymap.html'
if os.path.exists(os.path.join(ROOT, S2)) and J:
    s = rd(S2)
    ev = re.search(r'/assets/engine/(v[0-9.]+)/ff-footer\.js', s)
    ev = ev.group(1) if ev else 'v1.6.0'
    if tuple(int(x) for x in ev[1:].split('.')) < (1, 6, 0):
        ev = 'v1.6.0'
    tag = re.search(r'map-layers-data\.js\?v=([0-9a-z]+)', s)
    tag = tag.group(1) if tag else '0'
    # curated Big journeys (tools/map_stories_14dec.js, Council map review pass 4) load between the data and the engine
    # the curated stories keep the tag map_stories_14dec.js wrote (with its ?v= hash of the data)
    sm_tag = re.search(r'<script src="map-stories-data\.js[^"]*"></script>', s)
    stories = (sm_tag.group(0) if sm_tag else '<script src="map-stories-data.js"></script>') + '\n' if os.path.exists(os.path.join(ROOT, 'map-stories-data.js')) else ''
    # the "What would you like to explore?" layers (tools/map_explore_15dec.js) load after the stories, with their own tag
    ex_tag = re.search(r'<script src="map-explore-data\.js[^"]*"></script>', s)
    stories += (ex_tag.group(0) if ex_tag else '<script src="map-explore-data.js"></script>') + '\n' if os.path.exists(os.path.join(ROOT, 'map-explore-data.js')) else ''
    blk = (BJ_START + '\n<script src="map-layers-data.js?v=' + tag + '"></script>\n' + stories +
           '<script src="/assets/engine/' + ev + '/map-layers.js"></script>\n'
           '<script>if (window.FFMapLayers) FFMapLayers.attach({ map: map, sets: [basemaps, americasBasemaps, europeBasemaps] });</script>\n' + BJ_END)
    OLDHEAD = '<script>window.FF_BJ = location.hash === "#journeys";</script>'
    HEAD = ('<script>window.FF_BJ = location.hash === "#journeys"; window.FF_SHOW = (/[#&]show=([a-z0-9-]+)/.exec(location.hash) || [])[1];</script>'
            '<!-- BIG-JOURNEYS-13DEC early: the page tidies its address before the button exists -->')
    if HEAD not in s:
        s = re.sub(re.escape(OLDHEAD) + r'(<!-- BIG-JOURNEYS-13DEC early[^>]*-->)?', '', s)
        s = re.sub(r'(<head[^>]*>)\n?', lambda m: m.group(1) + '\n' + HEAD + '\n', s, count=1)
    if BJ_START in s:
        s = re.sub(re.escape(BJ_START) + '.*?' + re.escape(BJ_END), lambda _: blk, s, flags=re.S)
    else:
        s = one(s, '</body>', blk + '\n</body>', '</body>')
    # the Four Frogs map style, first in the map-style switch (the journey maps' own look)
    FFB = '<button data-basemap="fourfrogs" class="basemap-btn px-2.5 py-1 rounded text-[11px] font-medium text-inkMuted hover:text-ink transition">Four Frogs</button>'
    if 'data-basemap="fourfrogs"' not in s:
        s, n = re.subn(r'(\n(\s*))(<button data-basemap="positron")', lambda m: m.group(1) + FFB + m.group(1) + m.group(3), s, count=1)
        if n != 1:
            raise SystemExit('finds_nav: map-style switch not found')
    wr(S2, s)

# ---------- 7: Places opens on every place (Halley, 13 Dec 2026 2:29 pm: "wouldn't it simply drop the migration lines
# and pull up the dots with the numbers on a larger map view?"). Replaces the 4 Dec "five busiest places" opening. ----------
if os.path.exists(os.path.join(ROOT, S2)):
    s = rd(S2)
    OLD = re.compile(r"      // the map opens close on the five busiest places \(Halley, 4 Dec 2026\);[^\n]*\n"
                     r"      map\.fitBounds\(L\.latLngBounds\(PH\.slice\(0, TOP\)\.map\(\(p\) => \[p\.lat, p\.lng\]\)\), \{ padding: \[34, 34\] \}\);\n")
    NEW = ("      // Places opens on every place, the same wide view as the journeys (Halley, 13 Dec 2026; was the five busiest, 4 Dec)\n"
           "      map.fitBounds(L.latLngBounds(PH.map((p) => [p.lat, p.lng])), { padding: [34, 34], maxZoom: 7 });\n")
    if NEW not in s and 'scoped().map((j) => [PH[j].lat, PH[j].lng])' not in s:   # map_pass2_14dec.py fits the places in view
        s, n = OLD.subn(lambda _: NEW, s)
        if n != 1:
            raise SystemExit('finds_nav: Places opening line not found')
        wr(S2, s)

# ---------- 8: Map of moves layout (the slim-header thread's numbers, 14 Dec 2026; this thread owns the page) ----------
# Tool row one 52 px row on computers; every target 44 px; phone tools in three rows (map style / tools / family
# lines) with Reset as a 44 px icon that keeps its words for screen readers.
ML_START, ML_END = '<style id="moves-layout-14dec">', '</style><!-- /moves-layout-14dec -->'
X = 'html body:not(#ff-r4):not(.ff-r4) '
ML = (ML_START +
      '@media (min-width:601px){' + X + '#mf-bar{padding:10px 24px 4px!important}' + X + '#mf-tools > #ff-lines{margin-left:0!important}}' + '@media (max-width:600px){' + X + '#mf-bar{padding:4px 16px!important}' + X + '#mf-bar .mf-btn,' + X + '#legend-toggle-btn{padding:0 10px!important}}' +
      X + '#mf-bar .mf-maps{padding:0!important}' +
      X + '#mf-bar .mf-btn,' + X + '#mf-places,' + X + '#ffl-btn{min-height:44px!important}' +
      X + '.fl-more{width:44px!important}' +
      X + '#mf-tools > #ff-lines{order:-1!important}' +
      X + '#mf-side-lines{padding:6px 12px 0!important}' +
      X + '#ov-panel{padding:6px 12px 12px!important}' +
      X + '.ov-count.ff-counts{gap:8px!important;padding:0 8px!important;font-size:14px!important}' +
      '@media (max-width:600px){' + X + '#reset-overview-btn{font-size:0!important;gap:0!important;width:44px;min-width:44px;justify-content:center;padding:0!important}' +
      X + '#reset-overview-btn svg{width:18px;height:18px}' + X + '#mf-tools{column-gap:6px!important}}' +
      '@media (max-width:1023px){' + X + '#mf-tools .mf-maps .basemap-btn{flex:1 1 auto!important}}' + ML_END)
if os.path.exists(os.path.join(ROOT, S2)):
    s = rd(S2)
    if ML_START in s:
        s = re.sub(re.escape(ML_START) + '.*?' + re.escape(ML_END), lambda _: ML, s, flags=re.S)
    else:
        s = one(s, '</head>', ML + '\n</head>', '</head>')
    wr(S2, s)

print('journey pages:', journey_pages)
print('big journeys:', [j['title'] for j in J])
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
if CHECK and changed:
    sys.exit(1)
