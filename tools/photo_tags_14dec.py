#!/usr/bin/env python3
"""Tag people in photos (Halley, 14 Dec 2026). Same file in georgeson-hiam, harris-ledford-archive, mustermann-vandersample.

Run from an archive's root, after album_records_13dec.py and journey_14dec.py:
    python3 -I tools/photo_tags_14dec.py [--check]

What it does (idempotent; a second run changes nothing):
  1. Copies tools/photo_tags/photo-tags.js to photo-tags.js and loads it on discoveries.html (Finds), where every
     picture opens, including the Home album, Bookshelf and Family photo album. "Tag" sits on the photo, top right; tags appear as name labels (Halley's 14 Dec recording).
  2. Writes photo-tags-data.js: the people a visitor may pick (DISCOVERY_PEOPLE only: nobody private or possibly
     living), numbered faces (tools/mysteries/photo-faces.json), photo questions (JY_Q), and the keeper-approved tags.
  3. Applies keeper-approved tags (tools/photo-tags.json "approved") to wheel.html: the photo joins that person's
     pictures, marked "tag": true. Nothing else about the person changes. A tag never adds an event, a date, a place
     or a life-map stop: the tool refuses to write if anything but "images"/"src" would change.

Keeper flow: tags arrive in the review list as feedback rows with an FF reference and a "TAGS [...]" line.
When the keeper approves one, add it to tools/photo-tags.json:
    {"file": "img-89k98dgixm.jpg", "pid": "P141", "x": 39.8, "y": 34.5, "ref": "FF-XXXX-XXXX", "approved": "2026-12-14"}
then run this tool and the rebuild chain it prints. Typed names (no pid), people who may be living, private people
and photos the site does not show are refused and listed: they stay with the keeper (a living person gets a hidden
profile later, per Halley's 12 Dec rule; an unnamed person stays a Family Mystery).
Rerun after any Wheel rebuild: tools/photo-tags.json is where approved tags live.
"""
import hashlib, json, os, re, shutil, sys

# Version tags: pages carry each local file's fingerprint (tools/version_tags.py), so this tool and that one agree.
import importlib.util as _ilu, os as _os
_vts = _ilu.spec_from_file_location('ff_version_tags', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'version_tags.py'))
_vtm = _ilu.module_from_spec(_vts); _vts.loader.exec_module(_vtm); stamp = _vtm.stamp

ROOT = os.getcwd()
CHECK = '--check' in sys.argv
changed, refused = [], []


def p(*a):
    return os.path.join(ROOT, *a)


def rd(path):
    return open(p(path), encoding='utf-8').read()


def wr(path, text):
    if path.endswith('.html'): text = stamp(text, ROOT)
    old = open(p(path), encoding='utf-8').read() if os.path.exists(p(path)) else None
    if old == text:
        return
    changed.append(path)
    if not CHECK:
        open(p(path), 'w', encoding='utf-8').write(text)


def js_value(src, name, prefix='window.'):
    m = re.search(re.escape(prefix + name) + r'\s*=\s*', src)
    if not m:
        raise SystemExit('photo_tags: %s not found' % name)
    return json.JSONDecoder().raw_decode(src, m.end())


# ---------------- inputs ----------------
DD = rd('discoveries-data.js')
PEOPLE = js_value(DD, 'DISCOVERY_PEOPLE')[0]
PUBLIC = {q['id']: q for q in PEOPLE}
# 25 Dec 2026 (Halley: "why isn't this suggesting different clintons?"). TAG-NAMES-25DEC: the names a visitor may
# pick are everyone the archive already shows who has died: the Discoveries people, every dated Wheel card
# (explore-people-data.js FF_PEOPLE) and, where the archive has it, the whole family tree (whole-family-data.js:
# only people with a death date, never one the tree marks living). Never a card the archive keeps off the Wheel
# (calendar.html NO_WHEEL_PROFILE). Whole-tree people carry no branch, so a ?share= link leaves them out, and a tag
# for one of them stays with the keeper until the person has a Wheel card.
def _dy(y):
    m = re.search(r'[\u2013-]\s*(?:c\.\s*)?(\d{4})', str(y or '')) or re.search(r'^d\.\s*(?:c\.\s*)?(\d{4})', str(y or ''))
    return int(m.group(1)) if m else None
def _by(y):
    m = re.match(r'\s*(?:b\.\s*)?(?:c\.\s*)?(\d{4})', str(y or ''))
    return int(m.group(1)) if m else None
NO_CARD = set()
if os.path.exists(p('calendar.html')):
    for _m in re.finditer(r'NO_WHEEL_PROFILE = new Set\((\[[^\]]*\])\)', rd('calendar.html')):
        NO_CARD |= set(json.loads(_m.group(1)))
