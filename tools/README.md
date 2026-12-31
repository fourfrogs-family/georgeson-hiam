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

## Public file-name check

`check_public_names.py` checks every public image name (Public_OK = Yes or With_Credit) before it goes to GitHub. Export the Images tab as CSV; columns are found by header ("File name", "Public_OK"), not letter. It lists names that aren't NFC, doubled or non-`.jpg` extensions, stray spaces, duplicates and names off the house pattern (`[PersonIDs]_[Surname]_[record-type]_[year]_[Place].jpg`, a note only). With `--drive` it compares each name with the Drive file names letter for letter; with `--hosted` it lists files in the repo that aren't on the public list and should come off. It changes nothing.

    python3 -I tools/check_public_names.py images.csv [--drive drive_names.txt] [--hosted repo_names.txt]

## Checkbox to-do tables in a Google Doc

`doc_checkbox_tables.py` builds the Google Docs requests that append a line's "before going public" list to the StoryMap to-do doc: a heading, a short intro, then one numbered section per round, each a five-column table with a bold header and a Done box (☐). It never touches the doc itself; send each round's output with the Docs connector's `update_doc`. Spec format and the round-by-round steps are in the script's header.

    python3 -I tools/doc_checkbox_tables.py SPEC.json --section K --end BODY_END --revision REV > reqK.json

Read the doc right before round 0. After each round, use the revision ID in the reply and the end index the script prints. If Docs rejects the index, nothing was applied: rerun with the end index Docs names. Check the finished section with a fresh read.

## Route check

`check_routes.py` checks that the Master Sheet's route data agrees with itself. Export the Migrations, Routes and Places tabs as CSV; columns are found by header. It lists moves with no Route ID or one that isn't on the Routes tab, routes whose stop numbers skip or repeat or run backwards in time, Routes rows whose "Number of moves", "Move IDs" or "Years" don't match the moves, unused routes, and (with `--places`) places missing the branch or family line of a move that uses them. It changes nothing.

    python3 -I tools/check_routes.py migrations.csv routes.csv [--places places.csv]

Run it before a check-in that adds, renumbers or removes moves, and again after writing.

## Where & When date check

`check_where_when.py` checks the Where & When tab (exported as CSV; columns found by header text): ISO dates must be plain-text `YYYY-01-01` / `YYYY-12-31` and match the Start year and End year, "Era / Years" must match both years, and every row needs a Place ID, a pop-up hook and a unique Place ID + Start year key. Run it after changing any start or end year. It changes nothing.

    python3 -I tools/check_where_when.py where_when.csv
## GPS from the owner's own photos and videos

`photo_gps.py` prints the latitude, longitude and date taken for each photo (EXIF GPS) or phone video (QuickTime ISO 6709 tag). Use it to pin a hero stop (a church, a village, a farm) to where the owner actually stood, and say so in the Places coordinate-precision cell, for example "church (GPS from the owner's photo, 25 Mar 2024)". Files with no GPS come out with blank coordinates; nothing is guessed. Needs Pillow, and ffprobe for videos.

    python3 -I tools/photo_gps.py IMG_0863.MOV IMG_1234.JPG > gps.csv

## Repo images with no Images-tab row

`repo_orphans.py` lists image files in the repo that don't match any "File name" on the Images tab, letter for letter, and sorts them: exact copies of a file that has a row (safe to remove), accent-form mismatches (rename to NFC), other copies of a record that has a row (compare by eye; the owner decides which one keeps the row), and files with no match (need a row, or come off). It changes nothing.

    python3 -I tools/repo_orphans.py images.csv [REPO_DIR]

## Discoveries

