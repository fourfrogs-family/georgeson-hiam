#!/usr/bin/env python3
"""Places pages (trial): one page per town, built from the master sheet.

Run from the folder that holds sheet_tabs.json and site/ (the same layout as tools/build_calendar.py):
    python3 site/tools/build_places.py            -> site/places-trial.html
    python3 site/tools/build_places.py --out site/places.html   (when Halley says "live")

One HTML file holds every town. places-trial.html opens on the list of all places;
places-trial.html?p=CHICAGO opens one town. The page's head and header are copied from
site/calendar.html, so tab icon, noindex, preview, brand lines and the shared header match.

Privacy: events with "Share publicly? = No" or "Includes a living person? = Yes" are left out,
the same filter as the Calendar. Names link to the Wheel only for people on the Wheel who are not private.
Pictures: only files that exist in site/ are shown (same names as the Images tab).
"""
import json, re, os, sys, html

OUT = 'site/places-trial.html'
if '--out' in sys.argv:
    OUT = sys.argv[sys.argv.index('--out') + 1]

tabs = json.load(open('sheet_tabs.json'))
def table(name):
    t = tabs[name]; h = t[0]
    return [dict(zip(h, r + [''] * (len(h) - len(r)))) for r in t[1:] if any(r)]
PL = {r['Place ID']: r for r in table('Places') if r.get('Place ID')}
EV = table('Events')
IM = table('Images')
WW = table('Where & When')
MG = table('Migrations')

wheel = open('site/wheel.html', encoding='utf-8').read()
A = json.loads(re.search(r'const ANCESTORS = (\{.*?\});\n', wheel, flags=re.S).group(1))
ONWHEEL = {v['pid'] for v in A.values() if not v.get('private')}

BR = {'Hiam': 'hiam', 'Georgeson': 'georgeson', 'Berg': 'berg', 'Rosenow': 'rosenow'}
def branch(s): return BR.get((s or '').split(' ')[0], '')
MN = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

STATES = ["New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Rhode Island", "South Carolina",
          "South Dakota", "West Virginia", "Dakota Territory", "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
          "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky",
          "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska",
          "Nevada", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
          "Wisconsin", "Wyoming"]

def place_name(pid):
    """Town name with its state (U.S.) or country (elsewhere), as the Calendar writes it."""
    p = PL.get(pid, {}); raw = (p.get('Place (as used)') or pid).strip()
    name = re.sub(r'\s*\([^)]*\)', '', raw).strip(' ,')
    name = re.split(r'\s+/\s+', name)[0].replace('Twp.', 'Township').replace('Co.', 'County').strip(' ,')
    c = (p.get('Country today') or '').strip()
    if c in ('United States', 'USA'):
        blob = (p.get('Modern name / area') or '') + ' ' + raw
        st = next((x for x in STATES if re.search(r'\b' + x + r'\b', blob)), '')
        if st and st.lower() not in name.lower(): name += ', ' + st
    elif c and c.lower() not in name.lower():
        name += ', ' + c
    return name

def area_line(pid):
    p = PL.get(pid, {}); m = (p.get('Modern name / area') or '').strip()
    return m if m and m.lower() not in place_name(pid).lower() else ''

def pids(r): return [x.strip() for x in re.split(r'[,;]', r.get('Person ID(s)', '')) if x.strip()]

def people(r):
    names = [n.strip() for n in re.split(r'\s*&\s*', r.get('Person(s)', '')) if n.strip()]
    ids = pids(r)
    if len(names) == len(ids):
        return [[n, i if i in ONWHEEL else ''] for n, i in zip(names, ids)]
    return [[r.get('Person(s)', ''), ids[0] if len(ids) == 1 and ids[0] in ONWHEEL else '']]

