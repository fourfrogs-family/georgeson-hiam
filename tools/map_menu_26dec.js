#!/usr/bin/env node
/* The Map's menu, its count icons and Places (Halley, 26 Dec 2026). Same file in all three archives. Needs only node.
     node tools/map_menu_26dec.js            from the archive's root; safe to run again
     node tools/map_menu_26dec.js --check    exit 1 if storymap.html is out of date
   "it seems so awkward. needs design, layout, purpose pass. birthplaces is there twice. it should only be under the drop
   down menu."  This is step 2 of the Council's 19 Dec "Map of moves" plan, and the computer half of step 3:
   1. "Show on map": one menu of plain rows under Places and events, Journeys and Patterns. Everything is listed once.
      A pick shows on the map and closes the menu; more than one can be on; Clear all takes everything off. The rows work
      the engine's own switches (map-layers.js), which stay in the page unseen. Birthplaces is here only, with Clint's
      "By generation" view on the same row; its button in the row above the map is gone.
   The ‹ › arrows beside it step through that whole menu, in its order (30 Dec).
   2. On a computer, what was picked is explained in the panel beside the map, so nothing covers the map.
   3. Four count buttons (people, photographs, documents, places) stand first in that panel and never move ("should they
      all be alone? i thnk so"). The numbers follow what is being looked at: a place, a journey, a picked layer, a line, or
      the whole map. Each opens its list right below; Places opens the list of places.
   4. Places: the names, counts and the search box leave the text of a place (the search is at the top of every page now),
      so what happened there has the room. ffOpenPlace(id) opens a place without leaving the map (ff-search.js uses it).
   Reads site-search-data.js (tools/site_search_26dec.js) for who and what belongs to a place. */
