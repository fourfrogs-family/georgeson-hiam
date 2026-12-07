"""Places on the map (Halley's idea, 4 Dec 2026, trial on the option B StoryMap page).

Tapping "Places" no longer leaves the map. The map frames the five busiest places; "All places" zooms out to
every place, and tapping a place flies in close to it. The five
busiest places (most people plus events) get a big dot with their number of events that pulses a few
times; every other place gets a small still dot. Tapping a dot shows that place below the map: name,
years, family, the place's story line, who was there, counts, and "Everything that happened in X ›" to
the Places page. "Back to the story" (or "Places" again) returns to the story pins.

Data comes from the Places trial page (places-trial.html), which is already built without living people.
Run from the repo root, after tools/storymap/card_below.py:
    python3 -I tools/storymap/places_hotspots.py storymap-trial-cardbelow.html
Live (founder, 6 Dec 2026, 4:22 pm: option B goes live): pass the live Places page as the second argument:
    python3 -I tools/storymap/places_hotspots.py storymap.html places.html
Safe to run twice (it replaces its own block).
"""
import json
import re
import sys

PAGE = sys.argv[1]
PLACES_PAGE = sys.argv[2] if len(sys.argv) > 2 else 'places-trial.html'
src = open(PLACES_PAGE, encoding='utf-8').read()
P = json.loads(re.search(r'const PLACES = (\{.*?\});\n', src).group(1))

rows = []
for pid, v in P.items():
    try:
        lat, lng = float(v['lat']), float(v['lng'])
    except (TypeError, ValueError, KeyError):
        continue
    ppl, seen = [], set()
    for e in v.get('ev', []):
        for name, wid in e.get('p', []):
            k = wid or name
            if k in seen:
                continue
            seen.add(k); ppl.append([name, wid])
    ev = len(v.get('ev', []))
    if not ev and not v.get('eras') and not v.get('docs'):
        continue
    ph = sum(1 for d in v.get('docs', []) if d.get('k') == 'photo')
    era = (v.get('eras') or [{}])[0]
    rows.append({'id': pid, 'n': v['n'], 'lat': lat, 'lng': lng, 'b': (v.get('br') or [''])[0], 'br': v.get('br') or [],
                 'yr': v.get('yr') or [], 't': era.get('t', ''), 'ev': ev, 'np': len(ppl), 'ph': ph, 'dc': len(v.get('docs', [])) - ph,
                 'ppl': ppl[:3], 's': ev + len(ppl)})
rows.sort(key=lambda r: (-r['s'], r['n']))
print(PAGE, '-', len(rows), 'places; busiest:', ', '.join(r['n'] for r in rows[:5]))

