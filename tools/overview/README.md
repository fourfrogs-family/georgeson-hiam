# The shared map on the StoryMap (two or more branches at once)

Live in `storymap.html` since 2 Dec 2026. `?branch=all` opens it; `&show=everyone` opens the Everyone side.
The view is the last `<script>` block before `</body>` (`ovEnter`, `ovTeardown`, `ovDraw`, `ovPick`, `ovShow`).

How it behaves
- Branch pills work as on the Wheel and Timeline: each switches its branch on or off. Two or more on = the shared map.
  One on = that branch's own map. The All pill switches all four on; pressed again, back to one branch.
- Journeys: each branch drawn by the line it is named for (`OV_TRUNK`). A move shorter than `OV_LOCAL_KM` (150 km here)
  does not move the dot; the label still takes the new place name. Pick this distance per family, from the gap in that
  family's own moves.
- Everyone: every stop in `ALL_ERAS` as a dot. Filled = lived in that year, ring = already left. Opens on the year with
  the most homes at once. Play moves a decade at a time.
- Story column: a general summary (`OV_SUMMARY`) and a list of waves (`OV_WAVES`), both written per family from that
  family's own branch stories and crossings. Tapping a wave switches to Everyone, moves the year to that wave and draws
  one dotted line across. A link at the foot goes to the Crossings page.
- Family stories are off in this view. On a phone, play hides the story column, as on a branch map.

Changing it
- Edit `overview_block.html`, then `python3 -I tools/overview/update_overview.py storymap.html storymap.html`.
  Add `--trial` and a different output name to make an unlinked trial copy for the owner to look at first.
- `apply_overview.py` adds the view to a page that has never had it (another family's site), then run the updater once.
