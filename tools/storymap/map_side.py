"""One StoryMap layout for every archive (Halley, 12 Dec 2026: "maybe moving to the bottom was a bad idea";
"there shouldn't be any design differences between mine, clint's and the mustermann trees").

Computer (1024 px and wider): the map keeps the full height, the play bar sits under the map, and the stop
card (or the place picked under Places) sits in a panel on the right with Previous / Next buttons.
Places: Previous place / Next place, "x of N", Show all on the map, and a list of every place.
Phone and tablet: the map first, then the play bar, then the card or place underneath (page scrolls).

Usage: python3 -I mapside.py storymap.html     (needs the mapfirst, mockb and ph blocks; safe to run twice)
The ph-js data lines (const PH, TOP/PAGE, COL, NAME) are kept; the code around them is replaced.
"""
import re
import sys

PATH = sys.argv[1]
s = open(PATH, encoding='utf-8').read()

PH_CSS = r'''<style id="ph-css">
  /* Places on the map (4 Dec 2026; side panel, list and Previous/Next 12 Dec 2026) */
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
  #ph-panel { padding: 14px 18px 18px; font: 400 15px/1.5 Inter, system-ui, sans-serif; color: #2a1a2c; }
  #ph-panel[hidden] { display: none; }
  #ph-panel .ph-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }
  #ph-panel .ph-label { font: 600 13px Inter, sans-serif; letter-spacing: .06em; text-transform: uppercase; color: #4A524D; }
  #ph-panel .ph-name { margin: 0; font: 700 21px/1.25 'Playfair Display', Georgia, serif; }
  #ph-panel .ph-meta { margin: 2px 0 6px; color: #4A524D; font-size: 15px; }
  #ph-panel p { margin: 0 0 6px; }
  #ph-panel a { color: #2a1a2c; font-weight: 600; text-decoration: underline; text-decoration-color: #B9B1A2; text-underline-offset: .3em; }
  #ph-panel .ph-all { display: inline-block; margin-top: 4px; }
  #ph-panel button { font: 600 15px Inter, sans-serif; color: #2a1a2c; cursor: pointer; }
  #ph-back, #ph-panel .ph-nav button, #ph-panel .ph-zoom { min-height: 44px; padding: 0 14px; border-radius: 10px; border: 1px solid #e4dccf; background: #fff; }
  #ph-panel .ph-nav { display: flex; align-items: center; gap: 8px; margin: 0 0 12px; }
  #ph-panel .ph-nav .ph-pos { flex: 1; text-align: center; font-size: 15px; color: #4A524D; white-space: nowrap; }
  #ph-panel .ph-nav button:disabled { opacity: .4; cursor: default; }
  #ph-panel .ph-listbox { margin-top: 14px; padding-top: 10px; border-top: 1px solid #e4dccf; }
  #ph-panel .ph-listbox summary { min-height: 44px; display: flex; align-items: center; gap: 8px; font: 600 15px Inter, sans-serif; cursor: pointer; }
  #ph-panel .ph-listbox summary .ph-zoom { margin-left: auto; }
  #ph-panel .ph-list { list-style: none; margin: 4px 0 0; padding: 0; }
  #ph-panel .ph-list button { display: flex; align-items: center; gap: 10px; width: 100%; min-height: 44px; padding: 4px 8px; border: 0; border-radius: 8px; background: none; text-align: left; font-weight: 500; }
  #ph-panel .ph-list button:hover { background: #F2EEE6; }
  #ph-panel .ph-list button[aria-current="true"] { background: #EFE9F1; font-weight: 700; }
  #ph-panel .ph-list .ph-sw { flex: none; width: 12px; height: 12px; border-radius: 50%; background: var(--c); }
  #ph-panel .ph-list .ph-n { margin-left: auto; color: #4A524D; font-size: 14px; font-weight: 500; white-space: nowrap; }
  @media (max-width: 700px) { .ph-big { width: 30px; height: 30px; font-size: 12px; } }
  @media (max-width: 1023px) { #ph-panel { padding: 12px 14px 16px; } #ph-panel .ph-name { font-size: 19px; } }
</style>'''

