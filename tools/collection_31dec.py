"""Collection, second round of Council's 30 Dec 2026 review: Bookshelf list, Records in short groups, clear record titles,
and articles kept for a documented family connection. Identical in every family archive; this archive's words are in
tools/collection_31dec.json. Safe to run again. Run from the archive root, then site_search_26dec.js and version_tags.py:
    python3 -I tools/collection_31dec.py [--check]
"titles" and "sources": {picture file: [old words, new words]}. "kinds": {picture file: [old kind, new kind, kind group]}.
"why": {article title: the family connection, said in one line}. "aside": [article titles] stay in papers-data.js and open
from a direct link, and are left out of the lists until their connection is settled."""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
SITE = json.load(open('tools/collection_31dec.json', encoding='utf-8'))
texts, bad = {}, []


def get(f):
    if f not in texts: texts[f] = [open(f, encoding='utf-8').read()] * 2
    return texts[f][1]


def rep(f, old, new):
    t = get(f)
    if new in t: return
    if t.count(old) != 1: bad.append('%s: %d places for %s' % (f, t.count(old), old[:70])); return
    texts[f][1] = t.replace(old, new)


D = 'discoveries.html'
# ---- the Bookshelf can be read as a list ----
SPINES = 'BOOKSHELF-SPINES-31DEC' in get(D)   # tools/bookshelf_spines_31dec.py redrew the shelf and its controls; the list below it stays
if not SPINES: rep(D, """      <span class="sortlab" id="st-sortlab">Sort the shelf</span>""",
    """      <span class="sortseg st-view" id="st-view" role="group" aria-label="Show the books as"><button type="button" data-st-view="shelf" aria-pressed="true">Shelf</button><button type="button" data-st-view="list" aria-pressed="false">List</button></span>
      <span class="sortlab" id="st-sortlab">Sort the shelf</span>""")
LIST = r"""  /* BOOK-LIST-31DEC (Council 30 Dec): the same books in the same order as a plain list, with a line on each. */
  var LIST_STEP = 12;
  function listFirst(t) {   // the first whole sentence; "Rev." or "J." does not end one
    t = String(t || ''); var re = /[.!?][\u201d"\u2019']?(?=\s+[\u201c"A-Z0-9])/g, m;
    while ((m = re.exec(t))) { var s = t.slice(0, m.index + m[0].length); if (s.length > 25 && !/\b(?:Mr|Mrs|Dr|St|Rev|Jr|Sr|Col|Capt|No|[A-Z])\.$/.test(s)) return s; }
    return t;
  }
  function listMore(n, total) { return n < total ? '<button type="button" class="fr-more li-more" data-li-more>Show more</button>' : ''; }
  function shelfAsList(box) {
    var L = shelf.list, extra = shelf.extra || [], S = L.concat(extra), n = Math.min(S.length, arx.books), h = '', open = false;
    for (var i = 0; i < n; i++) {
      var x = S[i], lab = i < L.length ? shelf.label[i] : x.lab || '';
      if (lab) { h += (open ? '</ul>' : '') + '<h2 class="li-h">' + esc(lab) + '</h2><ul class="li-ul">'; open = true; }
      var who = i < L.length ? (x.who || []).map(function (id) { return PEOPLE.filter(function (p) { return p.id === id; })[0]; }).filter(function (p) { return p && has(p.br); }) : [];
      h += '<li><span class="ar-dot" style="background:' + col(x.b) + '" aria-hidden="true"></span><span class="li-b">' +
        (i < L.length ? '<button type="button" class="ar-link st-b" data-book="' + i + '" aria-expanded="false">' + esc(x.t) + '</button>' : '<a class="ar-link st-b" href="' + esc(x.href) + '">' + esc(x.t) + '</a>') +
        '<span class="rc-meta">' + esc([x.y || (x.say ? '' : 'Date not recorded'), x.say || arPlace(x.pl)].filter(Boolean).join(' \u00b7 ')) + '</span>' +
        (x.d ? '<span class="li-d">' + esc(listFirst(x.d)) + '</span>' : '') +
        (who.length ? '<span class="rc-who">' + who.map(function (p) { return '<a href="wheel.html?person=' + encodeURIComponent(p.id) + '">' + esc(p.n) + '</a>'; }).join(', ') + '</span>' : '') + '</span></li>';
    }
    box.innerHTML = h + (open ? '</ul>' : '') + listMore(n, S.length);
    shelf.width = box.clientWidth; shelf.vh = window.innerHeight;
    if (shelf.open >= 0) { var o = shelf.open; shelf.open = -1; openBook(o, true); }
  }
  document.addEventListener('click', function (e) {
    var v = e.target.closest('[data-st-view]');
    if (v) { arx.shelf = v.getAttribute('data-st-view'); history.replaceState(null, '', url()); renderStories(); v.focus({ preventScroll: true }); return; }
    if (!e.target.closest('[data-li-more]')) return;
    var rec = state.view === 'records', was = rec ? arx.recs : arx.books;
    if (rec) arx.recs += LIST_STEP; else arx.books += LIST_STEP;
    history.replaceState(null, '', url());
    if (rec) renderRecords(); else packShelves();
    var nx = document.querySelectorAll(rec ? '#rc-out > li .ar-link' : '#st-list .st-b')[was]; if (nx) nx.focus({ preventScroll: true });
  });
"""
if SPINES:
    if LIST not in get(D): bad.append('the Bookshelf list')
