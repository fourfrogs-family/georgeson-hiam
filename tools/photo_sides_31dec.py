#!/usr/bin/env python3
"""A photograph and its back are one post, with Flip (Halley, 31 Dec 2026).

    python3 -I tools/photo_sides_31dec.py            from the archive's root; safe to run again
    python3 -I tools/photo_sides_31dec.py --check    exit 1 if anything is out of date

tools/photo-sides.json says which pictures. For each post it:
  1. makes the front, the back and the profile picture (once; the originals are never changed, and nothing is retouched:
     each print is only cut out of the photograph of both and straightened);
  2. puts the new post where the picture of both fronts was, linked to that one person, and takes out the picture of
     both backs (Wheel, StoryMap, Places, Collection data, cards, picture frames, What's new snapshot, profile picks);
  3. writes photo-sides-data.js, which ff-viewer2.js reads for the Flip button, and loads it on the viewer pages;
  4. keeps old ?photo= links working: the picture of both fronts opens the first post, the picture of both backs opens
     it turned to its back, and Next goes to the other person.
Halley's rule of 25 Dec (a crop shows only as a profile picture) still holds for the profile pictures. The fronts here are
not crops of one photograph: each is a whole print that was photographed next to another, and she asked for one post each.
Run after the builders and tools/profile_photos.py, then site_search_26dec.js, hide_and_seek.js, version_tags.py.
"""
import glob, json, os, re, sys

CHECK = '--check' in sys.argv
CFG = json.load(open('tools/photo-sides.json', encoding='utf-8'))
POSTS, WAS = CFG['posts'], CFG['was']
FRONTS = [f for f, k in WAS.items() if k == 'front']
BACKS = [f for f, k in WAS.items() if k == 'back']
BY = {p['pid']: p for p in POSTS}
DEC = json.JSONDecoder()
changed = []


def rd(p): return open(p, encoding='utf-8').read()


def wr(p, new):
    if (rd(p) if os.path.exists(p) else None) != new:
        changed.append(p)
        if not CHECK: open(p, 'w', encoding='utf-8').write(new)


# ---------- pictures ----------
def straighten(src, c, size):
    import numpy as np
    from PIL import Image
    W, H = size; A, b = [], []
    for (X, Y), (x, y) in zip([(0, 0), (W, 0), (W, H), (0, H)], c):
        A += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; b += [x, y]
    return Image.open(src).convert('RGB').transform((W, H), Image.PERSPECTIVE, tuple(np.linalg.solve(A, b)), Image.BICUBIC)


def pictures():
    for p in POSTS:
        need = [f for f in (p['file'], p['back'], p['crop'], 'thumbs/' + p['file']) if not os.path.exists(f)]
        if not need: continue
        changed.extend(need)
        if CHECK: continue
        a = straighten(FRONTS[0], p['corners'], CFG['size']); a.save(p['file'], quality=93)
        straighten(BACKS[0], p['back_corners'], CFG['size']).save(p['back'], quality=93)
        W, H = a.size; x0, y0, x1, y1 = p['box']
        a.crop((round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H))).save(p['crop'], quality=93)
        a.thumbnail((360, 360)); a.save('thumbs/' + p['file'], quality=80)


# ---------- entries ----------
def entry_at(t, i):
    """The innermost {...} around position i, as (start, end, value)."""
    q = i
    while True:
        q = t.rfind('{', 0, q)
        if q < 0: return None
        try: v, e = DEC.raw_decode(t, q)
        except ValueError: continue
        if e > i: return q, e, v


def dump(v, like):
    s = (', ', ': ') if re.match(r'\{"[^"]*": ', like) else (',', ':')
    return json.dumps(v, ensure_ascii=False, separators=s)


def cut(t, s, e):
    j = s
    while t[j - 1] in ' \n': j -= 1
    if t[j - 1] == ',': return t[:j - 1] + t[e:]
    m = re.match(r'\s*,\s*', t[e:])
    return t[:s] + t[e + (m.end() if m else 0):]