PEOPLE = [q for q in PEOPLE if q['id'] not in NO_CARD]
PUBLIC = {q['id']: q for q in PEOPLE}
MORE = []   # [id, name, years, branch, born, died]
_seen = set(PUBLIC)
if os.path.exists(p('explore-people-data.js')):
    _fp = js_value(rd('explore-people-data.js'), 'FF_PEOPLE')[0]
    for _q in (_fp if isinstance(_fp, list) else list(_fp.values())):
        if not isinstance(_q, dict) or not _q.get('id') or _q['id'] in _seen or _q['id'] in NO_CARD or not _dy(_q.get('y')):
            continue
        _seen.add(_q['id'])
        _yy = re.sub(r'\s*[\u2013-]\s*', '\u2013', str(_q['y']).strip())
        MORE.append([_q['id'], _q.get('n', ''), _yy, _q.get('b') or '', _by(_q['y']), _dy(_q['y'])])
        PUBLIC[_q['id']] = _q
if os.path.exists(p('whole-family-data.js')):
    for _q in js_value(rd('whole-family-data.js'), 'FF_WHOLE_FAMILY')[0].get('people', []):
        if _q.get('a') or _q.get('lv') or not _q.get('d') or not _q.get('n') or _q['id'] in _seen:
            continue
        _seen.add(_q['id'])
        _yy = str(_q.get('y') or '')
        MORE.append([_q['id'], _q['n'], _yy, '', _by(_yy), _dy(_yy) or _by((_q.get('d') or [''])[0][-4:])])
AR = rd('album-records-data.js')
ALBUM = js_value(AR, 'FF_ALBUM')[0]
ALBUM_F = {re.sub(r'^\./', '', a['f']): a for a in ALBUM}
DISC = rd('discoveries.html')
mq = re.search(r'var JY_Q = (\{.*?\});', DISC)
JY_Q = json.loads(mq.group(1)) if mq else {}
EP = re.search(r"var ENDPOINT = '([^']+)'", rd('mysteries-page.js')).group(1)
mb = re.search(r'const BR = (\{[^\n]*?\});', rd('calendar.html'))
BRCOL = {k: v[1] for k, v in json.loads(re.sub(r"(\w+):\[", r'"\1":[', mb.group(1)).replace("'", '"')).items()} if mb else {}
DEMO = bool(json.load(open(p('tools/mysteries/solve-data.json'), encoding='utf-8')).get('demo'))
faces_src = json.load(open(p('tools/mysteries/photo-faces.json'), encoding='utf-8'))
FACES = {k: [{'x': f['x'], 'y': f['y'], 'w': f.get('w', '')} for f in v] for k, v in faces_src.items() if not k.startswith('_') and k in ALBUM_F}
TAGS_PATH = 'tools/photo-tags.json'
if not os.path.exists(p(TAGS_PATH)):
    wr(TAGS_PATH, json.dumps({
        "_about": "Keeper-approved photo tags (tools/photo_tags_14dec.py). One entry per person per photo, added only after a keeper approves it. "
                  "A tag adds the photo to that person's pictures and nothing else: never an event. Positions are % of the picture; face = the numbered face.",
        "approved": []}, indent=1, ensure_ascii=False) + '\n')
TAGS = json.load(open(p(TAGS_PATH), encoding='utf-8')) if os.path.exists(p(TAGS_PATH)) else {'approved': []}


def yrs(q):
    by, dy = (q.get('b') or {}).get('y'), (q.get('d') or {}).get('y')
    return ('%s–%s' % (by or '', dy or '')) if (by or dy) else ''


# ---------------- keeper-approved tags: checks ----------------
ok = {}
good = []
for t in TAGS.get('approved', []):
    f, pid = re.sub(r'^\./', '', str(t.get('file', ''))), t.get('pid', '')
    if f not in ALBUM_F:   # a bare file name finds a picture kept in a folder (images/img-1.jpg) when only one has that name
        by = [k for k in ALBUM_F if k.split('/')[-1] == f.split('/')[-1]]
        if len(by) == 1:
            f = by[0]
    why = None
    if not pid:
        why = 'no family-tree person (typed name): keeper adds the person first'
    elif pid not in PUBLIC and not str(pid).startswith('P'):
        why = 'person is only in the whole family tree: keeper gives them a Wheel card first'
    elif pid not in PUBLIC:
        why = 'person is private or may be living: not shown (hidden profile later)'
    elif f not in ALBUM_F:
        why = 'photo is not in the photo album the site shows'
    if why:
        refused.append('%s %s: %s' % (f, pid or t.get('name', '?'), why))
        continue
    x, y = t.get('x'), t.get('y')
    if t.get('face') and f in FACES and 0 < int(t['face']) <= len(FACES[f]):
        x, y = FACES[f][int(t['face']) - 1]['x'], FACES[f][int(t['face']) - 1]['y']
    ok.setdefault(f, [])
    if not any(a[0] == pid for a in ok[f]):
        ok[f].append([pid, x, y])
        good.append((f, pid))

