/* Explore patterns (Council review, Halley 19 Dec 2026; Star signs and seven more back by Halley's pick, 20 Dec; Number of children 26 Dec;
   Council's whole-Wheel review 30 Dec 2026, Halley agreed its three picks the same day).
   Branch · Shared names · Birthplaces · Alive in… · Birthdays (Same day, Month, Star signs, Chinese zodiac), plus Children and Work
   only where they compare. Who crossed the ocean (Map), Who lived longest (cards), Served in the military (cards and Timeline),
   One household (Records) and Birth season leave the Wheel: Council fixes 01, 02, 04, 06 and 09.
   Every other colouring stays in the page but leaves the stepper (Council: much of it moves to the Map,
   Discoveries, Timeline or collections). Patterns that pick people keep each person's branch colour and
   add an outline, so a colour never changes meaning. The visitor's Depth is never changed for them; the
   "N older · Show" button offers earlier generations when more matches are further back.
   Loaded before the lens script; tools/wheel_patterns_19dec.py adds the FFPatterns.install() call after
   WHEEL_LENSES is set up. Identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample. */
(function () {
  'use strict';
  // Star signs back, then Halley's picks of 20 Dec 2026 for more conversation starters: Who lived longest, Occupation,
  // Who crossed the ocean, Served in the military (all already in the page), and Birth month, Birth season, Chinese zodiac (new)
  // Council 30 Dec: five on every Wheel, then Children and Work where a fair comparison exists. Birthdays is one pattern with a
  // switch (Same day, Month, Star signs, Chinese zodiac); the switch names Star signs so it is easy to find.
  var ORDER = ['branch', 'names', 'birthplace', 'alive', 'birthday', 'kids', 'work'];
  var BDAY = [['birthday', 'Same day'], ['month', 'Month'], ['signs', 'Star signs'], ['zodiac', 'Chinese zodiac']];
  var GONE = ['crossed', 'age', 'military', 'household', 'season'];
  var BKEYS = BDAY.map(function (x) { return x[0]; });
  function stepKey(k) { return BKEYS.indexOf(k) >= 0 ? 'birthday' : k; }
  var LABEL = { branch: 'Branch', names: 'Shared names', birthplace: 'Birthplaces', alive: 'Alive in\u2026', birthday: 'Birthdays', household: 'One household', age: 'Who lived longest', kids: 'Children', work: 'Work' };
  // colourings from the page that come back as they are (their own key chips); the last band of each is "not known"
  var BACK = ['signs', 'work'];
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var esc = function (x) { return String(x == null ? '' : x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };

  // ---- who may be counted: public people only, and (fail-closed) nobody who could still be living ----
  function pool() {
    var seen = {}, out = [];
    // Halley 31 Dec: with families chosen, a pattern counts only the people the Wheel keeps (faded slices don't count)
    var off = typeof outsideWheelScope === 'function' ? function (p) { return outsideWheelScope(p.ahn, p.branch, p); } : function () { return false; };
    LENS_PEOPLE().forEach(function (p) { if (!p || p.private || seen[p.pid] || off(p)) return; seen[p.pid] = 1; out.push(p); });
    return out;
  }
  function maybeLiving(p) {
    var s = lensSpan(p), b = s[0], d = s[1], cut = new Date().getFullYear() - 110;
    if (d !== null || p.deathDate || (b !== null && b <= cut)) return false;
    // no dates at all: not living when a child (or their child…) on this Wheel was born more than 110 years ago (e.g. colonial wives).
    // A partner's dates prove nothing about this person (06 F-al-a), so only descendants count.
    if (b === null && p.ahn > 1 && typeof ANCESTORS !== 'undefined') {
      var near = [];
      for (var k = Math.floor(p.ahn / 2), j = 0; k > 1 && j < 6; k = Math.floor(k / 2), j++) near.push(ANCESTORS[k]);   // child, grandchild…
      if (near.some(function (q) { if (!q || q.private) return false; var y = lensSpan(q)[0]; return y !== null && y <= cut; })) return false;
    }
    return true;
  }
  function first(p) { var g = String(p.given || '').trim(); return g && typeof ffFirstOf === 'function' ? ffFirstOf(p) : typeof ffFirst === 'function' ? ffFirst(g, p.surname) : g.split(/\s+/)[0] || ''; }   // NAMES-LEAD-31DEC: "Ma. Teresa", never "Ma."
  // Council fix 03: a birthday needs a birth. window.FF_BIRTH_KIND = { pid: 'baptism' | 'estimate' | 'year' | 'month' | 'tree' | 'inferred' }
  // (birth-kind-data.js, from the Research frog) marks dates that are not a recorded birth; those never make a birthday.
  function birthOK(p, lvl) { var k = (window.FF_BIRTH_KIND || {})[p.pid]; return !k || k === 'birth' || (lvl === 'month' && k === 'month'); }
  // an exact day of birth: "10 December 1905"; estimates (c., bef., about) and month-or-year-only dates don't count
  function exactDay(p) {
    if (!birthOK(p, 'day')) return null;
    var m = /^(\d{1,2}) ([A-Z][a-z]+) (\d{4})$/.exec(String(p.birthDate || '').trim());
    if (!m) return null;
    var mo = MONTHS.indexOf(m[2]), d = +m[1];
    return mo < 0 || d < 1 || d > 31 ? null : { m: mo, d: d, y: +m[3] };
  }
  function sourced(p) { return !!(String(p.source || '').trim() || (p.src && p.src.length)); }
  function short(p) { var s = p.birthPlace ? (window.FFPlace ? FFPlace.short(p.birthPlace, p.country) : p.birthPlace) : ''; return String(s || '').trim(); }
  // grouped by today's country ("Czech Republic/Bohemia/Moravia" → Czech Republic); each card keeps the record's own place name
  function country(p) { var c = String(p.country || '').split('/')[0].trim(); return !c || c === 'Unknown' ? '' : c; }
  function region(p) {
    var c = country(p), s = short(p); if (!c) return '';
    if (/United States/.test(c) && s) { var seg = s.split(', ').filter(function (x) { return x && x !== 'United States'; }); return seg.length ? seg[seg.length - 1] : ''; }
    return c;
  }
  function town(p) { var s = short(p), seg = s.split(', '); return seg.length >= 2 && seg[0] ? s.replace(/, United States$/, '') : ''; }
  function years(p) { var s = lensSpan(p); return s[0] !== null ? s[0] : ''; }

  // ---- choices: [{ id, label, ids: {pid: 1}, n }] ----
  function group(fn, min) {
    var by = {};
    pool().forEach(function (p) { var k = fn(p); if (!k) return; (by[k] = by[k] || []).push(p); });
    return Object.keys(by).filter(function (k) { return by[k].length >= (min || 1); }).map(function (k) {
      var ids = {}; by[k].forEach(function (p) { ids[p.pid] = 1; });
      return { id: k, label: k, ids: ids, n: by[k].length, people: by[k] };
    });
  }
  var alpha = function (a, b) { return a.label.localeCompare(b.label); };
  // opens on the choice that lights most people on the Wheel as it is now, then across most branches, then most people
  var biggest = function (list) {
    var score = function (c) {
      var on = c.people.filter(onWheel).length, br = {};
      c.people.forEach(function (p) { try { br[WHEEL_LENSES.find(function (x) { return x.key === 'branch'; }).band(p)] = 1; } catch (e) {} });
      return on * 10000 + Object.keys(br).length * 100 + c.n;
    };
    var best = 0, bs = -1; list.forEach(function (c, i) { var s = score(c); if (s > bs) { bs = s; best = i; } }); return best;
  };

  function namesList() { return group(first, 2).sort(alpha); }
  var LEVELS = [['Country today', country], ['State or country', region], ['Town', town]];
  function placeList(level) { return group(LEVELS[level][1], 1).sort(alpha); }
  function birthdayList() {
    var list = group(function (p) {
      if (maybeLiving(p) || !sourced(p)) return '';
      var x = exactDay(p); return x ? MONTHS[x.m] + ' ' + x.d : '';
    }, 2);
    list.forEach(function (c) { var x = exactDay(c.people[0]); c.ord = x.m * 32 + x.d; c.people.sort(function (a, b) { return exactDay(a).y - exactDay(b).y; }); });
    return list.sort(function (a, b) { return a.ord - b.ord; });
  }
  // One household: only households a keeper or the Research Desk has verified, from window.FF_HOUSEHOLDS =
  // [{ label: '1920 census, Cincinnati', pids: [...], verified: true }]. None are published yet.
  function householdList() {
    var ok = {}; pool().forEach(function (p) { if (!maybeLiving(p)) ok[p.pid] = p; });
    return (window.FF_HOUSEHOLDS || []).filter(function (h) { return h && h.verified === true && h.label; }).map(function (h) {
      var people = (h.pids || []).map(function (id) { return ok[id]; }).filter(Boolean), ids = {};
      people.forEach(function (p) { ids[p.pid] = 1; });
      return { id: h.label, label: h.label, ids: ids, n: people.length, people: people };
    }).filter(function (c) { return c.n >= 2; });
  }

  // ---- Birth month, Birth season, Chinese zodiac: from the birth date as recorded ----
  // A month counts only when the record gives it ("10 December 1905" or "December 1905"); estimates don't. Fail-closed like
  // Same birthday: anyone who could still be living stays in "not known".
  function birthMonth(p) {
    if (maybeLiving(p) || !birthOK(p, 'month')) return null;
    var b = String(p.birthDate || '').trim(), m = /^(?:(\d{1,2}) )?([A-Z][a-z]+) (\d{4})$/.exec(b);
    if (!m) return null;
    var mo = MONTHS.indexOf(m[2]); return mo < 0 ? null : { m: mo, d: m[1] ? +m[1] : null, y: +m[3] };
  }
  // Number of children (Halley, 26 Dec 2026; exact numbers 30 Dec): only the totals a record gives, from
  // window.FF_CHILDREN_TOTALS = { pid: { n, source } } (children-data.js, families the Research frog marked complete).
  // A list of named children is not a total (most hold only the child on this Wheel), so nobody else gets a number.
  // Fail-closed: private people and anyone who could still be living get none.
  function kidCount(p) {
    if (!p || p.private || maybeLiving(p)) return null;
    var t = (window.FF_CHILDREN_TOTALS || {})[p.pid];
    return t && t.n > 0 ? t.n : null;
  }
  // "At least" numbers (31 Dec): children found so far where no record gives the total, window.FF_CHILDREN_ATLEAST
  // = { pid: { n, source } }. They take the same number's colour, striped, and are never shown as a total.
  function kidAtLeast(p) {
    if (!p || p.private || maybeLiving(p) || kidCount(p)) return null;
    var t = (window.FF_CHILDREN_ATLEAST || {})[p.pid];
    return t && t.n > 0 ? t.n : null;
  }
  function kidN(p) { return kidCount(p) || kidAtLeast(p); }
  // exact numbers (Halley, 30 Dec 2026: "should be 1, 2, 3, 4"): one chip per number found on this Wheel, light to dark
  function kidsLens() {
    // only the numbers that occur (06 L-kd-b), light to dark by size
    var seen = {}, max = 0;
    pool().forEach(function (p) { var n = kidN(p); if (n) { seen[n] = 1; if (n > max) max = n; } });
    var nums = Object.keys(seen).map(Number).sort(function (x, y) { return x - y; });
    var mix = function (t) { var a=[0xD6,0xE6,0xF1], b=[0x16,0x3A,0x55]; return '#'+a.map(function(x,i){return ('0'+Math.round(x+(b[i]-x)*t).toString(16)).slice(-2);}).join(''); };
    var bands = nums.map(function (n) { return [n + (n === 1 ? ' child' : ' children'), mix(max > 1 ? (n - 1) / (max - 1) : 1)]; });
    bands.push(['Not counted yet', LENS_BLANK]);
    return { key: 'kids', label: LABEL.kids, note: 'How many children each couple had, where a record gives the whole family.',
      bands: bands, band: function (p) { var n = kidN(p), i = n === null ? -1 : nums.indexOf(n); return i < 0 ? nums.length : i; } };   // 06 F-wh-a: a size outside the chosen families has no chip
  }
  var ANIMALS = ['Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake', 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig'];
  function newLenses() {
    var monthCols = ['#5E7FA8', '#7D93B8', '#7FA36A', '#5E9A5A', '#9CBF5E', '#E3B94A', '#E09A3E', '#C97A3A', '#B5604A', '#9A5A3A', '#7A5A4A', '#3F5F8A'];
    var zCols = ['#8C5A2B', '#6E8B3D', '#C8553D', '#E3C55A', '#3B6FA0', '#4F7A4A', '#A63A2A', '#CDAE3C', '#E07B39', '#B5544A', '#5E4E90', '#6FA3C7'];
    return [
      kidsLens(),
      { key: 'month', label: 'Birth month', note: 'The month each ancestor was born, where the record gives it.',
        bands: MONTHS.map(function (n, i) { return [n, monthCols[i]]; }).concat([['Month not on record', LENS_BLANK]]),
        band: function (p) { var x = birthMonth(p); return x ? x.m : 12; } },
      // Lunar New Year falls between 21 January and 20 February, so a birth in that window (or "January 1880" without a day)
      // is "Near the Lunar New Year" rather than a guess
      { key: 'zodiac', label: 'Chinese zodiac', note: 'The animal of the Chinese year each ancestor was born in. Births near the Lunar New Year, which moves between 21 January and 20 February, are shown on their own.',
        bands: ANIMALS.map(function (n, i) { return ['Year of the ' + n, zCols[i]]; }).concat([['Near the Lunar New Year', '#B9B2A6'], ['Birth month not on record', LENS_BLANK]]),
        band: function (p) {
          var x = birthMonth(p); if (!x) return 13;
          var y = x.y;
          if (x.m === 0) { if (x.d === null || x.d >= 21) return 12; y -= 1; }
          else if (x.m === 1) { if (x.d === null || x.d <= 20) return 12; }
          return (((y - 4) % 12) + 12) % 12;
        } }
    ];
  }

  // ---- Work (Council fix 07, Halley's pick B): reviewed, dated entries from window.FF_WORK (work-data.js) ----
  // One choice per trade name; a person can sit under several. What the family remembers is its own choice, never a
  // recorded trade. Fail-closed: anyone who could still be living is left out.
  var MEM = ' (remembered)';
  function workList() {
    var by = {}, W = window.FF_WORK || {};
    pool().forEach(function (p) {
      if (maybeLiving(p)) return;
      (W[p.pid] || []).forEach(function (e) {
        (e.g || [e.t]).forEach(function (g) {
          var id = g + (e.k === 'memory' ? MEM : ''), c = by[id] || (by[id] = { id: id, label: id, ids: {}, n: 0, people: [], ent: {}, mem: e.k === 'memory' });
          if (c.ids[p.pid]) return; c.ids[p.pid] = 1; c.n++; c.people.push(p); c.ent[p.pid] = e;
        });
      });
    });
    return Object.keys(by).map(function (k) { var c = by[k]; c.people.sort(function (a, b) { return (lensSpan(a)[0] || 0) - (lensSpan(b)[0] || 0); }); return c; }).sort(alpha);
  }

  // ---- the pattern objects ----
  var PICK = {
    names: { list: namesList, what: 'name', open: biggest },
    birthplace: { list: function (l) { return placeList(l.level); }, what: 'place', open: biggest, levels: true },
    birthday: { list: birthdayList, what: 'birthday', open: biggest },
    household: { list: householdList, what: 'household', open: function () { return 0; } },
    work: { list: workList, what: 'trade', open: biggest }
  };
  function current(l) { return l.ffList && l.ffList[l.ffAt]; }
  // only choices with people on this Wheel as it is centred now (C7 L-wp-b: no "0 people" choices)
  var NEED = { names: 2, birthday: 2, household: 2, birthplace: 1, work: 1 };
  function onThis(l) {
    return PICK[l.key].list(l).map(function (c) {
      var ps = c.people.filter(function (p) { return lensRing(p) !== null; }), ids = {};
      ps.forEach(function (p) { ids[p.pid] = 1; });
      return { id: c.id, label: c.label, ids: ids, n: ps.length, people: ps, ord: c.ord, ent: c.ent, mem: c.mem };
    }).filter(function (c) { return c.n >= NEED[l.key]; });
  }
  function refresh(l, keep) {
    var was = keep && current(l) ? current(l).id : null;
    l.ffList = onThis(l);
    var i = was ? l.ffList.findIndex(function (c) { return c.id === was; }) : -1;
    l.ffAt = i >= 0 ? i : (l.ffList.length ? PICK[l.key].open(l.ffList) : 0);
  }
  function makePick(key, base) {
    var l = base || { key: key };
    l.key = key; l.group = 'patterns'; l.hidden = false; l.ffPat = 'pick'; l.label = LABEL[key];
    l.litBands = [0]; l.quiet = 1; delete l.names; delete l.sets; delete l.year; delete l.dyn; delete l.sparse;
    l.bands = [['Picked', '#2a1a2c'], ['Others', '#F6F3EC']];
    l.band = function (p) { var c = current(l); return c && p && c.ids[p.pid] ? 0 : 1; };
    if (key === 'birthplace') l.level = 1;
    refresh(l);
    return l;
  }

  function branchFill(p) {
    var bl = WHEEL_LENSES.find(function (x) { return x.key === 'branch'; });
    try { var b = bl.bands[bl.band(p)]; if (b) return b[1]; } catch (e) {}
    return '#8F877B';
  }

  function install() {
    if (typeof WHEEL_LENSES === 'undefined' || window.FFPatterns.done) return;
    window.FFPatterns.done = true;
    // everything not in the six leaves the stepper (still reachable by old links such as ?colour=recent)
    WHEEL_LENSES.forEach(function (l) { if (ORDER.indexOf(l.key) < 0) l.hidden = true; });
    var names = WHEEL_LENSES.find(function (l) { return l.key === 'names'; });
    makePick('names', names || (WHEEL_LENSES.push({ key: 'names' }), WHEEL_LENSES[WHEEL_LENSES.length - 1]));
    ['birthplace', 'birthday', 'household'].concat(window.FF_WORK ? ['work'] : []).forEach(function (k) {
      var old = WHEEL_LENSES.find(function (l) { return l.key === k; });
      if (!old) { old = { key: k }; WHEEL_LENSES.push(old); }
      makePick(k, old);
    });
    newLenses().forEach(function (n) { if (!WHEEL_LENSES.some(function (l) { return l.key === n.key; })) { n.group = 'patterns'; WHEEL_LENSES.push(n); } });
    WHEEL_LENSES.forEach(function (l) {
      if (BKEYS.indexOf(l.key) >= 0) { l.hidden = false; l.label = LABEL.birthday; l.group = 'patterns'; }
      if (l.key === 'kids' || l.key === 'work') { l.hidden = false; l.label = LABEL[l.key]; }
    });
    // 06 L-p7-a: fail-closed like the new patterns: anyone who could still be living stays in "not known".
    // Star signs (Council fix 03): a sign needs a recorded day of birth, so a year-only entry such as "1696" gets none.
    WHEEL_LENSES.forEach(function (l) {
      if (l.key !== 'signs') return;
      var inner = l.band; l.band = function (p) { return p && (maybeLiving(p) || (l.key === 'signs' && !exactDay(p))) ? l.bands.length - 1 : inner.apply(this, arguments); };
    });
    var alive = WHEEL_LENSES.find(function (l) { return l.key === 'alive'; });
    if (alive) { alive.label = LABEL.alive; alive.ffPat = 'alive'; alive.group = 'patterns'; alive.hidden = false; alive.litBands = [0]; }
    // a pattern is offered only while someone on the Wheel, as it is centred and filtered now, fits it
    // (C7 L-hh-b: a saved family filter re-centres the Wheel after this runs, so this is asked each time)
    function has(l) {
      if (!l) return false;
      // Children (Council fix 06, Halley's pick B): only when two different documented family sizes can be compared
      if (l.key === 'kids') { var ns = {}; pool().forEach(function (p) { var n = kidN(p); if (n && lensRing(p) !== null) ns[n] = 1; }); return Object.keys(ns).length >= 2; }
      // Work (fix 07): only from reviewed, dated entries (work-data.js); the old occupation buckets are not offered
      if (l.key === 'work') {
        if (!window.FF_WORK) return false;
        // a comparison needs two people with work on this Wheel
        var who = {}; onThis(l).forEach(function (c) { c.people.forEach(function (p) { who[p.pid] = 1; }); });
        return Object.keys(who).length >= 2;
      }
      if (l.ffPat !== 'pick') {
        if (l.ffPat || l.year || !l.bands || !l.bands.length) return true;
        // a colouring with its own key: someone on the Wheel now must be in a band other than the last ("not known")
        var none = l.bands.length - 1;
        return pool().some(function (p) { return lensRing(p) !== null && l.band(p) !== none; });
      }
      if (l.key !== 'birthplace') return onThis(l).length > 0;
      return [0, 1, 2].some(function (i) { var was = l.level; l.level = i; var n = onThis(l).length; l.level = was; return n > 0; });
    }
    var lensBy = function (k) { return WHEEL_LENSES.find(function (x) { return x.key === k; }); };
    var bdayHas = function () { return BDAY.filter(function (x) { var l = lensBy(x[0]); return l && has(l); }); };
    function syncMenu() {
      var ok = {}; lensOptions().forEach(function (o) { ok[o.v] = 1; });
      document.querySelectorAll('#lens-panel [data-v]').forEach(function (b) { b.hidden = !ok[b.dataset.v]; });
    }
    // the menu's ‹ › keep the list they were built with, so step over the live list instead
    document.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('#lens-prev, #lens-next'); if (!b) return;
      e.stopImmediatePropagation(); e.preventDefault();
      var opts = lensOptions(), i = opts.findIndex(function (o) { return o.v === stepKey(lensCurrent()); }), d = b.id === 'lens-next' ? 1 : -1;
      if (i < 0) i = d > 0 ? -1 : 0;
      setColour(opts[(i + d + opts.length) % opts.length].v);
    }, true);

    // the stepper: the six, in the Council's order
    window.lensOptions = function () {
      var out = [];
      ORDER.forEach(function (k) {
        if (k === 'branch') { out.push({ v: 'branch', label: LABEL.branch, group: 'Explore patterns', sw: Object.values(BRANCHES).map(function (b) { return b.color; }) }); return; }
        if (k === 'birthday') { if (bdayHas().length || stepKey(lensCurrent()) === 'birthday') out.push({ v: 'birthday', label: LABEL.birthday, group: 'Explore patterns', sw: Object.values(BRANCHES).map(function (b) { return b.color; }) }); return; }
        var l = WHEEL_LENSES.find(function (x) { return x.key === k; });
        if (l && !l.hidden && (has(l) || k === lensCurrent())) out.push({ v: k, label: l.label, group: 'Explore patterns', sw: Object.values(BRANCHES).map(function (b) { return b.color; }) });
      });
      return out;
    };

    // Birthdays: the menu and stepper hold one entry; the switch above the key picks Same day, Month, Star signs or Chinese zodiac.
    // Opening Birthdays starts on the first of those with people on this Wheel.
    var innerSet = setColour;
    window.setColour = function (v) {
      // patterns that left the Wheel (Council 30 Dec) stay closed, even from an old link: their claims were not supported
      if (GONE.indexOf(v) >= 0) v = 'branch';
      if (v === 'birthday') { var ok = bdayHas(); if (ok.length && !ok.some(function (x) { return x[0] === 'birthday'; })) v = ok[0][0]; }
      return innerSet.call(this, v);
    };
    var innerPaint = lensMenuPaint;
    window.lensMenuPaint = function () {
      var cur = stepKey(lensCurrent()), o = lensOptions().find(function (x) { return x.v === cur; });
      var b = document.getElementById('lens-btn'); if (b && o) b.firstElementChild.textContent = o.label;
      document.querySelectorAll('#lens-panel [data-v]').forEach(function (x) { x.classList.toggle('on', x.dataset.v === cur); });
    };
    function bdaySwitch() {
      var row = document.getElementById('wh-lens-row'), kr = row && row.parentNode, el = document.getElementById('ffp-bday');
      var cur = lensCurrent(), on = BKEYS.indexOf(cur) >= 0;
      if (!on) { if (el) el.hidden = true; return; }
      if (!el && kr && kr.parentNode) { el = document.createElement('div'); el.id = 'ffp-bday'; el.setAttribute('role', 'group'); el.setAttribute('aria-label', 'Birthdays: show by'); }
      var pk = row && row.querySelector('.ffp-pick');
      if (el && pk) { if (pk.nextSibling !== el) pk.after(el); }
      else if (el && kr && kr.parentNode && el.nextSibling !== kr) kr.parentNode.insertBefore(el, kr);
      if (!el) return;
      var ok = bdayHas(); if (!ok.some(function (x) { return x[0] === cur; })) ok = ok.concat(BDAY.filter(function (x) { return x[0] === cur; }));
      ok = BDAY.filter(function (x) { return ok.indexOf(x) >= 0; });
      el.hidden = false;
      el.innerHTML = ok.map(function (x) { return '<button type="button" data-bd="' + x[0] + '" aria-pressed="' + (x[0] === cur) + '" class="' + (x[0] === cur ? 'on' : '') + '">' + x[1] + '</button>'; }).join('');
      el.querySelectorAll('[data-bd]').forEach(function (b) { b.addEventListener('click', function () {
        if (b.dataset.bd === lensCurrent()) return;
        setColour(b.dataset.bd);
        // 06 F-cw-a: the switch is redrawn, so keep focus on the view just chosen
        var again = document.querySelector('#ffp-bday [data-bd="' + b.dataset.bd + '"]'); if (again) again.focus();
      }); });
    }

    // colours: a picked person keeps their branch colour; everyone else goes pale
    var innerFill = lensFill;
    window.lensFill = function (p) {
      var l = lensOf(); if (!l || !l.ffPat) return innerFill.apply(this, arguments);
      if (!p || p.private) return LENS_BLANK;
      return l.band(p) === 0 ? branchFill(p) : LENS_DIM;
    };

    // Depth stays where the visitor put it; the key's "N older · Show" button offers earlier generations
    window.lensDepthFix = function () { if (lensOf()) lensCounts(); };

    // the contextual row under the stepper
    var innerKey = lensKey;
    window.lensKey = function () {
      var l = lensOf(), out;
      var row0 = document.getElementById('wh-lens-row'); if (row0) row0.classList.remove('ffp-row');
      if (!l || !l.ffPat) return innerKey.apply(this, arguments);
      if (l.ffPat === 'alive') {
        out = innerKey.apply(this, arguments);
        var r = document.getElementById('wh-lens-row');
        r.classList.add('ffp-row');
        r.querySelectorAll('.lens-chip').forEach(function (c) { c.remove(); });
        var d = document.createElement('span'); d.id = 'ffp-desc'; d.className = 'ffp-desc'; d.setAttribute('aria-live', 'polite'); r.appendChild(d);
        describe(); return out;
      }
      var row = document.getElementById('wh-lens-row');
      if (!row) { innerKey.apply(this, arguments); row = document.getElementById('wh-lens-row'); }
      row.style.display = ''; row.title = ''; row.classList.add('ffp-row');
      refresh(l, true);
      var P = PICK[l.key], list = l.ffList, html = '';
      if (!list.length) { row.innerHTML = '<span id="ffp-desc" class="ffp-desc ffp-empty" aria-live="polite">No one on this Wheel for this pattern.</span>'; lensCounts(); return; }
      // Halley 31 Dec: the picker is always first, at the far left; a switch comes after it
      var lv = P.levels ? '<span class="lens-sets ffp-lv" role="group" aria-label="Show by">' + LEVELS.map(function (x, i) { return '<button type="button" data-lv="' + i + '" aria-pressed="' + (i === l.level) + '" class="' + (i === l.level ? 'on' : '') + '">' + x[0] + '</button>'; }).join('') + '</span>' : '';
      html += '<span class="ffp-pick" role="group" aria-label="Choose a ' + P.what + '">' +
        '<button type="button" class="ffp-arr" data-d="-1" aria-label="Previous ' + P.what + '" title="Previous ' + P.what + '">&lsaquo;</button>' +
        '<select id="ffp-sel" aria-label="' + esc(l.label) + ': choose a ' + P.what + '">' + list.map(function (c, i) { return '<option value="' + i + '"' + (i === l.ffAt ? ' selected' : '') + '>' + esc(c.label) + ' (' + c.n + ')</option>'; }).join('') + '</select>' +
        '<button type="button" class="ffp-arr" data-d="1" aria-label="Next ' + P.what + '" title="Next ' + P.what + '">&rsaquo;</button></span>' + lv +
        '<span id="ffp-desc" class="ffp-desc" aria-live="polite"></span>';
      row.innerHTML = html;
      var go = function (i) { l.ffAt = (i + list.length) % list.length; var s = document.getElementById('ffp-sel'); if (s) s.value = String(l.ffAt); renderChart(); lensCounts(); describe(); };
      row.querySelectorAll('.ffp-arr').forEach(function (b) { b.addEventListener('click', function () { if (list.length) go(l.ffAt + +b.dataset.d); }); });
      var sel = document.getElementById('ffp-sel'); if (sel) sel.addEventListener('change', function () { go(+sel.value); });
      row.querySelectorAll('[data-lv]').forEach(function (b) { b.addEventListener('click', function () { l.level = +b.dataset.lv; l.ffList = null; refresh(l); lensKey(); renderChart(); }); });
      lensCounts(); describe();
    };

    var keyNow = window.lensKey;
    window.lensKey = function () {
      var o = keyNow.apply(this, arguments), r = document.getElementById('wh-lens-row'), l = lensOf();
      if (r) r.setAttribute('data-ffp', l ? l.key : '');
      bdaySwitch(); playButton(); depthFit(); setTimeout(stripFit, 0); return o;
    };

    // ---- Council fix 10: the control bar on phones and keyboard ----
    // Play says Pause while it plays; with Less motion (or the system's reduced motion) it steps 5 years per press instead of
    // animating. Escape on the pattern menu puts focus back on its button.
    var calm = function () { return document.documentElement.classList.contains('ff-calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); };
    // Halley 31 Dec: "no reason the Depth navigation can't be longer". The Depth box is as wide as its longest setting
    // ("All 15 generations") and never narrower than the pattern box, so nothing is cut and its arrows never move.
    function depthFit() {
      var sel = document.getElementById('gen-select'), box = sel && sel.closest('.whb-box'), lb = document.getElementById('lens-btn');
      if (!box) return;
      box.style.removeProperty('width');
      if (window.innerWidth <= 640) return;   // phones: the box already takes the full width
      var cs = getComputedStyle(sel), c = depthFit.c || (depthFit.c = document.createElement('canvas').getContext('2d')), w = 0;
      c.font = cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
      [].forEach.call(sel.options, function (o) { w = Math.max(w, c.measureText(o.text).width); });
      var need = Math.ceil(w + (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0) + 12);
      var base = lb ? lb.getBoundingClientRect().width : 0;
      box.style.setProperty('width', Math.max(need, Math.round(base)) + 'px', 'important');
    }
    window.addEventListener('resize', function () { clearTimeout(depthFit.t); depthFit.t = setTimeout(depthFit, 120); });
    // Halley 31 Dec: only Explore patterns and Depth on the top row. The "N older · Show" button has one reserved place at the end
    // of the pattern row, after the picker and its switches (on a phone too), and never inside a scrolling strip of chips.
    function moreSpot() {
      var r2 = document.getElementById('wh-row2'); if (!r2) return null;
      var h = document.getElementById('ffp-more');
      if (!h) {
        h = document.createElement('div'); h.id = 'ffp-more';
        // 06 F-ws-a: a switch that takes keyboard focus is scrolled fully into its strip, never left under the "older" button
        h.addEventListener('focusin', function (e) {
          var b = e.target, st = b && b.closest && b.closest('#ffp-bday, .ffp-lv'); if (!st || st.parentNode !== h) return;
          var r = b.getBoundingClientRect(), sr = st.getBoundingClientRect();
          if (r.left < sr.left) st.scrollLeft -= sr.left - r.left + 4;
          else if (r.right > sr.right) st.scrollLeft += Math.min(r.right - sr.right + 4, r.left - sr.left);
          stripFade(st);
        });
        h.addEventListener('scroll', function (e) { if (e.target !== h) stripFade(e.target); }, true);
      }
      // Halley 31 Dec (rule exception, "beside the picker"): on computers the button sits straight after the name picker, before
      // any switch, so it has two places only: right after the picker when there is one, the far right when there isn't.
      var pk = window.innerWidth > 640 && document.querySelector('#wh-lens-row > .ffp-pick');
      if (pk) { if (pk.nextSibling !== h) pk.after(h); }
      else if (h.parentNode !== r2 || h.nextSibling) r2.appendChild(h);
      return h;
    }
    // Phones (Halley 31 Dec, the Wheel must not move): the pattern row is two lines of one fixed height. Line 1 is the picker,
    // the year slider or the colour chips; line 2 is a strip with the switches (Same day/Month/…, Country/State/Town) and then
    // the "older" button. Both lines are reserved even when empty.
    function phoneSwitches() {
      var h = moreSpot(); if (!h) return;
      var l = lensOf(), cur = l ? l.key : '';
      // a place switch moved here belongs to the pattern that made it: drop it once the pattern or its row is redrawn
      [].forEach.call(h.querySelectorAll('.ffp-lv'), function (x) { if (x.dataset.pat !== cur || document.querySelector('#wh-lens-row .ffp-lv')) x.remove(); });
      var phone = window.innerWidth <= 640, sw = document.querySelector('#wh-bar #ffp-bday, #wh-bar #wh-lens-row .ffp-lv');
      if (phone) {
        if (sw && sw.parentNode !== h) {
          if (sw.classList.contains('ffp-lv')) {
            sw.dataset.pat = cur;
            [].forEach.call(sw.querySelectorAll('button'), function (x) { var t = x.textContent, sh = { 'Country today': 'Country', 'State or country': 'State' }[t]; if (sh) { x.setAttribute('aria-label', t); x.textContent = sh; } });
          }
          h.insertBefore(sw, h.firstChild);
        }
      }
      else if (sw && sw.parentNode === h) {
        if (sw.id === 'ffp-bday') { var pk = document.querySelector('#wh-lens-row .ffp-pick'), kr = document.querySelector('#wh-keys .ff-keyrow'); if (pk) pk.after(sw); else if (kr) kr.parentNode.insertBefore(sw, kr); }
        else { var pk2 = document.querySelector('#wh-lens-row .ffp-pick'); if (pk2) pk2.after(sw); }
      }
    }
    // Halley 31 Dec ("the More on the far right doesn't need to be there"): a row of choices shows its scroll arrows only when
    // there is more to scroll to; when every choice fits, the arrows are gone and the first choice starts at the left edge.
    function stripFit() {
      [['#ff-branch-note', '.ff-bp-row'], ['#wh-bar .ff-keyrow', '#wh-lens-row']].forEach(function (q) {
        var box = document.querySelector(q[0]), row = box && box.querySelector(q[1]); if (!box || !row || !box.offsetParent) return;
        box.classList.add('ffp-fits');
        if (row.scrollWidth > row.clientWidth + 1) box.classList.remove('ffp-fits');
      });
    }
    // 06 L-ws-b: when the switches run past the edge, they fade out there, so it shows there is more to swipe to
    function stripFade(st) {
      if (!st) return;
      var more = st.scrollLeft + st.clientWidth < st.scrollWidth - 2, less = st.scrollLeft > 2;
      st.classList.toggle('ffp-fade-r', more); st.classList.toggle('ffp-fade-l', less);
    }
    function placeMore() {
      phoneSwitches(); stripFit();
      var st0 = document.querySelector('#ffp-more > #ffp-bday, #ffp-more > .ffp-lv'); if (st0) setTimeout(function () { stripFade(st0); }, 0);
      var h = moreSpot(), b = document.querySelector('#wh-bar .a11y-more'); if (!h) return;
      if (!b || b.parentNode === h) return;
      var n = parseInt(b.textContent, 10), full = b.title || b.textContent.replace(/\s*\u00b7\s*Show\s*$/, '');
      b.classList.remove('ff-more-nav', 'ff-more-row'); b.removeAttribute('style');
      if (n) { b.textContent = n + ' older \u00b7 Show'; b.title = full; b.setAttribute('aria-label', full + '. Show them'); }
      h.appendChild(b);
    }
    var barObs = new MutationObserver(function () { placeMore(); });
    window.addEventListener('resize', function () { clearTimeout(placeMore.t); placeMore.t = setTimeout(placeMore, 130); });
    var watchBar = function () { var bar = document.getElementById('wh-bar'); if (bar) { moreSpot(); barObs.observe(bar, { childList: true, subtree: true }); placeMore(); } };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watchBar); else watchBar();
    new MutationObserver(function () { setTimeout(depthFit, 60); }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    setTimeout(depthFit, 400);

    function playButton() {
      var b = document.getElementById('lens-play'); if (!b || b.dataset.ffp) return;
      b.dataset.ffp = '1';
      var paint = function () {
        if (calm()) { if (b.textContent !== '+5') b.textContent = '+5'; b.setAttribute('aria-label', 'Forward 5 years'); b.title = 'Forward 5 years'; b.removeAttribute('aria-pressed'); return; }
        var on = /\u275A/.test(b.textContent); b.setAttribute('aria-label', on ? 'Pause' : 'Play'); b.title = on ? 'Pause' : 'Play'; b.setAttribute('aria-pressed', String(on));
      };
      if (window.MutationObserver) new MutationObserver(paint).observe(b, { childList: true, characterData: true, subtree: true });   // paint only writes text when it differs, so this settles
      // 06 L-ct-a: Less motion can be switched on after the Wheel loads, so repaint when it changes and before each press
      if (window.MutationObserver) new MutationObserver(paint).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
      b.addEventListener('click', function (e) {
        paint();
        if (!calm()) return;
        e.stopImmediatePropagation(); e.preventDefault();
        var sl = document.getElementById('lens-year'); if (!sl) return;
        var y = +state.lensYear + 5; if (y > +sl.max) y = +sl.min;
        lensSetYear(y);
      }, true);
      paint();
    }
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      var panel = document.getElementById('lens-panel'), btn = document.getElementById('lens-btn');
      if (panel && !panel.hidden && btn) setTimeout(function () { btn.focus(); }, 0);
    }, true);

    // Alive in…: tapping someone jumps to the year they were born (who was alive when Grandma was born)
    var innerSel = selectAncestor;
    window.selectAncestor = function (ahn) {
      var out = innerSel.apply(this, arguments), p = ANCESTORS[ahn], l = lensOf();
      if (l && l.ffPat === 'alive' && p && !p.private) {
        var b = lensSpan(p)[0];
        if (b !== null) { l.ffWhen = p.pid; window.FFPatterns.own = true; lensSetYear(b); window.FFPatterns.own = false; }
      }
      return out;
    };
    var innerYear = lensSetYear;
    window.lensSetYear = function () { var l = lensOf(); if (l && !window.FFPatterns.own) l.ffWhen = null; var o = innerYear.apply(this, arguments); setTimeout(describe, 30); return o; };

    // outline every matching slice (the cue that doesn't rely on colour), and keep the words in step
    var innerChart = renderChart;
    window.renderChart = function () { var o = innerChart.apply(this, arguments); outline(); kidsStripes(); describe(); syncMenu(); patternList(); return o; };
    document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('#tree-list-toggle, .tl-toggle, .tl-skip, [data-tl-toggle], #wh-list-btn')) setTimeout(patternList, 0); });
    var tl = document.getElementById('tree-list');
    if (tl && window.MutationObserver) new MutationObserver(function () { setTimeout(patternList, 0); }).observe(tl, { attributes: true, attributeFilter: ['hidden'] });
    else document.addEventListener('click', function () { setTimeout(patternList, 0); });

    var css = document.createElement('style');
    css.id = 'ffp-css';
    css.textContent =
      'html body #wh-bar #wh-lens-row.ffp-row{height:auto!important;min-height:44px;flex-wrap:wrap!important;row-gap:4px;overflow:visible!important;-webkit-mask-image:none;mask-image:none}' +
      '#wh-lens-row.ffp-row .ffp-pick{display:inline-flex;align-items:stretch;flex:none}' +
      '#ffp-listpick{margin:8px 0 14px;padding:10px 12px;border:2px solid #2a1a2c;border-radius:10px;background:#fff}' +
      '#ffp-listpick .ffp-lh{margin:0;font:600 17px/1.3 Inter,system-ui,sans-serif;color:#2a1a2c}#ffp-listpick .ffp-ln{margin:2px 0 6px;font:400 15px/1.35 Inter,system-ui,sans-serif;color:#3A423E}' +
      '#ffp-listpick .ffp-lg{margin:8px 0 2px;font:600 15px/1.3 Inter,system-ui,sans-serif;color:#2a1a2c}#ffp-listpick .tl-p{min-height:44px}' +
      // 44 px targets at every width and text size (Council fix 10)
      'html body #wh-bar #gen-select{min-height:44px!important}' +
      'html body #wh-bar #lens-year{height:44px!important;min-height:44px;margin-top:0;margin-bottom:0;background:transparent;cursor:pointer}' +
      'html body #wh-bar #lens-play{min-width:44px!important;min-height:44px!important}' +
      // Halley 31 Dec "new layout needed": the Birthdays switch shares the choice row instead of taking a row of its own
      'html body:not(#ff-x):not(#ff-y):not(#ff-z) #wh-bar .whb-box > label{transform:translateY(-4px)}html body:not(#ff-x):not(#ff-y):not(#ff-z) #wh-bar .whb-box > #gen-select{width:100%!important}' +
      // Halley 31 Dec ("i hate this", "bad", "why is any of this here?"): one steady layout for every pattern. Top row =
      // Explore patterns + Depth; below it, after a gap, one row of the same height that starts at the same edge, kept
      // even when a pattern has nothing to choose, so the Wheel never moves. Switches, picker and arrows share one look.
      // The sentence after the picker is for screen readers only; the Wheel shows the rest, "Show as a list" names everyone.
      '@media (min-width:641px){html body #wh-bar > #wh-row2{margin-top:8px!important;min-height:52px;box-sizing:border-box}}' +
      'html body #wh-bar > #wh-row2 > #wh-keys{flex:1 1 auto;min-width:0}' +
      'html body:not(#ff-x):not(#ff-y) #wh-bar .ffp-fits > .ff-bp-arr, html body:not(#ff-x):not(#ff-y) #wh-bar .ffp-fits > .ff-key-arr{display:none!important}' +
      'html body #wh-bar > #wh-row2 > #ffp-more{flex:0 0 auto;display:flex;align-items:center;justify-content:flex-end;margin-left:auto}' +
      '@media (min-width:641px){html body #wh-bar > #wh-row2 > #ffp-more{width:172px;padding-left:8px;box-sizing:border-box}}' +
      // the button's place right after the picker keeps a fixed 172px, so a switch after it never shifts with the count's width
      '@media (min-width:641px){html body #wh-bar #wh-lens-row > #ffp-more{flex:0 0 172px;width:172px;display:flex;align-items:center;justify-content:flex-start;margin:0 0 0 12px;box-sizing:border-box}' +
        'html body:not(#ff-x):not(#ff-y) #wh-bar #wh-lens-row > #ffp-more .a11y-more{margin:0!important}}' +
      '@media (max-width:640px){html body #wh-bar > #wh-row2{flex-wrap:wrap!important;align-content:flex-start;box-sizing:border-box;height:auto!important}' +
        'html body #wh-bar > #wh-row2 > #wh-keys{flex:1 0 100%;min-height:46px;max-width:100%}' +
        'html body #wh-bar > #wh-row2 > #ffp-more{flex:1 0 100%;justify-content:flex-start;margin:6px 0 0;min-height:46px;gap:6px;flex-wrap:nowrap;overflow:hidden}' +
        'html body #wh-bar #ffp-more > #ffp-bday, html body #wh-bar #ffp-more > .ffp-lv{display:flex!important;flex:1 1 auto!important;min-width:0!important;flex-wrap:nowrap!important;gap:6px;margin:0!important;width:auto!important;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;padding:0!important;border:0!important;background:none!important;box-shadow:none!important}' +
        'html body #wh-bar #ffp-more > #ffp-bday[hidden]{display:none!important}' +
        'html body #wh-bar #ffp-more > .ffp-fade-r{-webkit-mask-image:linear-gradient(to right,#000 calc(100% - 28px),transparent);mask-image:linear-gradient(to right,#000 calc(100% - 28px),transparent)}' +
        'html body #wh-bar #ffp-more > .ffp-fade-l{-webkit-mask-image:linear-gradient(to left,#000 calc(100% - 28px),transparent);mask-image:linear-gradient(to left,#000 calc(100% - 28px),transparent)}' +
        'html body #wh-bar #ffp-more > .ffp-fade-l.ffp-fade-r{-webkit-mask-image:linear-gradient(to right,transparent,#000 28px,#000 calc(100% - 28px),transparent);mask-image:linear-gradient(to right,transparent,#000 28px,#000 calc(100% - 28px),transparent)}' +
        'html body #wh-bar #ffp-more > #ffp-bday::-webkit-scrollbar, html body #wh-bar #ffp-more > .ffp-lv::-webkit-scrollbar{display:none}' +
        'html body:not(#ff-x):not(#ff-y) #wh-bar #ffp-more .a11y-more{min-width:124px!important;margin-left:auto!important;padding:0 12px!important}' +
        'html body:not(#ff-x):not(#ff-y) #wh-bar > #wh-row2:has(.ffp-pick) > #ffp-more .a11y-more{margin-left:0!important}' +
        'html body #wh-bar #ffp-more .ffp-lv button{height:44px;min-width:44px;padding:0 10px;border:1px solid #e4dccf;border-radius:9px;background:#fff;color:#2a1a2c;font:600 15px/1.2 Inter,system-ui,sans-serif;box-shadow:none}' +
        'html body #wh-bar #ffp-more .ffp-lv button.on{background:#F3EFE6;border-color:#2a1a2c}' +
        'html body #wh-bar #ffp-more > #ffp-bday > *, html body #wh-bar #ffp-more > .ffp-lv > *{flex:none!important;width:auto!important;white-space:nowrap}' +
        'html body #wh-bar #wh-lens-row.ffp-row{flex-wrap:nowrap!important}}' +
      '@media (min-width:641px){html body #wh-bar #wh-lens-row.ffp-row, html body #wh-bar > #wh-row2 > #wh-keys:has(#ffp-bday){flex-wrap:nowrap!important;overflow-x:auto;overflow-y:hidden;scrollbar-width:none}}' +
      'html body:not(#ff-x):not(#ff-y) #wh-bar #ffp-more .a11y-more{flex:none;height:44px;min-height:44px;padding:0 14px;border:1px solid #2a1a2c;border-radius:999px;background:#fff;font:600 15px/1 Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer;white-space:nowrap;margin:0;max-width:none;min-width:158px;justify-content:center;text-align:center}' +
      'html body #wh-bar #wh-lens-row.ffp-row > span:has(> #lens-play){margin-left:0!important}' +
      '#wh-lens-row.ffp-row > .ffp-desc:not(.ffp-empty){position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip:rect(0 0 0 0)!important;white-space:nowrap!important;margin:-1px!important;padding:0!important;border:0!important}' +
      'html body #wh-bar #wh-lens-row .ffp-lv{display:inline-flex;gap:4px;padding:0;border:0;background:none;box-shadow:none}' +
      'html body #wh-bar #wh-lens-row .ffp-lv button{height:44px;min-width:44px;padding:0 12px;border:1px solid #e4dccf;border-radius:9px;background:#fff;color:#2a1a2c;font:600 15px/1.2 Inter,system-ui,sans-serif;box-shadow:none}' +
      'html body #wh-bar #wh-lens-row .ffp-lv button.on{background:#F3EFE6;border-color:#2a1a2c;color:#2a1a2c}html body #wh-bar #wh-lens-row .ffp-lv button:focus-visible{outline:3px solid #2a1a2c;outline-offset:2px}' +
      '#ffp-bday{display:inline-flex;flex-wrap:nowrap;gap:4px;margin:0;flex:none}#ffp-bday[hidden]{display:none}' +
      'html body #wh-bar #wh-keys:has(> #ffp-bday:not([hidden])){display:flex;align-items:center;gap:8px}' +
      'html body #wh-bar #wh-keys:has(> #ffp-bday:not([hidden])) > .ff-keyrow{flex:1 1 auto;min-width:0}' +
      // Halley 31 Dec: "5 children 1" read badly; the Children chips name the size only
      '#wh-lens-row[data-ffp="kids"] .lens-chip b,#wh-lens-row[data-ffp="signs"] .lens-chip b,#wh-lens-row[data-ffp="zodiac"] .lens-chip b,#wh-lens-row[data-ffp="month"] .lens-chip b{display:none}' +
      '#ffp-bday button{min-height:44px;min-width:44px;padding:0 12px;border:1px solid #e4dccf;border-radius:9px;background:#fff;color:#2a1a2c;font:600 15px/1.2 Inter,system-ui,sans-serif;cursor:pointer}' +
      '#ffp-bday button.on{background:#F3EFE6;border-color:#2a1a2c}#ffp-bday button:focus-visible{outline:3px solid #2a1a2c;outline-offset:2px}' +
      '#wh-lens-row.ffp-row .ffp-arr{width:44px;height:44px;border:1px solid #e4dccf;background:#fff;color:#2a1a2c;font:600 18px/1 Inter,system-ui,sans-serif;cursor:pointer}' +
      '#wh-lens-row.ffp-row .ffp-arr:first-child{border-radius:9px 0 0 9px}#wh-lens-row.ffp-row .ffp-arr:last-child{border-radius:0 9px 9px 0}' +
      '#wh-lens-row.ffp-row #ffp-sel{box-sizing:border-box;width:210px;height:44px;margin:0 -1px;padding:0 10px;border:1px solid #e4dccf;border-radius:0;background:#fff;font:600 15px/1.2 Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer;text-overflow:ellipsis}' +
      '#wh-lens-row.ffp-row .ffp-arr:hover,#wh-lens-row.ffp-row #ffp-sel:hover{border-color:#2a1a2c;position:relative;z-index:1}' +
      '#wh-lens-row.ffp-row .ffp-lv{flex:none}#wh-lens-row.ffp-row .ffp-lv button{height:44px;padding:0 12px}' +
      'html body #wh-bar #wh-lens-row.ffp-row > .ffp-desc{flex:1 1 220px!important;min-width:0;font:400 15px/1.35 Inter,system-ui,sans-serif;color:#3A423E}' +
      '#wh-lens-row.ffp-row .ffp-desc b{font-weight:600;color:#2a1a2c}' +
      '#wh-lens-row.ffp-row .ffp-desc .ffp-key{display:inline-block;width:14px;height:10px;margin:0 4px 0 2px;border:2px solid #2a1a2c;border-radius:3px;vertical-align:-1px;background:#fff}' +
      '#wh-lens-row.ffp-row .ffp-desc .ffp-key.dash{border-style:dashed;border-color:#6a5f6d}' +
      'html body #wh-bar .ff-keyrow:has(> #wh-lens-row.ffp-row) > .ff-key-arr{display:none!important}' +
      'html body #wh-bar .ff-keyrow:has(> #wh-lens-row.ffp-row){height:auto!important;min-height:46px}' +
      'html body #wh-bar #wh-lens-row.ffp-row .a11y-more{white-space:normal!important;flex:0 1 auto!important;max-width:100%;min-width:0;box-sizing:border-box;height:auto;line-height:1.2;text-align:left}' +
      '#wh-lens-row.ffp-row #lens-play{width:44px!important;height:44px!important;font-size:15px!important}' +
      '.ff-keyrow:has(> #wh-lens-row.ffp-row) > #wh-lens-row{flex:1 1 auto;min-width:0;max-width:100%}' +
      // phones: each control takes the full width; the names are left to the Wheel itself, so the words stay one line
      '@media (max-width:640px){#wh-lens-row.ffp-row{width:100%;box-sizing:border-box}' +
      'html body #wh-bar #wh-keys:has(> #ffp-bday:not([hidden])){flex-wrap:wrap}#ffp-bday{display:flex;flex-wrap:wrap;width:100%}#ffp-bday button{flex:1 1 auto;padding:0 8px}' +
      '#wh-lens-row.ffp-row .ffp-lv{display:flex;width:100%;box-sizing:border-box}#wh-lens-row.ffp-row .ffp-lv button{flex:1 1 0;min-width:0;padding:0 6px;white-space:normal;line-height:1.1}' +
      '#wh-lens-row.ffp-row .ffp-pick{width:100%}#wh-lens-row.ffp-row #ffp-sel{flex:1 1 0;width:auto;min-width:0}' +
      '#wh-lens-row.ffp-row .ffp-desc{flex-basis:100%}#wh-lens-row.ffp-row .ffp-list{display:none}}';
    document.head.appendChild(css);
  }

  function outline() {
    if (!window.d3) return;
    var l = lensOf(), on = l && l.ffPat;
    d3.selectAll('path.wedge-path.ffp-hit').classed('ffp-hit', false)
      .attr('stroke', function () { return this.dataset.ffpS || null; }).attr('stroke-width', function () { return this.dataset.ffpW || null; }).attr('stroke-dasharray', function () { return this.dataset.ffpD || null; })
      .attr('fill', function () { var f = this.getAttribute('fill'); return f === 'url(#ffp-maybe)' && this.dataset.ffpF !== undefined ? (this.dataset.ffpF || null) : f; })
      .each(function () { delete this.dataset.ffpF; });
    if (!on) return;
    d3.selectAll('path.wedge-path').each(function (d) {
      var p = d && d.person; if (!p || p.private) return;
      var i = l.band(p), hit = i === 0, maybe = l.ffPat === 'alive' && i === 3;
      if (!hit && !maybe) return;
      var w = this;
      w.dataset.ffpS = w.getAttribute('stroke') || ''; w.dataset.ffpW = w.getAttribute('stroke-width') || ''; w.dataset.ffpD = w.getAttribute('stroke-dasharray') || '';
      d3.select(w).classed('ffp-hit', true).raise().attr('stroke', hit ? '#2a1a2c' : '#6a5f6d').attr('stroke-width', hit ? 2.5 : 1.5).attr('stroke-dasharray', hit ? null : '3,2.5');
      // Halley 31 Dec: the drawing says "not certain" by itself: ink stripes inside the dashed edge (alive slices take their branch colour, so the stripes stay neutral) (stripes mean
      // "not certain" everywhere on the Wheel)
      if (maybe) { w.dataset.ffpF = w.getAttribute('fill') || ''; w.setAttribute('fill', 'url(#ffp-maybe)'); stripeDef(w, l.bands[0][1]); }
    });
  }

  // Children: an "at least" number is the same colour as that number, in stripes (stripes mean "not certain" on the Wheel),
  // with dark names so they stay readable
  function kidsStripes() {
    if (!window.d3) return;
    var l = lensOf(), on = l && l.key === 'kids' && l.bands;
    d3.selectAll('path.wedge-path').each(function (d) {
      var w = this, p = d && d.person, f = w.getAttribute('fill') || '';
      var al = on && p && kidAtLeast(p), i = al ? l.band(p) : -1;
      if (al && i >= 0 && i < l.bands.length - 1) {
        var id = 'ffp-al-' + i, c = l.bands[i][1];
        if (f.indexOf('url(#ffp-al-') !== 0) w.dataset.ffpAl = f;
        var svg = w.ownerSVGElement, pt = svg && svg.querySelector('#' + id);
        if (svg && (!pt || pt.dataset.c !== c)) {
          if (pt) pt.remove();
          var ns = 'http://www.w3.org/2000/svg', defs = svg.querySelector('defs') || svg.insertBefore(document.createElementNS(ns, 'defs'), svg.firstChild);
          pt = document.createElementNS(ns, 'pattern'); pt.id = id; pt.dataset.c = c; pt.setAttribute('patternUnits', 'userSpaceOnUse');
          pt.setAttribute('width', '9'); pt.setAttribute('height', '9'); pt.setAttribute('patternTransform', 'rotate(45)');
          pt.innerHTML = '<rect width="9" height="9" fill="#F6F3EC"/><rect width="3" height="9" fill="' + c + '"/>';
          defs.appendChild(pt);
        }
        w.setAttribute('fill', 'url(#' + id + ')'); w.classList.add('ffp-al');
        d3.selectAll('g.wedge-label[data-ahn="' + d.ahn + '"] text').each(function () {
          if (this.dataset.ffpAlF === undefined) this.dataset.ffpAlF = this.getAttribute('fill') || '';
          this.setAttribute('fill', '#2a1a2c'); this.style.paintOrder = 'stroke'; this.style.stroke = '#F6F3EC'; this.style.strokeWidth = '3px'; this.style.strokeLinejoin = 'round';
        });
      } else if (f.indexOf('url(#ffp-al-') === 0) {
        w.setAttribute('fill', w.dataset.ffpAl || ''); delete w.dataset.ffpAl; w.classList.remove('ffp-al');
        d3.selectAll('g.wedge-label[data-ahn="' + (d && d.ahn) + '"] text').each(function () {
          if (this.dataset.ffpAlF === undefined) return;
          this.setAttribute('fill', this.dataset.ffpAlF); delete this.dataset.ffpAlF; this.style.paintOrder = this.style.stroke = this.style.strokeWidth = this.style.strokeLinejoin = '';
        });
      } else w.classList.remove('ffp-al');
    });
  }
  function stripeDef(w, c) {
    var svg = w.ownerSVGElement; if (!svg) return;
    var pt = svg.querySelector('#ffp-maybe');
    if (!pt) {
      var ns = 'http://www.w3.org/2000/svg', defs = svg.querySelector('defs') || svg.insertBefore(document.createElementNS(ns, 'defs'), svg.firstChild);
      pt = document.createElementNS(ns, 'pattern'); pt.id = 'ffp-maybe'; pt.setAttribute('patternUnits', 'userSpaceOnUse');
      pt.setAttribute('width', '8'); pt.setAttribute('height', '8'); pt.setAttribute('patternTransform', 'rotate(45)');
      pt.innerHTML = '<rect width="8" height="8" fill="#F6F3EC"/><rect width="3" height="8" fill="#2a1a2c" fill-opacity="0.28"/>';
      defs.appendChild(pt);
    }
  }
  function onWheel(p) { var r = lensRing(p); return r !== null && r <= (typeof shownGen === 'function' ? shownGen() : 99); }
  function describe() {
    var el = document.getElementById('ffp-desc'), l = lensOf(); if (!el || !l || !l.ffPat) return;
    var inWheel = function (p) { return lensRing(p) !== null; };   // after re-centring, people outside the new centre's line don't count
    var list = function (ps) {
      ps = ps.filter(inWheel);
      var shown = ps.filter(onWheel), more = ps.length - shown.length;
      var t = shown.slice(0, 6).map(function (p) { return esc(p.name) + (years(p) ? ' (' + years(p) + ')' : ''); }).join(', ');
      if (shown.length > 6) t += ', and ' + (shown.length - 6) + ' more';
      if (more) t += (t ? '. ' : '') + more + ' further back';
      return t;
    };
    // Work: each person with the trade as their record gives it, and when
    var workWho = function (c) {
      var ps = c.people.filter(inWheel), shown = ps.filter(onWheel), more = ps.length - shown.length;
      var t = shown.slice(0, 6).map(function (p) { var e = c.ent[p.pid] || {}, d = [e.t, e.y].filter(Boolean).join(', '); return esc(p.name) + (d ? ' (' + esc(d) + ')' : ''); }).join('; ');
      if (shown.length > 6) t += '; and ' + (shown.length - 6) + ' more';
      if (more) t += (t ? '. ' : '') + more + ' further back';
      return t;
    };
    var html = '';
    if (l.ffPat === 'alive') {
      var y = state.lensYear, alive = [], maybe = [];
      pool().forEach(function (p) { if (!onWheel(p)) return; var i = l.band(p); if (i === 0) alive.push(p); else if (i === 3) maybe.push(p); });
      var who = l.ffWhen ? pool().find(function (p) { return p.pid === l.ffWhen; }) : null;
      html = '<span class="ffp-key" aria-hidden="true"></span>' + (who ? 'When <b>' + esc(who.name) + '</b> was born in ' + y + ': ' : 'In ' + y + ': ') +
        '<b>' + alive.length + '</b> alive' +
        (maybe.length ? ', <span class="ffp-key dash" aria-hidden="true"></span>' + maybe.length + ' maybe (no death year)' : '') +
        (who ? '' : '. Choose a person to jump to the year they were born.');
    } else {
      var c = current(l);
      if (!c) html = 'No one on this Wheel for this pattern.';
      else {
        var nw = c.people.filter(inWheel).length;
        var lead = l.key === 'names' ? 'Named ' : l.key === 'birthplace' ? 'Born in ' : l.key === 'birthday' ? 'Born on ' : '';
        var lab = l.key === 'work' && c.mem ? c.label.replace(MEM, '') : c.label;
        html = '<span class="ffp-key" aria-hidden="true"></span>' + lead + '<b>' + esc(lab) + '</b>' + (l.key === 'work' && c.mem ? ', as the family remembers' : '') + ': ' + nw + ' ' + (nw === 1 ? 'person' : 'people');   // Halley 31 Dec: no names here; the Wheel shows who, "Show as a list" names them
      }
    }
    if (el.innerHTML !== html) el.innerHTML = html;
    el.title = el.textContent;
  }

  // ---- Council fix 05: "Show as a list" keeps what the pattern picked ----
  // Above the family tree, the list names the distinct people the pattern lights up (one line each, however many places
  // they have on the Wheel), grouped as the key groups them, so the list never loses the discovery the visitor chose.
  function patternList() {
    var sec = document.getElementById('tree-list'), old = document.getElementById('ffp-listpick');
    var l = typeof lensOf === 'function' ? lensOf() : null;
    if (!sec || sec.hidden || !l) { if (old) old.remove(); return; }
    var inWheel = function (p) { return lensRing(p) !== null; };
    var line = function (p, extra) {
      var y = lensSpan(p), yy = y[0] !== null || y[1] !== null ? (y[0] !== null ? y[0] : '') + '\u2013' + (y[1] !== null ? y[1] : '') : '';
      return '<button type="button" class="tl-p" data-ahn="' + p.ahn + '"><span class="tl-n">' + esc(p.name) + '</span> <span class="tl-m">' + esc([yy, extra].filter(Boolean).join(' \u00b7 ')) + '</span></button>';
    };
    var groups = [], title = '';
    if (l.ffPat === 'pick') {
      var c = current(l); if (!c) { if (old) old.remove(); return; }
      var ps = c.people.filter(inWheel);
      title = (LABEL[stepKey(l.key)] || l.label) + ': ' + (l.key === 'work' && c.mem ? c.label.replace(MEM, '') + ', as the family remembers' : c.label);
      groups.push({ h: '', ps: ps, extra: function (p) { var e = c.ent && c.ent[p.pid]; return e ? [e.t, e.y].filter(Boolean).join(', ') : ''; } });
    } else if (l.ffPat === 'alive') {
      var a = [], m = [];
      pool().forEach(function (p) { if (!inWheel(p)) return; var i = l.band(p); if (i === 0) a.push(p); else if (i === 3) m.push(p); });
      title = 'Alive in ' + state.lensYear;
      groups.push({ h: '', ps: a }); if (m.length) groups.push({ h: 'Born by then, death year not on record', ps: m });
    } else if (l.bands && l.bands.length && ORDER.indexOf(stepKey(l.key)) >= 0 && l.key !== 'branch') {
      title = l.label + (BKEYS.indexOf(l.key) >= 0 ? ': ' + BDAY[BKEYS.indexOf(l.key)][1] : '');
      var by = l.bands.map(function () { return []; });
      pool().forEach(function (p) { if (inWheel(p)) { var i = l.band(p); if (by[i]) by[i].push(p); } });
      var ex = l.key === 'kids' ? function (p) { var n = kidAtLeast(p); return n ? 'At least ' + n : ''; } : null;
      by.forEach(function (ps, i) { if (ps.length && i < l.bands.length - 1) groups.push({ h: l.bands[i][0], ps: ps, extra: ex }); });
    } else { if (old) old.remove(); return; }
    var n = {}; groups.forEach(function (g) { g.ps.forEach(function (p) { n[p.pid] = 1; }); });
    var cnt = Object.keys(n).length;
    var html = '<h3 class="ffp-lh">' + esc(title) + '</h3><p class="ffp-ln">' + cnt + ' ' + (cnt === 1 ? 'person' : 'people') + '. The family tree follows.</p>' +
      groups.map(function (g) { return (g.h ? '<h4 class="ffp-lg">' + esc(g.h) + ' (' + g.ps.length + ')</h4>' : '') + g.ps.map(function (p) { return line(p, g.extra ? g.extra(p) : ''); }).join(''); }).join('');
    var box = old || document.createElement('div');
    if (!old) { box.id = 'ffp-listpick'; box.setAttribute('role', 'region'); box.setAttribute('aria-label', 'People this pattern picks'); var sub = sec.querySelector('.tl-sub'); (sub && sub.nextSibling ? sec.insertBefore(box, sub.nextSibling) : sec.appendChild(box)); }
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  window.FFPatterns = { install: install, order: ORDER, _t: { exactDay: exactDay, region: region, town: town, maybeLiving: maybeLiving } };
})();
