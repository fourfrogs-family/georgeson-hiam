#!/usr/bin/env python3
"""Family photo album + Family records, two Finds tabs (Halley, 13 Dec 2026).

The same file lives in mustermann-vandersample, georgeson-hiam and harris-ledford-archive.
Run it from an archive's root, after tools/finds_nav_13dec.py:
    python3 -I tools/album_records_13dec.py [--check]

What it does (idempotent; a second run changes nothing):
  1. discoveries.html gets two tabs after Newspapers: "Photo album" (?view=album) and "Records" (?view=records),
     two landing cards, and the two views. Both open the page's existing picture viewer (zoom, source, people).
  2. album-records-data.js is built from the archive's own items: the Wheel's sources (SRC) and card pictures
     (ANCESTORS[].images). Each picture file appears once, however many people it is linked to.
     - Photo album: family photographs and portraits.
     - Records: census sheets first, then births/marriages/deaths, moving and citizenship, military, school, other papers.
       Newspapers and obituaries stay in the Newspapers tab; gravestones and place pictures are not records here.
  3. Small preview copies go in <img_dir>/thumbs/ (360 px, made once). Originals are never changed.

Privacy (fails closed):
  - An item is left out if ANY person linked to it is private on the Wheel or may be living (not in
    discoveries-data.js DISCOVERY_PEOPLE, which already leaves those out), or if it links nobody we may show.
  - An item is left out if its title, caption or source names someone who may be living.
  - Files the site hides (_config.yml exclude) are left out.
  - Only people we may show are named or linked; nobody else is named or counted.
  - Sharer credits and website usernames in source lines become "a family member" / "an Ancestry member".
  - On a branch-share link (?share=...) the views show only those branches and name only their people.

Records Person field (Halley, 15 Dec 2026): a typed search (ARIA combobox + listbox), not a dropdown. Everyone we may
show (DISCOVERY_PEOPLE, branch-filtered) can be found; people with no record here show greyed with "+", and choosing
one offers "Add a record" (share.html?person=ID&kind=photo, the live Share with the family form).
"""
import hashlib, json, os, re, sys

ROOT = os.getcwd()
CHECK = '--check' in sys.argv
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
        raise SystemExit('album_records: expected one %s, found %d' % (what, n))
    return t.replace(old, new)


# ---------------- data ----------------
W = rd('wheel.html')


def const(name):
    i = W.index('const %s = ' % name) + len('const %s = ' % name)
    return json.JSONDecoder().raw_decode(W, i)[0]


ANC, SRCS = const('ANCESTORS'), const('SRC')
try:
    FAM = const('FAMILY')
except (ValueError, json.JSONDecodeError):
    FAM = {}
site = json.load(open(os.path.join(ROOT, 'site.json'))) if os.path.exists(os.path.join(ROOT, 'site.json')) else {}
IMG_DIR = site.get('img_dir', '') or ''
if not IMG_DIR:
    mm = re.search(r"IMG_DIR = '([^']*)'", W)
    IMG_DIR = mm.group(1) if mm else ''
DISK = IMG_DIR.lstrip('./')
dp = rd('discoveries-data.js')
PEOPLE = json.loads(re.search(r'DISCOVERY_PEOPLE=(\[.*?\]);?\n', dp, re.S).group(1))
OK = {p['id']: p for p in PEOPLE}

# files the site hides
HIDDEN = set()
if os.path.exists(os.path.join(ROOT, '_config.yml')):
    for line in rd('_config.yml').splitlines():
        m = re.match(r'\s*-\s*([^#\s][^#]*?)\s*$', line)
        if m:
            HIDDEN.add(m.group(1).strip().strip('"\''))

# pictures held back until they are cleared (per archive, tools/album_records_hold.json: {"hold": {"img-...jpg": "why"}})
HP = os.path.join(ROOT, 'tools', 'album_records_hold.json')
HOLD = json.load(open(HP, encoding='utf-8')).get('hold', {}) if os.path.exists(HP) else {}
HIDDEN |= set(HOLD)

# Galleries show whole photographs only (Halley 14 Dec 2026, 12:56 am PT; Design Bible 04 §7a F10). A crop of a photo, such
# as a profile picture cut from a family snapshot, is for the Wheel card only. It never stands in for an original that is
# hidden (for example because living people are in it): then neither shows. Crops are found two ways: every crop file
# tools/profile_photos.py makes, and any picture whose title, caption or source says it was cropped from another.
CROP_RE = re.compile(r'\bcropped\b|\bcrop (?:of|from)\b|\bdetail (?:of|from)\b|\bcut (?:out )?from\b|\benlarged from\b', re.I)
CROPS = {}
_pp = os.path.join(ROOT, 'tools', 'profile_photos.json')
if os.path.exists(_pp):
    for _v in (json.load(open(_pp, encoding='utf-8')).get('picks') or {}).values():
        if isinstance(_v, dict) and _v.get('crop'):
            CROPS[_v['crop']] = 'profile picture crop'

# names of people who may be living (the 110-year rule of tools/build_discoveries.py): on the Wheel but not shown,
# and relatives listed on cards with no death year and a birth year after OPEN_YEAR or none at all
OPEN_YEAR = 1915
LIVING = {}   # name -> birth year, or None when not known
for a in ANC.values():
    if a.get('pid') not in OK and a.get('name') and a.get('name') != 'Private':
        LIVING[a['name']] = None
for f in FAM.values():
    for group in (f.values() if isinstance(f, dict) else []):
        for x in (group if isinstance(group, list) else []):
            if not isinstance(x, dict) or not x.get('n'):
                continue
            y = str(x.get('y') or '')
            if re.search(r'\d{4}\s*[\u2013-]\s*\d{4}|d\.\s*\d{4}', y):
                continue   # has a death year
            b = re.search(r'\b(1[5-9]\d\d|20\d\d)\b', y)
            b = int(b.group(1)) if b else None
            if b is not None and b <= OPEN_YEAR:
                continue
            LIVING[x['n']] = b
SHOWN_NAMES = {p['n'] for p in PEOPLE} | {a.get('name') for a in ANC.values() if a.get('pid') in OK} | \
    {n.strip() for a in ANC.values() if a.get('pid') in OK for n in str(a.get('otherNames') or '').split(';')}
LIVING = {n: b for n, b in LIVING.items() if len(n.split()) >= 2 and n not in SHOWN_NAMES}   # whole names only


