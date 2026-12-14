/**
 * Family site submissions: receives a photo or document from share.html,
 * saves it in a private Drive folder, logs it in a review sheet and sends
 * a notice by email. It also receives dates from add-date.html (no file),
 * which go to a "Dates" tab of the same sheet, and new relatives from the Wheel's
 * "+ Add a child / + Add a relative" card (kind "person", version 4), which go to a
 * "New people" tab, and site feedback from the "Tell us" button on every page (kind "feedback",
 * version 5; /assets/feedback/ff-feedback.js on fourfrogs.family), which goes to a "Feedback" tab.
 * Version 7 (14 Dec 2026): a feedback note can carry one voice recording (Family Mysteries), saved in a
 * "Feedback recordings" folder and linked from a new "Recording" column. The page shows its Record button
 * only when this script answers version 7 or later.
 * Version 8 (14 Dec 2026, Council evening review "a truthful receipt"): every feedback note gets a reference
 * (FF-XXXX-XXXX) that the page shows only after this script has saved the row. Two new columns, "Reference" and
 * "Reply to sender": a keeper sets Status and may write a short reply; the visitor can look up ONLY the state and that
 * reply with their reference (doGet ?receipt=), never what anyone wrote, their name or contact. Run upgradeV8() once.
 * Version 9 (14 Dec 2026, Halley: "if someone in the family already asked for records, it should be noted"): kind
 * "record-request" logs that a visitor has written to an office for a record (Family Mysteries, "Who to ask for
 * records") in a "Record requests" tab. doGet ?requests=<archive path> answers ONLY which offices have an open request
 * (never who asked, their contact or when), so the page can say "Someone recently requested this! Stay tuned!".
 * A daily check (checkRecordRequests, set up by upgradeV9) emails the requester once, 30 days after the last update,
 * if they left an email for it (a transactional note Halley asked for, 14 Dec); after 60 days with no update the row
 * turns to "Available again" and the office shows as free to ask. A keeper who hears news types the date in
 * "Last update" (and sets Status). Run upgradeV9() once.
 * Version 6: a feedback note can carry up to 3 pictures (screenshots or photos), saved in a
 * "Feedback pictures" folder inside the submissions folder and linked from the row.
 * Nothing here publishes anything.
 *
 * One-time setup (see tools/submissions/README.md):
 *   1. Run setup() once and approve the permissions.
 *   2. Deploy > New deployment > Web app, "Execute as: Me", "Who has access: Anyone".
 *   3. Put the web app URL (ends in /exec) into ENDPOINT in share.html.
 */

var CONFIG = {
  FOLDER_NAME: 'Family site submissions',
  SHEET_NAME: 'Family site submissions (review)',
  MAX_BYTES: 26 * 1024 * 1024,   // a little above the 25 MB the page allows
  DAILY_LIMIT: 150,              // whole site per day: the outer brake on junk
  SENDER_LIMIT: 15,              // per sender (name + contact) per day, so one person can't use up the day for everyone
  TYPES: {                       // extension -> type saved in Drive
    jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', gif: 'image/gif',
    webp: 'image/webp', heic: 'image/heic', heif: 'image/heif',
    tif: 'image/tiff', tiff: 'image/tiff', bmp: 'image/bmp', pdf: 'application/pdf'
  }
};

var HEADERS = ['Received', 'Status', 'My notes', 'Sent by', 'Email or phone',
  'Who is in it', 'Roughly when', 'Where', 'Their note', 'Living people shown',
  'Fine to show on the site', 'File', 'File link', 'Size (MB)'];

var DATE_HEADERS = ['Received', 'Status', 'My notes', 'Sent by', 'Email or phone',
  'What happened', 'Who', 'Day', 'Month', 'Year', 'A guess', 'Where',
  'How they know', 'Person still living'];
var PERSON_HEADERS = ['Received', 'Status', 'My notes', 'Sent by', 'Email or phone',
  'Added from (card)', 'Relationship', 'Their parent / through', 'Other parent', 'Family tie',
  'Name', 'Other names', 'Born', 'Living', 'Died', 'Under 18', 'How they know', 'Their note',
  'Credit me by name', 'Shared link', 'Ref', 'Linked to ref'];
var FEEDBACK_HEADERS = ['Received', 'Status', 'My notes', 'Sent by', 'Email or phone', 'What they said',
  'Page', 'Page title', 'Screen', 'Settings', 'Browser', 'Pictures', 'Recording', 'Reference', 'Reply to sender'];
var FEEDBACK_STATUS = ['New', 'Working on it', 'Question asked', 'Added to the archive', 'Fixed', 'Not added', 'Not changing'];
// What a visitor's "Check for a reply" may learn: a plain state, never the row.
var RECEIPT_STATE = { 'New': 'waiting', 'Working on it': 'looking', 'Question asked': 'looking', 'Added to the archive': 'added',
  'Fixed': 'done', 'Not added': 'closed', 'Not changing': 'closed' };
