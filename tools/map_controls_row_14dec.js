#!/usr/bin/env node
/* Map controls off the map (Halley, 14 Dec 2026: "i want everything on the left of the map off of it"). Same file in all
   three archives; safe to rerun. Run after tools/map_pass2_14dec.py, map_generations_14dec.js and map_key_strip_14dec.js.

     node tools/map_controls_row_14dec.js           # apply
     node tools/map_controls_row_14dec.js --check   # exit 1 if storymap.html is out of date

   Zoom (− +), Fit and Map style leave the map's top-left corner and sit together at the right-hand end of the
   toolbar row above the map, beside Show on map, Places and Map key. The page's own controls are moved, not copied,
   so everything they do stays the same: Leaflet's zoom buttons, Fit (the hidden Reset) and the Map style menu (now
   dropping down under its button). Every target is 44 px. The group keeps the same place on
   every view ("fixed" rule). When it all fits (with room for the Map key strip) the whole toolbar is one line
   (Halley 14 Dec: "can all this be on one line?"); otherwise the controls take their own line above the map. Nothing is left on the map but
   the family's places and paths, the attribution and the map's own popups. */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const TAG = 'map-controls-row-14dec';

const STYLE = `<style id="${TAG}">
  /* zoom, Fit and Map style in the toolbar row, not on the map (tools/map_controls_row_14dec.js) */
  html body #mf-tools > .mc-row { display: flex; align-items: center; gap: 8px; margin-left: auto; flex: none; order: 50; }
  html body #mf-tools > .mc-row .leaflet-control-zoom { display: flex; margin: 0 !important; border: 0 !important; outline: 1px solid #C9C2B4; outline-offset: -1px; border-radius: 10px !important; overflow: hidden; box-shadow: none !important; background: #fff; }
  html body #mf-tools > .mc-row .leaflet-control-zoom a { width: 44px !important; height: 44px !important; line-height: 44px !important; font-size: 22px !important; border: 0 !important; border-radius: 0 !important; color: #2a1a2c; background: #fff; text-decoration: none !important; }
  html body #mf-tools > .mc-row .leaflet-control-zoom a + a { border-left: 1px solid #e4dccf !important; }
  html body #mf-tools > .mc-row .leaflet-control-zoom a.leaflet-disabled { color: #b5adb8; }
  html body #mf-tools > .mc-row .leaflet-control-zoom a:focus-visible { outline: 3px solid #b79fba !important; outline-offset: -3px !important; }
  html body #mf-tools > .mc-row .ffs-ctl { flex-direction: row !important; align-items: center !important; gap: 8px !important; margin: 0 !important; float: none !important; clear: none !important; }
  html body #mf-tools > .mc-row .ffs-ctl > button { box-shadow: none !important; white-space: nowrap; }
  html body #mf-tools:has(> .mc-row) { flex-wrap: wrap !important; min-width: 0 !important; row-gap: 8px; }
  html body #mf-tools > .mc-row .ffs-menu { top: calc(100% + 6px) !important; z-index: 1200 !important; }
  html body .leaflet-container.ffs-map-raised { z-index: 0 !important; }   /* the menu now drops from the bar, which already sits above the map */
  html body #mf-bar:has(.ffs-menu:not([hidden])) { position: relative; z-index: 1100; }
  html body #mf-tools > .mc-row { flex: 1 0 100%; margin-left: 0; flex-wrap: wrap; row-gap: 8px; }   /* the controls always have their own line, so the Map key strip keeps the whole first row and nothing moves when it opens */
  /* one line (Halley 14 Dec: "can all this be on one line?"): when the whole row fits with room left for the Map key strip,
     Show on map, Places, zoom, Fit, Map style and Map key share one line, and the key strip opens in the space at its
     end. The choice depends only on the window and the buttons, never on whether the key is open ("fixed" rule). */
  /* one order on every load (the journeys button used to land before or after Places depending on load timing): Show on map,
     Places, Map key and its strip, then the controls */
  html body #mf-tools > #ffl-wrap { order: 1; } html body #mf-tools > #mf-places { order: 2; } html body #mf-tools > #legend-toggle-btn { order: 3; }
  @media (min-width: 601px) { html body #mf-tools > .mk-wrap { order: 4; } }
  html body #mf-tools.mc-one { flex-wrap: nowrap !important; }
  html body #mf-tools.mc-one > * { flex-shrink: 0; }
  html body #mf-tools.mc-one > #ff-lines { flex-shrink: 1; min-width: 0; }
  html body #mf-tools.mc-one > .mc-row { flex: none; margin-left: 0; flex-wrap: nowrap; order: 20; }
  html body #mf-tools.mc-one > #legend-toggle-btn { order: 30; }
  html body #mf-tools.mc-one > .mk-wrap { order: 31; flex: 1 1 0; min-width: 96px; flex-shrink: 1; }   /* the one-line band may use up to 100 px of the 240 px reserve (96 CSS px is 120 with Bigger text); the strip scrolls in what is left, so opening it never wraps the line (06 F-mr-c) */
  @media (max-height: 500px) { html body #mf-tools.mc-one { flex-wrap: wrap !important; } html body #mf-tools.mc-one > .mk-wrap { flex-basis: 100%; } }   /* FQC-037: landscape phones, one line of buttons; the key strip opens below them */
  /* 20 Dec (FQC-004 / F-b2-a): when the toolbar fits on one line only without the words, Fit and Map style show their icons
     alone (names kept for screen readers and as tooltips), so the map does not lose a second 52 px row */
  html body #mf-tools.mc-icons > .mc-row #ffs-fit span, html body #mf-tools.mc-icons > .mc-row #ffs-style .ffs-name { position: absolute !important; width: 1px !important; height: 1px !important; overflow: hidden !important; clip: rect(0 0 0 0) !important; white-space: nowrap !important; }
  html body #mf-tools.mc-icons > .mc-row .ffs-ctl > button { width: 44px !important; min-width: 44px !important; padding: 0 !important; justify-content: center !important; gap: 0 !important; }
  /* the row's place is kept from the moment the toolbar is built, so the map does not drop when the controls arrive (FQC-004) */
  @media (min-width: 601px) { html body #mf-tools > .mc-row.mc-wait { min-width: 269px; min-height: 44px; } html body #mf-tools.mc-icons > .mc-row.mc-wait { min-width: 192px; } }
  /* the family patterns blocks fold into the Explore patterns menu once it is built; until then they stay out of sight */
  html body #mf-tools > .mf-maps { display: none !important; }   /* the four map-style buttons go into the Map style menu; until it is built they would take a whole line for a second */
  html body #gh-story-context:has(~ #view-storymap), html body #map-context:has(~ #view-storymap) { display: none !important; }
  @media (max-width: 600px) { html body #mf-tools > .mc-row .ffs-ctl { flex-wrap: wrap !important; row-gap: 8px !important; } html body #mf-tools > .mc-row #ffs-fit span, html body #mf-tools > .mc-row #ffs-style .ffs-name { display: none; } html body #mf-tools > .mc-row, html body #mf-tools > .mc-row .ffs-ctl { column-gap: 4px !important; } html body #mf-tools > .mc-row { flex-wrap: nowrap !important; align-items: flex-start; } html body #mf-tools > .mc-row .ffs-ctl { flex: 1 1 0 !important; min-width: 0 !important; } html body #mf-tools > .mc-row #ffs-style { min-width: 44px; padding-left: 0; padding-right: 0; justify-content: center; } }
  /* one look for every control in the row (Halley 30 Dec: "no reason map key can't have the same weighed border as the
     others?"): the same border, corners, weight, side padding and gaps. A dark fill still means "on". */
  html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools :is(#mf-places, #map-pick, #legend-toggle-btn, .mxp-arrow, .mk-arrow) { border: 1px solid #c9c2b4 !important; border-radius: 10px !important; font-weight: 600 !important; }
  @media (min-width: 760px) {
    html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools { column-gap: 8px !important; }
    html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools > * { margin-left: 0 !important; margin-right: 0 !important; }
    html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools :is(#mf-places, #legend-toggle-btn) { padding: 0 12px !important; color: #2a1a2c; }
    html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools #mf-places[aria-pressed="true"] { color: #fff; }
    html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools > .mc-row .leaflet-control-zoom a + a { border-left-color: #c9c2b4 !important; }
    html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools :is(#mf-places, #map-pick, #legend-toggle-btn)[aria-expanded="true"], html body:not(#mc-a):not(#mc-b):not(#mc-c) #mf-tools #mf-places[aria-pressed="true"] { border-color: #2a1a2c !important; }
  }
</style>
`;
const SCRIPT = `<script id="${TAG}-js">
/* Map controls off the map (tools/map_controls_row_14dec.js): move the page's own zoom, Fit and Map style into the toolbar row */
(function () {
  function place() {
    const tools = document.getElementById('mf-tools'), ctl = (document.getElementById('ffs-style') || { closest: () => null }).closest('.ffs-ctl');   // not #map-pick, which carries .ffs-ctl too
    const zoom = (typeof map !== 'undefined' && map.zoomControl && map.zoomControl.getContainer()) || document.querySelector('#map .leaflet-control-zoom');
    let row = tools && tools.querySelector(':scope > .mc-row');
    if (tools && !row) {   // keep the controls' place from the start; they fill it when the map has made them
      row = document.createElement('div'); row.className = 'mc-row mc-wait'; row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Map controls'); tools.appendChild(row);
      if (window.innerWidth > 600) fitOneLine(tools, row);
    }
    if (!tools || !ctl || !zoom || !document.getElementById('ffs-style')) return setTimeout(place, tools ? 50 : 30);
    const waited = row.classList.contains('mc-wait');
    if (zoom.parentElement !== row) row.insertBefore(zoom, row.firstChild);   // ENGINE-FIXES-27DEC: zoom is always first
    if (ctl.parentElement !== row) row.appendChild(ctl);
    if (waited) { row.classList.remove('mc-wait'); if (tools._mcDecide) tools._mcDecide(); }   // decide in the same frame, so the row never flickers
    ctl.classList.remove('ffs-tight');
    // the Map style menu drops down under its own button (pass 2 placed it beside the button on the map)
    const sb = document.getElementById('ffs-style'), menu = document.getElementById('ffs-menu');
    if (sb && menu && !sb.dataset.mcRow) {
      sb.dataset.mcRow = '1';
      const under = () => {   // under its button, kept on screen; set only when it changes, so the observer never loops
        const set = (k, v) => { if (menu.style.getPropertyValue(k) !== v) menu.style.setProperty(k, v, 'important'); };
        // phones stand the controls in a column on the map (tools/map_phone_room_19dec.js): the menu opens to its left,
        // level with the top of the column, so it stays on the map and on screen
        if (getComputedStyle(row).flexDirection === 'column') { set('top', -ctl.offsetTop + 'px'); set('left', 'auto'); set('right', 'calc(100% + 6px)'); return; }
        if (menu.style.getPropertyValue('right')) menu.style.removeProperty('right');
        set('top', 'calc(100% + 6px)');
        const r = menu.getBoundingClientRect(), vw = document.documentElement.clientWidth, z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1;
        let left = sb.offsetLeft; const cur = parseFloat(menu.style.getPropertyValue('left'));
        const right = r.right + (isNaN(cur) ? 0 : (left - cur) * z);
        if (r.width && right > vw - 8) left = Math.max(0, Math.round(left - (right - (vw - 8)) / z));
        set('left', left + 'px'); };
      sb.addEventListener('click', () => setTimeout(under, 0));
      new MutationObserver(() => { if (!menu.hidden) under(); }).observe(menu, { attributes: true, attributeFilter: ['hidden', 'style'] });
    }
    fitOneLine(tools, row);
    try { map.invalidateSize(); } catch (e) {}
  }
  // the DOM follows what is seen, so Tab and screen readers go left to right (06 F-mc-a): Show on map, Places, then the
  // controls and Map key in the order drawn. Only these nodes move; the browser keeps focus on a moved node.
  function domOrder(tools, row, one) {
    const pick = document.getElementById('map-pick'), pw = pick && (pick.closest('.mxp-wrap') || pick);   // Explore patterns follows Places (it used to be put there by map_extras_fold's ctlRow)
    const want = ['ffl-wrap', 'mf-places'].map((id) => document.getElementById(id)).concat([pw])
      .concat(one ? [row, document.getElementById('legend-toggle-btn'), tools.querySelector(':scope > .mk-wrap')]
                  : [document.getElementById('legend-toggle-btn'), tools.querySelector(':scope > .mk-wrap'), row])
      .filter((el) => el && el.parentElement === tools);
    const now = [].filter.call(tools.children, (el) => want.indexOf(el) >= 0);
    if (now.every((el, i) => el === want[i])) return;
    const f = document.activeElement;
    want.forEach((el) => tools.appendChild(el));
    if (f && f !== document.activeElement && f.isConnected) try { f.focus({ preventScroll: true }); } catch (e) {}
  }
  // one line when everything fits with 240 px to spare for the Map key strip; rechecked when the window, text size or chips change
  function fitOneLine(tools, row) {
    if (tools.dataset.mcOne) return; tools.dataset.mcOne = '1';
    let raf = 0, last = null, asked = false, settled = false;
    const decide = () => {
      raf = 0;
      const W = tools.getBoundingClientRect().width, gap = parseFloat(getComputedStyle(tools).columnGap) || 8;
      const icons0 = tools.classList.contains('mc-icons');
      const zm = parseFloat(getComputedStyle(document.documentElement).zoom) || 1;
      const measure = () => {
      let need = 0, n = 0;
      [].forEach.call(tools.children, (el) => {
        if (el.classList.contains('mk-wrap') || el.classList.contains('mf-maps') || el.classList.contains('mf-space')) return;   // the map-style buttons move into the Map style menu
        const r = el.getBoundingClientRect(); if (!r.width) return;
        let w = r.width;
        if (el === row && row.classList.contains('mc-wait')) w = (parseFloat(getComputedStyle(row).minWidth) || 0) * zm;   // CSS px; Bigger text zooms the page
        else if (el === row) { w = 0; let k = 0; [].forEach.call(row.children, (c) => { const cw = c.getBoundingClientRect().width; if (cw) { w += cw; k++; } }); w += Math.max(0, k - 1) * (parseFloat(getComputedStyle(row).columnGap) || 8); }
        if (el.id === 'ff-lines') w = Math.min(w, 220);   // the line chips scroll sideways, so they can give up room
        need += w; n++;
      });
      // the family-line chips and the Explore patterns picker arrive a moment later: count their places now
      if (!document.getElementById('ff-lines')) { need += 220; n++; }
      if (!document.getElementById('map-pick') && document.getElementById('map-extras-fold-19dec-js')) { need += 156 * zm; n++; }
      const short = window.innerHeight <= 500;   // FQC-037 (19 Dec): a landscape phone keeps the map in view, so the Map key strip opens on its own line there
      return need + n * gap + (short ? 0 : 240);
      };
      // words first; icons only if that is what makes one line (measured in the same frame, so nothing flickers)
      // a band of give (the chips scroll and the key strip's 240 px is a reserve): inside it the line count stays as
      // it is, and a first load starts on one line, so a few late pixels never move the map (06 F-mr-a)
      // until the web fonts are in, the widths are the fallback font's: start on one line and decide for real once they
      // are; after that the toolbar only gains a line on its own (real overflow), and gives one back only when the reader
      // changes the window or the text size, so late fonts and buttons never move the map down and back (06 F-mr-a)
      const fontsIn = !document.fonts || document.fonts.status === 'loaded';
      // everything that sets the toolbar's width is in: fonts, the real controls, the family-line chips, the picker. That
      // moment gets one fresh look, which may also give a line back (06 F-mr-b); before it, a wider band keeps one line
      const ready = fontsIn && !row.classList.contains('mc-wait') && !!document.getElementById('ff-lines') &&
        (!!document.getElementById('map-pick') || !document.getElementById('map-extras-fold-19dec-js'));
      const fresh = ready && !settled; if (fresh) { settled = true; asked = true; }
      const band = ready ? 100 : 140;   // up to 100 px comes out of the Map key strip's 240 px reserve, never out of a button
      const fits = (x) => x <= W || (x <= W + band && (last !== false || fresh)) || (!fontsIn && last === null);
      tools.classList.remove('mc-icons');
      let icons = false, one = window.innerWidth > 600 && fits(measure());
      if (!one && window.innerWidth > 600) { tools.classList.add('mc-icons'); one = icons = fits(measure()); }
      tools.classList.toggle('mc-icons', icons);
      if (icons !== icons0) try { map.invalidateSize(); } catch (e) {}
      if (one && last === false && !asked) one = false;
      asked = false;
      if (one !== last) { last = one; tools.classList.toggle('mc-one', one); try { map.invalidateSize(); } catch (e) {} }
      if (!one && window.innerWidth > 600) {   // on two or more lines, icons alone when that saves a line (06 F-mf-c), same frame
        tools.classList.remove('mc-icons'); const h1 = tools.getBoundingClientRect().height;
        tools.classList.add('mc-icons'); const h2 = tools.getBoundingClientRect().height;
        tools.classList.toggle('mc-icons', h2 < h1 - 4);
        if (tools.classList.contains('mc-icons') !== icons0) try { map.invalidateSize(); } catch (e) {}
      }
      domOrder(tools, row, one);
    };
    const soon = () => { if (!raf) raf = requestAnimationFrame(decide); };
    tools._mcDecide = decide;
    decide();
    const ask = () => { asked = true; soon(); };
    window.addEventListener('resize', ask);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(soon);
    new MutationObserver(() => domOrder(tools, row, !!last)).observe(tools, { childList: true });
    if (window.ResizeObserver) { const ro = new ResizeObserver(soon); ro.observe(tools); [].forEach.call(tools.children, (c) => ro.observe(c)); [].forEach.call(row.children, (c) => ro.observe(c)); new MutationObserver(() => [].forEach.call(row.children, (c) => ro.observe(c))).observe(row, { childList: true }); }
    let big = document.documentElement.classList.contains('ff-big');
    new MutationObserver(() => { const b = document.documentElement.classList.contains('ff-big'); if (b !== big) { big = b; ask(); } else soon(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });   // Bigger text
  }
  // FQC-004 (19 Dec): start as soon as the page is read; place() waits for the map's own controls. Waiting for load + 1.5 s
  // moved the controls into the bar after the map was showing, and the map jumped down.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', place); else place();
})();
</script>
`;
function put(out, tag, kind, text) {
  const open = `<${kind} id="${tag}">`, start = out.indexOf(open);
  if (start < 0) { const i = out.lastIndexOf('</body>'); return out.slice(0, i) + text + out.slice(i); }
  const end = out.indexOf(`</${kind}>\n`, start) + `</${kind}>\n`.length;
  return out.slice(0, start) + text + out.slice(end);
}
const file = path.join(ROOT, 'storymap.html');
const sm = fs.readFileSync(file, 'utf8');
let out = put(sm, TAG, 'style', STYLE);
out = put(out, TAG + '-js', 'script', SCRIPT);
if (CHECK) { if (out !== sm) { console.error('storymap.html is out of date: run node tools/map_controls_row_14dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (out !== sm) fs.writeFileSync(file, out);
console.log('storymap.html: map controls row ' + (out === sm ? '(no change)' : 'written'));
