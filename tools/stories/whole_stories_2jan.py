#!/usr/bin/env python3
"""Whole stories on the Bookshelf (Halley, 2 Jan 2027: "it all comes in chunks but nothing is cohesive and i'm still not sure
who these people are to me"; "we need to solve this as a larger problem"; card: "A. One book, one whole story").

THE RULE
  1. One book tells one whole story. Small books about the same people and the same stretch of life are one book, told in order.
  2. Every book says, in one line under its title, how its people join the family. It names someone near the middle of the
     Wheel ("Kirsten Rasmussen was Donald Georgeson's great-grandmother"), never the reader (Halley, 13 Dec 2026).
  3. A long life with several full stories keeps them, in order, and each one names the next ("next" in the JSON).

    python3 -I tools/stories/whole_stories_2jan.py            from the archive's root; safe to run again
    python3 -I tools/stories/whole_stories_2jan.py --check    exit 1 if anything is out of date, or a book on the shelf
                                                              has no line saying how its people join the family
Same file in georgeson-hiam, harris-ledford-archive and mustermann-vandersample; whole_stories_2jan.json is each archive's own:
  "stories"  whole stories: t, y, pl, b, who, tp, w (the line), d (paragraphs), from (the small books it joins),
             pics (small books whose pictures it shows; left out = all), ctx (small book whose "Back then" note it keeps)
  "ties"     the line for every other book on the shelf, by title       "next"  one life's books, in order
A new story is added at the end of DISCOVERY_STORIES, so no ?book= number moves. The small books it joins stay there with
"off": the whole story, so an old link opens it. Their dated moments stay on the Map, Timeline and Calendar, and their
pictures, sources and fun facts stay. Then run: off_shelf.py (gh, hl), node tools/site_search_26dec.js, version_tags.py last.
"""
import glob, json, os, re, sys

CHECK = '--check' in sys.argv
C = json.load(open('tools/stories/whole_stories_2jan.json', encoding='utf-8'))
DEC, changed = json.JSONDecoder(), []
dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def rd(p): return open(p, encoding='utf-8').read()


def wr(p, t):
    if rd(p) != t:
        changed.append(p)
        if not CHECK: open(p, 'w', encoding='utf-8').write(t)


def at(t, key, opener):
    i = t.index(opener, t.index(key) + len(key)); v, n = DEC.raw_decode(t[i:]); return v, i, i + n


def put(t, old, new, what):
    if new in t: return t
    if t.count(old) != 1: raise SystemExit('whole_stories: expected one %s, found %d' % (what, t.count(old)))
    return t.replace(old, new)


data = rd('discoveries-data.js')
S, a, b = at(data, 'window.DISCOVERY_STORIES', '[')
by = {x['t']: x for x in S}
default = json.load(open('tools/stories/story_sources.json', encoding='utf-8'))['default']


def sources(x):
    """What the Source button lists for a small book (the page's own ssList)."""
    if x.get('so'): return [list(s) for s in x['so']]
    return [[(f['t'].rstrip('. ') + '. ' if f.get('t') else '') + re.sub(r'^Source:\s*', '', f['sx']).strip(), '', '', f['f']]
            for f in x.get('f') or [] if f.get('sx')]


joined = {}
for c in C['stories']:
    lost = [t for t in c['from'] + c.get('pics', []) if t not in by]
    if lost: raise SystemExit('whole_stories: no such story: ' + '; '.join(lost))
    so, pics = [], []
    for t in c['from']:
        joined[t] = c['t']
        so += [s for s in sources(by[t]) if s[0] not in [q[0] for q in so]]
    for t in c.get('pics', c['from']):
        pics += [f for f in by[t].get('f') or [] if f['f'] not in [p['f'] for p in pics]]
    so += [list(s) for s in c.get('so', []) if s[0] not in [q[0] for q in so]]   # a record the small books didn't name
    shown = [p['f'] for p in pics]   # a source we hold as a picture opens that picture
    so = [s[:3] + [shown.index(s[3])] if len(s) > 3 and s[3] in shown else s[:2] if len(s) > 3 else s for s in so]
    x = by.get(c['t'])
    if x is None: x = {}; S.append(x); by[c['t']] = x
    x.clear()
    x.update({'y': c['y'], 't': c['t'], 'pl': c['pl'], 'b': c['b'], 'd': '\n\n'.join(c['d']), 'who': c['who'], 'tp': c['tp'], 'w': c['w'], 'so': so or [[default, '']]})
    if pics: x['f'] = pics
    k = by.get(c.get('ctx'))
    if k and k.get('ctx'): x['ctx'], x['src'] = k['ctx'], k.get('src', [])