PH_CODE = r'''
  const esc = (t) => String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
  const count = (n, one, many) => n + ' ' + (n === 1 ? one : many);
  const colour = (b) => { try { return BRANCH_META[b].color; } catch (e) {} return COL[b] || '#4a4250'; };
  let layer = null, on = false, btn = null, panel = null, body = null, side = null, stage = null, cur = -1;
  const wide = () => window.matchMedia('(min-width:1024px)').matches;

  function build() {
    const old = document.getElementById('mf-places');
    side = document.getElementById('mf-side'); stage = document.getElementById('map-stage');
    if (!old || !side || typeof map === 'undefined' || typeof L === 'undefined') return setTimeout(build, 100);
    btn = document.createElement('button'); btn.type = 'button'; btn.id = 'mf-places'; btn.className = old.className;
    btn.textContent = 'Places'; btn.setAttribute('aria-pressed', 'false'); old.replaceWith(btn);
    panel = document.createElement('section'); panel.id = 'ph-panel'; panel.hidden = true; panel.setAttribute('aria-label', 'Places');
    panel.innerHTML =
      '<div class="ph-head"><span class="ph-label">Places</span><button type="button" id="ph-back">Back to the story</button></div>' +
      '<div class="ph-nav"><button type="button" class="ph-prev" aria-label="Previous place">‹ Previous</button>' +
      '<span class="ph-pos" aria-live="polite"></span>' +
      '<button type="button" class="ph-next" aria-label="Next place">Next ›</button></div>' +
      '<div class="ph-body"></div>' +
      '<details class="ph-listbox"><summary>All places (' + PH.length + ')</summary>' +
      '<button type="button" class="ph-zoom">Show all on the map</button>' +
      '<ol class="ph-list">' + PH.map((q, j) => '<li><button type="button" data-i="' + j + '"><span class="ph-sw" style="--c:' + colour(q.b) + '"></span>' +
        esc(q.n) + '<span class="ph-n">' + count(q.ev, 'event', 'events') + '</span></button></li>').join('') + '</ol></details>';
    side.appendChild(panel);
    body = panel.querySelector('.ph-body');
    panel.querySelector('#ph-back').addEventListener('click', stop);
    panel.querySelector('.ph-prev').addEventListener('click', () => show(cur - 1));
    panel.querySelector('.ph-next').addEventListener('click', () => show(cur + 1));
    panel.querySelector('.ph-zoom').addEventListener('click', () => map.flyToBounds(L.latLngBounds(PH.map((q) => [q.lat, q.lng])), { padding: [24, 24], duration: 0.8 }));
    panel.querySelectorAll('.ph-list button').forEach((b) => b.addEventListener('click', () => show(+b.dataset.i)));
    map.createPane('phPane'); map.getPane('phPane').style.zIndex = 640;
    layer = L.layerGroup();
    PH.forEach((p, i) => {
      const big = i < TOP, c = colour(p.b);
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
    stage.classList.add('ph-on'); side.classList.add('ph-on'); document.body.classList.add('ph-mode'); panel.hidden = false;
    panel.querySelector('.ph-listbox').open = wide();
    layer.addTo(map);
    setTimeout(() => {
      try { map.invalidateSize(); } catch (e) {}
      // the map opens close on the five busiest places (Halley, 4 Dec 2026); "Show all on the map" zooms out to every one
      map.fitBounds(L.latLngBounds(PH.slice(0, TOP).map((p) => [p.lat, p.lng])), { padding: [34, 34] });
    }, 30);
    show(0, true);
  }

  function stop() {
    on = false; btn.setAttribute('aria-pressed', 'false');
    map.removeLayer(layer);
    stage.classList.remove('ph-on'); side.classList.remove('ph-on'); document.body.classList.remove('ph-mode'); panel.hidden = true;
    setTimeout(() => { try { map.invalidateSize(); } catch (e) {}
      try { highlightEra(state.activeEraIndex); } catch (e) { const r = document.getElementById('reset-overview-btn'); if (r) r.click(); } }, 30);
    btn.focus();
  }

  function show(i, quiet) {
    if (i < 0 || i >= PH.length) return;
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
    body.innerHTML =
      '<h2 class="ph-name">' + esc(p.n) + '</h2>' + (meta ? '<p class="ph-meta">' + esc(meta) + '</p>' : '') +
      (p.t ? '<p>' + esc(p.t) + '</p>' : '') +
      (whoLine ? '<p>' + whoLine + '</p>' : '') +
      (nums ? '<p class="ph-meta">' + esc(nums) + '</p>' : '') +
      (PAGE ? '<a class="ph-all" href="' + PAGE + '?p=' + encodeURIComponent(p.id) + '">Everything that happened in ' + esc(short) + ' ›</a>' : '');
    panel.querySelector('.ph-pos').textContent = (i + 1) + ' of ' + PH.length;
    panel.querySelector('.ph-prev').disabled = i === 0;
    panel.querySelector('.ph-next').disabled = i === PH.length - 1;
    panel.querySelectorAll('.ph-list button').forEach((b) => { if (+b.dataset.i === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    if (!quiet && !wide()) panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  if (document.readyState === 'complete') setTimeout(build, 600); else window.addEventListener('load', () => setTimeout(build, 600));
})();
</script>'''

