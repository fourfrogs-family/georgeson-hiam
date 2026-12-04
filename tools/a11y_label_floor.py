"""a11y Round 7b, item B3 (Halley's pick, 3 Dec 2026, about 10:10 pm): no label smaller than 13 px.

Labels outside the header that drew at 10-12.5 px now draw at 13 px: the home page's card labels and "Fun fact of the
day", the "On this day" month, the Calendar's weekdays, record-type lines and Day by day / Year by year, the Wheel's
Depth label, colour key pills, Fan / Wheel and Reset buttons and hint, the StoryMap's year line, map-style and speed
buttons and story labels, and Discoveries' "fun facts to go". Reading text is untouched (it is already 14-16 px). Labels the pages draw from their scripts with an inline
size (the StoryMap's Journeys / Everyone and wave buttons, the Calendar's record-type line) are caught by their
inline font size.
The header (section switch, branch pills) is left alone: its sizes come with the three-row phone header in
claude/brief-bigger-text-button-3dec.md (B1). The Wheel's own names are B2 (tools/a11y_wheel_phone.py).

One block appended to brand.css, which every page and every builder template loads, so it reaches both family sites
and pages built later. Safe to run again (says "already"). Run from the repo root:
    python3 -I tools/a11y_label_floor.py
"""
import os

BLOCK = '''
/* a11y B3 (Halley, 3 Dec 2026): no label smaller than 13 px outside the header. Reading text is unchanged. */
:is([class*="text-[9px]"], [class*="text-[10px]"], [class*="text-[11px]"], [class*="text-[11.5px]"],
  [class*="text-[12px]"], [class*="text-[12.5px]"], .text-xs,
  .eyebrow, .dow, .mo, .segb, .seg-btn, .speed-btn, .basemap-btn, .lens-chip, .pl-long,
  #wh-reset, #chart-hint, #day-title, #ov-info, label[for="gen-select"], #wh-bar .whb-box > span,
  #lens-btn > span, .dseg .site-tab, .wn-log h3, .wn-tally span, .ev .k,
  [style*=" 9px Inter"], [style*=" 9px/"], [style*="font-size:9px"], [style*="font-size: 9px"], [style*=" 10px Inter"], [style*=" 10px/"], [style*="font-size:10px"], [style*="font-size: 10px"], [style*=" 10.5px Inter"], [style*=" 10.5px/"], [style*="font-size:10.5px"], [style*="font-size: 10.5px"], [style*=" 11px Inter"], [style*=" 11px/"], [style*="font-size:11px"], [style*="font-size: 11px"], [style*=" 11.2px Inter"], [style*=" 11.2px/"], [style*="font-size:11.2px"], [style*="font-size: 11.2px"], [style*=" 11.5px Inter"], [style*=" 11.5px/"], [style*="font-size:11.5px"], [style*="font-size: 11.5px"], [style*=" 12px Inter"], [style*=" 12px/"], [style*="font-size:12px"], [style*="font-size: 12px"], [style*=" 12.5px Inter"], [style*=" 12.5px/"], [style*="font-size:12.5px"], [style*="font-size: 12.5px"]):not(header *, .sitebar *, nav.site-nav *, .fam *, .fam-phone *, .ff-band *, .ff-sr-only) {
  font-size: 13px !important;
}
'''

p = 'brand.css'
s = open(p, encoding='utf-8').read()
print(p)
if 'a11y B3' in s: print('  already: B3 label floor')
else:
    open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + BLOCK)
    print('  done: B3 label floor')
print('B3 done. Check every page at 393 and 360 px for wrapping, and run tools/a11y_audit.py (text under 13 px).')
