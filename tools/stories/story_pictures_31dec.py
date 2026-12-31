#!/usr/bin/env python3
"""A story's picture is its source (Halley, 31 Dec 2026: "shouldn't the image for this be the source?").

When the archive holds an image of what a story came from (a clipping, record, book page or letter), that image is
the story's picture. story_pictures_31dec.json lists, by story title, the image files. An entry that is only a file name
takes its title, caption, source and people from Family records or Newspapers; an entry with its own words is used as written.
A story that already has a picture is never changed. Order and number of stories never change.

  python3 tools/stories/story_pictures_31dec.py          write discoveries-data.js
  python3 tools/stories/story_pictures_31dec.py --check  exit 1 if it is out of date
Then: python3 tools/copy_31dec.py --check, node tools/site_search_26dec.js, python3 -I tools/version_tags.py (last).
"""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda n: os.path.join(R, n)
HEAD = 'window.DISCOVERY_STORIES='

def js(name, var):
    t = open(P(name), encoding='utf8').read()
    i = t.index(var + ' = ') + len(var) + 3 if var + ' = ' in t else t.index(var + '=') + len(var) + 1
    return json.JSONDecoder().raw_decode(t[i:])[0]

def held():
    """file name -> picture entry, from the archive's own lists"""
    out = {}
    base = lambda f: f.split('/')[-1]
    shown = json.load(open(P('tools/copy_31dec.json'), encoding='utf8')).get('papers', {}) if os.path.exists(P('tools/copy_31dec.json')) else {}   # the headline the Gazette shows
    for p in js('papers-data.js', 'window.DISCOVERY_PAPERS'):
        if p.get('img') and p.get('cap'):
            out[base(p['img'])] = {'f': p['img'], 't': shown.get(p['head'], {}).get('w') or p['head'], 'k': 'Newspaper', 'kd': str(p.get('y') or ''), 'c': p['cap'], 'sx': p.get('cite', ''), 'pp': p.get('who', [])}
    for r in js('album-records-data.js', 'window.FF_ALBUM') + js('album-records-data.js', 'window.FF_RECORDS'):
        out[base(r['f'])] = {'f': r['f'], 't': r['t'], 'k': r['k'], 'kd': r.get('yl') or str(r.get('y') or ''), 'c': r['c'], 'sx': r['sx'], 'pp': [q[:2] for q in r.get('pp', [])]}
    return out

def main():
    want, have = json.load(open(P('tools/stories/story_pictures_31dec.json'), encoding='utf8'))['pictures'], held()
    t = open(P('discoveries-data.js'), encoding='utf8').read()
    lines = t.split('\n'); n = next(i for i, l in enumerate(lines) if l.startswith(HEAD))
    stories, end = json.JSONDecoder().raw_decode(lines[n][len(HEAD):]); tail = lines[n][len(HEAD) + end:]
    titles, bad, done = {s['t']: s for s in stories}, [], 0
    for title, items in want.items():
        s = titles.get(title)
        if not s: bad.append('no such story: ' + title); continue
        f = []
        for it in items:
            e = dict(have.get(it if isinstance(it, str) else it['f'], {}))
            if isinstance(it, dict): e.update(it) if not e else e.update({k: v for k, v in it.items() if k != 'f'})
            if not e.get('t'): bad.append('not in the archive: %s (%s)' % (it, title)); continue
            e = {k: v for k, v in e.items() if v}
            name = e['f'].split('/')[-1]; key = re.match(r'img-(\w{10})\.jpg$', name)
            media = open(P('family-media-list.js'), encoding='utf8').read()
            if not os.path.exists(P(e['f'])) and not (key and key.group(1) in media): bad.append('file missing: ' + e['f'])
            f.append(e)
        if s.get('f') and not any(x['f'] == y['f'] for x in s['f'] for y in f): continue   # it has its own picture
        s['f'] = f; done += 1
    if bad: print('\n'.join(bad)); return 1
    lines[n] = HEAD + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + tail
    new = '\n'.join(lines)
    if '--check' in sys.argv:
        print('story pictures: ' + ('up to date' if new == t else 'OUT OF DATE')); return new != t
    if new != t: open(P('discoveries-data.js'), 'w', encoding='utf8').write(new)
    print('%d stories show their source; %d still have no picture' % (done, sum(not s.get('f') for s in stories))); return 0
sys.exit(main())
