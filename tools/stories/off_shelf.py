#!/usr/bin/env python3
"""What counts as a story (Halley, 30 Dec 2026), kept true on the Bookshelf.

THE RULE, in Halley's words: "a picture DOES NOT = a story. a story is an interesting detail you don't get by looking at one
thing or connecting two."
  Not a story: a plaque, photo, certificate or census page told again in words; two dates, names or places set side by side;
  a list of papers; an open question (that is a Family Mystery).
  A story, even a short one from one record: "A banker and a milkman". It tells who stood up for her, which you would miss
  on the page.
  Never pad or invent anything to turn a record into a story. A picture goes in the album or Records, a fact on its person.

    python3 -I tools/stories/off_shelf.py            from the archive's root; safe to run again
    python3 -I tools/stories/off_shelf.py --check    exit 1 if anything is out of date, or a story has not been judged

Same file in georgeson-hiam and harris-ledford-archive; tools/stories/off_shelf.json is each archive's own:
  "kept"     every story on the shelf. A new story needs its title here, and it gets one only if it passes the rule.
  "off"      title -> {"why", "home"}: a story taken off, and where its picture or fact lives now.
  "joined"   small books that are now part of a whole story (written by whole_stories_2jan.py).
  "records"  papers that only a book showed, added to Records.     "notes"  facts that only a book told, added to the person.
  "calendar" a date only the story gave: title -> the row that takes its place. Other rows of an "off" story go, because the
             family's own event is already on that day.
A story taken off keeps its place in DISCOVERY_STORIES with "off": its new home, so no ?book= number moves and an old link
lands there. Nothing is deleted: no picture, source or fun fact.
Run it after any builder, then: node tools/site_search_26dec.js && python3 -I tools/version_tags.py
"""
import glob, json, os, re, sys

CHECK = '--check' in sys.argv
CONF = json.load(open('tools/stories/off_shelf.json', encoding='utf-8'))
OFF, DEC, changed, said = CONF['off'], json.JSONDecoder(), [], []
JOINED = CONF.get('joined', {})   # small books now told inside a whole story: whole_stories_2jan.py looks after them
dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def rd(p): return open(p, encoding='utf-8').read()


def wr(p, t):
    if rd(p) != t:
        changed.append(p)
        if not CHECK: open(p, 'w', encoding='utf-8').write(t)


def at(t, key, opener):
    """The JSON value that follows key: (value, start, end)."""
    i = t.index(opener, t.index(key) + len(key)); v, n = DEC.raw_decode(t[i:]); return v, i, i + n


def once(t, old, new, what):
    if new in t: return t
    if t.count(old) != 1: raise SystemExit('off_shelf: expected one %s, found %d' % (what, t.count(old)))
    return t.replace(old, new)


def label(home):
    return 'See the record' if 'view=records' in home else 'See the newspaper' if 'view=papers' in home else \
        'See the photograph' if 'view=album' in home else 'See the mystery' if home.startswith('mysteries') else 'See on the Wheel'


# ---- the stories themselves -------------------------------------------------------------------------------------------
data = rd('discoveries-data.js')
S, a, b = at(data, 'window.DISCOVERY_STORIES', '[')
titles = [x['t'] for x in S]
new = [t for t in titles if t not in OFF and t not in CONF['kept'] and t not in JOINED]
gone = [t for t in list(OFF) + CONF['kept'] if t not in titles]
if new or gone or set(OFF) & set(CONF['kept']):
    raise SystemExit('off_shelf: judge these by the rule at the top of this file, then list them in off_shelf.json:\n  ' + '\n  '.join(new + ['(no such story) ' + t for t in gone]))
for x in S:
    if x['t'] in OFF: x['off'] = OFF[x['t']]['home']
    elif x['t'] not in JOINED: x.pop('off', None)
idx = {i: x['off'] for i, x in enumerate(S) if x['t'] in OFF}
data = data[:a] + dump(S) + data[b:]
EV = re.compile(r',?\[-?\d+,"story",\d+,"(?:[^"\\]|\\.)*",(\d+),\d\]')