var RECEIPT_LOOKUPS = 2000;        // reference look-ups per day, all visitors together
var FEEDBACK_AUDIO_BYTES = 6 * 1024 * 1024;   // one voice note of up to 3 minutes is about 1-3 MB
var FEEDBACK_PICS = 3;             // pictures per note
var FEEDBACK_PIC_BYTES = 5 * 1024 * 1024;   // per picture; the page sends JPEGs of about 0.2-1 MB
var FEEDBACK_LIMIT = 100;          // feedback notes per day, counted apart so they never use up the photo/date/person day
var REQUEST_HEADERS = ['Received', 'Status', 'My notes', 'Archive', 'Office', 'Office name', 'For question',
  'Sent by', 'Email for a reminder', 'Last update', 'Reminded', 'Reference'];
var REQUEST_STATUS = ['Requested', 'Update received', 'Record arrived', 'No record found', 'Available again'];
var REQUEST_OPEN = ['Requested', 'Update received'];   // these keep the "Someone recently requested this" note on the page
var REQUEST_LIMIT = 50;            // record-request notes per day, counted apart
var REQUEST_LOOKUPS = 5000;        // ?requests= look-ups per day, all visitors together
var REQUEST_REMIND_DAYS = 30, REQUEST_REOPEN_DAYS = 60;
var RELATIONS = ['child', 'grandchild', 'parent', 'grandparent', 'sibling', 'partner', 'other'];
var EVENTS = ['Born', 'Baptized', 'Married', 'Died', 'Buried', 'Something else'];

/** Run once by hand. Safe to run again: it reuses what already exists. */
function setup() {
  var props = PropertiesService.getScriptProperties();
  var folder = null, ss = null;
  try { if (props.getProperty('FOLDER_ID')) folder = DriveApp.getFolderById(props.getProperty('FOLDER_ID')); } catch (err) {}
  if (!folder) {
    // Reuse the folder from an earlier setup (for instance in another copy of this script) before making a new one.
    var found = DriveApp.getFoldersByName(CONFIG.FOLDER_NAME);
    while (found.hasNext() && !folder) { var f = found.next(); if (!f.isTrashed()) folder = f; }
    if (!folder) folder = DriveApp.createFolder(CONFIG.FOLDER_NAME);
    props.setProperty('FOLDER_ID', folder.getId());
  }
  try { if (props.getProperty('SHEET_ID')) ss = SpreadsheetApp.openById(props.getProperty('SHEET_ID')); } catch (err) {}
  if (!ss) {
    var sheets = folder.getFilesByName(CONFIG.SHEET_NAME);
    while (sheets.hasNext() && !ss) { var sf = sheets.next(); if (!sf.isTrashed()) ss = SpreadsheetApp.openById(sf.getId()); }
    if (ss) props.setProperty('SHEET_ID', ss.getId());
  }
  if (!ss) {
    ss = SpreadsheetApp.create(CONFIG.SHEET_NAME);
    DriveApp.getFileById(ss.getId()).moveTo(folder);
    var sh = ss.getSheets()[0];
    sh.setName('Submissions');
    sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]).setFontWeight('bold');
    sh.setFrozenRows(1);
    var rule = SpreadsheetApp.newDataValidation()
      .requireValueInList(['New', 'Accepted', 'Declined', 'Question asked'], true).build();
    sh.getRange('B2:B').setDataValidation(rule);
    props.setProperty('SHEET_ID', ss.getId());
  }
  Logger.log('Folder: ' + folder.getUrl());
  Logger.log('Review sheet: ' + ss.getUrl());
}

function doGet(e) {
  var r = e && e.parameter && e.parameter.receipt;
  if (r) return lookupReceipt_(String(r));
  var q = e && e.parameter && e.parameter.requests;
  if (q) return openRequests_(String(q));
  return reply_({ ok: true, service: 'family-site-submissions', version: 9 });
}

/** A new reference: FF- and 8 characters from 30 that can't be mixed up (no 0/O, 1/I/L, U). */
function newReceipt_() {
  var A = '23456789ABCDEFGHJKMNPQRSTVWXYZ', b = Utilities.getUuid().replace(/-/g, ''), out = '';
  for (var i = 0; i < 8; i++) out += A.charAt(parseInt(b.substr(i * 2, 2), 16) % A.length);
  return 'FF-' + out.slice(0, 4) + '-' + out.slice(4);
}

