#!/usr/bin/env python3
"""Operation Bring Our Ancestors to Life, Part B (14 Dec 2026): new Bookshelf stories from evidence already filed.

Each story in tools/stories/bring_to_life_14dec.json becomes:
  - a FAMILY_LORE card in storymap.html (so it is on the Timeline and the StoryMap), appended, never inserted;
  - a story on the Family Wheel cards listed in "wheel" (wheel.html STORY-PEOPLE / STORY-TEXT blocks);
  - a Bookshelf story with its topic and its fun fact (tools/build_discoveries.py tables);
  - a Source line (tools/stories/story_sources.json), when the JSON gives one.
The same file is used in georgeson-hiam and harris-ledford-archive; each archive has its own JSON.
  - the same story put straight into discoveries-data.js and discoveries-home.js (see discoveries() below).
A picture is not a story, and neither are two facts side by side (Halley, 30 Dec 2026): read the rule at the top of
tools/stories/off_shelf.py first. A title that is not under "kept" in off_shelf.json is refused here.
Story text ships only after a Research Desk verdict. Safe to run again: matched on title, and a changed text in the
JSON replaces the old one everywhere. Then run
    python3 tools/stories/story_sources.py && python3 tools/stories/story_people.py
"""
import json, os, re, runpy, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONF = os.path.join(ROOT, 'tools', 'stories', 'bring_to_life_14dec.json')
KEY = 'const FAMILY_LORE = '
SITE_KEYS = ('year', 'title', 'place', 'b', 'lk', 'f', 'desc', 'll', 'pid', 'who')


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def wr(p, s):
    open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)


def judged(stories):
    shelf = json.loads(rd('tools/stories/off_shelf.json')); kept = shelf['kept'] + list(shelf.get('joined', {}))   # then run whole_stories_2jan.py again
    no = [c['title'] for c in stories if c['title'] not in kept]
    if no:
        raise SystemExit('Is it a story? Read the rule in tools/stories/off_shelf.py, then list it under "kept": ' + '; '.join(no))


def lore(stories):
    t = rd('storymap.html')
    i = t.index(KEY) + len(KEY)
    L, n = json.JSONDecoder().raw_decode(t[i:])
    have = {x['title']: x for x in L}
    for c in stories:
        x = {k: c[k] for k in SITE_KEYS if c.get(k)}
        if c['title'] in have:
            have[c['title']].update(x)
        else:
            L.append(x)
    wr('storymap.html', t[:i] + json.dumps(L, ensure_ascii=False) + t[i + n:])
    print('storymap.html: %d stories' % len(L))


def wheel(stories):
    w = rd('wheel.html')
    def blk(tag):
        s0, e0 = '/*%s-START*/' % tag, '/*%s-END*/' % tag
        return w.index(s0) + len(s0), w.index(e0)
    a, b = blk('STORY-PEOPLE'); sp = json.loads(w[a:b])
    for c in stories:
        for p in c['wheel']:
            sp.setdefault(p, [])
            if c['title'] not in sp[p]:
                sp[p].append(c['title'])
    w = w[:a] + json.dumps(sp, ensure_ascii=False) + w[b:]
    a, b = blk('STORY-TEXT'); st = json.loads(w[a:b])
    for c in stories:
        st[c['title']] = {'y': c['year'], 'p': c['place'], 'd': c['desc']}
    w = w[:a] + json.dumps(st, ensure_ascii=False) + w[b:]
    wr('wheel.html', w)
    print('wheel.html: stories for %d people' % len(sp))


def builder(stories):
    path = 'tools/build_discoveries.py'
    s = rd(path)
    for c in stories:
        t = json.dumps(c['title'], ensure_ascii=False)
        start = s.index('STORY_TOPICS = {')
        end = s.index('\n}', start)
        if t not in s[start:end] and repr(c['title']) not in s[start:end]:
            i = s.index("    %r: [" % c['topic'], start) + len("    %r: [" % c['topic'])
            if s[i] == '\n':   # one title a line: add it last
                j = s.index('\n    ],', i)
                s = s[:j] + '\n        %s,' % t + s[j:]
            else:               # all on one line: add it first
                s = s[:i] + t + ', ' + s[i:]
        i = s.index('STORY_FACTS = {'); j = s.index('\n}', i)
        line = '\n    %r: %r,' % (c['title'], tuple(c['fact']))
        k = s.find('\n    %r:' % c['title'], i, j)
        if k < 0:
            s = s[:j] + line + s[j:]
        else:
            e = s.index('\n', k + 1)
            s = s[:k] + line + s[e:]
    wr(path, s)
    print('%s: updated' % path)