else: rep(D, "  function packShelves() {\n", LIST + "  function packShelves() {\n    if (document.getElementById('st-list').classList.contains('as-list')) { shelfAsList(document.getElementById('st-list')); return; }\n")
if not SPINES: rep(D, "    var sort = SORTS[state.sort] ? state.sort : 'time', key = SORTS[sort][1], order = [], groups = {};",
    "    document.getElementById('st-list').classList.toggle('as-list', arx.shelf === 'list');\n    Array.prototype.forEach.call(document.querySelectorAll('[data-st-view]'), function (b) { var on = b.getAttribute('data-st-view') === arx.shelf; b.setAttribute('aria-pressed', String(on)); b.classList.toggle('on', on); });\n"
    "    var sort = SORTS[state.sort] ? state.sort : 'time', key = SORTS[sort][1], order = [], groups = {};\n    var listKey = sort + '|' + S.length + '|' + (S[0] ? S[0].t : ''); if (shelf.listKey !== undefined && shelf.listKey !== listKey) { arx.books = LIST_STEP; if (/[?&]upto=/.test(location.search)) history.replaceState(history.state, '', url()); } shelf.listKey = listKey;   // another order or family starts at the top")
rep(D, "b = document.querySelector('.book.out'), stage", "b = document.querySelector('.book.out, .st-b.out'), stage")
rep(D, """    var x = shelf.list[i], btn = document.querySelector('.book[data-book="' + i + '"]');""",
    """    if (arx.shelf === 'list' && i >= arx.books && i < shelf.list.length) { arx.books = Math.ceil((i + 1) / LIST_STEP) * LIST_STEP; shelfAsList(document.getElementById('st-list')); }
    var x = shelf.list[i], btn = document.querySelector('.book[data-book="' + i + '"], .st-b[data-book="' + i + '"]');""")
rep(D, *[(o, o.replace("'.book[data-book]'", "'.book[data-book], .st-b[data-book]'").replace("'.book')", "'.book, .st-b[data-book]')")) for o in ("var book = e.target.closest('.book[data-book]');", "var book = e.target.closest('.book');") if o in get(D) or o.replace("'.book')", "'.book, .st-b[data-book]')").replace("'.book[data-book]'", "'.book[data-book], .st-b[data-book]'") in get(D)][0])
# ---- Records come twelve at a time; the count, search and viewer still cover them all ----
rep(D, "var arx = { mode: 'grid', kind: 'all', person: '', dec: '' };", "var arx = { mode: 'grid', kind: 'all', person: '', dec: '', shelf: 'shelf', books: 12, recs: 12 };")
rep(D, "    arCur.records = L;\n", "    arCur.records = L;\n    var recKey = [arx.kind, arx.person, arx.dec, L.length].join('|'); if (arx.recKey !== undefined && arx.recKey !== recKey) { arx.recs = LIST_STEP; if (/[?&]upto=/.test(location.search)) history.replaceState(history.state, '', url()); } arx.recKey = recKey;   // RECORDS-12-31DEC\n")
rep(D, "    document.getElementById('rc-out').innerHTML = L.length ? L.map(function (x, i) {", "    document.getElementById('rc-out').innerHTML = L.length ? L.slice(0, arx.recs).map(function (x, i) {")
rep(D, "        '<p class=\"rc-who\">' + arWho(x) + '</p></li>';\n    }).join('') :", "        '<p class=\"rc-who\">' + arWho(x) + '</p></li>';\n    }).join('') + (L.length > arx.recs ? '<li class=\"li-end\">' + listMore(arx.recs, L.length) + '</li>' : '') :")
rep(D, "    if (state.view === 'album' && arx.mode === 'list') q.push('show=list');\n",
    "    if (state.view === 'album' && arx.mode === 'list' || state.view === 'stories' && arx.shelf === 'list') q.push('show=list');\n    var up = state.view === 'records' ? arx.recs : state.view === 'stories' && arx.shelf === 'list' ? arx.books : 0; if (up > LIST_STEP) q.push('upto=' + up);\n")