def names_living(text, y):
    """A record dated up to OPEN_YEAR can only name people born by then, so a relative with no known birth year is safe there."""
    return [n for n, b in LIVING.items() if n in text and (b is not None or y is None or y > OPEN_YEAR)]


KINDS = [   # key, label on the page, the Wheel's kind words (first part of "hk")
    ('census', 'Census', {'Census', 'State census'}),
    ('bmd', 'Births, marriages, deaths', {'Baptism', 'Birth certificate', 'Birth record', 'Burial', 'Church record', 'Confirmation',
                                          'Death certificate', 'Death record', 'Marriage', 'Marriage certificate', 'Vital/Church Record'}),
    ('move', 'Moving and citizenship', {'Passenger list', 'Citizenship record', 'Immigration record', 'Naturalization'}),
    ('mil', 'Military', {'Draft card', 'Military record'}),
    ('school', 'School', {'Report card'}),
    ('other', 'Other papers', {'Book page', 'Land record', 'Land patent', 'Will', 'Letter', 'Map', 'Record'}),
]
KIND_OF = {w: k for k, _, ws in KINDS for w in ws}
PHOTO_TYPES = {'Portrait', 'Family photo', 'Family Photo'}
MODERN = 2010
NOT_RECORD_TYPES = {'Newspaper', 'Obituary'}   # those live in the Newspapers tab


def scrub(s):
    s = s or ''
    s = re.sub(r'\bby member [^,;()]+', 'by an Ancestry member', s)   # "by member J. Oesterle, 2013"
    s = re.sub(r'\b((?:shared|uploaded)(?: on| to)?(?: Ancestry)? by) (?=[\w.]*\d|[A-Z]{3,}[a-z]|[A-Z][a-z]+[A-Z])[\w.]+', r'\1 an Ancestry member', s)   # jj14bend12, JONESYofUC, JorgenLevesen
    s = re.sub(r'\bshared by (?!a family member|an Ancestry member|the )([A-Z][\w.\'-]*(?: \([\w.\'-]+\))?(?: [A-Z][\w.\'-]*)+)', 'shared by a family member', s)
    s = re.sub(r'Ancestry member upload \(([A-Za-z]+[A-Z][a-z]+\w*), (\d{4})\)', r'Ancestry member upload (\2)', s)
    s = re.sub(r'Ancestry member upload by [\w.]+', 'Ancestry member upload', s)
    # keeper notes that are not for visitors (visitor-text rule, 12 Dec 2026): Drive names, who identified it, crop notes
    s = re.sub(r" \((?:Halley|Clint)'s [^)]*\)", '', s)
    s = re.sub(r'\b(Identified as .*?) by (?:Halley|Clint)\b', r'\1 by the family', s)
    s = re.sub(r'\s*[^.]*(?:pixels unchanged|living relative|not on this page)[^.]*\.', '', s)
    s = re.sub(r'print scan [\w-]+', 'print scan', s)
    return s.strip()


PID_RE = re.compile(r'\s*\((?:[a-z ]+ of )?P\d{3,}\)|\bP\d{3,}\b')
RELATIVE_RE = re.compile(r'\b(?:Grandma|Grandpa|Granny|Grandmother|Grandfather|Great-grand\w*|Papa|Mama|Nana|Gran)\s+[A-Z]')
WRITER_RE = re.compile(r'\b(?:wrote it down|written down by|told by|typed by|transcribed by|compiled by|interviewed by)\b', re.I)


def visitor_text(t, y, is_caption):
    """Visitor-text rule (12-13 Dec 2026): no internal IDs, never describe people relative to the viewer, and no names
    of the (possibly living) people who wrote down a recent family account. A caption that breaks a rule is left off;
    the title, scan, source and people still show."""
    t = PID_RE.sub('', t or '').strip()
    if is_caption and (RELATIVE_RE.search(t) or ((y or 9999) > OPEN_YEAR and WRITER_RE.search(t))):
        return ''
    return t


def year_of(*vals):
    for v in vals:
        m = re.search(r'\b(1[5-9]\d\d|20\d\d)\b', str(v or ''))
        if m:
            return int(m.group(1))
    return None


def on_site(f):
    if not f or not isinstance(f, str) or '/' in f or f in HIDDEN or (DISK + f) in HIDDEN:
        return False
    return os.path.exists(os.path.join(ROOT, DISK, f))


items, dropped = {}, {'private or living person': 0, 'nobody we may show': 0, 'names someone living': 0, 'not on the site': 0, 'a crop, not the whole photo': 0}


def add(f, kind_word, typ, title, caption, cite, ylab, place, pids):
    if typ in PHOTO_TYPES:   # a photograph, whatever the kind word says ("Gr Gma's 90th" is filed as a birth record)
        sect, kind = 'album', ''
    elif typ in NOT_RECORD_TYPES:
        return
    elif kind_word in KIND_OF and not (year_of(ylab, title) or 0) >= MODERN:   # recent trip photos of memorials and signs are not original records
        sect, kind = 'records', KIND_OF[kind_word]
    else:
        return
    if not on_site(f):
        dropped['not on the site'] += 1
        return
    it = items.get(f)
    if it is None:
        it = items[f] = {'sect': sect, 'kind': kind, 'kw': kind_word, 't': title, 'c': caption, 'sx': cite, 'yl': ylab,
                         'y': year_of(ylab, title), 'pl': place, 'pids': [], 'bad': False}
    for pid in pids:
        if pid not in it['pids']:
            it['pids'].append(pid)
    if not it['c'] and caption:
        it['c'] = caption
    if not it['sx'] and cite:
        it['sx'] = cite


def parts(hk):
    """"Census · 1850 · Sønder Alslev, Denmark" -> kind, year words, place. The year part may be missing."""
    p = [x.strip() for x in (hk or '').split('·')]
    if len(p) == 2 and not re.search(r'\d|unknown', p[1]):
        p = [p[0], '', p[1]]
    p = (p + ['', '', ''])[:3]
    if 'unknown' in p[1]:
        p[1] = ''
    return p


for s in SRCS.values():
    kw, yl, pl = parts(s.get('hk'))
    pids = [p[1] if len(p) > 1 else '' for p in (s.get('pp') or [])]
    add(s.get('f'), kw, s.get('type') or '', s.get('title') or s.get('hh') or '', s.get('caption') or '',
        s.get('sx') or s.get('citation') or '', yl or str(s.get('year') or ''), pl, pids)
for a in ANC.values():
    for im in a.get('images') or []:
        kw, yl, pl = parts(im.get('hk'))
        y = str(im.get('year') or '')
        add(im.get('url'), kw, im.get('type') or '', im.get('title') or im.get('hh') or '', im.get('caption') or '',
            im.get('citation') or '', yl or ('' if 'unknown' in y else y), pl, [a.get('pid') or ''])