/** "Check for a reply": the state and the keeper's reply for one reference. Nothing else leaves the sheet. */
function lookupReceipt_(r) {
  r = r.toUpperCase();
  if (!/^FF-[2-9A-HJ-KMNP-TV-Z]{4}-[2-9A-HJ-KMNP-TV-Z]{4}$/.test(r)) return reply_({ ok: true, found: false });
  var props = PropertiesService.getScriptProperties(), tz = Session.getScriptTimeZone();
  var key = 'RL_' + Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd'), n = Number(props.getProperty(key) || 0);
  if (n >= RECEIPT_LOOKUPS) return reply_({ ok: false, error: 'busy' });
  props.setProperty(key, String(n + 1));
  var sh = SpreadsheetApp.openById(props.getProperty('SHEET_ID')).getSheetByName('Feedback');
  if (!sh) return reply_({ ok: true, found: false });
  var head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  var cR = head.indexOf('Reference') + 1, cY = head.indexOf('Reply to sender') + 1;
  if (!cR) return reply_({ ok: true, found: false });
  var hit = sh.getRange(2, cR, Math.max(sh.getLastRow() - 1, 1), 1).createTextFinder(r).matchEntireCell(true).findNext();
  if (!hit) return reply_({ ok: true, found: false });
  var row = hit.getRow(), status = String(sh.getRange(row, 2).getValue() || 'New');
  var reply = cY ? String(sh.getRange(row, cY).getValue() || '').slice(0, 600) : '';
  return reply_({ ok: true, found: true, state: RECEIPT_STATE[status] || 'looking', reply: reply });
}

/** Run once after pasting version 8: adds the two headings and the keeper's Status choices to the Feedback tab. */
function upgradeV8() {
  var ss = SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('SHEET_ID'));
  var sh = ss.getSheetByName('Feedback'); if (!sh) return;
  FEEDBACK_HEADERS.forEach(function (h, i) { if (sh.getRange(1, i + 1).getValue() === '') sh.getRange(1, i + 1).setValue(h).setFontWeight('bold'); });
  sh.getRange('B2:B').setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(FEEDBACK_STATUS, true).build());
  Logger.log('Feedback tab ready for references: ' + ss.getUrl());
}