rep(D, "  function arRead(q) { arx.mode = q.get('show') === 'list' ? 'list' : 'grid';",
    "  function arRead(q) { var vw = q.get('view'), up = Math.max(1, Math.min(200, Math.ceil((+q.get('upto') || 0) / 12))) * 12; if (vw === 'stories') { arx.shelf = q.get('show') === 'list' ? 'list' : 'shelf'; arx.books = up; } if (vw === 'records') { arx.recs = up; arx.recKey = undefined; } arx.mode = vw !== 'stories' && q.get('show') === 'list' ? 'list' : 'grid';")
CSS = '''<style id="collection-31dec">/* COLLECTION-31DEC */
#st-list.as-list{background:none;border:0;box-shadow:none;padding:4px 0 0;min-height:0}
#st-list.as-list::before,#st-list.as-list::after{display:none}
.li-h{margin:18px 0 4px;font:700 18px/1.3 Inter,system-ui,sans-serif;color:var(--ink)}
.li-ul{margin:0;padding:0;list-style:none}
.li-ul li{display:grid;grid-template-columns:14px minmax(0,1fr);gap:0 8px;padding:8px 0;border-bottom:1px solid var(--hair)}
.li-ul .ar-dot{margin-top:18px}
.li-b{display:block;min-width:0}.li-b>.ar-link{display:inline-flex;align-items:center;min-height:44px;font-size:16px}
.li-d,.li-b .rc-who{display:block;max-width:75ch;font:400 15px/1.45 Inter,system-ui,sans-serif;color:var(--ink)}
.li-more{margin:16px auto 8px}
.rc-list li.li-end{display:block;border:0}
.sortseg.st-view{flex:none}
@media (max-width:640px){.crownctl .sortseg.st-view{order:1;flex:0 0 auto}.sortseg.st-view button{padding:0 14px}}
</style>
'''
if SPINES: CSS = re.sub(r'(?m)^[^\n]*\.sortseg\.st-view[^\n]*\n', '', CSS)
t = get(D); t0 = re.sub(r'<style id="collection-31dec">.*?</style>\n', '', t, flags=re.S)
i = t0.index('<style id="council-31dec">') if '<style id="council-31dec">' in t0 else t0.index('</head>'); texts[D][1] = t0[:i] + CSS + t0[i:]
# ---- Newspapers: a documented family connection keeps an article; a mere shared name waits, off the lists ----
rep(D, "(window.DISCOVERY_PAPERS || []).filter(function (x) { var bs = x.bs", "(window.DISCOVERY_PAPERS || []).filter(function (x) { if (x.aside && x !== state.asked) return false; var bs = x.bs")
rep(D, "    var want = state.paper; state.paper = null;\n    pdBuild();", "    var want = state.paper; state.paper = null; if (want !== null && want !== undefined) state.asked = (window.DISCOVERY_PAPERS || [])[want];\n    pdBuild();")
rep(D, "var bs = x.bs || (x.b ? [x.b] : []); if (!bs.some(has) || !matchesPerson(", "var bs = x.bs || (x.b ? [x.b] : []); if (x.aside || !bs.some(has) || !matchesPerson(")
rep(D, "    var x = d.x || {}, out = '', my = x.myst || [];\n", "    var x = d.x || {}, out = '', my = x.myst || [];\n    if (x.why) out += '<span class=\"pc-see\"><span class=\"pc-h\">Family connection</span><span>' + pcText(x.why, [], x.y) + '</span></span>';\n")
if 'newspaperFinds' in get(D):
    rep(D, "if(!branches.includes(f.b)||!item?.bs?.includes(f.b)) continue;", "if(item?.aside||!branches.includes(f.b)||!item?.bs?.includes(f.b)) continue;")
