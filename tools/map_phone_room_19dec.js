#!/usr/bin/env node
/* Room for the map on phones (Council "Map of moves" review, 19 Dec 2026, pasted by Halley: at 320 x 568 with Bigger text
   the map began at pixel 458 and the bottom navigation at 493, leaving 35 px of map; "the entire control row becomes four
   short labels: Map · Show ▾ · Find · Key").  Step 1 of the Council build, phones only (up to 759 px wide):
   - the counts row (ancestors, photos, documents, places) above the map is gone; the same numbers stay in the panel;
   - the controls are one row of four: the page name "Map", "Show ▾" (the Explore patterns menu), "Find" (find a place)
     and "Key" (map key); each is at least 44 px; the accessible names keep the visible word (Show on map, Find a place,
     Map key);
   - zoom in, zoom out, Fit and Map style stand in a column on the map's top right corner instead of a row above it;
   - the pattern Previous / Next arrows move from the row into the pattern card beside the map.
   Wider screens are unchanged (steps 2 and 3 bring the one header row and the panel there).
   Safe to rerun:  node tools/map_phone_room_19dec.js [--check]   (identical in all three archives). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check'), TAG = 'map-phone-room-19dec';
const P = "html body:not(#mpr-x):not(#mpr-y)";
const Q = '@media (max-width: 759px)';
const BLOCK = `<style id="${TAG}">
  /* phones: one row of four labels, map controls on the map (tools/map_phone_room_19dec.js) */
  #mf-tools > .mpr-title { display: none; }
  #mxp-card .mpr-steps { display: none; }
  #ffx-bar .mpr-birth { display: none; }
  ${Q} {
    ${P} #line-filters .ov-counts, ${P} #line-filters .ff-counts { display: none !important; }
    ${P} #line-filters:not(:has(> :not(.ov-counts):not(.ff-counts):not([hidden]))) { display: none !important; }
    ${P} #mf-bar { position: relative !important; z-index: 450; padding: 4px 6px 6px !important; }
    ${P} #mf-tools { position: static !important; display: flex !important; flex-wrap: wrap !important; align-items: center !important; column-gap: 5px !important; row-gap: 6px !important; }
    ${P} #mf-tools > .mpr-title.mpr-tight { display: none !important; }
    ${P} #mf-tools > .mpr-title { display: block; order: -10 !important; margin: 0 2px 0 0; font: 700 17px/44px 'Playfair Display', Georgia, serif; color: #2a1a2c; white-space: nowrap; }
    ${P} #mf-tools > .mxp-wrap, ${P} #mf-tools > #map-pick { order: 1 !important; flex: none !important; width: auto !important; }
    ${P} #mf-tools > #mf-birth { display: none !important; }
    ${P} #ffx-bar .mpr-birth { display: inline-flex !important; }
    ${P} #mf-tools .mxp-arrow { display: none !important; }
    ${P} #mf-tools #map-pick { flex: none !important; margin: 0 !important; display: inline-flex !important; flex-direction: row !important; align-items: center !important; justify-content: center !important; width: auto !important; min-width: 44px !important; max-width: none !important; height: 44px !important; padding: 0 8px !important; font-size: 0 !important; }
    ${P} #mf-tools #map-pick::before { content: "Show \\25be"; font: 600 15px/1 Inter, system-ui, sans-serif; white-space: nowrap; }
    ${P} #mf-tools #mf-places, ${P} #mf-tools #legend-toggle-btn { flex: none !important; min-width: 44px !important; height: 44px !important; padding: 0 8px !important; font-size: 0 !important; gap: 0 !important; justify-content: center !important; }
    ${P} #mf-tools #mf-places { order: 2 !important; }
    ${P} #mf-tools #legend-toggle-btn { order: 3 !important; }
    ${P} #mf-tools #mf-places > *, ${P} #mf-tools #legend-toggle-btn > * { display: none !important; }
    ${P} #mf-tools #mf-places::before { content: "Find"; font: 600 15px/1 Inter, system-ui, sans-serif; }
    ${P} #mf-tools #legend-toggle-btn::before { content: "Key"; font: 600 15px/1 Inter, system-ui, sans-serif; }
    ${P} #mf-tools > :not(.mpr-title):not(.mxp-wrap):not(#map-pick):not(#mf-birth):not(#mf-places):not(#legend-toggle-btn):not(.mc-row) { order: 5 !important; flex-basis: 100% !important; }
    /* zoom in, zoom out, Fit, Map style: a column on the map's top right corner (the map starts where the bar ends) */
    ${P} #mf-tools > .mc-row { position: absolute !important; top: calc(100% + 10px) !important; right: 10px !important; left: auto !important;
      display: flex !important; flex-direction: column !important; align-items: flex-end !important; gap: 6px !important; width: auto !important; margin: 0 !important; padding: 0 !important; background: none !important; border: 0 !important; z-index: 2; }
    ${P} #mf-tools > .mc-row > * { margin: 0 !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom, ${P} #mf-tools > .mc-row .ffs-ctl { display: flex !important; flex-direction: column !important; gap: 0 !important; box-shadow: 0 1px 4px rgba(0,0,0,.25) !important; border-radius: 10px !important; overflow: visible !important; background: #fff !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom a, ${P} #mf-tools > .mc-row .ffs-ctl > button { width: 44px !important; height: 44px !important; border-radius: 0 !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom a:first-child, ${P} #mf-tools > .mc-row .ffs-ctl > button:first-child { border-radius: 10px 10px 0 0 !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom a:last-child, ${P} #mf-tools > .mc-row .ffs-ctl > button:last-child { border-radius: 0 0 10px 10px !important; }
    #mxp-card .mpr-steps { display: flex; gap: 6px; margin-top: 8px; }
    #mxp-card .mpr-steps button { flex: 1 1 0; min-height: 44px; border: 1px solid #e4dccf; border-radius: 10px; background: #fff; color: #2a1a2c; font: 600 15px/1.2 Inter, system-ui, sans-serif; cursor: pointer; }
    #mxp-card .mpr-steps button[hidden] { display: none; }
    #mxp-card .mpr-steps button:focus-visible { outline: 3px solid #b79fba; outline-offset: 2px; }
  }
