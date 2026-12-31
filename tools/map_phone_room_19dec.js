#!/usr/bin/env node
/* Room for the map on phones (Council "Map of moves" review, 19 Dec 2026, pasted by Halley: at 320 x 568 with Bigger text
   the map began at pixel 458 and the bottom navigation at 493, leaving 35 px of map; "the entire control row becomes four
   short labels: Map · Show ▾ · Find · Key").  Step 1 of the Council build, phones only (up to 759 px wide):
   - the counts row (ancestors, photos, documents, places) above the map is gone; the same numbers stay in the panel;
   - the controls are one row of four: the page name "Map", "Show ▾" (the Explore patterns menu), "Places" ("Find" until 26 Dec, when the search at the top took that job)
     and "Key" (map key); each is at least 44 px; the accessible names keep the visible word (Show on map, Places,
     Map key);
   - zoom in, zoom out, Fit and Map style stand in a column on the map's top right corner instead of a row above it;
   - the ‹ › arrows stand on both sides of "Show", in one place whatever is on the map (30 Dec; before, the pattern card had its own).
   The menu's name and Clint's "Birthplaces by generation" are tools/map_menu_26dec.js since 26 Dec.
   Safe to rerun:  node tools/map_phone_room_19dec.js [--check]   (identical in all three archives). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check'), TAG = 'map-phone-room-19dec';
const P = "html body:not(#mpr-x):not(#mpr-y)";
const Q = '@media (max-width: 759px)';
const BLOCK = `<style id="${TAG}">
  /* phones: one row of four labels, map controls on the map (tools/map_phone_room_19dec.js) */
  #mf-tools > .mpr-title { display: none; }
  ${Q} {
    ${P} #line-filters .ov-counts, ${P} #line-filters .ff-counts { display: none !important; }
    ${P} #line-filters:not(:has(> :not(.ov-counts):not(.ff-counts):not([hidden]))) { display: none !important; }
    ${P} #mf-bar { position: relative !important; z-index: 450; padding: 4px 6px 6px !important; }
    ${P} #mf-tools { position: static !important; display: flex !important; flex-wrap: wrap !important; align-items: center !important; column-gap: 5px !important; row-gap: 6px !important; }
    ${P} #mf-tools > .mpr-title.mpr-tight { display: none !important; }
    ${P} #mf-tools > .mpr-title { display: block; order: -10 !important; margin: 0 2px 0 0; font: 700 17px/44px 'Playfair Display', Georgia, serif; color: #2a1a2c; white-space: nowrap; }
    ${P} #mf-tools > .mxp-wrap, ${P} #mf-tools > #map-pick { order: 1 !important; flex: none !important; width: auto !important; }
    ${P} #mf-tools > .mxp-wrap { gap: 4px !important; }
    ${P} #mf-tools.mpr-noarrows .mxp-arrow { display: none !important; }
    ${P} #mf-tools #map-pick { flex: none !important; margin: 0 !important; display: inline-flex !important; flex-direction: row !important; align-items: center !important; justify-content: center !important; width: auto !important; min-width: 44px !important; max-width: none !important; height: 44px !important; padding: 0 8px !important; font-size: 0 !important; }
    ${P} #mf-tools #map-pick::before { content: "Show \\25be"; font: 600 15px/1 Inter, system-ui, sans-serif; white-space: nowrap; }
    ${P} #mf-tools #mf-places, ${P} #mf-tools #legend-toggle-btn { flex: none !important; min-width: 44px !important; height: 44px !important; padding: 0 8px !important; font-size: 0 !important; gap: 0 !important; justify-content: center !important; }
    ${P} #mf-tools #mf-places { order: 2 !important; }
    ${P} #mf-tools #legend-toggle-btn { order: 3 !important; }
    ${P} #mf-tools #mf-places > *, ${P} #mf-tools #legend-toggle-btn > * { display: none !important; }
    ${P} #mf-tools #mf-places::before { content: "Places"; font: 600 15px/1 Inter, system-ui, sans-serif; }
    ${P} #mf-tools #legend-toggle-btn::before { content: "Key"; font: 600 15px/1 Inter, system-ui, sans-serif; }
    ${P} #mf-tools > :not(.mpr-title):not(.mxp-wrap):not(#map-pick):not(#mf-places):not(#legend-toggle-btn):not(.mc-row) { order: 5 !important; flex-basis: 100% !important; }
    /* zoom in, zoom out, Fit, Map style: a column on the map's top right corner (the map starts where the bar ends) */
    ${P} #mf-tools > .mc-row { position: absolute !important; top: calc(100% + 10px) !important; right: 10px !important; left: auto !important;
      display: flex !important; flex-direction: column !important; align-items: flex-end !important; gap: 6px !important; width: auto !important; margin: 0 !important; padding: 0 !important; background: none !important; border: 0 !important; z-index: 2; }
    ${P} #mf-tools > .mc-row > * { margin: 0 !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom, ${P} #mf-tools > .mc-row .ffs-ctl { display: flex !important; flex-direction: column !important; gap: 0 !important; box-shadow: 0 1px 4px rgba(0,0,0,.25) !important; border-radius: 10px !important; overflow: visible !important; background: #fff !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom a, ${P} #mf-tools > .mc-row .ffs-ctl > button { width: 44px !important; height: 44px !important; border-radius: 0 !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom a:first-child, ${P} #mf-tools > .mc-row .ffs-ctl > button:first-child { border-radius: 10px 10px 0 0 !important; }
    ${P} #mf-tools > .mc-row .leaflet-control-zoom a:last-child, ${P} #mf-tools > .mc-row .ffs-ctl > button:last-child { border-radius: 0 0 10px 10px !important; }
  }