# Plain sentences, the same spirit as the home page's "On this day" (rules §10). {w} = the people.
SAY = {
    'Birth': '{w} was born', 'Baptism': '{w} was baptized', 'Christening': '{w} was baptized',
    'Marriage': '{w} married', 'Engagement': '{w} were engaged', 'Death': '{w} died', 'Burial': '{w} was buried',
    'Cremation': '{w} was cremated', 'Emigration': '{w} came to America', 'Immigration': '{w} arrived in America',
    'Naturalization': '{w} became a U.S. citizen', 'Declaration of intention': '{w} took the first step toward citizenship',
    'Confirmation': '{w} was confirmed', 'Divorce': '{w} divorced', 'Census': '{w} appeared in the census',
    'Residence': '{w} lived here', 'Military': '{w} served in the military', 'Land': '{w} got land here',
}
PAIR = {'Burial': 'Death', 'Baptism': 'Birth'}   # shown on the line of the event they follow, like the Calendar

events_by = {}
for r in EV:
    pid = r.get('Place ID', '').strip()
    if not pid or r.get('Share publicly?') == 'No' or r.get('Includes a living person?') == 'Yes': continue
    if not r.get('Year', '').isdigit(): continue
    events_by.setdefault(pid, []).append(r)

def build_events(rows):
    out = []; used = set()
    rows = sorted(rows, key=lambda r: (int(r['Year']), int(r['Month']) if r['Month'].isdigit() else 0, int(r['Day']) if r['Day'].isdigit() else 0))
    for i, r in enumerate(rows):
        if id(r) in used: continue
        ev = r['Event'].strip()
        e = {'y': int(r['Year']), 'm': int(r['Month']) if r['Month'].isdigit() else 0, 'd': int(r['Day']) if r['Day'].isdigit() else 0,
             'e': ev, 'p': people(r), 'b': branch(r.get('Grandparent branch', '')), 'k': SAY.get(ev, '')}
        if not e['k']: e['k'] = '{w}: ' + ev.lower()
        # a burial (or baptism) of the same people at the same place joins the line it follows
        for o in rows[i + 1:]:
            if id(o) in used: continue
            if PAIR.get(o['Event']) == ev and pids(o) == pids(r) and o['Year'].isdigit() and int(o['Year']) - e['y'] <= 1:
                e['n'] = ('buried ' if o['Event'] == 'Burial' else 'baptized ') + (f"{int(o['Day'])} {MN[int(o['Month'])]}" if o['Day'].isdigit() and o['Month'].isdigit() else o['Year'])
                used.add(id(o)); break
        used.add(id(r)); out.append(e)
    return out

# documents: the pictures the Wheel already shows (wheel.html SRC, so the Wheel's privacy checks carry over),
# placed by the Images tab's Place ID for that file
SRC = json.loads(re.search(r'const SRC = (\{.*?\});\n', wheel, flags=re.S).group(1))
PLACE_OF = {r.get('File name', '').strip(): r.get('Place ID', '').strip() for r in IM if r.get('File name')}
PHOTO = {'Portrait', 'Family Photo', 'Photo', 'Gravestone', 'Headstone'}
docs_by = {}; seen = set()
for k, d in SRC.items():
    f = d.get('f', ''); pid = PLACE_OF.get(f, '')
    if not pid or f in seen or not os.path.exists('site/' + f): continue
    seen.add(f)
    who = next((x[1] for x in d.get('pp', []) if x[1] in ONWHEEL), '')
    docs_by.setdefault(pid, []).append({'f': f, 't': d.get('title') or f, 'y': str(d.get('year') or ''),
                                        'k': 'photo' if d.get('type') in PHOTO else 'doc', 'w': who})

eras_by = {}
for r in WW:
    pid = r.get('Place ID', '').strip()
    if pid: eras_by.setdefault(pid, []).append({'y': r.get('Era / Years', ''), 't': r.get('Map_Popup_Hook') or r.get('Key Ancestors Living There', ''),
                                                 'b': branch(r.get('Grandparent branch', '')), 's': int(r['Start year']) if r.get('Start year', '').isdigit() else 0})

moves_from, moves_to = {}, {}
for r in MG:
    f, t = r.get('From (place ID)', '').strip(), r.get('To (place ID)', '').strip()
    if f and t and f != t:
        moves_from.setdefault(t, set()).add(f); moves_to.setdefault(f, set()).add(t)