album, records = [], []
for f, it in sorted(items.items(), key=lambda kv: (kv[1]['y'] is None, kv[1]['y'] or 0, kv[1]['t'], kv[0])):
    pids = it['pids']
    if any(p and p not in OK for p in pids):
        dropped['private or living person'] += 1
        continue
    shown = [p for p in pids if p in OK]
    if not shown:
        dropped['nobody we may show'] += 1
        continue
    text = ' '.join((it['t'], it['c'], it['sx']))
    if it['sect'] == 'album' and (f in CROPS or CROP_RE.search(text)):
        CROPS.setdefault(f, 'says it was cropped')
        dropped['a crop, not the whole photo'] += 1
        continue
    if names_living(text, it['y']):
        dropped['names someone living'] += 1
        continue
    bs = []
    for p in shown:
        if OK[p]['br'] not in bs:
            bs.append(OK[p]['br'])
    o = {'f': IMG_DIR + f, 'th': IMG_DIR + 'thumbs/' + re.sub(r'\.[^.]+$', '', f) + '.jpg', 't': visitor_text(it['t'], it['y'], False), 'c': visitor_text(scrub(it['c']), it['y'], True),
         'sx': scrub(it['sx']), 'y': it['y'], 'yl': it['yl'], 'pl': it['pl'], 'bs': bs,
         'pp': [[OK[p]['n'], p, OK[p]['br']] for p in shown]}
    if it['sect'] == 'album':
        o['k'] = 'Photo'
        if re.search(r'\b(possibly|probably|perhaps|looks like|may be|might be|not confirmed)\b', it['t'], re.I):
            o['maybe'] = 1   # who is in it is not proven: the album says so and the name is not a firm label
        album.append(o)
    else:
        o['kind'] = it['kind']
        o['k'] = it['kw'] if it['kw'] != 'Vital/Church Record' else 'Record'
        records.append(o)

# no usernames or sharer names may get through
for o in album + records:
    if PID_RE.search(o['t'] + ' ' + o['c'] + ' ' + o['sx']) or RELATIVE_RE.search(o['c']):
        raise SystemExit('album_records: internal ID or viewer-relative words left in: ' + o['t'])
    if re.search(r'\bmember (?!upload|photo\b)(?!,)[A-Za-z]', o['sx']):
        raise SystemExit('album_records: source line still names a member: ' + o['sx'])
    for w in re.findall(r'\b(?:by|member)\s+([\w.]+)', o['sx']):
        if re.search(r'\d', w) or re.match(r'[A-Z]{3,}[a-z]|[A-Z][a-z]+[A-Z]', w):
            raise SystemExit('album_records: source line still names an account: ' + o['sx'])

# ---------------- previews ----------------
made = 0
need = [(o['f'], o['th']) for o in album + records]
for full, th in need:
    src_p = os.path.join(ROOT, full.lstrip('./'))
    th_p = os.path.join(ROOT, th.lstrip('./'))
    if os.path.exists(th_p):
        continue
    changed.append(th.lstrip('./'))
    if CHECK:
        continue
    from PIL import Image, ImageOps
    os.makedirs(os.path.dirname(th_p), exist_ok=True)
    with Image.open(src_p) as im:
        im = ImageOps.exif_transpose(im)
        im.thumbnail((360, 360))
        if im.mode not in ('RGB', 'L'):
            bg = Image.new('RGB', im.size, (255, 255, 255))
            bg.paste(im.convert('RGBA'), mask=im.convert('RGBA').split()[-1])
            im = bg
        im.convert('RGB').save(th_p, 'JPEG', quality=72)
    made += 1

KIND_LIST = [[k, lab] for k, lab, _ in KINDS if any(r['kind'] == k for r in records)]
data = ('/* Family photo album + Family records (Finds), built by tools/album_records_13dec.py from this archive\'s own items.\n'
        '   Nothing linked to a private or possibly living person. Do not edit by hand. */\n'
        'window.FF_ALBUM = [\n' + ',\n'.join('  ' + json.dumps(o, ensure_ascii=False) for o in album) + '\n];\n'
        'window.FF_RECORDS = [\n' + ',\n'.join('  ' + json.dumps(o, ensure_ascii=False) for o in records) + '\n];\n'
        'window.FF_RECORD_KINDS = ' + json.dumps(KIND_LIST, ensure_ascii=False) + ';\n')
wr('album-records-data.js', data)
# the crops found, for the Home album and the other galleries (tools/home_album_14dec.py reads it)
wr('tools/photo-crops.json', json.dumps({'about': 'Crops of photos, kept out of every gallery (Design Bible 04 §7a F10). Built by tools/album_records_13dec.py.',
                                          'crops': dict(sorted(CROPS.items()))}, indent=1, ensure_ascii=False) + '\n')
VER = hashlib.sha1(data.encode('utf-8')).hexdigest()[:8]

# ---------------- page ----------------
D = 'discoveries.html'
t = rd(D)

