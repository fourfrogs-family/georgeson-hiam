"""Picture viewer, Round 2 of the page QC fixes (3 Dec 2026), for any family site's Wheel and StoryMap.
H10.1: on a phone the viewer's top is three steady rows (Back and the count; the type · year · place line; the heading,
up to two lines). H10.3: no "Open original image". H10.7: the People button shows its word ("People 3").
    python3 -I tools/viewer_round2.py wheel.html storymap.html   (safe to run again; asserts its targets)
"""
import sys
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
# ---- Round 2 changes ----
W_CSS = '''<style id="viewer-round2-css">
  /* Page QC 3 Dec 2026 (H10.3): no "Open original image": it opened or downloaded the bare file and stranded the
     visitor; Zoom in shows the full scan. The link stays in the page for the code, hidden. */
  #lb-open-raw { display: none !important; }
  /* H10.1: on a phone the top is three rows: Back and the count; the type · year · place line; the heading
     (two lines, longer scrolls). Nothing runs under the count. */
  @media (max-width: 640px) {
    #lightbox-modal > div > div:first-child { flex-wrap: wrap !important; row-gap: 6px; align-items: center !important; }
    #lightbox-modal > div > div:first-child > div:first-child { display: contents; }
    #lb-close { order: 1 !important; margin-right: 0 !important; }
    #lb-counter { order: 2 !important; margin-left: auto !important; }
    #lb-type { order: 3; flex: 0 0 100%; max-width: 100%; white-space: normal; border: 0 !important; background: none !important; padding: 0 !important; line-height: 1.5; min-height: 3em; }   /* room for two lines, so the heading never moves */
    #lb-title { order: 4; flex: 0 0 100%; white-space: normal !important; text-overflow: clip !important; overflow-y: auto !important; height: 2.6em; line-height: 1.3; font-size: 15px !important; }
  }
</style>
'''
S_CSS = '''<style id="viewer-round2-css">
  /* Page QC 3 Dec 2026 (H10.1): on a phone the viewer's top is three rows: Back and the count; the type · year ·
     place line; the heading (two lines, longer scrolls). Nothing runs under the count. */
  @media (max-width: 640px) {
    #photo-lightbox > div > div:first-child { flex-wrap: wrap !important; row-gap: 6px; }
    #photo-lightbox > div > div:first-child > div:first-child { order: 3; flex: 0 0 100% !important; }
    #lightbox-close-btn { order: 1 !important; margin-right: 0 !important; }
    #lightbox-nav { order: 2 !important; margin-left: auto !important; }
    #lightbox-meta { min-height: 3em; line-height: 1.5; margin-bottom: 2px !important; }   /* room for two lines, so the heading never moves */
    #lightbox-title { -webkit-line-clamp: unset !important; display: block !important; overflow-y: auto !important; }
  }
</style>
'''
for p in sys.argv[1:]:
    t0 = rd(p); css = W_CSS if 'const ANCESTORS = ' in t0 else S_CSS
    t = rd(p)
    if 'id="viewer-round2-css"' not in t:
        assert t.count('</head>') == 1; t = t.replace('</head>', css + '</head>')
    # H10.7: the People button shows its word
    n = t.count("ppl: ' ' + ppl.length")
    assert n == 1 or "ppl: ' People ' + ppl.length" in t, f'{p}: People label target found {n} times'
    t = t.replace("ppl: ' ' + ppl.length", "ppl: ' People ' + ppl.length")
    wr(p, t); print('round 2 changes:', p)
print('done')
