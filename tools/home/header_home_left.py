"""Header, owner's decision late on 2 Dec 2026 (replaces "one round button at the far right"):
Home is a word at the top left of every page, and Discoveries is a fifth tab in the section switch.
Run from the repo root: python3 -I tools/home/header_home_left.py   (safe to run again)."""
import re, sys
CSS = """<style id="site-home-left-css">
/* Home sits at the top left, as a word, on every page; Discoveries is a tab in the switch. (Owner's decision, 2 Dec 2026, late.) */
.site-home { width:auto !important; padding:0 14px 0 11px; gap:7px; font:600 13px/1 Inter,system-ui,sans-serif; }
.site-home::after { content:'Home'; }
.site-home.is-here { background:#1E2421; border-color:#1E2421; color:#fff; cursor:default; }
@media (min-width: 900px) {
  nav.site-nav { right:24px !important; }
  .site-home { position:absolute !important; top:9px; left:24px; right:auto !important; margin-left:0 !important; z-index:45; }
  body > header, .sitebar { padding-left:128px !important; }
  body > header:has(> .site-nav-spacer) { padding-right:494px !important; }
  header > div:has(> #branch-pills) { padding-right:470px !important; }
}
@media (max-width: 899px) {
  /* On a phone Home comes first on every page, with the switch after it, so neither moves from page to page. */
  .site-home { order:-3 !important; margin-left:0 !important; }
  nav.site-nav { order:-2 !important; margin-left:0 !important; }
  :is(header, header div, .sitebar):has(> .site-home) { column-gap:8px !important; }
  nav.site-nav > .site-tab { font-size:11.5px !important; letter-spacing:-.01em; }
}
@media (max-width: 520px) { .site-home { padding:0 !important; width:38px !important; } .site-home::after { content:none; } }
/* The Wheel's and the StoryMap's headers are the same height, so everything under them (the search box) starts at the same spot. */
@media (min-width: 1200px) { body > header.shrink-0 { min-height:58px; } }
@media (max-width: 1199px) { body > header.shrink-0 { min-height:98px; } }
/* Narrow computer windows (900 to 1199 px): on the Calendar and Discoveries the switch keeps the top row, at the same spot as on
   the Wheel and StoryMap, and the branch pills take the row under it, instead of the switch dropping to a second row. */
@media (min-width: 900px) and (max-width: 1199px) { header.top > .lead { order:3; flex:0 0 100%; } header.top > nav.site-nav { order:2; margin-left:auto; } }
/* The home page's bar is one row: there, at the same widths, the pills move to the row under the bar and the switch sits at the right. */
@media (min-width: 900px) and (max-width: 1199px) { .sitebar > .fam { display:none !important; } .sitebar > nav.site-nav { margin-left:auto; flex:none; } .fam-phone { display:flex !important; justify-content:flex-start; flex-wrap:wrap; gap:6px; padding:10px 24px 0 128px; } }
</style>
"""
FILES = ['index.html', 'wheel.html', 'storymap.html', 'calendar.html', 'share.html', 'add-date.html', 'discoveries.html', 'tools/build_calendar.py']
for f in FILES:
    s = open(f, encoding='utf-8').read(); notes = []
    old = re.search(r'<style id="site-home-left-css">.*?</style>\n?', s, flags=re.S)
    if old and old.group(0) != CSS:
        s = s[:old.start()] + CSS + s[old.end():]; notes.append('home-left styles refreshed')
    if 'id="site-home-left-css"' not in s:
        m = re.search(r'<style id="site-home-css">.*?</style>\n?', s, flags=re.S)
        if not m:
            print(f, ': no home button here, left alone'); continue
        s = s[:m.end()] + CSS + s[m.end():]; notes.append('home left')
    # a Discoveries tab after Calendar (not on the Discoveries page, whose own switch is different)
    if f != 'discoveries.html' and 'class="site-tab">Discoveries<' not in s:
        s, n = re.subn(r'(\n[ \t]*)(<(a|span)\b[^>\n]*class="site-tab[^"]*"[^>\n]*>Calendar</\3>)', r'\1\2\1<a href="discoveries.html" class="site-tab">Discoveries</a>', s)
        notes.append('tab x%d' % n)
    # the home page's button used to lead to Discoveries; it now says Home and marks where you are
    if f == 'index.html':
        s, n = re.subn(r'<a class="site-home" href="discoveries.html" title="Discoveries" aria-label="Discoveries">(.*?)</a>', r'<span class="site-home is-here" aria-current="page" title="You are on the home page">\1</span>', s, flags=re.S)
        if n: notes.append('home is here')
    open(f, 'w', encoding='utf-8').write(s)
    print(f, ':', ', '.join(notes) or 'already done')
