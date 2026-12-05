"""QC N12 phone fallback (Halley's pick A, 4 Dec 2026, 7:09 pm), every Wheel page on every site.
On a phone (up to 640 px) the Wheel's colour key (#wh-lens-row) keeps one sideways row, so the wheel keeps the
screen, and gets a round arrow at each end (44 px) that moves the row along by most of its width. At either end
that arrow fades and does nothing (it stays in place and says "disabled" to screen readers), per the N11 rule.
From 641 px up the key wraps instead (tools/rows_wrap_n12.py) and the arrows don't show.
    python3 -I tools/wheel_key_arrows.py     # from the repo root; safe to run again
"""
import glob
JS = r"""<script id="ff-key-arrows">
/* Wheel colour key on a phone: one row with arrows at both ends that fade at the end (Halley's pick A, 4 Dec 2026;
   tools/wheel_key_arrows.py). From 641 px up the row wraps and the arrows are hidden by brand.css. */
(function () {
  function mk(cls, label, ch) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'ff-key-arr ' + cls;
    b.setAttribute('aria-label', label); b.title = label; b.innerHTML = ch; return b;
  }
  function attach() {
    var row = document.getElementById('wh-lens-row');
    if (!row || row.parentElement.classList.contains('ff-keyrow')) return;
    var wrap = document.createElement('div'); wrap.className = 'ff-keyrow';
    row.parentElement.insertBefore(wrap, row);
    var prev = mk('ff-key-prev', 'Earlier colours in the key', '&lsaquo;'), next = mk('ff-key-next', 'More colours in the key', '&rsaquo;');
    wrap.append(prev, row, next);
    function paint() {
      var atStart = row.scrollLeft < 4, atEnd = row.scrollLeft + row.clientWidth >= row.scrollWidth - 4;
      [[prev, atStart], [next, atEnd]].forEach(function (p) { p[0].setAttribute('aria-disabled', String(p[1])); });
    }
    function go(d) { return function () { if (this.getAttribute('aria-disabled') === 'true') return; row.scrollBy({ left: d * row.clientWidth * 0.8, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }; }
    prev.addEventListener('click', go(-1)); next.addEventListener('click', go(1));
    row.addEventListener('scroll', paint, { passive: true }); window.addEventListener('resize', paint);
    new MutationObserver(function () { setTimeout(paint, 0); }).observe(row, { childList: true });
    paint();
  }
  new MutationObserver(attach).observe(document.documentElement, { childList: true, subtree: true });
  if (document.readyState !== 'loading') attach(); else document.addEventListener('DOMContentLoaded', attach);
})();
</script>
"""
CSS = """
/* N12-ARROWS (Halley's pick A, 4 Dec 2026; tools/wheel_key_arrows.py): on a phone the Wheel's colour key is one row
   with an arrow at each end; an arrow fades at the end and stays in place. Hidden from 641 px up (the row wraps). */
.ff-keyrow { display: flex; align-items: center; gap: 6px; min-width: 0; }
.ff-keyrow > #wh-lens-row { flex: 1 1 auto; min-width: 0; -webkit-mask-image: none !important; mask-image: none !important; }
.ff-key-arr { flex: 0 0 44px; width: 44px; height: 44px; border-radius: 999px; border: 1px solid #DDD6C8; background: #fff;
  color: #1E2421; font: 600 22px/1 Inter, system-ui, sans-serif; display: inline-flex; align-items: center; justify-content: center; touch-action: manipulation; }
.ff-key-arr[aria-disabled="true"] { opacity: .35; cursor: default; }
@media (min-width: 641px) { .ff-key-arr { display: none !important; } }
/* /N12-ARROWS */
"""
for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')):
    try: t = open(f, encoding='utf-8').read()
    except FileNotFoundError: continue
    if 'id="ff-key-arrows"' in t: print(f, 'already'); continue
    i = t.rfind('</body>'); open(f, 'w', encoding='utf-8').write(t[:i] + JS + t[i:]); print(f, 'arrows added')
c = open('brand.css', encoding='utf-8').read()
if 'N12-ARROWS' not in c: open('brand.css', 'a', encoding='utf-8').write(CSS); print('brand.css: arrows block added')
else:
    a = c.index('\n/* N12-ARROWS'); b = c.index('/* /N12-ARROWS */') + len('/* /N12-ARROWS */\n')
    if c[a:b] != CSS: open('brand.css', 'w', encoding='utf-8').write(c[:a] + CSS + c[b:]); print('brand.css: arrows block updated')