def remake(v, p):
    """The same kind of entry, now for one person's post."""
    v = dict(v)
    for k in ('url', 'u', 'f'):
        if k in v: v[k] = p['file']
    for k in ('title', 't', 'hh'):
        if k in v: v[k] = p['title']
    for k in ('caption', 'c', 'cap'):
        if k in v: v[k] = p['caption']
    if 'th' in v: v['th'] = 'thumbs/' + p['file']
    if 'n' in v: v['n'] = [p['name']]
    if 'pp' in v: v['pp'] = [q for q in v['pp'] if p['pid'] in q]
    if 'l' in v: v['l'] = p['find']
    if 'w' in v: v['w'] = p['pid'] if isinstance(v['w'], str) else sorted(set(re.findall(r'\w+', p['title'].lower())) - {'s'})
    if 'hk' in v: v['hk'] = v['hk'].replace(' · year-unknown', '')
    if 'hero' in v: v['hero'] = True
    if v.get('h') is False: v['h'] = True
    return v


def person_of(t, i):
    """On the Wheel the same picture sits under each person: whose list is this one in?"""
    m = None
    for m in re.finditer(r'"pid":\s*"(P\d+)"', t[max(0, i - 60000):i]): pass
    return m and m.group(1)


def entries(t, wheel):
    for f in FRONTS + BACKS:
        pos = 0
        while True:
            i = t.find('"' + f + '"', pos)
            if i < 0: break
            got = entry_at(t, i); pos = i + 1
            if not got: continue
            s, e, v = got
            if not any(v.get(k) == f for k in ('url', 'u', 'f')): continue
            if wheel:
                p = BY.get(person_of(t, s))
                if not p: raise SystemExit('photo_sides: %s is on a card of someone else' % f)
                if f in BACKS: t = cut(t, s, e); pos = 0; continue
            else: p = POSTS[0] if f in FRONTS else POSTS[1]   # two pictures become two posts, so numbered lists keep their places
            t = t[:s] + dump(remake(v, p), t[s:e]) + t[e:]; pos = 0
    return t


def data():
    for page in sorted(glob.glob('*.html')) + ['album-records-data.js']:
        t = old = rd(page)
        if 'const ANCESTORS = ' in t:
            t = entries(t, True)
            m = re.search(r'const FF_PROFILE = ', t)
            if m:
                v, e = DEC.raw_decode(t, m.end())
                for p in POSTS:
                    if p['pid'] in v: v[p['pid']] = {'alt': p['alt_profile'] if 'alt_profile' in p else v[p['pid']]['alt'], 'crop': p['crop'], 'src': p['file']}
                t = t[:m.end()] + json.dumps(v, ensure_ascii=False) + t[e:]
        elif any(f in t for f in WAS):
            if page == 'cards.html':
                for p in POSTS: t = re.sub(r'("pid": "%s"[^{}]*?"photo": ")%s"' % (p['pid'], re.escape(FRONTS[0])), lambda m: m.group(1) + p['file'] + '"', t)
            else: t = entries(t, False)
        if t != old: wr(page, t)
    # the album lists the two together
    t = rd('album-records-data.js')
    rows = [entry_at(t, t.index('"' + p['file'] + '"')) for p in POSTS]
    if rows[1][0] != rows[0][1] + len(',\n  '):
        body = t[rows[1][0]:rows[1][1]]
        t = cut(t, rows[1][0], rows[1][1])
        e = entry_at(t, t.index('"' + POSTS[0]['file'] + '"'))[1]
        wr('album-records-data.js', t[:e] + ',\n  ' + body + t[e:])


def frames():
    f = 'picture-frames-data.js'; t = rd(f)
    m = re.search(r'window\.FF_FRAMES = ', t); v, e = DEC.raw_decode(t, m.end())
    for w in WAS: v.pop(w[:-4], None)
    # where the head is comes from tools/picture_heads_2jan.py; -1 = not looked at yet
    for p in POSTS: v[p['file'][:-4]] = CFG['size'] + [0, (v.get(p['file'][:-4]) or [0, 0, 0, -1])[3], {'m': p['file'], 'o': p['file']}, 0]
    wr(f, t[:m.end()] + json.dumps(v, ensure_ascii=False, separators=(',', ':')) + t[e:])


