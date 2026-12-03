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
</span></div>'''
s = s[:a] + new + s[b:]
css = '''<style id="disc-sub-css">
.dseg { display:inline-flex; padding:3px; border:1px solid var(--hair); border-radius:999px; background:var(--parch2); }
.dseg .site-tab { display:inline-flex; align-items:center; padding:7px 14px; border-radius:999px; font:600 12px Inter,sans-serif; color:var(--muted); text-decoration:none; white-space:nowrap; }
.dseg .site-tab:hover { color:var(--ink); }
.dseg .site-tab.is-current { background:var(--ink); color:#fff; }
</style>
'''
i = s.index('<style id="site-home-css">')
s = s[:i] + css + s[i:]
open(p, 'w', encoding='utf-8').write(s)
print('Discoveries header updated.')
