"""Home page: the branch pills belong to the header (Halley, 4 Dec 2026, "branch pills sit below the line").

Below 1280 px the home page shows its branch pills on a second row (.fam-phone) under the sticky top bar,
but the bar's bottom line sat between the two rows, so the pills looked loose on the page. Every other
page draws its line under the pills. Now the line sits under the pills row; once the pills have scrolled
away, the sticky bar gets its own line back.

Run from the repo root: python3 -I tools/home/pills_in_bar.py
Safe to run twice (replaces its own block).
"""
import re

BLOCK = '''<style id="pills-in-bar-css">
  /* the header's line goes under the branch pills, as on every other page (Halley, 4 Dec 2026) */
  @media (max-width: 1279px) {
    .sitebar:not(.sb-line) { border-bottom-color: transparent !important; }
    .fam.fam-phone { padding-bottom: 10px !important; border-bottom: 1px solid rgb(229, 223, 211); }
  }
</style>
<script id="pills-in-bar-js">
(function () {
  const bar = document.querySelector('.sitebar'), row = document.querySelector('.fam.fam-phone');
  if (!bar || !row || !window.IntersectionObserver) return;
  // the sticky bar draws its own line again once the pills row has scrolled up behind it
  new IntersectionObserver((es) => { es.forEach((e) => bar.classList.toggle('sb-line', !e.isIntersecting)); },
    { rootMargin: '-' + (bar.offsetHeight + 1) + 'px 0px 0px 0px' }).observe(row);
})();
</script>
'''

p = 'index.html'
s = open(p, encoding='utf-8').read()
s = re.sub(r'<style id="pills-in-bar-css">.*?</script>\n', '', s, flags=re.S)
assert 'fam-phone' in s and s.count('</body>') == 1
s = s.replace('</body>', BLOCK + '</body>')
open(p, 'w', encoding='utf-8').write(s)
print(p, 'pills row inside the header line')
