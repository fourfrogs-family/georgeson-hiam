"""a11y Round 7b, item B4b (Halley's pick A, 3 Dec 2026, about 10:55 pm): every page's control row is 44 px.

The row of controls right under the header was 28-34 px: the Wheel's search box, Colour by and Depth (with their
arrows) and its key pills, the Calendar's Day by day / Year by year, and the StoryMap's Journeys / Everyone.
All are now 44 px tall on every page, so the row stays the same from page to page (§4, above
the fold) and every control meets the 44 px rule. Content below starts about 10-30 px lower. The header itself is
not touched (its sizes come with claude/brief-bigger-text-button-3dec.md). The Discoveries page row is left out
here: on a phone it sits inside the shared header, so it is grown with the header work, not by this patch.

One block appended to brand.css (every page and builder template). Safe to run again. Run from the repo root:
    python3 -I tools/a11y_control_rows.py
"""
BLOCK = '''
/* a11y B4b (Halley, 3 Dec 2026): every page's control row is 44 px tall. */
#wh-bar #lens-prev, #wh-bar #lens-next, #wh-bar .lens-pick > #lens-btn, #wh-bar .lens-pick > .whb-box, #wh-bar .whb-box,
#wh-bar [aria-label="Fewer generations"], #wh-bar [aria-label="More generations"] { height: 44px !important; min-height: 44px; }
:has(> #search-input) { height: 44px !important; padding-top: 0 !important; padding-bottom: 0 !important; display: flex !important; align-items: center; box-sizing: border-box; }
#search-input { min-height: 0 !important; height: 100% !important; align-self: stretch; }   /* the whole box takes the tap */
#wh-bar #wh-lens-row, #wh-bar #wh-keys #wh-country-row.is-shown { height: 46px !important; }
.lens-chip { min-height: 44px !important; }
.segb { min-height: 44px !important; }
[aria-label="What the map shows"] button { min-height: 44px !important; }
'''
p = 'brand.css'
s = open(p, encoding='utf-8').read(); print(p)
if 'a11y B4b' in s: print('  already: B4b control rows')
else:
    open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + BLOCK); print('  done: B4b control rows')
print('B4b done. Check every page at 393, 360, 1024 and 1440 px: the control row is 44 px and nothing overlaps.')
