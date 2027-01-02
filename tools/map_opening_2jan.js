#!/usr/bin/env node
/* The Map page shows once it is put together, also on a slow computer (2 Jan 2027). Same file in all three archives.
     node tools/map_opening_2jan.js            from the archive's root; safe to run again
     node tools/map_opening_2jan.js --check    exit 1 if storymap.html is out of date
   The shared header keeps every page out of sight while it is being built, but for 2.5 seconds at most. The Map's own scripts
   add its toolbar, its map buttons and its side panel up to a second after the page has loaded, so on a slow computer the map
   appeared first and then moved down as they arrived (Halley's standing rule: nothing jumps). Now the page under the header
   stays out of sight until the toolbar, the map buttons and the family lines are in and have held still for a quarter of a
   second. On a fast computer that is the same moment as before. If it takes longer than the header's own wait, one line says
   the page is opening, and the menu comes back first, as soon as its own buttons are in. Never longer than 6 seconds after loading, or 12 in all, so a part
   that fails can't keep the map away. Opacity, as in the header's own wait, so page scripts can still measure and focus. */
'use strict';
const fs = require('fs'), path = require('path');
const FILE = path.join(path.resolve(__dirname, '..'), 'storymap.html'), CHECK = process.argv.includes('--check');
const A = '<!-- MAP-OPENING-2JAN -->', Z = '<!-- /MAP-OPENING-2JAN -->';
const BLOCK = A + String.raw`<style id="map-opening-2jan">
  html.map-wait body > :not(#ffs):not(script):not(style):not(#map-opening):not(:focus) { opacity: 0 !important; pointer-events: none !important; }
  html.head-wait #ffs .ffs-nav, html.head-wait #ffs .ffs-end { opacity: 0 !important; pointer-events: none !important; }
  #map-opening { display: none; }
  html.map-wait:not(.ffs-wait) #map-opening { display: block; position: fixed; left: 0; right: 0; top: 42%; text-align: center; font: 400 17px/1.4 Inter, system-ui, sans-serif; color: #2a1a2c; pointer-events: none; }
</style><script id="map-opening-2jan-js">
/* the Map page shows once it is put together (tools/map_opening_2jan.js) */
(function () {
  const H = document.documentElement, t0 = Date.now(), $ = (id) => document.getElementById(id);
  let loaded = 0, last = '', same = 0, done = false, hLast = '', hSame = 0;
  H.classList.add('map-wait', 'head-wait');
  const show = () => { if (done) return; done = true; H.classList.remove('map-wait', 'head-wait'); const n = $('map-opening'); if (n) n.remove(); };
  const built = () => { const row = document.querySelector('#mf-tools > .mc-row'); return !!(row && !row.classList.contains('mc-wait') && $('ff-lines') && $('ffs-style')); };
  const where = () => ['mf-bar', 'mf-tools', 'mf-places', 'map-pick', 'legend-toggle-btn', 'view-storymap', 'view-timeline', 'map', 'mf-side', 'mf-side-lines', 'ff-lines', 'ov-panel', 'mf-below'].map((id) => {
    const e = $(id); if (!e) return '-'; const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round).join(); }).join(' ');
  const look = () => {
    if (done) return;
    const now = Date.now();
    if (now - t0 > 12000 || (loaded && now - loaded > 6000)) return show();
    // the header's words come back first, once Account, Bigger text and Tell us are in beside them
    const h = [...document.querySelectorAll('#ffs .ffs-nav, #ffs .ffs-nav > *, #ffs .ffs-end > *')].map((e) => { const r = e.getBoundingClientRect(); return Math.round(r.left) + ',' + Math.round(r.width); }).join(' ');
    if (h === hLast) hSame++; else { hSame = 0; hLast = h; }
    if (loaded && hSame >= 5) H.classList.remove('head-wait');
    const w = where(); if (w === last) same++; else { same = 0; last = w; }
    if (loaded && now - loaded >= 1100 && same >= 5 && built()) show(); else setTimeout(look, 50);
  };
  addEventListener('load', () => { loaded = Date.now(); });
  document.addEventListener('DOMContentLoaded', () => {
    const n = document.createElement('p'); n.id = 'map-opening'; n.setAttribute('role', 'status'); n.textContent = 'Opening the page\u2026'; document.body.appendChild(n);
    look(); });
  setTimeout(show, 12000);
})();
</script>` + Z;
const old = fs.readFileSync(FILE, 'utf8');
const i = old.indexOf(A), j = old.indexOf(Z);
const bare = i >= 0 && j > i ? old.slice(0, i) + old.slice(j + Z.length + 1) : old;
const at = '  <meta charset="UTF-8" />\n';
if (bare.split(at).length !== 2) { console.error('storymap.html: the charset line was not found once'); process.exit(1); }
const neu = bare.replace(at, () => at + BLOCK + '\n');
if (neu === old) console.log('storymap.html: up to date');
else if (CHECK) { console.error('storymap.html: run node tools/map_opening_2jan.js'); process.exit(1); }
else { fs.writeFileSync(FILE, neu); console.log('storymap.html: written'); }