PLACES = {}
for pid in sorted(set(events_by) | set(docs_by) | set(eras_by)):
    if pid not in PL: continue
    evs = build_events(events_by.get(pid, []))
    docs = sorted(docs_by.get(pid, []), key=lambda d: d['y'] if d['y'][:4].isdigit() else '9999')
    eras = sorted(eras_by.get(pid, []), key=lambda e: e['s'])
    if not evs and not docs and not eras: continue
    brs = sorted({e['b'] for e in evs + eras if e['b']})
    years = [e['y'] for e in evs] + [e['s'] for e in eras if e['s']] + [int(r['End year']) for r in WW if r.get('Place ID','').strip() == pid and r.get('End year','').isdigit()]
    PLACES[pid] = {'n': place_name(pid), 'a': area_line(pid), 'lat': PL[pid].get('Latitude', ''), 'lng': PL[pid].get('Longitude', ''),
                   'br': brs, 'yr': [min(years), max(years)] if years else [], 'ev': evs, 'docs': docs, 'eras': eras,
                   'from': sorted(x for x in moves_from.get(pid, ()) if x in PL), 'to': sorted(x for x in moves_to.get(pid, ()) if x in PL)}
NAMES = {pid: place_name(pid) for pid in PL}
print(len(PLACES), 'places;', sum(len(p['ev']) for p in PLACES.values()), 'event lines;', sum(len(p['docs']) for p in PLACES.values()), 'pictures')

# ---------- page: head and header from the Calendar ----------
cal = open('site/calendar.html', encoding='utf-8').read()
head_end = cal.index('<div class="bar">')
top = cal[:head_end]
top = top.replace('<title>Family Calendar</title>', '<title>Places</title>')
top = top.replace('calendar.html"', 'places-trial.html"')
top = re.sub(r'<span class="site-tab is-current" aria-current="page">Calendar</span>', '<a href="calendar.html" class="site-tab">Calendar</a>', top)
assert '<title>Places</title>' in top and 'is-current' not in top.split('<header', 1)[1], 'calendar header changed; check the template'