CSS = r'''<style id="ph-css">
  /* Places on the map (trial, 4 Dec 2026) */
  #map-stage.ph-on .leaflet-marker-pane, #map-stage.ph-on .leaflet-overlay-pane, #map-stage.ph-on .leaflet-tooltip-pane, #map-stage.ph-on .leaflet-popup-pane { display: none; }
  .ph-icon { background: none; border: 0; }
  .ph-dot { position: absolute; inset: 0; margin: auto; display: flex; align-items: center; justify-content: center; border-radius: 50%; background: var(--c); border: 2px solid #fff; box-shadow: 0 1px 3px rgba(0,0,0,.35); color: #fff; font: 700 14px/1 Inter, system-ui, sans-serif; cursor: pointer; }
  .ph-small { width: 13px; height: 13px; }
  .ph-big { width: 36px; height: 36px; border-width: 3px; }
  .ph-big::after { content: ""; position: absolute; inset: -3px; border-radius: 50%; border: 3px solid var(--c); animation: ph-pulse 1.6s ease-out 4; opacity: 0; }
  @keyframes ph-pulse { 0% { transform: scale(1); opacity: .8; } 100% { transform: scale(2.1); opacity: 0; } }
  @media (prefers-reduced-motion: reduce) { .ph-big::after { animation: none; } }
  .ph-sel { outline: 3px solid #351f38; outline-offset: 2px; }
  .ph-small.ph-sel { width: 17px; height: 17px; }
  .leaflet-marker-icon.ph-icon:focus-visible { outline: none; }
  .leaflet-marker-icon.ph-icon:focus-visible .ph-dot { outline: 3px solid #351f38; outline-offset: 3px; }
  #mf-below.ph-on > .mf-play, #mf-below.ph-on > #mf-strip { display: none !important; }
  #ph-panel { max-width: 860px; margin: 0 auto; padding: 14px 18px 18px; font: 400 15px/1.5 Inter, system-ui, sans-serif; color: #1E2421; }
  #ph-panel[hidden] { display: none; }
  #ph-panel .ph-row { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
  #ph-panel .ph-name { margin: 0; font: 700 21px/1.25 'Playfair Display', Georgia, serif; }
  #ph-panel .ph-meta { margin: 2px 0 6px; color: #4A524D; font-size: 14px; }
  #ph-panel p { margin: 0 0 6px; }
  #ph-panel a { color: #1E2421; font-weight: 600; text-decoration: underline; text-decoration-color: #B9B1A2; text-underline-offset: 3px; }
  #ph-panel .ph-all { display: inline-block; margin-top: 4px; }
  #ph-back { flex: none; min-height: 40px; padding: 0 14px; border-radius: 10px; border: 1px solid #E2DDD3; background: #fff; font: 500 14px Inter, sans-serif; color: #1E2421; cursor: pointer; }
  #ph-panel .ph-top { margin-top: 12px; padding-top: 10px; border-top: 1px solid #E2DDD3; font-size: 14px; color: #4A524D; }
  #ph-panel .ph-top button { min-height: 32px; padding: 0 2px; margin: 0 2px; border: 0; background: none; font: 600 14px Inter, sans-serif; color: #1E2421; text-decoration: underline; text-decoration-color: #B9B1A2; text-underline-offset: 3px; cursor: pointer; }
  #ph-panel .ph-top button[aria-current="true"] { text-decoration-color: #351f38; text-decoration-thickness: 2px; }
  @media (max-width: 700px) { .ph-big { width: 30px; height: 30px; font-size: 12px; } }
  @media (max-width: 1023px) { #ph-panel { padding: 12px 14px 16px; } #ph-panel .ph-name { font-size: 19px; } }
</style>
'''