function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    if (clean_(d.website, 200)) return reply_({ ok: true });      // bot trap: pretend it worked
    if (d.kind === 'feedback') return saveFeedback_(d);           // the name is optional here
    if (d.kind === 'record-request') return saveRequest_(d);      // so is this one
    var name = clean_(d.name, 120);
    if (!name) return reply_({ ok: false, error: 'name' });

    if (d.kind === 'date') return saveDate_(d, name);
    if (d.kind === 'person') return savePerson_(d, name);

    var fileName = clean_(d.fileName, 150).replace(/[\\\/:*?"<>|]/g, '_');
    var ext = (fileName.match(/\.([A-Za-z0-9]+)$/) || [])[1];
    var type = ext && CONFIG.TYPES[ext.toLowerCase()];
    if (!type) return reply_({ ok: false, error: 'type' });
    if (typeof d.data !== 'string' || !d.data) return reply_({ ok: false, error: 'file' });
    if (d.data.length * 0.75 > CONFIG.MAX_BYTES) return reply_({ ok: false, error: 'size' });

    var props = PropertiesService.getScriptProperties();
    var tz = Session.getScriptTimeZone();
    var now = new Date();
    var who = senderKey_(name, d.contact);
    if (!underSenderLimit_(props, now, tz, who)) return reply_({ ok: false, error: 'sender' });
    if (!underDailyLimit_(props, now, tz)) return reply_({ ok: false, error: 'busy' });

    var bytes = Utilities.base64Decode(d.data);
    if (bytes.length > CONFIG.MAX_BYTES) return reply_({ ok: false, error: 'size' });
    if (!looksLike_(bytes, type)) return reply_({ ok: false, error: 'type' });
    var stamp = Utilities.formatDate(now, tz, 'yyyy-MM-dd HHmm');
    var saved = stamp + ' ' + name.replace(/[\\\/:*?"<>|]/g, '_') + ' - ' + fileName;
    var folder = DriveApp.getFolderById(props.getProperty('FOLDER_ID'));
    var file = folder.createFile(Utilities.newBlob(bytes, type, saved));

    var row = [now, 'New', '', name, clean_(d.contact, 200), clean_(d.who, 2000),
      clean_(d.when, 200), clean_(d.where, 300), clean_(d.note, 4000),
      pick_(d.living, ['Yes', 'No', 'Not sure']), d.okToShow === true ? 'Yes' : 'No',
      saved, file.getUrl(), Math.round(bytes.length / 104857.6) / 10];
    var book = SpreadsheetApp.openById(props.getProperty('SHEET_ID'));
    (book.getSheetByName('Submissions') || book.getSheets()[0]).appendRow(row.map(safe_));

    try {
      MailApp.sendEmail(Session.getEffectiveUser().getEmail(),
        'Family site: ' + name + ' sent a photo or document',
        'Sent by: ' + name + '\nWho is in it: ' + row[5] + '\nRoughly when: ' + row[6] +
        '\nWhere: ' + row[7] + '\nNote: ' + row[8] + '\nLiving people shown: ' + row[9] +
        '\nFine to show on the site: ' + row[10] + '\nEmail or phone: ' + row[4] +
        '\n\nFile: ' + file.getUrl() + '\n\nNothing has been published. Mark it in the review sheet.');
    } catch (mailErr) {}   // the file and the row are saved even if the notice fails

    return reply_({ ok: true });
  } catch (err) {
    console.error(err && err.stack ? err.stack : err);   // shows under Executions in the script editor
    return reply_({ ok: false, error: 'server' });
  }
}

/** A date sent from add-date.html: no file, one row in the "Dates" tab. */
function saveDate_(d, name) {
  var what = pick_(d.event, EVENTS);
  var who = clean_(d.who, 600);
  var day = whole_(d.day, 1, 31), month = whole_(d.month, 1, 12), year = whole_(d.year, 1000, 2100);
  if (!what || !who || (!year && !month)) return reply_({ ok: false, error: 'date' });
  var props = PropertiesService.getScriptProperties();
  var now = new Date();
  var tzd = Session.getScriptTimeZone();
  if (!underSenderLimit_(props, now, tzd, senderKey_(name, d.contact))) return reply_({ ok: false, error: 'sender' });
  if (!underDailyLimit_(props, now, tzd)) return reply_({ ok: false, error: 'busy' });

  var ss = SpreadsheetApp.openById(props.getProperty('SHEET_ID'));
  var sh = ss.getSheetByName('Dates');
  if (!sh) {
    sh = ss.insertSheet('Dates');
    sh.getRange(1, 1, 1, DATE_HEADERS.length).setValues([DATE_HEADERS]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange('B2:B').setDataValidation(SpreadsheetApp.newDataValidation()
      .requireValueInList(['New', 'Accepted', 'Declined', 'Question asked'], true).build());
  }
  if (what === 'Something else' && clean_(d.eventOther, 120)) what = 'Something else: ' + clean_(d.eventOther, 120);
  var row = [now, 'New', '', name, clean_(d.contact, 200), what, who, day, month, year,
    d.guess === true ? 'Yes' : '', clean_(d.where, 300), clean_(d.how, 1000), d.living === true ? 'Yes' : ''];
  sh.appendRow(row.map(safe_));
  try {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(),
      'Family site: ' + name + ' sent a date',
      'Sent by: ' + name + '\nWhat happened: ' + what + '\nWho: ' + who +
      '\nDay / month / year: ' + [day, month, year].join(' / ') + (row[10] ? ' (a guess)' : '') +
      '\nWhere: ' + row[11] + '\nHow they know: ' + row[12] + '\nPerson still living: ' + (row[13] || 'not ticked') +
      '\nEmail or phone: ' + row[4] + '\n\nNothing has been published. Mark it in the Dates tab of the review sheet.');
  } catch (mailErr) {}
  return reply_({ ok: true });
}

/** A relative sent from a person's Wheel card: no file, one row in the "New people" tab.
 *  Living or "not sure" counts as living, and under 18 or "not sure" as a child: the keeper keeps them private. */
function savePerson_(d, name) {
  var rel = pick_(d.relation, RELATIONS);
  var who = clean_(d.personName, 120);
  if (!rel || !who) return reply_({ ok: false, error: 'person' });
  var props = PropertiesService.getScriptProperties();
  var now = new Date();
  var tzp = Session.getScriptTimeZone();
  if (!underSenderLimit_(props, now, tzp, senderKey_(name, d.contact))) return reply_({ ok: false, error: 'sender' });
  if (!underDailyLimit_(props, now, tzp)) return reply_({ ok: false, error: 'busy' });

  var ss = SpreadsheetApp.openById(props.getProperty('SHEET_ID'));
  var sh = ss.getSheetByName('New people');
  if (!sh) {
    sh = ss.insertSheet('New people');
    sh.getRange(1, 1, 1, PERSON_HEADERS.length).setValues([PERSON_HEADERS]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange('B2:B').setDataValidation(SpreadsheetApp.newDataValidation()
      .requireValueInList(['New', 'Accepted', 'Declined', 'Question asked'], true).build());
  }
  var relWord = rel === 'other' && clean_(d.relationOther, 120) ? 'other: ' + clean_(d.relationOther, 120) : rel;
  var living = pick_(d.living, ['Yes', 'No', 'Not sure']) || 'Not sure';
  var u18 = living === 'No' ? 'No' : (pick_(d.under18, ['Yes', 'No', 'Not sure']) || 'Not sure');
  var from = clean_(d.fromName, 120) + (clean_(d.fromPid, 12) ? ' ' + clean_(d.fromPid, 12) : '');
  var row = [now, 'New', '', name, clean_(d.contact, 200), from, relWord,
    clean_(d.via, 120), clean_(d.otherParent, 120), clean_(d.tie, 40),
    who, clean_(d.otherNames, 120), clean_(d.born, 40), living, clean_(d.died, 40), u18,
    clean_(d.how, 60), clean_(d.note, 2000), d.credit === true ? 'Yes' : 'No',
    clean_(d.share, 120), clean_(d.ref, 12), clean_(d.linkedRef, 12)];
  sh.appendRow(row.map(safe_));
  try {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(),
      'Family site: ' + name + ' added a relative',
      'Sent by: ' + name + '\nAdding: ' + relWord + ' of ' + from + '\nName: ' + who +
      (row[7] ? '\nTheir parent / through: ' + row[7] : '') + (row[8] ? '\nOther parent: ' + row[8] : '') +
      '\nBorn: ' + row[12] + '\nLiving: ' + living + (row[14] ? '\nDied: ' + row[14] : '') + '\nUnder 18: ' + u18 +
      '\nEmail or phone: ' + row[4] +
      '\n\nNothing has been published. Living people and under-18s stay private. Mark it in the New people tab of the review sheet.');
  } catch (mailErr) {}
  return reply_({ ok: true });
}

/** A note from the "Tell us" button: name and contact optional, one row in the "Feedback" tab. */
function saveFeedback_(d) {
  var note = clean_(d.note, 4000);
  if (!note) return reply_({ ok: false, error: 'note' });
  var props = PropertiesService.getScriptProperties();
  var now = new Date();
  var tz = Session.getScriptTimeZone();
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var key = 'FB_' + Utilities.formatDate(now, tz, 'yyyy-MM-dd');
    var n = Number(props.getProperty(key) || 0);
    if (n >= FEEDBACK_LIMIT) return reply_({ ok: false, error: 'busy' });
    props.setProperty(key, String(n + 1));
  } finally {
    lock.releaseLock();
  }
  var ss = SpreadsheetApp.openById(props.getProperty('SHEET_ID'));
  var sh = ss.getSheetByName('Feedback');
  if (!sh) {
    sh = ss.insertSheet('Feedback');
    sh.getRange(1, 1, 1, FEEDBACK_HEADERS.length).setValues([FEEDBACK_HEADERS]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange('B2:B').setDataValidation(SpreadsheetApp.newDataValidation()
      .requireValueInList(FEEDBACK_STATUS, true).build());
  }
  FEEDBACK_HEADERS.forEach(function (h, i) {   // a Feedback tab made by an earlier version: add the new headings
    if (sh.getRange(1, i + 1).getValue() === '') sh.getRange(1, i + 1).setValue(h).setFontWeight('bold');
  });
  if (sh.getRange(1, FEEDBACK_HEADERS.length).getValue() === '') {   // a Feedback tab made by version 5
    sh.getRange(1, FEEDBACK_HEADERS.length).setValue(FEEDBACK_HEADERS[FEEDBACK_HEADERS.length - 1]).setFontWeight('bold');
  }
  var name = clean_(d.name, 120);
  var links = savePictures_(d.files, props, now, tz, name);
  var voice = saveRecording_(d.audio, props, now, tz, name);
  var receipt = newReceipt_();
  var row = [now, 'New', '', name || '(no name)', clean_(d.contact, 200), note,
    clean_(d.page, 500), clean_(d.title, 200), clean_(d.screen, 80), clean_(d.settings, 120), clean_(d.browser, 60),
    links.join('\n'), voice, receipt, ''];
  sh.appendRow(row.map(safe_));
  try {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(),
      'Site feedback' + (name ? ' from ' + name : '') + ': ' + note.replace(/\s+/g, ' ').slice(0, 60),
      note + '\n\nFrom: ' + row[3] + (row[4] ? '\nEmail or phone: ' + row[4] : '') +
      '\nPage: ' + row[6] + '\nScreen: ' + row[8] + '\nSettings: ' + row[9] + '\nBrowser: ' + row[10] +
      (links.length ? '\n\nPictures:\n' + links.join('\n') : '') + (voice ? '\n\nRecording: ' + voice : '') +
      '\n\nReference: ' + receipt + '. To answer them, set Status and write in "Reply to sender"; they see only those two.' +
      '\n\nIt is in the Feedback tab of the review sheet. Nothing has been published.');
  } catch (mailErr) {}
  return reply_({ ok: true, receipt: receipt });
}

/* ---- Version 9: record requests ---- */
function requestSheet_(ss) {
  var sh = ss.getSheetByName('Record requests');
  if (!sh) {
    sh = ss.insertSheet('Record requests');
    sh.getRange(1, 1, 1, REQUEST_HEADERS.length).setValues([REQUEST_HEADERS]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange('B2:B').setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(REQUEST_STATUS, true).build());
  }
  return sh;
}
// Only these archives log record requests (the example archive's offices are made up). Add a new family archive here.
var REQUEST_ARCHIVES = ['/georgeson-hiam/', '/harris-ledford-archive/'];
function cleanArchive_(v) { v = clean_(v, 80); return /^\/[a-z0-9\-\/]{0,78}$/.test(v) && REQUEST_ARCHIVES.indexOf(v) >= 0 ? v : ''; }

/** "I've sent my request": one row per visitor who says they wrote to an office. */
function saveRequest_(d) {
  var archive = cleanArchive_(d.archive), office = clean_(d.office, 60);
  if (!archive || !/^ask-[a-z0-9\-]{1,50}$/.test(office)) return reply_({ ok: false, error: 'office' });
  var contact = clean_(d.contact, 200);
  if (contact && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(contact)) return reply_({ ok: false, error: 'email' });
  var props = PropertiesService.getScriptProperties(), now = new Date(), tz = Session.getScriptTimeZone();
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var key = 'RQ_' + Utilities.formatDate(now, tz, 'yyyy-MM-dd'), n = Number(props.getProperty(key) || 0);
    if (n >= REQUEST_LIMIT) return reply_({ ok: false, error: 'busy' });
    props.setProperty(key, String(n + 1));
  } finally { lock.releaseLock(); }
  var ss = SpreadsheetApp.openById(props.getProperty('SHEET_ID')), sh = requestSheet_(ss);
  var name = clean_(d.name, 120), officeName = clean_(d.officeName, 200), receipt = newReceipt_();
  var row = [now, 'Requested', '', archive, office, officeName, clean_(d.question, 80), name || '(no name)', contact, now, '', receipt];
  sh.appendRow(row.map(safe_));
  try { CacheService.getScriptCache().remove('rqo_' + archive); } catch (e) {}
  try {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'Record requested: ' + (officeName || office),
      (name || 'Someone') + ' says they have asked ' + (officeName || office) + ' for a record' +
      (row[6] ? ' (question: ' + row[6] + ')' : '') + ' on ' + archive + '.\n' +
      (contact ? 'They would like a reminder in ' + REQUEST_REMIND_DAYS + ' days: ' + contact + '\n' : '') +
      '\nIt is in the Record requests tab of the review sheet. When news comes, type the date in "Last update" and set Status.');
  } catch (mailErr) {}
  return reply_({ ok: true, receipt: receipt });
}

