#!/usr/bin/env node
/* Family patterns open beside the map, not over it (Halley 19 Dec 2026: "if i click 'two branches one town' my expected UX
   is the box closes and the info pops into the right, and shows on the map. instead, a box opens up, the map is hidden
   (the map is the star) and i don't really get what i was supposed to learn").
   - Picking a pattern (a pill in Explore patterns, or the ‹ › arrows) closes the menu; the pattern's places show on the map
     (the pattern code already pins and fits them) and its explanation moves into a card at the top of the right-hand panel,
     titled with the pattern's name. The card's × takes the pattern off the map, like pressing its pill again.
   - The pattern text says plainly what the pattern is; an open question is a "Help solve it" link to its mystery instead of
     a sentence about what the records do not show (visitor-text rule; conflicts and open questions live in Mysteries).
   Safe to rerun:  node tools/map_patterns_side_19dec.js [--check]   (identical in all three archives; an archive without
   family patterns gets the card code, which then never shows). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check'), TAG = 'map-patterns-side-19dec';
// pattern text: [old, new]; applied only where the old text is on the page
const COPY = [
  ["text:'A 1952 newspaper described Clifford as a Lisbon man. Peggy’s report cards document Lisbon High School attendance from 1956 to 1959. Their records do not establish where Tom and Peggy met.'",
   "text:'The Hiam and Berg sides both lead to Lisbon. A 1952 newspaper called Clifford a Lisbon man, and Peggy went to Lisbon High School from 1956 to 1959. How did Tom and Peggy meet?'"],
  ["text:'Both lived in Appleton before their wedding there on September 17, 1955.",
   "text:'The Georgeson and Rosenow sides meet in Appleton. Both lived there before their wedding on September 17, 1955."],
  ["text:'Clifford Hiam was born here in 1910 and spent his final two years back here in business. The business records do not establish his residence.'",
   "text:'Clifford Hiam was born here in 1910, and came back to do business here in his last two years.'"],
  ["text:'Newspaper coverage associated him with Lisbon in 1952. The records establish a connection with the town without locating the place where he found the balloon.'",
   "text:'Newspapers tied him to Lisbon in 1952. Where did he find the balloon?'"],
  ["text:'The 1880 and 1920 census households connect three generations. The reason for naming the younger Mary remains open.'",
   "text:'The 1880 and 1920 census households connect three generations here. Why was the younger Mary given that name?'"],
  ["'Five records trace three Raimann generations, from an 1841 wedding to an 1899 school report. The records do not establish uninterrupted residence.'",
   "'Five records from Radnice trace three Raimann generations, from an 1841 wedding to an 1899 school report.'"],
  // 06 L-pt-d: "here" read as living there; the place is named instead
  ["'Five records trace three Raimann generations here, from an 1841 wedding to an 1899 school report.'",
   "'Five records from Radnice trace three Raimann generations, from an 1841 wedding to an 1899 school report.'"],
  ["'Peggy’s elementary school records name Fargo. Her eighth-grade and freshman schools are still unidentified.'",
   "'Peggy’s elementary school records name Fargo.'"],
  ["'Local newspaper accounts list bridge lumber under Joseph Bobier’s name. Separate census pages put Margaret and Ella in the same school district without locating their households.'",
   "'Local newspapers list bridge lumber under Joseph Bobier’s name, and census pages put Margaret and Ella in the same school district.'"],
  ["link.textContent = place.href.startsWith('mysteries') ? 'Read the question' :", "link.textContent = place.href.startsWith('mysteries') ? 'Help solve it' :"],
  ["link.textContent = href.startsWith('discoveries') ? 'Read the family story' : 'Open the mystery';", "link.textContent = href.startsWith('discoveries') ? 'Read the family story' : 'Help solve it';"]
];
const BLOCK = `<style id="${TAG}">
  /* a family pattern is explained beside the map (tools/map_patterns_side_19dec.js) */
  #mxp-card { flex: none; margin: 12px 16px 4px; padding: 10px 14px 12px; background: #fff; border: 1px solid #e4dccf; border-left: 4px solid #5a3d6b; border-radius: 12px;
    max-height: 46%; overflow: auto; font: 400 15px/1.45 Inter, system-ui, sans-serif; color: #2a1a2c; }
  #mxp-card[hidden] { display: none !important; }
  #mxp-card .mxp-card-top { display: flex; align-items: flex-start; gap: 8px; }
  #mxp-card .mxp-card-eb { margin: 0; font: 700 15px/1.3 Inter, system-ui, sans-serif; letter-spacing: .08em; text-transform: uppercase; color: #5a3d6b; }
  #mxp-card h2 { margin: 2px 0 6px; font: 700 18px/1.25 'Playfair Display', Georgia, serif; }
  #mxp-card .mxp-card-x { margin-left: auto; flex: none; width: 44px; height: 44px; margin-top: -6px; margin-right: -8px; border: 0; border-radius: 50%; background: transparent; color: #2a1a2c; font: 400 26px/1 Inter, system-ui, sans-serif; cursor: pointer; }
  #mxp-card .mxp-card-x:hover { background: #f3eee4; }
  #mxp-card .mxp-card-x:focus-visible, #mxp-card button:focus-visible, #mxp-card a:focus-visible { outline: 3px solid #b79fba; outline-offset: 2px; }
  #mxp-card .mxp-card-body > * { display: block !important; position: static !important; margin: 0 !important; padding: 0 !important; background: transparent !important; border: 0 !important; box-shadow: none !important; max-height: none !important; }
  #mxp-card .mxp-card-body p { margin: 0 0 10px !important; }
  #mxp-card .mxp-card-body button { display: block; min-height: 44px; padding: 0 !important; border: 0; background: none; color: #2a1a2c; font: 700 15px/1.3 Inter, system-ui, sans-serif; text-align: left; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
  #mxp-card .mxp-card-body button[aria-pressed="true"] { color: #5a3d6b; }
  #mxp-card .mxp-card-body a { color: #5a3d6b; font-weight: 600; text-decoration: underline; }
  #mxp-card .mxp-card-body strong { display: block; margin-top: 6px; }
  #map > #mxp-card { position: absolute; z-index: 1000; left: 6px; right: 6px; bottom: 6px; height: 50%; max-height: none; margin: 0; box-sizing: border-box; box-shadow: 0 8px 24px rgba(42,26,44,.2); cursor: auto; }
