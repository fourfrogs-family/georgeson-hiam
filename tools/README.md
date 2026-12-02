# Tools

`build_calendar.py` rebuilds `calendar.html` from the Events, People and Places tabs of the Family History Master Sheet.

It expects, in the folder it is run from:

- `sheet_tabs.json`: every tab of the sheet as `{"Tab name": [[header row], [row], ...]}` (all cells as text). This file is not kept in the repo because it includes living people.
- `site/wheel.html`: the current Wheel page (used to know which people have a page to link to).

It writes `site/calendar.html`. Run with `python3 -I build_calendar.py`.

The other pages (`index.html`, `wheel.html`, `storymap.html`) are edited directly; their data sits inside each file (`ANCESTORS`, `SRC`, `DOCS`, `FAMILY_LORE`, `ROUTES`).