'use strict';
const fs = require('fs'), path = require('path');
const FILE = path.join(path.resolve(__dirname, '..'), 'storymap.html'), CHECK = process.argv.includes('--check'), TAG = 'map-menu-26dec';
const X = 'html body:not(#mm-a):not(#mm-b):not(#mm-c)';
const STYLE = `<style id="${TAG}">
  /* the Map's menu, count icons and Places (tools/map_menu_26dec.js) */
  ${X} #mf-birth, ${X} #ffx-bar, ${X} #mf-side > #mf-side-lines, ${X} #line-filters .ov-counts, ${X} #line-people-btn, ${X} #line-docs-btn { display: none !important; }
  /* one width whatever it says, so nothing beside it moves */
  @media (min-width: 760px) { ${X} #mf-tools #map-pick { flex: 0 0 200px !important; width: 200px !important; max-width: 200px !important; height: 44px !important; padding: 0 10px !important; font: 600 15px/1.15 Inter, system-ui, sans-serif !important; text-align: center !important; white-space: normal !important; } }
  #mm-menu { position: fixed; z-index: 2400; box-sizing: border-box; display: flex; flex-direction: column; background: #fff; border: 1px solid #d8cfc0; border-radius: 14px; box-shadow: 0 12px 32px rgba(42,26,44,.22); color: #2a1a2c; font: 500 15px/1.25 Inter, system-ui, sans-serif; overflow: hidden; }
  #mm-menu[hidden] { display: none; }
  #mm-menu .mm-cols { flex: 1; min-height: 0; overflow-y: auto; overscroll-behavior: contain; display: grid; grid-template-columns: 1fr; padding: 6px 8px; }
  #mm-menu.mm-wide .mm-cols { grid-template-columns: 1fr 1.2fr; column-gap: 8px; }
  #mm-menu.mm-wide .mm-sec + .mm-sec { border-left: 1px solid #ece5d9; padding-left: 8px; }
  #mm-menu.mm-wide .mm-sec.mm-full { grid-column: 1 / -1; border-left: 0; border-top: 1px solid #ece5d9; padding-left: 0; margin-top: 4px; }
  #mm-menu.mm-wide .mm-full .mm-rows { display: grid; grid-template-columns: 1fr 1.2fr; column-gap: 16px; }
  #mm-menu h3 { margin: 8px 8px 2px; font: 700 15px/1.3 Inter, system-ui, sans-serif; letter-spacing: 0; text-transform: none; color: #5c5262; }
  #mm-menu h3 small { margin-left: 8px; font: 400 15px/1.3 Inter, system-ui, sans-serif; }
  #mm-menu .mm-row { display: flex; align-items: stretch; }
  #mm-menu .mm-pick { flex: 1; min-width: 0; display: flex; align-items: center; gap: 10px; min-height: 44px; padding: 4px 8px; border: 0; border-radius: 10px; background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; }
  #mm-menu .mm-pick:hover, #mm-menu .mm-side:hover { background: #f6f1e8; }
  #mm-menu .mm-pick[aria-pressed="true"] { background: #efe9f1; font-weight: 700; }
  #mm-menu .mm-pick .mm-t { flex: 1; min-width: 0; }
  #mm-menu .mm-ok { flex: none; width: 18px; height: 18px; visibility: hidden; }
  #mm-menu .mm-pick[aria-pressed="true"] .mm-ok { visibility: visible; }
  #mm-menu .ffx-ic { flex: none; display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; border-radius: 50%; background: var(--c); color: var(--g, #fff); }
  #mm-menu .ffx-ic svg { width: 16px; height: 16px; }
  #mm-menu .mm-side { flex: none; display: inline-flex; align-items: center; justify-content: center; min-width: 44px; min-height: 44px; padding: 0 8px; box-sizing: border-box; border: 0; border-radius: 10px; background: none; color: #2a1a2c; font: 500 15px/1.2 Inter, system-ui, sans-serif; text-decoration: underline; text-underline-offset: .25em; cursor: pointer; }
  #mm-menu .mm-side svg { width: 18px; height: 18px; }
  #mm-menu .mm-foot { flex: none; border-top: 1px solid #ece5d9; padding: 4px 8px; }
  #mm-menu .mm-clear { width: 100%; min-height: 44px; border: 0; border-radius: 10px; background: none; color: #2a1a2c; font: 600 15px Inter, system-ui, sans-serif; text-align: left; padding: 0 8px; cursor: pointer; }
  #mm-menu .mm-clear:disabled { color: #6b6370; cursor: default; }
  #mm-menu :focus-visible { outline: 3px solid #2a1a2c; outline-offset: -3px; }
  /* what was picked, beside the map on a computer */
  ${X} #mf-side.mm-on > :not(#ffl-panel):not(#fc-row):not(#fc-list) { display: none !important; }
  ${X} #mf-side > #ffl-panel { position: static !important; width: auto !important; border: 0 !important; border-radius: 0 !important; box-shadow: none !important; background: none !important; overflow: visible !important; }
  ${X} #mf-side > #ffl-panel[hidden] { display: none !important; }
  ${X} #mf-side > #ffl-panel .ffl-body { overflow: visible; }
  /* the four count buttons */
  #fc-row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.25fr) minmax(0, 1fr); gap: 4px; padding: 10px 10px 8px; }
  #fc-row button { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; min-width: 0; min-height: 56px; padding: 4px; border: 1px solid #ddd3c4; border-radius: 12px; background: #fff; color: #2a1a2c; cursor: pointer; }
  #fc-row button b { display: flex; align-items: center; gap: 6px; font: 700 16px/1.2 Inter, system-ui, sans-serif; font-variant-numeric: tabular-nums; }
  #fc-row button span { font: 500 15px/1.2 Inter, system-ui, sans-serif; } @media (max-width: 460px) { html.ff-big #fc-row { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  #fc-row svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
  #fc-row button:hover:not(:disabled):not([aria-expanded="true"]) { background: #f6f1e8; }
  #fc-row button[aria-expanded="true"] { background: #2a1a2c; border-color: #2a1a2c; color: #fff; }
  #fc-row button:disabled { background: none; border-color: #ece5d9; color: #6b6370; cursor: default; }
  #fc-row button:focus-visible, #fc-list :focus-visible { outline: 3px solid #2a1a2c; outline-offset: 2px; }
  #fc-list { margin: 0 14px 10px; padding: 6px 8px 8px; border: 1px solid #ddd3c4; border-radius: 12px; background: #fff; color: #2a1a2c; font: 500 15px/1.3 Inter, system-ui, sans-serif; }
  #fc-list[hidden] { display: none; }
  #fc-list h2 { margin: 6px 8px; font: 700 15px/1.3 Inter, system-ui, sans-serif; }
  #fc-list ul { list-style: none; margin: 0; padding: 0; }
  #fc-list li > a, #fc-list li > button, #fc-list li > span { display: flex; align-items: center; justify-content: space-between; gap: 10px; width: 100%; min-height: 44px; padding: 4px 8px; box-sizing: border-box; border: 0; border-radius: 8px; background: none; color: #2a1a2c; font: inherit; text-align: left; }
  #fc-list li > a { text-decoration: none; border: 0; }
  #fc-list li > a > b { font-weight: 500; text-decoration: underline; text-decoration-color: #b9b1a2; text-underline-offset: .3em; }
  #fc-list li > a:hover, #fc-list li > button:hover { background: #f6f1e8; }
  #fc-list li > button, #fc-list .fc-more { cursor: pointer; }
  #fc-list small { flex: none; max-width: 45%; font: 400 15px/1.3 Inter, system-ui, sans-serif; color: #5c5262; }
  #fc-list .fc-pics { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; padding: 0 4px; }
  #fc-list .fc-pics li > button { padding: 0; aspect-ratio: 1; overflow: hidden; background: #f2ede4; }
  #fc-list .fc-pics img { width: 100%; height: 100%; object-fit: cover; object-position: 50% 25%; }
  #fc-list .fc-more { display: flex; align-items: center; min-height: 44px; padding: 0 8px; border: 0; background: none; color: #2a1a2c; font: 600 15px Inter, system-ui, sans-serif; text-decoration: underline; text-underline-offset: .25em; }
  /* Places: the count button above opens and closes the list */
  ${X} #ph-panel .ph-listbox > summary { display: none; }
  ${X} #ph-panel .ph-listbox:not([open]) { display: none; }
</style>
`;
function page() {
  const $ = (id) => document.getElementById(id), esc = (t) => String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const wide = matchMedia('(min-width: 1024px)'), zoom = () => parseFloat(getComputedStyle(document.documentElement).zoom) || 1;

  /* ---- 1. Show on map ---- */
  const OK = '<svg class="mm-ok" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 10.5l4 4 8-9"/></svg>';
  const ROUTE = '<span class="ffx-ic" style="--c:#4a2f4e"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="5.5" cy="18" r="2"/><circle cx="18.5" cy="6" r="2"/><path d="M7.5 18H15a3.5 3.5 0 0 0 0-7H9a3 3 0 0 1 0-5h7.5"/></svg></span>';
  let pick, bar, menu;
  // each thing the map can show, once: [its switch in the engine's own controls, icon, name, own page]
  function things() {
    const seen = {}, out = { places: [], journeys: [], patterns: [] };
    const add = (to, id, el, icon, name, page) => { if (id) { if (seen[id]) return; seen[id] = 1; } if (!el.disabled) out[to].push({ id, el, icon, name, page, on: el.type === 'checkbox' ? el.checked : el.getAttribute('aria-pressed') === 'true' }); };
    const own = (i) => { const a = i.closest('.ffl-row').querySelector('.ffl-open'); return a && a.getAttribute('href'); }, title = (i) => i.parentElement.querySelector('span:not(.ffx-ic)').firstChild.textContent;
    const chips = [...bar.querySelectorAll('.ffx-chip[data-l]')], more = [...bar.querySelectorAll('#ffx-menu input[data-l]')], big = [...bar.querySelectorAll('#ffl-menu input[data-l]')];
    const icon = (e) => { const i = e && e.querySelector('.ffx-ic'); return i ? i.outerHTML : ROUTE; }, chip = (c) => add('places', c.dataset.l, c, icon(c), c.textContent.trim());
    chips.filter((c) => c.dataset.l !== 'x-history').forEach(chip);
    more.forEach((i) => add(/^x-(from|to)$/.test(i.dataset.l) ? 'journeys' : 'places', i.dataset.l, i, icon(i.parentElement), i.dataset.l === 'x-home' ? 'Homes' : title(i)));
    chips.forEach(chip);
    big.forEach((i) => add('journeys', i.dataset.l, i, ROUTE, title(i), own(i)));
    bar.querySelectorAll('.mxp-chips > .mxp-chip').forEach((c) => add(c.dataset.kind === 'journey' ? 'journeys' : 'patterns', '', c, c.dataset.kind === 'journey' ? ROUTE : icon(c), c.textContent.trim()));
    out.journeys.sort((a, b) => /^x-/.test(a.id) - /^x-/.test(b.id));
    return out;
  }
  const PAGE = '<svg viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M8 4H4v12h12v-4M11 3h6v6M17 3l-8 8"/></svg>';
  let shown = [];
  function render() {
    const T = things(); shown = [];
    const row = (t) => { shown.push(t); return '<div class="mm-row"><button type="button" class="mm-pick" data-n="' + (shown.length - 1) + '" aria-pressed="' + t.on + '">' + t.icon + '<span class="mm-t">' + esc(t.name) + '</span>' + OK + '</button>'
      + (t.id === 'x-born' && $('mf-birth') ? '<button type="button" class="mm-side mm-gen" aria-label="Birthplaces by generation">By generation</button>' : '')
      + (t.page && !/^wheel/.test(t.page) ? '<a class="mm-side" href="' + esc(t.page) + '" aria-label="' + esc(t.name) + ', its own page" title="Its own page">' + PAGE + '</a>' : '') + '</div>'; };
    const sec = (h, l, c) => l.length ? '<section class="mm-sec' + (c || '') + '" role="group" aria-label="' + h + '"><h3>' + h + (c ? '<small>The same place or date, more than once</small>' : '') + '</h3><div class="mm-rows">' + l.map(row).join('') + '</div></section>' : '';
    menu.innerHTML = '<div class="mm-cols">' + sec('Places and events', T.places) + sec('Journeys', T.journeys) + sec('Patterns', T.patterns, ' mm-full') + '</div><div class="mm-foot"><button type="button" class="mm-clear"' + (shown.some((t) => t.on) ? '' : ' disabled') + '>Clear all</button></div>';
  }
  function place() {
    if (menu.hidden) return;
    const z = zoom(), vw = document.documentElement.getBoundingClientRect().width, r = pick.getBoundingClientRect(), two = vw / z >= 700, w = Math.min(two ? 640 : 400, (vw - 24) / z);
    menu.classList.toggle('mm-wide', two); menu.style.width = w + 'px';
    menu.style.left = Math.max(12, Math.min(r.left, vw - w * z - 12)) / z + 'px';
    const top = Math.max(8, Math.min(r.bottom + 6, innerHeight - 260)); let foot = innerHeight;
    document.querySelectorAll('nav, footer').forEach((e) => { const q = e.getBoundingClientRect(); if (getComputedStyle(e).position === 'fixed' && q.height && q.bottom >= innerHeight - 2 && q.top > innerHeight / 2) foot = Math.min(foot, q.top); });
    menu.style.top = top / z + 'px'; menu.style.maxHeight = (foot - top - 8) / z + 'px';
  }
  function open() { render(); menu.hidden = false; pick.setAttribute('aria-expanded', 'true'); place(); const f = menu.querySelector('button'); if (f) f.focus({ preventScroll: true }); }
  function close(back) { if (menu.hidden) return; menu.hidden = true; pick.setAttribute('aria-expanded', 'false'); if (back) pick.focus({ preventScroll: true }); }
  function set(t) { t.el.click(); }   // the switch the engine built; it draws, fits the map and announces
  // ‹ and › step through everything in the menu, in its order, and round again: one thing on the map at a time
  // (Halley 30 Dec: "i want it to cycle through places, events and journeys too - not just patterns")
  const GROUPS = [['places', 'Places and events'], ['journeys', 'Journeys'], ['patterns', 'Patterns']];
  let live;
  function step(d) {
    close(false); window.ffMapStepAt = Date.now();   // the arrow keeps the focus and the page stays where it is
    const T = things(), all = GROUPS.flatMap((g) => T[g[0]].map((t, i) => Object.assign(t, { say: g[1] + ', ' + (i + 1) + ' of ' + T[g[0]].length + ': ' + t.name })));
    if (!all.length) return;
    const on = all.filter((t) => t.on), at = on.length ? all.indexOf(on[d > 0 ? on.length - 1 : 0]) : d > 0 ? -1 : 0, next = all[(at + d + all.length) % all.length];
    on.filter((t) => t !== next).forEach(set); if (!next.on) set(next);
    live.textContent = next.say;
  }
  function arrows() {
    const wrap = document.createElement('div'); wrap.className = 'mxp-wrap'; pick.before(wrap); pick.classList.add('mxp-fixed');
    const mk = (cls, txt, aria, d) => { const a = document.createElement('button'); a.type = 'button'; a.className = 'mxp-arrow ' + cls; a.textContent = txt; a.setAttribute('aria-label', aria); a.addEventListener('click', () => step(d)); return a; };
    live = document.createElement('span'); live.className = 'mxp-live'; live.setAttribute('aria-live', 'polite');
    wrap.append(mk('mxp-prev', '\u2039', 'Show the previous one on the map', -1), pick, mk('mxp-next', '\u203a', 'Show the next one on the map', 1), live);
    const tools = $('mf-tools'); if (tools && tools._mcDecide) tools._mcDecide();
  }
  // the heading over what was picked names its group
  function group() {
    const h = !card.hidden && card.querySelector('.ffl-top h2'); if (!h) return;
    const T = things(), on = GROUPS.filter((g) => T[g[0]].some((t) => t.on));
    if (h.textContent === 'On the map' && on.length === 1) h.textContent = on[0][1];
  }
  function name() {   // the button says what is on the map
    const T = things(), on = [].concat(T.places, T.journeys, T.patterns).filter((t) => t.on), text = (on.length === 1 ? on[0].name : on.length ? on.length + ' on the map' : 'Show on map') + ' \u25be';
    if (pick.textContent !== text) pick.textContent = text;
    const say = 'Show on map' + (on.length ? '. ' + (on.length > 1 ? on.length + ' on the map: ' : 'On the map: ') + on.map((t) => t.name).join(', ') : '');
    if (pick.getAttribute('aria-label') !== say) pick.setAttribute('aria-label', say);
    if (pick.getAttribute('aria-controls') !== 'mm-menu') pick.setAttribute('aria-controls', 'mm-menu');
  }
  function menuStart() {
    menu = document.createElement('div'); menu.id = 'mm-menu'; menu.hidden = true; menu.setAttribute('role', 'group'); menu.setAttribute('aria-label', 'Show on map');
    document.body.append(menu); pick.setAttribute('aria-expanded', 'false'); arrows();
    document.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('#map-pick')) { e.preventDefault(); e.stopImmediatePropagation(); if (menu.hidden) open(); else close(true); } }, true);
    menu.addEventListener('click', (e) => {
      const p = e.target.closest('.mm-pick'); if (p) { close(true); return set(shown[p.dataset.n]); }
      if (e.target.closest('.mm-clear')) { shown.filter((t) => t.on).forEach(set); return close(true); }
      if (e.target.closest('.mm-gen')) { close(true); $('mf-birth').click(); }
    });
    menu.addEventListener('keydown', (e) => {
      e.stopPropagation(); if (e.key === 'Escape') { e.preventDefault(); return close(true); }
      if (e.key === 'Tab') { const all = menu.querySelectorAll('button:not(:disabled), a'); if (document.activeElement === all[e.shiftKey ? 0 : all.length - 1]) close(true); return; }   // on past either end, from the button
      const l = [...menu.querySelectorAll('.mm-pick, .mm-clear:not(:disabled)')], i = l.indexOf(document.activeElement), d = e.key === 'ArrowDown' ? 1 : e.key === 'ArrowUp' ? -1 : 0;
      if (d && i >= 0) { e.preventDefault(); l[(i + d + l.length) % l.length].focus(); }
    });
    ['pointerdown', 'focusin'].forEach((ev) => document.addEventListener(ev, (e) => { if (!menu.contains(e.target) && !pick.contains(e.target)) close(false); }));
    addEventListener('resize', place);
    if (window.L) { L.DomEvent.disableClickPropagation(menu); L.DomEvent.disableScrollPropagation(menu); }
    // storymap.html#journeys opens this menu; the engine's own stays shut
    const asked = () => location.hash === '#journeys', shut = () => { const d = !bar.hidden && bar.querySelector('.pick-close'); if (d) d.click(); };
    new MutationObserver(() => { if (!bar.hidden) { shut(); if (asked()) open(); } }).observe(bar, { attributes: true, attributeFilter: ['hidden'] });
    shut(); if (asked() || window.FF_BJ) open();
    new MutationObserver(name).observe(pick, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ['aria-label', 'aria-controls'] });
    new MutationObserver(() => { name(); later(); }).observe(bar, { subtree: true, childList: true, attributes: true, attributeFilter: ['aria-pressed', 'disabled'] });
    name();
  }

  /* ---- 2. what was picked is explained beside the map ---- */
  let side, card;
  function sideStart() {
    card = $('ffl-panel'); const host = card.parentElement, fly = map.flyToBounds;
    // the engine keeps 350 px of the map clear for its card; beside the map, the whole map is free
    map.flyToBounds = function (b, o) { if (card.parentElement === side && o && o.paddingBottomRight && o.paddingBottomRight[0] === 350) o = Object.assign({}, o, { paddingBottomRight: [30, 30] }); return fly.call(this, b, o); };
    const home = () => { if (wide.matches) { if (card.parentElement !== side) side.appendChild(card); } else if (card.parentElement !== host) host.appendChild(card); sync(); };
    const sync = () => { const on = !card.hidden && card.parentElement === side; if (on && !side.classList.contains('mm-on')) side.scrollTop = 0; side.classList.toggle('mm-on', on); group(); later(); };
    new MutationObserver(sync).observe(card, { childList: true, attributes: true, attributeFilter: ['hidden'] });
    wide.addEventListener('change', home); home();
  }
  function closeCard() { const x = !card.hidden && card.querySelector('.ffl-x'), at = document.activeElement; if (x) { x.click(); if (!card.hidden) card.querySelector('.ffl-x').click(); if (at && at.isConnected) at.focus({ preventScroll: true }); } }

  /* ---- 3. people, photographs, documents, places ---- */
  const IC = { people: '<circle cx="12" cy="8" r="3.6"/><path d="M4.8 20c.7-4 3.6-6 7.2-6s6.5 2 7.2 6"/>', photos: '<path d="M4 8h3.5L9 5.5h6L16.5 8H20v11H4z"/><circle cx="12" cy="13" r="3.2"/>', docs: '<path d="M7 3h7l4 4v14H7zM14 3v4h4M10 12h5M10 16h5"/>', places: '<path d="M12 21s-6-6.2-6-11a6 6 0 0 1 12 0c0 4.8-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>' };
  const KIND = [['people', 'People', 'person', 'people'], ['photos', 'Photos', 'photo', 'photos'], ['docs', 'Documents', 'document', 'documents'], ['places', 'Places', 'place', 'places']];
  let row, list, at = '', which = '', INDEX = null, all = false, t = 0, F = null;
  const isPhoto = (d) => PHOTO_KINDS.includes(d.k), byYear = (a, b) => (DOCS[a].y || 9999) - (DOCS[b].y || 9999) || a - b;
  const known = {}; (window.FF_PEOPLE || []).forEach((p) => { known[p.id] = p; });
  const person = (n, pid) => ({ n: known[pid] ? known[pid].n : n, pid: known[pid] ? pid : '', y: known[pid] ? known[pid].y : '' });
  const uniq = (l) => { const s = {}; return l.filter((p) => { const k = p.pid || p.n; if (!k || s[k]) return false; s[k] = 1; return true; }); };
  const byNumber = {}; (window.FF_PEOPLE || []).forEach((p) => { if (p.a) byNumber[p.a] = p; });
  function onLines(keys) { const s = new Set(); keys.forEach((k) => ((LINE_PEOPLE[k] || {}).a || []).forEach((a) => s.add(a))); return [...s].sort((a, b) => a - b).map((a) => byNumber[a]).filter(Boolean).map((p) => person(p.n, p.id)); }
  const named = (people) => { const ids = new Set(people.map((p) => p.pid).filter(Boolean)); return DOCS.map((d, i) => i).filter((i) => !DOCS[i].x && (!window.FFShare || !FFShare.on || DOCS[i].b.some((b) => FFShare.has(b))) && (DOCS[i].pp || []).some((p) => ids.has(p[1]))).sort(byYear); };
  const split = (o, docs) => { o.photos = docs.filter((i) => isPhoto(DOCS[i])); o.docs = docs.filter((i) => !isPhoto(DOCS[i])); return o; };
  // an ancestor named in full in a journey's own words; where two share a name, the one whose birth or death year is there too
  const plainName = (n) => n.replace(/\s*["\u201c][^"\u201d]*["\u201d]/g, '');
  function told(text) {
    const by = {}; (window.FF_PEOPLE || []).forEach((p) => { const n = plainName(p.n); if (n.includes(' ') && text.includes(n) && (!window.FFShare || !FFShare.on || (p.b || []).some((b) => FFShare.has(b)))) (by[n] = by[n] || []).push(p); });
    return Object.values(by).flatMap((l) => { const m = l.length === 1 ? l : l.filter((p) => (String(p.y || '').match(/\d{4}/g) || []).some((y) => text.includes(y))); return m.length === 1 ? [person(m[0].n, m[0].id)] : []; });
  }
  function focus() {   // what is being looked at, and who and what belongs to it
    if (!card.hidden) {
      const title = card.querySelector('.ffl-title'); let people; const journey = title && !card.querySelector('.ffx-rows, .ffx-story');
      if (title) people = [...card.querySelectorAll('.ffl-people a, .ffl-people span, .ffx-rows li > a, .ffx-rows li > span')].map((e) => person(e.textContent.trim(), (/person=(P\d+)/.exec(e.getAttribute('href') || '') || [])[1])).concat(journey ? told(card.querySelector('.ffl-body').textContent) : []);
      else { people = []; (window.ffMapLayers ? ffMapLayers.layers : []).filter((l) => bar.querySelector('[data-l="' + l.id + '"][aria-pressed="true"], input[data-l="' + l.id + '"]:checked')).forEach((l) => l.journeys.forEach((j) => { (j.people || []).forEach((p) => people.push(person(p.n, (/person=(P\d+)/.exec(p.href || '') || [])[1]))); if (!j.rows) people.push(...told([j.title, j.when, j.text].join(' '))); (j.rows || []).forEach((r) => (r.who || [r]).forEach((p) => p.n && people.push(person(p.n, p.pid)))); })); }
      people = uniq(people); return split({ name: title ? title.textContent : 'On the map', people }, named(people));
    }
    const pl = window.ffPlaceNow && ffPlaceNow();
    if (pl) {
      const e = INDEX && INDEX[pl.id], sharing = !!(window.FFShare && FFShare.on), docs = e ? (e.d || []).filter((d) => !sharing || FFShare.has(d[4])) : null, short = pl.n.split(',')[0];
      const o = { name: short, place: 1, people: e ? (e.pp || []).filter((p) => !sharing || (known[p[1]] && FFShare.has(known[p[1]].b))).map((p) => person(p[0], p[1])) : null, np: pl.np, nph: pl.ph, ndc: pl.dc };
      if (docs) { o.photos = docs.filter((d) => d[3]); o.docs = docs.filter((d) => !d[3]); } return o;
    }
    if (state.overview && OV.wave >= 0 && OV_WAVES[OV.wave]) {
      const w = OV_WAVES[OV.wave], who = w.who.split(/,\s*|\s+and\s+/), keys = BRANCH_META[w.b].lineFilters.filter((f) => who.includes(f.label)).map((f) => f.key);
      if (keys.length) return split({ name: w.who, people: onLines(keys.map((k) => w.b + '|' + k)) }, DOCS.map((d, i) => i).filter((i) => !DOCS[i].x && DOCS[i].b.includes(w.b) && keys.some((k) => docInLine(DOCS[i], k))).sort(byYear));
    }
    const lk = state.overview ? ovLineKeys() : activeLineKeys().map((k) => state.branch + '|' + k);
    const keys = lk.length ? lk : ovList().flatMap((b) => BRANCH_META[b].lineFilters.map((f) => b + '|' + f.key));
    const name = state.overview ? (lk.length ? lk.map(ovLineLabel).join(' and ') : ovIsAll() ? 'the whole family' : ovList().map(ovName).join(' and ')) : ovName(state.branch);
    const people = onLines(keys);   // the whole family is never fewer than one map layer shows: brothers, sisters and spouses named there count too
    if (name === 'the whole family' && !(window.FFShare && FFShare.on)) (window.ffMapLayers ? ffMapLayers.layers : []).forEach((l) => l.journeys.forEach((j) => { (j.people || []).forEach((p) => people.push(person(p.n, (/person=(P\d+)/.exec(p.href || '') || [])[1]))); (j.rows || []).forEach((r) => (r.who || [r]).forEach((p) => p.n && people.push(person(p.n, p.pid)))); }));
    return split({ name, wheel: 1, people: uniq(people) }, lineDocList());
  }
  const size = (k) => k === 'people' ? (F.people ? F.people.length : F.np) : k === 'photos' ? (F.photos ? F.photos.length : F.nph) : k === 'docs' ? (F.docs ? F.docs.length : F.ndc) : (window.ffPlaceCount ? ffPlaceCount() : 0);
  function paint() {
    F = focus(); const key = F.name + (F.place ? '@' : '') + (card.hidden ? '' : '#'), listbox = document.querySelector('#ph-panel .ph-listbox'), inPlaces = !!F.place;
    if (key !== at) { at = key; which = ''; all = false; }   // something else is being looked at: its lists start closed
    KIND.forEach((k) => {
      const b = row.querySelector('[data-k="' + k[0] + '"]'), n = size(k[0]); b.querySelector('i').textContent = n; b.disabled = !n;
      b.setAttribute('aria-label', n + ' ' + (n === 1 ? k[2] : k[3]) + (k[0] === 'places' ? '' : ', ' + F.name));
      b.setAttribute('aria-expanded', String(k[0] === 'places' ? inPlaces && !!listbox && listbox.open : which === k[0]));
    });
    lists();
  }
  function lists() {
    const items = which && F[which]; list.hidden = !items || !items.length; if (list.hidden) { list.innerHTML = ''; list.dataset.key = ''; return; }
    const key = [at, which, all, items.length].join('|'); if (list.dataset.key === key) return; list.dataset.key = key;
    const cap = which === 'photos' ? 12 : 10, some = all || items.length <= cap + 2 ? items : items.slice(0, cap), k = KIND.find((x) => x[0] === which);
    const doc = (d) => Array.isArray(d) ? { t: d[1], y: d[2], u: 'images/' + d[0] } : DOCS[d];
    list.innerHTML = '<h2>' + k[1] + ', ' + esc(F.name) + '</h2><ul' + (which === 'photos' ? ' class="fc-pics"' : '') + '>' + some.map((x, i) => {
      if (which === 'people') { const y = x.y ? '<small>' + esc(x.y) + '</small>' : ''; return '<li>' + (x.pid ? '<a href="wheel.html?person=' + x.pid + '"><b>' + esc(x.n) + '</b>' + y + '</a>' : '<span>' + esc(x.n) + '</span>') + '</li>'; }
      const d = doc(x); return which === 'photos' ? '<li><button type="button" data-i="' + i + '" title="' + esc(d.t) + '"><img src="' + esc(d.u) + '" alt="' + esc(d.t) + '" loading="lazy"></button></li>' : '<li><button type="button" data-i="' + i + '">' + esc(d.t) + (d.y ? '<small>' + esc(d.y) + '</small>' : '') + '</button></li>';
    }).join('') + '</ul>' + (some.length < items.length ? '<button type="button" class="fc-more" data-all>Show all ' + items.length + '</button>' : '') + (which === 'people' && F.wheel ? '<button type="button" class="fc-more" data-wheel>See them on the Wheel</button>' : '');
  }
  function later() { clearTimeout(t); t = setTimeout(paint, 40); }
  function countsStart() {
    row = document.createElement('div'); row.id = 'fc-row'; row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'What is here');
    row.innerHTML = KIND.map((k) => '<button type="button" data-k="' + k[0] + '" aria-expanded="false"' + (k[0] === 'places' ? '' : ' aria-controls="fc-list"') + '><b><svg viewBox="0 0 24 24" aria-hidden="true">' + IC[k[0]] + '</svg><i style="font-style:normal">0</i></b> <span>' + k[1] + '</span></button>').join('');
    list = document.createElement('div'); list.id = 'fc-list'; list.hidden = true; side.prepend(row, list);
    row.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return; const k = b.dataset.k, box = document.querySelector('#ph-panel .ph-listbox');
      if (k !== 'places') { which = which === k ? '' : k; all = false; return paint(); }
      which = '';
      if (!ffPlaceNow()) { closeCard(); $('mf-places').click(); box.open = true; } else if (!card.hidden) { closeCard(); box.open = true; } else box.open = !box.open;
      paint(); if (box.open) box.scrollIntoView({ block: 'nearest' });
    });
    list.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      if ('all' in b.dataset) { const n = list.querySelectorAll('li').length; all = true; lists(); const f = list.querySelectorAll('li > a, li > button')[n]; return f && f.focus(); }
      if ('wheel' in b.dataset) return openPeople();
      const l = F[which], own = (d) => Array.isArray(d) ? DOCS.findIndex((x) => x.f === d[0]) : d, i = +b.dataset.i;
      if (own(l[i]) >= 0) { const l2 = l.map(own).filter((x) => x >= 0); openDocs(l2, l2.indexOf(own(l[i]))); }
      else location.href = 'discoveries.html?view=' + (which === 'photos' ? 'album' : 'records') + '&photo=' + encodeURIComponent(l[i][0]);
    });
    ['ovPanelRender', 'ovWaveMarks', 'paintLinePills', 'ovDraw'].forEach((f) => { const was = window[f]; if (typeof was === 'function') window[f] = function () { const r = was.apply(this, arguments); later(); return r; }; });
    document.addEventListener('ff-place-shown', (e) => { if (e.detail && e.detail.id && !e.detail.quiet) closeCard(); later(); });
    ['ff-family-change', 'ff-place-list'].forEach((e) => document.addEventListener(e, later));
    if (window.FFSearch) FFSearch.data((D) => { if (!D) return; INDEX = {}; D.place.forEach((p) => { if (!INDEX[p.i] || p.pp) INDEX[p.i] = p; }); later(); });
    paint();
  }

  let n = 0;
  (function go() {
    pick = $('map-pick'); bar = $('ffx-bar'); side = $('mf-side'); card = $('ffl-panel');
    if (!pick || !bar || !side || !card || !window.ffPlaceNow || !$('ph-panel')) { if (++n < 100) setTimeout(go, 100); return; }
    menuStart(); sideStart(); countsStart();
  })();
}
const SCRIPT = `<script id="${TAG}-js">\n/* tools/map_menu_26dec.js */\n(${page.toString()})();\n</script>\n`;

