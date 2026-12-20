#!/usr/bin/env node
/* Map key shows the colours of the lines on the map (Halley, 16 Dec 2026: "the key should still have the colors of the
   branch/line that are showing"). Same file in all three archives; safe to rerun.

     node tools/map_key_colours_16dec.js           # apply
     node tools/map_key_colours_16dec.js --check   # exit 1 if storymap.html is out of date

   The page's own paintLegendLines() only knew one branch's family lines. On the all-branches map (the first view) it
   listed the first branch's lines, or a single swatch in that branch's colour, while the map drew every branch.
   Now the key is filled from what the map actually draws:
     - several branches: one swatch per branch (or per picked family line), in the colour of its line on the map
     - one branch: the family lines it draws, in their tints; a line whose moves are all drawn by another line (or that
       has none) is left out (06 I-mk-a, 16 Dec); moves shared by several lines are drawn in the branch colour
     - the "Paler line" swatch is made of the same colours, faded, instead of one branch's colour
   With several colours the named swatches stand alone; the old "Their journeys, one colour per family line:" lead-in
   is dropped so the strip stays short. It is repainted whenever the map redraws its lines (ovDraw) and whenever the branch or line changes. */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const TAG = 'map-key-colours-16dec';

const SCRIPT = `<script id="${TAG}-js">
/* Map key colours (tools/map_key_colours_16dec.js): the key's swatches are the colours of the lines on the map */
(function () {
  if (typeof paintLegendLines !== 'function' || typeof BRANCH_META === 'undefined') return;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  // what the map is drawing now: [{ col, label }], in the order drawn, one per colour
  function shown() {
    const out = [], seen = {};
    const add = (col, label) => { const k = col + '|' + label; if (col && !seen[k]) { seen[k] = 1; out.push({ col, label }); } };
    if (state.overview && typeof OV !== 'undefined') {
      if (OV.mode === 'everyone') ovList().forEach((b) => add(BRANCH_META[b].color, ovName(b)));
      else ovSelChains().forEach((c) => add(c.col || BRANCH_META[c.b].color, c.label || ovName(c.b)));
      return { items: out, what: ovLineKeys().length ? 'line' : 'branch' };
    }
    const meta = BRANCH_META[state.branch], tints = lineTintsFor(state.branch);
    const real = meta.lineFilters.map((f) => f.key).filter((k) => k !== 'ALL');
    const keys = state.activeLine === 'MULTI' ? state.multiLines : (state.activeLine === 'ALL' ? real : [state.activeLine]);
    keys.forEach((k) => { const f = meta.lineFilters.find((x) => x.key === k); add(tints[k] || meta.color, f ? f.label : k); });
    // only the colours the map actually draws: a line whose moves are all drawn by another line (or that has none) is left out
    let drawn = null;
    try { drawn = new Set([].concat.apply([], arcPolylines.map((q) => [(q._data || {}).color].concat((q._data || {}).sharedCols || []))).map((c) => String(c || '').toLowerCase()).filter(Boolean)); } catch (e) {}
    if (drawn && drawn.size) {
      const kept = out.filter((i) => drawn.has(i.col.toLowerCase()));
      const have = new Set(kept.map((i) => i.col.toLowerCase()));
      if (drawn.has(String(meta.color).toLowerCase()) && !have.has(String(meta.color).toLowerCase())) kept.unshift({ col: meta.color, label: ovName(state.branch) });
      if (kept.length) return { items: kept, what: 'line' };
    }
    return { items: out, what: 'line' };
  }
  function paint() {
    const box = document.getElementById('legend-line-keys'), main = document.getElementById('legend-journey-row');
    if (!box || !main) return;
    let s; try { s = shown(); } catch (e) { return; }
    const items = s.items, one = items.length < 2, sw = main.querySelector('.lgd-sw'), tx = main.querySelector('.lgd-tx');
    const fallback = (BRANCH_META[state.branch] || {}).color;
    const cols = items.length ? items.map((i) => i.col) : [fallback];
    sw.style.display = one ? '' : 'none';
    sw.style.background = cols[0];
    tx.textContent = 'Their journey';
    main.style.display = one ? '' : 'none';   // several: the named swatches say it, so the key stays short (visitor-text rule)
    box.classList.toggle('hidden', one);
    box.innerHTML = one ? '' : items.map((i) => '<div class="flex items-center gap-2 pl-1"><span class="w-5 inline-block rounded" style="height:3px;background:' + esc(i.col) + '"></span><span>' + esc(i.label) + '</span></div>').join('');
    // the faded swatch is made of the same colours as the lines it describes
    const pale = [].find.call(document.querySelectorAll('#map-legend span'), (el) => el.nextElementSibling && /^Paler line/.test(el.nextElementSibling.textContent || ''));
    if (pale) {
      const n = cols.length, stops = cols.map((c, k) => c + ' ' + Math.round(k / n * 100) + '% ' + Math.round((k + 1) / n * 100) + '%').join(', ');
      pale.style.setProperty('background', n === 1 ? cols[0] : 'linear-gradient(90deg, ' + stops + ')', 'important');
    }
  }
  window.paintLegendLines = paint;
  if (typeof buildArcsFrom === 'function') { const ba = window.buildArcsFrom; window.buildArcsFrom = function () { const r = ba.apply(this, arguments); setTimeout(paint, 0); return r; }; }
  if (typeof ovDraw === 'function') { const od = window.ovDraw; window.ovDraw = function () { const r = od.apply(this, arguments); paint(); return r; }; }
  ['ovShow', 'ovOpenBranch', 'ovEnter', 'ovExit'].forEach((n) => { if (typeof window[n] === 'function') { const f = window[n]; window[n] = function () { const r = f.apply(this, arguments); setTimeout(paint, 0); return r; }; } });
  const go = () => setTimeout(paint, 0);
  if (document.readyState === 'complete') go(); else window.addEventListener('load', go);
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
const out = put(sm, TAG + '-js', 'script', SCRIPT);
if (CHECK) { if (out !== sm) { console.error('storymap.html is out of date: run node tools/map_key_colours_16dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (out !== sm) fs.writeFileSync(file, out);
console.log('storymap.html: map key colours ' + (out === sm ? '(no change)' : 'written'));
