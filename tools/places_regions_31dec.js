#!/usr/bin/env node
/* Places by state and country (Halley, 31 Dec 2026: "i like places but i don't like that i can't see all events that
   happened in wisconsin or czechia or state by state country by country"). Same file in every archive; safe to rerun.

     node tools/places_regions_31dec.js           apply to storymap.html and places.html
     node tools/places_regions_31dec.js --check   exit 1 if a page is out of date, or a place has no state or country

   Rerun after anything that changes PLACES (places.html) or PH (storymap.html); then site_search_26dec.js, version_tags.py.

   What it adds
     Map, Places panel: "Towns" / "States and countries" above the list. A state or country shows its own dots, its years,
       and "Everything that happened in Wisconsin (78 events)". The list of towns is as it was.
     places.html?in=wisconsin   every event there in date order, each with its town, and the towns and pictures.
     Search: the state and country rows are written by site_search_26dec.js, from the REGIONS this puts in places.html.

   Where a place belongs is never guessed: it is the last part of the place's own reviewed name, by today's borders (Radnice,
   Bohemia is in the Czech Republic). STATED holds the few whose name doesn't say, each with what the record does say.
   "New England" is in the United States with no state. An event listed at a town and again at its county counts once.
   Only what places.html already shows is counted, so nobody private is in a total. */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check'), T = 'places-regions-31dec';
const die = (m) => { console.error('places_regions: ' + m); process.exit(1); };
const STATES = 'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming'.split('|');
const COUNTRIES = 'Austria|Belgium|Canada|Czech Republic|Denmark|France|Germany|Hungary|Ireland|Italy|Netherlands|Norway|Philippines|Poland|Russia|Slovakia|Spain|Sweden|Switzerland|Ukraine|United Kingdom|United States|Mexico|Australia|India'.split('|');
const STATED = {   // place id: [state or null, country]
  NEW_YORK: ['New York', 'United States'],       // "New York City"
  DELAWARE_IA: ['Iowa', 'United States'],        // "Delaware County"; its area line says "Delaware Co., Iowa"
  NEW_ENGLAND: [null, 'United States']           // no state named in the record
};
const slug = (t) => t.toLowerCase().replace(/[^a-z]+/g, '-');
function literal(s, name) {   // the JSON value of `const NAME = ...` : [value, start, end]
  const m = new RegExp('const ' + name + ' = ').exec(s); if (!m) return null;
  let i = m.index + m[0].length, d = 0, q = false, k = i;
  for (; k < s.length; k++) { const c = s[k]; if (q) { if (c === '\\') k++; else if (c === '"') q = false; continue; } if (c === '"') q = true; else if (c === '[' || c === '{') d++; else if ((c === ']' || c === '}') && !--d) break; }
  return [JSON.parse(s.slice(i, k + 1)), i, k + 1];
}
const put = (s, name, v) => { const l = literal(s, name); return s.slice(0, l[1]) + JSON.stringify(v) + s.slice(l[2]); };

const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
const was = { 'places.html': read('places.html'), 'storymap.html': read('storymap.html') }, now = { ...was };
const PL = literal(was['places.html'], 'PLACES')[0], PH = literal(was['storymap.html'], 'PH')[0];

/* one row per life event: the same event written twice at one place is one event */
let twice = 0;
Object.values(PL).forEach((p) => { const seen = new Set(); p.ev = p.ev.filter((e) => { const k = JSON.stringify(e); if (seen.has(k)) { twice++; return false; } seen.add(k); return true; }); });
if (twice) { now['places.html'] = put(now['places.html'], 'PLACES', PL); PH.forEach((p) => { if (PL[p.id]) p.ev = PL[p.id].ev.length; }); now['storymap.html'] = put(now['storymap.html'], 'PH', PH); }

