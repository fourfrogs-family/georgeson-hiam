#!/usr/bin/env node
/* Council map review pass 3b (14 Dec 2026): a picked place on the Map of moves is outlined when the place IS a country,
   a US state or a US county, and keeps its ring when it is a town, a farm or an address. Same file in all three
   archives; safe to rerun.

     node tools/place_outlines_14dec.js --geo DIR           # apply (DIR holds the boundary files below)
     node tools/place_outlines_14dec.js --geo DIR --check   # exit 1 if storymap.html is out of date

   Boundary files (public domain, modern boundaries, fetched once into DIR; not committed):
     ne_50m_admin_0_countries.geojson, ne_50m_admin_1_states_provinces.geojson
       https://github.com/nvkelso/natural-earth-vector (Natural Earth, public domain)
     counties-5m.json  US Census 2017 cartographic county boundaries (public domain), from the npm package us-atlas@3
       counties-10m.json converted to GeoJSON with topojson-client (properties NAME, STATE fips, LSAD 'County')

   Council rules kept (Map UX review, 14 Dec, section 5): only reviewed places of the archive (PH), no geocoder; a place
   is outlined only when its name is exactly that country, state or county AND its own map point lies inside that
   boundary (a stated state must match too), so a town is never drawn as its county and a misplaced point is never
   "confirmed" by an outline; a bounding box or centroid is never turned into a boundary; every outline says
   "Modern boundary" on the map beside it, because these are today's lines, not the borders of the family's time.
   Solid plum line on a light casing: not the dashed style of an uncertain journey. Only outline shapes go into the
   page: coordinates rounded to 3 places and simplified. */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const gi = process.argv.indexOf('--geo');
const GEO = gi > 0 ? process.argv[gi + 1] : null;
const TAG = 'place-outlines-14dec';
if (!GEO) { console.error('usage: node tools/place_outlines_14dec.js --geo DIR [--check]'); process.exit(2); }

