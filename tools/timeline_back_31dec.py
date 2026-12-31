#!/usr/bin/env python3
"""Timeline: Back returns to the link that was followed (31 Dec 2026). Identical in every archive.

Coming back to the Timeline, the page looks up the link the visitor followed and brings it into view (FQC-064). It took
the first link with that address, but many entries share one address (several events at one place), so Back could land
decades earlier (seen: left at 1870, came back at 1845). Now the page also remembers which of those links it was.
Safe to run again. Run before version_tags.py.
    python3 -I tools/timeline_back_31dec.py [--check]    # --check exits 1 if anything would change
"""
import os, sys

PAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'storymap.html')
EDITS = [
    ("if (a) try { sessionStorage.setItem(KEY, a.getAttribute('href')); } catch (x) {} }, true);",
     "if (a) try { const h = a.getAttribute('href'); sessionStorage.setItem(KEY, h); sessionStorage.setItem(KEY + ':n', String(Array.from(box.querySelectorAll('a[href]')).filter((x) => x.getAttribute('href') === h).indexOf(a))); } catch (x) {} }, true);   /* timeline-back-31dec */"),
    ("const a = Array.from(box.querySelectorAll('a[href]')).find((x) => x.getAttribute('href') === from);",
     "const same = Array.from(box.querySelectorAll('a[href]')).filter((x) => x.getAttribute('href') === from);\n"
     "          let n = 0; try { n = parseInt(sessionStorage.getItem(KEY + ':n'), 10) || 0; sessionStorage.removeItem(KEY + ':n'); } catch (x) {}\n"
     "          const a = same[n] || same[0];   /* timeline-back-31dec */"),
]
old = new = open(PAGE, encoding='utf-8', newline='').read()
for a, b in EDITS:
    if b in new:
        continue
    if new.count(a) != 1:
        raise SystemExit('timeline_back: expected once: ' + a[:70])
    new = new.replace(a, b)
if new == old:
    print('timeline_back: up to date'); sys.exit(0)
if '--check' in sys.argv:
    print('timeline_back: would change storymap.html'); sys.exit(1)
open(PAGE, 'w', encoding='utf-8', newline='').write(new)
print('timeline_back: changed storymap.html')