</style>
<script id="${TAG}-js">
/* tools/map_patterns_side_19dec.js: the pattern that is on the map is explained in a card at the top of the right-hand panel */
(function () {
  let home = null;   // where the explanation came from, so it goes back when the pattern is taken off
  function card() {
    const side = document.getElementById('mf-side'); if (!side) return null;
    let c = document.getElementById('mxp-card');
    if (!c) {
      c = document.createElement('section'); c.id = 'mxp-card'; c.hidden = true; c.setAttribute('aria-labelledby', 'mxp-card-h');
      c.innerHTML = '<div class="mxp-card-top"><div><p class="mxp-card-eb">A pattern in the family</p><h2 id="mxp-card-h"></h2></div>' +
        '<button type="button" class="mxp-card-x" aria-label="Take this off the map">\\u00d7</button></div><div class="mxp-card-body" aria-live="polite"></div>';
      c.querySelector('.mxp-card-x').addEventListener('click', off);
    }
    // on a phone it stands over the bottom of the map, where the other layers' card stands, so the map and what it shows are
    // seen together (30 Dec); on a computer it is in the panel beside the map
    const m = small.matches && document.getElementById('map'), at = m || side;
    if (c.parentElement !== at) { if (m) { m.append(c); if (window.L && !c._mxpStop) { c._mxpStop = 1; L.DomEvent.disableClickPropagation(c); L.DomEvent.disableScrollPropagation(c); } } else side.prepend(c); }
    return c;
  }
  const small = matchMedia('(max-width: 759px)'); small.addEventListener('change', () => sync());
  function showing() {
    const d = document.querySelector('#gh-story-context > details[open]');
    if (d) { d._mxpBody = d._mxpBody || d.querySelector(':scope > div'); return d._mxpBody && { node: d._mxpBody, home: d, kind: d.dataset.kind, title: d.querySelector('summary').textContent.trim() }; }
    const t = document.querySelector('#map-context > button[aria-expanded="true"]'), pn = document.getElementById('map-context-panel');
    if (t && pn) return { node: pn, home: document.getElementById('map-context'), kind: t.dataset.kind, title: t.textContent.replace(/\\s*\\u25be\\s*$/, '').trim() };
    return null;
  }
  function putBack() { if (home && home.node.parentElement && home.node.parentElement.classList.contains('mxp-card-body')) home.home.appendChild(home.node); home = null; }
  function sync() {
    const c = card(); if (!c) return;
    const s = showing();
    if (!s) { putBack(); c.hidden = true; return; }
    if (!home || home.node !== s.node) { putBack(); c.querySelector('.mxp-card-body').replaceChildren(s.node); home = s; }
    s.node.hidden = false;
    const h = c.querySelector('#mxp-card-h'), was = c.hidden ? '' : h.textContent;
    h.textContent = s.title; c.hidden = false; c.querySelector('.mxp-card-eb').textContent = s.kind === 'journey' ? 'A journey in the family' : 'A pattern in the family';
    const side = document.getElementById('mf-side'); if (side) side.scrollTop = 0;
    // after the visitor's own pick (not a link or a page load): focus goes to the card's heading (06 L-pt-b), and on a
    // phone, where the panel is under the map, the card is brought into sight (06 M-pt-a); a desktop card is already there
    if (was !== s.title && Date.now() - picked < 2000 && !(Date.now() - (window.ffMapStepAt || 0) < 2000)) {
      picked = 0; h.setAttribute('tabindex', '-1');
      try { h.focus({ preventScroll: true }); } catch (e) {}
      const r = c.getBoundingClientRect(), low = window.innerHeight - (document.querySelector('.ffs-tabs') ? document.querySelector('.ffs-tabs').getBoundingClientRect().height : 0);
      if (r.top < 0 || r.top > low - 80) try { c.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } catch (e) {}
    }
  }
  let picked = 0;   // time of the visitor's last pattern pick
  document.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('.mxp-chips .mxp-chip')) picked = Date.now(); }, true);
  function off() {   // the same as pressing the pattern's pill again
    const on = document.querySelector('.mxp-chips .mxp-chip[aria-pressed="true"]');
    if (on) on.click();
    else { const d = document.querySelector('#gh-story-context > details[open]'); if (d) d.open = false;
      const t = document.querySelector('#map-context > button[aria-expanded="true"]'); if (t) t.click(); }
    setTimeout(sync, 0);
    const pick = document.getElementById('map-pick'); if (pick) pick.focus();
  }
  let t = 0; const later = () => { clearTimeout(t); t = setTimeout(sync, 40); };
  document.addEventListener('toggle', later, true);
  document.addEventListener('click', (e) => {
    const chip = e.target.closest && e.target.closest('.mxp-chips .mxp-chip');
    if (chip) setTimeout(() => {   // a pattern was picked: close the menu so the map shows it
      const bar = document.getElementById('ffx-bar'), done = bar && bar.querySelector('.pick-close');
      if (bar && !bar.hidden && done && chip.getAttribute('aria-pressed') === 'true') done.click();
    }, 60);
    later();
  }, true);
  function watch() {
    const mc = document.getElementById('map-context');
    if (mc && !mc.dataset.mxpSide) { mc.dataset.mxpSide = '1'; new MutationObserver(later).observe(mc, { subtree: true, attributes: true, attributeFilter: ['aria-expanded', 'hidden'] }); }
    sync();
  }
  if (document.readyState === 'complete') setTimeout(watch, 300); else window.addEventListener('load', () => setTimeout(watch, 300));
  document.addEventListener('ff-map-scope-change', () => setTimeout(watch, 200));
})();
</script>
`;
const file = path.join(ROOT, 'storymap.html'), sm = fs.readFileSync(file, 'utf8');
let out = sm, n = 0;
COPY.forEach(([a, b]) => { if (out.includes(a)) { out = out.split(a).join(b); n++; } });
// rewritten where it stands (other tools keep their own block last before </body>); a new one goes before </body>
const OLD = new RegExp('<style id="' + TAG + '">[\\s\\S]*?</style>\\n<script id="' + TAG + '-js">[\\s\\S]*?</script>\\n');
if (OLD.test(out)) out = out.replace(OLD, () => BLOCK);
else { const at = out.lastIndexOf('</body>'); out = out.slice(0, at) + BLOCK + out.slice(at); }
if (CHECK) { if (out !== sm) { console.error('storymap.html is out of date: run node tools/map_patterns_side_19dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (out !== sm) fs.writeFileSync(file, out);
console.log('storymap.html: patterns beside the map' + (n ? ', ' + n + ' text changes' : '') + (out === sm ? ' (no change)' : ''));
