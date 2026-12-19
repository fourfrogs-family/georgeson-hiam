"""One heading pattern for every document and photo in the viewers (owner's choice A, 3 Dec 2026).

usage: python3 doc_headings.py SHEET.xlsx storymap.html wheel.html [--report out.csv]

Every picture gets, from the master sheet (read only) and its own file name:
  hk  top line   "Census · 1940 · Lisbon, North Dakota"   (type of record · year · place; a part that
                  isn't known is left out)
  hh  heading    "Clifford Leonard Hiam and Katherine Wunder"   (the people on the record, up to three,
                  then "and N others"; a picture with nobody on it keeps its own title)
  gy  a guessed year for an undated picture, used only to put it in date order (doc_order.py):
      a portrait or photo about 30 years after the person's birth (never after death), a gravestone at
      the death year, anything else at the middle of the person's life. Never shown.
The viewers show hk and hh when they are there (patched below), so a page without them looks as before.
--report writes File name, Display title (the new heading) for the sheet's "Display title" column.
Works on any family's sheet with the same tab names (Images, Places, People)."""
import sys, re, json, csv, unicodedata
import openpyxl

xlsx, pages = sys.argv[1], [p for p in sys.argv[2:] if p.endswith('.html')]
report = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)

def tab(name):
    rows = list(wb[name].iter_rows(values_only=True))
    h = [str(x).strip() if x is not None else '' for x in rows[0]]
    return [dict(zip(h, r)) for r in rows[1:] if any(v not in (None, '') for v in r)]

def s(v): return '' if v is None else str(v).strip()
nfc = lambda t: unicodedata.normalize('NFC', t)

# ---- places: "Lisbon, North Dakota" / "Gol, Norway"
PLACE = {}
for r in tab('Places'):
    pid = s(r.get('Place ID'));  used = s(r.get('Place (as used)'))
    if not pid or not used or 'unknown' in used.lower(): continue
    used = re.sub(r'\s*\([^)]*\)', '', used).split(',')[0].strip()
    today = s(r.get('Country today'))
    if today in ('United States', 'USA'):
        area = re.sub(r'\s*\([^)]*\)', '', s(r.get('Modern name / area')))
        state = area.split(',')[-1].strip() if area else ''
        state = re.sub(r'^(Town of|City of)\s+', '', state)
        where = state if state and state != used else ''
    else:
        where = today
    PLACE[pid] = used + (', ' + where if where and where not in used else '')

# ---- people years, for guessing
PEOPLE = {}
for r in tab('People'):
    pid = s(r.get('Person ID'))
    def yr(k):
        try: return int(str(r.get(k)).strip()[:4])
        except Exception: return None
    PEOPLE[pid] = (yr('Birth year'), yr('Death year'))

# ---- images: place and person IDs by file name
IMG = {}
for r in tab('Images'):
    f = nfc(s(r.get('File name')))
    if f: IMG[f] = {'place': s(r.get('Place ID')), 'ids': re.findall(r'P\d{3}', s(r.get('Person IDs'))), 'record': s(r.get('Record'))}