const was = fs.readFileSync(FILE, 'utf8'); let s = was;
const die = (m) => { console.error('map_menu: ' + m); process.exit(1); };
// one change in the page's own code: old text once, or the new text already there
function swap(what, old, now) { const n = s.split(old).length - 1; if (s.includes(now)) return; if (n !== 1) die(what + ': found ' + n + ' times'); s = s.replace(old, () => now); }
const cut = (a, b) => { const i = s.indexOf(a); if (i >= 0) { const j = s.indexOf(b, i); s = s.slice(0, i) + s.slice(j + b.length); } };
cut('<style id="' + TAG + '">', '</style>\n'); cut('<script id="' + TAG + '-js">', '</script>\n');
const spot = s.indexOf('<style id="map-phone-room-19dec">'); if (spot < 0) die('no map-phone-room block');
s = s.slice(0, spot) + STYLE + SCRIPT + s.slice(spot);
/* 4. Places */
if (!s.includes('window.ffMapLayers = FFMapLayers.attach(')) swap('attach', 'FFMapLayers.attach(', 'window.ffMapLayers = FFMapLayers.attach(');
const boxRe = /\n\s*'<div class="ph-find"><label for="ph-find">[^\n]*/; s = s.replace(boxRe, '');
swap('wireFind', "    const box = document.getElementById('ph-find'), lb = panel.querySelector('.ph-listbox');\n", "    panel.querySelector('.ph-listbox').addEventListener('toggle', () => document.dispatchEvent(new CustomEvent('ff-place-list')));\n");
s = s.replace(/    box\.addEventListener\('input', \(\) => \{ refreshPlaces\(\);[^\n]*\n    box\.addEventListener\('keydown',[^\n]*\n/, '');
swap('names', "      (whoLine ? '<p>' + whoLine + '</p>' : '') +\n      (nums ? '<p class=\"ph-meta\">' + esc(nums) + '</p>' : '') +\n", "      /* who and how many: the count buttons above (tools/map_menu_26dec.js) */\n");
s = s.replace(/    const who = p\.ppl\.map\([^\n]*\n    const more = p\.np[^\n]*\n    const whoLine[^\n]*\n    const pics[^\n]*\n    const nums[^\n]*\n/, '');
swap('families', "p.br.map((b) => NAME[b]).filter(Boolean).join(' and ')", "p.br.map((b) => NAME[b]).filter(Boolean).join(', ').replace(/, ([^,]*)$/, ' and $1')");
swap('link', "'\">Everything that happened in ' + esc(short) + ' ›</a>'", "'\">Everything that happened in ' + esc(short) + (p.ev ? ' (' + count(p.ev, 'event', 'events') + ')' : '') + ' ›</a>'");
const SHARE = "/* a shared link lists only the shared families' places */ const shares = (p) => !window.FFShare || !FFShare.on || FFShare.has(p.br || p.b);\n  ";
if (!s.includes('const shares = (p)')) { swap('scoped', 'function scoped() { const s = shownBranches(), all = everyPlace(); return PH.map((p, j) => j).filter((j) => all ||', SHARE + 'function scoped() { const s = shownBranches(), all = everyPlace(); return PH.map((p, j) => j).filter((j) => shares(PH[j]) && (all ||');
  swap('scoped end', '(PH[j].br || [PH[j].b]).some((b) => s.includes(b))); }', '(PH[j].br || [PH[j].b]).some((b) => s.includes(b)))); }'); }
const API = `  // tools/map_menu_26dec.js: the search and the count buttons use these
  window.ffPlaceNow = () => (on && cur >= 0 ? PH[cur] : null);
  window.ffPlaceCount = () => scoped().length;
  window.ffOpenPlace = (id) => {
    const j = PH.findIndex((p) => p.id === id); if (j < 0 || !panel || !shares(PH[j]) || state.view === 'timeline') return false;
    if (!on) start();
    if (!scoped().includes(j)) { const a = document.getElementById('ph-allp'); if (a) { a.checked = true; refreshPlaces(); } }
    setTimeout(() => { if (on) { show(j); const h = body.querySelector('.ph-name'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } } }, 70);
    return true;
  };

`;
if (!s.includes('window.ffPlaceNow =')) swap('api', '  function start() {\n    on = true; btn.setAttribute', API + '  function start() {\n    on = true; btn.setAttribute');
if (CHECK) { if (s !== was) { console.error('storymap.html is out of date: run node tools/map_menu_26dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (s !== was) fs.writeFileSync(FILE, s); console.log('storymap.html: ' + (s === was ? 'no change' : 'written'));