def sources(stories):
    p = 'tools/stories/story_sources.json'
    d = json.loads(rd(p))
    for c in stories:
        if c.get('source'):   # no "source": the story keeps the line it has
            d['stories'][c['title']] = c['source']
    wr(p, json.dumps(d, ensure_ascii=False, indent=1))
    print('%s: %d stories with their own lines' % (p, len(d['stories'])))


def discoveries(stories):
    """Put the stories into discoveries-data.js in place, the way tools/build_discoveries.py writes them.

    On 14 Dec 2026 build_discoveries.py stops on main (map passes changed StoryMap routes and crossings that its
    subway and port tables still name), so a rebuild can't be used without rewriting other datasets. A new story is
    appended at the end of DISCOVERY_STORIES, so every existing ?book= number (Home links, fun facts) stays the same;
    the shelf sorts by itself. An existing story is replaced where it is.
    """
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        g = runpy.run_path(os.path.join(ROOT, 'tools', 'build_discoveries.py'), run_name='bring_to_life')
        built, _ = g['load_stories']('storymap.html')
    finally:
        os.chdir(cwd)
    from full_month_names import fix as _fm
    want = {c['title'] for c in stories}
    built = {z['t']: json.loads(_fm(json.dumps(z, ensure_ascii=False))[0]) for z in built if z['t'] in want}
    src = rd('discoveries-data.js')
    def get(name):
        m = re.search(r'^window\.%s=' % name, src, re.M)
        v, n = json.JSONDecoder().raw_decode(src[m.end():])
        return v, m.end(), m.end() + n
    S, a, b = get('DISCOVERY_STORIES')
    idx = {z['t']: k for k, z in enumerate(S)}
    for c in stories:
        z = built[c['title']]
        if c['title'] in idx:
            old = S[idx[c['title']]]
            for k in ('ctx', 'src', 'so', 'ppl'):   # added later by story_people.py / story_sources.py
                if k in old:
                    z[k] = old[k]
            S[idx[c['title']]] = z
        else:
            idx[c['title']] = len(S)
            S.append(z)
    src = src[:a] + json.dumps(S, ensure_ascii=False, separators=(',', ':')) + src[b:]
    P, a, b = get('DISCOVERY_PEOPLE')
    byid = {p['id']: p for p in P}
    for c in stories:
        k = idx[c['title']]
        for pid in c['who']:
            p = byid.get(pid)
            if not p or not p.get('b') or (p.get('d') and c['year'] > p['d']['y']):
                continue
            age = c['year'] - p['b']['y']
            lst = p.setdefault('ev', [])
            lst[:] = [e for e in lst if not (e[1] == 'story' and e[3] == c['title'])]
            if age < 0 or age > 110 or any(e[1] == 'story' and abs(e[2] - c['year']) <= 1 for e in lst):
                continue
            lst.append([age, 'story', c['year'], c['title'], k, 1 if p['b'].get('q') else 0])
            lst.sort()
    src = src[:a] + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + src[b:]
    wr('discoveries-data.js', src)
    if os.path.exists(os.path.join(ROOT, 'discoveries-home.js')):
        h = rd('discoveries-home.js')
        m = re.search(r'^window\.FAMILY_FUN_FACTS=', h, re.M)
        H, n = json.JSONDecoder().raw_decode(h[m.end():])
        for c in stories:
            z = S[idx[c['title']]]
            href = 'discoveries.html?view=stories&book=%d' % idx[c['title']]
            H = [x for x in H if x['href'] != href]
            if 'fact' in z:
                H.append({'n': z['fact']['n'], 't': z['fact']['t'], 'pre': z['fact'].get('pre', ''),
                          'year': z['fact'].get('year', 0), 'b': z['b'], 'href': href})
        H.sort(key=lambda x: int(x['href'].rsplit('=', 1)[1]))
        wr('discoveries-home.js', h[:m.end()] + json.dumps(H, ensure_ascii=False, separators=(',', ':')) + h[m.end() + n:])
    print('discoveries-data.js: %d stories' % len(S))


def main():
    stories = json.load(open(CONF, encoding='utf-8'))['stories']
    judged(stories)
    lore(stories)
    wheel(stories)
    builder(stories)
    sources(stories)
    discoveries(stories)


if __name__ == '__main__':
    main()