KINDS = [  # first match wins: (words in the file name or record type, label)
    (('standin',), 'Picture of the place'),
    (('census-transcription',), 'Census transcription'),
    (('state-census', 'state census', 'census-card'), 'State census'),
    (('census',), 'Census'),
    (('baptism', 'christening'), 'Baptism'),
    (('birth-certificate', 'birth certificate'), 'Birth certificate'),
    (('birth',), 'Birth record'),
    (('confirmation',), 'Confirmation'),
    (('marriage-certificate', 'marriage certificate'), 'Marriage certificate'),
    (('marriage', 'wedding', 'banns', 'copulation'), 'Marriage'),
    (('death-certificate', 'death certificate'), 'Death certificate'),
    (('newspaper', 'clipping'), 'Newspaper'),
    (('obituary',), 'Obituary'),
    (('burial',), 'Burial'),
    (('death',), 'Death record'),
    (('gravestone', 'headstone', 'grave', 'monument', 'cemetery'), 'Gravestone'),
    (('draft',), 'Draft card'),
    (('passenger', 'transport-list', 'ship'), 'Passenger list'),
    (('naturalization', 'citizenship', 'declaration', 'oath'), 'Citizenship record'),
    (('army', 'military', 'pension', 'service', 'revolutionary', 'enlistment', 'war-memorial', 'rangers'), 'Military record'),
    (('land', 'patent', 'homestead'), 'Land record'),
    (('plat-map', 'map'), 'Map'),
    (('newspaper', 'clipping', 'anniversary'), 'Newspaper'),
    (('will', 'probate'), 'Will'),   # only from the file name or a Record cell that names no other type
    (('school', 'report'), 'School record'),
    (('letter',), 'Letter'),
    (('portrait',), 'Portrait'),
    (('photo', 'family-photo'), 'Photo'),
    (('genealogy', 'family-book', 'book', 'notes', 'marriages', 'records', 'lineage', 'family-group', 'circle', 'history'), 'Book page'),
]
BY_KIND = {'Census': 'Census', 'Gravestone': 'Gravestone', 'Obituary': 'Obituary', 'Portrait': 'Portrait', 'Military': 'Military record',
           'Ship/Migration': 'Passenger list', 'Plat/Historic Map': 'Map', 'Homestead/Place': 'Picture of the place',
           'Emblem/Arms': 'Coat of arms', 'Vital/Church Record': 'Church record', 'Family Photo': 'Photo', 'Transcript': 'Transcript'}

def kind_of(f, rec, k):
    stem = f.rsplit('.', 1)[0].lower()
    parts = stem.split('_')
    token = parts[2] if len(parts) >= 3 and re.match(r'p\d{3}', parts[0]) else stem
    if stem.startswith('standin'): return 'Picture of the place'
    # 19 Dec 2026: a birthday is a photo, not a birth record (Kirsten's 90th birthday read "Birth record · June 1946")
    token, rec = re.sub(r'birthday', 'bday', token), re.sub(r'(?i)birthday', 'bday', rec)
    for hay in (token, rec.lower()):   # the file name's record type first; the sheet's Record text only if it says nothing
        for words, label in KINDS:
            if any(w in hay for w in words): return label
    return BY_KIND.get(k, 'Record')

def people_line(names):
    names = [n for n in dict.fromkeys(names) if n]
    if not names: return ''
    if len(names) == 1: return names[0]
    if len(names) == 2: return names[0] + ' and ' + names[1]
    if len(names) == 3: return names[0] + ', ' + names[1] + ' and ' + names[2]
    return names[0] + ', ' + names[1] + ' and ' + str(len(names) - 2) + ' others'

TYPE_WORDS = r"(?:u\.s\.\s+|federal\s+|danish\s+|norway\s+|norwegian\s+|swedish\s+|canadian\s+|[a-z]+\s+state\s+|state\s+)?(?:census(?:es)?(?:\s+transcription)?|census of [a-z ]+|census card|baptism|birth(?:\s+(?:record|certificate|register))?|marriage(?:\s+(?:record|certificate|register|index|return))?|death(?:\s+(?:record|certificate|registration|index|register))?|burial|obituary|gravestone|headstone|draft(?:\s+registration)?(?:\s+card)?|passenger list)"
def clean_title(t, label, year, place):
    """'1940 census, Lisbon' -> '' (all of it is on the top line); '1930 census: Justin and Mary Berg with Stanley' ->
    'Justin and Mary Berg with Stanley'; 'Death certificate of Tom T. Lee' -> 'Tom T. Lee'."""
    x = t.strip()
    x = re.sub(r"^(?:\d{4}(?:[–-]\d{2,4})?|\d{4}(?:,\s*\d{4})*(?:\s+and\s+\d{4})?)\s+", "", x)
    x = re.sub(r"^" + TYPE_WORDS + r"\b\s*(?:of|for|:|,|–|-)?\s*", "", x, flags=re.I)
    town = place.split(",")[0].strip().lower() if place else ""
    if town:
        x = re.sub(r"(?:,\s*|^)" + re.escape(town) + r"(?:,\s*[A-Z][a-z]+(?:\s[A-Z][a-z]+)?)?$", "", x, flags=re.I).strip()
    x = re.sub(r"^(?:trip photo|photo|picture)\s*:\s*", "", x, flags=re.I)
    if town: x = re.sub(r"^" + re.escape(town) + r"\b[^,:]*[,:]\s*", "", x, flags=re.I)   # the place is on the top line
    x = re.sub(r"^\([^)]*\)\s*(?:of\s+)?", "", x)   # a leftover word in brackets ("(trolovede) of ...")
    x = x.strip(" ,:;–-")
    if year and x.startswith(year): x = x[len(year):].strip(" ,:;–-")
    return x[:1].upper() + x[1:] if x else ""