</style>
<script id="${TAG}-js">
/* tools/map_phone_room_19dec.js: phone labels keep the visible word in their accessible names; pattern steps in the card */
(function () {
  const mq = window.matchMedia('(max-width: 759px)');
  const NAMES = { 'mf-places': 'Places', 'legend-toggle-btn': 'Map key' };
  function label() {
    const tools = document.getElementById('mf-tools'); if (!tools) return false;
    if (!tools.querySelector(':scope > .mpr-title')) { const t = document.createElement('span'); t.className = 'mpr-title'; t.setAttribute('aria-hidden', 'true'); t.textContent = 'Map'; tools.prepend(t); }
    Object.keys(NAMES).forEach((id) => { const b = document.getElementById(id); if (!b) return;
      if (mq.matches) { if (!b.hasAttribute('data-mpr')) { b.setAttribute('data-mpr', b.getAttribute('aria-label') || ''); b.setAttribute('aria-label', NAMES[id]); } }
      else if (b.hasAttribute('data-mpr')) { const o = b.getAttribute('data-mpr'); b.removeAttribute('data-mpr'); if (o) b.setAttribute('aria-label', o); else b.removeAttribute('aria-label'); } });
    const pick = document.getElementById('map-pick');
    return !!pick;
  }
  // the page name "Map" gives way when the four would not fit on one line (very large text, narrow fonts)
  function tight() {
    const t = document.querySelector('#mf-tools > .mpr-title'), k = document.getElementById('legend-toggle-btn'); if (!t || !k) return;
    const tools = t.parentElement; t.classList.remove('mpr-tight'); tools.classList.remove('mpr-noarrows');
    if (!mq.matches) return;
    const p = document.getElementById('map-pick');
    if (p && k.getBoundingClientRect().top > p.getBoundingClientRect().top + 4) t.classList.add('mpr-tight');
    if (p && k.getBoundingClientRect().top > p.getBoundingClientRect().top + 4) tools.classList.add('mpr-noarrows');   // the smallest phones with Bigger text: the menu does it all
  }
  window.addEventListener('resize', tight);
  let n = 0;
  function go() { const a = label(), b = document.querySelector('#mf-tools .mxp-arrow'); tight(); if (!(a && b) && ++n < 60) setTimeout(go, 150); }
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
