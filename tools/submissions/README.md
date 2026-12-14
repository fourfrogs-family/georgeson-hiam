# Submissions (the "Share a photo" page)

`share.html` sends each photo or document to a Google Apps Script web app, which saves the file in a private Drive folder ("Family site submissions"), adds a row to the review sheet inside that folder, and emails a notice. Nothing is published by the script.

`Code.gs` is the script. Since 13 Dec 2026 the live one is the "Georgeson-Hiam site submissions" project in
halley@fourfrogs.family (deployment `AKfycbzDlXq…Uxn5`, web app version 2 = Code.gs version 6), writing to a new
"Family site submissions" folder and review sheet in that Drive (Halley's pick: "Move to the Four Frogs script").
Submissions before 13 Dec stay in the older sheet in her other account (the 2 Dec script, `AKfycbzlXNE7…`).
The live project also has subscribe / weekly-update functions (subsSheet_, subscribe_, sendWeeklyUpdate) that
are not in this copy: when updating it, add the change to the live code rather than pasting this file over it.

Setup, once:

1. script.google.com > New project. Replace the sample code with `Code.gs`. Save.
2. Choose the function `setup`, press Run, and approve the permissions. This creates the folder and the review sheet.
3. Deploy > New deployment > type "Web app". Execute as: Me. Who has access: Anyone. Deploy.
4. Copy the web app URL (it ends in `/exec`) into `ENDPOINT` near the bottom of `share.html`.

After editing the script later, use Deploy > Manage deployments > edit > Version: New version, so the URL stays the same.

Limits: 25 MB per file; photos, scans and PDFs only; 80 submissions a day.

A cousin can add up to 10 files in one send. Each file is its own request and its own row, with the same answers; the "Their note" cell ends with `[Sent together: 2 of 3]` so the rows can be matched up.

## Name suggestions

Under "Who is in it?" the page suggests people from the Wheel as a cousin types (public people only; old spellings match too). A tapped name is sent in the "Who is in it" column as `[On the Wheel: Name (dates) P123]` after the cousin's own words.

The list is a copy held inside `share.html`. After the Wheel gains or renames people, refresh it from the repo root:

    python3 -I tools/submissions/build_people.py

## Accepting a submission

Nothing is automatic. Halley marks rows Accepted in the review sheet; a chat then drafts the title, caption and attachment for each, she approves the wording, and `accept.py` does the mechanical part (see the notes at the top of that file):

    python3 -I tools/submissions/accept.py decisions.json --dry-run
    python3 -I tools/submissions/accept.py decisions.json

It converts the file to JPEG, strips camera data (including GPS), names it like the other images, adds it to the person on the Wheel with `"shared": true`, and writes `accept_report.json` with the Master Sheet Images row and What's new lines. The Images row it prepares has 24 columns (through "Event ID", which ties an image to the Events row it belongs to, such as a wedding photo to that marriage), with Map_Status "Hold-Exclude" and the Place ID and coordinates when the cousin tapped a suggested place. A typed place that is not on the site yet is listed under `places_to_add` in the report, so a Places row can be proposed to Halley. It refuses rows without the "fine to show" tick, and rows with living people that Halley has not cleared.

The cousin's "Credit me by name" tick arrives at the end of the "Their note" cell as `[Credit me by name: yes]`, and "A child who is under 18 today is in it" as `[Child under 18 in it: yes]`. `accept.py` refuses the latter outright (`"minor": true`).

Shared items show in their own "Shared by family" section on the person's Wheel page (any image entry with `"shared": true`).

The "+ Share a photo or record of ..." buttons on the Wheel and StoryMap open `share.html?person=Name` (`SHARE_FORM.url` in each file); the page then starts "Who is in it?" with that person.

## Dates (the "Add a date" page)

`add-date.html` sends a date with no file (`kind: "date"`) to the same script, which writes it to a "Dates" tab of the review sheet (created on the first date) and emails a notice. This needs version 2 of `Code.gs` (its address answers `"version": 2` when opened in a browser). With the older script the page tells the cousin it is not switched on yet and points to the email address.

Accepted dates are added by hand: a row in the Master Sheet Events tab, then rebuild the calendar (see `tools/README.md`). Dates ticked "still living" are not published.

"Where?" on both pages suggests places from the Wheel's place list; a tapped place arrives as `Name [Place: PLACE_ID]`.

## Accepted items on the StoryMap

With `"storymap": true` in a decision and a place that is on the site, `accept.py` also adds the item to `DOCS` in `storymap.html`, marked `"sh": true`. The StoryMap and Timeline then attach it to the nearest stop of that person's branch (within 35 km), the way they place every other record. Without a known place it stays on the Wheel only, and the report says so.

The StoryMap is about migration. Use `"storymap": true` only for a place the family lived in or moved through, never for where an occasion happened to be held (Halley, 2 Dec 2026: her wedding reception photo belongs on Grandpa Tom's Wheel page only).

With `"lore": "Story title"` the item joins that Family Lore story as an extra picture: its file name is added to the story's `more` list and it is not pinned to a stop. A story with more than one picture shows a small row of thumbnails in its map popup; tapping one makes it the main picture. On the Timeline the story's pictures open together in the viewer. The viewer marks shared items "Shared by family".

## New relatives (the "+ Add a child" / "+ Add a relative" card)

Every Wheel card has "+ Add a child" and "+ Add a relative" (shared engine v1.2.0, `add-relative.js`;
wired by `tools/add_relative_install.py` with the settings in `tools/add_relative_site.json`). The card
opens on the same page and sends `kind: "person"` to this script, which writes one row to a "New people"
tab (created on the first one) and emails a notice. This needs version 4 of `Code.gs`: paste it in, then
Deploy > Manage deployments > edit > Version: New version (the address stays the same). Until then the
card says sending isn't switched on yet and opens the cousin's own email with everything written out,
addressed to ribbit@fourfrogs.family. Nothing is saved by the old script.

A row says who it was added from (name and P-number), the relationship (child, grandchild, parent,
grandparent, sibling, partner, or "other: ..."), the parent it comes through, the other parent (a name,
"Not known" or "Prefer not to say"; never filled in for them), name, born, living, died, under 18, how
they know, the note, the credit tick (unticked unless they ticked it), the ?share= branches if they came
from a share link, and a Ref. "Add their children" on the receipt sends the next person with
"Linked to ref" set, so a family chain (a child, then that child's children) can be matched up.

Living "Yes" or "Not sure" and under 18 "Yes" or "Not sure" stay private: add them to the People tab with
Share publicly = No. A living adult is shown only with their own OK or their assisted consent recorded by
the keeper. Under-18s are never public.

## Site feedback (the "Tell us" button, soft launch)

Every page on fourfrogs.family and in each family archive shows a "Tell us" button (bottom right) while
friends and family try the sites. It is one file on the brand site, `/assets/feedback/ff-feedback.js`,
with one switch at the top (`ON = false` turns it off everywhere). It sends `kind: "feedback"` to this
script, the one in this repo, for every site, including Clint's archive and the example archive. The
script writes one row to a "Feedback" tab (created on the first note) and emails a notice. The name and
contact are optional. The row also has the page address, its title, the window and screen size, the
Bigger text / Less motion settings and the kind of browser (for example "Safari on iPhone"); the visitor
sees that list before they send. Feedback has its own limit (100 a day), so it never uses up the day for
photos, dates or new relatives.

Visitors can add up to 3 screenshots or photos. The page redraws each one as a JPEG no longer than 1600 px,
which drops camera details and GPS location, and the script saves them in a "Feedback pictures" folder
inside the submissions folder (private to the script owner), with links in the row's "Pictures" column and
in the email. A picture over 5 MB or that isn't a real JPEG/PNG is skipped; the note is still saved.

This needs version 6 of `Code.gs` (version 5 had no pictures): paste it in, then Deploy > Manage
deployments > edit > Version: New version (the address stays the same). Until then the button opens the
visitor's email with the note written out, addressed to ribbit@fourfrogs.family, and asks them to attach
any pictures there.

## Tags on photos (the "Tag" button on a photo in the picture viewer)

Every family photograph in Finds (the Photo album, Bookshelf pictures, and Home album links, which open there) has
"Tag" on the photo, top right (`photo-tags.js`, same file in all three archives; installed by `tools/photo_tags_14dec.py`).
It works the way Halley showed in her 14 Dec screen recording: press Tag, click a person, a square marks them and a
"Type any name" box opens under it with names already suggested (people linked to the photo, then people of that
branch alive that year; public people only, shared branches only on a `?share=` link). Choosing a name puts a name
label on the photo at once; the tagger's own labels have an x to take them off. Each name is sent as it is made, as
`kind: "feedback"` (no script change needed), with an FF reference; the note ends with a `TAGS [...]` line (file, name,
pid when picked from the tree, spot or face number). Taking a sent name off sends an `UNTAG [...]` note.

Others see a name only after a keeper approves it. Copy each approved person into `tools/photo-tags.json` "approved"
(`file`, `pid`, `x`/`y` or `face`, `ref`, `approved`), then run `python3 -I tools/photo_tags_14dec.py` and the
rebuild chain it prints. The name then shows as a label on the photo (while tagging, or with the pointer over it) and in
"With ..." under the caption, and the photo joins that person's pictures on the Wheel (marked `"tag": true`). A tag adds
a picture only: never an event, date or place in their life (the tool refuses to write if anything else would change).
Typed names, private people and anyone who may be living stay with the keeper.
