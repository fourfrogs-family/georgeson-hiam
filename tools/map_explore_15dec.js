#!/usr/bin/env node
/* "What would you like to explore?" layers for the Map of moves (Halley, 15 Dec 2026). Same file in all three archives.
   Writes map-explore-data.js: point layers (Stories, Birthplaces, Weddings, Graves, History, and the "More ways to
   explore" ones) that the shared engine's map-layers.js (v1.8.0+) shows as switches above the map. Every layer is built
   from what this archive already publishes, so nothing new about anyone is claimed:
     Stories         storymap.html FAMILY_LORE (the stories already pinned on a branch's map), pictures from DOCS
     Birthplaces     wheel.html ANCESTORS life "Born" + the Wheel's own PLACES table (its reviewed map points)
     Weddings        life "Married"
     Graves          the archive's graveyards layer when it has one, otherwise life "Buried"
     History         tools/map_history.json (history notes placed by hand on their region; Research Desk checks them)
     More: Where we came from / Where we went (ALL_MIGRATIONS ends), Baptisms ("Baptized"), Home sweet home
           ("Lived here", "Census", "Land record")
   Privacy (fail closed): a private person, or anyone with no death date born after 1916 or with no birth year, is left
   out; a wedding shows only when it is before 1946 or both partners are known to have died (the Wheel's ahnentafel
   partner); a place is left out when its map point is not inside the state or country its own name gives (Map of moves
   place-integrity rule), checked with --geo and remembered in tools/map_explore_places.json for --check.

     node tools/map_explore_15dec.js --geo DIR          # apply (DIR = the place_outlines boundary files)
     node tools/map_explore_15dec.js --check            # exit 1 if map-explore-data.js or storymap.html is out of date
     node tools/map_explore_15dec.js --report           # counts per layer and what was left out, nothing written
*/
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const ARG = process.argv.slice(2), CHECK = ARG.includes('--check'), REPORT = ARG.includes('--report');
const GEO = ARG.includes('--geo') ? ARG[ARG.indexOf('--geo') + 1] : null;
const NOW_YEAR = 2026, LIVING_AFTER = NOW_YEAR - 110;

/* ---------- reading the archive's own pages ---------- */
function literal(src, name) {   // the value of `const NAME = <json or js literal>` in a page
  const i = src.indexOf('const ' + name + ' =');
  if (i < 0) return null;
  let j = src.indexOf('=', i) + 1;
  while (/\s/.test(src[j])) j++;
  const open = src[j], close = open === '[' ? ']' : '}';
  let d = 0, k = j, q = null;
  for (; k < src.length; k++) {
    const c = src[k];
    if (q) { if (c === '\\') { k++; continue; } if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === '`') { q = c; continue; }
    if (c === '/' && src[k + 1] === '/') { k = src.indexOf('\n', k); continue; }
    if (c === open) d++; else if (c === close && !--d) break;
  }
  return Function('"use strict";return (' + src.slice(j, k + 1) + ')')();
}
const wheel = fs.readFileSync(path.join(ROOT, 'wheel.html'), 'utf8');
const smPath = path.join(ROOT, 'storymap.html'), sm = fs.readFileSync(smPath, 'utf8');
const ANC = literal(wheel, 'ANCESTORS'), PLACES = literal(wheel, 'PLACES');
const LORE = literal(sm, 'FAMILY_LORE') || [], DOCS = literal(sm, 'DOCS') || [], MIG = literal(sm, 'ALL_MIGRATIONS') || [];
const win = {}; new Function('window', fs.readFileSync(path.join(ROOT, 'map-layers-data.js'), 'utf8'))(win);
const BASE = win.FF_MAP_LAYERS.layers;
const histPath = path.join(ROOT, 'tools', 'map_history.json');
const HIST = fs.existsSync(histPath) ? JSON.parse(fs.readFileSync(histPath, 'utf8')).items : [];
const META = literal(sm, 'BRANCH_META') || {};
HIST.forEach((h) => {   // a note named by src takes the Timeline's own title, words and branch
  if (!h.src) return;
  Object.keys(META).forEach((b) => (META[b].history || []).forEach((x) => { if (x.title === h.src && x.year === h.y0) { h.title = x.title; h.text = x.desc; h.branches = (h.branches || []).concat(b); } }));
  if (!h.branches) { console.error('map_history.json: no Timeline note "' + h.src + '" ' + h.y0); process.exit(1); }
});

