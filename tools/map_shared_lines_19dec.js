#!/usr/bin/env node
/* Shared routes drawn as thin side-by-side lines (Halley 19 Dec 2026, "no line for aronson?", then yes: Berg brown and
   Aronson in its own colour, side by side, and Aronson in the map key).
   When two or more family lines made the same move (Aronson's only moves are hops Berg also made), the map drew one hop
   in the branch colour labelled "Berg + Aronson", so Aronson had no line and no key entry. Now such a hop is drawn as one
   thin line per family line, each in that line's own colour, lying side by side along the route; the key lists every line
   that is drawn. The first line's stroke stays the clickable one (same story card, "Berg + Aronson"); the others follow
   it (shown, hidden, faded, played and brought to front with it).
   Safe to rerun:  node tools/map_shared_lines_19dec.js [--check]   (identical in all three archives). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check'), TAG = 'map-shared-lines-19dec';
const EDITS = [
  ['if (entries[at].lines.length > 1) { hop.color = BRANCH_META[branchKey].color; hop.shared = entries[at].lines.slice(); }',
   'if (entries[at].lines.length > 1) { const tl = lineTintsFor(branchKey); hop.shared = entries[at].lines.slice(); hop.sharedCols = hop.shared.map((l) => tl[l] || BRANCH_META[branchKey].color); hop.color = hop.sharedCols[0]; }   // side by side: tools/map_shared_lines_19dec.js'],
  // the map key lists the colours of every line drawn, the side-by-side ones too (tools/map_key_colours_16dec.js block)
  ["try { drawn = new Set(arcPolylines.map((q) => String((q._data || {}).color || '').toLowerCase()).filter(Boolean)); } catch (e) {}",
   "try { drawn = new Set([].concat.apply([], arcPolylines.map((q) => [(q._data || {}).color].concat((q._data || {}).sharedCols || []))).map((c) => String(c || '').toLowerCase()).filter(Boolean)); } catch (e) {}"]
];
const BLOCK = `<script id="${TAG}-js">
/* tools/map_shared_lines_19dec.js: a move made by several family lines is drawn as thin lines side by side, one per line */
(function () {
  if (typeof L === 'undefined' || !L.Polyline) return;
  // the stroke is moved sideways by off px, at right angles to the route, after Leaflet projects it (so it holds at every zoom)
  function offsetRings(rings, off) {
    rings.forEach((ring) => {
      const n = ring.length; if (n < 2 || !off) return;
      const src = ring.map((p) => p.clone());
      for (let i = 0; i < n; i++) {
        const a = src[Math.max(0, i - 1)], b = src[Math.min(n - 1, i + 1)];
        const dx = b.x - a.x, dy = b.y - a.y, len = Math.sqrt(dx * dx + dy * dy) || 1;
        ring[i].x = src[i].x - dy / len * off; ring[i].y = src[i].y + dx / len * off;
      }
    });
  }
  function shift(poly, off) {
    poly._ffOff = off;
    poly._project = function () { L.Polyline.prototype._project.call(this); offsetRings(this._rings || [], this._ffOff);
      if (this._pxBounds) { const pad = Math.abs(this._ffOff) + 1; this._pxBounds = L.bounds(this._pxBounds.min.subtract([pad, pad]), this._pxBounds.max.add([pad, pad])); } };
  }
  function sideBySide(poly) {
    const d = poly._data || {}, cols = d.sharedCols;
    if (!cols || cols.length < 2 || poly._ffMates) return;
    const base = poly._baseStyle || poly.options, w = +base.weight || 3, thin = Math.max(2.5, Math.round(w * 0.75 * 10) / 10), k = thin / w;
    const offs = cols.map((c, i) => (i - (cols.length - 1) / 2) * thin);
    poly._ffK = k;
    if (poly._baseStyle) { poly._baseStyle.weight = thin; poly._baseStyle.color = cols[0]; }
    poly.setStyle({ weight: thin, color: cols[0] });
    shift(poly, offs[0]);
    poly._ffMates = cols.slice(1).map((c, i) => {
      const m = L.polyline(poly.getLatLngs(), Object.assign({}, poly.options, { color: c, weight: thin, interactive: false }));
      m._ffCol = c; shift(m, offs[i + 1]); return m;
    });
    const mates = poly._ffMates;
    const setStyle = poly.setStyle;
    poly.setStyle = function (s) {
      s = s || {}; const t = Object.assign({}, s); if (t.weight != null) t.weight = Math.max(1.5, t.weight * k);
      if (t.color != null) t.color = cols[0];
      setStyle.call(this, t);
      mates.forEach((m) => m.setStyle(Object.assign({}, t, { color: m._ffCol })));
      return this;
    };
    const setLatLngs = poly.setLatLngs;
    poly.setLatLngs = function (ll) { setLatLngs.call(this, ll); mates.forEach((m) => m.setLatLngs(ll)); return this; };
    const front = poly.bringToFront;
    poly.bringToFront = function () { front.call(this); mates.forEach((m) => { if (m._map) m.bringToFront(); }); return this; };
    const back = poly.bringToBack;
    poly.bringToBack = function () { mates.forEach((m) => { if (m._map) m.bringToBack(); }); back.call(this); return this; };
    poly.on('add', function () { const map = this._map; mates.forEach((m) => { if (!m._map) m.addTo(map); m.setStyle(Object.assign({}, this.options, { color: m._ffCol, interactive: false })); }); });
    poly.on('remove', () => mates.forEach((m) => m.remove()));
    if (poly._map) { const map = poly._map; poly._project(); poly.redraw(); mates.forEach((m) => m.addTo(map)); }
  }
  window.ffSideBySide = sideBySide;
  function all() {
    try { (typeof arcPolylines !== 'undefined' ? arcPolylines : []).forEach(sideBySide); } catch (e) {}
    try { (typeof compactArcPolylines !== 'undefined' ? compactArcPolylines : []).forEach(sideBySide); } catch (e) {}
  }
  if (typeof buildArcsFrom === 'function') { const ba = window.buildArcsFrom; window.buildArcsFrom = function () { const r = ba.apply(this, arguments); all(); return r; }; }
  all();
})();
</script>`;
const FILE = path.join(ROOT, 'storymap.html');
const html = fs.readFileSync(FILE, 'utf8');
let out = html;
EDITS.forEach(([a, b]) => { if (out.includes(a)) out = out.split(a).join(b); });
EDITS.forEach(([a, b]) => { if (!out.includes(b)) { console.error('storymap.html: could not place: ' + b.slice(0, 60)); process.exit(1); } });
const re = new RegExp(`<script id="${TAG}-js">[\\s\\S]*?<\\/script>\\n`);
if (re.test(out)) out = out.replace(re, () => BLOCK + '\n');
else {   // before the line colours block, which keeps itself last before </body>
  const lc = out.indexOf('<style id="line-colours-19dec">'), at = lc >= 0 ? lc : out.lastIndexOf('</body>');
  out = out.slice(0, at) + BLOCK + '\n' + out.slice(at); }
if (CHECK) { if (out !== html) { console.log('storymap.html: would change'); process.exit(1); } console.log('storymap.html: ok'); process.exit(0); }
if (out !== html) { fs.writeFileSync(FILE, out); console.log('storymap.html: updated'); } else console.log('storymap.html: unchanged');
