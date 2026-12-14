# Code.gs version 9: "Someone recently requested this!" (14 Dec 2026)

Halley, 14 Dec: when someone in the family has already asked an office for a record, the Family Mysteries page
should say so ("Someone recently requested this! Stay tuned!"), remind the person who asked after 30 days with no
update, and show the record as free to ask for again after 60 days.

The live script has code that is not in this repo (subscribe and weekly update), so **patch the live script; never
paste this whole file over it.** Versions 7 and 8 must be in first (v7-voice-notes-patch.md, v8-receipts-patch.md);
you can do all three and deploy once at the end. Until the live script answers `version: 9`, the pages show no
"I've sent my request" button and no "Someone recently requested this" note. Nothing breaks.

In the live script (Georgeson-Hiam site submissions, halley@fourfrogs.family):

1. Copy the header comment's "Version 9" paragraph if you like (optional).
2. Above `var RELATIONS = [`, copy the seven `REQUEST_…` lines from this repo's Code.gs.
3. **Edit `doGet`, never replace it.** After the `?receipt=` line (from version 8), add:
   `var q = e && e.parameter && e.parameter.requests;` and `if (q) return openRequests_(String(q));`
   Then change `version: 8` to `version: 9` in the final `return`. Order: `?unsub=`, `?receipt=`, `?requests=`, version.
4. In `doPost`, under the `feedback` line, add:
   `if (d.kind === 'record-request') return saveRequest_(d);      // so is this one`
5. Copy the whole "Version 9: record requests" block (`requestSheet_`, `cleanArchive_`, `saveRequest_`,
   `openRequests_`, `checkRecordRequests`, `upgradeV9`) from this repo's Code.gs to just above `savePictures_`.
6. Save. Run `upgradeV9` once and approve the new permission (it adds a daily trigger). It makes the
   "Record requests" tab and the daily check at about 9 am.
7. Deploy > Manage deployments > edit the current web app > New version. The URL stays the same.

Check: the web app URL answers `"version":9`; `<web app URL>?requests=/georgeson-hiam/` answers `{"ok":true,"open":[]}`;
an `?unsub=` link from a weekly update still works.

## What each person sees

- **Visitors:** on an office with an open request, "Someone recently requested this! Stay tuned!" and a short note,
  with "Show the steps anyway". The page never learns who asked, their email or the date.
- **The person who asked:** "I've sent my request" under the steps; name and email are optional. With an email they
  get ONE reminder 30 days after the last update ("Any news on the record you asked for?"), from your address,
  replies come to you. Halley asked for this note on 14 Dec; it is transactional (only to someone who asked for it).
  The reminder holds no words a visitor typed (it opens "Hello," and links to the office on the Mysteries page), and
  one address gets at most one reminder in 30 days, however many requests carry it; the others show
  "Skipped: reminded recently" in the Reminded column.
- **Keepers:** an email for each new request, and a "Record requests" tab. When news comes, type the date in
  **Last update** and set **Status** (Update received keeps the note up; Record arrived / No record found take it
  down). With no update for 60 days, the daily check sets "Available again" and the page shows the office as free.
- The example archive (Mustermann) never logs requests: its offices are made up.
- Only the archives named in `REQUEST_ARCHIVES` (Georgeson-Hiam and Harris-Ledford) are accepted. A new family archive is
  added to that list.