/* ---------- people: who may be shown ---------- */
const yearOf = (s) => { const m = /(\d{4})/.exec(s || ''); return m ? +m[1] : null; };
const byPid = {}, byAhn = {};
Object.values(ANC).forEach((p) => { byPid[p.pid] = p; byAhn[p.ahn] = p; });
const left = [];   // what was left out and why (report only; never written to the site)
function shown(p) {
  if (!p || p.private) return false;
  const b = yearOf(p.birthDate), d = p.deathDate || yearOf(p.lifespan && p.lifespan.split('–')[1]);
  if (!d && (!b || b > LIVING_AFTER)) return false;   // possibly living
  return true;
}
const branchOf = (p) => { const b = String(p.branch || '').toLowerCase(); return /^(all|paternal|maternal|)$/.test(b) ? null : b; };
const dead = (p) => !!(p && !p.private && (p.deathDate || /–\s*\d{4}/.test(p.lifespan || '')));
function partner(p) { const a = p.ahn; if (!a || a < 2) return null; return byAhn[a % 2 ? a - 1 : a + 1] || null; }

/* ---------- place integrity: the point must sit inside the state or country its name gives ---------- */
const verdictPath = path.join(ROOT, 'tools', 'map_explore_places.json');
let VERDICT = fs.existsSync(verdictPath) ? JSON.parse(fs.readFileSync(verdictPath, 'utf8')) : {};
const US = ['Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California', 'Colorado', 'Connecticut', 'Delaware', 'Florida', 'Georgia', 'Hawaii', 'Idaho', 'Illinois', 'Indiana', 'Iowa', 'Kansas', 'Kentucky', 'Louisiana', 'Maine', 'Maryland', 'Massachusetts', 'Michigan', 'Minnesota', 'Mississippi', 'Missouri', 'Montana', 'Nebraska', 'Nevada', 'New Hampshire', 'New Jersey', 'New Mexico', 'New York', 'North Carolina', 'North Dakota', 'Ohio', 'Oklahoma', 'Oregon', 'Pennsylvania', 'Rhode Island', 'South Carolina', 'South Dakota', 'Tennessee', 'Texas', 'Utah', 'Vermont', 'Virginia', 'Washington', 'West Virginia', 'Wisconsin', 'Wyoming'];
function statedArea(name) {   // the last state or country the place's own name gives
  const t = String(name || '').replace(/[()]/g, ',');
  let best = null, at = -1;
  US.forEach((s) => { const re = new RegExp('(^|[ ,])' + s + '($|[ ,])', 'g'); let m; while ((m = re.exec(t))) if (m.index > at && !(s === 'Virginia' && /West Virginia/.test(t.slice(m.index - 5, m.index + 9))) && !(s === 'Washington' && /Washington (Co|County|Township|Twp)/.test(t.slice(m.index, m.index + 20)))) { at = m.index; best = { kind: 'state', name: s }; } });
  return best;
}
let geo = null;
function inside(pt, geom) {   // pt [lng, lat]
  const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.coordinates;
  return polys.some((rings) => { let c = false; rings.forEach((r, ri) => { for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, yi] = r[i], [xj, yj] = r[j]; if (((yi > pt[1]) !== (yj > pt[1])) && pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi) c = !c; } }); return c; });
}
function nearEdge(pt, geom, km) {   // coast and river-border towns sit on the edge of a 1:50m outline
  const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.coordinates, k = Math.cos(pt[1] * Math.PI / 180);
  let best = Infinity;
  polys.forEach((rings) => rings.forEach((r) => { for (let i = 1; i < r.length; i++) {
    const ax = (r[i - 1][0] - pt[0]) * k, ay = r[i - 1][1] - pt[1], bx = (r[i][0] - pt[0]) * k, by = r[i][1] - pt[1];
    const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, -(ax * dx + ay * dy) / ((dx * dx + dy * dy) || 1)));
    best = Math.min(best, Math.hypot(ax + t * dx, ay + t * dy) * 111.2);
  } }));
  return best <= km;
}
const fits = (pt, geom) => inside(pt, geom) || nearEdge(pt, geom, 15);
function placeOk(key) {
  const P = PLACES[key];
  if (!P || !Number.isFinite(P.lat) || !Number.isFinite(P.lon)) return false;
  if (geo) {
    const a = statedArea(P.n);
    let v = 'ok';
    if (a) { const f = geo.states.find((x) => x.properties.name === a.name && x.properties.admin === 'United States of America'); if (f && !fits([P.lon, P.lat], f.geometry)) v = 'hold: not inside ' + a.name; }
    else {   // no US state: the last country the name gives, when Natural Earth knows it by that name
      const t = String(P.n).replace(/[()]/g, ',').split(',').map((x) => x.trim()).filter(Boolean);
      const c = t.reverse().map((x) => geo.countries.find((f) => f.properties.NAME === x || f.properties.ADMIN === x)).find(Boolean);
      if (c && !fits([P.lon, P.lat], c.geometry)) v = 'hold: not inside ' + c.properties.NAME;
    }
    VERDICT[key] = { n: P.n, v };
  }
  const v = VERDICT[key];
  if (!v) { left.push('place ' + key + ': not checked yet (run with --geo)'); return false; }
  if (v.v !== 'ok') { left.push('place ' + key + ' ' + v.n + ': ' + v.v); return false; }
  return true;
}
if (GEO) geo = { states: JSON.parse(fs.readFileSync(path.join(GEO, 'ne_50m_admin_1_states_provinces.geojson'), 'utf8')).features,
  countries: JSON.parse(fs.readFileSync(path.join(GEO, 'ne_50m_admin_0_countries.geojson'), 'utf8')).features };

