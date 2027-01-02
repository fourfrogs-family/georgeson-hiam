"""Newspapers: real clippings only (Halley, 30 Dec 2026: "there should be no fake articles"). Identical in both family
archives; this archive's clippings are in tools/real_clippings_31dec.json. Safe to run again. Run from the archive root,
then version_tags.py:
    python3 -I tools/real_clippings_31dec.py [--check]
- No drawn stand-in card, and no empty box, for an article without a scan: its words take the room instead.
- An article with its real clipping always leads the front page and fills it first.
- The private store's stand-in no longer looks like a newspaper.
"clips": {the article's own headline (head0): {"img": file, "boxes": [name boxes], "why": why there is no typed text,
"texts": [typed text], "src": the Wheel's source key}} puts the real clipping on an article that was words only.
"private": keys of clippings kept in the private store (the clipping-links function's list must match)."""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
SITE = json.load(open('tools/real_clippings_31dec.json', encoding='utf-8'))
DEC = json.JSONDecoder()
texts, bad = {}, []


def get(f):
    if f not in texts: texts[f] = [open(f, encoding='utf-8').read()] * 2
    return texts[f][1]


def put(f, t): get(f); texts[f][1] = t


def rep(f, new, *olds):
    """Put new in place of whichever old wording this archive has."""
    t = get(f)
    if new in t: return
    hit = [o for o in olds if t.count(o) == 1]
    if len(hit) != 1: bad.append('%s: no single place for %s' % (f, new[:80])); return
    put(f, t.replace(hit[0], new))


D = 'discoveries.html'
# ---- the look: words where there is no scan ----
t = get(D)
t = re.sub(r'^\.pd-(?:mini|st:not\(\.lead\) \.pd-mini)\b[^\n]*\n', '', t, flags=re.M)
put(D, t)
PIC = ".pd-pic > img { position: absolute; inset: 0; margin: auto; max-width: calc(100% - 12px); max-height: calc(100% - 12px); object-fit: contain; }\n"
CSS = PIC + """/* REAL-CLIPPINGS-31DEC: an article without a scan has no frame; its words use the same room, so slots keep one size */
.pd-st.words .pd-t { -webkit-line-clamp: 9; height: calc(var(--pic) + 6px + 5.25em); font-size: 16px; }
"""
rep(D, CSS, PIC)
ART = "#viewer .v-art .why { font: 600 15px/1.45 Inter, system-ui, sans-serif; color: #7A5A12; text-align: left; }\n"
rep(D, ART + """/* REAL-CLIPPINGS-31DEC: a summary reads as a note, never as a page of newsprint */
#viewer.np .v-art.note:not([hidden]) { background: #fff; box-shadow: none; border-radius: 10px; font-family: Inter, system-ui, sans-serif; }
#viewer .v-art.note h4 { margin: 0 0 8px; font-size: 1.35em; line-height: 1.2; text-align: left; text-transform: none; }
#viewer .v-art.note p { text-align: left; hyphens: manual; }
""", ART)
# ---- a private-store clipping that is open to the archive's visitors is a scan like any other (Clint's archive had this) ----
if 'function pdFam(x)' not in get(D):
    rep(D, """  function pdFam(x) {   // a clipping kept in the private store and opened for anyone with the archive link (family-media-list.js; Halley 21 Dec 2026)
    var M = window.FF_FAMILY_MEDIA, m = /(?:^|\\/)img-([a-z0-9]{10})\\.jpg$/.exec(String(x.img || ''));
    return !!(M && m && M.links && (M.open || []).indexOf(m[1]) >= 0);
  }
  function pdHeld(x) { return !!x.held || (!!x.img && !pdFam(x) && ((x.y || 0) >= 1964 || (PD_TX.held || []).indexOf(pdBase(x.img)) >= 0)); }   // in copyright: the story in brief, never the scan""",
        """  function pdHeld(x) { return !!x.held || (!!x.img && ((x.y || 0) >= 1964 || (PD_TX.held || []).indexOf(pdBase(x.img)) >= 0)); }   // in copyright: the story in brief, never the scan""")
# ---- the front page: real clippings first ----
rep(D, "var score = function (x) { return (pdScan(x) ? 1000 : 0) + pdWho(x).length * 10 + (x.y ? 1 : 0); };   // REAL-CLIPPINGS-31DEC: an article with its clipping always comes before one without",
    "var score = function (x) { return pdWho(x).length * 10 + (pdScan(x) || !x.img ? 3 : 0) + (x.y ? 1 : 0); };")
rep(D, "var c = best(by[s]).filter(function (x) { return front.indexOf(x) < 0 && pdScan(x); })[0];",
    "var c = best(by[s]).filter(function (x) { return front.indexOf(x) < 0; })[0];")