home = {t: 'discoveries.html?view=stories&book=%d' % S.index(by[n]) for t, n in joined.items()}
for x in S:
    if x['t'] in home: x['off'] = home[x['t']]; x.pop('w', None)
    elif x['t'] in C.get('ties', {}): x['w'] = C['ties'][x['t']]
    x.pop('nx', None)
line = C.get('next', [])
for t, n in zip(line, line[1:]): by[t]['nx'] = S.index(by[n])
bare = [x['t'] for x in S if not x.get('off') and not x.get('w')]
if bare: raise SystemExit('whole_stories: say how these people join the family ("ties" or "stories" in whole_stories_2jan.json):\n  ' + '\n  '.join(bare))
bad = [x['t'] for x in S if not x.get('off') and re.search(r'\b(your|you|my|our)\b', x['w'], re.I)]
if bad: raise SystemExit('whole_stories: the line names a person on the Wheel, never the reader: ' + '; '.join(bad))
data = data[:a] + dump(S) + data[b:]
at_old = {i: S.index(by[joined[x['t']]]) for i, x in enumerate(S) if x['t'] in joined}
# people's life lists keep each dated moment and open the whole story
data = re.sub(r'(\[-?\d+,"story",\d+,"(?:[^"\\]|\\.)*",)(\d+)(,\d\])', lambda m: m[1] + str(at_old.get(int(m[2]), int(m[2]))) + m[3], data)
wr('discoveries-data.js', data)

if joined:   # the notes other story tools put back
    for p, key in (('tools/stories/story_sources.json', 'so'), ('tools/stories/story_context.json', 'ctx')):
        t = rd(p); v = json.loads(t); d = v['stories']
        for c in C['stories']:
            x = by[c['t']]
            if key == 'so': d[c['t']] = x['so']
            elif x.get('ctx'): d[c['t']] = {'ctx': x['ctx'], 'src': x.get('src', [])}
        n = json.dumps(v, ensure_ascii=False, indent=1) + ('\n' if t.endswith('\n') else '')
        if json.loads(t) != json.loads(n): wr(p, n)
    p = 'tools/stories/off_shelf.json'; t = rd(p); v = json.loads(t)
    v['joined'] = joined
    v['kept'] = [k for k in v['kept'] if k not in joined] + [c['t'] for c in C['stories'] if c['t'] not in v['kept']]
    if v != json.loads(t): wr(p, json.dumps(v, ensure_ascii=False, indent=1) + ('\n' if t.endswith('\n') else ''))

    # the Wheel's cards list the whole story once, in place of its parts
    for f in sorted(glob.glob('wheel*.html')):
        t = rd(f)
        if 'STORY-PEOPLE-START' not in t: continue
        P, i, j = at(t, '/*STORY-PEOPLE-START*/', '{')
        P2 = {p: list(dict.fromkeys(joined.get(x, x) for x in l)) for p, l in P.items()}
        if P2 != P: t = t[:i] + json.dumps(P2, ensure_ascii=False) + t[j:]
        T, i, j = at(t, '/*STORY-TEXT-START*/', '{')
        T2 = {k: v for k, v in T.items() if k not in joined}
        for c in C['stories']:
            if any(c['t'] in l for l in P2.values()): T2[c['t']] = {'y': c['y'], 'p': c['pl'], 'd': '\n\n'.join(c['d'])}
        if T2 != T: t = t[:i] + json.dumps(T2, ensure_ascii=False) + t[j:]
        t = t.replace("${esc(x.d)}${x.href", "${esc(x.d).replace(/\\n\\n/g, '<br><br>')}${x.href")
        wr(f, t)

    # links anywhere else to a small book open the whole story
    LINK = re.compile(r'(discoveries\.html\?view=stories(?:&amp;|&)(?:branch=[^&"\'\s]*(?:&amp;|&))?book=)(\d+)(?!\d)')
    for f in sorted(glob.glob('*.html') + glob.glob('*.js') + glob.glob('tools/mysteries/solve-data.json') + glob.glob('tools/across_accounts.json')):
        if f in ('site-search-data.js', 'discoveries-data.js') or 'trial' in f: continue
        t = rd(f)
        t = LINK.sub(lambda m: m[1] + str(at_old.get(int(m[2]), int(m[2]))), t)
        wr(f, t)