CSS = """<style id="album-records-css">
/* ALBUM-RECORDS-13DEC: Family photo album + Family records (Finds) */
.ar-head { display:flex; flex-wrap:wrap; align-items:center; gap:8px 16px; margin:0 0 12px; }
.ar-head h1 { margin:0; font:700 24px/1.2 Inter,system-ui,sans-serif; }
.ar-say { margin:0; flex:1 1 220px; font:400 15px/1.4 Inter,system-ui,sans-serif; color:var(--muted); }
.ar-seg { display:inline-flex; gap:2px; padding:3px; border:1px solid var(--hair); border-radius:999px; background:var(--parch2); }
.ar-seg button, .ar-kinds button { min-height:44px; padding:0 14px; border:0; border-radius:999px; background:transparent; color:var(--ink); font:600 15px Inter,system-ui,sans-serif; cursor:pointer; }
.ar-seg button[aria-pressed="true"], .ar-kinds button[aria-pressed="true"] { background:var(--ink); color:#fff; }
.ar-kinds { display:flex; flex-wrap:wrap; gap:6px; margin:0 0 10px; }
.ar-kinds button { border:1px solid var(--hair); background:#fff; }
.ar-narrow { display:flex; flex-wrap:wrap; gap:8px 16px; margin:0 0 14px; }
.ar-f { display:inline-flex; align-items:center; gap:8px; min-width:0; }
.ar-narrow label { font:600 15px Inter,system-ui,sans-serif; }
.ar-pick { position:relative; display:inline-flex; align-items:center; width:min(320px, 70vw); }
.ar-pick input { width:100%; min-height:44px; padding:0 40px 0 10px; border:1px solid #8a8090; border-radius:8px; background:#fff; color:var(--ink); font:400 15px Inter,system-ui,sans-serif; }
.ar-pick input::placeholder { color:#5f5866; opacity:1; }
.ar-clear { position:absolute; right:2px; top:50%; transform:translateY(-50%); width:40px; height:40px; border:0; border-radius:6px; background:transparent; color:var(--ink); font:400 22px/1 Inter,system-ui,sans-serif; cursor:pointer; }
.ar-opts { position:absolute; left:0; top:calc(100% + 4px); z-index:30; width:max(100%, 260px); max-width:92vw; max-height:min(320px, 50vh); overflow:auto; margin:0; padding:4px; list-style:none; border:1px solid #8a8090; border-radius:8px; background:#fff; box-shadow:0 6px 18px rgba(42,26,44,.18); }
.ar-opts li { display:flex; align-items:center; gap:8px; min-height:40px; padding:4px 8px; border-radius:6px; font:400 15px/1.3 Inter,system-ui,sans-serif; color:var(--ink); cursor:pointer; }
.ar-opts li small { color:#5f5866; font-size:15px; }
.ar-opts li.ar-zero { color:#5f5866; }
.ar-opts li .ar-plus { margin-left:auto; flex:0 0 auto; display:inline-grid; place-items:center; width:28px; height:28px; border:1px dashed #8a8090; border-radius:50%; color:#5f5866; font:600 17px/1 Inter,system-ui,sans-serif; }
.ar-opts li[aria-selected="true"], .ar-opts li:hover { background:var(--parch2); outline:2px solid var(--ink); outline-offset:-2px; }
.ar-opts.ar-up { top:auto; bottom:calc(100% + 4px); }
.ar-opts .ar-nohit { color:#5f5866; cursor:default; }
.rc-list > li.ar-none { display:block; padding:0; border:0; }
.ar-add { display:inline-flex; align-items:center; gap:6px; min-height:44px; margin-top:6px; padding:0 14px; border:1px dashed #8a8090; border-radius:8px; background:#fff; color:var(--ink); font:600 15px Inter,system-ui,sans-serif; text-decoration:none; }
.ar-narrow select { min-height:44px; max-width:min(320px, 70vw); padding:0 10px; border:1px solid #8a8090; border-radius:8px; background:#fff; color:var(--ink); font:400 15px Inter,system-ui,sans-serif; }
.ar-btn { min-height:44px; padding:0 14px; border:1px solid #8a8090; border-radius:8px; background:#fff; color:var(--ink); font:600 15px Inter,system-ui,sans-serif; cursor:pointer; }
.ar-none { margin:16px 0; font:400 16px/1.5 Inter,system-ui,sans-serif; }
.al-grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(150px, 1fr)); gap:14px; margin:0; padding:0; list-style:none; }
.al-grid li { display:flex; flex-direction:column; gap:6px; min-width:0; }
.al-pic { display:block; width:100%; aspect-ratio:4 / 5; padding:0; border:1px solid var(--hair); border-radius:10px; overflow:hidden; background:#ece8de; cursor:zoom-in; }
.al-pic img { display:block; width:100%; height:100%; object-fit:cover; }
.al-who { margin:0; font:600 15px/1.35 Inter,system-ui,sans-serif; overflow-wrap:anywhere; }
.al-who small, .rc-meta { display:block; font:400 15px/1.4 Inter,system-ui,sans-serif; color:var(--muted); }
.al-who a, .rc-who a, .ar-table a { color:var(--ink); text-underline-offset:2px; }
.ar-table { width:100%; border-collapse:collapse; font:400 15px/1.4 Inter,system-ui,sans-serif; }
.ar-table th, .ar-table td { padding:8px 10px 8px 0; border-bottom:1px solid var(--hair); text-align:left; vertical-align:top; }
.ar-table th { font-weight:700; }
.ar-link { padding:0; min-height:44px; border:0; background:none; color:var(--ink); font:600 15px/1.35 Inter,system-ui,sans-serif; text-align:left; text-decoration:underline; text-underline-offset:2px; cursor:pointer; }
.rc-list { margin:0; padding:0; list-style:none; }
.rc-list li { display:grid; grid-template-columns:72px minmax(0,1fr); gap:4px 12px; padding:10px 0; border-bottom:1px solid var(--hair); }
.rc-th { grid-row:span 3; width:72px; height:88px; padding:0; border:1px solid var(--hair); border-radius:6px; overflow:hidden; background:#ece8de; cursor:zoom-in; }
.rc-th img { display:block; width:100%; height:100%; object-fit:cover; object-position:top; }
.rc-list .ar-link { min-height:0; padding:2px 0; }
.rc-who { margin:0; font:400 15px/1.4 Inter,system-ui,sans-serif; }
.ar-dot { display:inline-block; width:9px; height:9px; margin-right:6px; border-radius:50%; vertical-align:1px; }
@media (max-width:520px) { .ar-narrow .ar-f:first-child { flex:1 1 100%; } .ar-f select { flex:1 1 auto; min-width:0; } .ar-narrow .ar-pick { flex:1 1 auto; width:auto; min-width:0; } .ar-opts { width:100%; } .ar-seg button, .ar-kinds button { padding:0 12px; } .al-grid { grid-template-columns:repeat(2, minmax(0,1fr)); gap:10px; } .ar-table .ar-y { display:none; } }
</style>"""