CSS = r'''<style id="places-css">
main.pl{display:block;min-width:0;max-width:1080px;margin:0 auto;padding:24px 24px 56px}
.pl h1{margin:0;font:700 44px/1.1 "Playfair Display",Georgia,serif;color:#1E2421}
.pl h2{margin:0 0 10px;font:700 22px "Playfair Display",Georgia,serif;color:#1E2421}
.pl .eyebrow{font:600 13px Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#545E58}
.pl .ptop{display:flex;gap:28px;align-items:stretch;margin-bottom:28px}
.pl .ptop .t{flex:1;display:flex;flex-direction:column;justify-content:center;gap:8px;min-width:0}
.pl .chips{display:flex;flex-wrap:wrap;gap:8px}
.pl .chip{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 12px;border:1px solid #E2DDD3;border-radius:999px;background:#fff;font:500 14px Inter,sans-serif;color:#1E2421}
.pl .chip i{width:9px;height:9px;border-radius:50%;background:var(--c)}
.pl .btn{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid #E2DDD3;border-radius:10px;background:#fff;font:500 15px Inter,sans-serif;color:#1E2421;text-decoration:none}
.pl .mini{width:300px;height:200px;flex:none;border-radius:14px;overflow:hidden;border:1px solid #E2DDD3;background:#D7E3E6}
.pl .mini .leaflet-control-attribution{font-size:10px}
.pl section{margin-bottom:30px}
.pl .eras{display:flex;gap:16px;flex-wrap:wrap}
.pl .era{flex:1 1 300px;min-width:0;padding:16px 18px;border-radius:14px;background:#fff;border:1px solid #E2DDD3;border-top:4px solid var(--c)}
.pl .era .y{font:600 13px Inter,sans-serif;color:#545E58}.pl .era p{margin:6px 0 0;font:400 16px/1.55 Inter,sans-serif;color:#1E2421}
.pl .two{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:32px}
.pl .row{display:grid;grid-template-columns:64px 1fr;gap:12px;padding:11px 0;border-bottom:1px solid #E2DDD3}
.pl .row .y{font:700 18px "Playfair Display",Georgia,serif;color:#1E2421}
.pl .row .s{font:400 16px/1.45 Inter,sans-serif;color:#1E2421}
.pl .row .s a{color:inherit;text-decoration:underline;text-decoration-color:#C9C2B4;text-underline-offset:3px}
.pl .row .m{display:flex;gap:8px;align-items:center;margin-top:3px;font:500 13px Inter,sans-serif;color:#545E58}
.pl .row .m i{width:8px;height:8px;border-radius:50%;background:var(--c)}
.pl .docs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.pl .doc{text-decoration:none;color:#1E2421;font:500 13px/1.35 Inter,sans-serif}
.pl .doc img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;object-position:top;border-radius:10px;border:1px solid #E2DDD3;background:#F2EEE6;margin-bottom:6px}
.pl .more{display:inline-block;margin-top:10px;font:600 15px Inter,sans-serif}
.pl .links{font:400 16px/1.7 Inter,sans-serif;color:#1E2421}
.pl .idx a{display:flex;align-items:center;gap:12px;padding:14px 0;border-bottom:1px solid #E2DDD3;text-decoration:none;color:#1E2421}
.pl .idx .n{font:700 18px "Playfair Display",Georgia,serif}.pl .idx .sub{font:500 13px Inter,sans-serif;color:#545E58}
.pl .idx .c{margin-left:auto;font:600 14px Inter,sans-serif;color:#545E58;white-space:nowrap}
.pl .idx i{width:10px;height:10px;border-radius:50%;background:var(--c);flex:none}
.pl .empty{font:400 16px Inter,sans-serif;color:#545E58;padding:16px 0}
.plbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.plbar .search{display:flex;align-items:center;gap:8px;height:40px;width:300px;max-width:100%;margin-left:auto;padding:0 12px;border:1px solid #E2DDD3;border-radius:10px;background:#fff}
.plbar .search input{border:0;outline:0;font:400 15px Inter,sans-serif;width:100%;background:transparent}
@media (max-width:760px){
  main.pl{padding:18px 16px 40px}.pl h1{font-size:34px}.pl .ptop{flex-direction:column;gap:12px}.pl .mini{width:100%;height:160px}
  .pl .two{grid-template-columns:minmax(0,1fr)}.pl .row{grid-template-columns:52px 1fr}.pl .row .y{font-size:16px}
  .pl .docs{display:flex;overflow-x:auto;gap:12px;margin-right:-16px}.pl .doc{flex:0 0 140px}
  .plbar .search{width:100%;margin-left:0;order:-1}
}
</style>
'''
BAR = '''<div class="bar plbar"><a class="segb" id="all-places" href="places-trial.html">All places</a>
<label class="search"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#545E58" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4-4"/></svg>
<span class="sr-only" style="position:absolute;left:-9999px">Search</span><input id="pl-q" type="search" placeholder="Search name, place, country…" autocomplete="off"></label></div>
<main class="pl" id="pl"></main>
'''
JS = r'''<script>
const PLACES = __PLACES__;
const NAMES = __NAMES__;
const BR = { georgeson:['Georgeson','#3B5B8C'], rosenow:['Rosenow','#7A3E5C'], hiam:['Hiam','#2E5E4E'], berg:['Berg','#8C5A2B'] };
const MN = ['','January','February','March','April','May','June','July','August','September','October','November','December'];
const esc = (t) => String(t == null ? '' : t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const state = { sel: new Set(), q: '' };
const shown = (b) => !state.sel.size || !b || state.sel.has(b);
const col = (b) => (BR[b] || ['', '#545E58'])[1];
const plink = (id) => PLACES[id] ? `<a href="places-trial.html?p=${encodeURIComponent(id)}">${esc(NAMES[id] || id)}</a>` : esc(NAMES[id] || id);
function who(p) { return p.map((x) => x[1] ? `<a href="wheel.html?person=${esc(x[1])}" title="Open on the Wheel">${esc(x[0])}</a>` : esc(x[0])).join(' and '); }
function count(n, one, many) { return n + ' ' + (n === 1 ? one : many); }
function picWords(d) { const ph = d.filter((x) => x.k === 'photo').length, dc = d.length - ph;
  if (!dc) return count(ph, 'photo', 'photos'); if (!ph) return count(dc, 'document', 'documents');
  return count(ph, 'photo', 'photos') + ' and ' + count(dc, 'document', 'documents'); }
function renderPills() {
  const all = !state.sel.size;
  let h = `<button class="pill all ${all ? 'on' : ''}" data-b=""><span>All<span class="pl-long">&nbsp;branches</span></span></button> `;
  Object.keys(BR).forEach((k) => { const on = all || state.sel.has(k); h += `<button class="pill ${on ? 'on' : ''}" style="--c:${BR[k][1]}" data-b="${k}"><span class="dot"></span>${BR[k][0]}</button> `; });
  const box = document.getElementById('pills'); box.innerHTML = h;
  box.querySelectorAll('.pill').forEach((b) => b.addEventListener('click', () => {
    const k = b.dataset.b;
    if (!k) state.sel = new Set(); else if (!state.sel.size) state.sel = new Set([k]);
    else { if (state.sel.has(k)) state.sel.delete(k); else state.sel.add(k); if (state.sel.size === Object.keys(BR).length) state.sel = new Set(); }
    render();
  }));
}
function renderIndex() {
  const q = state.q.trim().toLowerCase();
  let list = Object.entries(PLACES).filter(([id, p]) => (!state.sel.size || p.br.some((b) => state.sel.has(b))));
  if (q) list = list.filter(([id, p]) => (p.n + ' ' + p.a).toLowerCase().includes(q) || p.ev.some((e) => e.p.some((x) => x[0].toLowerCase().includes(q))));
  list.sort((a, b) => b[1].ev.length - a[1].ev.length || a[1].n.localeCompare(b[1].n));
  const rows = list.map(([id, p]) => `<a href="places-trial.html?p=${encodeURIComponent(id)}"><i style="--c:${col(p.br[0])}"></i><span><span class="n">${esc(p.n)}</span><br><span class="sub">${p.br.map((b) => BR[b][0]).join(' · ')}${p.yr.length ? ' · ' + p.yr[0] + (p.yr[1] !== p.yr[0] ? '–' + p.yr[1] : '') : ''}</span></span><span class="c">${p.ev.length ? count(p.ev.length, 'event', 'events') : picWords(p.docs)} &rsaquo;</span></a>`).join('');
  document.getElementById('pl').innerHTML = `<h1 style="margin-bottom:6px">Places</h1><div class="idx">${rows || '<p class="empty">No place matches that search.</p>'}</div>`;
}
function renderPlace(id) {
  const p = PLACES[id];
  if (!p) { document.getElementById('pl').innerHTML = `<p class="empty">That place isn't in the archive yet. <a href="places-trial.html">See all places</a></p>`; return; }
  document.title = p.n + ' · Places';
  const yr = p.yr.length ? p.yr[0] + (p.yr[1] !== p.yr[0] ? '–' + p.yr[1] : '') : '';
  const chips = p.br.map((b) => `<span class="chip"><i style="--c:${col(b)}"></i>${BR[b][0]}</span>`).join('') + (yr ? `<span class="chip" style="border-style:dashed">${yr}</span>` : '');
  const mini = (p.lat && p.lng) ? `<div class="mini" id="pl-map" role="img" aria-label="Map showing ${esc(p.n)}"></div>` : '';
  const eras = p.eras.filter((e) => shown(e.b)).map((e) => `<div class="era" style="--c:${col(e.b)}"><div class="y">${esc(e.y)}</div><p>${esc(e.t)}</p></div>`).join('');
  const evs = p.ev.filter((e) => shown(e.b)); let last = null;
  const rows = evs.map((e) => { const y = e.y !== last ? e.y : ''; last = e.y;
    const when = e.d && e.m ? e.d + ' ' + MN[e.m] : (e.m ? MN[e.m] : '');
    const meta = [BR[e.b] ? BR[e.b][0] : '', when, e.n || ''].filter(Boolean).join(' · ');
    return `<div class="row"><div class="y">${y}</div><div><div class="s">${e.k.replace('{w}', who(e.p))}</div>${meta ? `<div class="m"><i style="--c:${col(e.b)}"></i>${esc(meta)}</div>` : ''}</div></div>`; }).join('');
  const show = p.docs.slice(0, 6);
  const docs = show.map((d) => `<a class="doc" href="${d.w ? 'wheel.html?person=' + encodeURIComponent(d.w) : esc(d.f)}"><img loading="lazy" alt="" src="${esc(d.f)}">${esc(d.t)}</a>`).join('');
  const links = [p.from.length ? 'Came from ' + p.from.map(plink).join(', ') + '.' : '', p.to.length ? 'Went on to ' + p.to.map(plink).join(', ') + '.' : ''].filter(Boolean).join('<br>');
  document.getElementById('pl').innerHTML = `
    <div class="ptop"><div class="t">${p.a ? `<div class="eyebrow">${esc(p.a)}</div>` : ''}<h1>${esc(p.n)}</h1><div class="chips">${chips}</div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:6px"><a class="btn" href="storymap.html">See it on the StoryMap</a></div></div>${mini}</div>
    ${eras ? `<section><h2>Who lived here</h2><div class="eras">${eras}</div></section>` : ''}
    <div class="two"><section><h2>What happened here</h2>${rows ? `<div style="border-top:1px solid #E2DDD3">${rows}</div>` : '<p class="empty">No dated events here yet.</p>'}</section>
    <div>${p.docs.length ? `<section><h2>${picWords(p.docs)} from here</h2><div class="docs">${docs}</div>${p.docs.length > 6 ? `<span class="more">and ${p.docs.length - 6} more on the people's Wheel pages</span>` : ''}</section>` : ''}
    ${links ? `<section><h2>Came from, went on to</h2><div class="links">${links}</div></section>` : ''}</div></div>`;
  if (mini && window.L) {
    const ll = [+p.lat, +p.lng];
    const m = L.map('pl-map', { zoomControl:false, attributionControl:true, dragging:false, scrollWheelZoom:false, doubleClickZoom:false, boxZoom:false, keyboard:false, touchZoom:false, tap:false }).setView(ll, 8);
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', { attribution:'Esri', maxZoom:16 }).addTo(m);
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}', { maxZoom:16 }).addTo(m);
    L.circleMarker(ll, { radius:9, color:'#fff', weight:3, fillColor:col(p.br[0]), fillOpacity:1 }).addTo(m);
  }
}
function render() {
  renderPills();
  const id = new URLSearchParams(location.search).get('p');
  document.getElementById('all-places').style.display = id ? '' : 'none';
  if (id) renderPlace(id.toUpperCase()); else renderIndex();
}
document.getElementById('pl-q').addEventListener('input', (e) => {
  state.q = e.target.value;
  if (new URLSearchParams(location.search).get('p')) { history.replaceState(null, '', 'places-trial.html'); }
  render();
});
render();
</script>
'''
LEAF = '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />\n<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>\n'
page = top.replace('</head>', LEAF + CSS + '</head>', 1) + BAR + JS.replace('__PLACES__', json.dumps(PLACES, ensure_ascii=False, separators=(',', ':'))).replace('__NAMES__', json.dumps(NAMES, ensure_ascii=False, separators=(',', ':'))) + '</body>\n</html>\n'
if '--out' not in sys.argv:
    page = page.replace('places-trial.html', 'places-trial.html')  # trial name kept everywhere
else:
    page = page.replace('places-trial.html', os.path.basename(OUT))
open(OUT, 'w', encoding='utf-8').write(page)
print('wrote', OUT, len(page), 'bytes')