# ---- the open book ---------------------------------------------------------------------------------------------------------
t = rd('discoveries.html')
CSS = ('/*WHOLE-STORY-CSS: how the people join the family, under the title (tools/stories/whole_stories_2jan.py) */\n'
       '.openbook .page .tie { margin:8px 0 0; font:600 16px/1.4 Inter,sans-serif; color:#2a1a2c; }\n'
       '.openbook .page p .gap, .openbook .spill p .gap { display:block; height:.7em; }\n'
       '.openbook .nextstory { margin:12px 0 0; font:500 15px/1.4 Inter,sans-serif; color:#4a4250; }\n'
       '.openbook .nextstory a { display:inline-block; padding:10px 0; font-weight:600; color:#2a1a2c; text-decoration:underline; text-underline-offset:3px; }\n'
       '@media (min-width:641px) { .openbook.crowd .whois .rel { display:none; } }\n'
       '/*WHOLE-STORY-CSS-END*/\n')
t = re.sub(r'/\*WHOLE-STORY-CSS:.*?WHOLE-STORY-CSS-END\*/\n', '', t, flags=re.S)
t = put(t, '/*STORY-SOURCE-CSS-END*/\n', '/*STORY-SOURCE-CSS-END*/\n' + CSS, 'story style block')
t = put(t, "esc(x.t) + '</h3>' +\n", "esc(x.t) + '</h3>' + (x.w ? '<div class=\"tie\">' + esc(x.w) + '</div>' : '') +\n", 'open book title')
t = put(t, "'<p>' + spText(x) + '</p>'", "'<p>' + spText(x).replace(/\\n\\n/g, '<span class=\"gap\"></span>') + '</p>'", 'open book text')
NEXT = ("(x.nx != null ? '<div class=\"nextstory\">Next in this story: <a href=\"discoveries.html?view=stories&amp;book=' + x.nx + '\">' + esc(window.DISCOVERY_STORIES[x.nx].t) + '</a></div>' : '') + ")
t = put(t, "spBack(x) + '<div class=\"pfoot k\">'", "spBack(x) + " + NEXT + "'<div class=\"pfoot k\">'", 'open book foot')
t = put(t, "        if (!p2.textContent) p2.remove();\n", "        while (p2.firstChild && p2.firstChild.className === 'gap') p2.firstChild.remove();   // no gap at the top of a page\n        if (!p2.textContent) p2.remove();\n", 'page flow end')
# a full page gives its picture room: the people keep their names and years there, and the story itself says who they are to each other
if joined: t = put(t, "return '<li>' + spLink(id) + (bits ? ' <span>(' + bits + ')</span>' : '') + '</li>';", "return '<li>' + spLink(id) + (bits ? ' <span>(' + (y && t ? y + '<span class=\"rel\">, ' + t + '</span>' : bits) + ')</span>' : '') + '</li>';", 'people in this story')
if joined: t = put(t, "  function bookFlowRun(el, snug) {\n    el.classList.toggle('snug', !!snug);\n", "  function bookFlowRun(el, snug, crowd) {\n    el.classList.toggle('snug', !!snug); el.classList.toggle('crowd', !!crowd);\n", 'page flow start')
if joined: t = put(t, "    if (!snug && pic.offsetHeight > avail) return bookFlowRun(el, true);", "    var big = pic.querySelector('.opx.on img');\n    if (!crowd && big && parseFloat(big.style.maxHeight) < 130 && el.querySelector('.whois .rel')) return bookFlowRun(el, snug, true);   // a full page gives its picture room\n    if (!snug && pic.offsetHeight > avail) return bookFlowRun(el, true, crowd);", 'page flow snug')
if joined and 'KITCHEN = { stories: [' in t:
    t = re.sub(r'(KITCHEN = \{ stories: \[)([\d, ]*)\]', lambda m: m[1] + ', '.join(dict.fromkeys(str(at_old.get(int(n), int(n))) for n in m[2].split(', '))) + ']', t)
if joined and 'pic: s[3] }' not in t:   # a source that is one of the book's pictures opens it
    t, k = re.subn(r"(return \{ t: s\[0\], u: s\[1\] \|\| ''[^}\n]*?) \}; \}\);", r"\1, pic: s[3] }; });", t)
    if k != 1: raise SystemExit('whole_stories: expected one source list, found %d' % k)
if joined: t = put(t, "return !h ? 'Read the story' : /view=records/", "return !h || /view=stories/.test(h) ? 'Read the story' : /view=records/", 'story door')
wr('discoveries.html', t)

n = sum(1 for x in S if not x.get('off'))
print('whole_stories: %d books on the shelf, every one says who its people are; %d small books joined into %d%s' % (n, len(joined), len(C['stories']), '; ' + ('out of date: ' if CHECK else 'changed: ') + ', '.join(sorted(set(changed))) if changed else '; ok'))
sys.exit(1 if CHECK and changed else 0)
