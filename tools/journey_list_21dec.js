#!/usr/bin/env node
/* Journey maps tidy-up (Halley 21 Dec 2026, on Clint's "Up the road and home again"):
   1. "these summaries are all over the place": every journey page loads journeys v1.9.2, whose list lines follow one
      pattern (the years, then the place or "from to to" in the short place form) and are never cut short. The full
      date stays on the open card. On the highway page each place also names its state (place-names rule: town, state).
   2. The small print under each list loses its process notes ("Press play…", "placed roughly, for the drawing only");
      the play button and the map show those (visitor-text rule).
   3. "only four frogs is a background layer, i want canvas terrain and satellite here too": the highway page gets the
      same map styles as the other journey maps (engine journey-styles), its places drawn in the web map's projection
      when a tile style is picked. The line view (?view=line) is a diagram and keeps Four Frogs only.
   4. "i didn't see it under discoveries": Discoveries gets a "Family journey maps" block, one map at a time with ‹ ›,
      listing every closer-look map of this archive (from map-layers-data.js), so each is one tap away.
   Safe to rerun:  node tools/journey_list_21dec.js [--check]   (identical in all three archives; run version_tags.py after). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check');
const JV = 'v1.9.2', STYLES = '/assets/engine/journey-styles-1.0.1.js';
let bad = 0; const out = [];
function save(f, s, o) { if (o === s) return; if (CHECK) { console.error(f + ': would change'); bad++; } else fs.writeFileSync(path.join(ROOT, f), o); out.push(f); }

// 1 + 2: every journey page
fs.readdirSync(ROOT).filter((f) => f.endsWith('.html')).sort().forEach((f) => {
  const s = fs.readFileSync(path.join(ROOT, f), 'utf8');
  if (!/\/assets\/engine\/v[\d.]+\/journeys\.js/.test(s)) return;
  let o = s.replace(/\/assets\/engine\/v[\d.]+\/journeys\.(js|css)/g, '/assets/engine/' + JV + '/journeys.$1');
  o = o.replace(/(<p class="j-fine"[^>]*>)([\s\S]*?)(<\/p>)/g, (m, a, t, b) =>
    a + t.replace(/\s*[^.]*(?:Press play|for the drawing only)[^.]*\./g, '').trim() + b);
  // 3: the highway page (Clint's archive): map styles and states on its places
  if (o.includes('/*HIGHWAY-START*/')) {
    const TAG = '<script data-jsty="1" id="hw-land">';
    const LAND = TAG + "/* map styles (tools/journey_list_21dec.js): the highway's own drawing in journey-styles terms; not in the line view */\n" +
      "if (new URLSearchParams(location.search).get('view') !== 'line') window.DISCOVERY_LAND = { w: 0, h: 0, d: '', lng0: -85.9, lat1: 39.75, k: Math.cos(38.25 * Math.PI / 180) * 100 };</script>\n" +
      '<style data-jsty="1">.jmap .j-mapbox.jsty-tiles svg#map .j-river{display:none}</style>\n' +   // the web map draws the real river
      '<link rel="stylesheet" href="vendor/leaflet/leaflet.css" data-jsty="1" />\n<script src="vendor/leaflet/leaflet.js" data-jsty="1"></script>\n<script src="' + STYLES + '" data-jsty="1"></script>\n';
    // already in place (version_tags.py may have stamped ?v= on the tags, which is kept): leave it
    const placed = o.includes(LAND.split('\n').slice(0, 3).join('\n') + '\n') && new RegExp('<script src="' + STYLES.replace(/[.\/]/g, '\\$&') + '(\\?v=[\\w.-]*)?" data-jsty="1"><\\/script>\\n<script>\\n\\/\\*HIGHWAY-START').test(o);
    if (!placed) {
      o = o.split('\n').filter((l) => !/ data-jsty="1"/.test(l) && !/^if \(new URLSearchParams\(location\.search\)\.get\('view'\) !== 'line'\) window\.DISCOVERY_LAND/.test(l)).join('\n');
      o = o.replace('<script>\n/*HIGHWAY-START*/', LAND + '<script>\n/*HIGHWAY-START*/');
    }
    const OLD_XY = 'function xy(la, lo) { return [(lo - LON0) * K * 100, (LAT1 - la) * 100]; }';
    const NEW_XY = 'var DL = window.DISCOVERY_LAND; function xy(la, lo) { return DL && DL.merc ? [(lo - LON0) * K * 100, (DL.merc(LAT1) - DL.merc(la)) * K * 100] : [(lo - LON0) * K * 100, (LAT1 - la) * 100]; }   // DL.merc: a tile map style (journey-styles)';
    o = o.split(OLD_XY).join(NEW_XY);
    const OLD_FT = "from: P[first].n, to: stop ? '' : (t.to || P[turn].n) + (back ? ' and back' : ''),";
    const NEW_FT = "from: at(first), to: stop ? '' : (t.to || at(turn)) + (back ? ' and back' : ''),";
    o = o.split(OLD_FT).join(NEW_FT);
    const OLD_RG = "function region(k) { return P[k].la > 38.99 ? 'Ohio' : 'Kentucky'; }";
    const NEW_RG = OLD_RG + "\n  function at(k) { return P[k].n.replace(/\\s*\\(.*?\\)\\s*$/, '') + ', ' + region(k); }   // town, state (place-names rule)";
    if (!o.includes(NEW_RG)) o = o.split(OLD_RG).join(NEW_RG);
    [NEW_XY, NEW_FT, NEW_RG, STYLES].forEach((x) => { if (!o.includes(x)) { console.error(f + ': could not place ' + x.slice(0, 50)); bad++; } });
  }
  save(f, s, o);
});

