// Draws the North Atlantic coastline used by the small maps on the Discoveries
// "Crossings" page, and writes it to discoveries_land.json beside this file.
// Only needs rerunning if the map's frame changes. 12 Dec 2026: frame widened to 14..78 N so Across the ocean can show
// Wisconsin to the Volga on a wide screen without bare sea above and below the coastline.
//   npm install world-atlas@2 topojson-client@3   (in any scratch folder)
//   node /path/to/tools/discoveries_land.js       (run from that scratch folder)
// Data: Natural Earth 1:110m land (public domain), via the world-atlas package.
const fs = require('fs'), path = require('path');
const topo = require(path.resolve('node_modules/topojson-client'));
const w = JSON.parse(fs.readFileSync(path.resolve('node_modules/world-atlas/land-110m.json'), 'utf8'));
const land = topo.feature(w, w.objects.land);
const L0 = -118, L1 = 52, B0 = 14, B1 = 78, K = Math.cos(50 * Math.PI / 180);
const X = (l) => (l - L0) * K, Y = (l) => B1 - l;
function clip(ring) {
  const edges = [
    [(p) => p[0] >= L0, (a, b) => [L0, a[1] + (b[1] - a[1]) * (L0 - a[0]) / (b[0] - a[0])]],
    [(p) => p[0] <= L1, (a, b) => [L1, a[1] + (b[1] - a[1]) * (L1 - a[0]) / (b[0] - a[0])]],
    [(p) => p[1] >= B0, (a, b) => [a[0] + (b[0] - a[0]) * (B0 - a[1]) / (b[1] - a[1]), B0]],
    [(p) => p[1] <= B1, (a, b) => [a[0] + (b[0] - a[0]) * (B1 - a[1]) / (b[1] - a[1]), B1]]];
  let out = ring;
  for (const [inside, cut] of edges) {
    const src = out; out = [];
    for (let k = 0; k < src.length; k++) {
      const a = src[k], b = src[(k + 1) % src.length];
      if (inside(a)) { out.push(a); if (!inside(b)) out.push(cut(a, b)); } else if (inside(b)) out.push(cut(a, b));
    }
    if (!out.length) break;
  }
  return out;
}
let d = '';
function drawRing(ring) {
  const r = clip(ring);
  if (r.length < 3) return;
  const pts = [];
  for (const p of r) {
    const q = [Math.round(X(p[0]) * 10) / 10, Math.round(Y(p[1]) * 10) / 10], last = pts[pts.length - 1];
    if (!last || last[0] !== q[0] || last[1] !== q[1]) pts.push(q);
  }
  if (pts.length >= 3) d += 'M' + pts.map((p) => p[0] + ' ' + p[1]).join('L') + 'Z';
}
const feats = land.features ? land.features : [land];
for (const g of feats) {
  const geom = g.geometry || g;
  const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.coordinates;
  for (const poly of polys) {
    // A ring that crosses the 180th meridian (Russia's far east) is unwrapped first,
    // or its closing edge would draw a band of land right across the Atlantic.
    const ring = poly[0].slice(0, -1).map((p) => [p[0], p[1]]);
    for (let k = 1; k < ring.length; k++) {
      while (ring[k][0] - ring[k - 1][0] > 180) ring[k][0] -= 360;
      while (ring[k][0] - ring[k - 1][0] < -180) ring[k][0] += 360;
    }
    for (const shift of [0, -360, 360]) drawRing(ring.map((p) => [p[0] + shift, p[1]]));
  }
}
const out = { lng0: L0, lng1: L1, lat0: B0, lat1: B1, k: Math.round(K * 1e6) / 1e6, w: Math.round((L1 - L0) * K * 10) / 10, h: B1 - B0, d };
fs.writeFileSync(path.join(__dirname, 'discoveries_land.json'), JSON.stringify(out));
console.log('wrote discoveries_land.json, path length', d.length);
