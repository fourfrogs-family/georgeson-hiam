#!/usr/bin/env node
/* Map key opens beside its button, never over the map (Halley, 14 Dec 2026: "map key should open elsewhere (to the right of
   map key??) so it doesn't cover the map"). Same file in all three archives; safe to rerun.

     node tools/map_key_strip_14dec.js           # apply
     node tools/map_key_strip_14dec.js --check   # exit 1 if storymap.html is out of date

   The page's own #map-legend (and its toggle, its rows and the code that fills them) is moved into the toolbar row
   right after the Map key button and shown there as one compact strip: the same items, side by side. When the row is
   too narrow it scrolls sideways inside its own box, with the same ‹ › arrows as the Wheel's colour key (Halley's card,
   13 Dec), so the row never grows and the map never moves or is covered ("fixed" rule). On a narrow screen, where the toolbar already wraps, the strip takes its own line above the
   map. Nothing else changes: the button still opens and closes it, aria-expanded still follows. */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const TAG = 'map-key-strip-14dec';

const STYLE = `<style id="${TAG}">
  /* the Map key is a strip in the toolbar row, beside its button, not a box over the map (tools/map_key_strip_14dec.js) */
  html body #mf-tools:has(#map-legend:not(.hidden)) { min-width: 0 !important; flex: 1 1 auto; }
  html body #mf-tools > .mk-wrap { display: flex; align-items: center; gap: 4px; flex: 1 1 0; min-width: 0; }
  html body #mf-tools > .mk-wrap:has(> #map-legend.hidden) { display: none; }
  html body #mf-tools > .mk-wrap > .mk-arrow { flex: none; width: 44px; height: 44px; border: 1px solid #e4dccf; border-radius: 10px; background: #fff; color: #2a1a2c; font: 600 20px/1 Inter, system-ui, sans-serif; cursor: pointer; }
  html body #mf-tools > .mk-wrap > .mk-arrow[hidden] { display: none; }
  html body #mf-tools > .mk-wrap > .mk-arrow:disabled { opacity: .35; cursor: default; }
  html body #mf-tools > .mk-wrap > .mk-arrow:focus-visible { outline: 3px solid #b79fba; outline-offset: 2px; }
  html body #mf-tools #map-legend { scroll-behavior: smooth; position: static !important; inset: auto !important; z-index: auto !important; transform: none !important;
    display: flex; flex-wrap: nowrap; align-items: center; gap: 0 18px; flex: 1 1 0; min-width: 0; max-width: 100%; min-height: 44px; box-sizing: border-box;
    margin: 0 !important; padding: 0 14px !important; height: 44px; overflow-x: auto; overflow-y: hidden; scrollbar-width: none;   /* its arrows scroll it; a scrollbar made the strip taller and moved the whole row 3 px (06 F-ma-a) */
    background: #fff !important; border: 1px solid #e4dccf !important; border-radius: 10px !important; box-shadow: none !important; backdrop-filter: none !important;
    font: 400 15px/1.3 Inter, system-ui, sans-serif !important; color: #2a1a2c; }
  html body #mf-tools #map-legend.hidden { display: none !important; }
  html body #mf-tools #map-legend > * { margin: 0 !important; flex: none; white-space: nowrap; }
  html body #mf-tools #map-legend > .hidden, html body #mf-tools #map-legend .hidden { display: none !important; }
  html body #mf-tools #map-legend > div:first-child { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }   /* "Map key" title: the button beside it already says so */
  html body #mf-tools #map-legend #legend-line-keys:not(.hidden) { display: flex !important; gap: 0 14px; align-items: center; }
  html body #mf-tools #map-legend #legend-line-keys > * { margin: 0 !important; white-space: nowrap; }
  html body #mf-tools #map-legend > div:last-child { padding: 0 0 0 14px !important; border: 0 !important; border-left: 1px solid #e4dccf !important; color: #5b5160; }
  @media (max-width: 600px) { html body #mf-tools > .mk-wrap { flex: 1 0 100%; order: 99; } }   /* a phone has no room beside the button: the strip takes its own line */
</style>
`;
const SCRIPT = `<script id="${TAG}-js">
/* Map key strip (tools/map_key_strip_14dec.js): move the page's own key into the toolbar row, right after its button */
(function () {
  function place() {
    const btn = document.getElementById('legend-toggle-btn'), key = document.getElementById('map-legend');
    if (!btn || !key || !btn.parentElement || btn.parentElement.id !== 'mf-tools') return setTimeout(place, 150);
    if (key.parentElement && key.parentElement.classList.contains('mk-wrap')) return;
    const wrap = document.createElement('div'); wrap.className = 'mk-wrap';
    const arrow = (cls, label, ch, d) => { const a = document.createElement('button'); a.type = 'button'; a.className = 'mk-arrow ' + cls; a.setAttribute('aria-label', label); a.textContent = ch;
      a.addEventListener('click', () => key.scrollBy({ left: d * Math.max(120, key.clientWidth * 0.7), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })); return a; };
    const prev = arrow('mk-prev', 'Earlier items in the map key', '\u2039', -1), next = arrow('mk-next', 'More of the map key', '\u203a', 1);
    btn.insertAdjacentElement('afterend', wrap); wrap.append(prev, key, next);
    key.setAttribute('role', 'group'); key.setAttribute('aria-label', 'Map key');
    btn.setAttribute('aria-controls', 'map-legend');
    const sync = () => { const over = key.scrollWidth > key.clientWidth + 2; prev.hidden = next.hidden = !over;
      prev.disabled = key.scrollLeft <= 2; next.disabled = key.scrollLeft + key.clientWidth >= key.scrollWidth - 2; };
    key.addEventListener('scroll', sync, { passive: true }); window.addEventListener('resize', sync);
    new MutationObserver(() => setTimeout(sync, 0)).observe(key, { attributes: true, childList: true, subtree: true, attributeFilter: ['class', 'style'] });
    new MutationObserver(() => setTimeout(sync, 60)).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    sync();
  }
  if (document.readyState === 'complete') setTimeout(place, 700); else window.addEventListener('load', () => setTimeout(place, 700));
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
if (CHECK) { if (out !== sm) { console.error('storymap.html is out of date: run node tools/map_key_strip_14dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (out !== sm) fs.writeFileSync(file, out);
console.log('storymap.html: map key strip ' + (out === sm ? '(no change)' : 'written'));
