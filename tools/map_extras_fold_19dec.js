#!/usr/bin/env node
/* Map stays above the fold (Halley, 19 Dec 2026: "the map page got all messed up"). Safe to rerun.

     node tools/map_extras_fold_19dec.js           # apply
     node tools/map_extras_fold_19dec.js --check   # exit 1 if storymap.html is out of date

   Two blocks added on 18 Dec (#map-context "Generations in One Place" and #gh-story-context, the "Two Branches, One
   Town" … list) were placed as full-width rows between the toolbar and the map, pushing the map about 200 px down.
   They now sit in the toolbar row behind one "Family patterns" button, and what they hold opens as a panel that drops down over the map,
   the same way the Map style menu does. Nothing they say or link to changes; the map starts right under the toolbar
   again ("fixed" rule: the map never moves when these open). Escape or the button closes a panel.
   Also (Halley 19 Dec, "you can't see satellite"): the Map style menu always fits inside the map, scrolling if it must.
   Also (Halley 19 Dec, "this is where terrain and fit were before"): Fit and Map style sit in the toolbar row again. */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const TAG = 'map-extras-fold-19dec';

const STYLE = `<style id="${TAG}">
  /* the map's extra stories sit in the toolbar row; their contents drop down over the map (tools/map_extras_fold_19dec.js) */
  html body #mf-tools > .mxf { position: relative; flex: none; display: flex; align-items: center; order: 5; }
  html body #mf-tools > .mxf[hidden] { display: none !important; }
  html body #mf-tools > .mxf > .mxf-btn { min-height: 44px; padding: 0 12px; border: 1px solid #e4dccf; border-radius: 10px; background: #fff; color: #2a1a2c;
    font: 500 15px/1.2 Inter, system-ui, sans-serif; cursor: pointer; white-space: nowrap; }
  html body #mf-tools > .mxf > .mxf-btn[aria-expanded="true"] { background: #351f38; color: #fff; border-color: #351f38; }
  html body #mf-tools > .mxf > .mxf-btn:focus-visible { outline: 3px solid #b79fba; outline-offset: 2px; }
  html body #mf-tools > .mxf > .mxf-pop { position: absolute; top: calc(100% + 6px); left: 0; z-index: 1200; width: min(440px, calc(100vw - 24px));
    max-height: min(60vh, 520px); overflow: auto; background: #fffdf8; border: 1px solid #e4dccf; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,.18); padding: 6px 4px; }
  html body #mf-tools > .mxf > .mxf-pop[hidden] { display: none !important; }
  html body #mf-tools > .mxf #gh-story-context, html body #mf-tools > .mxf #map-context { display: block; padding: 4px 10px 8px !important; background: transparent !important; }
  html body #mf-tools > .mxf #gh-story-context[hidden], html body #mf-tools > .mxf #map-context[hidden] { display: block !important; }
  html body #mf-tools > .mxf #gh-story-context summary { min-height: 44px !important; display: flex; align-items: center; cursor: pointer; font: 500 15px/1.3 Inter, system-ui, sans-serif; }
  html body #mf-tools > .mxf #gh-story-context details > div p, html body #mf-tools > .mxf #map-context p { font: 400 14px/1.45 Inter, system-ui, sans-serif; margin: 4px 0 8px; white-space: normal; }
  html body #mf-tools > .mxf #map-context-panel { position: static !important; }
  html body #mf-tools > .mxf #gh-story-context a { text-decoration: underline; color: #5a3d6b; font-weight: 600; }
  html body #mf-tools > .mxf #gh-story-context p > button { display: block; min-height: 44px; padding: 0; border: 0; background: none; color: #351f38; font: 600 15px/1.3 Inter, system-ui, sans-serif; text-decoration: underline; text-align: left; cursor: pointer; }
  @media (max-width: 600px) { html body #mf-tools > .mxf > .mxf-pop { position: fixed; left: 12px; right: 12px; width: auto; top: auto; bottom: 12px; max-height: 70vh; } }
</style>
`;
const SCRIPT = `<script id="${TAG}-js">
/* Map extras fold (tools/map_extras_fold_19dec.js): move #gh-story-context and #map-context into the toolbar row as drop-down buttons */
(function () {
  const all = [];
  function closeAll(except) { all.forEach((o) => { if (o !== except && !o.pop.hidden) { o.pop.hidden = true; o.btn.setAttribute('aria-expanded', 'false'); } }); }
  // one button for both blocks, so the toolbar keeps to one line where it did before
  function fold(ids, label) {
    const tools = document.getElementById('mf-tools'), els = ids.map((id) => document.getElementById(id)).filter(Boolean);
    if (!tools || !els.length) return false;
    let o = all[0];
    if (!o) {
      const wrap = document.createElement('div'); wrap.className = 'mxf'; wrap.dataset.for = 'family-patterns';
      const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'mxf-btn'; btn.setAttribute('aria-expanded', 'false'); btn.textContent = label + ' \\u25be';
      const pop = document.createElement('div'); pop.className = 'mxf-pop'; pop.hidden = true; pop.id = 'mxf-family-patterns';
      btn.setAttribute('aria-controls', pop.id);
      o = { wrap, btn, pop, els: [] }; all.push(o);
      const clamp = () => {   // keep the panel on screen (archives zoom the page for Bigger text, so work in its own px)
        if (pop.hidden || matchMedia('(max-width: 600px)').matches) return;
        pop.style.left = '0px';
        const z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1, vw = document.documentElement.clientWidth, r = pop.getBoundingClientRect();
        if (r.right > vw - 8) pop.style.left = Math.round(-(r.right - (vw - 8)) / z) + 'px'; };
      btn.addEventListener('click', () => { const open = pop.hidden; closeAll(o); pop.hidden = !open; btn.setAttribute('aria-expanded', String(open)); clamp(); });
      window.addEventListener('resize', clamp);
      wrap.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !pop.hidden) { pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); btn.focus(); } });
      wrap.append(btn, pop);
      const legend = document.getElementById('legend-toggle-btn');
      if (legend && legend.parentElement === tools) tools.insertBefore(wrap, legend); else tools.append(wrap);
      o.sync = () => { const empty = o.els.every((el) => el.hidden || !el.childElementCount); wrap.hidden = empty; if (empty) { pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); } };
    }
    els.forEach((el) => {
      if (o.els.indexOf(el) >= 0) return;
      // each block keeps its own rules for when it has something to show; the button follows them
      o.els.push(el); o.els.sort((a, b) => ids.indexOf(a.id) - ids.indexOf(b.id));
      o.els.forEach((x) => o.pop.append(x));
      new MutationObserver(o.sync).observe(el, { attributes: true, attributeFilter: ['hidden'], childList: true, subtree: true });
    });
    o.sync();
    return els.length === ids.length;
  }
  document.addEventListener('click', (e) => { if (!e.target.closest || !e.target.closest('.mxf')) closeAll(null); });
  let tries = 0;
  function go() {
    if (!fold(['gh-story-context', 'map-context'], 'Family patterns') && ++tries < 40) setTimeout(go, 150);
  }
  if (document.readyState === 'complete') setTimeout(go, 0); else window.addEventListener('load', () => setTimeout(go, 0));
  // Map style menu (Halley 19 Dec: "you can't see satellite"): on a short map the menu ran past the map's bottom edge and
  // its last choice was cut off. It now always fits inside the map; when there is not room for every choice it scrolls.
  function fitStyleMenu() {
    const menu = document.getElementById('ffs-menu'), mapEl = document.getElementById('map');
    if (!menu || !mapEl) return setTimeout(fitStyleMenu, 200);
    if (menu.dataset.mxfFit) return; menu.dataset.mxfFit = '1';
    const fit = () => {
      if (menu.hidden) { menu.style.removeProperty('max-height'); return; }
      menu.style.removeProperty('max-height');
      const z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1, m = mapEl.getBoundingClientRect(), r = menu.getBoundingClientRect();
      let edge = Math.min(m.bottom, window.innerHeight);
      // a bar fixed to the bottom of the window (the phone tab bar, the site info bar) covers the map too (06 F-mf-a)
      [].forEach.call(document.querySelectorAll('nav, footer, [class*="bar"], [id*="bar"], [class*="tab"], [id*="tab"]'), (e) => {
        if (e.contains(menu)) return; const st = getComputedStyle(e); if (st.position !== 'fixed' && st.position !== 'sticky') return;
        const q = e.getBoundingClientRect(); if (q.height && q.bottom >= window.innerHeight - 2 && q.top > r.top && q.top < edge) edge = q.top; });
      const bottom = edge - 8;
      if (r.bottom > bottom) { menu.style.setProperty('max-height', Math.max(96, Math.floor((bottom - r.top) / z)) + 'px', 'important'); menu.style.setProperty('overflow-y', 'auto', 'important'); }
      const on = menu.querySelector('.ffs-on'); if (on && on.scrollIntoView) try { on.scrollIntoView({ block: 'nearest' }); } catch (e) {}
    };
    new MutationObserver(() => setTimeout(fit, 0)).observe(menu, { attributes: true, attributeFilter: ['hidden'] });
    window.addEventListener('resize', () => setTimeout(fit, 0));
  }
  fitStyleMenu();
  // Fit and Map style back in the toolbar row (Halley 19 Dec: "this is where terrain and fit were before and i like it").
  // The Explore patterns button (#map-pick) also carries the class .ffs-ctl, so the controls-row script moved it instead of
  // the real Fit / Map style control, which stayed on the map. Put each where it belongs: the picker beside Places, the
  // Fit / Map style control in the controls row after zoom.
  let ctlTries = 0;
  function ctlRow() {
    const sb = document.getElementById('ffs-style'), tools = document.getElementById('mf-tools'), row = tools && tools.querySelector(':scope > .mc-row');
    if (!sb || !row) { if (++ctlTries < 60) setTimeout(ctlRow, 150); return; }
    const ctl = sb.closest('.ffs-ctl'), pick = document.getElementById('map-pick');
    if (pick && pick.parentElement === row) { const places = document.getElementById('mf-places'); if (places && places.parentElement === tools) places.after(pick); else tools.insertBefore(pick, row); }
    if (ctl && ctl.parentElement !== row) { ctl.classList.remove('ffs-tight'); row.appendChild(ctl); try { map.invalidateSize(); } catch (e) {} }
    if (++ctlTries < 60) setTimeout(ctlRow, 250);   // the controls-row script may move things again while the page settles
  }
  if (document.readyState === 'complete') setTimeout(ctlRow, 0); else window.addEventListener('load', () => setTimeout(ctlRow, 0));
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
if (CHECK) { if (out !== sm) { console.error('storymap.html is out of date: run node tools/map_extras_fold_19dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (out !== sm) fs.writeFileSync(file, out);
console.log('storymap.html: map extras fold ' + (out === sm ? '(no change)' : 'written'));
