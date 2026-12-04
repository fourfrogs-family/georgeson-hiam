#!/usr/bin/env python3
"""Map-first StoryMap (design B, 3 Dec 2026): story column becomes a drawer, one caption card,
Previous/Next stop arrows, controls in a row under the header like the Wheel.
Usage: map_first.py IN.html OUT.html   (run on storymap.html -> storymap-trial-mapfirst.html)"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
assert 'id="mapfirst-css"' not in s, 'already patched'
for need in ['id="view-storymap"', 'id="sidecar-panel"', 'id="line-filters"', 'id="legend-toggle-btn"',
             'id="reset-overview-btn"', 'function highlightEra(', 'function selectEra(', 'function setSidecar(', 'id="map-stage"']:
    assert need in s, 'target not found: ' + need
CSS = r'''<style id="mapfirst-css">
  #mf-bar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:8px 24px;border-bottom:1px solid #E2DDD3;background:#FAF8F4;z-index:25;flex-shrink:0}
  #mf-bar #line-filters{display:flex;flex-wrap:wrap;gap:6px}
  #mf-tools{display:flex;align-items:center;gap:10px;flex:1;min-width:0}
  #mf-tools .mf-space{flex:1}
  #mf-tools > *{flex-shrink:0}
  #mf-bar .mf-btn{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 14px;border-radius:10px;border:1px solid #E2DDD3;background:#fff;font:500 14px Inter,sans-serif;color:#1E2421;text-decoration:none!important}
  #mf-bar .mf-btn[aria-pressed="true"]{background:#1E2421;color:#fff;border-color:#1E2421}
  #mf-bar #legend-toggle-btn,#mf-bar #reset-overview-btn{font-size:14px!important}
  #sidecar-panel{position:absolute!important;z-index:600;top:12px;right:12px;bottom:92px;width:min(420px,calc(100% - 24px))!important;height:auto!important;border:1px solid #E2DDD3!important;border-radius:16px;box-shadow:0 8px 28px rgba(30,36,33,.18);overflow:hidden}
  #sidecar-panel.sidecar-collapsed{display:none!important}
  #sidecar-show-btn{display:none!important}
  #view-storymap{flex-direction:column!important}
  #mf-card{position:absolute;z-index:450;left:80px;bottom:96px;width:min(460px,calc(100% - 160px));background:#fff;border:1px solid #E2DDD3;border-radius:16px;box-shadow:0 6px 24px rgba(30,36,33,.16);padding:16px 18px}
  #mf-card .mf-eyebrow{font:600 12px Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--mf-branch,#3B5B8C)}
  #mf-card .mf-title{margin:6px 0 2px;font:700 21px/1.25 "Playfair Display",Georgia,serif;color:#1E2421}
  #mf-card .mf-text{margin:6px 0 0;font:400 15px/1.55 Inter,sans-serif;color:#1E2421;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
  #mf-card .mf-read{margin-top:12px;min-height:44px;padding:0 16px;border-radius:10px;border:0;background:#1E2421;color:#fff;font:600 14px Inter,sans-serif}
  #mf-bar .mf-maps{display:flex;gap:2px;padding:3px;border:1px solid #E2DDD3;border-radius:10px;background:#F2EEE6}
  #mf-bar .basemap-btn{font-size:14px!important;min-height:36px;padding:0 12px!important;border-radius:8px!important}
  #play-pause-btn{width:48px!important;height:48px!important}
  .mf-arrow{position:absolute;z-index:450;top:42%;width:48px;height:48px;border-radius:50%;border:1px solid #E2DDD3;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.14);font:600 24px/1 Inter,sans-serif;color:#1E2421;touch-action:manipulation}
  .mf-arrow:disabled{opacity:.35}
  #mf-prev{left:16px} #mf-next{right:16px}
  body.mf-drawer #mf-next{right:448px}
  body.mf-ov #mf-card, body.mf-ov .mf-arrow, body.mf-ov #mf-bar #line-filters{display:none!important}
  @media (max-width:1023px){
    #mf-bar{padding:8px 12px;gap:8px;flex-direction:column;align-items:stretch}
    #mf-bar{width:100%;box-sizing:border-box;min-width:0}
    #mf-bar #line-filters,#mf-tools{flex-wrap:nowrap!important;overflow-x:auto;max-width:100%;min-width:0;box-sizing:border-box;scrollbar-width:none;-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent)}
    #mf-bar #line-filters > *{flex-shrink:0}
    #mf-tools .mf-space{display:none}
    #mf-card{padding:12px 14px} #mf-card .mf-title{font-size:18px} #mf-card .mf-text{-webkit-line-clamp:2;font-size:15px}
    #sidecar-panel{top:auto;left:0;right:0;bottom:0;width:100%!important;height:72dvh!important;border-radius:18px 18px 0 0}
    #mf-card{left:12px;right:12px;width:auto;bottom:calc(84px + env(safe-area-inset-bottom))}
    .mf-arrow{top:30%} #mf-prev{left:8px} #mf-next{right:8px} body.mf-drawer #mf-next{right:8px}
  }
</style>
'''
JS = r'''<script id="mapfirst-js">
(function () {
  const $ = (id) => document.getElementById(id);
  function visibleIdx() {
    return [...document.querySelectorAll('#era-cards-list .era-card, .era-card')]
      .filter((c) => !c.classList.contains('hidden') && c.dataset.idx !== undefined)
      .map((c) => parseInt(c.dataset.idx, 10)).filter((n, i, a) => !Number.isNaN(n) && a.indexOf(n) === i);
  }
  function setDrawer(open) {
    setSidecar(open);
    document.body.classList.toggle('mf-drawer', open);
    const b = $('mf-story'); if (b) b.setAttribute('aria-pressed', open ? 'true' : 'false');
    $('mf-card').style.display = open ? 'none' : '';
  }
  function fillCard(idx) {
    const card = $('mf-card'); const c = $('era-card-' + idx);
    if (!c) { card.style.visibility = 'hidden'; return; }
    card.style.visibility = '';
    const spans = c.querySelectorAll('span');
    const years = spans[0] ? spans[0].textContent.trim() : '';
    const line = spans[1] ? spans[1].textContent.trim() : '';
    card.querySelector('.mf-eyebrow').textContent = [years, line].filter(Boolean).join(' · ');
    card.querySelector('.mf-title').textContent = (c.querySelector('h3') || {}).textContent || '';
    card.querySelector('.mf-text').textContent = (c.querySelector('p') || {}).textContent || '';
    try { card.style.setProperty('--mf-branch', BRANCH_META[state.branch].color); } catch (e) {}
    const list = visibleIdx(), pos = list.indexOf(idx);
    $('mf-prev').disabled = pos <= 0; $('mf-next').disabled = pos === -1 || pos >= list.length - 1;
  }
  function step(d) {
    const list = visibleIdx(); if (!list.length) return;
    let pos = list.indexOf(state.activeEraIndex);
    pos = pos === -1 ? 0 : Math.min(list.length - 1, Math.max(0, pos + d));
    selectEra(list[pos], 'mf');
  }
  function build() {
    const view = $('view-storymap');
    const bar = document.createElement('div'); bar.id = 'mf-bar';
    view.parentElement.insertBefore(bar, view);
    bar.appendChild($('line-filters'));
    const tools = document.createElement('div'); tools.id = 'mf-tools'; bar.appendChild(tools);
    // The row belongs to the map: on the Timeline view it hides with the map (site chat, 3 Dec 2026).
    const syncView = () => { bar.style.display = view.classList.contains('hidden') ? 'none' : ''; };
    new MutationObserver(syncView).observe(view, { attributes: true, attributeFilter: ['class'] }); syncView();
    const maps = $('sidecar-show-btn').parentElement, mapRow = maps.parentElement;
    const lbl = [...document.querySelectorAll('#sidecar-panel span')].find((e) => /filter by family line/i.test(e.textContent));
    if (lbl) lbl.style.display = 'none';
    maps.classList.add('mf-maps'); tools.appendChild(maps);
    const sp = document.createElement('span'); sp.className = 'mf-space'; tools.appendChild(sp); mapRow.style.display = 'none';
    const story = document.createElement('button'); story.type = 'button'; story.id = 'mf-story'; story.className = 'mf-btn'; story.textContent = 'Story'; story.setAttribute('aria-pressed', 'false');
    story.addEventListener('click', () => setDrawer(!document.body.classList.contains('mf-drawer')));
    tools.appendChild(story);
    ['legend-toggle-btn', 'reset-overview-btn'].forEach((id) => { const el = $(id); el.classList.add('mf-btn'); tools.appendChild(el); });
    const stage = $('map-stage');
    const card = document.createElement('div'); card.id = 'mf-card';
    card.innerHTML = '<div class="mf-eyebrow"></div><div class="mf-title"></div><p class="mf-text"></p><button type="button" class="mf-read">Read this stop</button>';
    stage.appendChild(card);
    card.querySelector('.mf-read').addEventListener('click', () => { setDrawer(true); highlightEra(state.activeEraIndex, 'center'); });
    [['mf-prev', 'Previous stop', '‹', -1], ['mf-next', 'Next stop', '›', 1]].forEach(([id, label, ch, d]) => {
      const b = document.createElement('button'); b.type = 'button'; b.id = id; b.className = 'mf-arrow'; b.setAttribute('aria-label', label); b.title = label; b.textContent = ch;
      b.addEventListener('click', () => step(d)); stage.appendChild(b);
    });
    const orig = window.highlightEra;
    window.highlightEra = function (idx) { const r = orig.apply(this, arguments); fillCard(idx); return r; };
    setDrawer(false);
    // All branches: the shared map's own story (waves of crossings) lives in the drawer; no stop card yet.
    const ov = $('ov-panel');
    const syncOv = () => document.body.classList.toggle('mf-ov', !ov.classList.contains('hidden'));
    new MutationObserver(syncOv).observe(ov, { attributes: true, attributeFilter: ['class'] }); syncOv();
    const list = visibleIdx(); fillCard(state.activeEraIndex != null && list.includes(state.activeEraIndex) ? state.activeEraIndex : list[0]);
    if (state.activeEraIndex == null && list.length) state.activeEraIndex = list[0];
  }
  if (document.readyState === 'complete') setTimeout(build, 0); else window.addEventListener('load', () => setTimeout(build, 0));
})();
</script>
'''
s = s.replace('</head>', CSS + '</head>', 1)
i = s.rfind('</body>')
s = s[:i] + JS + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
print('wrote', dst)