/* the regions */
const R = {}, unclear = [];
const reg = (n, k, of) => { const id = slug(n); if (!R[id]) { R[id] = { n, k, p: [] }; if (of) R[id].of = slug(of); } return R[id]; };
Object.keys(PL).sort().forEach((id) => {
  const last = PL[id].n.split(', ').pop().trim(); let at = STATED[id];
  if (!at) at = STATES.includes(last) ? [last, 'United States'] : COUNTRIES.includes(last) ? [null, last] : null;
  if (!at) { unclear.push(id + ' (' + PL[id].n + ')'); return; }
  reg(at[1], 'country').p.push(id); if (at[0]) reg(at[0], 'state', at[1]).p.push(id);
});
PH.forEach((p) => { if (!PL[p.id]) unclear.push(p.id + ' (on the map, not in places.html)'); });
const sameEvent = (e) => [e.e, e.y, e.m, e.d, e.p.map((x) => x[1] || x[0]).sort().join('+')].join('|');
const again = new Set();   // the vaguer copy of an event listed at two places in one state (or country): counted once, at the town
Object.values(R).filter((r) => r.k === 'state' || !Object.values(R).some((x) => x.of === slug(r.n))).forEach((r) => {
  const got = {}; r.p.forEach((id) => PL[id].ev.forEach((e) => { const k = sameEvent(e), o = got[k]; if (!o) got[k] = [e, id]; else if (PL[id].n.length > PL[o[1]].n.length) { again.add(o[0]); got[k] = [e, id]; } else again.add(e); }));
});
const onMap = new Set(PH.map((p) => p.id)), EV = {}, OFF = {};
Object.keys(PL).forEach((id) => { if (PL[id].ev.length) EV[id] = PL[id].ev.map((x) => { const l = [x.y, x.b, x.p.map((q) => q[1]).filter(Boolean).join(' ')]; if (again.has(x)) l.push(1); return l; }); if (!onMap.has(id)) OFF[id] = { n: PL[id].n, br: PL[id].br }; });

const swaps = (f, list) => list.forEach(([name, a, b]) => { if (now[f].includes(b)) return; const n = now[f].split(a).length - 1; if (n !== 1) die(f + ': "' + name + '" found ' + n + ' times'); now[f] = now[f].replace(a, () => b); });
const block = (f, id, tag, body, before) => { const html = '<' + tag + ' id="' + id + '">' + body + '</' + tag + '>\n', re = new RegExp('<' + tag + ' id="' + id + '">[\\s\\S]*?</' + tag + '>\\n'); if (re.test(now[f])) now[f] = now[f].replace(re, () => html); else { if (now[f].split(before).length !== 2) die(f + ': no single ' + before); now[f] = now[f].replace(before, () => html + before); } };
const DATA = '\nconst REGIONS = ' + JSON.stringify(R) + ';\n';