SIDE_CSS = r'''<style id="mapside-css">
  /* One StoryMap layout (12 Dec 2026). Computer: map full height, play bar under it, details on the right. */
  #mf-row { flex: 1 1 auto; min-height: 0; display: flex; }
  #mf-mapcol { flex: 1 1 auto; min-width: 0; min-height: 0; display: flex; flex-direction: column; }
  #mf-mapcol > #map-stage { flex: 1 1 auto !important; min-height: 0; }
  html body:not(#ff-r4):not(.ff-r4) #mf-mapcol > :is(.mf-play, #ov-controls) { position: static !important; inset: auto !important; margin: 0 !important; border: 0 !important; border-top: 1px solid #e4dccf !important; border-radius: 0 !important; box-shadow: none !important; background: #f8f5ee !important; backdrop-filter: none !important; padding: 6px 16px !important; flex: none; width: auto !important; max-width: none !important; }
  html body:not(#ff-r4):not(.ff-r4) #mf-mapcol > #ov-controls { display: flex !important; flex-wrap: wrap; align-items: center; column-gap: 12px; row-gap: 2px; }
  html body.ph-mode:not(#ff-r4):not(.ff-r4) #mf-mapcol > :is(.mf-play, #ov-controls) { display: none !important; }
  #mf-side { flex: 0 0 380px; min-height: 0; overflow-y: auto; background: #fff; border-left: 1px solid #e4dccf; overscroll-behavior: contain; }
  #mf-side.ph-on > #mf-strip { display: none !important; }
  body.mf-ov #mf-side:not(.ph-on):not(.has-lines):not(.has-ov) { display: none; }
  #mf-side > #ov-panel { overflow: visible !important; flex: none !important; }
  #mf-side.ph-on > #ov-panel { display: none !important; }
  #mf-side-lines { padding: 14px 18px 18px; }
  #mf-side-lines[hidden], #mf-side.ph-on > #mf-side-lines { display: none !important; }
  html body:not(#ff-r4):not(.ff-r4) #mf-side-lines #line-filters.ov-grouped { display: flex !important; flex-direction: column; align-items: stretch; gap: 10px; }
  #mf-below { display: none !important; }
  /* the stop card in the panel: Previous / Next on top, the whole story under them */
  #mf-side #mf-strip { display: grid !important; grid-template-columns: 1fr 1fr; gap: 8px; padding: 14px 18px 18px !important; border: 0 !important; }
  #mf-side #mf-strip .mf-arrow { position: static !important; width: auto !important; height: auto !important; min-height: 44px; margin: 0 !important; padding: 0 12px; border-radius: 10px; box-shadow: none; font: 600 15px Inter, sans-serif; flex: none !important; }
  #mf-side #mf-prev { grid-row: 1; grid-column: 1; justify-self: start; } #mf-side #mf-next { grid-row: 1; grid-column: 2; justify-self: end; }
  #mf-side #mf-card { grid-row: 2; }
  #mf-side #mf-card { grid-column: 1 / -1; padding: 4px 0 0 !important; }
  #mf-side #mf-card .mf-text { -webkit-line-clamp: unset !important; display: block !important; max-height: none !important; overflow: visible !important; font-size: 15px; }
  #mf-side #mf-card .mf-read { display: none !important; }
  #mf-side #mf-card .mf-place { display: block !important; margin: 10px 0 0 !important; }
  @media (max-width: 1023px) {
    #mf-row { flex-direction: column; flex: none; }
    #mf-mapcol { flex: none; }
    #mf-mapcol > #map-stage { flex: none !important; }
    #mf-side { flex: none; overflow: visible; border-left: 0; border-top: 1px solid #e4dccf; }
    #mf-side #mf-strip { padding: 12px 14px 16px !important; }
  }
</style>'''