// 4: Discoveries, "Family journey maps"
(function () {
  const f = 'discoveries.html', p = path.join(ROOT, f), dl = path.join(ROOT, 'map-layers-data.js');
  if (!fs.existsSync(p) || !fs.existsSync(dl)) return;
  const s = fs.readFileSync(p, 'utf8');
  const D = JSON.parse(fs.readFileSync(dl, 'utf8').match(/= (\{[\s\S]*?\});\s*\n/)[1]);
  const maps = D.layers.filter((l) => /^[\w-]+\.html$/.test(l.href || '') && fs.existsSync(path.join(ROOT, l.href))).map((l) => {
    const b = {}; (l.journeys || l.items || []).forEach((j) => { [j.group].concat(j.groups || [], j.b || []).forEach((k) => { if (k) b[k] = 1; }); });
    const n = (l.journeys || l.items || []).length, u = l.unit || 'journey';
    return { t: l.title, s: l.sub && l.sub !== l.title ? l.sub : '', n: u === 'journey' ? 'One family at a time' : n + ' ' + (n === 1 ? u : u + 's'), h: l.href, b: Object.keys(b) };
  });
  const TAG = 'disc-journey-maps-21dec';
  const BLOCK = `<script id="${TAG}">
/* Family journey maps on Discoveries (tools/journey_list_21dec.js; Halley 21 Dec 2026: "i didn't see it under discoveries").
   One closer-look map at a time, in the same kind of block as the others; the branches picked on the page are respected. */
(function () {
  var MAPS = ${JSON.stringify(maps)};
  function go() {
    var dz = document.getElementById('dz'); if (!dz) return;
    if (document.getElementById('dz-maps')) return;
    var c = document.createElement('section'); c.className = 'dz-card'; c.id = 'dz-maps'; c.setAttribute('aria-labelledby', 'dz-maps-h');
    c.innerHTML = '<div class="dz-head"><h2 id="dz-maps-h"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M5 10l9-4 12 4 9-4v24l-9 4-12-4-9 4z" fill="none" stroke="#ffda8a" stroke-width="2.6" stroke-linejoin="round"/><path d="M14 6v24M26 10v24" stroke="#f4cb69" stroke-width="2"/></svg>Family journey maps</h2>' +
      '<span class="dz-nav"><button type="button" class="dz-prev" aria-label="Previous map">&#8249;</button><span class="dz-pos" aria-live="polite"></span><button type="button" class="dz-next" aria-label="Next map">&#8250;</button></span></div>' +
      '<div class="dz-row"><div class="dz-board" aria-hidden="true"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M6 30c6-10 12-4 16-12s8-8 12-10" fill="none" stroke="#ffda8a" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="1 5"/><circle cx="6" cy="30" r="3" fill="#ffda8a"/><circle cx="34" cy="8" r="3" fill="#ffe9b8"/></svg><b class="dz-t"></b></div>' +
      '<div class="dz-copy"><p class="q"></p><p class="dz-acts"><a class="dz-more" href="storymap.html#journeys">See every map</a></p></div><a class="dz-go" href="#">Open this map</a></div>';
    dz.appendChild(c);
    var i = 0, list = MAPS, row = c.querySelector('.dz-row');
    function $(s) { return c.querySelector(s); }
    function picked() { try { return (window.FFExplore && FFExplore.branches ? FFExplore.branches() : window.FFLines && FFLines.branches ? FFLines.branches() : []) || []; } catch (e) { return []; } }
    function filter() {
      var b = picked(), S = window.FFShare;
      list = MAPS.filter(function (m) { return !m.b.length || m.b.some(function (k) {
        if (S && S.on && S.known.indexOf(k) >= 0 && S.keys.indexOf(k) < 0) return false;   // a branch share: same rule as the mysteries block
        return !b.length || b.indexOf(k) >= 0; }); });
      c.hidden = !list.length; i = Math.min(i, Math.max(0, list.length - 1));
    }
    function draw(m) { $('.dz-t').textContent = m.t; $('.q').textContent = (m.s ? m.s + ' \\u00b7 ' : '') + m.n; $('.dz-go').href = m.h; $('.dz-go').setAttribute('aria-label', 'Open this map: ' + m.t); }
    function show() { if (!list.length) return; i = (i + list.length) % list.length; $('.dz-pos').textContent = (i + 1) + ' of ' + list.length; $('.dz-prev').disabled = $('.dz-next').disabled = list.length < 2; draw(list[i]); }
    // the block keeps the height of its tallest map, so nothing below moves as you step (fixed rule)
    var rt = 0; function reserve() { if (!list.length || !row.offsetParent) return; row.style.minHeight = ''; var h = 0; list.forEach(function (m) { draw(m); h = Math.max(h, Math.ceil(row.getBoundingClientRect().height)); }); row.style.minHeight = h + 'px'; draw(list[i]); }
    addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(reserve, 150); });
    $('.dz-prev').onclick = function () { i--; show(); }; $('.dz-next').onclick = function () { i++; show(); };
    filter(); show(); reserve();
    document.addEventListener('ff-family-change', function () { filter(); show(); reserve(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
</script>`;
  const re = new RegExp(`<script id="${TAG}">[\\s\\S]*?<\\/script>\\n`);
  let o = s;
  if (re.test(o)) o = o.replace(re, () => BLOCK + '\n');
  else { const at = o.lastIndexOf('</body>'); o = o.slice(0, at) + BLOCK + '\n' + o.slice(at); }
  save(f, s, o);
})();
console.log((CHECK ? 'checked' : 'journey list') + (out.length ? ': ' + out.join(', ') : ': no change'));
process.exit(bad ? 1 : 0);
