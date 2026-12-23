#!/usr/bin/env python3
"""VIEWER-STABLE-23DEC (Founder QC 23 Dec item 17, FQC-050): in the picture viewer, Next, Previous, Close,
the counter and the buttons keep the same place and size from one item to the next.

The box has one height, the title keeps room for two lines, the caption keeps one height and scrolls,
Source, People and Zoom sit at the end of the row in fixed slots (kept, invisible, when an item
has none), so buttons that only some items have come and go on the left without moving them. A click on the
picture just after Next or Previous is not taken as a zoom. Newspaper mode (.np) already holds still
and is left alone. Same file in all three archives. Idempotent; --check exits 1 if it would change.
Usage: python3 tools/viewer_stable_23dec.py [--check] [discoveries.html]"""
import sys, re

CSS = """<style id="viewer-stable-23dec">/* VIEWER-STABLE-23DEC (Founder QC item 17): recurring controls keep one place while items change */
#viewer:not(.np) .vbox { height: min(100%, 860px); max-height: none; }
#viewer:not(.np) .viewer-frame { flex: 1 1 0; height: auto; max-height: none; min-height: 120px; }
#viewer:not(.np) .viewer-frame .zoom-box { position: absolute; inset: 0; height: auto; min-height: 0; }
#viewer:not(.np) .vbox > .zoom-box { flex: 1 1 0; height: auto; min-height: 120px; }   /* 06 F-fq-a: a viewer without the frame wrapper */
#viewer:not(.np) #v-img:not(.is-zoomed) { max-height: 100%; }
@media (min-width: 641px) { #viewer:not(.np) .varrow { top: min(50%, var(--v-arrow-y, 50%)); } }
#viewer:not(.np) .vhead { min-width: 0; }
#viewer:not(.np) #v-meta { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#viewer:not(.np) #v-title { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; min-height: 2.6em; }
#viewer:not(.np) #v-caption, #viewer:not(.np) #v-caption.pc { height: 4.65em; max-height: none; overflow: auto; overscroll-behavior: contain; }
#viewer:not(.np) #v-caption { order: -3; }
#viewer:not(.np) #pt-with { order: -2; display: block !important; height: 1.5em; margin: 0; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
#viewer:not(.np) #pt-with[hidden] { visibility: hidden; }
#viewer:not(.np) #v-src-btn { order: 5; } #viewer:not(.np) #v-ppl-btn { order: 6; } #viewer:not(.np) #v-zoom-btn { order: 7; }
#viewer:not(.np) #v-src-btn[hidden], #viewer:not(.np) #v-ppl-btn[hidden] { display: inline-flex !important; visibility: hidden; }
#viewer:not(.np) #v-ppl-btn { min-width: 9em; justify-content: center; }
#viewer:not(.np) #v-zoom-btn { min-width: 9.6em; justify-content: center; }
#viewer:not(.np) #v-count { min-width: 5.6em; text-align: right; }
@media (max-width: 640px) {
  #viewer:not(.np) .vbox { height: 100%; }
  #viewer:not(.np) #v-title { min-height: 2.6em; }
  #viewer:not(.np) #v-count { min-width: 4.8em; }
  #viewer:not(.np) #v-ppl-btn, #viewer:not(.np) #v-zoom-btn { min-width: 0; }
  /* phones: two fixed rows of buttons; Source, People and Zoom always on the second row in the same three slots */
  #viewer:not(.np) .vbtns { display: grid; width: 100%; grid-template-columns: repeat(6, minmax(0, 1fr)); grid-template-rows: 38px 38px; gap: 6px; }
  #viewer:not(.np) .vbtns > .zoom-btn { grid-column: span 2; justify-content: center; min-width: 0; padding-left: 6px; padding-right: 6px; overflow: hidden; text-overflow: ellipsis; }
  #viewer:not(.np) .vbtns > .zoom-btn:not(#v-src-btn):not(#v-ppl-btn):not(#v-zoom-btn) { grid-row: 1; }
  #viewer:not(.np) #v-src-btn { grid-area: 2 / 1 / 3 / 3; } #viewer:not(.np) #v-ppl-btn { grid-area: 2 / 3 / 3 / 5; } #viewer:not(.np) #v-zoom-btn { grid-area: 2 / 5 / 3 / 7; }
}
@media (max-height: 520px) { #viewer:not(.np) #v-caption, #viewer:not(.np) #v-caption.pc { height: 3.1em; } #viewer:not(.np) #v-title { -webkit-line-clamp: 1; min-height: 1.3em; } }
</style>"""

JS = """<script id="viewer-stable-23dec-js">/* VIEWER-STABLE-23DEC: a click that lands on the picture just after Next or Previous is not a zoom;
   the arrows are pinned to the middle of the picture area as it is with no panel open */
(function () {
  var V = document.getElementById('viewer'); if (!V) return;
  var box = V.querySelector('.zoom-box'), frame = V.querySelector('.viewer-frame') || box, last = 0;
  ['v-prev', 'v-next'].forEach(function (id) { var b = document.getElementById(id); if (b) b.addEventListener('click', function () { last = Date.now(); }); });
  document.addEventListener('keydown', function (e) { if (!V.hidden && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) last = Date.now(); }, true);
  if (box) box.addEventListener('click', function (e) { if (Date.now() - last < 700 && e.target && e.target.id === 'v-img') { e.stopImmediatePropagation(); e.preventDefault(); } }, true);
  function pin() {
    if (V.hidden || V.classList.contains('np') || !frame) return;
    var tx = document.getElementById('v-tx'); if (tx && !tx.hidden) return;
    V.style.setProperty('--v-arrow-y', Math.round(frame.clientHeight / 2) + 'px');
  }
  new MutationObserver(function () { if (!V.hidden) requestAnimationFrame(pin); }).observe(V, { attributes: true, attributeFilter: ['hidden'] });
  window.addEventListener('resize', function () { V.style.removeProperty('--v-arrow-y'); requestAnimationFrame(pin); });
})();
</script>"""

def apply(s):
    s = re.sub(r'<style id="viewer-stable-23dec">.*?</style>', lambda m: CSS, s, flags=re.S) if 'id="viewer-stable-23dec"' in s else s.replace('</head>', CSS + '\n</head>', 1)
    s = re.sub(r'<script id="viewer-stable-23dec-js">.*?</script>', lambda m: JS, s, flags=re.S) if 'id="viewer-stable-23dec-js"' in s else s.replace('</body>', JS + '\n</body>', 1)
    return s

def main():
    args = [a for a in sys.argv[1:] if a != '--check']; check = '--check' in sys.argv
    f = args[0] if args else 'discoveries.html'
    s = open(f, encoding='utf-8').read(); t = apply(s)
    if check: sys.exit(1 if t != s else 0)
    if t != s: open(f, 'w', encoding='utf-8').write(t); print('updated', f)
    else: print('unchanged', f)

if __name__ == '__main__': main()