function literal(src, marker) {
  const at = src.indexOf(marker); if (at < 0) throw new Error('not found: ' + marker);
  const i = src.slice(at).search(/[\[{]/) + at;
  let d = 0, q = null, k = i;
  for (; k < src.length; k++) {
    const c = src[k];
    if (q) { if (c === '\\') { k++; continue; } if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === '`') { q = c; continue; }
    if (c === '[' || c === '{') d++;
    else if (c === ']' || c === '}') { d--; if (d === 0) break; }
  }
  return Function('"use strict"; return (' + src.slice(i, k + 1) + ');')();
}
const read = (f) => JSON.parse(fs.readFileSync(path.join(GEO, f), 'utf8'));
const STATES = { '01': 'Alabama', '02': 'Alaska', '04': 'Arizona', '05': 'Arkansas', '06': 'California', '08': 'Colorado', '09': 'Connecticut', '10': 'Delaware', '11': 'District of Columbia', '12': 'Florida', '13': 'Georgia', '15': 'Hawaii', '16': 'Idaho', '17': 'Illinois', '18': 'Indiana', '19': 'Iowa', '20': 'Kansas', '21': 'Kentucky', '22': 'Louisiana', '23': 'Maine', '24': 'Maryland', '25': 'Massachusetts', '26': 'Michigan', '27': 'Minnesota', '28': 'Mississippi', '29': 'Missouri', '30': 'Montana', '31': 'Nebraska', '32': 'Nevada', '33': 'New Hampshire', '34': 'New Jersey', '35': 'New Mexico', '36': 'New York', '37': 'North Carolina', '38': 'North Dakota', '39': 'Ohio', '40': 'Oklahoma', '41': 'Oregon', '42': 'Pennsylvania', '44': 'Rhode Island', '45': 'South Carolina', '46': 'South Dakota', '47': 'Tennessee', '48': 'Texas', '49': 'Utah', '50': 'Vermont', '51': 'Virginia', '53': 'Washington', '54': 'West Virginia', '55': 'Wisconsin', '56': 'Wyoming' };

// countries whose border today is a different country from the one the family left: kept as a ring, never outlined
// (Ireland was one country until 1921; Germany's border moved in 1871, 1919 and 1945; Prussia, Bohemia, Moravia and
// Austria-Hungary don't exist now)
const REDRAWN = ['Ireland', 'Germany', 'Poland', 'Czechia', 'Czech Republic', 'Austria', 'Hungary', 'Russia', 'Ukraine', 'Denmark'];
const polys = (g) => g.type === 'Polygon' ? [g.coordinates] : g.type === 'MultiPolygon' ? g.coordinates : [];
function inRing(x, y, r) { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, yi] = r[i], [xj, yj] = r[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; }
const contains = (g, lng, lat) => polys(g).some((p) => inRing(lng, lat, p[0]) && !p.slice(1).some((h) => inRing(lng, lat, h)));
function dp(pts, tol) {   // Douglas-Peucker
  if (pts.length < 4) return pts;
  const keep = new Uint8Array(pts.length); keep[0] = keep[pts.length - 1] = 1;
  const st = [[0, pts.length - 1]];
  while (st.length) {
    const [a, b] = st.pop(); let m = -1, md = tol;
    const [ax, ay] = pts[a], [bx, by] = pts[b], dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1e-12;
    for (let i = a + 1; i < b; i++) { const d = Math.abs(dy * pts[i][0] - dx * pts[i][1] + bx * ay - by * ax) / L; if (d > md) { md = d; m = i; } }
    if (m > 0) { keep[m] = 1; st.push([a, m], [m, b]); }
  }
  return pts.filter((p, i) => keep[i]);
}
const area = (r) => { let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += (r[j][0] + r[i][0]) * (r[j][1] - r[i][1]); return Math.abs(s / 2); };
function shape(g, tol, minArea) {   // outer rings only, as Leaflet [lat, lng], simplified and rounded
  return polys(g).map((p) => p[0]).filter((r) => area(r) >= minArea)
    .map((r) => { const h = Math.floor(r.length / 2); return dp(r.slice(0, h + 1), tol).concat(dp(r.slice(h), tol).slice(1)); }).map((r) => r.map(([x, y]) => [Math.round(y * 1000) / 1000, Math.round(x * 1000) / 1000])).filter((r) => r.length >= 4);
}

const countries = read('ne_50m_admin_0_countries.geojson').features;
const states = read('ne_50m_admin_1_states_provinces.geojson').features.filter((f) => f.properties.iso_a2 === 'US');
const counties = read('counties-5m.json').features;

const file = path.join(ROOT, 'storymap.html');
const sm = fs.readFileSync(file, 'utf8');
const PH = literal(sm, 'const PH = ');
const OUT = {}; const log = [];
PH.forEach((p) => {
  const n = String(p.n || '').trim();
  let hit = null;
  const c = !REDRAWN.includes(n) && countries.find((f) => f.properties.NAME === n || f.properties.NAME_LONG === n);
  if (c && contains(c.geometry, p.lng, p.lat)) hit = { k: 'country', r: shape(c.geometry, 0.04, 0.05) };
  const s = !hit && states.find((f) => f.properties.name === n);
  if (s && contains(s.geometry, p.lng, p.lat)) hit = { k: 'state', r: shape(s.geometry, 0.02, 0.01) };
  const m = !hit && n.match(/^([A-Z][A-Za-z.' -]+?) County(?:, ([A-Za-z ]+))?$/);
  if (m) {
    const f = counties.find((f) => f.properties.LSAD === 'County' && f.properties.NAME === m[1] && contains(f.geometry, p.lng, p.lat));
    if (f && (!m[2] || STATES[f.properties.STATE] === m[2].trim())) hit = { k: 'county', r: shape(f.geometry, 0.0005, 0) };
  }
  if (hit && hit.r.length) { OUT[p.id] = hit; log.push(p.id + ' ' + hit.k); }
});

const STYLE = `<style id="${TAG}">
  /* Council map review pass 3b (tools/place_outlines_14dec.js): the picked place's outline and its "Modern boundary" note */
  .leaflet-tooltip.ffo-tip { padding: 2px 8px; border: 1px solid #351f38; border-radius: 999px; background: #fff; color: #2a1a2c; font: 600 12px Inter, system-ui, sans-serif; box-shadow: none; }
  .leaflet-tooltip.ffo-tip::before { display: none; }
</style>
`;
const SCRIPT = `<script id="${TAG}-js">
/* Council map review pass 3b (tools/place_outlines_14dec.js): outlines for places that are a country, US state or county.
   Modern boundaries (Natural Earth; US Census 2017), simplified. A town keeps its ring: it is never drawn as an area. */
(function () {
  const OUT = ${JSON.stringify(OUT)};
  const WHAT = { country: 'Modern border', state: 'Modern state boundary', county: 'Modern county boundary' };
  let grp = null;
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  function clear() { if (grp) { try { map.removeLayer(grp); } catch (e) {} grp = null; } }
  document.addEventListener('ff-place-shown', (ev) => {
    clear();
    const d = ev.detail || {}, o = d.id && OUT[d.id];
    const name = document.querySelector('#ph-panel .ph-name');
    if (name) { const old = name.querySelector('.ffo-sr'); if (old) old.remove(); }
    if (!o || typeof map === 'undefined') return;
    // its own pane: Places hides the journeys' overlay pane, and the outline sits under the place dots
    if (!map.getPane('ffoPane')) { const pn = map.createPane('ffoPane'); pn.style.zIndex = 450; pn.style.pointerEvents = 'none'; }
    if (!map.getPane('ffoTip')) { const pt = map.createPane('ffoTip'); pt.style.zIndex = 650; pt.style.pointerEvents = 'none'; }
    grp = L.layerGroup();
    L.polygon(o.r, { color: '#fff', weight: 6, opacity: 0.9, fill: false, interactive: false, pane: 'ffoPane' }).addTo(grp);
    const line = L.polygon(o.r, { color: '#351f38', weight: 2.5, opacity: 1, fillColor: '#351f38', fillOpacity: 0.07, interactive: false, pane: 'ffoPane' }).addTo(grp);
    const b = line.getBounds();
    L.tooltip({ permanent: true, direction: 'top', className: 'ffo-tip', offset: [0, -2], pane: 'ffoTip' }).setLatLng([b.getNorth(), b.getCenter().lng]).setContent(WHAT[o.k]).addTo(grp);
    grp.addTo(map);
    if (name) { const s = document.createElement('span'); s.className = 'ffo-sr'; s.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap'; s.textContent = ' (outlined on the map: ' + WHAT[o.k].toLowerCase() + ')'; name.appendChild(s); }
    if (!d.quiet) setTimeout(() => { try { map.flyToBounds(b, { padding: [40, 40], maxZoom: 9, duration: 0.8, animate: !still() }); } catch (e) {} }, 0);
  });
})();
</script>
`;

// the Places panel tells the page which place it shows, and when it closes
const HOOKS = [
  ["    if (!quiet && !wide()) panel.scrollIntoView(", "    try { document.dispatchEvent(new CustomEvent('ff-place-shown', { detail: { id: p.id, quiet: !!quiet } })); } catch (e) {}   /* place-outlines-14dec */\n    if (!quiet && !wide()) panel.scrollIntoView("],
  ["    on = false; btn.setAttribute('aria-pressed', 'false');\n    map.removeLayer(layer);", "    on = false; btn.setAttribute('aria-pressed', 'false');\n    map.removeLayer(layer); try { document.dispatchEvent(new CustomEvent('ff-place-shown', { detail: {} })); } catch (e) {}   /* place-outlines-14dec */"],
];
let src = sm;
HOOKS.forEach(([a, b]) => { if (src.includes(b)) return; if (src.split(a).length !== 2) throw new Error('Places hook not found: ' + a.slice(0, 60)); src = src.replace(a, b); });
function put(out, tag, kind, text) {
  const open = `<${kind} id="${tag}">`, start = out.indexOf(open);
  if (start < 0) { const i = out.lastIndexOf('</body>'); return out.slice(0, i) + text + out.slice(i); }
  const end = out.indexOf(`</${kind}>\n`, start) + `</${kind}>\n`.length;
  return out.slice(0, start) + text + out.slice(end);
}
let out = put(src, TAG, 'style', STYLE);
out = put(out, TAG + '-js', 'script', SCRIPT);
if (CHECK) { if (out !== sm) { console.error('storymap.html is out of date: run node tools/place_outlines_14dec.js --geo DIR'); process.exit(1); } console.log('ok'); process.exit(0); }
if (out !== sm) fs.writeFileSync(file, out);
console.log(`storymap.html: ${log.length} of ${PH.length} places outlined${out === sm ? ' (no change)' : ''}: ${log.join(', ')}`);