def tools_data():
    f = 'tools/profile_photos.json'; v = json.loads(rd(f))
    for p in POSTS:
        v['picks'][p['pid']].update(src=p['file'], box=p['box'], crop=p['crop'], note='From the print of this person alone (tools/photo_sides_31dec.py).')
    wr(f, json.dumps(v, ensure_ascii=False, indent=1) + ('\n' if rd(f).endswith('\n') else ''))
    f = 'tools/photo-crops.json'; v = json.loads(rd(f))
    v['crops'] = dict(sorted({**{k: x for k, x in v['crops'].items() if k not in CFG.get('old_crops', [])}, **{p['crop']: 'profile picture crop' for p in POSTS}}.items()))
    wr(f, json.dumps(v, indent=1, ensure_ascii=False) + '\n')
    f = 'tools/whats_new_snapshot.json'; v = json.loads(rd(f)); it = v['items']   # a picture shown again is not news
    gone = [it.pop(w) for w in WAS if w in it]
    for p in POSTS: it.setdefault(p['file'], {'k': 'Portrait', 'n': [p['name']], 'p': [p['pid']], 'shared': False, 't': p['title']})['t'] = p['title']
    v['items'] = dict(sorted(it.items()))
    wr(f, json.dumps(v, ensure_ascii=False, separators=(',', ':')) + ('\n' if rd(f).endswith('\n') else ''))
    f = 'tools/cards/cards_text.py'; t = rd(f)
    for p in POSTS: t = re.sub(r"(pid='%s'[^()]*?photo=')%s'" % (p['pid'], re.escape(FRONTS[0])), lambda m: m.group(1) + p['file'] + "'", t)
    wr(f, t)


SCRIPT = '<script src="photo-sides-data.js"></script>'
ASK = "f = q.get('photo'); if (!f) return;"
ASK2 = ASK + " var was = window.FF_SIDES && FF_SIDES.was[f]; if (was) { f = was[0]; if (was[1]) FF_SIDES.open = f; }   /* PHOTO-SIDES-31DEC: an old link opens the new post */"


def pages():
    posts = {p['file']: {'back': p['back'], 'alt': p['alt'], 'say': p['say'], 'note': CFG['note'], 'whole': CFG['whole']} for p in POSTS}
    was = {f: [POSTS[0]['file'], 1 if k == 'back' else 0] for f, k in WAS.items()}
    wr('photo-sides-data.js', '/* Pictures with a front and a back (tools/photo_sides_31dec.py). Do not edit by hand. */\nwindow.FF_SIDES = '
       + json.dumps({'posts': posts, 'was': was}, ensure_ascii=False, indent=1) + ';\n')
    for page in sorted(glob.glob('*.html')):
        t = rd(page)
        if not re.search(r'id="(?:v-img|lb-img|lightbox-img)"', t) or 'ff-viewer2.js' not in t: continue
        if 'photo-sides-data.js' not in t:
            if 'src="album-records-data.js' in t: t = re.sub(r'(<script src="album-records-data\.js[^>]*></script>)', lambda m: m.group(1) + SCRIPT, t, count=1)
            else: t = t.replace('<!-- FF-VIEWER2-26DEC -->', SCRIPT + '<!-- FF-VIEWER2-26DEC -->', 1)
        if ASK in t and ASK2 not in t: t = t.replace(ASK, ASK2)
        wr(page, t)
    f = 'tools/journey_14dec.py'; t = rd(f)
    if ASK in t and ASK2 not in t: wr(f, t.replace(ASK, ASK2))


pictures(); data(); frames(); tools_data(); pages()
if CHECK:
    print('photo_sides: ' + ('out of date: ' + ', '.join(sorted(set(changed))) if changed else 'up to date')); sys.exit(1 if changed else 0)
print('photo_sides: %d files written' % len(set(changed)), *sorted(set(changed)))