/** The page's only view of the tab: which offices on this archive have an open request. Nothing about who or when. */
function openRequests_(archive) {
  archive = cleanArchive_(archive); if (!archive) return reply_({ ok: true, open: [] });
  // The same answer is kept for 5 minutes, so page loads in a row don't use up the day's lookups.
  var cache = CacheService.getScriptCache(), hit = cache.get('rqo_' + archive);
  if (hit) return reply_({ ok: true, open: JSON.parse(hit) });
  var props = PropertiesService.getScriptProperties(), tz = Session.getScriptTimeZone();
  var key = 'RQL_' + Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd'), n = Number(props.getProperty(key) || 0);
  if (n >= REQUEST_LOOKUPS) return reply_({ ok: false, error: 'busy' });
  props.setProperty(key, String(n + 1));
  var sh = SpreadsheetApp.openById(props.getProperty('SHEET_ID')).getSheetByName('Record requests');
  if (!sh || sh.getLastRow() < 2) return reply_({ ok: true, open: [] });
  var rows = sh.getRange(2, 1, sh.getLastRow() - 1, REQUEST_HEADERS.length).getValues(), now = Date.now(), out = {};
  rows.forEach(function (r) {
    if (r[3] !== archive || REQUEST_OPEN.indexOf(String(r[1])) < 0) return;
    var last = r[9] instanceof Date ? r[9] : r[0] instanceof Date ? r[0] : null;
    if (last && now - last.getTime() < REQUEST_REOPEN_DAYS * 864e5) out[String(r[4])] = 1;
  });
  cache.put('rqo_' + archive, JSON.stringify(Object.keys(out)), 300);
  return reply_({ ok: true, open: Object.keys(out) });
}