/* ---------- building the layers ---------- */
// A Wheel place name with brackets ("Damme (near Prenzlau) (Damme, Grünow (Amt Gramzow), Uckermark, Brandenburg)") becomes
// town + the last area its brackets name ("Damme, Brandenburg"), so a pin's title is one short name (place-names rule §3;
// 06 F-mx-c). Names without brackets go to the engine's FFPlace.short unchanged.
function pinName(n) {
  n = String(n || '');
  if (n.indexOf('(') < 0) return n;
  const head = n.slice(0, n.indexOf('(')).split(',').map((x) => x.trim()).filter(Boolean)[0] || n;
  let t = n; while (/\([^()]*\([^()]*\)[^()]*\)/.test(t)) t = t.replace(/\(([^()]*)\([^()]*\)([^()]*)\)/, '($1$2)');
  const groups = t.match(/\(([^()]*)\)/g) || [];
  const last = groups.length ? groups[groups.length - 1].slice(1, -1).split(',').map((x) => x.trim()).filter(Boolean) : [];
  const tail = (last[last.length - 1] || '').replace(/^Region /, 'Region ');
  return tail && tail !== head ? head + ', ' + tail : head;
}
const r4 = (x) => Math.round(x * 1e4) / 1e4;
function pointLayer(id, title, sub, extra) { return Object.assign({ id, kind: 'points', title, sub, href: '', unit: 'place', groups: {}, journeys: [] }, extra || {}); }
function add(layer, key, ll, from, row, branch) {   // one pin per place; rows are the people or stories there
  const id = layer.id + ':' + key;
  let j = layer.journeys.find((x) => x.id === id);
  if (!j) { j = { id, group: branch, groups: [], title: pinName(from), from, when: '', y0: 9999, y1: 0, pts: [[r4(ll[0]), r4(ll[1])]], guess: [], rows: [] }; layer.journeys.push(j); }
  if (branch && j.groups.indexOf(branch) < 0) j.groups.push(branch);
  if (!j.group && branch) j.group = branch;
  row.b = row.b || branch;   // each row keeps its branch, so a branch share drops the rows of branches it doesn't share (06 F-mx-a)
  j.rows.push(row);
  if (row.y) { j.y0 = Math.min(j.y0, row.y); j.y1 = Math.max(j.y1, row.y); }
}
function finish(layer) {
  layer.journeys.forEach((j) => {
    j.rows.sort((a, b) => (a.y || 9999) - (b.y || 9999) || String(a.n || a.t).localeCompare(String(b.n || b.t)));
    j.when = j.y0 === 9999 ? '' : (j.y0 === j.y1 ? String(j.y0) : j.y0 + ' to ' + j.y1);
    if (j.y0 === 9999) j.y0 = null;
    if (!j.groups.length) j.groups = j.group ? [j.group] : [];
  });
  layer.journeys = layer.journeys.filter((j) => j.groups.length);   // a pin with no branch can't follow a branch share: left out
  layer.journeys.sort((a, b) => (a.y0 || 9999) - (b.y0 || 9999) || a.title.localeCompare(b.title));
  const g = {}; layer.journeys.forEach((j) => j.groups.forEach((k) => { g[k] = 1; })); layer.groups = g;
  return layer;
}
const out = [];
const LIFE = {
  born: { id: 'x-born', ev: ['Born'], title: 'Birthplaces', sub: 'Where everyone was born', verb: 'born' },
  wed: { id: 'x-wed', ev: ['Married'], title: 'Weddings', sub: 'Where couples married', verb: 'married' },
  buried: { id: 'x-buried', ev: ['Buried'], title: 'Graves', sub: 'Where relatives are buried', verb: 'buried' },
  baptized: { id: 'x-baptized', ev: ['Baptized'], title: 'Baptisms', sub: 'Churches where babies were baptized', verb: 'baptized', more: 'Places in our lives' },
  home: { id: 'x-home', ev: ['Lived here', 'Census', 'Land record'], title: 'Home sweet home', sub: 'Places they lived', verb: 'lived here', more: 'Places in our lives' }
};
const lifeLayers = {};
Object.keys(LIFE).forEach((k) => { const c = LIFE[k]; lifeLayers[k] = pointLayer(c.id, c.title, c.sub, c.more ? { more: c.more } : {}); });
Object.values(ANC).forEach((p) => {
  if (!shown(p)) { if (p && !p.private && p.life && p.life.length) left.push('person ' + p.pid + ': possibly living, left off'); return; }
  const br = branchOf(p);
  if (!br) return;
  const weds = (p.life || []).filter((e) => e[0] === 'Married').length;
  (p.life || []).forEach((e) => {
    const k = Object.keys(LIFE).find((x) => LIFE[x].ev.indexOf(e[0]) >= 0);
    if (!k || !e[2]) return;
    const y = yearOf(e[1]);
    if (k === 'wed') {
      const q = partner(p);
      if (!((y && y < 1946) || (weds === 1 && dead(q)))) { left.push('wedding ' + p.pid + ' ' + (y || '?') + ': partner not known to have died'); return; }
    }
    if (!placeOk(e[2])) return;
    const P = PLACES[e[2]];
    add(lifeLayers[k], e[2], [P.lat, P.lon], P.n, { y, d: e[1] || '', n: p.name, pid: p.pid, e: e[0] === LIFE[k].ev[0] || LIFE[k].ev.length === 1 ? '' : e[0] }, br);
  });
});

