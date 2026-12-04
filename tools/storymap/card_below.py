"""Option B mock: the stop card sits BELOW the map, never over it. Applied on top of map_first's output (local only)."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
CSS = r'''<style id="mockb-css">
  /* map on top, card strip under it */
  #map-stage{flex:1 1 auto!important;min-height:0}
  #mf-strip{position:relative;flex:0 0 auto;display:flex;align-items:stretch;gap:0;background:#fff;border-top:1px solid #E2DDD3;z-index:30}
  #mf-strip #mf-card{position:static!important;left:auto;bottom:auto;width:auto!important;flex:1 1 auto;min-width:0;border:0;border-radius:0;box-shadow:none;padding:14px 8px 16px}
  #mf-strip .mf-arrow{position:static!important;flex:0 0 56px;align-self:center;margin:0 6px;top:auto}
  #mf-card .mf-read{background:#fff;color:#1E2421;border:1px solid #DDD6C8}
  #mf-card.open .mf-text{-webkit-line-clamp:unset;display:block;max-height:34dvh;overflow:auto}
  #mf-card .mf-back{display:none}
  @media (max-width:1023px){ #map-stage{flex:0 0 46dvh!important} #mf-below{flex:1 1 auto;overflow:auto} #mf-card .mf-text{-webkit-line-clamp:3} }
  /* the play bar lives in the block under the map, not on the map (Halley, 4 Dec 12:44 am) */
  #mf-below{flex:0 0 auto;display:flex;flex-direction:column;background:#fff;border-top:1px solid #E2DDD3;z-index:30;min-height:0}
  #mf-below > .mf-play{position:static!important;inset:auto!important;margin:0!important;border:0!important;border-bottom:1px solid #E2DDD3!important;border-radius:0!important;box-shadow:none!important;background:#FAF8F4!important;backdrop-filter:none!important;padding:6px 16px!important}
  #mf-strip{border-top:0!important}
  #mf-card .mf-read{background:none;border:0;padding:0;min-height:44px;margin:0;font:600 15px Inter,sans-serif;color:#1E2421;text-decoration:underline;text-underline-offset:3px}
  @media (min-width:1024px){
    #mf-strip{padding:0 8%} #mf-card{padding:10px 8px 10px!important}
    #mf-card .mf-eyebrow{font-size:13px} #mf-card .mf-title{font-size:19px;margin:2px 0 0} #mf-card .mf-text{-webkit-line-clamp:2;font-size:15px;line-height:1.45;margin-top:4px}
    #mf-card .mf-place{display:inline-block!important;margin:4px 18px 0 0!important}
    #mf-strip .mf-arrow{flex-basis:48px;width:48px;height:48px}
  }
  @media (max-width:1023px){ #mf-bar #mf-tools{flex-wrap:wrap!important;overflow:visible!important;-webkit-mask-image:none!important;row-gap:8px} }   /* the row wraps instead of running off the edge */
  #sidecar-panel{display:none!important}  /* the story drawer is replaced by the card opening in place */
  #mf-story{display:none!important}
</style>
'''
JS = r'''<script id="mockb-js">
window.addEventListener('load', () => setTimeout(() => {
  const card = document.getElementById('mf-card'), stage = document.getElementById('map-stage');
  if (!card) return;
  const strip = document.createElement('div'); strip.id = 'mf-strip';
  stage.parentElement.insertBefore(strip, stage.nextSibling);
  strip.appendChild(document.getElementById('mf-prev')); strip.appendChild(card); strip.appendChild(document.getElementById('mf-next'));
  const below = document.createElement('div'); below.id = 'mf-below'; stage.parentElement.insertBefore(below, strip);
  const play = document.getElementById('play-pause-btn'); const bar = play && play.closest('.absolute');
  if (bar) { bar.classList.add('mf-play'); below.appendChild(bar); }
  below.appendChild(strip);
  card.style.display = '';
  const rb = card.querySelector('.mf-read'); rb.textContent = 'Read more';
  rb.replaceWith(rb.cloneNode(true)); const r2 = card.querySelector('.mf-read'); const pl = card.querySelector('.mf-place'); if (pl) card.insertBefore(r2, pl.nextSibling);
  r2.addEventListener('click', () => { const o = card.classList.toggle('open'); r2.textContent = o ? 'Show less' : 'Read more'; });
  setTimeout(() => { try { map.invalidateSize(); } catch (e) {} const rf = document.getElementById('reset-overview-btn'); if (rf) rf.click(); }, 80);   // re-frame the map in its new, shorter box
}, 400));
</script>
'''
s = s.replace('</head>', CSS + '</head>', 1)
i = s.rfind('</body>'); s = s[:i] + JS + s[i:]
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('ok')