ALBUM_MAIN = """<main id="view-album" hidden>
  <div class="ar-head"><h1>Family photo album</h1><p class="ar-say" id="al-say" aria-live="polite"></p>
    <span class="ar-seg" role="group" aria-label="Show the album as"><button type="button" data-al-mode="grid" aria-pressed="true">Pictures</button><button type="button" data-al-mode="list" aria-pressed="false">List</button></span></div>
  <div id="al-out"></div>
</main>
"""
RECORDS_MAIN = """<main id="view-records" hidden>
  <div class="ar-head"><h1>Family records</h1><p class="ar-say" id="rc-say" aria-live="polite"></p></div>
  <div class="ar-kinds" id="rc-kinds" role="group" aria-label="Kind of record"></div>
  <div class="ar-narrow"><span class="ar-f"><label for="rc-person" id="rc-person-l">Person</label><span class="ar-pick"><input id="rc-person" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="rc-plist" aria-describedby="rc-person-h" autocomplete="off" spellcheck="false" placeholder="Everyone: type a name"><button type="button" class="ar-clear" id="rc-pclear" aria-label="Show everyone" hidden>&times;</button><ul class="ar-opts" id="rc-plist" role="listbox" aria-labelledby="rc-person-l" hidden></ul><span class="sronly" id="rc-person-h">Type a name, then choose from the list with the arrow keys and Enter.</span></span></span><span class="ar-f"><label for="rc-dec">Years</label><select id="rc-dec"></select></span></div>
  <ul class="rc-list" id="rc-out"></ul>
</main>
"""
CARDS = """<a class="card" href="discoveries.html?view=album" data-view="album">
      <svg viewBox="0 0 300 110" aria-hidden="true">
        <g transform="rotate(-4 110 56)"><rect x="62" y="14" width="78" height="88" rx="3" fill="#fff" stroke="#e4dccf"/><rect x="69" y="21" width="64" height="62" fill="#c9b8a0"/><circle cx="101" cy="45" r="11" fill="#8C5A2B" opacity=".55"/><path d="M80 83c4-14 14-20 21-20s17 6 21 20z" fill="#8C5A2B" opacity=".55"/></g>
        <g transform="rotate(5 190 56)"><rect x="150" y="12" width="78" height="88" rx="3" fill="#fff" stroke="#e4dccf"/><rect x="157" y="19" width="64" height="62" fill="#b9c6bd"/><circle cx="189" cy="43" r="11" fill="#2E5E4E" opacity=".55"/><path d="M168 81c4-14 14-20 21-20s17 6 21 20z" fill="#2E5E4E" opacity=".55"/></g>
      </svg>
      <span class="eyebrow">Faces of the family</span>
      <h2>Family photo album</h2>
      <p>Family photographs, with the names of the people in them.</p>
      <span class="go">Open the photo album &rarr;</span>
    </a>
    <a class="card" href="discoveries.html?view=records" data-view="records">
      <svg viewBox="0 0 300 110" aria-hidden="true">
        <g transform="rotate(-2 150 56)"><rect x="70" y="10" width="160" height="94" rx="3" fill="#efe6d2"/>
        <g stroke="#2a1a2c" stroke-opacity=".45" stroke-width="1"><path d="M80 28h140M80 40h140M80 52h140M80 64h140M80 76h140M80 88h140M108 22v74M160 22v74M190 22v74"/></g>
        <rect x="80" y="16" width="70" height="6" rx="2" fill="#2a1a2c" opacity=".7"/></g>
      </svg>
      <span class="eyebrow">Original documents</span>
      <h2>Family records</h2>
      <p>Census pages and other documents.</p>
      <span class="go">Open the records &rarr;</span>
    </a>
    """

