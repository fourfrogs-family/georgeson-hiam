"""Picture viewer: a missed tap near Previous / Next never zooms the picture (owner, 3 Dec 2026, for her dad).
usage: python3 viewer_taps.py storymap.html wheel.html ...   (safe to run twice)
- A tap on the picture within the outer strip on either side (72 px, or a fifth of the picture's width if
  that is more) works as Previous or Next instead of zooming. Zoom in is still the button, or a tap in the middle.
- Previous / Next are at least 48 px round on every viewer (the Wheel's were 36 px).
- The viewer ignores the browser's double-tap page zoom (touch-action: manipulation)."""
import sys, re
CSS = """<style id="viewer-taps-css">
  #photo-lightbox, #lightbox-modal { touch-action: manipulation; }
  #lb-prev, #lb-next { width: 48px !important; height: 48px !important; }
  #lb-prev svg, #lb-next svg { width: 22px; height: 22px; }
</style>"""
JS = """<script id="viewer-taps-js">
/* A tap near the sides of a picture is Previous / Next, never zoom (tools/viewer_taps.py). */
(function () {
  document.addEventListener('click', function (e) {
    var img = e.target && e.target.closest && e.target.closest('img.zoomable');
    if (!img || img.classList.contains('is-zoomed')) return;
    var box = img.closest('#photo-lightbox, #lightbox-modal'); if (!box) return;
    var btns = Array.prototype.slice.call(box.querySelectorAll('button')).filter(function (b) {
      var l = (b.getAttribute('aria-label') || b.getAttribute('title') || '').trim();
      return (l === 'Previous' || l === 'Next') && b.offsetParent !== null && !b.classList.contains('hidden');
    });
    if (btns.length < 2) return;
    var r = img.getBoundingClientRect(), zone = Math.max(72, r.width / 5);
    var x = e.clientX, prev = null, next = null;
    btns.forEach(function (b) { var l = (b.getAttribute('aria-label') || b.getAttribute('title')).trim(); if (l === 'Previous') prev = b; else next = b; });
    var side = x < r.left + zone ? prev : (x > r.right - zone ? next : null);
    if (!side) return;
    e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
    side.click();
  }, true);
})();
</script>"""
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<style id="viewer-taps-css">.*?</style>\n?', '', s, flags=re.S)
    s = re.sub(r'<script id="viewer-taps-js">.*?</script>\n?', '', s, flags=re.S)
    if s.count('</head>') != 1 or s.rfind('</body>') < 0: sys.exit('viewer_taps.py: odd page ' + p)
    s = s.replace('</head>', CSS + '\n</head>', 1)
    i = s.rfind('</body>'); s = s[:i] + JS + '\n' + s[i:]
    open(p, 'w', encoding='utf-8').write(s); print('ok', p)