def guess(label, ids):
    yrs = [PEOPLE.get(i, (None, None)) for i in ids]
    yrs = [y for y in yrs if y[0] or y[1]]
    if not yrs: return None
    b, d = yrs[0]
    if label == 'Gravestone' and d: return d
    if label in ('Portrait', 'Photo') and b: return min(b + 30, d) if d else b + 30
    if b and d: return (b + d) // 2
    return b + 30 if b else d

out_rows, counts = [], {'with place': 0, 'guessed': 0, 'heading from people': 0}
def enrich(item, f, year, k, names, ids_here):
    meta = IMG.get(nfc(f), {})
    label = kind_of(f, meta.get('record', ''), k or '')
    place = PLACE.get(meta.get('place', ''), '')
    item['hk'] = ' · '.join(x for x in (label, str(year or '').strip(), place) if x)
    who = people_line(names)
    own = clean_title(item.get('t') or item.get('title') or '', label, str(year or ''), place)
    # The record's own title names who it is about (a sibling's death index, Halley at a memorial); the list of
    # linked ancestors does not, so the cleaned title wins and the people line is only the fallback.
    item['hh'] = own or who or item.get('t') or item.get('title') or ''
    if not str(year or '').strip():
        g = guess(label, meta.get('ids') or ids_here)
        if g: item['gy'] = g; counts['guessed'] += 1
    counts['with place'] += bool(place); counts['heading from people'] += bool(who)
    out_rows.append((f, item['hh'], item['hk']))

def number_twins(items):
    """Pictures with the same top line and heading (three undated photos of Jenny) get "(1 of 3)" etc."""
    from collections import defaultdict
    groups = defaultdict(list)
    for it in items:
        if it.get('hh'): groups[(it.get('hk'), it['hh'])].append(it)
    for g in groups.values():
        if len(g) > 1:
            for n, it in enumerate(g, 1): it['hh'] = it['hh'] + ' (' + str(n) + ' of ' + str(len(g)) + ')'

def patch_json_array(src, start_token, fn):
    i = src.find(start_token); assert i >= 0, start_token
    a = src.find('[', i); depth = 0; j = a
    while True:
        c = src[j]
        if c == '[': depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0: break
        elif c == '"':
            j += 1
            while src[j] != '"': j += 2 if src[j] == '\\' else 1
        j += 1
    arr = json.loads(src[a:j + 1]); fn(arr)
    return src[:a] + json.dumps(arr, ensure_ascii=False) + src[j + 1:]

