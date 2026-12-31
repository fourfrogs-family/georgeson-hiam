#!/usr/bin/env python3
"""Timeline: one decade at a time (Halley, 31 Dec 2026, card "Choose how the Timeline opens": "One decade at a time").
Puts the control row, Jump to and View options on storymap.html and hands the entries to timeline-decades.js.
Run again any time (nothing changes twice); --check only looks. Run tools/version_tags.py after it."""
import sys, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
P = ROOT / 'storymap.html'
TOP = '''    <div id="tld-top"><!-- TL-DECADES-31DEC -->
    <div id="tld-bar" role="group" aria-label="Timeline controls">
      <button type="button" id="tld-prev" aria-label="Earlier">&lsaquo;</button>
      <button type="button" id="tld-jump" aria-expanded="false" aria-controls="tld-jump-pop">Jump to &#9662;</button>
      <button type="button" id="tld-next" aria-label="Later">&rsaquo;</button>
      <button type="button" id="tl-opts-btn" aria-expanded="false" aria-controls="tl-bar">View options</button>
      <span id="tld-say" class="tld-sr" role="status"></span>
    </div>
    <div id="tld-jump-pop" role="group" aria-label="Jump to">
      <form id="tld-go" novalidate><div style="flex:1;min-width:0"><label for="tld-year">Year</label><div style="display:flex;gap:8px"><input id="tld-year" inputmode="numeric" maxlength="4" autocomplete="off" aria-describedby="tld-err"><button type="submit" class="go">Go</button></div><p id="tld-err" role="alert"></p></div></form>
      <div class="sec"><span class="lb" id="tld-dl">Decade</span><div id="tld-decs" role="group" aria-labelledby="tld-dl"></div></div>
      <div class="sec pk">
        <div><label for="tld-person">Person</label><select id="tld-person"></select><button type="button" class="go" id="tld-person-go" aria-label="Show this person">Go</button></div>
        <div><label for="tld-place">Place</label><select id="tld-place"></select><button type="button" class="go" id="tld-place-go" aria-label="Show this place">Go</button></div>
      </div>
    </div>
'''
BAR = '    <div id="tl-bar" class="bg-parchment'
def edits(s):
    def one(a, b, what):
        nonlocal s
        if b in s: return
        if s.count(a) != 1: sys.exit('timeline_decades: "%s" found %d times' % (what, s.count(a)))
        s = s.replace(a, b)
    if 'TL-DECADES-31DEC' not in s:
        s, n = re.subn(r'\n *<button type="button" id="tl-opts-btn"[^\n]*</button>', '', s)
        if n != 1: sys.exit('timeline_decades: View options button found %d times' % n)
    m = re.search(r' *<div id="tld-top">.*?(?=    <div id="tl-bar")', s, re.S)
    if m: s = s[:m.start()] + TOP + s[m.end():]
    else: one(BAR, TOP + BAR, 'tl-bar')
    one('    </div>\n\n    <div id="timeline-scroll"', '    </div>\n    </div><!-- /tld-top -->\n\n    <div id="timeline-scroll"', 'end of tl-bar')
    one('transition">Compact</button>\n          <button type="button" data-layout="waterfall"', 'transition">List</button>\n          <button type="button" data-layout="waterfall"', 'Compact button')
    if 'href="timeline-decades.css' not in s:
        one('</head>', '<link rel="stylesheet" href="timeline-decades.css"><script src="timeline-decades.js"></script></head>', 'head')
    one("          kl: 'Moved', yt: m.yt,", "          from: m.tf || m.from, to: m.tt || m.to, whoName: m.who,\n          kl: 'Moved', yt: m.yt,", 'moves')
    one("docs: (di >= 0 ? [di] : []).concat(more), b: L.b, col: '#3E7C73' }", "docs: (di >= 0 ? [di] : []).concat(more), who: L.who, b: L.b, col: '#3E7C73' }", 'lore')
    one("      const filtered = items\n        .filter((it) => {", "      const filtered = TLD.view(items\n        .filter((it) => {", 'filter')
    one("        .sort((a, b) => a.year - b.year);\n\n      const docCount", "        .sort((a, b) => a.year - b.year));   // TL-DECADES-31DEC\n\n      const docCount", 'sort')
    a = s.find("        container.innerHTML = `<div class=\"space-y-2.5\">${filtered.map")
    if a > 0:
        b = s.index("</div>`;\n        return;\n      }", a) + len("</div>`;")
        s = s[:a] + "        container.innerHTML = TLD.list(filtered);" + s[b:]
    one('container.innerHTML = `\n        <div class="timeline-spine"></div>\n        <div class="space-y-6 relative">', 'container.innerHTML = TLD.head() + `<div class="relative">\n        <div class="timeline-spine"></div>\n        <div class="space-y-6 relative">', 'waterfall')
    one("          `).join('')}\n        </div>\n      `;\n    }", "          `).join('')}\n        </div></div>\n      ` + TLD.foot();\n    }", 'waterfall end')
    one("          sc.scrollTop+=note.getBoundingClientRect().top-sc.getBoundingClientRect().top-8;\n        } else sc.scrollTop+=target.getBoundingClientRect().top-sc.getBoundingClientRect().top-8;", "          TLD.to(note);\n        } else TLD.to(target);", 'year link')
    # Halley, 31 Dec 2026, card "Choose how each decade looks when the Timeline opens": "A list, as in the picture"
    one("localStorage.getItem('ff-tl-layout') === 'compact' ? 'compact' : 'waterfall'; } catch (e) { return 'waterfall'; } })(),   // TL-WATERFALL-19DEC: Waterfall unless the visitor picked Compact",
        "localStorage.getItem('ff-tl-layout') === 'waterfall' ? 'waterfall' : 'compact'; } catch (e) { return 'compact'; } })(),   // TL-WATERFALL-19DEC, changed 31 Dec 2026: a list unless the visitor picked Waterfall", 'opening layout')
    return s
old = P.read_text(encoding='utf-8'); new = edits(old)
if old == new: print('timeline_decades: up to date')
elif '--check' in sys.argv: sys.exit('timeline_decades: storymap.html is out of date')
else: P.write_text(new, encoding='utf-8'); print('timeline_decades: storymap.html updated')