/* Stories: the archive's own pinned stories, each with its picture */
const stories = pointLayer('x-stories', 'Stories', 'Family stories where they happened', { href: 'discoveries.html?view=stories' });
LORE.forEach((lo, i) => {
  if (!lo.ll || !Number.isFinite(lo.ll[0])) return;
  const doc = lo.f ? DOCS.find((d) => d.f === lo.f && !d.x) : null;
  const who = (lo.who || []).map((pid) => byPid[pid]).filter((p) => p && shown(p)).map((p) => ({ n: p.name, pid: p.pid }));
  add(stories, lo.pid || ('L' + i), lo.ll, lo.mp || lo.place, { y: lo.year, t: lo.title, x: lo.desc, pic: doc && doc.u ? doc.u : '', who }, lo.b);
});

/* Where we came from / Where we went: the two ends of every move already drawn on the map */
const from = pointLayer('x-from', 'Where we came from', 'Places the family set out from', { more: 'On the move' });
const to = pointLayer('x-to', 'Where we went', 'Places the family arrived', { more: 'On the move' });
const moveYear = (m, y) => (m.nc || /^After/.test(m.yt || '') ? null : m.ty || y || null);   // tools/move_years_31dec.py
MIG.forEach((m) => {
  if (!m || m.st === 'held' || !m.branch) return;
  const w = String(m.who || '').trim();
  if (Number.isFinite(m.fLat) && Number.isFinite(m.fLng)) add(from, 'f' + r4(m.fLat) + ',' + r4(m.fLng), [m.fLat, m.fLng], m.from, { y: moveYear(m, m.yL || m.yA), d: m.nc ? undefined : m.yt, n: w, t: m.to ? 'to ' + m.to : '' }, m.branch);
  if (Number.isFinite(m.tLat) && Number.isFinite(m.tLng)) add(to, 't' + r4(m.tLat) + ',' + r4(m.tLng), [m.tLat, m.tLng], m.to, { y: m.ta || moveYear(m, m.yA || m.yL), d: m.nc ? undefined : m.ta ? String(m.ta) : m.yt, n: w, t: m.from ? 'from ' + m.from : '' }, m.branch);
});

