#!/usr/bin/env python3
"""Timeline opens in Waterfall (Halley 19 Dec, "i want defautl on timeline to be waterfall"); a visitor's own pick
(Compact or Waterfall) is remembered in localStorage 'ff-tl-layout' and wins. Patches storymap.html."""
import sys
MARK = 'TL-WATERFALL-19DEC'
A1 = "      tlLayout: 'compact',\n"
B1 = "      tlLayout: (function () { try { return localStorage.getItem('ff-tl-layout') === 'compact' ? 'compact' : 'waterfall'; } catch (e) { return 'waterfall'; } })(),   // TL-WATERFALL-19DEC: Waterfall unless the visitor picked Compact\n"
A2 = "        state.tlLayout = btn.dataset.layout;\n"
B2 = A2 + "        try { localStorage.setItem('ff-tl-layout', state.tlLayout); } catch (e) {}   // TL-WATERFALL-19DEC\n"
A3 = "    // Timeline Block Controls\n"
B3 = A3 + "    document.querySelectorAll('.tl-layout-btn').forEach((b) => { b.className = b.dataset.layout === state.tlLayout ? 'tl-layout-btn px-2.5 py-1 rounded-md text-xs font-semibold bg-ink text-parchment shadow-sm transition' : 'tl-layout-btn px-2.5 py-1 rounded-md text-xs font-medium text-inkMuted hover:text-ink transition'; });   // TL-WATERFALL-19DEC\n"
def main(p, check):
    s = open(p, encoding='utf-8').read(); o = s
    if MARK not in s:
        for a, b in ((A1, B1), (A2, B2), (A3, B3)):
            assert s.count(a) == 1, (p, a); s = s.replace(a, b, 1)
    if check: print(p, 'OK' if s == o else 'would change'); return
    if s != o: open(p, 'w', encoding='utf-8').write(s); print(p, 'updated')
    else: print(p, 'unchanged')
if __name__ == '__main__':
    for a in [x for x in sys.argv[1:] if x != '--check']: main(a, '--check' in sys.argv)
