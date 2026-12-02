/**
 * Family site submissions: receives a photo or document from share.html,
 * saves it in a private Drive folder, logs it in a review sheet and sends
 * a notice by email. It also receives dates from add-date.html (no file),
 * which go to a "Dates" tab of the same sheet. Nothing here publishes anything.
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
  DAILY_LIMIT: 80,               // submissions per day, a brake on junk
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

function doGet() {
  return reply_({ ok: true, service: 'family-site-submissions', version: 3 });
}

function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    if (clean_(d.website, 200)) return reply_({ ok: true });      // bot trap: pretend it worked
    var name = clean_(d.name, 120);
    if (!name) return reply_({ ok: false, error: 'name' });

    if (d.kind === 'date') return saveDate_(d, name);

    var fileName = clean_(d.fileName, 150).replace(/[\\\/:*?"<>|]/g, '_');
    var ext = (fileName.match(/\.([A-Za-z0-9]+)$/) || [])[1];
    var type = ext && CONFIG.TYPES[ext.toLowerCase()];
    if (!type) return reply_({ ok: false, error: 'type' });
    if (typeof d.data !== 'string' || !d.data) return reply_({ ok: false, error: 'file' });
    if (d.data.length * 0.75 > CONFIG.MAX_BYTES) return reply_({ ok: false, error: 'size' });

    var props = PropertiesService.getScriptProperties();
    var tz = Session.getScriptTimeZone();
    var now = new Date();
    if (!underDailyLimit_(props, now, tz)) return reply_({ ok: false, error: 'busy' });

    var bytes = Utilities.base64Decode(d.data);
    if (bytes.length > CONFIG.MAX_BYTES) return reply_({ ok: false, error: 'size' });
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
  if (!underDailyLimit_(props, now, Session.getScriptTimeZone())) return reply_({ ok: false, error: 'busy' });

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