`build_discoveries.py` writes `discoveries-data.js`, the data behind `discoveries.html`: the people list for By the numbers, the family stories for the Story shelf, and the Atlantic moves, ports and sea routes for Crossings. It reads only what the site already publishes (`ANCESTORS` in `wheel.html`; `FAMILY_LORE`, `ALL_MIGRATIONS`, `CROSSINGS` and the port waypoints in `storymap.html`), never the Master Sheet, leaves out private people and anyone who may be living, and prints who it left out.

    python3 -I tools/build_discoveries.py --dry-run
    python3 -I tools/build_discoveries.py

Run it from the repo root after people or dates change on the Wheel, or stories change on the StoryMap, and commit `discoveries-data.js` and `discoveries-home.js` (the small list of fun facts behind the home page's "Fun fact of the day"). The Seasons charts read `calendar-data.js` directly, so they follow the Calendar.

The builder needs node. It prints which Wheel emigrant it placed on which crossing (matched by name and year); read that list when moves change. Which moves get ports, and the wording of any port theory, is the `PORTS_FOR_MOVE` table at the top of the script. The coastline on the small maps is `discoveries_land.json`, drawn once by `discoveries_land.js` from Natural Earth data (public domain).

## Checking a sharper scan before it replaces a site image

`compare_replacement.py` does the mechanical half of the replacement rule (same record, sharper, shows at least as much of the page). Give it the current site image and one or more candidate page scans. It finds where the old image sits on each page, reports the match score and the gain in pixels, cuts the same region from the best page at full size, writes a side-by-side sheet (new left, old right) and prints the region as `x,y,w,h` fractions, the format of the Images tab's Highlight_Box column. It changes nothing; someone still has to read the sheet before replacing.

    python3 -I tools/compare_replacement.py OLD.jpg NEW_PAGE.jpg [NEW_PAGE2.jpg] --out check/

A weak match usually means a different page, a second filming of the same book, or an old image made of stitched strips. A gain under about 1.3 means the new scan isn't really sharper: keep the old one. Needs opencv-python and numpy.

`fill_generation_from_siblings.py` plans blank Generation fills on People from a sibling's generation, and lists the rest (siblings disagree, or no parent or sibling link). It writes a plan CSV and changes nothing.

    python3 -I tools/fill_generation_from_siblings.py people.csv [plan.csv]

`match_image_events.py` plans Images Event IDs where the record type, the first person and the year match exactly one event, and lists near misses, several matches and no match. Images with no Person IDs are skipped. It writes a plan CSV and changes nothing.

    python3 -I tools/match_image_events.py images.csv events.csv [plan.csv]

`backfill_birth_death_events.py` plans missing Birth and Death events from People rows (it skips living people, baptism-only births and burial-date deaths). `BLOCKS` and `LINEMAP` hold the owner's ID blocks; a customer build sets its own. It writes a plan CSV and changes nothing.

    python3 -I tools/backfill_birth_death_events.py people.csv events.csv [plan.csv]

`gap_candidates.py` lists blank birth places, death places, birth years and flags on People that the sheet's own data could fill, with the evidence for each, for the owner to approve group by group. It changes nothing.

    python3 -I tools/gap_candidates.py People.csv [--out report.csv]

`check_people_events.py` lists every single-person birth or death whose place differs between People and Events, and exits 1 if there are any. It changes nothing.

    python3 -I tools/check_people_events.py People.csv Events.csv

`rules_check.py` checks the split rules docs after a merge: no rule line in two docs (or twice in one), numbered rules in order, every `tools/...` path the rules name exists in the repo, and no rule still pointing at a project copy (`claude/tools-…`) of a script that's now here. It prints FAIL lines and exits 1 if any.

    python3 -I tools/rules_check.py RULES_DIR [REPO_DIR]

`stories/off_shelf.py` holds the rule for what counts as a story (Halley, 30 Dec 2026: "a picture does not = a story. a story is an interesting detail you don't get by looking at one thing or connecting two") and keeps the Bookshelf to it. Read the top of that file before writing a story. Every title must be listed as `kept` or `off` in `stories/off_shelf.json`, or the check fails.