JS = r"""
  /* ---- Family photo album + Family records (ALBUM-RECORDS-13DEC, Halley 13 Dec 2026) ---- */
  var ALBUM = window.FF_ALBUM || [], RECORDS = window.FF_RECORDS || [], RKINDS = window.FF_RECORD_KINDS || [];
  var arx = { mode: 'grid', kind: 'all', person: '', dec: '' };
  function arPlace(pl) { return !pl ? '' : window.FFPlace ? FFPlace.short(pl) : pl.replace(/\s*\/[^,]*/, ''); }   // place-names rule (13 Dec): one name
  function arShare() { return !!(window.FFShare && FFShare.on); }
  function arSeen(x) { return x.bs.some(has) && matchesPerson(arPeople(x).map(function (q) { return q[1]; })); }
  function arPeople(x) { return x.pp.filter(function (q) { return !arShare() || has(q[2]); }); }
  function arWho(x) { return arPeople(x).map(function (q) { return '<a href="wheel.html?person=' + encodeURIComponent(q[1]) + '">' + esc(q[0]) + '</a>'; }).join(', '); }
  function arView(x) { return { f: x.f, k: x.k, kd: [x.yl, arPlace(x.pl)].filter(Boolean).join(' · '), t: x.t, c: x.c, sx: x.sx, pp: arPeople(x).map(function (q) { return [q[0], q[1]]; }) }; }
  function arOpen(L, i, from) { openViewer(L.map(arView), i, col(L[i].bs.filter(has)[0] || L[i].bs[0]), from); }
  function arDots(x) { return x.bs.filter(has).map(function (b) { return '<span class="ar-dot" style="background:' + col(b) + '" aria-hidden="true"></span>'; }).join(''); }
  function arPics(L) { return L.map(function (x, i) { return '<img src="' + esc(x.th) + '" alt="" loading="lazy" decoding="async">'; }); }
  var arCur = { album: [], records: [] };
  function renderAlbum() {
    var L = ALBUM.filter(arSeen); arCur.album = L;
    Array.prototype.forEach.call(document.querySelectorAll('[data-al-mode]'), function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-al-mode') === arx.mode)); });
    document.getElementById('al-say').textContent = L.length ? L.length + ' photograph' + (L.length === 1 ? '' : 's') + selIn() + '. Tap a picture to see it bigger, or a name to open that person.' : '';
    var out = document.getElementById('al-out'), pics = arPics(L);
    if (!L.length) { out.innerHTML = '<p class="ar-none">No family photographs' + selIn() + ' yet.</p>'; return; }
    if (arx.mode === 'list') {
      out.innerHTML = '<table class="ar-table"><caption class="sronly">Family photographs</caption><thead><tr><th scope="col">Photograph</th><th scope="col" class="ar-y">Year</th><th scope="col">People</th></tr></thead><tbody>' +
        L.map(function (x, i) { return '<tr><td><button type="button" class="ar-link" data-ar-open="album" data-i="' + i + '">' + esc(x.t) + '</button></td><td class="ar-y">' + esc(x.yl || '') + '</td><td>' + arDots(x) + arWho(x) + '</td></tr>'; }).join('') + '</tbody></table>';
      return;
    }
    out.innerHTML = '<ul class="al-grid">' + L.map(function (x, i) {
      return '<li><button type="button" class="al-pic" data-ar-open="album" data-i="' + i + '" aria-label="' + esc('See bigger: ' + x.t) + '">' + pics[i] + '</button>' +
        '<p class="al-who">' + (x.maybe ? 'Possibly ' : '') + arWho(x) + (x.yl || x.pl ? '<small>' + esc([x.yl, arPlace(x.pl)].filter(Boolean).join(' · ')) + '</small>' : '') + '</p></li>';
    }).join('') + '</ul>';
  }
  function arDec(x) { return x.y ? Math.floor(x.y / 10) * 10 : null; }
  function renderRecords() {
    var base = RECORDS.filter(arSeen);
    var kinds = RKINDS.filter(function (k) { return base.some(function (x) { return x.kind === k[0]; }); });
    if (arx.kind !== 'all' && !kinds.some(function (k) { return k[0] === arx.kind; })) arx.kind = 'all';
    document.getElementById('rc-kinds').innerHTML = kinds.map(function (k) { return '<button type="button" data-rc-kind="' + k[0] + '" aria-pressed="' + (arx.kind === k[0]) + '">' + esc(k[1]) + '</button>'; }).join('') +
      '<button type="button" data-rc-kind="all" aria-pressed="' + (arx.kind === 'all') + '">All records</button>';
    var byKind = base.filter(function (x) { return arx.kind === 'all' || x.kind === arx.kind; });
    var ppl = {}, decs = {}, all = {};
    byKind.forEach(function (x) { var d = arDec(x); if (d) decs[d] = 1; });
    if (arx.dec && !decs[arx.dec]) arx.dec = '';
    base.forEach(function (x) { arPeople(x).forEach(function (q) { if (matchesPerson([q[1]], q[2])) all[q[1]] = q[0]; }); });
    byKind.forEach(function (x) { if (!arx.dec || arDec(x) === +arx.dec) arPeople(x).forEach(function (q) { ppl[q[1]] = (ppl[q[1]] || 0) + 1; }); });
    // Everyone we may show can be found (DISCOVERY_PEOPLE leaves out private and possibly living people; a share link names only its branches).
    var names = {};
    PEOPLE.forEach(function (p) { if (has(p.br) && matchesPerson([p.id], p.br)) names[p.id] = p.n; });
    Object.keys(all).forEach(function (id) { names[id] = all[id]; });
    if (arx.person && !names[arx.person]) arx.person = '';
    var yrs = function (id) { var p = PEOPLE.find(function (z) { return z.id === id; }); return p && p.b && p.b.y ? ' (born ' + (p.b.q === 'c' ? 'about ' : '') + p.b.y + ')' : ''; };
    var dup = {}; Object.keys(names).forEach(function (id) { dup[names[id]] = (dup[names[id]] || 0) + 1; });
    arPick.people = Object.keys(names).map(function (id) { return { id: id, n: names[id], k: frNormA(names[id]), y: dup[names[id]] > 1 ? yrs(id) : '', c: ppl[id] || 0, any: !!all[id] }; })
      .sort(function (a, b) { return (b.c > 0) - (a.c > 0) || a.n.localeCompare(b.n); });
    arPick.input.value = arx.person ? names[arx.person] : '';
    arPick.clear.hidden = !arx.person;
    if (document.activeElement !== arPick.input) arPickClose();
    document.getElementById('rc-dec').innerHTML = '<option value="">Any year</option>' + Object.keys(decs).sort().map(function (d) { return '<option value="' + d + '"' + (String(arx.dec) === d ? ' selected' : '') + '>' + d + 's</option>'; }).join('');
    var L = byKind.filter(function (x) { return (!arx.person || arPeople(x).some(function (q) { return q[1] === arx.person; })) && (!arx.dec || arDec(x) === +arx.dec); });
    arCur.records = L;
    var kl = arx.kind === 'all' ? 'record' : (kinds.filter(function (k) { return k[0] === arx.kind; })[0] || ['', 'record'])[1].toLowerCase() + ' record';
    var pn = arx.person ? names[arx.person] : '';
    document.getElementById('rc-say').textContent = (L.length ? L.length : 'No') + ' ' + kl + (L.length === 1 ? '' : 's') + selIn() + (pn ? ' for ' + pn : '') + (arx.dec ? ' from the ' + arx.dec + 's' : '') + (L.length || !pn || all[arx.person] ? '' : ' yet') + '.';
    var addA = pn ? '<a class="ar-add" href="' + arAddHref(arx.person) + '"><span aria-hidden="true">+</span> Add a record for ' + esc(pn) + '</a>' : '';
    var pics = arPics(L);
    document.getElementById('rc-out').innerHTML = L.length ? L.map(function (x, i) {
      return '<li><button type="button" class="rc-th" data-ar-open="records" data-i="' + i + '" aria-label="' + esc('See the original: ' + x.t) + '">' + pics[i] + '</button>' +
        '<button type="button" class="ar-link" data-ar-open="records" data-i="' + i + '">' + esc(x.t) + '</button>' +
        '<span class="rc-meta">' + arDots(x) + esc([x.k, x.yl, arPlace(x.pl)].filter(Boolean).join(' · ')) + '</span>' +
        '<p class="rc-who">' + arWho(x) + '</p></li>';
    }).join('') : '<li class="ar-none">' + (pn && !all[arx.person] ? 'No records for ' + esc(pn) + ' yet.' : 'No records match. Try Everyone or Any year.') + (addA ? '<br>' + addA : '') + '</li>';
  }
  function arUrl(q) {
    if (state.view === 'album' && arx.mode === 'list') q.push('show=list');
    if (state.view === 'records') { if (arx.kind !== 'all') q.push('kind=' + arx.kind); if (arx.person) q.push('person=' + encodeURIComponent(arx.person)); if (arx.dec) q.push('years=' + arx.dec); }
  }
  function arRead(q) { arx.mode = q.get('show') === 'list' ? 'list' : 'grid'; arx.kind = q.get('kind') || 'all'; arx.person = q.get('person') || ''; arx.dec = q.get('years') || ''; }
  document.addEventListener('click', function (e) {
    var o = e.target.closest('[data-ar-open]');
    if (o) { e.preventDefault(); arOpen(arCur[o.getAttribute('data-ar-open')], +o.getAttribute('data-i'), o); return; }
    var m = e.target.closest('[data-al-mode]');
    if (m) { arx.mode = m.getAttribute('data-al-mode'); history.replaceState(null, '', url()); renderAlbum(); m.focus(); return; }
    var k = e.target.closest('[data-rc-kind]');
    if (k) { arx.kind = k.getAttribute('data-rc-kind'); history.replaceState(null, '', url()); renderRecords(); var again = document.querySelector('[data-rc-kind="' + arx.kind + '"]'); if (again) again.focus(); }
  });
  document.getElementById('rc-dec').addEventListener('change', function () { arx.dec = this.value; history.replaceState(null, '', url()); renderRecords(); this.focus(); });

  /* Person: a typed search (combobox + listbox), Halley 15 Dec 2026. People with no record here are greyed, with "+". */
  function frNormA(t) { return String(t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/["“”'‘’().]/g, '').replace(/[øœ]/g, function (c) { return c === 'ø' ? 'o' : 'oe'; }).replace(/æ/g, 'ae').replace(/ß/g, 'ss').replace(/[đð]/g, 'd').replace(/þ/g, 'th').replace(/ł/g, 'l').replace(/aa/g, 'a'); }   // letters NFD leaves alone, so "torbjorn" finds Torbjørn (C7 F-rp-a)
  function arAddHref(id) { return 'share.html?person=' + encodeURIComponent(id) + '&kind=photo'; }
  var arPick = { input: document.getElementById('rc-person'), list: document.getElementById('rc-plist'), clear: document.getElementById('rc-pclear'), people: [], shown: [], at: -1 };
  function arPickMatch(q) {
    var w = frNormA(q).trim();
    if (!w) return arPick.people.slice();
    var parts = w.split(/\s+/), out = [];
    arPick.people.forEach(function (p) {
      var words = p.k.split(/[\s-]+/), score = 0;
      for (var i = 0; i < parts.length; i++) {
        var s = words.some(function (x) { return x.indexOf(parts[i]) === 0; }) ? 2 : p.k.indexOf(parts[i]) >= 0 ? 1 : 0;
        if (!s) return;
        score += s;
      }
      if (p.k.indexOf(w) === 0) score += 3;
      out.push([score, p]);
    });
    return out.sort(function (a, b) { return b[0] - a[0] || (b[1].c > 0) - (a[1].c > 0) || a[1].n.localeCompare(b[1].n); }).map(function (x) { return x[1]; });
  }
  function arPickDraw() {
    var q = arPick.input.value, L = arPickMatch(q);
    arPick.shown = (q.trim() ? [] : [{ id: '', n: 'Everyone', c: 1 }]).concat(L);
    arPick.list.innerHTML = arPick.shown.map(function (p, i) {
      var zero = p.id && !p.c;
      return '<li role="option" id="rc-po-' + i + '" data-i="' + i + '" aria-selected="' + (i === arPick.at) + '"' + (zero ? ' class="ar-zero"' : '') + '>' +
        '<span>' + esc(p.n) + (p.y ? ' <small>' + esc(p.y.trim()) + '</small>' : '') + (zero ? '<span class="sronly">, ' + (p.any ? 'no records of this kind' : 'no records yet') + ', choose to add one</span>' : '') + '</span>' +
        (zero ? '<span class="ar-plus" data-add="' + esc(p.id) + '" title="Add a record for ' + esc(p.n) + '" aria-hidden="true">+</span>' : '') + '</li>';
    }).join('') || '<li class="ar-nohit" role="presentation">No one in this family by that name.</li>';
    arPick.list.hidden = false;
    arPick.input.setAttribute('aria-expanded', 'true');
    arPickRoom();
    arPickMark();
  }
  /* Phones (06 F-ps-a, 15 Dec): keep the list clear of the fixed header, the bottom bar and the on-screen keyboard. */
  function arFixedEdge(x, y) {
    for (var el = document.elementFromPoint(x, y); el && el !== document.body; el = el.parentElement) {
      var ps = getComputedStyle(el).position;
      if (ps === 'fixed' || ps === 'sticky') return el.getBoundingClientRect();
    }
    return null;
  }
  function arPickView() { var v = window.visualViewport; return v ? v.height + v.offsetTop : window.innerHeight; }
  function arPickRoom() {
    if (arPick.list.hidden) return;
    var h = arPickView(), bar = arFixedEdge(window.innerWidth / 2, h - 2), top = arFixedEdge(window.innerWidth / 2, 2);
    var r = arPick.input.getBoundingClientRect(), below = (bar ? Math.min(bar.top, h) : h) - r.bottom - 8, above = r.top - (top ? top.bottom : 0) - 8;
    var up = below < 160 && above > below;
    arPick.list.classList.toggle('ar-up', up);
    arPick.list.style.maxHeight = Math.max(120, Math.min(320, up ? above : below)) + 'px';
  }
  function arPickLift() {
    if (!window.matchMedia('(max-width: 720px)').matches) return;
    var top = arFixedEdge(window.innerWidth / 2, 2), r = arPick.input.getBoundingClientRect(), want = (top ? top.bottom : 0) + 8;
    if (Math.abs(r.top - want) > 4) window.scrollBy(0, r.top - want);
    arPickRoom();
  }
  if (window.visualViewport) window.visualViewport.addEventListener('resize', function () { if (!arPick.list.hidden) arPickLift(); });
  function arPickMark() {
    Array.prototype.forEach.call(arPick.list.querySelectorAll('[role=option]'), function (li) { li.setAttribute('aria-selected', String(+li.getAttribute('data-i') === arPick.at)); });
    var cur = arPick.at >= 0 && document.getElementById('rc-po-' + arPick.at);
    if (cur) { arPick.input.setAttribute('aria-activedescendant', cur.id); cur.scrollIntoView({ block: 'nearest' }); } else arPick.input.removeAttribute('aria-activedescendant');
  }
  function arPickClose() { arPick.list.hidden = true; arPick.at = -1; arPick.input.setAttribute('aria-expanded', 'false'); arPick.input.removeAttribute('aria-activedescendant'); }
  function arPickChoose(p) {
    arx.person = p ? p.id : '';
    arPickClose();
    history.replaceState(null, '', url());
    renderRecords();
    arPick.input.focus();
  }
  arPick.input.addEventListener('input', function () { arPick.at = this.value.trim() ? 0 : -1; arPickDraw(); });
  arPick.input.addEventListener('focus', function () { if (!arx.person) arPickDraw(); arPickLift(); });
  arPick.input.addEventListener('click', function () { if (arPick.list.hidden) { if (arx.person) this.select(); arPickDraw(); } });
  arPick.input.addEventListener('keydown', function (e) {
    var open = !arPick.list.hidden, n = arPick.shown.length;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      if (!open) { arPickDraw(); n = arPick.shown.length; }
      if (!n) return;
      arPick.at = e.key === 'ArrowDown' ? (arPick.at + 1) % n : (arPick.at <= 0 ? n - 1 : arPick.at - 1);
      arPickMark();
    } else if (e.key === 'Enter') {
      if (open && arPick.at >= 0 && arPick.shown[arPick.at]) { e.preventDefault(); arPickChoose(arPick.shown[arPick.at]); }
      else if (open && !this.value.trim()) { e.preventDefault(); arPickChoose(null); }
    } else if (e.key === 'Escape') {
      if (open) { e.preventDefault(); arPickClose(); this.value = arx.person ? (arPick.people.filter(function (p) { return p.id === arx.person; })[0] || { n: '' }).n : ''; }
      else if (this.value) { e.preventDefault(); arPickChoose(null); }
    } else if (e.key === 'Tab') arPickClose();
  });
  arPick.input.addEventListener('blur', function () {
    setTimeout(function () {
      if (arPick.list.contains(document.activeElement) || document.activeElement === arPick.input) return;
      arPickClose();
      if (!arPick.input.value.trim() && arx.person) { arPickChoose(null); return; }
      arPick.input.value = arx.person ? (arPick.people.filter(function (p) { return p.id === arx.person; })[0] || { n: '' }).n : '';
    }, 150);
  });
  arPick.list.addEventListener('mousedown', function (e) { e.preventDefault(); });
  arPick.list.addEventListener('click', function (e) {
    var plus = e.target.closest('[data-add]');
    if (plus) { location.href = arAddHref(plus.getAttribute('data-add')); return; }
    var li = e.target.closest('[role=option]');
    if (li) arPickChoose(arPick.shown[+li.getAttribute('data-i')]);
  });
  arPick.clear.addEventListener('click', function () { arPickChoose(null); });

"""