S = 'tools/site_search_26dec.js'
rep(S, "if (!x || x.privacyHold) return; item('paper'", "if (!x || x.privacyHold || x.aside) return; item('paper'")
js = lambda s: json.dumps(s, ensure_ascii=False)
P = 'papers-data.js'
for mark, L in (('why', SITE['why']), ('aside', SITE['aside'])):
    for head in L:
        key = '"head":' + js(head); add = ('"why":%s,' % js(L[head])) if mark == 'why' else '"aside":1,'
        t = get(P)
        if t.count(key) != 1: bad.append('article %d: %s' % (t.count(key), head)); continue
        i = t.index(key)
        t = t[:i]
        t = re.sub(r'"why":"(?:[^"\\]|\\.)*",$', '', t) if mark == 'why' else re.sub(r'"aside":1,$', '', t)
        texts[P][1] = t + add + get(P)[i:]
# ---- a record is named for its people and event; its book or register stays in the source line ----
PAGES = ['album-records-data.js', 'wheel.html', 'calendar.html', 'storymap.html', 'places.html', 'cards.html'] + sorted(glob.glob('wheel-*.html'))
PAGES = [f for f in PAGES if os.path.exists(f)]


def around(t, i):
    """the smallest {...} or [...] round position i, then the next ones out"""
    a = i
    for _ in range(4):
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
        yield t[a:b + 1]


olds = {}
for k in ('titles', 'sources'):
    for img, (old, new) in SITE.get(k, {}).items(): olds.setdefault(old, []).append((img, new))
for f in PAGES:
    t = get(f)
    for old, L in olds.items():
        for q in {js(old), js(old).replace("'", '&#x27;')}:
            i = t.find(q)
            while i >= 0:
                hit = None
                for part in around(t, i):
                    hit = [n for img, n in L if img in part]
                    if hit: break
                if hit and len(set(hit)) == 1:
                    n = js(hit[0]); t = t[:i] + n + t[i + len(q):]; i = t.find(q, i + len(n))
                else: i = t.find(q, i + len(q))
    for img, (old, new, group) in SITE.get('kinds', {}).items():   # the same kind beside the title on the Wheel and maps
        for gap in ('', ' '):   # some pages are written with a space after the colon
            q, n = '"hk":%s"%s \u00b7 ' % (gap, old), '"hk":%s"%s \u00b7 ' % (gap, new)
            i = t.find(q)
            while i >= 0:
                if any(img in part for part in list(around(t, i))[:1]): t = t[:i] + n + t[i + len(q):]
                i = t.find(q, i + 1)
    texts[f][1] = t
R = 'album-records-data.js'
t = get(R)
for img, (old, new) in SITE['titles'].items():
    if not re.search(r'"f": ?"[^"]*%s", ?"th": ?"[^"]*", ?"t": ?%s' % (re.escape(img), re.escape(js(new))), t): bad.append('title not set: ' + img)
for img, (old, new, group) in SITE.get('kinds', {}).items():
    m = re.search(r'\{"f": ?"[^"]*%s".*?"kind": ?"(\w+)", ?"k": ?"([^"]*)"\}' % re.escape(img), t)
    if not m: bad.append('kind: ' + img); continue
    if m[2] not in (old, new): bad.append('kind is %s: %s' % (m[2], img)); continue
    o = m[0]; n = re.sub(r'"kind": ?"\w+", ?"k": ?"[^"]*"\}$', '"kind": "%s", "k": "%s"}' % (group, new), o); t = t.replace(o, n)
texts[R][1] = t
stamp = re.compile(r'\?v=[0-9a-f]{8}(?=")')
dirty = [f for f, (a, b) in texts.items() if stamp.sub('', a) != stamp.sub('', b)]
if CHECK or bad:
    print('collection_31dec:', 'OK' if not dirty and not bad else 'NOT APPLIED %s %s' % (['wheel page' if f.startswith('wheel-') else f for f in dirty], bad)); sys.exit(1 if dirty or bad else 0)
for f in dirty: open(f, 'w', encoding='utf-8').write(texts[f][1])
print('collection_31dec: changed %d files' % len(dirty))
