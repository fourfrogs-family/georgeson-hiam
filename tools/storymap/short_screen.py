#!/usr/bin/env python3
"""Small screens on the option B StoryMap (founder's A, 6 Dec 2026, about 8:53 pm).

The option B layout keeps the whole page one screen tall. On phones the header and control row take about 340 px, so the
stop card under the map started below the bottom edge, and the page could not scroll to it. Checked live at 390x844
(6 Dec, about 9:10 pm): the card started at 868 px on an 844 px screen.

This block lets the page scroll on screens under 1024 px: the map first (52% of the screen, at least 260 px), then the
play bar and the stop card. Wider screens are untouched. Tried live on the family StoryMap at 390x844 before building in.

  python3 -I tools/storymap/short_screen.py storymap.html      (safe to run again)
"""
import sys

CSS = """<style id="short-screen-css">
  /* phones and small tablets: the page scrolls. Map first (about half the screen), then the play bar and the stop card. */
  @media (max-width: 1023px) {
    html, html body { height: auto !important; min-height: 100% !important; overflow-y: auto !important; }
    html body #view-storymap { flex: none !important; overflow: visible !important; }
    html body #map-stage { flex: none !important; height: 52dvh !important; min-height: 260px !important; }
    html body #mf-below { flex: none !important; overflow: visible !important; }
  }
</style>
"""

p = sys.argv[1]
s = open(p, encoding='utf-8').read()
if 'id="short-screen-css"' in s:
    print('already there:', p); sys.exit(0)
assert 'id="mockb-css"' in s, 'not an option B page'
s = s.replace('</head>', CSS + '</head>', 1)
open(p, 'w', encoding='utf-8').write(s)
print('added small-screen block:', p)