/* ---- the map's Places panel ---- */
block('storymap.html', T, 'style', `
  /* tools/places_regions_31dec.js: Towns / States and countries */
  #ph-panel .ph-by { display: grid; grid-template-columns: 1fr 1.7fr; margin: 0 0 10px; border: 1px solid #bfb4a3; border-radius: 10px; overflow: hidden; }
  #ph-panel .ph-head { flex-wrap: wrap; }
  #ph-panel .ph-nav .ph-pos { min-width: 0; white-space: normal; line-height: 1.2; }
  #ph-panel .ph-by button { min-height: 44px; padding: 4px 8px; border: 0; background: #fff; }
  #ph-panel .ph-by button + button { border-left: 1px solid #bfb4a3; }
  #ph-panel .ph-by button[aria-pressed="true"] { background: #351f38; color: #fff; }
  #ph-panel .ph-by button:focus-visible { outline: 3px solid #b79fba; outline-offset: -4px; }
  #ph-panel .ph-list[hidden] { display: none; }
  #ph-panel .ph-regs li > a { display: flex; align-items: center; gap: 10px; min-height: 44px; padding: 4px 8px; border-radius: 8px; font-weight: 500; text-decoration: none; }
  #ph-panel .ph-regs li > a:hover { background: #F2EEE6; }
  #ph-panel .ph-regs .ph-c > button { font-weight: 700; }
  #ph-panel .ph-regs .ph-s > :is(button, a) { padding-left: 22px; }
  #ph-panel .ph-regs .ph-t > :is(button, a) { padding-left: 38px; }
`, '<script id="ph-js">');
block('storymap.html', T + '-data', 'script', DATA + 'const REGION_EV = ' + JSON.stringify(EV) + ';   // place: [year, family, people on the Wheel, 1 = also listed at a town]\nconst REGION_OFF = ' + JSON.stringify(OFF) + ';\n', '<script id="ph-js">');
swaps('storymap.html', [
  ['state', "  const wide = () => window.matchMedia('(min-width:1024px)').matches;\n  // map-pass2",
`  const wide = () => window.matchMedia('(min-width:1024px)').matches;
  /* places-regions-31dec: a state or country, picked in the list or the search ("in:wisconsin") */
  let reg = null, openR = null, byRegion = false;
  const mine = (e) => { const s = shownBranches(); return (everyFamily() || !e[1] || s.includes(e[1])) && (!window.FFLines || FFLines.keep(e[2] ? e[2].split(' ') : [], e[1])); };   // the families and lines on show, as places.html counts them
  const here = (id) => (REGION_EV[id] || []).filter(mine), inAll = (r) => REGIONS[r].p.flatMap((id) => here(id).filter((e) => !e[3]));
  function everyFamily() { const s = shownBranches(); return (!s || s.length >= Object.keys(BRANCH_META).length) && (!window.FFShare || !FFShare.on); }
  const evs = (p) => here(p.id).length || (everyPlace() && (!window.FFShare || !FFShare.on) ? p.ev : 0);   // a town's events for the families on show
  const inReg = (r) => { const s = new Set(REGIONS[r].p); return scoped().filter((j) => s.has(PH[j].id)); };
  const offReg = (r) => REGIONS[r].p.filter((id) => REGION_OFF[id] && here(id).length);
  const has = (r) => inReg(r).length || offReg(r).length;
  function regions() {   // countries by how much happened there, each followed by its states
    const N = {}, n = (r) => (r in N ? N[r] : N[r] = inAll(r).length), by = (a, b) => n(b) - n(a) || REGIONS[a].n.localeCompare(REGIONS[b].n), all = Object.keys(REGIONS).filter(has);
    return all.filter((r) => !REGIONS[r].of).sort(by).flatMap((c) => [c, ...all.filter((r) => REGIONS[r].of === c).sort(by)]);
  }
  const amount = (n, places) => n ? count(n, 'event', 'events') : count(places, 'place', 'places');
  const inName = (name, r) => name === REGIONS[r].n ? 'Somewhere in ' + name : name.endsWith(', ' + REGIONS[r].n) ? name.slice(0, -REGIONS[r].n.length - 2) : name;
  function regionList() {
    const box = panel.querySelector('.ph-regs'), at = document.activeElement, key = box.contains(at) ? at.dataset.key : '';
    box.innerHTML = regions().map((r) => {
      const R = REGIONS[r], deep = R.of ? 'ph-t' : 'ph-s';
      const kids = openR !== r ? '' : inReg(r).filter((j) => R.of || !Object.values(REGIONS).some((x) => x.of === r && x.p.includes(PH[j].id))).sort((a, b) => evs(PH[b]) - evs(PH[a]) || PH[a].n.localeCompare(PH[b].n))
        .map((j) => '<li class="' + deep + '"><button type="button" data-i="' + j + '" data-key="' + PH[j].id + '"' + (!reg && cur === j ? ' aria-current="true"' : '') + '>' + esc(inName(PH[j].n, r)) + '<span class="ph-n">' + (evs(PH[j]) ? count(evs(PH[j]), 'event', 'events') : '') + '</span></button></li>').join('')
        + offReg(r).map((id) => '<li class="' + deep + '"><a href="' + PAGE + '?p=' + encodeURIComponent(id) + '" data-key="' + id + '">Somewhere in ' + esc(REGION_OFF[id].n.split(',')[0]) + '<span class="ph-n">' + count(here(id).length, 'event', 'events') + '</span></a></li>').join('');
      return '<li class="' + (R.of ? 'ph-s' : 'ph-c') + '"><button type="button" data-r="' + r + '" data-key="' + r + '" aria-expanded="' + (openR === r) + '"' + (reg === r ? ' aria-current="true"' : '') + '>' + esc(R.n) + '<span class="ph-n">' + amount(inAll(r).length, inReg(r).length) + '</span></button></li>' + kids;
    }).join('');
    if (key) { const b = [...box.querySelectorAll('[data-key]')].find((x) => x.dataset.key === key); if (b) b.focus({ preventScroll: true }); }
  }
  function setBy(r) {
    byRegion = r; panel.querySelectorAll('.ph-by button').forEach((b) => b.setAttribute('aria-pressed', String((b.dataset.by === 'r') === r)));
    panel.querySelector('.ph-towns').hidden = r; panel.querySelector('.ph-regs').hidden = !r; if (r) regionList();
  }
  function dots() {   // a state or country shows its own towns only
    if (!layer) return; const sc = new Set(reg ? inReg(reg) : scoped());
    PH.forEach((p, j) => { if (sc.has(j) || (!reg && j === cur)) { if (!layer.hasLayer(p.m)) layer.addLayer(p.m); } else if (layer.hasLayer(p.m)) layer.removeLayer(p.m);
      const el = p.m.getElement(), d = el && el.querySelector('.ph-dot'); if (d) { d.classList.toggle('ph-sel', !reg && j === cur); if (d.classList.contains('ph-big')) d.textContent = evs(p) || ''; } });
  }
  function fitTo(l) { if (l.length) map.flyToBounds(L.latLngBounds(l.map((j) => [PH[j].lat, PH[j].lng])), { padding: [40, 40], maxZoom: 8, duration: 0.8, animate: !matchMedia('(prefers-reduced-motion: reduce)').matches }); }
  function showRegion(r, quiet) {
    const R = REGIONS[r]; if (!R || !has(r)) return false;
    reg = r; openR = r; const towns = inReg(r), ev = inAll(r), n = ev.length, all = everyFamily(), s = shownBranches() || [];
    const fams = Object.keys(NAME).filter((b) => (all || s.includes(b)) && (ev.some((e) => e[1] === b) || towns.some((j) => (PH[j].br || []).includes(b))) && (!window.FFShare || !FFShare.on || FFShare.has(b)));
    const ys = ev.map((e) => e[0]), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const meta = [ys.length ? (y0 === y1 ? y0 : y0 + '\\u2013' + y1) : '', fams.length ? fams.map((b) => NAME[b]).join(', ').replace(/, ([^,]*)$/, ' and $1') + (fams.length === 1 ? ' family' : ' families') : ''].filter(Boolean).join(' \\u00b7 ');
    body.innerHTML = '<h2 class="ph-name">' + esc(R.n) + '</h2>' + (meta ? '<p class="ph-meta">' + esc(meta) + '</p>' : '')
      + '<a class="ph-all" href="' + PAGE + '?in=' + r + '">Everything that happened in ' + esc(the(R.n)) + (n ? ' (' + count(n, 'event', 'events') + ')' : '') + ' \\u203a</a>';
    const l = regions(), k = l.indexOf(r), prev = panel.querySelector('.ph-prev'), next = panel.querySelector('.ph-next');
    panel.querySelector('.ph-pos').textContent = (k + 1) + ' of ' + l.length; prev.disabled = k <= 0; next.disabled = k >= l.length - 1;
    prev.setAttribute('aria-label', 'Previous state or country'); next.setAttribute('aria-label', 'Next state or country');
    panel.querySelectorAll('.ph-towns button').forEach((b) => b.removeAttribute('aria-current'));
    setBy(true); dots(); if (!quiet) fitTo(towns); gather(r);
    try { document.dispatchEvent(new CustomEvent('ff-place-shown', { detail: { id: 'in:' + r, quiet: true } })); } catch (e) {}
    if (!quiet && !wide()) panel.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest' });
    return true;
  }
  const the = (n) => /^(United|Czech|Netherlands|Philippines)/.test(n) ? 'the ' + n : n;
  function gather(r) {   // the People, Photos and Documents buttons count the whole state or country: its towns' lists put together
    if (!window.FFSearch || !FFSearch.data) return;
    FFSearch.data((D) => {
      const x = D && D.place.find((p) => p.i === 'in:' + r); if (!x || x.pp) return; const ids = new Set(REGIONS[r].p), pp = {}, d = {};
      D.place.forEach((p) => { if (!ids.has(p.i)) return; (p.pp || []).forEach((q) => { pp[q[1] || q[0]] = q; }); (p.d || []).forEach((q) => { d[q[0]] = q; }); });
      x.pp = Object.values(pp); x.d = Object.values(d).sort((a, b) => (parseInt(a[2]) || 9999) - (parseInt(b[2]) || 9999));
      if (reg === r) document.dispatchEvent(new CustomEvent('ff-place-list'));
    });
  }
  // map-pass2`],
  ['step', '  function stepPlace(d) { const sc', "  function stepPlace(d) { if (reg) { const l = regions(), r = l[l.indexOf(reg) + d]; if (r) showRegion(r); return; } const sc"],
  ['refresh dots', "    if (layer) PH.forEach((p, j) => { if (sc.has(j) || j === cur) { if (!layer.hasLayer(p.m)) layer.addLayer(p.m); } else if (layer.hasLayer(p.m)) layer.removeLayer(p.m); });\n",
    "    dots(); if (byRegion) regionList();   // places-regions-31dec\n    panel.querySelectorAll('.ph-towns button').forEach((b) => { const n = evs(PH[+b.dataset.i]); b.querySelector('.ph-n').textContent = n ? count(n, 'event', 'events') : ''; });\n"],
  ['refresh rows', "panel.querySelectorAll('.ph-list li').forEach", "panel.querySelectorAll('.ph-towns li').forEach"],
  ['zoom', "z2.addEventListener('click', () => map.flyToBounds(", "z2.addEventListener('click', () => reg ? fitTo(inReg(reg)) : map.flyToBounds("],
  ['scope', "document.getElementById('ph-allp').addEventListener('change', () => { refreshPlaces(); const sc", "document.getElementById('ph-allp').addEventListener('change', () => { refreshPlaces(); if (reg && showRegion(reg)) return; const sc"],
  ['branch change', "setTimeout(() => { if (!on) return; refreshPlaces(); const sc", "setTimeout(() => { if (!on) return; refreshPlaces(); if (reg && showRegion(reg, true)) return; const sc"],
  // the switch and "Show all on the map" sit above the place's details, so they never move as the details change (06 F-pl-a)
  ['head', "<div class=\"ph-head\"><span class=\"ph-label\">Places</span><button", "<div class=\"ph-head\"><button type=\"button\" class=\"ph-zoom\">Show all on the map</button><button"],
  ['switch', "      '<div class=\"ph-nav\">", "      '<div class=\"ph-by\" role=\"group\" aria-label=\"List places by\"><button type=\"button\" data-by=\"t\" aria-pressed=\"true\">Towns</button><button type=\"button\" data-by=\"r\" aria-pressed=\"false\">States and countries</button></div>' +\n      '<div class=\"ph-nav\">"],
  ['lists', "'<button type=\"button\" class=\"ph-zoom\">Show all on the map</button>' +\n      '<ol class=\"ph-list\">' + PH.map(", "'<ol class=\"ph-list ph-regs\" hidden></ol><ol class=\"ph-list ph-towns\">' + PH.map("],
  ['wire', "    panel.querySelectorAll('.ph-list button').forEach((b) => b.addEventListener('click', () => { show(+b.dataset.i);",
`    document.addEventListener('ff-family-change', () => setTimeout(() => { if (!on) return; refreshPlaces(); if (reg) showRegion(reg, true); else if (cur >= 0) show(cur, true); }, 500));
    panel.querySelector('.ph-by').addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; setBy(b.dataset.by === 'r'); const x = panel.querySelector('.ph-listbox'); x.open = true; if (!wide()) x.scrollIntoView({ block: 'nearest' }); });
    panel.querySelector('.ph-regs').addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return; if (b.dataset.r) showRegion(b.dataset.r); else show(+b.dataset.i);
      const h = body.querySelector('.ph-name'); if (h) { h.tabIndex = -1; body.scrollIntoView({ block: 'nearest' }); h.focus({ preventScroll: true }); }
    });
    panel.querySelectorAll('.ph-towns button').forEach((b) => b.addEventListener('click', () => { show(+b.dataset.i);`],
  ['link in', "    const j = wanted ? PH.findIndex(p => p.id === wanted) : -1;\n", "    const j = wanted ? PH.findIndex(p => p.id === wanted) : -1;\n    if (/^in:/.test(wanted || '')) setTimeout(() => window.ffOpenPlace(wanted), 0);\n"],
  ['now', "window.ffPlaceNow = () => (on && cur >= 0 ? PH[cur] : null);", "window.ffPlaceNow = () => (on && reg ? { id: 'in:' + reg, n: REGIONS[reg].n, np: 0, ph: 0, dc: 0 } : on && cur >= 0 ? PH[cur] : null);"],
  ['open', "  window.ffOpenPlace = (id) => {\n",
`  window.ffOpenPlace = (id) => {
    if (/^in:/.test(id)) {
      const r = id.slice(3); if (!REGIONS[r] || !panel || state.view === 'timeline') return false;
      const all = document.getElementById('ph-allp'); if (!has(r) && all) all.checked = true;
      if (!has(r)) return false; if (!on) start();
      setTimeout(() => { if (on && showRegion(r)) { panel.querySelector('.ph-listbox').open = true; refreshPlaces(); const h = body.querySelector('.ph-name'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } } }, 70);
      return true;
    }
`],
  ['start', "    refreshPlaces(); show(scoped()[0] || 0, true);\n", "    reg = null; openR = null; setBy(false); refreshPlaces(); show(scoped()[0] || 0, true);\n"],
  ['show', "    cur = i; const p = PH[i];\n", "    const p = PH[i]; cur = i; reg = null; dots(); if (byRegion) regionList();   // places-regions-31dec\n    panel.querySelector('.ph-prev').setAttribute('aria-label', 'Previous place'); panel.querySelector('.ph-next').setAttribute('aria-label', 'Next place');\n"],
  ['town count', "(p.ev ? ' (' + count(p.ev, 'event', 'events') + ')' : '') + ' ›</a>' : '');", "(evs(p) ? ' (' + count(evs(p), 'event', 'events') + ')' : '') + ' ›</a>' : '');"],
  ['marks', "    panel.querySelectorAll('.ph-list button').forEach((b) => { if (+b.dataset.i === i)", "    panel.querySelectorAll('.ph-towns button').forEach((b) => { if (+b.dataset.i === i)"]
]);

