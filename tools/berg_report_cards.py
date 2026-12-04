"""Grandma Peggy's (P007 Margaret Ann Berg) 14 report cards on the site (Berg photos chat handoff, 3 Dec 2026).

usage: python3 tools/berg_report_cards.py SHEET_EXPORT [site folder, default .]
SHEET_EXPORT is the Master Sheet saved as text (## Sheet name: X blocks of CSV), read only.

- Wheel: one SRC record per card from the Images tab (Display title / caption / source line),
  added to Margaret's page. Undated cards get gy (the year the card's own form date points to),
  so they sit in date order. Shown type is "School record" (the sheet's Visual_Type says
  Vital/Church Record, which reads wrong under a report card).
- StoryMap: the Berg stops Manchester 1946, Fargo about 1947-53 and Lisbon 1956-59 from
  Where & When (rows 67, 64, 68) appended to ALL_ERAS and put on the Berg and Zbytovsky line
  stories between Waterloo and Coon Rapids; Coon Rapids now "about 1960-1980" (row 57).
  Cards marked Include-Solid become StoryMap documents pinned by coordinates; grades 8 and 9
  (Hold-Exclude, no place) stay off the map.
- The Calendar reads the Events tab only, which these cards don't change.
Safe to run again: skips what is already there."""
import sys, os, re, json, csv, io

exp = sys.argv[1]
site = sys.argv[2] if len(sys.argv) > 2 else '.'

def tabs(path):
    t = open(path, encoding='utf-8').read()
    parts = re.split(r'^## Sheet name: (.*)$', t, flags=re.M)
    return {parts[i].strip(): list(csv.reader(io.StringIO(parts[i + 1].strip('\n')))) for i in range(1, len(parts), 2)}

T = tabs(exp)
H = T['Images'][0]
CARDS = [dict(zip(H, r + [''] * (len(H) - len(r)))) for r in T['Images'][1:] if r and r[0].startswith('P007_Berg_report-card-')]
assert len(CARDS) == 14, len(CARDS)
WW = T['Where & When']; WH = WW[0]
ww = {r[8]: dict(zip(WH, r)) for r in WW[1:] if r and 'Berg' in r[6]}

PLACE = {'MANCHESTER_IA': 'Manchester, Iowa', 'FARGO': 'Fargo, North Dakota', 'LISBON_ND': 'Lisbon, North Dakota'}
GUESS = {'grade-1': 1947, 'grade-3': 1949, 'grade-6': 1952}   # from the sheet's Record notes (form dates)

def short(c):
    f = c['File name']
    m = re.search(r'kindergarten-p(\d)', f)
    if m: return f'Kindergarten report, page {m.group(1)} of 4'
    g = re.search(r'grade-(\d+)_', f).group(1)
    school = {'1': 'Franklin School', '3': 'Franklin School', '4': 'Franklin School', '5': 'Benjamin Franklin School',
              '6': 'Benjamin Franklin School', '10': 'Lisbon High School', '11': 'Lisbon High School', '12': 'Lisbon High School'}.get(g)
    head = 'First-grade progress letter' if g == '1' else ('Freshman grade card' if g == '9' else f'Grade {g} report card')
    return head + (', ' + school if school else '')

def year_show(y):
    return '' if y == 'year-unknown' else y.replace('-', '–')

def gkey(c):
    m = re.search(r'report-card-(grade-\d+|kindergarten)', c['File name']); return m.group(1)

def topline(c):
    return ' · '.join(x for x in ['Report card', year_show(c['Year']), PLACE.get(c['Place ID'], '')] if x)

def drive_id(c):
    m = re.search(r'/d/([^/]+)', c['Drive link']); return m.group(1) if m else ''

# ---------- Wheel ----------
wp = os.path.join(site, 'wheel.html'); w = open(wp, encoding='utf-8').read()
mS = re.search(r'const SRC = (\{.*?\});\n', w, flags=re.S); SRC = json.loads(mS.group(1))
mA = re.search(r'const ANCESTORS = (\{.*?\});\n', w, flags=re.S); A = json.loads(mA.group(1))
peg = [v for v in A.values() if v.get('pid') == 'P007'][0]
have = {v.get('f'): k for k, v in SRC.items()}
n = max(int(k[1:]) for k in SRC)
added_w = 0
for c in CARDS:
    if c['File name'] in have: continue
    n += 1; k = f's{n}'
    rec = {'id': drive_id(c), 'title': c['Display title'], 'year': year_show(c['Year']), 'caption': c['Display caption'],
           'citation': c['Citation'], 'type': 'School record', 'f': c['File name'], 'sx': c['Display source line'], 'kd': '',
           'pp': [['Margaret Ann Berg', 'P007']], 'hh': short(c), 'hk': topline(c)}
    gk = gkey(c)
    if gk in GUESS: rec['gy'] = GUESS[gk]
    SRC[k] = rec; peg['src'].append(k); added_w += 1
w = w[:mS.start(1)] + json.dumps(SRC, ensure_ascii=False) + w[mS.end(1):]
mA = re.search(r'const ANCESTORS = (\{.*?\});\n', w, flags=re.S)
w = w[:mA.start(1)] + json.dumps(A, ensure_ascii=False) + w[mA.end(1):]
open(wp, 'w', encoding='utf-8').write(w)