# ---------------- 1. photo-tags.js + data ----------------
# Other names a person went by (19 Dec, "Known nicknames should surface the right people"): the Wheel's otherNames
# (married names, spellings in records), without notes in brackets and without names the tree marks as wrong.
_W0 = rd('wheel.html'); _m0 = re.search(r'const ANCESTORS = ', _W0)
_A0 = json.JSONDecoder().raw_decode(_W0, _m0.end())[0] if _m0 else {}
AKA = {}
for _a in (_A0.values() if isinstance(_A0, dict) else []):
    if isinstance(_a, dict) and _a.get('pid') and _a.get('otherNames') and not _a.get('private'):
        names = []
        for o in re.split(r'[;\n]', str(_a['otherNames'])):
            if re.search(r'\bwrong\b', o, re.I):
                continue
            o = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', o)
            o = re.sub(r'\s+', ' ', o).strip(' ,.')
            if o and o not in names:
                names.append(o)
        if names:
            AKA[_a['pid']] = names
# Photos with people nobody has named yet: each has a "Who else is in this photo?" question. Pages without the album
# (Family Mysteries, the Wheel, StoryMap) offer Tag only on these.
_SD = json.load(open(p('tools/mysteries/solve-data.json'), encoding='utf-8'))
UNK = []
for _q in _SD.get('questions', []):
    _f = re.sub(r'^\./', '', str((_q.get('photo') or {}).get('src') or '')) if _q.get('auto') == 'photo' else ''
    if _f in ALBUM_F and not any(u['f'] == _f for u in UNK):
        _al = ALBUM_F[_f]
        UNK.append({'f': _f, 't': _al.get('t', ''), 'y': _al.get('y'), 'bs': _al.get('bs') or [], 'pp': _al.get('pp') or []})
JS = open(p('tools/photo_tags/photo-tags.js'), encoding='utf-8').read()
wr('photo-tags.js', JS)
data = {'ep': EP, 'demo': DEMO,
        'P': [[q['id'], q['n'], yrs(q), q.get('br', ''), (q.get('b') or {}).get('y'), (q.get('d') or {}).get('y'), AKA.get(q['id'], [])] for q in PEOPLE] + [m + [AKA.get(m[0], [])] for m in MORE],   # birth/death years: who could be in a photo of that year; other names
        'col': BRCOL, 'faces': FACES, 'q': {k: v for k, v in JY_Q.items() if k in ALBUM_F}, 'ok': ok, 'unk': UNK}
DATA = ('/* Tag people in photos (tools/photo_tags_14dec.py). Do not edit by hand.\n'
        '   P = people a visitor may pick [id, name, years, branch, born, died, other names] (public, not possibly living); ok = keeper-approved tags [pid, x%, y%];\n'
        '   unk = photos with people nobody has named yet (tagging on pages without the album). */\n'
        'window.FF_TAGS = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\n')
wr('photo-tags-data.js', DATA)
h = hashlib.md5((JS + DATA).encode()).hexdigest()[:8]
block = ('<!-- PHOTO-TAGS-14DEC --><script src="photo-tags-data.js?v=%s"></script><script src="photo-tags.js?v=%s"></script><!-- /PHOTO-TAGS-14DEC -->\n' % (h, h))
d2 = re.sub(r'<!-- PHOTO-TAGS-14DEC -->.*?<!-- /PHOTO-TAGS-14DEC -->\n', '', DISC, flags=re.S)
if d2.count('</body>') != 1:
    raise SystemExit('photo_tags: expected one </body> in discoveries.html')
d2 = d2.replace('</body>', block + '</body>')
wr('discoveries.html', d2)


def with_block(html, name):   # the same block before </body>; never inside another tool's marker block
    h2 = re.sub(r'<!-- PHOTO-TAGS-14DEC -->.*?<!-- /PHOTO-TAGS-14DEC -->\n', '', html, flags=re.S)
    if h2.count('</body>') != 1:
        raise SystemExit('photo_tags: expected one </body> in %s' % name)
    return h2.replace('</body>', block + '</body>')