/* ---- places.html ---- */
block('places.html', T, 'style', `
/* tools/places_regions_31dec.js: Towns / States and countries, and a page for each state and country */
.pl .by{display:inline-grid;grid-template-columns:1fr 1.7fr;max-width:100%;margin:0 0 10px;border:1px solid #bfb4a3;border-radius:10px;overflow:hidden}
.pl .by a{display:flex;align-items:center;justify-content:center;min-height:44px;padding:4px 16px;background:#fff;color:#2a1a2c;font:600 15px Inter,sans-serif;text-align:center;text-decoration:none}
.pl .by a+a{border-left:1px solid #bfb4a3}.pl .by a[aria-current]{background:#351f38;color:#fff}
.pl .idx .st{padding-left:24px}.pl .idx .st .n{font-size:16px}
.pl .eyebrow a{color:inherit;display:inline-flex;align-items:center;min-height:44px}
.pl .row .m a{color:inherit;text-decoration:underline;text-decoration-color:#C9C2B4;text-underline-offset:.3em}
.pl .row .m{flex-wrap:wrap;gap:2px 8px}
/* one search on the page (Halley, 27 Dec): the header's search does what this older box did */
html.ffq-on body:not(#pr-a):not(#pr-b):not(#pr-c) .plbar #pl-sbox{display:none!important}
`, '<style id="focus-room-css">');
swaps('places.html', [
  ['index switch', '<p class="lede">Every town in the family story, the busiest first.</p><div class="idx">', '<p class="lede">Every town in the family story, the busiest first.</p>${bySwitch(0)}<div class="idx">'],
  ['place link', "\">Back to the StoryMap</a></div></div>${mini}</div>", "\">Back to the StoryMap</a>${homeOf(id)}</div></div>${mini}</div>"],
  ['route', "if (id) renderPlace(id.toUpperCase()); else if (who)", "if (q.has('in')) renderRegion(q.get('in').toLowerCase()); else if (id) renderPlace(id.toUpperCase()); else if (who)"],
  ['all places', "(id || who) ? '' : 'none'", "(id || who || REGIONS[(q.get('in') || '').toLowerCase()]) ? '' : 'none'"]
]);
const PAGE = `/* places-regions-31dec */${DATA}const the = (n) => /^(United|Czech|Netherlands|Philippines)/.test(n) ? 'the ' + n : n;
const bySwitch = (r) => \`<nav class="by" aria-label="List places by"><a href="places.html"\${r ? '' : ' aria-current="page"'}>Towns</a><a href="places.html?in=all"\${r ? ' aria-current="page"' : ''}>States and countries</a></nav>\`;
const homeOf = (id) => { const r = Object.keys(REGIONS).filter((k) => REGIONS[k].p.includes(id)).sort((a, b) => (REGIONS[b].of ? 1 : 0) - (REGIONS[a].of ? 1 : 0))[0]; return r ? \`<a class="btn" href="places.html?in=\${r}">Everything in \${esc(the(REGIONS[r].n))}</a>\` : ''; };
const inName = (id, r) => { const n = PLACES[id].n, x = REGIONS[r].n; return n === x ? 'Somewhere in ' + n : n.endsWith(', ' + x) ? n.slice(0, -x.length - 2) : n; };
const placeOn = (id) => { const p = PLACES[id]; return !!p && (!state.sel.size || p.br.some((b) => state.sel.has(b))) && (!window.FFLines || !FFLines.active().length || p.ev.some((e) => shown(e.b) && onLines(e))); };
function regionEvents(r) {   // in date order; an event listed at a town and again at its county is one event, at the town
  const got = {}; REGIONS[r].p.filter((id) => PLACES[id]).forEach((id) => PLACES[id].ev.filter((e) => shown(e.b) && onLines(e)).forEach((e) => {
    const k = [e.e, e.y, e.m, e.d, e.p.map((x) => x[1] || x[0]).sort().join('+')].join('|'); if (!got[k] || PLACES[id].n.length > PLACES[got[k].at].n.length) got[k] = { e, at: id }; }));
  return Object.values(got).sort((a, b) => a.e.y - b.e.y || (a.e.m || 0) - (b.e.m || 0) || (a.e.d || 0) - (b.e.d || 0));
}
function regionIndex() {
  const n = {}, on = Object.keys(REGIONS).filter((r) => REGIONS[r].p.some(placeOn)); on.forEach((r) => { n[r] = regionEvents(r).length; });
  const by = (a, b) => n[b] - n[a] || REGIONS[a].n.localeCompare(REGIONS[b].n), row = (r) => { const c = REGIONS[r].p.filter(placeOn).length; return \`<a\${REGIONS[r].of ? ' class="st"' : ''} href="places.html?in=\${r}"><span><span class="n">\${esc(REGIONS[r].n)}</span><br><span class="sub">\${count(c, 'place', 'places')}</span></span><span class="c">\${n[r] ? count(n[r], 'event', 'events') : ''} &rsaquo;</span></a>\`; };
  document.title = 'States and countries \\u00b7 Places';
  document.getElementById('pl').innerHTML = '<h1 style="margin-bottom:6px">Places</h1><p class="lede">Every state and country in the family story, by today\\u2019s borders.</p>' + bySwitch(1) + '<div class="idx">' + on.filter((r) => !REGIONS[r].of).sort(by).flatMap((c) => [c, ...on.filter((r) => REGIONS[r].of === c).sort(by)]).map(row).join('') + '</div>';
}
function renderRegion(r) {
  const R = REGIONS[r]; if (!R) return regionIndex();
  document.title = R.n + ' \\u00b7 Places';
  const ids = R.p.filter(placeOn), evs = regionEvents(r), brs = Object.keys(BR).filter((b) => shown(b) && ids.some((id) => PLACES[id].br.includes(b))), y = evs.length ? [evs[0].e.y, evs[evs.length - 1].e.y] : null;
  if (!ids.length) { document.getElementById('pl').innerHTML = '<p class="empty">Nothing in ' + esc(the(R.n)) + ' for the family shown. <a href="places.html?in=all">See all states and countries</a></p>'; return; }
  const chips = brs.map((b) => \`<span class="chip"><i style="--c:\${col(b)}"></i>\${BR[b][0]}</span>\`).join('') + (y ? \`<span class="chip" style="border-style:dashed">\${y[0] === y[1] ? y[0] : y[0] + '\\u2013' + y[1]}</span>\` : '');
  let last = null; const rows = evs.map(({ e, at }) => { const yy = e.y !== last ? e.y : ''; last = e.y; const when = e.d && e.m ? e.d + ' ' + MN[e.m] : (e.m ? MN[e.m] : '');
    return \`<div class="row"><div class="y">\${yy}</div><div><div class="s">\${e.k.replace('{w}', who(e.p))}</div><div class="m"><i style="--c:\${col(e.b)}"></i><span>\${[BR[e.b] ? BR[e.b][0] : '', when, e.n || ''].filter(Boolean).map(esc).join(' \\u00b7 ')} \\u00b7 <a href="places.html?p=\${encodeURIComponent(at)}">\${esc(inName(at, r))}</a></span></div></div></div>\`; }).join('');
  const states = Object.keys(REGIONS).filter((k) => REGIONS[k].of === r && REGIONS[k].p.some(placeOn)), inState = new Set(states.flatMap((k) => REGIONS[k].p));
  const line = (href, name, n) => \`<a href="\${href}"><span class="n" style="font-size:16px">\${esc(name)}</span><span class="c">\${n ? count(n, 'event', 'events') : ''} &rsaquo;</span></a>\`, num = (id) => PLACES[id].ev.filter((e) => shown(e.b) && onLines(e)).length;
  const list = states.map((k) => [k, regionEvents(k).length]).sort((a, b) => b[1] - a[1]).map(([k, n]) => line('places.html?in=' + k, REGIONS[k].n, n)).join('') + ids.filter((id) => !inState.has(id)).sort((a, b) => num(b) - num(a) || PLACES[a].n.localeCompare(PLACES[b].n)).map((id) => line('places.html?p=' + encodeURIComponent(id), inName(id, r), num(id))).join('');
  const got = new Set(), pics = ids.flatMap((id) => PLACES[id].docs).filter((d) => !got.has(d.f) && got.add(d.f)).sort((a, b) => (parseInt(a.y) || 9999) - (parseInt(b.y) || 9999));
  const docs = pics.map((d, i) => \`<a class="doc" \${i >= 6 ? 'data-more hidden' : ''} href="wheel.html?person=\${encodeURIComponent(d.w)}&amp;doc=\${encodeURIComponent(d.f)}&amp;from=places"><img loading="lazy" alt="" src="\${esc(d.f)}">\${esc(d.t)}\${d.y ? \`<br><span style="color:#4a4250">\${esc(d.y)}</span>\` : ''}</a>\`).join('');
  const pins = ids.filter((id) => PLACES[id].lat && PLACES[id].lng);
  document.getElementById('pl').innerHTML = \`
    <div class="ptop"><div class="t"><div class="eyebrow"><a href="places.html?in=\${R.of || 'all'}">\${R.of ? esc(REGIONS[R.of].n) : 'States and countries'}</a></div><h1>\${esc(R.n)}</h1><div class="chips">\${chips}</div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:6px"><a class="btn" href="storymap.html?branch=all&amp;place=in:\${r}">See it on the map</a></div></div>\${pins.length ? \`<div class="mini" id="pl-map" role="img" aria-label="Map of the family\\u2019s places in \${esc(the(R.n))}"></div>\` : ''}</div>
    <div class="two"><section><h2>\${evs.length ? count(evs.length, 'event', 'events') + ' in ' + esc(the(R.n)) : 'What happened here'}</h2>\${rows ? \`<div style="border-top:1px solid #e4dccf">\${rows}</div>\` : '<p class="empty">No dated events here yet.</p>'}</section>
    <div><section><h2>\${states.length ? 'State by state' : 'Places in ' + esc(the(R.n))}</h2><div class="idx">\${list}</div></section>
    \${pics.length ? \`<section><h2>\${picWords(pics)} from here</h2><div class="docs">\${docs}</div>\${pics.length > 6 ? \`<button class="showall" id="pl-all" type="button">Show all \${pics.length}</button>\` : ''}</section>\` : ''}</div></div>\`;
  const all = document.getElementById('pl-all'); if (all) all.addEventListener('click', () => { document.querySelectorAll('.doc[data-more]').forEach((a) => { a.hidden = false; }); all.remove(); });
  if (pins.length && window.L) {
    const m = L.map('pl-map', { zoomControl:false, attributionControl:true, dragging:false, scrollWheelZoom:false, doubleClickZoom:false, boxZoom:false, keyboard:false, touchZoom:false, tap:false }).fitBounds(pins.map((id) => [+PLACES[id].lat, +PLACES[id].lng]), { padding: [18, 18], maxZoom: 8, animate: false });
    ['Base', 'Reference'].forEach((l) => L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_' + l + '/MapServer/tile/{z}/{y}/{x}', l === 'Base' ? { attribution:'Esri', maxZoom:16 } : { maxZoom:16 }).addTo(m));
    pins.forEach((id) => L.circleMarker([+PLACES[id].lat, +PLACES[id].lng], { radius:6, color:'#fff', weight:2, fillColor:col(PLACES[id].br.find(shown) || PLACES[id].br[0]), fillOpacity:1 }).addTo(m));
  }
}
/* end places-regions-31dec */
`;
{ const re = /\/\* places-regions-31dec \*\/[\s\S]*?\/\* end places-regions-31dec \*\/\n/; if (re.test(now['places.html'])) now['places.html'] = now['places.html'].replace(re, () => PAGE); else swaps('places.html', [['render', 'function render() {\n  renderPills();', PAGE + 'function render() {\n  renderPills();']]); }

const stale = Object.keys(now).filter((f) => now[f] !== was[f]);
if (unclear.length) console.log('No state or country in the name, left out of every total (add to STATED only with evidence): ' + unclear.join('; '));
if (CHECK) { console.log(stale.length ? 'out of date: ' + stale.join(', ') : 'up to date'); process.exit(stale.length || unclear.length ? 1 : 0); }
stale.forEach((f) => fs.writeFileSync(path.join(ROOT, f), now[f]));
console.log(Object.values(R).filter((r) => !r.of).length + ' countries, ' + Object.values(R).filter((r) => r.of).length + ' states; ' + twice + ' repeated events removed; wrote ' + (stale.join(', ') || 'nothing'));
if (unclear.length) process.exit(1);