/* History: hand-placed notes on their region (tools/map_history.json), each tied to the branches it touched */
const hist = pointLayer('x-history', 'History', 'What was happening around them');
HIST.forEach((h, i) => { if (!h.ll) return; add(hist, 'h' + h.ll.join(','), h.ll, h.region, { y: h.y0, y1: h.y1 || h.y0, t: h.title, x: h.text, b: h.branches.slice() }, h.branches[0]); const j = hist.journeys.find((x) => x.id === 'x-history:h' + h.ll.join(',')); h.branches.forEach((b) => { if (j.groups.indexOf(b) < 0) j.groups.push(b); }); });
hist.journeys.forEach((j) => { j.groups = [...new Set(j.groups)]; });

/* Graves: the archive's graveyards layer is the Graves switch when it has one */
const hasYards = BASE.some((l) => l.id === 'graveyards' && l.journeys.length);
const ORDER = [stories, lifeLayers.born, lifeLayers.wed].concat(hasYards ? [] : [lifeLayers.buried]).concat([hist, from, to, lifeLayers.baptized, lifeLayers.home]);
ORDER.forEach((l) => { finish(l); if (l.journeys.length) out.push(l); });
const chips = { stories: 'x-stories', births: 'x-born', weddings: 'x-wed', graves: hasYards ? 'graveyards' : 'x-buried', journeys: '', history: 'x-history' };

