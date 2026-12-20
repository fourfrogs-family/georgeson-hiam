#!/usr/bin/env node
/* Line colours that are easy to tell apart, and a Map key that never cuts a name in half
   (Halley 19 Dec 2026: "the greens are too similar when looking at the map").
   Before: each family's lines were tints of the family colour (Hiam, Lee, Moldrem, Wunder were four greens).
   Now: the first line keeps the family colour; every other line takes, one by one, the colour from Paul Tol's
   colour-blind-safe "muted" set that is farthest from the colours already taken and from the map backgrounds, judged
   in OKLab for normal, red-blind, green-blind and blue-blind vision. The names stay beside every colour (Map key, cards),
   so colour is never the only cue.
   What it writes (idempotent; --check fails if anything would change):
   - storymap.html: lineTintsFor() (Map of moves lines, Map key, line chips) uses ffLinePalette();
     <style id="line-colours-19dec"> + <script id="line-colours-19dec-js">: the Map key strip snaps to whole items and
     fades the edge that has more, so a name is never sliced with no sign that the key scrolls.
   - family-lines-data.js: the same colours (and chip text colour) for every line, so the family picker matches the map.
   Run version_tags.py afterwards. Usage: node tools/line_colours_19dec.js [--check] */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check');
let bad = 0;
const PALETTE = `function ffLinePalette(base, n) {   // tools/line_colours_19dec.js: the family colour, then the most distinct colour-blind-safe colours
      const TOL = ['#44AA99', '#117733', '#999933', '#D06A7A', '#AA4499', '#6699CC', '#DDAA33'], BG = ['#688243', '#351f38', '#e0e0e0', '#1a1a1a'];
      const rgb = (h) => [0, 2, 4].map((i) => parseInt(String(h).replace('#', '').slice(i, i + 2), 16) / 255);
      const lin = (v) => (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)), gam = (v) => (v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055);
      const SIM = [null, [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.01182, 0.04294, 0.968881]], [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]], [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.3039]]];
      const lab = (c, M) => { let L = c.map(lin); if (M) L = M.map((r) => lin(gam(Math.min(1, Math.max(0, r[0] * L[0] + r[1] * L[1] + r[2] * L[2])))));
        const l = Math.cbrt(0.4122214708 * L[0] + 0.5363325363 * L[1] + 0.0514459929 * L[2]), m = Math.cbrt(0.2119034982 * L[0] + 0.6806995451 * L[1] + 0.1073969566 * L[2]), s = Math.cbrt(0.0883024619 * L[0] + 0.2817188376 * L[1] + 0.6299787005 * L[2]);
        return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s]; };
      const dist = (a, b) => Math.min.apply(null, SIM.map((M, i) => { const A = lab(rgb(a), M), B = lab(rgb(b), M); return Math.hypot(A[0] - B[0], A[1] - B[1], A[2] - B[2]) * (i === 3 ? 1.3 : 1); }));
      const out = [base];
      while (out.length < n) {
        let best = null, score = -1;
        TOL.forEach((c) => { if (out.indexOf(c) >= 0) return; let m = 9; out.forEach((o) => { m = Math.min(m, dist(c, o)); }); BG.forEach((g) => { m = Math.min(m, dist(c, g) * 1.5); }); if (m > score) { score = m; best = c; } });
        if (!best) best = out[out.length % Math.max(1, out.length)]; out.push(best);
      }
      return out.slice(0, n);
    }`;
