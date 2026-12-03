"""The search box sits in the same place on the Wheel and the Timeline (owner, 3 Dec 2026): at the right end of the
first row of controls on a computer, and first, full width, on a phone. Moves the Timeline's search box into its first
row and gives it the Wheel's look (white box with a magnifier). The Wheel's half lives in tools/wheel/add_lenses.py.
Run from the repo root:  python3 -I tools/home/search_same_place.py storymap.html OUT.html [--trial]"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
if 'id="tl-search-box"' in s:
    sys.exit('Already done in ' + src)
def swap(a, b):
    global s
    if s.count(a) != 1:
        sys.exit('Page has changed; could not find exactly one of: ' + a.strip()[:80])
    s = s.replace(a, b)
old_input = """          <input type="text" id="tl-search-input" placeholder="Search places, ancestors, years..." class="px-3 py-1.5 text-xs bg-white border border-hairline rounded-lg focus:outline-none focus:border-ink text-ink placeholder:text-inkMuted" />
"""
swap(old_input, '')
swap("""        <div id="tl-line-filters" class="flex flex-wrap gap-1.5"></div>
      </div>""", """        <div id="tl-line-filters" class="flex flex-wrap gap-1.5"></div>
        <div id="tl-search-box" class="flex items-center bg-white border border-hairline rounded-lg px-3 py-1.5 focus-within:border-ink">
          <svg class="w-3.5 h-3.5 text-muted shrink-0 mr-1.5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
          <input type="text" id="tl-search-input" placeholder="Search places, ancestors, years..." autocomplete="off" class="bg-transparent text-xs text-ink placeholder-muted/70 outline-none w-full" />
        </div>
      </div>""")
swap("""      #tl-search-input { width: 260px; max-width: 100%; }""", """      /* Search: the same box, in the same place, as on the Wheel */
      #tl-bar .tlb-row.tlb-lines { min-height: 34px; align-content: center; }
      #tl-search-box { box-sizing: border-box; width: 260px; max-width: 100%; margin-left: auto; flex: none; align-self: center; }
      #tl-search-input { width: 100%; }""")
swap("""#tl-search-input { width: 100%; } }""", """#tl-search-box { order: -1; width: 100%; margin-left: 0; } }""")
if '--trial' in sys.argv:
    s = s.replace('<head>', '<head>\n  <!-- TRIAL COPY of storymap.html (search in the same place as the Wheel). Not linked from the site. Delete once the change is live. -->', 1)
open(dst, 'w', encoding='utf-8').write(s)
print('Wrote ' + dst)
