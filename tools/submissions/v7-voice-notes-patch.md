# Code.gs version 7: voice notes (14 Dec 2026)

The live script has code that is not in this repo (subscribe and weekly update), so **patch the live
script; never paste this whole file over it.** Until the live script answers `version: 7`, the Family
Mysteries forms simply don't show "Record your voice instead". Nothing else changes.

In the live script (Georgeson-Hiam site submissions, halley@fourfrogs.family):

1. In `FEEDBACK_HEADERS`, add `'Recording'` at the end, and add this line under it:
   `var FEEDBACK_AUDIO_BYTES = 6 * 1024 * 1024;`
2. In `doGet`, change `version: 6` to `version: 7`.
3. In `saveFeedback_`, just before the line `if (sh.getRange(1, FEEDBACK_HEADERS.length).getValue() === '') {`, add
   the `FEEDBACK_HEADERS.forEach(...)` block from this repo's Code.gs (adds missing headings to an old tab).
4. In `saveFeedback_`, under `var links = savePictures_(...)`, add `var voice = saveRecording_(d.audio, props, now, tz, name);`,
   put `, voice` after `links.join('\n')` in the row, and add the `Recording:` line to the email (see this repo's Code.gs).
5. Copy the whole `saveRecording_` function from this repo's Code.gs to just above `underDailyLimit_`.
6. In `looksLike_`, add the three `audio/...` cases.
7. Save, then Deploy > Manage deployments > edit the current web app > New version. The URL stays the same.

Check: open the web app URL; it should answer `"version":7`.
