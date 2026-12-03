# All-branches view on the StoryMap

Live in `storymap.html` since 2 Dec 2026 (round 1, "Journeys"). The All pill opens it; `?branch=all` opens it directly.
The view is the last `<script>` block before `</body>` (functions `ovEnter`, `ovTeardown`, `ovDraw`); edit it there.

- Each branch is drawn by the line it is named for (`OV_TRUNK`). Family stories are off in this view.
- A move shorter than `OV_LOCAL_KM` (150 km on this site) does not move the dot; the label still takes the new place name.
  Pick this distance per family, from the gap in that family's own moves.
- `overview_block.html` and `apply_overview.py` are how the view was first added (to a clean copy of the page). Kept for
  building the same view on another family's site; they refuse to run on a page that already has it.

Round 2, the "Journeys | Everyone" switch, is being tried on `storymap-trial-all.html` (not linked from the site).
Delete that page when round 2 is live.