# ---------- StoryMap ----------
sp = os.path.join(site, 'storymap.html'); s = open(sp, encoding='utf-8').read()
BRIDGE = {
    'MANCHESTER_IA': 'In 1946 the family paused in Manchester, Iowa, on the way north from Waterloo.',
    'FARGO': 'By the next school year the Bergs were back in North Dakota, in Fargo.',
    'LISBON_ND': 'In the mid-1950s the family moved to Lisbon, North Dakota, where Margaret finished high school.',
}
def era_js(pid):
    r = ww[pid]
    lat, lng = float(r['Latitude']), float(r['Longitude'])
    q = lambda t: "'" + t.replace('\\', '\\\\').replace("'", '’') + "'"
    return (f"      {{ branch: 'berg', era: {q(r['Era / Years'])}, loc: {q(r['Location'])}, anc: {q(r['Key Ancestors Living There'])}, "
            f"lines: {q(r['Family lines'])}, s: {int(r['Start year'])}, e: {int(r['End year'])}, lat: {lat}, lng: {lng},\n"
            f"        bridge: {q(BRIDGE[pid])},\n        hook: {q(r['Map_Popup_Hook'])} }},\n")
end = s.index('\n    ];', s.index('const ALL_ERAS = ['))
body = s[s.index('const ALL_ERAS = ['):end]
idx0 = len(re.findall(r"^\s*\{ branch: '", body, flags=re.M))
new = {}
add = ''
for i, pid in enumerate(['MANCHESTER_IA', 'FARGO', 'LISBON_ND']):
    loc = ww[pid]['Location']
    if f"loc: '{loc}'" in body: continue
    new[pid] = idx0 + len(new); add += era_js(pid)
if add:
    pre = s[:end].rstrip()
    if not pre.endswith(','): pre += ','
    s = pre + '\n      // BERG, added from Where & When rows 67, 64, 68 (tools/berg_report_cards.py)\n' + add.rstrip('\n').rstrip(',') + ',' + s[end:]
# Coon Rapids per row 57
s = s.replace("era: '1956–1980', loc: 'Coon Rapids, Anoka Co., Minnesota', anc: 'Elmo & Emily Berg', lines: 'Berg; Zbytovsky', s: 1956,",
              "era: 'about 1960–1980', loc: 'Coon Rapids, Anoka Co., Minnesota', anc: 'Elmo & Emily Berg', lines: 'Berg; Zbytovsky', s: 1960,")
# routes
mR = re.search(r'const ROUTES = (\{.*?\});\n', s, flags=re.S); R = json.loads(mR.group(1))
body = s[s.index('const ALL_ERAS = ['):s.index('\n    ];', s.index('const ALL_ERAS = ['))]
starts = [m.start() for m in re.finditer(r"^\s*\{ branch: '", body, flags=re.M)]
def gi(loc): p = body.index(f"loc: '{loc}'"); return max(i for i, st in enumerate(starts) if st < p)
G = {pid: gi(ww[pid]['Location']) for pid in ['MANCHESTER_IA', 'FARGO', 'LISBON_ND']}
gW, gC = gi('Waterloo, Black Hawk Co., Iowa'), gi('Coon Rapids, Anoka Co., Minnesota')
for key, solid in (('berg|Berg', True), ('berg|Zbytovsky', False)):
    rt = R[key]
    if any(st['g'] == G['FARGO'] for st in rt): continue
    pos = [i for i, st in enumerate(rt) if st['g'] == gC][0]
    assert rt[pos]['f'] == gW, (key, rt[pos])
    ins = [{'g': G['MANCHESTER_IA'], 'y': 1946, 'f': gW, 'solid': solid},
           {'g': G['FARGO'], 'y': 1947, 'f': G['MANCHESTER_IA'], 'solid': solid},
           {'g': G['LISBON_ND'], 'y': 1956, 'f': G['FARGO'], 'solid': solid}]
    rt[pos] = {'g': gC, 'y': 1960, 'f': G['LISBON_ND'], 'solid': rt[pos]['solid']}
    rt[pos:pos] = ins
s = s[:mR.start(1)] + json.dumps(R, ensure_ascii=False, separators=(',', ':')) + s[mR.end(1):]
# documents
mD = re.search(r'const DOCS = (\[.*?\]);\n', s, flags=re.S); D = json.loads(mD.group(1))
haveD = {d['f'] for d in D}
added_d = 0
for c in CARDS:
    if c['Map_Status'] != 'Include-Solid' or c['File name'] in haveD: continue
    y = re.match(r'\d{4}', c['Year'])
    d = {'u': c['File name'], 'f': c['File name'], 't': c['Display title'], 'y': int(y.group()) if y else None,
         'c': c['StoryMap_Caption'] or c['Display caption'], 's': c['Citation'], 'k': 'School record', 'h': False, 'b': ['berg'],
         'n': ['Margaret Ann Berg'], 'l': 'berg margaret ann berg report card school ' + c['File name'].lower(),
         'w': [PLACE[c['Place ID']].split(',')[0].lower()], 'la': float(c['Latitude']), 'lo': float(c['Longitude']),
         'z': 1, 'lk': ['berg|Berg'], 'sx': c['Display source line'], 'kd': '', 'pp': [['Margaret Ann Berg', 'P007']],
         'hh': short(c), 'hk': topline(c)}
    if d['y'] is None: del d['y']; d['gy'] = GUESS[gkey(c)]
    D.append(d); added_d += 1
s = s[:mD.start(1)] + json.dumps(D, ensure_ascii=False) + s[mD.end(1):]
open(sp, 'w', encoding='utf-8').write(s)
print(f'wheel: {added_w} records on P007; storymap: stops {G}, {added_d} documents')
