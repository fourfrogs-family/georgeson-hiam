/* Person-card facts (Council's whole-Wheel review, 30 Dec 2026; Halley agreed its picks the same day). Identical in
   georgeson-hiam, harris-ledford-archive and mustermann-vandersample; tools/wheel_facts_30dec.py loads it before wheel-card.js.
   - Age at death is worked out from the dates shown (Council fix 04), never copied from a stored age: an exact number only when
     both dates are full recorded days; "about" when a date is an estimate, a year, a baptism or from a family tree; nothing for
     "after"/"before" dates. FF_AGE_NOTE (card-facts-data.js, Research) gives the words where the sources disagree.
   - Military (fix 02): a "service" entry shows only for someone Research found served (FF_MILITARY status "served").
     Draft registrations stay, headed as such. Entries Research matched to another person are not shown.
   - Work (fix 07): the reviewed, dated entries (FF_WORK, work-data.js), several per person; family memory said as such.
   - Children (fix 06): a documented total with what it counts ("5 born, 4 living"), from FF_CHILDREN_TOTALS;
     otherwise "At least N (source)" from FF_CHILDREN_ATLEAST (31 Dec).
   - Name (fix 08): the name they were known by and their birth surname leads; the name as recorded follows. */
(function () {
  'use strict';
  if (typeof ANCESTORS === 'undefined') return;
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  function parse(s) {
    s = String(s || '').trim(); if (!s) return null;
    var m = /^(\d{1,2}) ([A-Z][a-z]+) (\d{4})$/.exec(s);
    if (m && MONTHS.indexOf(m[2]) >= 0) return { y: +m[3], m: MONTHS.indexOf(m[2]), d: +m[1], day: true };
    if (/^(bef|aft|after|before|by)\b/i.test(s)) return { bound: true };
    // 06 F-cf-a: an estimate can carry a day and month ("c. 24 February 1600", "c. September 1863")
    m = /^(?:c\.|ca\.?|abt\.?|about|circa|est\.?)\s*(?:(\d{1,2}) )?(?:([A-Z][a-z]+) )?(\d{4})/i.exec(s);
    if (m) { var mo = m[2] ? MONTHS.indexOf(m[2]) : -1; return { y: +m[3], m: mo >= 0 ? mo : null, d: mo >= 0 && m[1] ? +m[1] : null, approx: true }; }
    m = /^(?:([A-Z][a-z]+) )?(\d{4})$/.exec(s); if (m) { var mo2 = m[1] ? MONTHS.indexOf(m[1]) : -1; return { y: +m[2], m: mo2 >= 0 ? mo2 : null, d: null, approx: true }; }
    return null;
  }
  function kind(p) { return (window.FF_BIRTH_KIND || {})[p.pid] || ''; }
  function age(p) {
    if (!p || p.private || (window.FF_AGE_NONE || {})[p.pid]) return '';
    var note = (window.FF_AGE_NOTE || {})[p.pid]; if (note) return note;
    var b = parse(p.birthDate), d = parse(p.deathDate);
    if (!b || !d || b.bound || d.bound) return '';
    var n = d.y - b.y;
    // 06 F-cf-b: compare months (and days) whenever both dates have them
    if (b.m != null && d.m != null) { if (d.m < b.m || (d.m === b.m && b.d != null && d.d != null && d.d < b.d)) n--; }
    if (n < 0 || n > 120) return '';
    return (b.day && d.day && !kind(p) ? 'age ' : 'about ') + n;
  }
  // military: keep what the evidence supports (run once, before any card is drawn)
  var MIL = window.FF_MILITARY;
  function milKind(m) {
    var unit = String(m.unit || ''), all = unit + ' ' + String(m.conflict || '');
    if (/draft registration/i.test(all)) return 'draft';
    if (/to check|^possible/i.test(unit) || /cited in an? [^)]*application|from a story title/i.test(all)) return 'lead';
    return 'service';
  }
  if (MIL) Object.keys(ANCESTORS).forEach(function (k) {
    var p = ANCESTORS[k]; if (!p || !p.military || !p.military.length) return;
    var v = MIL[p.pid] || {}, st = v.status || '', gone = st === 'lead' && /^(Not matched|Not service)\b/.test(String(v.what || ''));
    // a lead (Halley, 29 Dec: on the card, never coloured) is said as possible service; unmatched records go
    p.military = gone ? [] : p.military.map(function (m) {
      var t = milKind(m);
      if (t !== 'service' || st === 'served') return m;
      var u = String(m.unit || '').replace(/^Not stated\b.*$/i, '').replace(/^(?:Possible:?\s*)?To (?:confirm|check)\b[^.;]*[.;]?\s*/i, '');
      return st === 'lead' ? Object.assign({}, m, { unit: 'Possible' + (u ? ': ' + u : '') }) : null;
    }).filter(Boolean);
  });
  function work(p) {
    var es = (window.FF_WORK || {})[p.pid]; if (!es || !es.length) return '';
    return es.map(function (e) { return e.t + (e.k === 'memory' ? ', as the family remembers' : '') + (e.y ? ' (' + e.y + ')' : ''); }).join('; ');
  }
  // the short line under the name (06 L-cf-c): the recorded jobs in order, "X, then Y", shortened to the first two
  function workShort(p) {
    var es = (window.FF_WORK || {})[p.pid]; if (!es || !es.length) return '';
    var r = es.filter(function (e) { return e.k !== 'memory'; }); if (!r.length) r = es;
    var t = []; r.forEach(function (e) { var g = (e.g && e.g[0]) || e.t; if (t.indexOf(g) < 0) t.push(g); });
    var lo = function (x) { return /^[A-Z][a-z]/.test(x) ? x.charAt(0).toLowerCase() + x.slice(1) : x; };   // 06 L-cf-h
    return t.length > 1 ? t[0] + ', then ' + lo(t[t.length - 1]) : t[0];
  }
  function kids(p) {
    var t = (window.FF_CHILDREN_TOTALS || {})[p.pid];
    if (!t || !t.n) {   // 31 Dec: children found so far, where no record gives the total
      var a = (window.FF_CHILDREN_ATLEAST || {})[p.pid];
      var ml = window.FFPatterns && FFPatterns._t && FFPatterns._t.maybeLiving;   // fail closed for anyone who could be living
      return a && a.n > 0 && !p.private && !(ml && ml(p)) ? 'At least ' + a.n + (a.source ? ' (' + a.source + ')' : '') : '';
    }
    var u = t.unit === 'born' ? t.n + ' born' + (t.living != null ? ', ' + t.living + ' living' : '') : t.n + (t.unit ? ', ' + String(t.unit).replace(/^named in family/, 'named in a family') : '');
    var src = String(t.source || ''), dup = /\d+ born|\d+ children|all living|\d+ living/i.test(src) && t.unit === 'born';
    return u + (src && !dup ? ' (' + src + ')' : src ? ' (' + src.split(':')[0] + ')' : '');
  }
  function heading(p) {
    var name = String(p.name || '').trim(); if (!name || p.private || p.goesBy) return { h: name, sub: '' };
    var known = typeof ffKnownAs === 'function' ? ffKnownAs(p) : '', sur = String(p.surname || '').trim();
    if (!known || !sur) return { h: name, sub: '' };
    var h = known + ' ' + sur;
    return h === name ? { h: name, sub: '' } : { h: h, sub: 'Recorded as ' + name.replace(/\s*["\u201C][^"\u201D]+["\u201D]/, '').replace(/\s*\([^)]*\)/g, '').replace(/\s+/g, ' ').trim() };
  }
  // a birth date that is really a baptism says so (Research, 30 Dec: e.g. "Baptized 20 August 1615")
  function bornWord(p) { return kind(p) === 'baptism' ? 'Baptized' : 'Born'; }
  window.FFFacts = { bornWord: bornWord, age: age, work: work, workShort: workShort, kids: kids, heading: heading, _parse: parse };
})();