JS = r'''<script id="ph-js">
(function () {
  const PH = __DATA__;
  const TOP = 5, PAGE = '__PLACES_PAGE__';
  const COL = { georgeson: '#3B5B8C', rosenow: '#7A3E5C', hiam: '#2E5E4E', berg: '#8C5A2B' };
  const NAME = { georgeson: 'Georgeson', rosenow: 'Rosenow', hiam: 'Hiam', berg: 'Berg' };
  const esc = (t) => String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
  const count = (n, one, many) => n + ' ' + (n === 1 ? one : many);
  let layer = null, on = false, btn = null, panel = null, below = null, stage = null, cur = -1;

  function build() {
    const old = document.getElementById('mf-places');
    below = document.getElementById('mf-below'); stage = document.getElementById('map-stage');
    if (!old || !below || typeof map === 'undefined' || typeof L === 'undefined') return setTimeout(build, 100);
    btn = document.createElement('button'); btn.type = 'button'; btn.id = 'mf-places'; btn.className = old.className;
    btn.textContent = 'Places'; btn.setAttribute('aria-pressed', 'false'); old.replaceWith(btn);
    panel = document.createElement('div'); panel.id = 'ph-panel'; panel.hidden = true; panel.setAttribute('aria-live', 'polite');
    below.appendChild(panel);
    map.createPane('phPane'); map.getPane('phPane').style.zIndex = 640;
    layer = L.layerGroup();
    PH.forEach((p, i) => {
      const big = i < TOP, c = COL[p.b] || '#545E58';
      const icon = L.divIcon({ className: 'ph-icon', iconSize: big ? [44, 44] : [28, 28],
        html: '<span class="ph-dot ' + (big ? 'ph-big' : 'ph-small') + '" style="--c:' + c + '">' + (big ? p.ev : '') + '</span>' });
      p.m = L.marker([p.lat, p.lng], { icon, pane: 'phPane', keyboard: true, title: p.n + (big ? ', ' + count(p.ev, 'event', 'events') : ''), alt: p.n, zIndexOffset: big ? 1000 - i : 0, riseOnHover: true })
        .on('click', () => show(i));
      layer.addLayer(p.m);
    });
    btn.addEventListener('click', () => (on ? stop() : start()));
  }

  function start() {
    on = true; btn.setAttribute('aria-pressed', 'true');
    try { if (state.isPlaying) stopTimeline(); } catch (e) {}
    map.closePopup();
    stage.classList.add('ph-on'); below.classList.add('ph-on'); panel.hidden = false;
    layer.addTo(map);
    // the map opens close on the five busiest places (Halley, 4 Dec 2026); "All places" zooms out to every one
    map.fitBounds(L.latLngBounds(PH.slice(0, TOP).map((p) => [p.lat, p.lng])), { padding: [34, 34] });
    show(0, true);
  }

  function stop() {
    on = false; btn.setAttribute('aria-pressed', 'false');
    map.removeLayer(layer);
    stage.classList.remove('ph-on'); below.classList.remove('ph-on'); panel.hidden = true;
    try { highlightEra(state.activeEraIndex); } catch (e) { const r = document.getElementById('reset-overview-btn'); if (r) r.click(); }
    btn.focus();
  }

  function show(i, quiet) {
    cur = i; const p = PH[i];
    if (!quiet) map.flyTo([p.lat, p.lng], Math.max(map.getZoom(), 6), { duration: 0.8 });   // close enough that neighbouring dots come apart
    PH.forEach((q, j) => { const el = q.m.getElement(); if (el) el.querySelector('.ph-dot').classList.toggle('ph-sel', j === i); });
    const yrs = p.yr.length ? (p.yr[0] === p.yr[1] ? p.yr[0] : p.yr[0] + '–' + p.yr[1]) : '';
    const fam = p.br.map((b) => NAME[b]).filter(Boolean).join(' and ');
    const meta = [yrs, fam ? fam + ' family' : ''].filter(Boolean).join(' · ');
    const who = p.ppl.map((x) => x[1] ? '<a href="wheel.html?person=' + esc(x[1]) + '">' + esc(x[0]) + '</a>' : esc(x[0]));
    const more = p.np - p.ppl.length;
    const whoLine = who.length ? who.join(', ') + (more > 0 ? ' and ' + count(more, 'other', 'others') : '') : '';
    const pics = [p.ph ? count(p.ph, 'photo', 'photos') : '', p.dc ? count(p.dc, 'document', 'documents') : ''].filter(Boolean).join(' and ');
    const nums = [p.ev ? count(p.ev, 'event', 'events') : '', pics].filter(Boolean).join(' · ');
    const short = p.n.split(',')[0];
    panel.innerHTML =
      '<div class="ph-row"><div><p class="ph-name">' + esc(p.n) + '</p>' + (meta ? '<p class="ph-meta">' + esc(meta) + '</p>' : '') + '</div>' +
      '<button type="button" id="ph-back">Back to the story</button></div>' +
      (p.t ? '<p>' + esc(p.t) + '</p>' : '') +
      (whoLine ? '<p>' + whoLine + '</p>' : '') +
      (nums ? '<p class="ph-meta">' + esc(nums) + '</p>' : '') +
      '<a class="ph-all" href="' + PAGE + '?p=' + encodeURIComponent(p.id) + '">Everything that happened in ' + esc(short) + ' ›</a>' +
      '<p class="ph-top">Busiest places: ' + PH.slice(0, TOP).map((q, j) => '<button type="button" data-i="' + j + '"' + (j === i ? ' aria-current="true"' : '') + '>' + esc(q.n.split(',')[0]) + '</button>').join(' · ') + ' · <button type="button" class="ph-allbtn">All places</button></p>';
    panel.querySelector('#ph-back').addEventListener('click', stop);
    panel.querySelectorAll('.ph-top button[data-i]').forEach((b) => b.addEventListener('click', () => show(+b.dataset.i)));
    panel.querySelector('.ph-allbtn').addEventListener('click', () => map.flyToBounds(L.latLngBounds(PH.map((q) => [q.lat, q.lng])), { padding: [24, 24], duration: 0.8 }));
    if (!quiet && window.matchMedia('(max-width:1023px)').matches) panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  if (document.readyState === 'complete') setTimeout(build, 600); else window.addEventListener('load', () => setTimeout(build, 600));
})();
</script>
'''

s = open(PAGE, encoding='utf-8').read()
s = re.sub(r'<style id="ph-css">.*?</style>\n', '', s, flags=re.S)
s = re.sub(r'<script id="ph-js">.*?</script>\n', '', s, flags=re.S)
block = CSS + JS.replace('__PLACES_PAGE__', PLACES_PAGE).replace('__DATA__', json.dumps(rows, ensure_ascii=False, separators=(',', ':')))
assert s.count('</body>') == 1
s = s.replace('</body>', block + '</body>')
open(PAGE, 'w', encoding='utf-8').write(s)
print('done')