# 19 Dec: the picture viewers on Family Mysteries and StoryMap too (the Wheel is done after its pictures below)
for _pg in ('mysteries.html', 'storymap.html'):
    if os.path.exists(p(_pg)):
        wr(_pg, with_block(rd(_pg), _pg))

# ---------------- 3. approved tags onto the Wheel (a picture only) ----------------
W = rd('wheel.html')
m = re.search(r'const ANCESTORS = ', W)
ANC, end = json.JSONDecoder().raw_decode(W, m.end())
orig = W[m.end():end]
fmt = None
for ea in (False, True):
    for sep in ((', ', ': '), (',', ':')):
        if json.dumps(ANC, ensure_ascii=ea, separators=sep) == orig:
            fmt = (ea, sep)
if not fmt:
    raise SystemExit('photo_tags: ANCESTORS in wheel.html is not plain JSON; nothing written')
ms = re.search(r'const SRC = ', W)
SRC = json.JSONDecoder().raw_decode(W, ms.end())[0] if ms else {}
before = json.dumps(ANC, sort_keys=True)
by_pid = {a.get('pid'): a for a in ANC.values() if isinstance(a, dict) and a.get('pid')}


def fname(im):
    return str(im.get('url') or im.get('f') or '').split('/')[-1]


notes = []
for f, pid in good:
    a = by_pid.get(pid)
    if not a or a.get('private'):
        refused.append('%s %s: not a public person on the Wheel' % (f, pid))
        continue
    base = f.split('/')[-1]
    if any(fname(im) == base for im in a.get('images') or []) or any(fname(SRC.get(k) or {}) == base for k in a.get('src') or []):
        continue   # already one of their pictures
    srcim = next((im for q in ANC.values() if isinstance(q, dict) for im in (q.get('images') or []) if fname(im) == base), None)
    if not srcim:   # a picture kept in the Wheel's shared sources: copy what a card needs from there
        sv = next((v for v in SRC.values() if fname(v) == base), None)
        if sv:
            srcim = dict(sv, url=sv.get('url') or sv.get('f'), citation=sv.get('citation') or sv.get('sx') or '')
    if not srcim:
        refused.append('%s %s: no Wheel picture entry for this file' % (f, pid))
        continue
    # always a picture entry of their own (album_records reads people from these), marked as a tag
    # no hh/hk: the source picture's kicker ("Birth record · 1946 · ...") would read as an event on this person's card (06 F-tg-a)
    new = {k: srcim[k] for k in ('url', 'title', 'year', 'caption', 'citation', 'type') if k in srcim}
    new['hero'] = False
    new['tag'] = True
    a.setdefault('images', []).append(new)
    notes.append('%s: %s (%s) tagged in %s. Master Sheet Images row: add %s to that file\'s people as tagged; give them no Event ID.' % (pid, a.get('name'), a.get('lifespan', ''), base, pid))

# the promise: only pictures change
def strip(d):
    return {k: {kk: vv for kk, vv in v.items() if kk not in ('images', 'src')} if isinstance(v, dict) else v for k, v in d.items()}
if json.dumps(strip(json.loads(before)), sort_keys=True) != json.dumps(strip(ANC), sort_keys=True):
    raise SystemExit('photo_tags: something other than pictures would change on the Wheel; nothing written')
for a in ANC.values():
    for im in (a.get('images') or []) if isinstance(a, dict) else []:
        if im.get('tag') and any(k in im for k in ('event', 'eventId', 'event_id', 'eid', 'life')):
            raise SystemExit('photo_tags: a tagged picture carries an event field; nothing written')
if json.dumps(ANC, sort_keys=True) != before:
    W = W[:m.end()] + json.dumps(ANC, ensure_ascii=fmt[0], separators=fmt[1]) + W[end:]
wr('wheel.html', with_block(W, 'wheel.html'))   # the Wheel's picture viewer gets Tag on unnamed-people photos (19 Dec)

print('photo_tags: %d people to pick from, %d photos with numbered faces, %d approved tags shown' % (len(data['P']), len(FACES), sum(len(v) for v in ok.values())))
for n in notes:
    print('  added:', n)
for r in refused:
    print('  kept with the keeper:', r)
if 'wheel.html' in changed:
    print('Wheel changed. Rebuild: album_records_13dec.py, finds_room_14dec.py, picture_frames_14dec.py, journey_14dec.py, this tool again; '
          'mom_side_tree.py / share pages if this archive has them.')
if CHECK:
    print('would change:' if changed else 'up to date', ' '.join(changed))
    sys.exit(1 if changed else 0)
print('changed:', ' '.join(changed) or 'nothing')