START, END = '<!-- ALBUM-RECORDS-13DEC -->', '<!-- /ALBUM-RECORDS-13DEC -->'

# tabs and cards: an older run's copies are replaced, so a label change reaches every archive
ROOM = 'FINDS-ROOM-14DEC' in t   # Finds as a discovery room (tools/finds_room_14dec.py) owns the Finds row and has no landing cards
if not ROOM:
    t = re.sub(r'  <a href="discoveries\.html\?view=(?:album|records)" data-view="(?:album|records)" class="site-tab">.*?</a>\n', '', t)
    t = re.sub(r'<a class="card" href="discoveries\.html\?view=(?:album|records)" data-view="(?:album|records)">.*?</a>\s*', '', t, flags=re.S)
# tabs
if not ROOM and 'data-view="album" class="site-tab"' not in t:
    t = one(t, '  <a href="discoveries.html?view=papers" data-view="papers" class="site-tab">Newspapers</a>\n',
            '  <a href="discoveries.html?view=papers" data-view="papers" class="site-tab">Newspapers</a>\n'
            '  <a href="discoveries.html?view=album" data-view="album" class="site-tab"><span class="ff-lg">Family photo album</span><span class="ff-sm">Photos</span></a>\n'
            '  <a href="discoveries.html?view=records" data-view="records" class="site-tab"><span class="ff-lg">Family records</span><span class="ff-sm">Records</span></a>\n', 'Newspapers tab')
