#!/usr/bin/env node
/* Council map review pass 3 (14 Dec 2026): a Depth control on the Map of moves, the same pattern as the Wheel's.
   Same file in all three archives; safe to rerun.

     node tools/map_generations_14dec.js           # apply
     node tools/map_generations_14dec.js --check   # exit 1 if storymap.html is out of date

   Generation 1 is the archive's reference person (the Wheel's centre, ahnentafel 1), never the viewer. Each stop on the
   map gets the generation of the closest-in person tied to it: the people its story already links (ERA_PEOPLE, from
   tools/era_people_13dec.js) and the people its "anc" list names, by the same rule as that tool (exactly one person on
   the Wheel of that name who lived at that time; a couple written "Elmo & Emily Berg" also tries "Elmo Berg"). A wife written under her married
   name is not matched, because the Wheel keeps maiden names and a daughter of that name could be taken for her. Only generation numbers go into the page, no names. A stop tied to nobody stays on the map at every depth
   (Council: unmatched stops never silently disappear), and the control says how many there are.

   A move is kept when the place it arrives at is kept: its people include someone within the depth, so the place they
   left stays on the map as its start. The page's own ROUTES are filtered in place, so every view that draws from them
   (one branch, several lines, All, Everyone) follows the same depth. The depth is shared with the Wheel through
   sessionStorage 'ff-wheel-depth' {root: 1, gen}, the Wheel's own store (a depth picked on the Wheel for its archive
   reference opens the map at that depth, and the other way round).

   Also (nav shell thread, 14 Dec): the overview's "clearLayers of null" race when a branch tab is pressed in the first
   second (ovDraw before the overview layer exists), and the count-chip row that ran over the map at 916 x 651 with
   Bigger text (#line-filters had flex-basis 100% inside the column-layout bar). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const TAG = 'map-pass3-14dec';

function literal(src, marker) {   // the array or object literal that follows marker, evaluated
  const at = src.indexOf(marker); if (at < 0) throw new Error('not found: ' + marker);
  const i = src.slice(at).search(/[\[{]/) + at;
  let d = 0, q = null, k = i;
  for (; k < src.length; k++) {
    const c = src[k];
    if (q) { if (c === '\\') { k++; continue; } if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === '`') { q = c; continue; }
    if (c === '/' && src[k + 1] === '/') { k = src.indexOf('\n', k); continue; }
    if (c === '[' || c === '{') d++;
    else if (c === ']' || c === '}') { d--; if (d === 0) break; }
  }
  return Function('"use strict"; return (' + src.slice(i, k + 1) + ');')();
}
const norm = (n) => String(n || '').replace(/"[^"]*"/g, '').replace(/\([^)]*\)/g, '').replace(/[.,]+$/, '').replace(/\s+/g, ' ').trim();
const years = (p) => { const m = String(p.lifespan || '').match(/\d{4}/g) || []; return [m[0] ? +m[0] : null, m.length > 1 ? +m[m.length - 1] : null]; };
const key = (e) => [e.branch, e.s, e.e, e.lat, e.lng].join('|');

const wheel = fs.readFileSync(path.join(ROOT, 'wheel.html'), 'utf8');
const anc = Object.values(literal(wheel, 'const ANCESTORS = '));
const genOf = {};   // a person on more than one pedigree path counts at the closest generation
anc.forEach((p) => { if (p.pid && Number.isFinite(p.gen) && (!(p.pid in genOf) || p.gen < genOf[p.pid])) genOf[p.pid] = p.gen; });
const people = anc.filter((p) => !p.private && p.pid && p.name);
const byName = {};
people.forEach((p) => {
  const n = norm(p.name), w = n.split(' ');
  if (w.length < 2) return;
  (byName[n] = byName[n] || []).push(p);
});
const alive = (e) => (p) => { const [b, d] = years(p); return (b || 0) - 10 <= e.e && (d || 9999) + 10 >= e.s; };
function one(list, e) { const c = (list || []).filter(alive(e)); const ids = new Set(c.map((p) => p.pid)); return ids.size === 1 ? c[0].pid : null; }
function namesIn(text) {   // "Elmo & Emily Berg; Donald Georgeson and his mother Margaret" -> full names to try
  const out = [];
  String(text || '').split(/;/).forEach((part) => {
    part = part.replace(/\b(with|and their|and his|and her|including|children|daughters?|sons?|widowed|at|next door to)\b.*$/i, '');
    const pair = part.split(/\s+(?:&|and)\s+/).map(norm).filter(Boolean);
    const last = pair.length ? pair[pair.length - 1].split(' ') : [];
    pair.forEach((n) => { out.push(n); if (!n.includes(' ') && last.length > 1) out.push(n + ' ' + last[last.length - 1]); });
  });
  return out.filter((n) => n.split(' ').length >= 2);
}

const file = path.join(ROOT, 'storymap.html');
const sm = fs.readFileSync(file, 'utf8');
const eras = literal(sm, 'const ALL_ERAS = ');
const EP = literal(sm, 'const ERA_PEOPLE = ');
const GEN = {}; let tied = 0;
eras.forEach((e) => {
  const pids = new Set(Object.values(EP[key(e)] || {}));
  namesIn(e.anc).forEach((n) => { const pid = one(byName[n], e); if (pid) pids.add(pid); });
  const gs = [...pids].map((pid) => genOf[pid]).filter(Number.isFinite);
  if (gs.length) { GEN[key(e)] = Math.min(...gs); tied++; }
});

const STYLE = `<style id="${TAG}">
  /* Council map review pass 3 (tools/map_generations_14dec.js): Depth on the map, under Fit and Map style */
  .ffs-ctl .ffs-depth { display: flex; align-items: center; gap: 6px; min-height: 44px; padding: 0 8px 0 12px; border: 1px solid #C9C2B4; border-radius: 10px; background: #fff; color: #2a1a2c; font: 600 14px Inter, system-ui, sans-serif; box-shadow: 0 1px 4px rgba(42,26,44,.18); }
  .ffs-ctl .ffs-depth select { min-height: 40px; border: 0; background: transparent; color: #2a1a2c; font: 500 14px Inter, system-ui, sans-serif; cursor: pointer; padding: 0 2px; }
  .ffs-ctl .ffs-depth:focus-within { outline: 3px solid #b79fba; outline-offset: 2px; }
  .ffs-ctl .ffs-depth select:focus-visible { outline: none; }
  .ffs-ctl .ffs-gen-note { max-width: 190px; margin: 0; padding: 6px 10px; border-radius: 10px; background: rgba(255,255,255,.94); color: #2a1a2c; font: 400 13px/1.35 Inter, system-ui, sans-serif; box-shadow: 0 1px 4px rgba(42,26,44,.18); }
  .ffs-ctl .ffs-gen-note:empty { display: none; }
  /* a short map (laptop + Bigger text): Depth and its note move beside Fit instead of running off the map (06 F-m3-a) */
  .ffs-ctl.ffs-tight .ffs-depth { position: absolute; top: 0; left: var(--ffs-col, 100px); white-space: nowrap; }
  .ffs-ctl.ffs-tight .ffs-gen-note { position: absolute; top: 52px; left: var(--ffs-col, 100px); width: 170px; box-sizing: border-box; }
  /* nav shell thread 14 Dec: in the stacked bar (up to 1023 px) the count chips row is as tall as its chips */
  @media (max-width: 1023px) { html body #mf-bar #line-filters { flex: 0 0 auto !important; } }
</style>
`;

const SCRIPT = `<script id="${TAG}-js">
/* Council map review pass 3 (tools/map_generations_14dec.js). Generation numbers only: 1 is the archive's reference person. */
(function () {
  const GEN = ${JSON.stringify(GEN)};
  if (typeof ALL_ERAS === 'undefined' || typeof ROUTES === 'undefined') return;
  const eraGen = ALL_ERAS.map((e) => GEN[[e.branch, e.s, e.e, e.lat, e.lng].join('|')] || 0);   // 0 = not tied to one person
  const ORIG = {}; Object.keys(ROUTES).forEach((k) => { ORIG[k] = ROUTES[k].map((s) => Object.assign({}, s)); });
  const MAXG = Math.max(3, ...eraGen);
  let depth = 0;   // 0 = all generations
  const ok = (g) => !depth || !eraGen[g] || eraGen[g] <= depth;

  // ROUTES are filtered in place, so every view drawn from them follows the same depth
  function filterRoutes() {
    Object.keys(ORIG).forEach((k) => {
      const src = ORIG[k], keep = new Set();
      src.forEach((s) => { if (ok(s.g)) { keep.add(s.g); if (s.f !== null && s.f !== undefined) keep.add(s.f); } });   // a kept move keeps the place it left
      ROUTES[k] = src.filter((s) => keep.has(s.g)).map((s) => {
        const t = Object.assign({}, s);
        if (!ok(s.g) || (t.f !== null && t.f !== undefined && !keep.has(t.f))) t.f = null;
        return t;
      });
    });
  }
  if (typeof ovStops === 'function') { const os = ovStops; window.ovStops = function () { const r = os.apply(this, arguments); return depth ? r.filter((e) => ok(ALL_ERAS.indexOf(e))) : r; }; }
  // nav shell thread 14 Dec: a branch tab pressed in the first second drew before the overview layer existed
  if (typeof ovDraw === 'function') { const od = ovDraw; window.ovDraw = function () { if (typeof OV === 'undefined' || !OV.layer || !OV.labels) return; return od.apply(this, arguments); }; }

  function shownStops() {
    try {
      if (state.overview) {
        if (OV.mode === 'everyone') return ovStops().map((e) => ALL_ERAS.indexOf(e));
        const g = new Set(); ovSelChains().forEach((c) => c.route.forEach((st) => g.add(st.g))); return [...g];
      }
      return activeRoute().map((s) => s.g);
    } catch (e) { return []; }
  }
  function note() {
    const n = document.getElementById('ffs-gen-note'); if (!n) return;
    if (!depth) { n.textContent = ''; return; }
    // a stop tied to nobody that comes after a stop within the depth on the same line is that family's later home, so
    // only the others are counted as open questions
    const after = (i) => Object.keys(ORIG).some((k) => { const r = ORIG[k], at = r.findIndex((s) => s.g === i); return at > 0 && r.slice(0, at).some((s) => eraGen[s.g] && eraGen[s.g] <= depth); });
    const g = shownStops(), loose = g.filter((i) => !eraGen[i] && !after(i)).length;
    n.textContent = !g.length ? 'Nothing here within ' + depth + ' generations.'
      : loose ? (loose === 1 ? '1 place not yet tied to a person always shows.' : loose + ' places not yet tied to a person always show.') : '';
  }
  function redraw() {
    filterRoutes();
    try { OV.chains = null; } catch (e) {}
    try { multiCache.key = ''; } catch (e) {}
    try {
      if (state.overview) ovShow(ovList().slice(), OV.mode);
      else setActiveLine(state.activeLine === 'MULTI' ? 'MULTI' : state.activeLine);
    } catch (e) {}
    note();
  }
  function save() {
    try {
      if (depth) sessionStorage.setItem('ff-wheel-depth', JSON.stringify({ root: 1, gen: depth }));
      else { const d = JSON.parse(sessionStorage.getItem('ff-wheel-depth') || 'null'); if (d && d.root === 1) sessionStorage.removeItem('ff-wheel-depth'); }
    } catch (e) {}
  }
  function build() {
    const style = document.getElementById('ffs-style');
    if (!style) return setTimeout(build, 150);
    if (document.getElementById('ffs-gen')) return;
    // wrapped last (after the card refill), so the place link reads the card's new stop
    ['setActiveLine', 'buildBranchExperience'].forEach((f) => {
      const o = window[f]; if (typeof o !== 'function') return;
      window[f] = function () { const r = o.apply(this, arguments); try { if (window.ffPlaceLinkSync) window.ffPlaceLinkSync(); } catch (e) {} return r; };
    });
    try { if (window.ffPlaceLinkSync) window.ffPlaceLinkSync(); } catch (e) {}
    const box = document.createElement('label'); box.className = 'ffs-depth'; box.htmlFor = 'ffs-gen';
    let opts = '<option value="0">All generations</option>';
    for (let g = 3; g <= MAXG; g++) opts += '<option value="' + g + '">' + g + ' Generations</option>';
    box.innerHTML = '<span>Depth</span><select id="ffs-gen" aria-describedby="ffs-gen-note">' + opts + '</select>';
    const p = document.createElement('p'); p.className = 'ffs-gen-note'; p.id = 'ffs-gen-note'; p.setAttribute('role', 'status');
    const menu = document.getElementById('ffs-menu');
    style.parentElement.insertBefore(box, menu && menu.parentElement === style.parentElement ? menu : null);
    style.parentElement.insertBefore(p, menu && menu.parentElement === style.parentElement ? menu : null);
    // keep the column inside the map: when it would run past the map's foot, Depth sits beside Fit and Map style
    const ctl = box.parentElement;
    const fit = () => {
      ctl.classList.remove('ffs-tight');
      const z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1, m = map.getContainer().getBoundingClientRect();
      let foot = Math.min(m.bottom, window.innerHeight);
      [].forEach.call(document.querySelectorAll('#play-pause-btn, #ov-controls'), (e) => { const r = e.getBoundingClientRect(); if (r.height && r.top > m.top && r.top < foot) foot = r.top; });
      const last = (p.textContent ? p : box).getBoundingClientRect();
      if (last.bottom <= foot - 8) return;
      const w = Math.max(...[].map.call(ctl.querySelectorAll(':scope > button'), (b) => b.getBoundingClientRect().width));
      if (ctl.getBoundingClientRect().left + w + 8 + Math.max(box.getBoundingClientRect().width, p.textContent ? 170 * z : 0) > m.right - 8) return;   // no room beside: stay in the column
      ctl.style.setProperty('--ffs-col', Math.round(w / z + 8) + 'px');
      ctl.classList.add('ffs-tight');
    };
    window.addEventListener('resize', () => setTimeout(fit, 120));
    new MutationObserver(() => setTimeout(fit, 60)).observe(document.documentElement, { attributes: true, attributeFilter: ['class', 'style'] });
    new MutationObserver(() => fit()).observe(p, { childList: true, characterData: true, subtree: true });
    setTimeout(fit, 0);
    const sel = box.querySelector('select');
    try { const d = JSON.parse(sessionStorage.getItem('ff-wheel-depth') || 'null'); if (d && d.root === 1 && d.gen >= 3 && d.gen < MAXG) depth = d.gen; } catch (e) {}
    sel.value = String(depth);
    sel.addEventListener('change', () => { depth = Number(sel.value) || 0; save(); redraw(); });
    if (depth) redraw();
    ['click', 'change'].forEach((t) => document.addEventListener(t, (e) => { if (depth && !e.target.closest('.ffs-ctl')) setTimeout(note, 450); }));
  }
  if (document.readyState === 'complete') setTimeout(build, 1300); else window.addEventListener('load', () => setTimeout(build, 1300));
})();
</script>
`;

function put(out, tag, kind, text) {
  const open = `<${kind} id="${tag}">`, start = out.indexOf(open);
  if (start < 0) { const i = out.lastIndexOf('</body>'); return out.slice(0, i) + text + out.slice(i); }
  const end = out.indexOf(`</${kind}>\n`, start) + `</${kind}>\n`.length;
  return out.slice(0, start) + text + out.slice(end);
}
// the card's "Everything that happened in ..." link follows the card when a branch or line change refills it (it only
// followed highlightEra, so a branch change kept the last branch's place, e.g. Claydon under a Minnesota stop)
const HOOK_OLD = "window.highlightEra = function () { const r = orig.apply(this, arguments); sync(); return r; };\n";
const HOOK_NEW = "window.highlightEra = function () { const r = orig.apply(this, arguments); sync(); return r; }; window.ffPlaceLinkSync = sync;   /* map-pass3-14dec */\n";
let src = sm;
if (!src.includes(HOOK_NEW)) { if (src.split(HOOK_OLD).length !== 2) throw new Error('places-links hook not found'); src = src.replace(HOOK_OLD, HOOK_NEW); }
let out = put(src, TAG, 'style', STYLE);
out = put(out, TAG + '-js', 'script', SCRIPT);
if (CHECK) { if (out !== sm) { console.error('storymap.html is out of date: run node tools/map_generations_14dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (out !== sm) fs.writeFileSync(file, out);
console.log(`storymap.html: ${tied} of ${eras.length} stops tied to a generation; depth up to ${Math.max(3, ...Object.values(GEN))}${out === sm ? ' (no change)' : ''}`);
