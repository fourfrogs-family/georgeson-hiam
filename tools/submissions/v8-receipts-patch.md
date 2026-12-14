# Code.gs version 8: a reference for every answer (14 Dec 2026)

Council's evening review asked for "a truthful receipt": the visitor sees a reference only after the script has
saved their note, and can come back later to see whether a keeper has looked at it and read the keeper's reply.

The live script has code that is not in this repo (subscribe and weekly update), so **patch the live script; never
paste this whole file over it.** If the live script still answers `version: 6`, do the version 7 patch first
(v7-voice-notes-patch.md) without deploying, then this one, and deploy once at the end: v8's `saveFeedback_`
calls `saveRecording_` and puts Reference right after the Recording column, so v8 without v7 breaks every note.
Note that answering 7 or more switches on the "Record your voice instead" button on every archive's Mysteries
forms (already merged; 06 passed the v6/v7 switch with a mock). Until the live script answers `version: 8`, pages work exactly as today: they say
"It's on its way to the keepers" after the script answers, with no reference.

In the live script (Georgeson-Hiam site submissions, halley@fourfrogs.family):

1. In `FEEDBACK_HEADERS`, add `'Reference', 'Reply to sender'` at the end, then copy the four lines under it from
   this repo's Code.gs (`FEEDBACK_STATUS`, `RECEIPT_STATE`, `RECEIPT_LOOKUPS`).
2. **Edit `doGet`, never replace it.** The live `doGet` has lines this repo doesn't (the weekly-update
   unsubscribe: `if (e && e.parameter && e.parameter.unsub) return unsubscribe_(e.parameter.unsub);`). Keep every
   existing line, make sure the function takes `(e)`, and add these two lines after the unsubscribe line, just
   before the final `return`:
   `var r = e && e.parameter && e.parameter.receipt;` and `if (r) return lookupReceipt_(String(r));`
   Then change `version: 7` to `version: 8` in that final `return`. Order: `?unsub=`, then `?receipt=`, then the version.
   Copy `newReceipt_`, `lookupReceipt_` and `upgradeV8` from this repo's Code.gs to just below `doGet`.
3. In `saveFeedback_`: the Status choices line becomes `.requireValueInList(FEEDBACK_STATUS, true).build());`;
   add `var receipt = newReceipt_();` above `var row = [...]` and `, receipt, ''` at the end of the row; add the
   `Reference:` line to the email; the last line becomes `return reply_({ ok: true, receipt: receipt });`.
4. Save. Run `upgradeV8` once (adds the two headings and the new Status choices to the Feedback tab).
5. Deploy > Manage deployments > edit the current web app > New version. The URL stays the same.

Check: open the web app URL; it should answer `"version":8`. Then open
`<web app URL>?receipt=FF-2222-2222`; it should answer `{"ok":true,"found":false}`. Then check that an `?unsub=` link
from a weekly update still works.

## How a keeper answers

In the review sheet's Feedback tab, each new row has a Reference. Set **Status** and, if you like, write a short
**Reply to sender**. The visitor's "Check for a reply" shows only:

| Status | What the visitor sees |
|---|---|
| New | Waiting for a keeper to look at it. |
| Working on it, Question asked | A keeper is looking at it. |
| Added to the archive | A keeper added it to the archive. |
| Fixed | A keeper has dealt with it. |
| Not added, Not changing | A keeper looked at it and left the archive as it is. |

plus your reply, if any. They never see the note, the names, the contact or your own notes. Setting a status
changes nothing on the site: adding a name to a photo or a fact to the tree is still a separate step you choose.

## Limits

2,000 reference look-ups a day across all visitors (the script stops answering look-ups for the rest of the day
after that). A reference is 8 characters from 30 (no 0/O, 1/I/L, U), so it can't be guessed in that many tries.