for p in pages:
    t = open(p, encoding='utf-8').read()
    if 'const DOCS = ' in t:   # StoryMap
        def sm(arr):
            for d in arr:
                kd = d.get('kd'); yr = kd if kd else d.get('y')
                enrich(d, d.get('f', ''), yr, d.get('k'), [x[0] for x in d.get('pp', [])], [x[1] for x in d.get('pp', []) if len(x) > 1])
            number_twins(arr)
        t = patch_json_array(t, 'const DOCS = ', sm)
        A = "document.getElementById('lightbox-meta').textContent = `${d.k}"
        HK = '((h) => h.split(\' · \').map((x) => \'<span style="display:inline-block">\' + x.replace(/[&<>]/g, (c) => ({ \'&\': \'&amp;\', \'<\': \'&lt;\', \'>\': \'&gt;\' }[c])) + \'</span>\').join(\' · \'))'
        if 'd.hk ?' not in t:
            assert t.count(A) == 1, 'storymap meta line'
            t = t.replace(A, "document.getElementById('lightbox-meta')[d.hk ? 'innerHTML' : 'textContent'] = d.hk ? %s(d.hk) + (d.sh ? ' · Shared by family' : '') : `${d.k}" % HK, 1)
        B = "document.getElementById('lightbox-title').textContent = d.t;"
        if B in t: t = t.replace(B, "document.getElementById('lightbox-title').textContent = d.hh || d.t;", 1)
        t = t.replace("const yr = (i) => { const d = typeof i === 'number' ? DOCS[i] : i; const y = d && parseInt(d.y, 10); return Number.isFinite(y) ? y : 99999; };",
                      "const yr = (i) => { const d = typeof i === 'number' ? DOCS[i] : i; const y = d && parseInt(d.y, 10); return Number.isFinite(y) ? y : (d && d.gy) || 99999; };")
    elif 'const ANCESTORS = ' in t:   # Wheel
        def ancestors_fix(src):
            i = src.find('const ANCESTORS = '); a = src.find('{', i)
            dec = json.JSONDecoder(); obj, end = dec.raw_decode(src, a)
            for k, person in obj.items():
                if not isinstance(person, dict): continue
                nm = person.get('name', ''); pid = person.get('id', '')
                for im in person.get('images', []) or []:
                    f = im.get('f') or str(im.get('url', '')).split('/')[-1]
                    enrich(im, f, im.get('kd') if im.get('kd') else im.get('year'), im.get('type'), [x[0] for x in im.get('pp', [])] or [nm], [x[1] for x in im.get('pp', []) if len(x) > 1] or [pid])
                number_twins(person.get('images', []) or [])
            return src[:a] + json.dumps(obj, ensure_ascii=False) + src[end:]
        t = ancestors_fix(t)
        i = t.find('const SRC = '); a = t.find('{', i)
        obj, end = json.JSONDecoder().raw_decode(t, a)
        for im in obj.values():
            enrich(im, im.get('f', ''), im.get('kd') if im.get('kd') else im.get('year'), im.get('type'), [x[0] for x in im.get('pp', [])], [x[1] for x in im.get('pp', []) if len(x) > 1])
        t = t[:a] + json.dumps(obj, ensure_ascii=False) + t[end:]
        A = "document.getElementById('lb-title').textContent = item.title;"
        if A in t: t = t.replace(A, "document.getElementById('lb-title').textContent = item.hh || item.title;", 1)
        HK = '((h) => h.split(\' · \').map((x) => \'<span style="display:inline-block">\' + x.replace(/[&<>]/g, (c) => ({ \'&\': \'&amp;\', \'<\': \'&lt;\', \'>\': \'&gt;\' }[c])) + \'</span>\').join(\' · \'))'
        B = "document.getElementById('lb-type').textContent = (item.type || 'Archival Record')"
        if 'item.hk ?' not in t:
            assert t.count(B) == 1, 'wheel type line'
            t = t.replace(B, "document.getElementById('lb-type')[item.hk ? 'innerHTML' : 'textContent'] = item.hk ? %s(item.hk) + (item.shared ? ' · Shared by family' : '') : (item.type || 'Archival Record')" % HK, 1)
        t = t.replace("const yr = (im) => { const y = parseInt(im.year, 10); return Number.isFinite(y) ? y : 99999; };",
                      "const yr = (im) => { const y = parseInt(im.year, 10); return Number.isFinite(y) ? y : im.gy || 99999; };")
    else:
        sys.exit('doc_headings.py: not a StoryMap or Wheel page: ' + p)
    open(p, 'w', encoding='utf-8').write(t); print('ok', p)

print(len(out_rows), 'pictures;', counts)
if report:
    seen = {}
    for f, hh, hk in out_rows: seen.setdefault(f, (hh, hk))
    with open(report, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['File name', 'Display title', 'Top line'])
        for f, (hh, hk) in sorted(seen.items()): w.writerow([f, hh, hk])