SIDE_JS = r'''<script id="mapside-js">
(function () {
  const $ = (id) => document.getElementById(id);
  function build() {
    const stage = $('map-stage'), below = $('mf-below'), strip = $('mf-strip');
    const play = $('play-pause-btn') && $('play-pause-btn').closest('.mf-play');
    if (!stage || !below || !strip || !play) return setTimeout(build, 100);
    if ($('mf-row')) return;
    const row = document.createElement('div'); row.id = 'mf-row';
    const col = document.createElement('div'); col.id = 'mf-mapcol';
    const side = document.createElement('aside'); side.id = 'mf-side'; side.setAttribute('aria-label', 'Stop details');
    stage.parentElement.insertBefore(row, stage);
    col.appendChild(stage); col.appendChild(play); row.appendChild(col); row.appendChild(side); side.appendChild(strip);
    const words = () => {
      const w = window.matchMedia('(min-width:1024px)').matches;
      $('mf-prev').textContent = w ? '‹ Previous stop' : '‹';
      $('mf-next').textContent = w ? 'Next stop ›' : '›';
    };
    words(); window.matchMedia('(min-width:1024px)').addEventListener('change', words);
    // the all-branches view brings its own play bar: it goes in the same place as the story's
    const keepBar = () => { const c = $('ov-controls'); if (c && c.parentElement === stage) stage.after(c); };
    new MutationObserver(keepBar).observe(stage, { childList: true }); keepBar();
    // All branches with several picked: Family lines and the counts go in the panel, not over the map
    const lines = $('line-filters'), slot = document.createElement('div'); slot.id = 'mf-side-lines'; slot.hidden = true;
    side.insertBefore(slot, side.firstChild);
    const mark = document.createComment('line-filters'); lines.parentElement.insertBefore(mark, lines);
    const syncLines = () => {
      const want = window.matchMedia('(min-width:1024px)').matches && document.body.classList.contains('mf-ov') && lines.classList.contains('ov-grouped');
      if (want && lines.parentElement !== slot) slot.appendChild(lines);
      else if (!want && lines.parentElement === slot) mark.after(lines);
      slot.hidden = !want; side.classList.toggle('has-lines', want);
      // the all-branches story (Journeys / Everyone, the list of crossings) goes in the panel too, under the lines
      const ov = $('ov-panel'), inOv = document.body.classList.contains('mf-ov');
      if (ov) {
        if (inOv && ov.parentElement !== side) { if (!ovMark.parentNode) ov.parentElement.insertBefore(ovMark, ov); side.appendChild(ov); }
        else if (!inOv && ov.parentElement === side && ovMark.parentNode) ovMark.after(ov);
      }
      side.classList.toggle('has-ov', inOv && !!ov);
    };
    const ovMark = document.createComment('ov-panel');
    new MutationObserver(syncLines).observe(document.body, { attributes: true, attributeFilter: ['class'] });
    new MutationObserver(syncLines).observe(lines, { attributes: true, attributeFilter: ['class'] });
    window.matchMedia('(min-width:1024px)').addEventListener('change', syncLines); syncLines();
    let t = 0;
    new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => { try { map.invalidateSize(); } catch (e) {} }, 60); }).observe(stage);
    setTimeout(() => { try { map.invalidateSize(); } catch (e) {} const rf = $('reset-overview-btn'); if (rf) rf.click(); }, 80);
  }
  if (document.readyState === 'complete') setTimeout(build, 450); else window.addEventListener('load', () => setTimeout(build, 450));
})();
</script>'''

# 1. Places code: keep its data lines, replace the rest
m = re.search(r'<script id="ph-js">\n\(function \(\) \{\n(.*?)\n</script>', s, flags=re.S)
assert m, 'ph-js block not found'
data = [l for l in m.group(1).split('\n') if re.match(r'  const (PH|TOP|COL|NAME) ', l)]
assert len(data) == 4, data
s = s[:m.start()] + '<script id="ph-js">\n(function () {\n' + '\n'.join(data) + PH_CODE + s[m.end():]

# 2. Places styles
s = re.sub(r'<style id="ph-css">.*?</style>', lambda _: PH_CSS, s, count=1, flags=re.S)

# 3. layout block (replace if present)
s = re.sub(r'\n?<style id="mapside-css">.*?</style>', '', s, flags=re.S)
s = re.sub(r'\n?<script id="mapside-js">.*?</script>', '', s, flags=re.S)
s = s.replace('</body>', SIDE_CSS + '\n' + SIDE_JS + '\n</body>', 1)
open(PATH, 'w', encoding='utf-8').write(s)
print('ok', PATH)
