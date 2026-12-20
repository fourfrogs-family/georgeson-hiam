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
  html body #mf-tools.mxf-icons #ffs-fit span, html body #mf-tools.mxf-icons #ffs-style .ffs-name { display: none !important; }
  html body #mf-tools.mxf-icons #ffs-fit, html body #mf-tools.mxf-icons #ffs-style { min-width: 44px; padding-left: 0 !important; padding-right: 0 !important; justify-content: center; }
  /* one Explore patterns control: ‹ [pattern ▾] › (as on the Wheel), the family's patterns inside its menu */
  html body #mf-tools .mxp-wrap { display: flex; align-items: center; gap: 4px; flex: none; order: -1; }
  html body #mf-tools .mxp-wrap #map-pick, html body #mf-tools #map-pick.mxp-fixed { flex: 0 0 190px !important; order: 0 !important; width: 190px; max-width: 190px;
    display: inline-flex !important; flex-direction: row !important; align-items: center; justify-content: center; text-align: center !important; height: 44px !important; min-height: 44px; padding: 0 10px !important; box-sizing: border-box;
    font: 600 14px/1.2 Inter, system-ui, sans-serif !important; text-align: left; white-space: normal !important; overflow: hidden; word-break: normal; overflow-wrap: normal; hyphens: none; }
  /* a long pattern name wraps onto a second line at a space, centred in the same 44 px pill; never cut mid-word (Halley 19 Dec) */
  /* the On the map panel offers Play only when something picked can play (a journey); Stories, Graveyards and other places have nothing to play (Halley 19 Dec: "why crowd up the screen?") */
  /* the label sits in the middle of its pill wherever the button stands (in the row of one line it has no arrows; 06 F-hf-a) */
  html body #mf-tools #map-pick.ffs-ctl, html body #mf-tools #map-pick { display: inline-flex !important; flex-direction: row !important; align-items: center !important; justify-content: center !important; }
  html body .ffl-play:disabled, html body .ffl-play[disabled] { display: none !important; }
  html body .ffl-play:disabled + .ffl-off, html body .ffl-play[disabled] + .ffl-off { flex: 1 1 100%; }
  @media (max-width: 1279px) { html body #mf-tools .mxp-wrap #map-pick, html body #mf-tools #map-pick.mxp-fixed { flex-basis: 150px !important; width: 150px; max-width: 150px; } }
  html body #mf-tools .mxp-arrow { flex: none; width: 44px; height: 44px; border: 1px solid #e4dccf; border-radius: 10px; background: #fff; color: #2a1a2c; font: 600 20px/1 Inter, system-ui, sans-serif; cursor: pointer; }
  html body #mf-tools .mxp-arrow[hidden] { display: none; }
  html body #mf-tools .mxp-arrow:focus-visible { outline: 3px solid #b79fba; outline-offset: 2px; }
  html body .mxp-live { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
  html body .mxp-sec { border-top: 1px solid #e4dccf; margin-top: 8px; padding-top: 6px; }
  html body .mxp-sec[hidden] { display: none !important; }
  html body .mxp-sec #gh-story-context, html body .mxp-sec #map-context { display: block; padding: 0 6px 4px !important; background: transparent !important; }
  html body .mxp-sec #gh-story-context[hidden], html body .mxp-sec #map-context[hidden] { display: none !important; }
  html body .mxp-sec #gh-story-context summary { min-height: 44px !important; display: flex; align-items: center; cursor: pointer; font: 500 15px/1.3 Inter, system-ui, sans-serif; }
  html body .mxp-sec p { font: 400 14px/1.45 Inter, system-ui, sans-serif; margin: 4px 0 8px; white-space: normal; }
  html body .mxp-sec #gh-story-context p > button { display: block; min-height: 44px; padding: 0; border: 0; background: none; color: #351f38; font: 600 15px/1.3 Inter, system-ui, sans-serif; text-decoration: underline; text-align: left; cursor: pointer; }
  html body .mxp-sec a { text-decoration: underline; color: #5a3d6b; font-weight: 600; }
  /* one look for the whole menu (Halley 19 Dec: "the pills and the patterns in the family don't look cohesive"): both
     sections get the same small heading, and the family's patterns are the same pills as the map layers */
  html body .mxp-h, html body .mxp-sec > h3 { margin: 2px 4px 6px; font: 600 11px/1.3 Inter, system-ui, sans-serif; letter-spacing: .08em; text-transform: uppercase; color: #6b5c6e; }
  html body .mxp-chips { display: flex; flex-wrap: wrap; gap: 6px; padding: 0 0 2px; }
  /* slimmer pills inside the Explore patterns menu (Halley 19 Dec: "they need to be slimmer"); each still has a 44 px tap area */
  html body #ffx-bar.qc-picker .ffx-row, html body #ffx-bar.qc-picker .mxp-chips { gap: 10px 6px; }
  html body #ffx-bar.qc-picker button.ffx-chip, html body #ffx-bar.qc-picker #ffl-btn { position: relative; height: 34px !important; min-height: 34px !important; padding: 0 12px 0 5px !important; gap: 6px !important;
    font: 600 14px/1.15 Inter, system-ui, sans-serif !important; box-shadow: none !important; }
  html body #ffx-bar.qc-picker button.ffx-chip::after, html body #ffx-bar.qc-picker #ffl-btn::after { content: ''; position: absolute; left: 0; right: 0; top: -7px; bottom: -7px; }   /* 46 px tap area round a 34 px pill (C7, 19 Dec) */
  html body #ffx-bar.qc-picker .ffx-ic { width: 24px !important; height: 24px !important; }
  html body #ffx-bar.qc-picker .ffx-ic svg { width: 14px !important; height: 14px !important; }
  html body #ffx-bar .mxp-chips .mxp-chip { max-width: 100% !important; height: auto !important; min-height: 34px !important; white-space: normal !important; text-align: left; line-height: 1.25; }
  html body .mxp-sec #gh-story-context > details > summary, html body .mxp-sec #map-context > button { display: none !important; }
  html body .mxp-sec #gh-story-context > details:not([open]) { display: none; }
  html body .mxp-sec #gh-story-context > details[open] > div, html body .mxp-sec #map-context-panel:not([hidden]) { display: block; margin: 8px 0 2px; padding: 4px 12px; background: #f6f0e6; border-radius: 12px; }
  html body .mxp-sec #gh-story-context, html body .mxp-sec #map-context { padding: 0 !important; }
  html body #ffx-bar.qc-picker .pick-close { position: sticky; bottom: -12px; z-index: 2; width: calc(100% + 24px); margin: 10px -12px -12px; border-radius: 0 0 13px 13px; box-shadow: 0 -8px 10px -4px #fff; }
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
  // One "Explore patterns" control for everything (Halley 19 Dec: "generations in one place and 'explore patterns' feel like
  // they can live under the same world. learn from how we designed the wheel navigation"). As on the Wheel: ‹ [pattern ▾] ›.
  // The family's own patterns (the gh story list and Generations in One Place) join the map layers inside the Explore
  // patterns menu, and the arrows step from one pattern to the next without opening it.
  function patterns() {
    const out = [];
    [].forEach.call(document.querySelectorAll('#gh-story-context > details'), (d) => out.push({ label: d.querySelector('summary').textContent.trim(), d }));
    const mc = document.getElementById('map-context'), t = mc && !mc.hidden && mc.querySelector(':scope > button');
    if (t) out.push({ label: t.textContent.replace(/\\s*\\u25be$/, '').trim(), t });
    return out;
  }
  let cur = -1;
  function show(k, pick, label) {
    const list = patterns(); if (!list.length) return;
    cur = (k + list.length) % list.length; const p = list[cur];
    const mc = document.getElementById('map-context'), t = mc && mc.querySelector(':scope > button');
    if (!p.t && t && t.getAttribute('aria-expanded') === 'true') t.click();             // only one pattern on the map at a time
    [].forEach.call(document.querySelectorAll('#gh-story-context > details'), (d) => { if (d !== p.d) d.open = false; });
    if (p.d) p.d.open = true; else if (p.t.getAttribute('aria-expanded') !== 'true') p.t.click();
    pick.textContent = p.label + ' \u25be'; pick.setAttribute('aria-label', 'Explore patterns: ' + p.label);
    label.textContent = 'Showing ' + p.label + ', pattern ' + (cur + 1) + ' of ' + list.length;
    paint();
  }
  // a second press on the pattern that is showing takes it off the map again
  function clear(pick, label) {
    const mc = document.getElementById('map-context'), t = mc && mc.querySelector(':scope > button');
    if (t && t.getAttribute('aria-expanded') === 'true') t.click();
    [].forEach.call(document.querySelectorAll('#gh-story-context > details'), (d) => { d.open = false; });
    cur = -1; pick.textContent = 'Explore patterns \u25be'; pick.removeAttribute('aria-label');
    if (label) label.textContent = 'No pattern shown';
    paint();
  }
  let paint = () => {};
  // the family's patterns as pills, built like the layer pills above them (same .ffx-chip, same round icon)
  const ICON = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="6" cy="17" r="2.4"/><circle cx="18" cy="17" r="2.4"/><circle cx="12" cy="6.5" r="2.4"/><path d="M7.4 15l3.4-6.4M16.6 15l-3.4-6.4"/></svg>';
  const GEN = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 3v4M7 7h10M7 7v5M17 7v5M4 12h6M14 12h6M4 12v5M10 12v5M14 12v5M20 12v5"/></svg>';
  function chips(sec, pick) {
    let row = sec.querySelector('.mxp-chips');
    if (!row) { row = document.createElement('div'); row.className = 'mxp-chips'; row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Patterns in the family'); sec.querySelector('h3').after(row); }
    const list = patterns(), key = list.map((p) => p.label).join('|');
    if (row.dataset.key !== key) {
      row.dataset.key = key; row.textContent = '';
      list.forEach((p, i) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'ffx-chip mxp-chip'; b.setAttribute('aria-pressed', 'false');
        b.innerHTML = '<span class="ffx-ic" style="--c:#5a3d6b">' + (p.t ? GEN : ICON) + '</span>'; b.append(document.createTextNode(p.label));
        b.addEventListener('click', () => { const live = document.querySelector('.mxp-live'); if (cur === i) clear(pick, live); else { show(i, pick, live || document.createElement('span'));
          setTimeout(() => { const c = sec.querySelector('#gh-story-context > details[open] > div, #map-context-panel:not([hidden])'); if (c && c.scrollIntoView) try { c.scrollIntoView({ block: 'nearest' }); } catch (e) {} }, 120); } });
        row.append(b); });
    }
    paint = () => { [].forEach.call(row.children, (b, i) => b.setAttribute('aria-pressed', String(i === cur))); };
    paint();
  }
  function unify() {
    const pick = document.getElementById('map-pick'), bar = pick && document.getElementById(pick.getAttribute('aria-controls'));
    const blocks = ['gh-story-context', 'map-context'].map((id) => document.getElementById(id)).filter(Boolean);
    if (!pick || !bar || !blocks.length) return false;
    let sec = bar.querySelector('.mxp-sec');
    if (!sec) { sec = document.createElement('section'); sec.className = 'mxp-sec'; sec.setAttribute('aria-label', 'Patterns in the family');
      const h = document.createElement('h3'); h.textContent = 'Patterns in the family'; sec.append(h);
      const done = bar.querySelector('.pick-close'); if (done) bar.insertBefore(sec, done); else bar.append(sec); }
    blocks.forEach((b) => { if (b.parentElement !== sec) sec.append(b); });
    if (!bar.querySelector('.mxp-h')) { const first = bar.querySelector('.ffx-row'); if (first) { const h = document.createElement('h3'); h.className = 'mxp-h'; h.textContent = 'Show on the map'; first.before(h); } }
    const syncSec = () => { const empty = blocks.every((b) => b.hidden || !b.childElementCount); sec.hidden = empty; arrows(); chips(sec, pick); };
    blocks.forEach((b) => { if (!b.dataset.mxp) { b.dataset.mxp = '1'; new MutationObserver(syncSec).observe(b, { attributes: true, attributeFilter: ['hidden'], childList: true }); } });
    function arrows() {
      // one wrap only: the controls-row script can move the picker out of it, and then it goes back between its arrows
      let wrap = pick.closest('.mxp-wrap') || document.querySelector('.mxp-wrap');
      if (wrap && pick.parentElement !== wrap) wrap.insertBefore(pick, wrap.querySelector('.mxp-next'));
      if (!wrap) {
        wrap = document.createElement('div'); wrap.className = 'mxp-wrap'; pick.before(wrap);
        const mk = (cls, txt, aria, d) => { const a = document.createElement('button'); a.type = 'button'; a.className = 'mxp-arrow ' + cls; a.textContent = txt; a.setAttribute('aria-label', aria);
          a.addEventListener('click', () => show(cur < 0 ? (d > 0 ? 0 : -1) : cur + d, pick, live)); return a; };
        const live = document.createElement('span'); live.className = 'mxp-live'; live.setAttribute('aria-live', 'polite');
        pick.classList.add('mxp-fixed'); wrap.append(mk('mxp-prev', '\u2039', 'Previous pattern', -1), pick, mk('mxp-next', '\u203a', 'Next pattern', 1), live);
      }
      const n = patterns().length; [].forEach.call(wrap.querySelectorAll('.mxp-arrow'), (a) => { a.hidden = n < 2; });
    }
    syncSec();
    return true;
  }
  let tries = 0;
  function go() {
    if (unify()) return;
    if (++tries < 40) return setTimeout(go, 150);
    fold(['gh-story-context', 'map-context'], 'Family patterns');   // no Explore patterns menu on this page: one button of its own
  }
  if (document.readyState === 'complete') setTimeout(go, 0); else window.addEventListener('load', () => setTimeout(go, 0));
  // Map style menu (Halley 19 Dec: "you can't see satellite"): on a short map the menu ran past the map's bottom edge and
  // its last choice was cut off. It now always fits inside the map; when there is not room for every choice it scrolls.
  function fitStyleMenu(id) {
    id = id || 'ffs-menu';
    const menu = document.getElementById(id), mapEl = document.getElementById('map');
    if (!menu || !mapEl) return setTimeout(() => fitStyleMenu(id), 200);
    if (menu.dataset.mxfFit) return; menu.dataset.mxfFit = '1';
    const fit = () => {
      if (menu.hidden) { menu.style.removeProperty('max-height'); return; }
      const keep = menu.scrollTop;
      menu.style.removeProperty('max-height');
      const z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1, m = mapEl.getBoundingClientRect(), r = menu.getBoundingClientRect();
      let edge = Math.min(m.bottom, window.innerHeight);
      // a bar fixed to the bottom of the window (the phone tab bar, the site info bar) covers the map too (06 F-mf-a)
      [].forEach.call(document.querySelectorAll('nav, footer, [class*="bar"], [id*="bar"], [class*="tab"], [id*="tab"]'), (e) => {
        if (e.contains(menu)) return; const st = getComputedStyle(e); if (st.position !== 'fixed' && st.position !== 'sticky') return;
        const q = e.getBoundingClientRect(); if (q.height && q.bottom >= window.innerHeight - 2 && q.top > r.top && q.top < edge) edge = q.top; });
      const bottom = edge - 8;
      if (r.bottom > bottom) { menu.style.setProperty('max-height', Math.max(96, Math.floor((bottom - r.top) / z)) + 'px', 'important'); menu.style.setProperty('overflow-y', 'auto', 'important'); }
      menu.scrollTop = keep;
      const on = menu.querySelector('.ffs-on'); if (on && on.scrollIntoView) try { on.scrollIntoView({ block: 'nearest' }); } catch (e) {}
    };
    new MutationObserver(() => setTimeout(fit, 30)).observe(menu, { attributes: true, attributeFilter: ['hidden'] });
    // and when something inside opens or closes (More, Journeys, a pattern), so the menu never runs under the play bar
    // (Halley 19 Dec: "still not navigable and hidden behind the play timer")
    new MutationObserver((ms) => {
      if (menu.hidden) return;
      setTimeout(() => {
        fit();
        // a part that has just opened (More's list, the journeys list) is scrolled into sight inside the menu
        ms.forEach((m) => { const t = m.target; if (m.attributeName === 'aria-expanded' && t.getAttribute('aria-expanded') === 'true') {
          const part = document.getElementById(t.getAttribute('aria-controls') || ''); if (part && menu.contains(part) && part.scrollIntoView) try { part.scrollIntoView({ block: 'nearest' }); } catch (e) {} } });
      }, 30); }).observe(menu, { subtree: true, childList: true, attributes: true, attributeFilter: ['hidden', 'open', 'aria-expanded'] });
    window.addEventListener('resize', () => setTimeout(fit, 30));
  }
  fitStyleMenu();
  // The map's first view is fitted while the page is still settling (header, toolbar row, Bigger text); when the map's
  // box then changes size, the family drifted off one side (Halley 19 Dec: "skewed to the left"). Until the visitor
  // touches the map or Play runs, a size change in the first 8 seconds fits the overview again.
  (function refitWhileSettling() {
    const el = document.getElementById('map');
    if (!el || typeof ResizeObserver === 'undefined') return;
    let touched = false, t = 0, last = el.clientWidth + 'x' + el.clientHeight;
    ['pointerdown', 'wheel', 'keydown', 'touchstart'].forEach((ev) => document.addEventListener(ev, () => { touched = true; }, { capture: true, once: true }));
    const ro = new ResizeObserver(() => {
      const now = el.clientWidth + 'x' + el.clientHeight; if (now === last) return; last = now;
      clearTimeout(t); t = setTimeout(() => {
        try {
          if (touched || typeof OV === 'undefined' || typeof ovFit !== 'function' || OV.timer || !(typeof state !== 'undefined' && state.overview)) return;
          map.invalidateSize(); ovFit(OV.fitWhat || 'all');
        } catch (e) {}
      }, 120);
    });
    ro.observe(el); setTimeout(() => ro.disconnect(), 8000);
  })();
  // the Explore patterns menu too (Halley 19 Dec screenshot: its Done button was cut off under the play bar)
  fitStyleMenu('ffx-bar');
  // Fit and Map style back in the toolbar row (Halley 19 Dec: "this is where terrain and fit were before and i like it").
  // The Explore patterns button (#map-pick) also carries the class .ffs-ctl, so the controls-row script moved it instead of
  // the real Fit / Map style control, which stayed on the map. Put each where it belongs: the picker beside Places, the
  // Fit / Map style control in the controls row after zoom.
  // Fit and Map style show their names only when that keeps the toolbar to as few lines as without them (06 F-mf-c): when
  // the names would push the controls onto another line, they show their icons alone (their names stay as labels).
  // the toolbar's height decides: the names stay unless hiding them saves a line (the row script re-decides on resize)
  let iconBusy = false;
  function icons(tools) {
    const fit = document.getElementById('ffs-fit'); if (fit && !fit.getAttribute('aria-label')) fit.setAttribute('aria-label', 'Fit the map');
    if (tools._mcDecide) return;   // the controls-row script now decides words or icons with the one-line choice, in one frame (20 Dec)
    if (iconBusy) return; iconBusy = true;
    const bar = document.getElementById('mf-bar') || tools, h = () => bar.getBoundingClientRect().height;
    const wait = (f) => setTimeout(() => requestAnimationFrame(() => requestAnimationFrame(f)), 30);
    tools.classList.remove('mxf-icons');
    wait(() => { const full = h(); tools.classList.add('mxf-icons');
      wait(() => { if (h() >= full - 4) tools.classList.remove('mxf-icons'); wait(() => { iconBusy = false; }); }); });
  }
  let ctlTries = 0;
  function ctlRow() {
    const sb = document.getElementById('ffs-style'), tools = document.getElementById('mf-tools'), row = tools && tools.querySelector(':scope > .mc-row');
    if (!sb || !row) { if (++ctlTries < 60) setTimeout(ctlRow, 150); return; }
    const ctl = sb.closest('.ffs-ctl'), pick = document.getElementById('map-pick');
    const wrap = tools.querySelector('.mxp-wrap'), places = document.getElementById('mf-places');
    if (pick && wrap) {   // the picker lives between its arrows; the controls-row script may have moved it (it carries .ffs-ctl too)
      if (pick.parentElement !== wrap) { const nx = wrap.querySelector('.mxp-next'); wrap.insertBefore(pick, nx); }
      if (wrap.parentElement === row) { if (places && places.parentElement === tools) places.after(wrap); else tools.insertBefore(wrap, row); }
    } else if (pick && pick.parentElement === row) { if (places && places.parentElement === tools) places.after(pick); else tools.insertBefore(pick, row); }
    if (ctl && ctl.parentElement !== row) { ctl.classList.remove('ffs-tight'); row.appendChild(ctl); try { map.invalidateSize(); } catch (e) {} icons(tools); }
    if (ctl && !tools.dataset.mxfIcons) { tools.dataset.mxfIcons = '1'; const re = () => setTimeout(() => icons(tools), 60);
      window.addEventListener('resize', re); new MutationObserver(re).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] }); }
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