/* ---------- report / write ---------- */
const count = (l) => ({ pins: l.journeys.length, rows: l.journeys.reduce((s, j) => s + j.rows.length, 0) });
if (REPORT) {
  out.forEach((l) => { const c = count(l); console.log(l.id.padEnd(12), l.title.padEnd(20), 'places', String(c.pins).padStart(4), ' entries', String(c.rows).padStart(4)); });
  if (hasYards) { const y = BASE.find((l) => l.id === 'graveyards'); console.log('graveyards   (existing layer)       places', y.journeys.length); }
  console.log('left out:', left.length); left.forEach((x) => console.log('  ' + x));
  process.exit(0);
}
const DATA = '/* "What would you like to explore?" layers: written by tools/map_explore_15dec.js. Do not edit by hand. */\n' +
  '(function () { var S = ' + JSON.stringify(out) + ';\n' +
  '  var D = window.FF_MAP_LAYERS = window.FF_MAP_LAYERS || { layers: [] };\n' +
  '  D.chips = ' + JSON.stringify(chips) + ';\n' +
  '  /* A branch share (branch-share.js, e.g. ?share=hiam,berg) keeps only the pins of the shared branches. */\n' +
  '  var F = window.FFShare; if (F && F.on && F.keys) S.forEach(function (l) { l.journeys = l.journeys.filter(function (j) {\n' +
  '    j.groups = j.groups.filter(function (g) { return F.keys.indexOf(g) >= 0; });\n' +
  '    j.rows = j.rows.filter(function (r) { return [].concat(r.b || []).some(function (b) { return F.keys.indexOf(b) >= 0; }); });\n' +
  '    var ys = j.rows.map(function (r) { return r.y; }).filter(function (y) { return y; }), a = Math.min.apply(0, ys), b = Math.max.apply(0, ys);\n' +
  '    j.y0 = ys.length ? a : null; j.y1 = ys.length ? b : 0; j.when = ys.length ? (a === b ? String(a) : a + \' to \' + b) : \'\';\n' +
  '    return j.groups.length && j.rows.length; }); });\n' +
  '  S = S.filter(function (l) { return l.journeys.length; });\n' +
  '  D.layers = D.layers.filter(function (l) { return !/^x-/.test(l.id); }).concat(S); })();\n';
const dataPath = path.join(ROOT, 'map-explore-data.js');
// the page loads the data after map-stories-data.js and before the engine
const TAG_RE = /<script src="map-explore-data\.js(\?v=[0-9a-f]+)?"><\/script>\n?/;
let page = sm;
if (!TAG_RE.test(page)) {
  const at = /<script src="map-stories-data\.js[^"]*"><\/script>\n?/.exec(page) || /<script src="map-layers-data\.js[^"]*"><\/script>\n?/.exec(page);
  if (!at) { console.error('storymap.html: no map-layers-data.js tag to follow'); process.exit(1); }
  page = page.slice(0, at.index + at[0].length) + (at[0].endsWith('\n') ? '' : '\n') + '<script src="map-explore-data.js"></script>\n' + page.slice(at.index + at[0].length);
}
if (CHECK) {
  const bad = [];
  if (!fs.existsSync(dataPath) || fs.readFileSync(dataPath, 'utf8') !== DATA) bad.push('map-explore-data.js');
  if (!TAG_RE.test(sm)) bad.push('storymap.html (no map-explore-data.js tag)');
  if (bad.length) { console.error('out of date: ' + bad.join(', ')); process.exit(1); }
  console.log('map explore: up to date (' + out.map((l) => l.id + ' ' + l.journeys.length).join(', ') + ')');
  process.exit(0);
}
if (!GEO && !Object.keys(VERDICT).length) { console.error('first run needs --geo DIR'); process.exit(1); }
if (GEO) { const o = {}; Object.keys(VERDICT).sort().forEach((k) => { o[k] = VERDICT[k]; }); fs.writeFileSync(verdictPath, JSON.stringify(o, null, 1) + '\n'); }
fs.writeFileSync(dataPath, DATA);
if (page !== sm) fs.writeFileSync(smPath, page);
console.log('map explore: wrote map-explore-data.js (' + out.map((l) => l.id + ' ' + l.journeys.length).join(', ') + ')' + (left.length ? '; ' + left.length + ' left out (--report)' : ''));