/** Daily (trigger from upgradeV9): one reminder at 30 days without an update, and "Available again" at 60. */
function checkRecordRequests() {
  var props = PropertiesService.getScriptProperties();
  var sh = SpreadsheetApp.openById(props.getProperty('SHEET_ID')).getSheetByName('Record requests');
  if (!sh || sh.getLastRow() < 2) return;
  var rows = sh.getRange(2, 1, sh.getLastRow() - 1, REQUEST_HEADERS.length).getValues(), now = new Date();
  rows.forEach(function (r, i) {
    if (REQUEST_OPEN.indexOf(String(r[1])) < 0) return;
    var row = i + 2, last = r[9] instanceof Date ? r[9] : r[0] instanceof Date ? r[0] : null; if (!last) return;
    var days = (now.getTime() - last.getTime()) / 864e5;
    if (days >= REQUEST_REOPEN_DAYS) {
      sh.getRange(row, 2).setValue('Available again');
      sh.getRange(row, 3).setValue(String(r[2] ? r[2] + '\n' : '') + 'No update in ' + REQUEST_REOPEN_DAYS + ' days, so the page shows this record as free to ask for again.');
      return;
    }
    var to = String(r[8]).toLowerCase();
    if (days >= REQUEST_REMIND_DAYS && !r[10] && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(to)) {
      // One reminder per address per 30 days, and no visitor-typed words in it (only our own text and a link built from
      // the checked archive path and office id), so the note can't be used to send someone else's message.
      var mk = 'RQM_' + Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, to)).slice(0, 24);
      var lastMail = Number(props.getProperty(mk) || 0);
      if (lastMail && now.getTime() - lastMail < REQUEST_REMIND_DAYS * 864e5) { sh.getRange(row, 11).setValue('Skipped: reminded recently'); return; }
      var link = /^\/[a-z0-9\-\/]{0,78}$/.test(String(r[3])) && /^ask-[a-z0-9\-]{1,50}$/.test(String(r[4])) ? 'https://fourfrogs.family' + r[3] + 'mysteries.html#' + r[4] : 'https://fourfrogs.family/';
      try {
        MailApp.sendEmail(to, 'Any news on the record you asked for?',
          'Hello,\n\n' +
          'About a month ago you told the family archive that you had asked an office for a record:\n' + link + '\n\n' +
          'Has anything come? If it has, or if they wrote back, please reply to this email and say what they sent. ' +
          'If nothing has come yet, that is fine too. If there is no news in another month, the record will show as ' +
          'free to ask for again, so someone else can try.\n\nThank you for helping with the family mysteries.\n\n' +
          'You are getting this one note because you asked for a reminder. There will be no more.',
          { replyTo: Session.getEffectiveUser().getEmail(), name: 'Family archive' });
        sh.getRange(row, 11).setValue(now); props.setProperty(mk, String(now.getTime()));
      } catch (mailErr) {}
    }
  });
}