const TINTS = `function lineTintsFor(branchKey) {   // tools/line_colours_19dec.js (Halley 19 Dec 2026: "the greens are too similar")
      if (LINE_TINTS_CACHE[branchKey]) return LINE_TINTS_CACHE[branchKey];
      const keys = BRANCH_META[branchKey].lineFilters.filter((f) => f.key !== 'ALL'), cols = ffLinePalette(BRANCH_META[branchKey].color, keys.length), map = {};
      keys.forEach((f, i) => { map[f.key] = cols[i]; });
      LINE_TINTS_CACHE[branchKey] = map;
      return map;
    }
    ${PALETTE}

`;
const STRIP = `<style id="line-colours-19dec">
  /* the Map key strip lands on whole items and fades the edge that has more (tools/line_colours_19dec.js) */
  html body #mf-tools #map-legend { scroll-padding-inline: 14px; }
  html body #mf-tools #map-legend.lc-snap { scroll-snap-type: x mandatory; }   /* only when every item fits in the strip: an item wider than the strip scrolls freely, so none of it is out of reach */
  html body #mf-tools #map-legend > *, html body #mf-tools #map-legend #legend-line-keys > * { scroll-snap-align: start; }
  /* a note longer than the strip (\"Paler line: …\", \"Tap any place …\" at 320 + Bigger text) wraps onto at most two lines (never taller than the strip), and the last item snaps to the end, so nothing is out of reach and the last item can be reached (C7, 19 Dec) */
  html body #mf-tools #map-legend > div:not(#legend-line-keys):not(:first-child) { white-space: normal !important; max-width: max(calc(100% - 8px), 13em); line-height: 1.25; }
  html body #mf-tools #map-legend > div:not(#legend-line-keys):not(:first-child) > span:not(:last-child) { flex: none; }
  html body #mf-tools #map-legend > :last-child { scroll-snap-align: end; }
  html body #mf-tools #map-legend.lc-more-r { -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 56px), transparent calc(100% - 4px)); mask-image: linear-gradient(to right, #000 calc(100% - 56px), transparent calc(100% - 4px)); }
  html body #mf-tools #map-legend.lc-more-l { -webkit-mask-image: linear-gradient(to left, #000 calc(100% - 56px), transparent calc(100% - 4px)); mask-image: linear-gradient(to left, #000 calc(100% - 56px), transparent calc(100% - 4px)); }
  html body #mf-tools #map-legend.lc-more-l.lc-more-r { -webkit-mask-image: linear-gradient(to right, transparent 4px, #000 56px, #000 calc(100% - 56px), transparent calc(100% - 4px)); mask-image: linear-gradient(to right, transparent 4px, #000 56px, #000 calc(100% - 56px), transparent calc(100% - 4px)); }
</style>
<script id="line-colours-19dec-js">
/* tools/line_colours_19dec.js: mark which edges of the Map key strip have more to scroll to */
(function () {
  function hook() {
    const k = document.getElementById('map-legend'); if (!k) return setTimeout(hook, 300);
    if (k.dataset.lc) return; k.dataset.lc = '1';
    const sync = () => { const over = k.scrollWidth > k.clientWidth + 2;
      const fit = [].every.call(k.querySelectorAll(':scope > div:not(:first-child):not(#legend-line-keys), #legend-line-keys > *'), (x) => !x.offsetParent || x.offsetWidth <= k.clientWidth - 28);
      k.classList.toggle('lc-snap', fit);
      k.classList.toggle('lc-more-l', over && k.scrollLeft > 2); k.classList.toggle('lc-more-r', over && k.scrollLeft + k.clientWidth < k.scrollWidth - 2); };
    k.addEventListener('scroll', sync, { passive: true }); window.addEventListener('resize', sync);
    new MutationObserver(() => setTimeout(sync, 0)).observe(k, { attributes: true, childList: true, subtree: true, attributeFilter: ['class', 'style'] });
    if (window.ResizeObserver) new ResizeObserver(sync).observe(k);
    sync();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', hook); else hook();
})();
</script>
`;
function write(f, s, o) { if (o === s) return; if (CHECK) { console.error(f + ': would change'); bad++; } else fs.writeFileSync(path.join(ROOT, f), o); }

// 1. storymap.html
{
  const f = 'storymap.html', s = fs.readFileSync(path.join(ROOT, f), 'utf8');
  const a = s.indexOf('    function lineTintsFor(branchKey) {'), b = s.indexOf('    function lineColorFor(', a);
  if (a < 0 || b < 0) { console.error(f + ': lineTintsFor/lineColorFor not found'); process.exit(1); }
  let o = s.slice(0, a) + '    ' + TINTS + s.slice(b);
  // rewritten where it stands (other tools keep their own block last before </body>); a new one goes before </body>
  const old = /<style id="line-colours-19dec">[\s\S]*?<\/style>\n<script id="line-colours-19dec-js">[\s\S]*?<\/script>\n/;
  if (old.test(o)) o = o.replace(old, () => STRIP);
  else { const at = o.lastIndexOf('</body>'); if (at < 0) { console.error(f + ': no </body>'); process.exit(1); } o = o.slice(0, at) + STRIP + o.slice(at); }
  write(f, s, o);
}
// 2. family-lines-data.js
const ffLinePalette = eval('(' + PALETTE + ')');
{
  const f = 'family-lines-data.js', s = fs.readFileSync(path.join(ROOT, f), 'utf8');
  const m = s.match(/window\.FF_LINES_DATA = (\{[\s\S]*?\});\s*$/m); if (!m) { console.error(f + ': FF_LINES_DATA not found'); process.exit(1); }
  const D = JSON.parse(m[1]);
  const lum = (h) => { const x = h.replace('#', ''); const l = (i) => { const v = parseInt(x.slice(i, i + 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * l(0) + 0.7152 * l(2) + 0.0722 * l(4); };
  D.branches.forEach((br) => { const cols = ffLinePalette(br.color, (br.lines || []).length);
    (br.lines || []).forEach((l, i) => { l.color = cols[i].toLowerCase(); l.text = 1.05 / (lum(l.color) + 0.05) >= 4.5 ? '#FFFFFF' : '#2a1a2c'; }); });
  const o = s.replace(m[1], JSON.stringify(D));
  write(f, s, o);
  console.log((CHECK ? 'checked ' : 'line colours: ') + D.branches.map((b) => b.key + ' ' + b.lines.map((l) => l.label + ' ' + l.color).join(', ')).join(' | '));
}
process.exit(bad ? 1 : 0);