def no_ev(t):
    """People's life lists name the stories they are in."""
    t = EV.sub(lambda m: '' if int(m[1]) in idx else m[0], t)
    return t.replace('"ev":[,', '"ev":[').replace(',"ev":[]', '')


wr('discoveries-data.js', no_ev(data))

# ---- links to a story that is off go to its home, with a label that says so ---------------------------------------------
LINK = re.compile(r'discoveries\.html\?view=stories(&amp;|&)(?:branch=[^&"\'\s]*(?:&amp;|&))?book=(\d+)(?!\d)')
SAY = r'(?:Read (?:the|this) (?:related )?(?:family )?story|Read “[^”"<]*”)'
PAIR = re.compile(r'\["' + SAY + r'","(' + LINK.pattern + r')"\]')
ANCHOR = re.compile(r'(<a\b[^>]*href=")(' + LINK.pattern + r')("[^>]*>)' + SAY)


SELF = re.compile(r' ?<a\b[^>]*href="' + LINK.pattern + r'"[^>]*>[^<]*</a>')


def relink(t, page=''):
    home = lambda m, g: idx[int(m[g])].replace('&', m[g - 1])
    if page == 'mysteries.html':   # a mystery's card never links to itself
        t = SELF.sub(lambda m: '' if idx.get(int(m[2]), '').startswith('mysteries') else m[0], t)
        t = re.sub(r'\n?[ \t]*<p class="links"> *</p>', '', t)
    t = PAIR.sub(lambda m: dump([label(idx[int(m[3])]), home(m, 3)]) if int(m[3]) in idx else m[0], t)
    t = ANCHOR.sub(lambda m: m[1] + home(m, 4) + m[5] + label(idx[int(m[4])]) if int(m[4]) in idx else m[0], t)
    return LINK.sub(lambda m: home(m, 2) if int(m[2]) in idx else m[0], t)


# ---- calendar: the story's row goes; the day keeps the family's own event -------------------------------------------------
c = rd('calendar.html')
if 'const MENTIONS = ' in c:
    M, a, b = at(c, 'const MENTIONS = ', '[')
    keep = []
    for e in M:
        m = LINK.search(e.get('h', ''))
        if m and int(m[2]) in idx:
            sub = CONF.get('calendar', {}).get(e['t'])
            if not sub: continue
            e = dict(e, **sub)
        keep.append(e)
    if keep != M: wr('calendar.html', c[:a] + dump(keep) + c[b:])

# ---- the Wheel's cards: no story there that is not on the shelf; facts that only a book told -------------------------------
for f in sorted(glob.glob('wheel*.html')):
    t = rd(f)
    if 'STORY-PEOPLE-START' not in t: continue
    P, a, b = at(t, '/*STORY-PEOPLE-START*/', '{')
    P2 = {p: [x for x in l if x not in OFF] for p, l in P.items()}
    t = t[:a] + json.dumps({p: l for p, l in P2.items() if l}, ensure_ascii=False) + t[b:] if P2 != P else t
    T, a, b = at(t, '/*STORY-TEXT-START*/', '{')
    if set(T) & set(OFF): t = t[:a] + json.dumps({k: v for k, v in T.items() if k not in OFF}, ensure_ascii=False) + t[b:]
    for pid, line in CONF.get('notes', {}).items():
        m = re.search(r'"pid": ?"%s"' % pid, t)
        if not m: continue
        i = re.compile(r'"notes": ?').search(t, m.end()).end()
        old, n = DEC.raw_decode(t[i:])
        if line not in old: t = t[:i] + json.dumps((old.rstrip() + ('' if not old or old.rstrip()[-1] in '.!?)' else '.') + ' ' + line).strip(), ensure_ascii=False) + t[i + n:]
    wr(f, t)

# ---- the map and its Timeline ---------------------------------------------------------------------------------------------
t = rd('storymap.html')
L, a, b = at(t, 'const FAMILY_LORE = ', '[')
if any(x['title'] in OFF for x in L): t = t[:a] + json.dumps([x for x in L if x['title'] not in OFF], ensure_ascii=False) + t[b:]
if 'FAMILY_LORE.concat([' in t:
    X, a, b = at(t, 'FAMILY_LORE.concat(', '[')
    if any(x['title'] in OFF for x in X): t = t[:a] + json.dumps([x for x in X if x['title'] not in OFF], ensure_ascii=False) + t[b:]
