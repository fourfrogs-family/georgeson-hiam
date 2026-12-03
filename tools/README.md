# Tools

`build_calendar.py` rebuilds `calendar.html` from the Events, People and Places tabs of the Family History Master Sheet.

It expects, in the folder it is run from:

- `sheet_tabs.json`: every tab of the sheet as `{"Tab name": [[header row], [row], ...]}` (all cells as text). This file is not kept in the repo because it includes living people.
- `site/wheel.html`: the current Wheel page (used to know which people have a page to link to).

It writes `site/calendar.html`. Run with `python3 -I build_calendar.py`.

The other pages (`index.html`, `wheel.html`, `storymap.html`) are edited directly; their data sits inside each file (`ANCESTORS`, `SRC`, `DOCS`, `FAMILY_LORE`, `ROUTES`).

## What's new

`build_whats_new.py` writes the home page's "What's new" as genealogy news, one line per person ("New death certificate for X", "3 new records for X: ...", "New family story for X: Title", "New person: X"), with names linked to the Wheel. It compares the site's data with `whats_new_snapshot.json` (taken the last time it ran), adds a dated entry to `index.html`, and refreshes the four totals. Re-cut or re-captioned images are not news; only new files are.

    python3 -I tools/build_whats_new.py --dry-run
    python3 -I tools/build_whats_new.py

Run it from the repo root after publishing new records, stories or people. Commit `index.html` and the snapshot together.

## Source packets

`build_source_packet.py` builds the one-file compressed copy of a line's source packet: it joins the full-quality parts in order, then shrinks the record images (grayscale, longest side reduced step by step) until the file is under the limit, 3 MB by default (Claude's Drive upload takes about 3.1 MB). Text, page order and record numbers are kept.

    python3 -I tools/build_source_packet.py OUT.pdf PART1.pdf PART2.pdf ... [--max-mb 3.0]

Check a record page by eye before uploading. If a readable copy can't get that small, rerun with a higher `--max-mb` and have the site owner upload it by hand. Needs qpdf, pypdf and Pillow.