/** Run once after pasting version 9: makes the Record requests tab and the daily check (one trigger, not two). */
function upgradeV9() {
  var ss = SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('SHEET_ID'));
  requestSheet_(ss);
  ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'checkRecordRequests') ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('checkRecordRequests').timeBased().everyDays(1).atHour(9).create();
  Logger.log('Record requests tab and daily check ready: ' + ss.getUrl());
}

/** Up to FEEDBACK_PICS JPEG/PNG pictures from a feedback note, saved privately; returns their links. */
function savePictures_(files, props, now, tz, name) {
  if (!Array.isArray(files) || !files.length) return [];
  var folder;
  try {
    var parent = DriveApp.getFolderById(props.getProperty('FOLDER_ID'));
    var found = parent.getFoldersByName('Feedback pictures');
    folder = found.hasNext() ? found.next() : parent.createFolder('Feedback pictures');
  } catch (folderErr) { console.error(folderErr); return []; }   // the note is still saved (06 L-fbp-c)
  var stamp = Utilities.formatDate(now, tz, 'yyyy-MM-dd HHmmss');
  var who = (name || 'no name').replace(/[\\\/:*?"<>|]/g, '_');
  var links = [];
  files.slice(0, FEEDBACK_PICS).forEach(function (f, i) {
    try {
      if (!f || typeof f.data !== 'string' || !f.data || f.data.length * 0.75 > FEEDBACK_PIC_BYTES) return;
      var type = f.type === 'image/png' ? 'image/png' : 'image/jpeg';
      var bytes = Utilities.base64Decode(f.data);
      if (bytes.length > FEEDBACK_PIC_BYTES || !looksLike_(bytes, type)) return;
      var file = folder.createFile(Utilities.newBlob(bytes, type,
        stamp + ' ' + who + ' - picture ' + (i + 1) + (type === 'image/png' ? '.png' : '.jpg')));
      links.push(file.getUrl());
    } catch (picErr) { console.error(picErr); }   // the note is still saved if one picture fails
  });
  return links;
}

/** One voice recording from a feedback note (WebM, Ogg or MP4 audio), saved privately; returns its link or ''. */
function saveRecording_(a, props, now, tz, name) {
  if (!a || typeof a.data !== 'string' || !a.data || a.data.length * 0.75 > FEEDBACK_AUDIO_BYTES) return '';
  var type = pick_(a.type, ['audio/webm', 'audio/ogg', 'audio/mp4']);
  if (!type) return '';
  try {
    var bytes = Utilities.base64Decode(a.data);
    if (bytes.length > FEEDBACK_AUDIO_BYTES || !looksLike_(bytes, type)) return '';
    var parent = DriveApp.getFolderById(props.getProperty('FOLDER_ID'));
    var found = parent.getFoldersByName('Feedback recordings');
    var folder = found.hasNext() ? found.next() : parent.createFolder('Feedback recordings');
    var ext = { 'audio/webm': '.webm', 'audio/ogg': '.ogg', 'audio/mp4': '.m4a' }[type];
    var file = folder.createFile(Utilities.newBlob(bytes, type, Utilities.formatDate(now, tz, 'yyyy-MM-dd HHmmss') + ' ' +
      (name || 'no name').replace(/[\\\/:*?"<>|]/g, '_') + ' - recording' + ext));
    return file.getUrl();
  } catch (err) { console.error(err); return ''; }   // the note is still saved if the recording fails
}

function underDailyLimit_(props, now, tz) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var key = 'COUNT_' + Utilities.formatDate(now, tz, 'yyyy-MM-dd');
    var n = Number(props.getProperty(key) || 0);
    if (n >= CONFIG.DAILY_LIMIT) return false;
    props.setProperty(key, String(n + 1));
    return true;
  } finally {
    lock.releaseLock();
  }
}

/** One key per sender per day: name and contact, lower-cased, hashed so the key holds no readable details. */
function senderKey_(name, contact) {
  var raw = (String(name || '') + '|' + String(contact || '')).toLowerCase().replace(/\s+/g, ' ').trim();
  var h = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, raw);
  return h.slice(0, 12).map(function (b) { return ((b + 256) % 256).toString(16); }).join('');
}

function underSenderLimit_(props, now, tz, who) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var key = 'S_' + Utilities.formatDate(now, tz, 'yyyy-MM-dd') + '_' + who;
    var n = Number(props.getProperty(key) || 0);
    if (n >= CONFIG.SENDER_LIMIT) return false;
    props.setProperty(key, String(n + 1));
    return true;
  } finally {
    lock.releaseLock();
  }
}

/** First bytes of the file must match its type (photos, scans, PDFs only). */
function looksLike_(bytes, type) {
  var b = bytes.slice(0, 12).map(function (x) { return (x + 256) % 256; });
  var hex = b.map(function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
  var ascii = String.fromCharCode.apply(null, b);
  switch (type) {
    case 'image/jpeg': return hex.indexOf('ffd8ff') === 0;
    case 'image/png': return hex.indexOf('89504e47') === 0;
    case 'image/gif': return ascii.indexOf('GIF8') === 0;
    case 'image/webp': return ascii.indexOf('RIFF') === 0 && ascii.slice(8, 12) === 'WEBP';
    case 'image/tiff': return hex.indexOf('49492a00') === 0 || hex.indexOf('4d4d002a') === 0;
    case 'image/bmp': return ascii.indexOf('BM') === 0;
    case 'application/pdf': return ascii.indexOf('%PDF') === 0;
    case 'image/heic': case 'image/heif': return ascii.slice(4, 8) === 'ftyp';
    case 'audio/webm': return hex.indexOf('1a45dfa3') === 0;
    case 'audio/ogg': return ascii.indexOf('OggS') === 0;
    case 'audio/mp4': return ascii.slice(4, 8) === 'ftyp';
    default: return false;
  }
}

/** Run by hand now and then: clears per-sender counters older than today. */
function clearOldCounters() {
  var props = PropertiesService.getScriptProperties();
  var today = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
  Object.keys(props.getProperties()).forEach(function (k) {
    if ((k.indexOf('S_') === 0 || k.indexOf('COUNT_') === 0 || k.indexOf('FB_') === 0) && k.indexOf(today) < 0) props.deleteProperty(k);
  });
}

function whole_(v, min, max) {
  var n = Number(v);
  return (v !== '' && v != null && n === Math.floor(n) && n >= min && n <= max) ? n : '';
}

function clean_(v, max) {
  return (typeof v === 'string' ? v : '').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').trim().slice(0, max);
}
function pick_(v, allowed) { return allowed.indexOf(v) >= 0 ? v : ''; }
/** Stops text typed by a stranger from being run as a spreadsheet formula. */
function safe_(v) { return (typeof v === 'string' && /^[=+\-@]/.test(v)) ? "'" + v : v; }
function reply_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