if "'Read the family story' : 'Help solve it'" in t:   # the map's own doors name what they open
    t = t.replace("href.startsWith('discoveries') ? 'Read the family story' : 'Help solve it'",
                  "href.startsWith('mysteries') ? 'Help solve it' : href.startsWith('wheel') ? 'Open the Wheel profile' : /view=stories/.test(href) ? 'Read the family story' : 'See the record'")
    t = t.replace("place.href.startsWith('wheel') ? 'Open the Wheel profile' : 'Read the story'",
                  "place.href.startsWith('wheel') ? 'Open the Wheel profile' : /view=stories/.test(place.href) ? 'Read the story' : 'See the record'")
wr('storymap.html', t)
t = rd('map-explore-data.js')
Y, a, b = at(t, 'var S = ', '[')
for lay in Y:
    if lay['id'] != 'x-stories': continue
    for j in lay['journeys']:
        n = len(j['rows']); j['rows'] = [r for r in j['rows'] if r['t'] not in OFF]
        if len(j['rows']) == n or not j['rows']: continue
        ys = [r['y'] for r in j['rows'] if r.get('y')]
        j['y0'], j['y1'] = (min(ys), max(ys)) if ys else (None, 0)
        j['when'] = '' if not ys else str(ys[0]) if min(ys) == max(ys) else '%d to %d' % (min(ys), max(ys))
        fam = {k for r in j['rows'] for k in ([r['b']] if isinstance(r.get('b'), str) else r.get('b') or [])}
        if fam: j['groups'] = [g for g in j['groups'] if g in fam] or j['groups']; j['group'] = j['groups'][0]
    lay['journeys'] = [j for j in lay['journeys'] if j['rows']]
wr('map-explore-data.js', t[:a] + dump(Y) + t[b:])

# ---- Records: papers that only a book showed ---------------------------------------------------------------------------------
if CONF.get('records'):
    t = rd('album-records-data.js'); names = {p['id']: p for p in at(data, 'window.DISCOVERY_PEOPLE', '[')[0]}
    R, a, b = at(t, 'window.FF_RECORDS = ', '[')
    mine = {r['f'] for r in CONF['records']}; R2 = [r for r in R if r['f'] not in mine]
    for r in CONF['records']:
        th = os.path.join(os.path.dirname(r['f']), 'thumbs', os.path.basename(r['f']))
        if not os.path.exists(th):
            changed.append(th)
            if not CHECK:
                from PIL import Image
                with Image.open(r['f']) as im: im = im.convert('RGB'); im.thumbnail((360, 360)); im.save(th, 'JPEG', quality=72)
        e = dict(r, th=th, pp=[[names[p]['n'], p, names[p]['br']] for p in r['pp']])
        after = [k for k, x in enumerate(R2) if x['kind'] == r['kind'] and (x.get('y') or 9999) <= (r['y'] or 9999)]
        R2.insert(after[-1] + 1 if after else len(R2), e)
    if R2 != R: wr('album-records-data.js', t[:a] + '[\n  ' + ',\n  '.join(json.dumps(x, ensure_ascii=False) for x in R2) + '\n]' + t[b:])

# ---- the Discoveries page ------------------------------------------------------------------------------------------------------
t = rd('discoveries.html')
if 'function storyOurs(' not in t:
    t = re.sub(r'  function storySeen\(x\) \{ return (.*?); \}\n', lambda m: '  /* OFF-SHELF-31DEC: a story with "off" is no longer a book (tools/stories/off_shelf.py says why). Its fun fact stays, and leads to its home. */\n'
               '  function storyOurs(x) { return ' + m[1] + '; }\n  function storySeen(x) { return !x.off && storyOurs(x); }\n'
               "  function storyHref(x, k) { return x.off || 'discoveries.html?view=stories&book=' + k; }\n"
               "  function storyDoor(x) { var h = x.off || ''; return !h || /view=stories/.test(h) ? 'Read the story' : /view=records/.test(h) ? 'See the record' : /view=papers/.test(h) ? 'See the newspaper' : /view=album/.test(h) ? 'See the photograph' : /^mysteries/.test(h) ? 'See the mystery' : 'See on the Wheel'; }\n", t, count=1)