# CSS
if 'id="album-records-css"' in t:
    t = re.sub(r'<style id="album-records-css">.*?</style>', lambda _: CSS, t, count=1, flags=re.S)
else:
    t = one(t, '<style id="disc-sub-place-css">', CSS + '\n<style id="disc-sub-place-css">', 'disc-sub-place-css')
# views
if 'id="view-album"' in t:
    t = re.sub(r'<main id="view-album" hidden>.*?</main>\n', lambda _: ALBUM_MAIN, t, count=1, flags=re.S)
    t = re.sub(r'<main id="view-records" hidden>.*?</main>\n', lambda _: RECORDS_MAIN, t, count=1, flags=re.S)
else:
    t = one(t, '<main id="view-crossings" hidden>', ALBUM_MAIN + '\n' + RECORDS_MAIN + '\n<main id="view-crossings" hidden>', 'view-crossings')
# landing cards, after the Newspapers card
if not ROOM and 'data-view="album">' not in t:
    mm = re.search(r'(<a class="card" href="discoveries\.html\?view=papers" data-view="papers">.*?</a>\n)(\s*)', t, re.S)
    if not mm:
        raise SystemExit('album_records: no Newspapers card')
    t = t[:mm.end(1)] + mm.group(2) + CARDS.rstrip() + '\n' + mm.group(2) + t[mm.end():]
# data
tag = '<script src="album-records-data.js?v=%s"></script>' % VER
if 'album-records-data.js' in t:
    t = re.sub(r'<script src="album-records-data\.js\?v=[^"]*"></script>', tag, t, count=1)
else:
    t = re.sub(r'(<script src="papers-data\.js\?v=[^"]*"></script>)', lambda m: m.group(1) + '\n' + tag, t, count=1)
    if 'album-records-data.js' not in t:
        raise SystemExit('album_records: no papers-data.js script tag (run tools/finds_nav_13dec.py first)')
# JS
blk = '  /* ' + START + ' */' + JS + '  /* ' + END + ' */\n'
if START in t:
    t = re.sub(r'  /\* ' + re.escape(START) + r' \*/.*?  /\* ' + re.escape(END) + r' \*/\n', lambda _: blk, t, count=1, flags=re.S)
else:
    t = one(t, '  /* ---- pills, views, history ---- */\n', blk + '\n  /* ---- pills, views, history ---- */\n', 'pills marker')
t = re.sub(r"album: \['[^']*', renderAlbum\], records: \['[^']*', renderRecords\], ", '', t)
if "renderAlbum], records:" not in t:
    t = one(t, "papers: ['Newspapers', renderPapers], ", "papers: ['Newspapers', renderPapers], album: ['Family photo album', renderAlbum], records: ['Family records', renderRecords], ", 'VIEWS papers')
if 'arUrl(q);' not in t:
    t = one(t, "if (state.draft) q.push('draft=1'); return 'discoveries.html'", "if (state.draft) q.push('draft=1'); arUrl(q); return 'discoveries.html'", 'url()')
if 'arRead(q);' not in t:
    t = one(t, "    state.draft = q.get('draft') === '1';", "    arRead(q);\n    state.draft = q.get('draft') === '1';", 'read() draft')
wr(D, t)

print('album: %d photographs; records: %d (%s)' % (len(album), len(records),
      ', '.join('%s %d' % (lab, sum(1 for r in records if r['kind'] == k)) for k, lab in KIND_LIST)))
print('left out:', ', '.join('%s %d' % kv for kv in dropped.items()))
print('previews made:', made)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed[:8]) + (' and %d more' % (len(changed) - 8) if len(changed) > 8 else '') or 'nothing'))
if CHECK and changed:
    sys.exit(1)
