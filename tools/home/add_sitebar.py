"""Home page: add the Wheel / StoryMap / Timeline / Calendar switch as a bar that stays at the top,
and take out the three big buttons it replaces. python3 -I tools/home/add_sitebar.py index.html OUT.html [--trial]"""
import sys, re
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
if 'class="sitebar"' in s:
    sys.exit('Already has the bar.')
CSS = """
  /* The section switch, in the same top-right spot as on every other page, and it stays put while the page scrolls. */
  .sitebar { position: sticky; top: 0; z-index: 40; height: 56px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 0 24px; background: rgba(249,247,242,.95); -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px); border-bottom: 1px solid var(--hair); }
  .sitebar .brand { font: 600 15px/1 'Playfair Display', Georgia, serif; color: var(--ink); text-decoration: none; white-space: nowrap; }
  nav.site-nav { display: inline-flex; align-items: center; gap: 4px; padding: 4px; height: 38px; box-sizing: border-box;
    border-radius: 999px; border: 1px solid #DDD6C8; background: #F3EFE6; font: 500 12px/1 Inter, system-ui, -apple-system, "Segoe UI", sans-serif; }
  nav.site-nav > .site-tab { box-sizing: border-box; width: 86px; height: 28px; display: inline-flex; align-items: center; justify-content: center;
    border-radius: 999px; text-decoration: none; white-space: nowrap; color: #57605B; }
  nav.site-nav > .site-tab:hover { color: #1E2421; background: #fff; }
  @media (max-width: 640px) {
    .sitebar { justify-content: center; padding: 0 8px; height: 52px; }
    .sitebar .brand { display: none; }
    nav.site-nav > .site-tab { width: auto; padding: 0 13px; font-size: 13px; }
  }
  header.top { padding-top: 40px !important; }
  /* Family pills in the bar, between the name and the section switch, as in the header of the other pages. */
  .sitebar { justify-content: flex-start; gap: 18px; }
  .sitebar nav.site-nav { margin-left: auto; }
  .fam { display: flex; align-items: center; gap: 6px; }
  .fam a { display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 999px; border: 1px solid #E2DDD3; background: #fff;
    font: 600 12px/16px Inter, system-ui, sans-serif; color: var(--ink); text-decoration: none; white-space: nowrap; }
  .fam a i { width: 8px; height: 8px; border-radius: 999px; background: var(--c); }
  .fam a:hover, .fam a:focus-visible { border-color: var(--c, var(--ink)); box-shadow: inset 0 0 0 1px var(--c, var(--ink)); outline: none; }
  .fam a.all { background: var(--ink); border-color: var(--ink); color: #fff; }
  .fam-phone { display: none; }
  @media (max-width: 1080px) { .sitebar .brand { display: none; } }
  @media (max-width: 860px) {
    .sitebar .fam { display: none; }
    .sitebar { justify-content: center; }
    .sitebar nav.site-nav { margin-left: 0; }
    .fam-phone { display: flex; justify-content: center; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; padding: 10px 8px 0; }
    .fam-phone a { padding: 5px 9px; font-size: 11.5px; gap: 5px; }
    .fam-phone .pl-long { display: none; }
  }
  .quick { justify-content: center; }
"""
BAR = """<div class="sitebar">
  <a class="brand" href="index.html">Family Ancestry Archive</a>
  <div class="fam" aria-label="Go to one side of the family">__FAM__</div>
  <nav class="site-nav" aria-label="Sections">
    <a href="wheel.html" class="site-tab">Wheel</a>
    <a href="storymap.html" class="site-tab">StoryMap</a>
    <a href="storymap.html?view=timeline" class="site-tab">Timeline</a>
    <a href="calendar.html" class="site-tab">Calendar</a>
  </nav>
</div>
<div class="fam fam-phone" aria-label="Go to one side of the family">__FAM__</div>
"""
if s.count('</style>') < 1 or s.count('<body>\n<div class="wrap">') != 1:
    sys.exit('Home page has changed; not edited.')
i = s.index('</style>')
s = s[:i] + CSS + s[i:]
s = s.replace('<body>\n<div class="wrap">', '<body>\n' + BAR + '<div class="wrap">', 1)
trio = re.search(r'\n\s*<nav class="trio".*?</nav>', s, flags=re.S)
if not trio:
    sys.exit('Could not find the three big buttons.')
s = s[:trio.start()] + s[trio.end():]
# Calendar is in the bar now, so its pill in the shortcut row goes (and the four family pills fit on one line again).
cal = re.search(r'\n\s*<a class="qp cal" href="calendar.html".*?</a>', s, flags=re.S)
if cal:
    s = s[:cal.start()] + s[cal.end():]
# The four family pills move from the shortcut row into the bar, with an All pill in front as on the other pages.
fam = re.findall(r'<a class="qp" style="(--c:var\(--\w+\))" href="([^"]+)" title="([^"]*)"><i></i>([^<]+)</a>', s)
if len(fam) != 4:
    sys.exit('Could not find the four family pills.')
pills = '<a class="all" href="storymap.html?branch=all" title="All four branches on one map">All<span class="pl-long">&nbsp;branches</span></a>' + ''.join(
    '<a style="%s" href="%s" title="%s"><i></i>%s</a>' % f for f in fam)
s = s.replace('__FAM__', pills)
s = re.sub(r'\n\s*<a class="qp" style="--c:var\(--\w+\)"[^\n]*</a>', '', s)
s = re.sub(r'\n\s*<span class="quick-gap"[^\n]*</span>', '', s)
s = re.sub(r'\n\s*<span class="quick-lab">[^\n]*</span>', '', s)
# The shortcut row is empty now (What's new dropped at the owner's request; the section is still further down the page).
s, n = re.subn(r'\n\s*<nav class="quick".*?</nav>', '', s, count=1, flags=re.S)
if n != 1:
    sys.exit('Could not find the shortcut row.')
if '--trial' in sys.argv:
    s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex">\n<!-- TRIAL COPY of index.html. Not linked from the site. Delete once the change is live. -->', 1)
open(dst, 'w', encoding='utf-8').write(s)
print('Wrote ' + dst)
