"""a11y Round 7b, item B4 (Halley's pick A, 3 Dec 2026, about 10:40 pm): small buttons reach the 44 px rule (§4).

- StoryMap: Play, Slow / Medium / Fast, the map key's (i), the map's + and -, and Canvas / Terrain / Satellite are
  44 px tall. The year slider is 44 px to grab, with a 30 px handle on a 10 px track;
  on a phone the slider gets a full-width row of its own under Play and the speeds, on the shared map and each
  branch's map.
- Wheel: the zoom buttons read "Zoom in" and "Zoom out" (words, §23) and are 44 px. The small reset icon under them is
  hidden, because "Reset wheel" beside it does the same job (§23, one control one job); its click handler stays, as
  "Reset wheel" uses it. 210° Fan / 360° Wheel and Reset wheel are 44 px tall. The zoom pair sits above that row.
- Names linked inside running text (the home page's "On this day") are left as they are (Halley, 10:40 pm): links
  inside a sentence are exempt from the size rule.

A block in brand.css (every page and builder template) plus the two words in wheel.html (and its trial copy).
Run from the repo root after tools/a11y_round7.py; safe to run again; every step asserts it found its target.
    python3 -I tools/a11y_tap_targets.py
"""
import os

def load(p): return open(p, encoding='utf-8').read()
def save(p, s): open(p, 'w', encoding='utf-8').write(s)
def swap(s, old, new, label):
    if new in s: print('  already:', label); return s
    n = s.count(old); assert n == 1, f'{label}: target found {n} times'
    print('  done:', label); return s.replace(old, new)

CSS = '''
/* a11y B4 (Halley, 3 Dec 2026): small buttons reach the 44 px rule. StoryMap play bar and map, Wheel zoom and dock. */
.speed-btn { min-height: 44px !important; padding: 0 14px !important; display: inline-flex !important; align-items: center; }
#ov-play, #play-pause-btn { width: 44px !important; height: 44px !important; }
#ov-info { width: 44px !important; height: 44px !important; font-size: 19px !important; }
.basemap-btn { min-height: 44px !important; padding-left: 12px !important; padding-right: 12px !important; }
.leaflet-control-zoom a { display: block !important; width: 44px !important; height: 44px !important; line-height: 44px !important; font-size: 22px !important; text-align: center; }
input[type="range"].time-slider { height: 44px !important; background: linear-gradient(#E2DDD3, #E2DDD3) center / 100% 10px no-repeat !important; }   /* 44 px to grab, 10 px track drawn */
input[type="range"].time-slider::-webkit-slider-thumb { width: 30px !important; height: 30px !important; }
input[type="range"].time-slider::-moz-range-thumb { width: 30px !important; height: 30px !important; }
#zoom-in, #zoom-out { width: auto !important; min-width: 44px; height: 44px !important; padding: 0 12px !important; gap: 6px; font: 600 14px Inter, system-ui, sans-serif !important; }
#zoom-reset { display: none !important; }
:has(> #zoom-in) { bottom: 72px !important; }
#geom-210, #geom-360, #wh-reset { min-height: 44px !important; }
@media (max-width: 640px) {
  :has(> #ov-play), :has(> #play-pause-btn) { flex-wrap: wrap !important; row-gap: 8px; }
  :has(> #ov-play) > div:last-child, :has(> #play-pause-btn) > div.flex-1 { flex: 1 1 100% !important; }
}
'''

p = 'brand.css'; s = load(p); print(p)
if 'a11y B4' in s: print('  already: B4 sizes')
else: save(p, s.rstrip('\n') + '\n' + CSS); print('  done: B4 sizes')

for p in ['wheel.html', 'wheel-trial-order.html']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = load(p); print(p)
    s = swap(s, '<line x1="5" y1="12" x2="19" y2="12"></line></svg>\n          </button>\n          <button id="zoom-out"',
                '<line x1="5" y1="12" x2="19" y2="12"></line></svg><span>Zoom in</span>\n          </button>\n          <button id="zoom-out"',
             'B4 "Zoom in" in words')
    s = swap(s, '<line x1="5" y1="12" x2="19" y2="12"></line></svg>\n          </button>\n          <button id="spin-ccw"',
                '<line x1="5" y1="12" x2="19" y2="12"></line></svg><span>Zoom out</span>\n          </button>\n          <button id="spin-ccw"',
             'B4 "Zoom out" in words')
    save(p, s)
print('B4 done. Check the StoryMap play bar and the Wheel zoom at 393 and 360 px.')