m = re.search(r"(  function pdPic\(x\) \{\n[^\n]*\n)([^\n]*\n)", get(D))
if not m: bad.append('discoveries.html: no pdPic')
else: put(D, get(D).replace(m.group(0), m.group(1) + "    return '';   // REAL-CLIPPINGS-31DEC: no scan, no picture; never a drawn clipping\n"))
rep(D, """(lead ? ' lead' : '') + (pdScan(x) ? '' : ' words') + '" role="listitem\"""", """(lead ? ' lead' : '') + '" role="listitem\"""")
rep(D, """</span>' + (pdScan(x) ? '<span class="pd-pic">' + pdPic(x) + '</span>' : '') +""", """</span><span class="pd-pic">' + pdPic(x) + '</span>' +""")
# ---- opened: a short note, not a newspaper page ----
MS = """      d.art = '<p class="ms">' + esc(paper || 'Newspaper') + (x.date ? ' · ' + esc(x.date) : x.y ? ' · ' + x.y : '') + '</p><h4 class="lb">' + esc(x.head) + '</h4>' +"""
rep(D, """      d.note = !x.body; d.art = (x.body ? '<p class="ms">' + esc(paper || 'Newspaper') + (x.date ? ' · ' + esc(x.date) : x.y ? ' · ' + x.y : '') + '</p>' : '') + '<h4 class="lb">' + esc(x.head) + '</h4>' +""", MS)
rep(D, """</p><p class="why">We don\\u2019t have a copy of this clipping yet.</p><p class="ct">'""",
    """</p><p class="why">The Gazette includes a summary and the source citation.</p><p class="ct">'""",
    """</p><p class="why">'+(x.summaryOnly ? 'This is a summary of the newspaper item.' : 'This clipping is still under copyright, so its story is told in brief here.')+'</p><p class="ct">'""")
rep(D, "  function pdArt(d) { VART.classList.toggle('note', !!d.note); VART.innerHTML = d.art;", "  function pdArt(d) { VART.innerHTML = d.art;")

# ---- the private store's stand-in: a plain line of words ----
F = 'ff-family-media.js'
rep(F, """      '<rect width="600" height="400" fill="#f4efe3"/>' +
      '<text""", """      '<rect width="600" height="400" fill="#f4efe3"/>' +
      '<rect x="24" y="24" width="552" height="352" fill="none" stroke="#b9ad93" stroke-width="2" stroke-dasharray="8 6"/>' +
      '<g fill="#d9cfb8"><rect x="70" y="80" width="460" height="14"/><rect x="70" y="112" width="200" height="10"/>' +
      '<rect x="290" y="112" width="240" height="10"/><rect x="70" y="134" width="200" height="10"/><rect x="290" y="134" width="240" height="10"/></g>' +
      '<text""")

# an open clipping says it is loading, never an empty beige square, and never asks anyone to sign in
rep(F, """  // PAGE-SPEED-27DEC: a lazy picture""".replace('  // PAGE', """  // REAL-CLIPPINGS-31DEC: what an open clipping shows until its picture arrives, or when it can't be fetched
  function word(lines) {   // short stacked lines: a tall photo frame shows only the middle half of this card
    var top = 212 - (lines.length - 1) * 23;
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400"><rect width="600" height="400" fill="#f4efe3"/>' +
      '<g text-anchor="middle" font-family="system-ui,sans-serif" font-size="36" fill="#4a514d">' + lines.map(function (s, i) { return '<text x="300" y="' + (top + i * 46) + '">' + s + '</text>'; }).join('') + '</g></svg>');
  }
  // LOADING-WORDS-2JAN (Halley: "even when it is a picture not an article… can we have more fun with that language"): the words
  // fit what is coming, from the lists in family-media-list.js; a picture on no list gets words that suit anything. Each picture
  // always gets the same line. Many of these are obituaries, so the lines stay gentle. | starts a new line; 16 letters a line at most.
  var SAY = {
    photo: ['Dusting off|the photo…', 'Opening|the album…', 'Hopping to|the album…'],
    clipping: ['Unfolding|the paper…', 'Smoothing|the creases…', 'Opening the|scrapbook…'],
    record: ['Opening|the drawer…', 'Untying|the ribbon…', 'Dusting off|the page…'],
    picture: ['Up in|the attic…', 'Opening|the trunk…', 'Hopping|right to it…']
  };
  var KIND = {};
  [['photos', 'photo'], ['clippings', 'clipping'], ['records', 'record']].forEach(function (p) { (M[p[0]] || []).forEach(function (k) { KIND[k] = p[1]; }); });
  function kind(name) { return KIND[name.slice(4, 14)] || 'picture'; }
  function wait(name) {
    var say = SAY[kind(name)], n = 0;
    for (var i = 4; i < 14; i++) n = (n * 31 + name.charCodeAt(i)) % 997;
    return word(say[n % say.length].split('|'));
  }
  function missed(img, name) {
    var say = ['This ' + kind(name), 'didn\u2019t load.', 'Refresh the page', 'to try again.'];
    img.src = word(say); img.alt = say.join(' ');
  }

  // PAGE"""), "  // PAGE-SPEED-27DEC: a lazy picture")
