"""Discoveries gets the same header as every other page: the five-tab section switch, with Discoveries marked.
Its own three pages (Crossings, Bookshelf, Numbers) move to a row under the header, like the Calendar's
"Day by day | Year by year". Run from the repo root; safe to run again.
python3 -I tools/home/discoveries_header.py"""
import re, sys
p = 'discoveries.html'
s = open(p, encoding='utf-8').read()
if 'id="disc-sub"' in s:
    sys.exit('Already done.')
a = s.index('<!-- The same header as every other page')
b = s.index('</header>', a) + len('</header>')
old = s[a:b]
home = re.search(r'<a class="site-home".*?</a>', old, re.S).group(0)
new = '''<!-- The same header as every other page: branch pills, the five-tab section switch, Home at the top left.
     The three Discoveries pages sit in the row under it (owner's decision, 3 Dec 2026). -->
<header class="top">
  <div class="lead"><span id="pills" role="group" aria-label="Branches"></span></div>
  <nav class="site-nav" aria-label="Sections">
    <a href="wheel.html" class="site-tab">Wheel</a>
    <a href="storymap.html" class="site-tab">StoryMap</a>
    <a href="storymap.html?view=timeline" class="site-tab">Timeline</a>
    <a href="calendar.html" class="site-tab">Calendar</a>
    <a href="discoveries.html" class="site-tab is-current" aria-current="page">Discoveries</a>
  </nav>
  ''' + home + '''
</header>
<div class="bar" id="disc-sub"><span class="dseg" id="switch" role="group" aria-label="Discoveries pages">
  <a href="discoveries.html?view=crossings" data-view="crossings" class="site-tab">Crossings</a>
  <a href="discoveries.html?view=stories" data-view="stories" class="site-tab">Bookshelf</a>
  <a href="discoveries.html?view=numbers" data-view="numbers" class="site-tab">Numbers</a>
  <a href="discoveries.html?view=subway" data-view="subway" class="site-tab">Subway map</a>
</span></div>
<script>
/* On a phone Discoveries' own pages come straight after the five tabs, before the branch pills (owner, 3 Dec 2026, C4):
   the row moves into the header there, and back under it on a computer. */
(function () {
  var sub = document.getElementById('disc-sub'), head = document.querySelector('header.top'), lead = head && head.querySelector('.lead');
  if (!sub || !head || !lead) return;
  function place() { if (window.innerWidth < 900) { if (sub.parentNode !== head) head.insertBefore(sub, lead); } else if (sub.parentNode === head) head.insertAdjacentElement('afterend', sub); }
  place(); window.addEventListener('resize', place);
})();
</script>'''
s = s[:a] + new + s[b:]
css = '''<style id="disc-sub-css">
.dseg { display:inline-flex; padding:3px; border:1px solid var(--hair); border-radius:999px; background:var(--parch2); }
.dseg .site-tab { display:inline-flex; align-items:center; padding:7px 14px; border-radius:999px; font:600 12px Inter,sans-serif; color:var(--muted); text-decoration:none; white-space:nowrap; }
.dseg .site-tab:hover { color:var(--ink); }
.dseg .site-tab.is-current { background:var(--ink); color:#fff; }
@media (max-width: 899px) { header.top > #disc-sub { order:-1; flex:0 0 100%; padding:0; border:0; justify-content:flex-start; background:none; }
  header.top > #disc-sub .dseg { width:100%; } header.top > #disc-sub .dseg .site-tab { flex:1 1 0; justify-content:center; padding:7px 6px; }
  header.top > #disc-sub ~ .lead { flex:0 0 100%; } }
</style>
'''
i = s.index('<style id="site-home-css">')
s = s[:i] + css + s[i:]
open(p, 'w', encoding='utf-8').write(s)
print('Discoveries header updated.')