</style>
<script id="${TAG}-js">
/* tools/map_phone_room_19dec.js: phone labels keep the visible word in their accessible names; pattern steps in the card */
(function () {
  const mq = window.matchMedia('(max-width: 759px)');
  const NAMES = { 'mf-places': 'Find a place', 'legend-toggle-btn': 'Map key' };
  function pickName(pick) {
    if (!mq.matches) { if (pick.dataset.mprName) { const o = pick.dataset.mprOld; delete pick.dataset.mprName; delete pick.dataset.mprOld; if (o) pick.setAttribute('aria-label', o); else pick.removeAttribute('aria-label'); } return; }
    const cur = pick.getAttribute('aria-label') || '';
    if (cur === pick.dataset.mprName) return;
    pick.dataset.mprOld = cur;   // what the menu script last set ("Explore patterns: <name>" while a pattern is on the map)
    const p = cur.replace(/^Explore patterns:?\\s*/, '');
    pick.dataset.mprName = 'Show on map' + (p ? ': ' + p : '');
    pick.setAttribute('aria-label', pick.dataset.mprName);
  }
  function label() {
    const tools = document.getElementById('mf-tools'); if (!tools) return false;
    if (!tools.querySelector(':scope > .mpr-title')) { const t = document.createElement('span'); t.className = 'mpr-title'; t.setAttribute('aria-hidden', 'true'); t.textContent = 'Map'; tools.prepend(t); }
    Object.keys(NAMES).forEach((id) => { const b = document.getElementById(id); if (!b) return;
      if (mq.matches) { if (!b.hasAttribute('data-mpr')) { b.setAttribute('data-mpr', b.getAttribute('aria-label') || ''); b.setAttribute('aria-label', NAMES[id]); } }
      else if (b.hasAttribute('data-mpr')) { const o = b.getAttribute('data-mpr'); b.removeAttribute('data-mpr'); if (o) b.setAttribute('aria-label', o); else b.removeAttribute('aria-label'); } });
    const pick = document.getElementById('map-pick');
    if (pick) { pickName(pick); if (!pick.dataset.mprObs) { pick.dataset.mprObs = '1'; new MutationObserver(() => pickName(pick)).observe(pick, { attributes: true, attributeFilter: ['aria-label'] }); } }
    return !!pick;
  }
  function steps() {
    const c = document.getElementById('mxp-card'); if (!c) return false;
    if (c.querySelector('.mpr-steps')) return true;
    const s = document.createElement('div'); s.className = 'mpr-steps';
    const mk = (txt, cls) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = txt;
      b.addEventListener('click', () => { const a = document.querySelector('#mf-tools .' + cls); if (a) a.click(); }); return b; };
    s.append(mk('\\u2039 Previous pattern', 'mxp-prev'), mk('Next pattern \\u203a', 'mxp-next'));
    const sync = () => { const a = document.querySelector('#mf-tools .mxp-prev'); s.querySelectorAll('button').forEach((b) => { b.hidden = !a || a.hidden; }); };
    c.append(s); sync();
    const w = document.querySelector('#mf-tools .mxp-wrap'); if (w) new MutationObserver(sync).observe(w, { attributes: true, subtree: true, attributeFilter: ['hidden'] });
    return true;
  }
  // Clint's "Birthplaces by generation" view (a button of its own in the row on wider screens) is a choice in Show on phones
  function birth() {
    const b = document.getElementById('mf-birth'); if (!b) return true;
    const row = document.querySelector('#ffx-bar .ffx-row'); if (!row) return false;
    if (row.querySelector('.mpr-birth')) return true;
    const c = document.createElement('button'); c.type = 'button'; c.className = 'ffx-chip mpr-birth'; c.textContent = 'Birthplaces by generation';
    c.addEventListener('click', () => { const d = document.querySelector('#ffx-bar .pick-close'); if (d) d.click(); b.click(); });
    row.append(c); return true;
  }
  // the page name "Map" gives way when the four would not fit on one line (very large text, narrow fonts)
  function tight() {
    const t = document.querySelector('#mf-tools > .mpr-title'), k = document.getElementById('legend-toggle-btn'); if (!t || !k) return;
    t.classList.remove('mpr-tight');
    if (!mq.matches) return;
    const p = document.getElementById('map-pick');
    if (p && k.getBoundingClientRect().top > p.getBoundingClientRect().top + 4) t.classList.add('mpr-tight');
  }
  window.addEventListener('resize', tight);
  let n = 0;
  function go() { const a = label(), b = steps(), c = birth(); tight(); if (!(a && b && c) && ++n < 60) setTimeout(go, 150); }
  if (document.readyState === 'complete') setTimeout(go, 0); else window.addEventListener('load', () => setTimeout(go, 0));
  (mq.addEventListener ? mq.addEventListener('change', label) : mq.addListener(label));
})();
</script>`;
const FILE = path.join(ROOT, 'storymap.html');
let html = fs.readFileSync(FILE, 'utf8');
const re = new RegExp(`<style id="${TAG}">[\\s\\S]*?<\\/script>\\n?`);
// placed before the map extras block, so the tools that keep their own block last before </body> stay as they are
let out = html.replace(re, '');
const anchor = out.indexOf('<style id="map-extras-fold-19dec">');
out = anchor >= 0 ? out.slice(0, anchor) + BLOCK + '\n' + out.slice(anchor) : out.replace(/<\/body>/, BLOCK + '\n</body>');
if (CHECK) { if (out !== html) { console.log('storymap.html: would change'); process.exit(1); } console.log('storymap.html: ok'); process.exit(0); }
if (out !== html) { fs.writeFileSync(FILE, out); console.log('storymap.html: updated'); } else console.log('storymap.html: unchanged');