if 'function storyOurs(' not in t: raise SystemExit('off_shelf: storySeen not found')
t = re.sub(r"\(x\.(fact2?) && storySeen\(x\)\) tales\.push\((.*?) \+ ' <a href=\"discoveries\.html\?view=stories&amp;book=' \+ k \+ '\" data-book=\"' \+ k \+ '\">Read the story</a>\.' \}\)",
           r"""(x.\1 && storyOurs(x)) tales.push(\2 + ' <a href="' + esc(storyHref(x, k)) + '"' + (x.off ? '' : ' data-book="' + k + '"') + '>' + storyDoor(x) + '</a>.' })""", t)
t = once(t, "filter(function (x) { return x.b === b; }).length; return [n, String(n)]; }],\n    ['bride'", "filter(function (x) { return x.b === b && !x.off; }).length; return [n, String(n)]; }],\n    ['bride'", 'story count by family')
t = once(t, "stories:window.DISCOVERY_STORIES||[],storySeen,", "stories:window.DISCOVERY_STORIES||[],storySeen:storyOurs,storyHref,storyDoor,", 'fun fact call')
t = re.sub(r'function prepare\(\{facts,stories,storySeen,(?!storyHref)', 'function prepare({facts,stories,storySeen,storyHref,storyDoor,', t)
t = once(t, "a.href='discoveries.html?view=stories&book='+k;a.book=k;a.label='Read the story';", "a.href=storyHref(x,k);if(!x.off)a.book=k;a.label=storyDoor(x);", 'fun fact link')
t = once(t, "    var wantBook = state.book; state.book = null;\n", "    var wantBook = state.book; state.book = null;\n"
         "    var offBook = wantBook === null || wantBook === undefined ? null : (window.DISCOVERY_STORIES || [])[wantBook];   // an old link to a story that is no longer a book opens its home\n"
         "    if (offBook && offBook.off) { var shr = new URLSearchParams(location.search).get('share'); if (!shr || storyOurs(offBook)) { location.replace(offBook.off + (shr ? '&share=' + encodeURIComponent(shr) : '')); return; } }\n", 'wantBook line')
if 'Number.isInteger(x.storyIndex)' in t:
    t = once(t, "(window.DISCOVERY_STORIES || [])[x.storyIndex]) {", "(window.DISCOVERY_STORIES || [])[x.storyIndex] && !window.DISCOVERY_STORIES[x.storyIndex].off) {", 'article story link')
if 'KITCHEN = { stories: [' in t:
    t = re.sub(r'(KITCHEN = \{ stories: \[)([\d, ]*)\]', lambda m: m[1] + ', '.join(n for n in m[2].split(', ') if int(n) not in idx) + ']', t)
wr('discoveries.html', t)

# ---- every other page and data file ---------------------------------------------------------------------------------------------
for f in sorted(glob.glob('*.html') + glob.glob('*.js')):
    if f == 'site-search-data.js' or 'trial' in f: continue   # the search is rebuilt by its own tool
    t = rd(f); wr(f, relink(no_ev(t) if f.endswith('.js') else t, f))

f = 'tools/mysteries/solve-data.json'   # what the Mysteries page is built from


def tidy(v):
    if isinstance(v, list): return [tidy(x) for x in v if not (isinstance(x, dict) and (m := LINK.search(str(x.get('href', '')))) and int(m[2]) in idx)]
    return {k: tidy(x) for k, x in v.items()} if isinstance(v, dict) else v


v = json.loads(rd(f))
if tidy(v) != v: wr(f, json.dumps(tidy(v), ensure_ascii=False, indent=1) + ('\n' if rd(f).endswith('\n') else ''))

print('off_shelf: %d stories on the shelf, %d off%s' % (sum(1 for x in S if not x.get('off')), len(idx), '; ' + ('out of date: ' if CHECK else 'changed: ') + ', '.join(sorted(set(changed))) if changed else '; ok'))
sys.exit(1 if CHECK and changed else 0)
