"""Focus rings never cut off: room around every sideways-scrolling row, and an inset ring where a control fills a clipped frame.
usage: python3 tools/focus_room.py page.html ...     (safe to run twice: the block is replaced)
Owner's pick A, 4 Dec 2026 (claude/focus-ring-check-4dec.md, QC item 8). The rows that scroll sideways clip anything outside
their box, so the 3 px ring (2 px offset) lost its top and bottom. The header pill rows always fit below 900 px
(the pills share the width), so there they simply stop clipping. The Wheel's Colour by key still scrolls, so it gets 6 px of
inner padding with a matching -6 px margin (all round), so nothing moves. The Wheel zoom buttons,
the StoryMap map and its zoom buttons fill a clipped frame, so their ring is drawn 4 px inside the edge.
Check: python3 -I tools/focus_ring_check.py --npm ~/npm-tools   (0 cut rings)."""
import re, sys
BLOCK = """<style id="focus-room-css">
  /* Focus rings never cut off (owner's pick A, 4 Dec 2026). Nothing on screen moves. */
  /* Header pill rows: on a phone and tablet they always fit (the pills share the width), so they need no clipping. */
  @media (max-width: 899px) {
    html body :is(.sitebar > .fam, .fam.fam-phone, #pills, #branch-pills, [aria-label="Grandparent Branches"]) { overflow: visible !important; }
  }
  /* Wheel Colour by key: still scrolls on a phone, so it gets room top and bottom (and at the ends on a computer). */
  html body #wh-lens-row { padding: 6px !important; margin: -6px !important; scroll-padding-inline: 8px; }
  #ov-panel { scroll-padding-block: 10px; }
  /* Controls that fill a clipped frame: the ring sits just inside the edge. */
  html body :is(#zoom-in, #zoom-out, .leaflet-container, .leaflet-control-zoom a, .leaflet-control-attribution a):focus-visible { outline-offset: -4px !important; }
</style>"""
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<style id="focus-room-css">.*?</style>\n?', '', s, flags=re.S)
    if s.count('</head>') != 1: sys.exit('focus_room.py: no single </head> in ' + p)
    s = s.replace('</head>', BLOCK + '\n</head>', 1)
    open(p, 'w', encoding='utf-8').write(s); print('ok', p)