rep(F, "    img.src = OPEN[hit.name.slice(4, 14)] ? wait(hit.name) : tile();", "    img.src = near && OPEN[hit.name.slice(4, 14)] ? BLANK : tile();")
rep(F, "      img.src = OPEN[hit.name.slice(4, 14)] ? wait(hit.name) : BLANK;", "      img.src = BLANK;")
rep(F, """        if (OPEN[hit.name.slice(4, 14)]) { missed(img, hit.name); return; }
        if (near) img.src = tile();
        img.alt = 'Family clipping. Sign in with your family account to see it.';""", """        if (near) img.src = tile();
        img.alt = 'Family clipping. Sign in with your family account to see it.';""")

rep(F, """      if (url) {
        // the words stay until the picture has arrived, so the frame is never empty
        var pre = new Image(), mine = function () { return img.getAttribute('data-ff-family-req') === token; };
        pre.referrerPolicy = 'no-referrer';
        pre.onload = function () {
          if (!mine()) return;
          img.referrerPolicy = 'no-referrer';
          img.src = url;
          var a = img.getAttribute('data-ff-family-alt'); if (a) img.alt = a;
        };
        pre.onerror = function () { if (mine()) missed(img, hit.name); };
        pre.src = url;
      } else {""", """      if (url) {
        img.referrerPolicy = 'no-referrer';
        img.src = url;
        var a = img.getAttribute('data-ff-family-alt'); if (a) img.alt = a;
      } else {""")

# ---- this archive's real clippings ----
clips = SITE.get('clips', {})
P = 'papers-data.js'


def objects(t, key):
    """(start, end, object) of each object in the data that carries this key."""
    for m in list(re.finditer(r'\{(?="|\s)', t)):
        try: o, e = DEC.raw_decode(t, m.start())
        except ValueError: continue
        if isinstance(o, dict) and key in o: yield m.start(), e, o


if clips:
    t = get(P); edits = []; seen = set()
    for a, b, o in objects(t, 'head'):
        c = clips.get(o['head'])
        if not c: continue
        seen.add(o['head'])
        new = dict(o); new['img'] = c['img']
        for k in ('held', 'summaryOnly'): new.pop(k, None)
        if c.get('why'): new['txWhy'] = c['why']
        if new != o: edits.append((a, b, new))
    for h in clips:
        if h not in seen: bad.append('papers-data.js: no article headed ' + h)
    for a, b, o in reversed(edits): t = t[:a] + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + t[b:]
    put(P, t)
    # words, name boxes, headlines, sections and Back then notes follow the article to its clipping's file name
    X = 'papers-text.js'; t = get(X); i = t.index('window.FF_PAPER_TEXT = ') + 23
    d, n = DEC.raw_decode(t[i:]); J = json.loads(get('tools/papers_text.json'))
    for S, ctx in ((d, 'ctx'), (J, 'context')):
        for h, c in clips.items():
            for part in (ctx, 'heads', 'secs'):
                if 'head:' + h in S.get(part, {}): S[part][c['img']] = S[part]['head:' + h]
            if c.get('boxes'): S.setdefault('boxes', {})[c['img']] = c['boxes']
            if c.get('texts'): S['texts'][c['img']] = c['texts']
    was, _ = DEC.raw_decode(t[i:])
    if d != was: put(X, t[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + t[i + n:])
    if J != json.loads(get('tools/papers_text.json')): put('tools/papers_text.json', json.dumps(J, ensure_ascii=False, indent=1) + '\n')
    # the same clippings on the Wheel's cards
    srcs = {c['src']: c['img'] for c in clips.values() if c.get('src')}
    for w in sorted(glob.glob('wheel*.html')):
        t = get(w)
        for k, img in srcs.items():
            for m in reversed(list(re.finditer(r'"%s":\s*(?=\{)' % k, t))):
                o, e = DEC.raw_decode(t, m.end())
                if o.get('held'):
                    o['f'] = img; del o['held']
                    t = t[:m.end()] + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + t[e:]
        put(w, t)

# ---- the private store's list ----
priv = SITE.get('private', [])
if priv:
    t = get('family-media-list.js')
    for name in ('open', 'keys', 'clippings'):
        def add(m):
            have = m.group(2).split()
            return m.group(1) + ' '.join(have + [k for k in priv if k not in have]) + "'"
        t, n = re.subn(r"(\b%s: ')([^']*)'" % name, add, t)
        if n != 1: bad.append('family-media-list.js: no ' + name)
    put('family-media-list.js', t)

for img in [c['img'] for c in clips.values()]:
    m = re.match(r'img-([a-z0-9]{10})\.jpg$', img)
    if m and os.path.exists(img): bad.append('private-store file in the tree: ' + img)
    if not m and not os.path.exists(img): bad.append('missing picture: ' + img)

changed = [f for f, (a, b) in texts.items() if a != b]
if bad: print('real_clippings_31dec: FAIL\n  ' + '\n  '.join(bad)); sys.exit(1)
if CHECK:
    print('real_clippings_31dec: ' + ('would change ' + ', '.join(changed) if changed else 'OK')); sys.exit(1 if changed else 0)
for f in changed: open(f, 'w', encoding='utf-8').write(texts[f][1])
print('real_clippings_31dec: changed ' + (', '.join(changed) or 'nothing'))
