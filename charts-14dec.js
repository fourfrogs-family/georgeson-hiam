/* Graphs and charts, rethought (Council review, 14 Dec 2026; Halley picked "All six").
   One file, identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample. Installed by tools/charts_14dec.py.
   Six views grouped by the question people ask: Compare lives (At your age, Same world, Family in a year, Two lives)
   and Find patterns (Name garden, Family calendar, Countries as before). Family trading cards stay on cards.html.
   Rules kept here: estimates show as ranges ("25 or 26", "about 26"); no death year = listed apart, never guessed;
   a person counts once; related spellings sit beside a name, never merged; every view has a Table at the same spot;
   no rankings of people; no autoplay. Whose family comes from the page (pick(): branch pills + FFLines, which
   reads the shared "Choose who to explore" state once that lands), never a picker of its own. */
(function () {
  'use strict';
  var MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAYS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  var VIEWS = [['age', 'At this age', 'Compare lives'], ['world', 'Same world', 'Compare lives'], ['year', 'Family in a year', 'Compare lives'], ['two', 'Two lives', 'Compare lives'],
    ['names', 'Name garden', 'Find patterns'], ['cal', 'Family calendar', 'Find patterns']];
  /* Old chart links land on the nearest new view */
  var OLD = { miles: 'year', river: 'names', seasons: 'cal', cards: 'age', alive: 'year', countries: 'age' };
  var KIND = { wed: 'Married', child: 'A child', sea: 'Crossed the ocean', citizen: 'Citizenship', war: 'War', land: 'Land', mile: 'Milestone', story: 'Family story' };
  /* Spellings shown beside each other. Never merged: the records don't say they are one name. */
  var VAR = [['Mary', 'Maria', 'Marie', 'Mari', 'Marija'], ['Catherine', 'Katherine', 'Katharina', 'Catharina', 'Kathryn', 'Katarina', 'Kate', 'Katie'],
    ['John', 'Johann', 'Johannes', 'Jan', 'Hans', 'Johan', 'Jon'], ['Anna', 'Ann', 'Anne', 'Annie'], ['Elizabeth', 'Elisabeth', 'Elisabetha', 'Eliza'],
    ['Carl', 'Karl', 'Charles'], ['Sarah', 'Sara'], ['William', 'Wilhelm', 'Willem'], ['Margaret', 'Margarethe', 'Margaretha', 'Margit'],
    ['Peter', 'Petrus', 'Pierre', 'Peder'], ['Christian', 'Christen', 'Kristian'], ['Joseph', 'Josef'], ['Frederick', 'Friedrich', 'Frederik']];
  var S = { v: 'age', tbl: false, age: null, year: null, a: null, b: null, name: null, cal: { B: 1, M: 1, D: 0 }, month: new Date().getMonth(), scope: '' };
  var C = null, host = null, BY = {}, DATES = null;

  function esc(t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function est(x) { return !!(x && x.q); }
  function link(p) { return p ? C.link(p) : ''; }
  function yrs(p) { var b = p.b ? (est(p.b) ? 'about ' : '') + p.b.y : '?', d = p.d ? (est(p.d) ? 'about ' : '') + p.d.y : ''; return b + (d ? '–' + d : ', death not recorded'); }
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function plural(n, one, many) { return n + ' ' + (n === 1 ? one : many); }

  /* Full dates from the Calendar, by person id, so an age is exact only when both dates are known. */
  function dates() {
    if (DATES) return DATES; DATES = {};
    (window.FAMILY_EVENTS || []).forEach(function (e) { if (!e.m || !e.d || !e.y) return; (e.p || []).forEach(function (q) { if (q[1]) (DATES[q[1]] = DATES[q[1]] || []).push(e); }); });
    return DATES;
  }
  function findDate(id, kinds, y) { return (dates()[id] || []).filter(function (e) { return kinds.indexOf(e.e) >= 0 && e.y === y; })[0] || null; }
  function eventDate(p, e) {
    if (e[1] === 'wed') return findDate(p.id, ['Marriage'], e[2]);
    if (e[1] === 'child') return e[4] ? findDate(e[4], ['Birth', 'Baptism'], e[2]) : null;
    if (e[1] === 'sea') return findDate(p.id, ['Emigration', 'Immigration', 'Arrival'], e[2]);
    if (e[1] === 'citizen') return findDate(p.id, ['Naturalization'], e[2]);
    return null;
  }
  /* {t: words, lo, hi}: "about 26", "25 or 26", or "26" */
  function ageR(p, e) {
    var a = e[0];
    if (e[5] || est(p.b)) return { t: 'about ' + a, lo: a - 1, hi: a + 1 };
    var ed = p.b.m && p.b.d ? eventDate(p, e) : null;
    if (ed) { var x = ed.y - p.b.y; if (ed.m < p.b.m || (ed.m === p.b.m && ed.d < p.b.d)) x--; return { t: String(x), lo: x, hi: x }; }
    return { t: (a - 1) + ' or ' + a, lo: a - 1, hi: a };
  }
  function what(p, e) {
    var o = BY[e[4]];
    if (e[1] === 'wed') return o ? 'married ' + link(o) : esc(e[3]);
    if (e[1] === 'child') return o ? 'had ' + link(o) : esc(e[3]);
    if (e[1] === 'sea') return 'crossed the ocean';
    if (e[1] === 'story') return 'is in the family story <a href="discoveries.html?view=stories&amp;book=' + esc(e[4]) + '" data-book="' + esc(e[4]) + '">' + esc(e[3]) + '</a>';
    return esc(e[3]);
  }
  function table(head, rows) {
    return '<div class="ffc-tw"><table class="ffc-t"><thead><tr>' + head.map(function (h) { return '<th scope="col">' + h + '</th>'; }).join('') + '</tr></thead><tbody>' +
      rows.map(function (r) { return '<tr>' + r.map(function (c, i) { return '<td data-l="' + esc(head[i]) + '">' + c + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
  }
  function stepper(id, val, lab, min, max) {
    return '<div class="ffc-step"><button type="button" data-ffc-step="-1" aria-label="' + lab + ' down">&minus;</button><input id="' + id + '" type="number" inputmode="numeric" min="' + min + '" max="' + max + '" value="' + val + '" aria-label="' + lab + '"><button type="button" data-ffc-step="1" aria-label="' + lab + ' up">+</button></div>';
  }
  function dated() { return C.P.filter(function (p) { return p.b; }); }
  function inScope(id) { return C.P.some(function (p) { return p.id === id; }); }

  /* ---- 1. At your age ---- */
  /* One age per person per year (06 L-ch-d): an exact age wins; otherwise the ranges are joined. */
  function oneAge(p, L) {
    var by = {};
    L.forEach(function (x) { (by[x.y] = by[x.y] || []).push(x); });
    Object.keys(by).forEach(function (y) {
      var g = by[y]; if (g.length < 2) return;
      var ex = g.filter(function (x) { return x.r.lo === x.r.hi; })[0], r;
      if (ex) r = ex.r;
      else { var lo = Math.min.apply(null, g.map(function (x) { return x.r.lo; })), hi = Math.max.apply(null, g.map(function (x) { return x.r.hi; })), ab = g.some(function (x) { return /about/.test(x.r.t); });
        r = ab ? { t: 'about ' + Math.round((lo + hi) / 2), lo: lo, hi: hi } : { t: hi - lo === 1 ? lo + ' or ' + hi : lo + ' to ' + hi, lo: lo, hi: hi }; }
      g.forEach(function (x) { x.r = r; });
    });
    return L;
  }
  function personMoments(p) { if (p.noage) return []; return oneAge(p, (p.ev || []).map(function (e) { return { p: p, e: e, y: e[2], r: ageR(p, e) }; })); }
  function moments() { var M = []; dated().forEach(function (p) { M = M.concat(personMoments(p)); }); return M; }
  function vAge() {
    var M = moments(), has = {};
    M.forEach(function (m) { for (var k = m.r.lo; k <= m.r.hi; k++) has[k] = (has[k] || 0) + 1; });
    if (S.age === null) { var best = 26; Object.keys(has).forEach(function (k) { if (has[k] > (has[best] || 0)) best = +k; }); S.age = best; }
    var a = S.age, here = M.filter(function (m) { return m.r.lo <= a && a <= m.r.hi; }).sort(function (x, y) { return x.e[2] - y.e[2]; });
    var h = '<h2 class="ffc-q">Our ancestors at ' + a + '</h2><p class="ffc-how">What the records show for ' + esc(C.where) + ' at ' + a + '. Only the moments written down, not everything in their lives.</p>';
    h += '<div class="ffc-strip" aria-hidden="true">' + Array.apply(null, Array(101)).map(function (_, k) { return '<b class="' + (k === a ? 'cur' : has[k] ? 'on' : '') + '"></b>'; }).join('') + '</div><div class="ffc-stripl" aria-hidden="true"><span>0</span><span>Darker: ages with something on record</span><span>100</span></div>';
    if (!here.length) {
      var n = null; for (var d = 1; d <= 100 && n === null; d++) [a - d, a + d].forEach(function (t) { if (n === null && has[t]) n = t; });
      return h + '<div class="ffc-empty">Nothing on record at ' + a + '.' + (n !== null ? ' The nearest age with a moment is <button type="button" class="ffc-btn" data-ffc-age="' + n + '">' + n + '</button>.' : '') + '</div>';
    }
    if (S.tbl) h += table(['Person', 'Age', 'Year', 'What happened'], here.map(function (m) { return [link(m.p), esc(m.r.t), m.e[2], what(m.p, m.e)]; }));
    else h += '<div class="ffc-cards">' + here.map(function (m) {
      return '<div class="ffc-mo" style="--c:' + C.col(m.p.br) + '"><div class="k">' + KIND[m.e[1]] + ' &middot; ' + m.e[2] + (m.r.lo !== m.r.hi ? '<span class="ffc-tag">' + esc(m.r.t) + '</span>' : '') + '</div><p>At ' + esc(m.r.t) + ', ' + link(m.p) + ' ' + what(m.p, m.e) + '.</p><small>' + esc(yrs(m.p)) + '</small></div>';
    }).join('') + '</div>';
    return h + '<p class="ffc-note">Ages can be worked out for ' + dated().length + ' of ' + C.P.length + ' relatives here, the ones with a birth year on record. &ldquo;25 or 26&rdquo; means one of the two dates is known only by year.</p>';
  }

  /* ---- shared lifespan drawing ---- */
  function axis(y0, y1) {
    var st = (y1 - y0) > 300 ? 100 : (y1 - y0) > 120 ? 50 : (y1 - y0) > 50 ? 20 : 10, t = '';
    for (var y = Math.ceil(y0 / st) * st; y <= y1; y += st) t += '<span style="left:' + ((y - y0) / (y1 - y0) * 100).toFixed(2) + '%">' + y + '</span>';
    return '<div class="ffc-ls" aria-hidden="true"><span></span><div class="ffc-axis">' + t + '</div></div>';
  }
  function bar(p, y0, y1, mark) {
    var X = function (y) { return ((y - y0) / (y1 - y0) * 100).toFixed(2); }, b = p.b.y, d = p.d ? p.d.y : null;
    var t = '<div class="ffc-track" style="--c:' + C.col(p.br) + '">';
    if (d !== null) t += '<div class="bar' + (est(p.b) ? ' fs' : '') + (est(p.d) ? ' fe' : '') + '" style="left:' + X(b) + '%;width:' + Math.max(0.6, (d - b) / (y1 - y0) * 100).toFixed(2) + '%"></div>';
    else t += '<div class="dot" style="left:' + X(b) + '%"></div><div class="open" style="left:' + X(b) + '%;width:' + Math.max(1, (Math.min(y1, b + 60) - b) / (y1 - y0) * 100).toFixed(2) + '%"></div>';
    return t + (mark || '') + '</div>';
  }

  /* ---- 2. Who shared the same world ---- */
  function pairOk() { return S.a && S.b && S.a !== S.b && inScope(S.a) && inScope(S.b) && BY[S.a].b && BY[S.b].b; }
  function defaultPair() {
    if (pairOk()) return;
    var best = null, score = -1;
    dated().forEach(function (p) { (p.ev || []).forEach(function (e) {
      var o = BY[e[4]]; if (e[1] !== 'wed' || !o || !o.b || !inScope(o.id)) return;
      var s = (p.ev || []).length + (o.ev || []).length + (p.c !== o.c ? 6 : 0) + (!est(p.b) && !est(o.b) ? 30 : 0) + (p.d && o.d ? 4 : 0);
      if (s > score) { score = s; best = [p.id, o.id]; }
    }); });
    var L = dated(); if (!best && L.length > 1) best = [L[0].id, L[1].id];
    if (best) { S.a = best[0]; S.b = best[1]; }
  }
  function pickers() {
    var L = dated().slice().sort(function (x, y) { return x.n.localeCompare(y.n); });
    var opt = function (sel) { return L.map(function (p) { return '<option value="' + esc(p.id) + '"' + (p.id === sel ? ' selected' : '') + '>' + esc(p.n + ' (' + yrs(p) + ')') + '</option>'; }).join(''); };
    return '<label class="ffc-pick"><span>First</span><select id="ffc-a">' + opt(S.a) + '</select></label><label class="ffc-pick"><span>Second</span><select id="ffc-b">' + opt(S.b) + '</select></label>';
  }
  function vWorld() {
    defaultPair(); if (!pairOk()) return '<div class="ffc-empty">Two relatives with birth years are needed here.</div>';
    var A = BY[S.a], B = BY[S.b], ab = est(A.b) || est(B.b) || est(A.d) || est(B.d) ? 'about ' : '';
    var lo = Math.max(A.b.y, B.b.y), ad = A.d ? A.d.y : null, bd = B.d ? B.d.y : null, say;
    if (ad === null || bd === null) {
      var known = [ad, bd].filter(function (x) { return x !== null; }), firstEnd = known.length ? Math.min.apply(null, known) : null;
      say = firstEnd !== null && firstEnd < lo ? 'They never shared the world.' : 'Both were alive from ' + ab + lo + '. We can&rsquo;t say until when, because there&rsquo;s no death year on record for ' + [A, B].filter(function (p) { return !p.d; }).map(link).join(' and ') + '.';
    } else {
      var hi = Math.min(ad, bd);
      say = hi >= lo ? link(A) + ' and ' + link(B) + ' were both alive from ' + ab + lo + ' to ' + ab + hi + ': ' + ab + plural(hi - lo, 'year', 'years') + ' in the same world.'
        : 'They never shared the world. ' + plural(lo - hi, 'year', 'years') + ' lie between ' + (ad < B.b.y ? link(A) + '&rsquo;s death and ' + link(B) + '&rsquo;s birth' : link(B) + '&rsquo;s death and ' + link(A) + '&rsquo;s birth') + '.';
    }
    var h = '<h2 class="ffc-q">Who shared the same world</h2><p class="ffc-how">Pick any two relatives. The outlined box marks the years they were both alive. Faded ends are estimated years; a dashed end means no death year is on record.</p><p class="ffc-say">' + say + '</p>';
    var ageThen = function (p, y) { return p.noage ? 'Birth year disputed' : y >= p.b.y && (!p.d || y <= p.d.y) ? (est(p.b) ? 'about ' : '') + (y - p.b.y) : 'Not living then'; };
    if (S.tbl) return h + table(['Person', 'Born', 'Died', 'Age when the other was born'], [[A, B], [B, A]].map(function (x) { var p = x[0], q = x[1]; return [link(p), (est(p.b) ? 'about ' : '') + p.b.y, p.d ? (est(p.d) ? 'about ' : '') + p.d.y : 'Not recorded', ageThen(p, q.b.y)]; }));
    var y0 = Math.min(A.b.y, B.b.y) - 5, y1 = Math.max(ad !== null ? ad : A.b.y + 60, bd !== null ? bd : B.b.y + 60) + 5;
    var end = Math.min(ad !== null ? ad : y1, bd !== null ? bd : y1), band = end > lo ? '<div class="ov" style="left:' + ((lo - y0) / (y1 - y0) * 100).toFixed(2) + '%;width:' + ((end - lo) / (y1 - y0) * 100).toFixed(2) + '%"></div>' : '';
    return h + axis(y0, y1) + '<div class="ffc-ls">' + [A, B].map(function (p) { return '<div class="nm">' + link(p) + '<small>' + esc(yrs(p)) + '</small></div>' + bar(p, y0, y1, band); }).join('') + '</div>';
  }

  /* ---- 3. Family in a year ---- */
  function vYear() {
    var L = dated(), withD = L.filter(function (p) { return p.d; });
    if (!withD.length) return '<div class="ffc-empty">Nobody here has both a birth and a death year on record yet.</div>';
    if (S.year === null) { var best = null, bn = -1; for (var yy = Math.min.apply(null, withD.map(function (p) { return p.b.y; })); yy <= Math.max.apply(null, withD.map(function (p) { return p.d.y; })); yy++) { var c = 0; withD.forEach(function (p) { if (p.b.y <= yy && yy <= p.d.y) c++; }); if (c > bn) { bn = c; best = yy; } } S.year = best; }
    var Y = S.year;
    var alive = withD.filter(function (p) { return p.b.y <= Y && Y <= p.d.y; }).sort(function (x, y) { return x.b.y - y.b.y; });
    var maybe = L.filter(function (p) { return !p.d && p.b.y <= Y && Y - p.b.y <= 100; }).sort(function (x, y) { return x.b.y - y.b.y; });
    var note = function (p) { var ab = est(p.b) ? 'about ' : ''; if (p.b.y === Y) return 'born this year'; if (p.d.y === Y) return p.noage ? 'died this year' : 'died this year, ' + ab + (Y - p.b.y); return p.noage ? 'living this year' : 'turned ' + ab + (Y - p.b.y) + ' this year'; };
    var h = '<h2 class="ffc-q">The family in ' + Y + '</h2><p class="ffc-how">Among relatives with a birth and a death year on record. People with no death year on record are listed apart, because we can&rsquo;t say whether they were still living.</p>';
    h += '<p class="ffc-say"><b>' + alive.length + '</b> ' + (alive.length === 1 ? 'relative' : 'relatives') + ' in ' + esc(C.where) + ' were alive in ' + Y + '.</p>';
    if (S.tbl) return h + table(['Person', 'Born', 'Died', 'In ' + Y], alive.concat(maybe).map(function (p) { return [link(p), (est(p.b) ? 'about ' : '') + p.b.y, p.d ? (est(p.d) ? 'about ' : '') + p.d.y : 'Not recorded', p.d ? note(p) : 'Born ' + plural(Y - p.b.y, 'year', 'years') + ' earlier']; }));
    if (!alive.length && !maybe.length) return h + '<div class="ffc-empty">Nobody on record was alive in ' + Y + '. Try another year.</div>';
    var all = alive.concat(maybe), y0 = Math.min.apply(null, all.map(function (p) { return p.b.y; })) - 3, y1 = Math.max.apply(null, all.map(function (p) { return p.d ? p.d.y : Math.min(p.b.y + 60, Y + 20); })) + 3;
    var mk = '<div class="yr" style="left:' + ((Y - y0) / (y1 - y0) * 100).toFixed(2) + '%"></div>';
    h += axis(y0, y1) + '<div class="ffc-ls">' + alive.map(function (p) { return '<div class="nm">' + link(p) + '<small>' + note(p) + '</small></div>' + bar(p, y0, y1, mk); }).join('') + '</div>';
    if (maybe.length) h += '<p class="ffc-sub">No death year on record, born in the 100 years before ' + Y + '</p><div class="ffc-ls">' + maybe.map(function (p) { return '<div class="nm">' + link(p) + '<small>born ' + (est(p.b) ? 'about ' : '') + p.b.y + '</small></div>' + bar(p, y0, y1, mk); }).join('') + '</div>';
    return h;
  }

  /* ---- 4. Two lives become one story ---- */
  function life(p) {
    var L = [[p.b.y, 'Born' + (est(p.b) ? ' (year estimated)' : '')]];
    if (p.noage) { (p.ev || []).forEach(function (e) { L.push([e[2], cap(what(p, e)).replace(/^Is in the/, 'In the'), e]); }); if (p.d) L.push([p.d.y, 'Died']); return L; }
    personMoments(p).forEach(function (m) { L.push([m.y, 'At ' + esc(m.r.t) + ': ' + what(p, m.e).replace(/^is in the/, 'in the'), m.e]); });
    if (p.d) L.push([p.d.y, 'Died, ' + (est(p.b) || est(p.d) ? 'about ' : '') + (p.d.y - p.b.y) + (est(p.d) ? ' (year estimated)' : '')]);
    return L;
  }
  function vTwo() {
    defaultPair(); if (!pairOk()) return '<div class="ffc-empty">Two relatives with birth years are needed here.</div>';
    var A = BY[S.a], B = BY[S.b], LA = life(A), LB = life(B), wed = (A.ev || []).filter(function (e) { return e[1] === 'wed' && e[4] === B.id; })[0];
    var h = '<h2 class="ffc-q">Two lives, side by side</h2><p class="ffc-how">Each life runs down its own side, year by year.' + (wed ? ' Where they married each other, the two meet in the middle.' : ' Pick a married couple to see two lives become one story.') + '</p>';
    var seen = {}, years = LA.concat(LB).map(function (x) { return x[0]; }).filter(function (y) { if (seen[y]) return false; seen[y] = 1; return true; }).sort(function (x, y) { return x - y; });
    var at = function (L, y, skip) { return L.filter(function (x) { return x[0] === y && !(x[2] && skip(x[2])); }).map(function (x) { return x[1]; }); };
    var skipA = function (e) { return wed && e === wed; }, skipB = function (e) { return e[1] === 'wed' && e[4] === A.id; };
    if (S.tbl) return h + table(['Year', esc(A.n), esc(B.n)], years.map(function (y) { return [y, at(LA, y, function () { return false; }).join('<br>'), at(LB, y, function () { return false; }).join('<br>')]; }));
    h += '<div class="ffc-tl"><div class="hd" style="--c:' + C.col(A.br) + '">' + link(A) + '<small>' + esc(yrs(A)) + '</small></div><div></div><div class="hd r" style="--c:' + C.col(B.br) + '">' + link(B) + '<small>' + esc(yrs(B)) + '</small></div>';
    years.forEach(function (y) {
      if (wed && wed[2] === y) h += '<div class="join">' + y + ': ' + link(A) + ' and ' + link(B) + ' married</div>';
      var a = at(LA, y, skipA), b = at(LB, y, skipB); if (!a.length && !b.length) return;
      h += '<div class="e">' + a.join('<br>') + '</div><div class="y">' + y + '</div><div class="e r">' + b.join('<br>') + '</div>';
    });
    return h + '</div>';
  }

  /* ---- 5. Name garden ---- */
  function vNames() {
    var L = C.P.filter(function (p) { return p.f; }), c = {};
    L.forEach(function (p) { c[p.f] = (c[p.f] || 0) + 1; });
    var top = Object.keys(c).filter(function (n) { return c[n] > 1; }).sort(function (a, b) { return c[b] - c[a] || a.localeCompare(b); }), once = Object.keys(c).length - top.length;
    if (!top.length) return '<div class="ffc-empty">No first name is used twice in ' + esc(C.where) + '.</div>';
    if (!S.name || !c[S.name]) S.name = top[0];
    var h = '<h2 class="ffc-q">The family name garden</h2><p class="ffc-how">First names as the records spell them, among the ' + L.length + ' relatives in ' + esc(C.where) + ' with a first name on record. ' + plural(once, 'more name is', 'more names are') + ' used once. Related spellings sit beside a name, but they aren&rsquo;t added to its count.</p><div class="ffc-two"><div>';
    if (S.tbl) h += table(['First name', 'People'], top.map(function (n) { return ['<button type="button" class="ffc-lnk" data-ffc-name="' + esc(n) + '">' + esc(n) + '</button>', c[n]]; }));
    else h += '<div class="ffc-nl">' + top.slice(0, 14).map(function (n) {
      return '<button type="button" data-ffc-name="' + esc(n) + '" aria-pressed="' + (n === S.name) + '">' + esc(n) + '</button><span class="t" aria-hidden="true"><b style="width:' + (c[n] / c[top[0]] * 100).toFixed(1) + '%"></b></span><span class="n">' + c[n] + '</span>';
    }).join('') + '</div>' + (top.length > 14 ? '<p class="ffc-note">' + plural(top.length - 14, 'more name is', 'more names are') + ' used twice or more. They are in the Table.</p>' : '');
    var W = L.filter(function (p) { return p.f === S.name; }).sort(function (x, y) { return (x.b ? x.b.y : 9e9) - (y.b ? y.b.y : 9e9); });
    var g = VAR.filter(function (v) { return v.indexOf(S.name) >= 0; })[0], rel = g ? g.filter(function (n) { return n !== S.name && c[n]; }) : [];
    var D = W.filter(function (p) { return p.b; }), dec = '';
    if (D.length) {
      var lo = Math.min.apply(null, D.map(function (p) { return p.b.y; })), hiY = Math.max.apply(null, D.map(function (p) { return p.b.y; })), st = hiY - lo > 280 ? 50 : hiY - lo > 140 ? 25 : 10;   // at most about 14 columns, so it fits a phone (06 F-ch-b)
      var d0 = Math.floor(lo / st) * st, d1 = Math.floor(hiY / st) * st, cols = [];
      for (var d = d0; d <= d1; d += st) cols.push(d);
      dec = '<div class="ffc-dec" aria-hidden="true">' + cols.map(function (d) { return '<div class="c">' + D.filter(function (p) { return Math.floor(p.b.y / st) * st === d; }).map(function (p) { return '<i style="--c:' + C.col(p.br) + '" class="' + (est(p.b) ? 'est' : '') + '" title="' + esc(p.n) + '"></i>'; }).join('') + '</div>'; }).join('') + '</div>' +
        '<div class="ffc-decl" aria-hidden="true">' + cols.map(function (d, i) { return '<span>' + (cols.length > 7 && i % 2 ? '' : d + (st === 10 ? 's' : '')) + '</span>'; }).join('') + '</div>';
    }
    h += '</div><div><h3 class="ffc-h3">' + esc(S.name) + ' &middot; ' + W.length + '</h3><p class="ffc-how">When they were born. Open circles are estimated birth years.' + (W.length > D.length ? ' ' + plural(W.length - D.length, 'has', 'have') + ' no birth year on record, so ' + (W.length - D.length === 1 ? 'isn&rsquo;t' : 'aren&rsquo;t') + ' placed.' : '') + '</p>' + dec +
      (rel.length ? '<p class="ffc-box">Also in the records: ' + rel.map(function (n) { return '<button type="button" class="ffc-btn" data-ffc-name="' + esc(n) + '">' + esc(n) + ' ' + c[n] + '</button>'; }).join(' ') + '<br><small>Shown beside ' + esc(S.name) + ', not merged. The records don&rsquo;t say these are the same name.</small></p>' : '') +
      '<ul class="ffc-ul">' + W.map(function (p) { return '<li>' + link(p) + ' <small>' + esc(yrs(p)) + '</small></li>'; }).join('') + '</ul></div></div>';
    if (['P029','P016','P009'].every(inScope)) h += '<details class="ffc-box"><summary>Two Marys, one generation between them</summary>' +
      '<ol><li>Grandmother · ' + link(BY.P029) + '</li><li>Son · ' + link(BY.P016) + '</li><li>Granddaughter · ' + link(BY.P009) + '</li></ol>' +
      '<p>The two Marys were born 71 years and 14 days apart. Their records do not explain the naming choice.</p>' +
      '<a href="discoveries.html?view=stories&amp;branch=georgeson&amp;book=105">Read the family story</a></details>';
    return h;
  }

  /* ---- 6. Family calendar ---- */
  var KW = { B: ['birthday', 'birthdays'], M: ['wedding anniversary', 'wedding anniversaries'], D: ['remembrance day', 'remembrance days'] };
  function calEvents() {
    var K = Object.keys(S.cal).filter(function (k) { return S.cal[k]; }), seen = {};
    return C.E.filter(function (e) {
      var k = (e.e || '').charAt(0); if (!e.m || !e.d || ['Birth', 'Marriage', 'Death'].indexOf(e.e) < 0 || K.indexOf(k) < 0) return false;
      var onWheel = (e.p || []).filter(function (q) { return q[1] && BY[q[1]]; });   // people on the Wheel must be in the chosen family (family lines)
      if (onWheel.length && !onWheel.some(function (q) { return inScope(q[1]); })) return false;
      /* The same event from two sources (e.g. two birthplaces) counts once here; both stay on the Calendar */
      var key = e.e + e.y + '-' + e.m + '-' + e.d + (e.p || []).map(function (q) { return q[1] || q[0]; }).sort().join('|');
      if (seen[key]) return false; seen[key] = 1; return true;
    }).map(function (e) { return { k: e.e.charAt(0), y: e.y, m: e.m, d: e.d, p: e.p || [], b: e.b }; });
  }
  function who(e) { return e.p.map(function (q) { return q[1] && BY[q[1]] ? link(BY[q[1]]) : esc(q[0]); }).join(' and '); }
  function vCal() {
    var E = calEvents(), c = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; E.forEach(function (e) { c[e.m - 1]++; });
    var mx = Math.max.apply(null, c.concat([1])), m = S.month, ME = E.filter(function (e) { return e.m - 1 === m; }).sort(function (a, b) { return a.d - b.d || (a.y || 0) - (b.y || 0); });
    var h = '<h2 class="ffc-q">The family&rsquo;s year</h2><p class="ffc-how">Every date on the Calendar with a day and a month, for ' + esc(C.where) + '. Dates known only by year aren&rsquo;t here. Tap a month to open it.</p>';
    h += '<div class="ffc-months">' + c.map(function (v, i) { var t = v / mx; return '<button type="button" data-ffc-month="' + i + '" aria-pressed="' + (i === m) + '" class="' + (t > 0.55 ? 'dk' : '') + '" style="--t:' + Math.round(6 + t * 70) + '%" aria-label="' + MN[i] + ': ' + v + '"><span>' + MN[i].slice(0, 3) + '</span><b>' + v + '</b></button>'; }).join('') + '</div>';
    var kinds = Object.keys(S.cal).filter(function (k) { return S.cal[k]; }).map(function (k) { var n = ME.filter(function (e) { return e.k === k; }).length; return n + ' ' + KW[k][n === 1 ? 0 : 1]; });
    h += '<p class="ffc-say">' + MN[m] + ': ' + kinds.join(', ') + '.</p>';
    var byday = {}; ME.forEach(function (e) { (byday[e.d] = byday[e.d] || []).push(e); });
    var twins = Object.keys(byday).filter(function (d) { return byday[d].filter(function (e) { return e.k === 'B'; }).length > 1; });
    if (S.tbl) h += table(['Day', 'What', 'Who', 'Year'], ME.map(function (e) { return [e.d + ' ' + MN[m], cap(KW[e.k][0]), who(e), e.y || '']; }));
    else {
      h += '<div class="ffc-days">';
      for (var d = 1; d <= DAYS[m]; d++) { var L = byday[d] || []; h += '<div class="' + (L.length ? 'has' : '') + '"><b>' + d + '</b>' + L.map(function (e) { return '<span class="x"><i style="background:' + C.col(e.b) + '"></i>' + who(e) + (e.k !== 'B' ? ' <small>(' + (e.k === 'M' ? 'wed' : 'died') + ')</small>' : '') + '</span>'; }).join('') + '</div>'; }
      h += '</div>';
    }
    if (twins.length) h += '<p class="ffc-box"><b>Birthday twins in ' + MN[m] + ':</b> ' + twins.map(function (d) { return d + ' ' + MN[m] + ', ' + byday[d].filter(function (e) { return e.k === 'B'; }).map(function (e) { return who(e) + (e.y ? ' (' + e.y + ')' : ''); }).join(' and '); }).join('; ') + '.</p>';
    if (S.cal.B && m === 1 && C.E.some(function (e) { return e.b === 'hiam'; }) &&
        C.E.some(function (e) { return e.b === 'georgeson'; }) && inScope('P070') &&
        (!window.FFLines || !window.FFLines.active().length)) {
      h += '<details class="ffc-box"><summary>140</summary><p>Years between James Luddington Dean’s and Russell Bertram Lee’s February 29 birthdays.</p>' +
        '<a href="discoveries.html?view=stories&amp;branch=georgeson,hiam&amp;book=104">Read the family story</a></details>';
    }
    return h;
  }

  var RENDER = { age: vAge, world: vWorld, year: vYear, two: vTwo, names: vNames, cal: vCal, countries: function () {
    if (!S.tbl) return C.countries();
    var c = {}, g = {}, none = 0; C.P.forEach(function (p) { if (!p.c) { none++; return; } c[p.c] = (c[p.c] || 0) + 1; if (p.cg) g[p.c] = (g[p.c] || 0) + 1; });
    var L = Object.keys(c).sort(function (a, b) { return c[b] - c[a] || a.localeCompare(b); }), tot = L.reduce(function (t, n) { return t + c[n]; }, 0);
    return '<h2 class="ffc-q">Countries</h2><p class="ffc-how">Among the ' + tot + ' relatives in ' + esc(C.where) + ' with a country on the Wheel.' + (none ? ' ' + plural(none, 'has', 'have') + ' none yet.' : '') + '</p>' +
      table(['Country', 'People', 'Share', 'Placed from relatives'], L.map(function (n) { return [esc(n), c[n], Math.round(c[n] / tot * 100) + '%', g[n] || '']; }));
  } };
  function controls() {
    var h = '';
    if (S.v === 'age') h = stepper('ffc-age', S.age === null ? 26 : S.age, 'Age', 0, 100) + '<span class="ffc-lab">years old</span>';
    if (S.v === 'year') h = stepper('ffc-year', S.year === null ? 1900 : S.year, 'Year', 1000, new Date().getFullYear()) + '<span class="ffc-lab">Use &minus; and + or type a year</span>';
    if (S.v === 'world' || S.v === 'two') { defaultPair(); h = pickers(); }
    if (S.v === 'names') h = '<span class="ffc-lab">Tap a name to follow it through the generations</span>';
    if (S.v === 'cal') h = '<div class="ffc-kinds" role="group" aria-label="Which days">' + [['B', 'Birthdays'], ['M', 'Weddings'], ['D', 'Deaths']].map(function (k) { return '<button type="button" class="chip' + (S.cal[k[0]] ? ' on' : '') + '" data-ffc-cal="' + k[0] + '" aria-pressed="' + !!S.cal[k[0]] + '">' + k[1] + '</button>'; }).join('') + '</div>';
    /* Table first in the markup and pinned to the row's top-right corner on every view and width (06 F-ch-a) */
    return '<div class="ffc-cl">' + h + '</div>';   // CHART-PICK-22DEC: "View as table" now sits beside the results, not with the controls
  }
  function stepPick() {   // CHART-PICK-22DEC: Previous / the view now / Next, like the Wheel's pickers, with the views grouped in the list
    var ids = VIEWS.map(function (v) { return v[0]; }), k = ids.indexOf(S.v), groups = [], o = '';
    VIEWS.forEach(function (v) { var g = groups.filter(function (x) { return x[0] === v[2]; })[0]; if (!g) { g = [v[2], []]; groups.push(g); } g[1].push(v); });
    groups.forEach(function (g) { o += '<optgroup label="' + esc(g[0]) + '">' + g[1].map(function (v) { return '<option value="' + v[0] + '"' + (v[0] === S.v ? ' selected' : '') + '>' + v[1] + '</option>'; }).join('') + '</optgroup>'; });
    if (C.cards) o += '<optgroup label="Something surprising"><option value="@cards">Family trading cards</option></optgroup>';
    return '<div class="ffc-vpick"><span class="ffpa"><button type="button" class="ffpa-arr" data-ffc-pstep="-1" aria-label="Previous chart" title="Previous chart" aria-disabled="' + (k <= 0) + '">&lsaquo;</button>' +
      '<select id="ffc-pick" aria-label="Chart">' + o + '</select><button type="button" class="ffpa-arr" data-ffc-pstep="1" aria-label="Next chart" title="Next chart" aria-disabled="' + (k >= ids.length - 1) + '">&rsaquo;</button></span></div>';
  }
  function chooser() {
    var groups = [], h = '';
    VIEWS.forEach(function (v) { var g = groups.filter(function (x) { return x[0] === v[2]; })[0]; if (!g) { g = [v[2], []]; groups.push(g); } g[1].push(v); });
    groups.forEach(function (g) { h += '<div class="g"><span>' + g[0] + '</span><div>' + g[1].map(function (v) { return '<button type="button" class="chip' + (v[0] === S.v ? ' on' : '') + '" data-ffc-view="' + v[0] + '" aria-pressed="' + (v[0] === S.v) + '">' + v[1] + '</button>'; }).join('') + '</div></div>'; });
    if (C.cards) h += '<div class="g"><span>Something surprising</span><div><a class="chip" href="' + esc(C.cards) + '">Family trading cards</a></div></div>';
    return h;
  }
  function draw(full) {
    var html = RENDER[S.v]();   // first, so a view's starting age or year is known before its controls are drawn
    if (full) host.innerHTML = '<div class="ffc-choose" role="group" aria-label="Choose a view">' + chooser() + '</div>' + stepPick() + '<div class="ffc-qs" id="ffc-qs"></div><div class="ffc-ctl" id="ffc-ctl">' + controls() + '</div>' +
      '<div class="ffc-rh"><div class="ffc-rh-t" id="ffc-rh-t"></div><button type="button" class="ffc-btn ffc-tbl" data-ffc-tbl="1" aria-pressed="' + S.tbl + '">View as table</button></div><div class="ffc-body" id="ffc-body"></div>';
    var body = document.getElementById('ffc-body'); body.innerHTML = html;
    try { var st = Object.assign({}, history.state || {}); st.ffc = { scope: S.scope, age: S.age, year: S.year, a: S.a, b: S.b, name: S.name, tbl: S.tbl }; history.replaceState(st, ''); } catch (e) {}   // CHART-PICK-22DEC
    var qs = document.getElementById('ffc-qs'), rt = document.getElementById('ffc-rh-t'), q = body.querySelector('.ffc-q'), how = q && q.nextElementSibling && q.nextElementSibling.classList.contains('ffc-how') ? q.nextElementSibling : null;
    if (qs) { qs.innerHTML = ''; if (q) qs.appendChild(q); } if (rt) { rt.innerHTML = ''; if (how) rt.appendChild(how); }   // CHART-PICK-22DEC: question first, then the controls
    if (S.v === 'countries' && C.after) C.after(body);
    if (full) fitPick();
  }
  /* CHART-PICK-22DEC (06 F-cp-a): whenever the chips would need sideways scrolling, at any width, the < choice > picker takes their place.
     Measured as the width the chips need (their groups plus gaps), with every chip showing and a 24 px margin, so the choice does not flip from one chart to the next. */
  var fitW = -1;
  function fitPick() {
    if (!host) return; var c = host.querySelector('.ffc-choose'); if (!c) return;
    host.classList.remove('ffc-tight'); fitW = host.clientWidth;
    var cs = getComputedStyle(c); if (cs.display === 'none') return;
    var need = 0, gap = parseFloat(cs.columnGap) || 0; [].forEach.call(c.children, function (k, i) { need += k.getBoundingClientRect().width + (i ? gap : 0); });
    if (need > c.clientWidth - 24) host.classList.add('ffc-tight');
  }
  function rerender() { var t = host.querySelector('#ffc-ctl'); if (t && S.v !== 'age' && S.v !== 'year') t.innerHTML = controls(); draw(false); }

  function wire() {
    host.addEventListener('click', function (e) {
      var t = e.target.closest('button'); if (!t || !host.contains(t)) return;
      var a;
      if ((a = t.getAttribute('data-ffc-pstep'))) { if (t.getAttribute('aria-disabled') === 'true') return; var ids = VIEWS.map(function (v) { return v[0]; }), k = ids.indexOf(S.v) + +a; if (k < 0 || k >= ids.length) return; S.v = ids[k]; C.set(S.v); draw(true); var same = host.querySelector('[data-ffc-pstep="' + a + '"]'); if (same) same.focus(); return; }
      if ((a = t.getAttribute('data-ffc-view'))) { S.v = a; C.set(a); draw(true); var on = host.querySelector('.ffc-choose .chip.on'); if (on && on.scrollIntoView) on.scrollIntoView({ block: 'nearest', inline: 'center' }); return; }
      if (t.hasAttribute('data-ffc-tbl')) { S.tbl = !S.tbl; t.setAttribute('aria-pressed', String(S.tbl)); draw(false); return; }
      if ((a = t.getAttribute('data-ffc-step'))) { var inp = t.parentNode.querySelector('input'), v = Math.max(+inp.min, Math.min(+inp.max, (+inp.value || 0) + +a)); inp.value = v; if (inp.id === 'ffc-age') S.age = v; else S.year = v; draw(false); return; }
      if ((a = t.getAttribute('data-ffc-age'))) { S.age = +a; var ai = document.getElementById('ffc-age'); if (ai) ai.value = S.age; draw(false); return; }
      if ((a = t.getAttribute('data-ffc-name'))) { S.name = a; draw(false); return; }
      if ((a = t.getAttribute('data-ffc-month'))) { S.month = +a; draw(false); return; }
      if ((a = t.getAttribute('data-ffc-cal'))) { S.cal[a] = S.cal[a] ? 0 : 1; if (!S.cal.B && !S.cal.M && !S.cal.D) S.cal.B = 1; rerender(); return; }
    });
    host.addEventListener('input', function (e) {
      var t = e.target;
      if (t.id === 'ffc-age' && t.value !== '') { S.age = Math.max(0, Math.min(100, Math.round(+t.value))); draw(false); }
      if (t.id === 'ffc-year' && String(t.value).length === 4) { S.year = Math.max(1000, Math.min(+t.max, +t.value)); draw(false); }
    });
    host.addEventListener('change', function (e) {
      var t = e.target; if (t.id === 'ffc-pick') { if (t.value === '@cards') { location.href = C.cards; return; } S.v = t.value; C.set(S.v); draw(true); var p = document.getElementById('ffc-pick'); if (p) p.focus(); return; }   // CHART-PICK-22DEC
      if (t.id === 'ffc-a') S.a = t.value; if (t.id === 'ffc-b') S.b = t.value;
      if (t.id === 'ffc-a' || t.id === 'ffc-b') draw(false);
    });
  }

  function css() {
    if (document.getElementById('ffc-css')) return;
    var s = document.createElement('style'); s.id = 'ffc-css';
    s.textContent = [
      '#view-numbers.ffc-on > .chooserrow { display:none; }',
      '.ffc-choose { display:flex; gap:14px; overflow-x:auto; scrollbar-width:none; padding:0 0 10px; margin:0 0 2px; border-bottom:1px solid var(--hair); }',
      '.ffc-choose::-webkit-scrollbar { display:none; }',
      /* CHART-PICK-22DEC (Founder QC 21 Dec item 2, FQC-006): on a narrow screen the chips become the Wheel's < choice > picker with a grouped list */
      '.ffc-vpick { display:none; margin:0 0 4px; } .ffc-vpick .ffpa { display:flex; width:100%; } .ffc-vpick select { flex:1 1 auto; width:0; min-width:0; padding:0 12px; font:600 15px Inter,system-ui,sans-serif; color:var(--ink); background:#fff; border:1px solid #e4dccf; }',
      '@media (max-width:760px) { .ffc-choose { display:none; } .ffc-vpick { display:block; } }',
      '.ffc-tight .ffc-choose { display:none; } .ffc-tight .ffc-vpick { display:block; }',
      '.ffc-qs { min-height:1.12em; margin:12px 0 0; font:700 32px/1.12 "Playfair Display",Georgia,serif; } .ffc-qs .ffc-q { margin:0; } @media (max-width:640px){ .ffc-qs { font-size:26px; min-height:2.24em; } }',
      '.ffc-rh { display:grid; grid-template-columns:minmax(0,1fr) auto; align-items:start; gap:8px 12px; margin:0 0 10px; } .ffc-rh .ffc-how { margin:0; } .ffc-rh > .ffc-tbl { min-height:44px; white-space:nowrap; } @media (max-width:480px) { .ffc-rh { grid-template-columns:minmax(0,1fr); } .ffc-rh > .ffc-tbl { grid-row:1; justify-self:start; } }',
      '.ffc-choose .g { flex:none; display:flex; flex-direction:column; gap:4px; } .ffc-choose .g > span { font:600 15px Inter,sans-serif; color:var(--muted); }',
      '.ffc-choose .g > div { display:flex; gap:6px; }',
      '.ffc-ctl { display:grid; grid-template-columns:minmax(0,1fr) auto; align-items:start; gap:8px 12px; min-height:64px; padding:10px 0; border-bottom:1px solid var(--hair); margin-bottom:16px; }',
      '.ffc-ctl > .ffc-tbl { grid-column:2; grid-row:1; } .ffc-cl { grid-column:1; grid-row:1; display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; min-width:0; min-height:44px; }',
      '#num-body, .ffc-body { min-width:0; } .ffc-body { overflow-wrap:anywhere; }',
      '.ffc-choose .chip, .ffc-kinds .chip { min-height:44px; }',
      '.ffc-sp { flex:1; } .ffc-lab { font:500 15px Inter,sans-serif; color:var(--muted); }',
      '.ffc-step { display:inline-flex; align-items:center; gap:6px; }',
      '.ffc-step button, .ffc-btn { min-width:44px; min-height:44px; border:1px solid var(--hair); border-radius:10px; background:#fff; font:700 18px Inter,sans-serif; color:var(--ink); cursor:pointer; }',
      '.ffc-btn { font:600 15px Inter,sans-serif; padding:0 14px; } .ffc-tbl[aria-pressed="true"] { background:var(--ink); color:#fff; border-color:var(--ink); }',
      '.ffc-step input, .ffc-pick select { font:600 16px Inter,sans-serif; color:var(--ink); background:#fff; border:1px solid var(--hair); border-radius:10px; min-height:44px; padding:0 10px; }',
      '.ffc-step input { width:84px; text-align:center; }',
      '.ffc-step input { -moz-appearance:textfield; appearance:textfield; }',
      '.ffc-step input::-webkit-outer-spin-button, .ffc-step input::-webkit-inner-spin-button { -webkit-appearance:none; margin:0; }',
      '.ffc-pick { display:inline-flex; align-items:center; gap:8px; flex:0 1 330px; min-width:0; font:600 15px Inter,sans-serif; color:var(--muted); } .ffc-pick select { width:100%; min-width:0; }',
      '.ffc-kinds { display:flex; gap:6px; flex-wrap:wrap; }',
      '.ffc-q { margin:0 0 4px; font:700 32px/1.12 "Playfair Display",Georgia,serif; } @media (max-width:640px){ .ffc-q { font-size:26px; } }',
      '.ffc-h3 { margin:0; font:700 24px/1.2 "Playfair Display",Georgia,serif; }',
      '.ffc-how { margin:0 0 12px; font:400 15px/1.5 Inter,sans-serif; color:var(--muted); max-width:720px; }',
      '.ffc-say { margin:0 0 12px; font:600 17px/1.4 Inter,sans-serif; max-width:760px; }',
      '.ffc-sub { margin:16px 0 6px; font:600 15px Inter,sans-serif; }',
      '.ffc-note { margin:12px 0 0; font:400 15px/1.5 Inter,sans-serif; color:var(--muted); max-width:760px; }',
      '.ffc-empty { padding:14px 16px; border:1px dashed var(--hair); border-radius:12px; color:var(--muted); font:400 15px/1.5 Inter,sans-serif; }',
      '.ffc-box { margin:12px 0 0; padding:10px 12px; border-radius:12px; background:var(--parch2); font:400 15px/1.6 Inter,sans-serif; }',
      '.ffc-tag { display:inline-block; margin-left:6px; font:400 15px/1.3 Inter,sans-serif; color:var(--muted); }',
      '.ffc-strip { display:grid; grid-template-columns:repeat(101, minmax(0,1fr)); gap:1px; height:14px; max-width:720px; margin:4px 0 2px; }',
      '.ffc-strip b { background:var(--hair); border-radius:2px; } .ffc-strip b.on { background:var(--muted); } .ffc-strip b.cur { background:var(--ink); outline:2px solid var(--ink); }',
      '.ffc-stripl { display:flex; justify-content:space-between; max-width:720px; margin:0 0 14px; font:400 15px Inter,sans-serif; color:var(--muted); }',
      '.ffc-cards { display:grid; grid-template-columns:repeat(auto-fill, minmax(min(250px,100%),1fr)); gap:28px 32px; }',
      '.ffc-mo { border-top:4px solid var(--c); padding:8px 0 0; }',
      '.ffc-mo .k { font:600 15px Inter,sans-serif; color:var(--muted); } .ffc-mo p { margin:4px 0 0; font:700 18px/1.3 "Playfair Display",Georgia,serif; }',
      '.ffc-mo small { display:block; margin-top:6px; font:400 15px Inter,sans-serif; color:var(--muted); }',
      '.ffc-ls { display:grid; grid-template-columns:minmax(120px,210px) minmax(0,1fr); gap:6px 10px; align-items:center; }',
      '.ffc-ls .nm { font:600 15px/1.25 Inter,sans-serif; } .ffc-ls .nm small { display:block; font:400 15px Inter,sans-serif; color:var(--muted); }',
      '.ffc-axis { position:relative; height:20px; font:400 15px Inter,sans-serif; color:var(--muted); } .ffc-axis span { position:absolute; transform:translateX(-50%); }',
      '.ffc-track { position:relative; height:22px; }',
      '.ffc-track .bar { position:absolute; top:4px; height:14px; border-radius:7px; background:var(--c); }',
      '.ffc-track .bar.fs { -webkit-mask:linear-gradient(90deg,transparent,#000 22px); mask:linear-gradient(90deg,transparent,#000 22px); }',
      '.ffc-track .bar.fe { -webkit-mask:linear-gradient(270deg,transparent,#000 22px); mask:linear-gradient(270deg,transparent,#000 22px); }',
      '.ffc-track .bar.fs.fe { -webkit-mask:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent); mask:linear-gradient(90deg,transparent,#000 22px,#000 calc(100% - 22px),transparent); }',
      '.ffc-track .dot { position:absolute; top:6px; width:10px; height:10px; margin-left:-5px; border-radius:10px; background:var(--c); }',
      '.ffc-track .open { position:absolute; top:10px; border-top:3px dashed var(--c); }',
      '.ffc-track .yr { position:absolute; top:-3px; bottom:-3px; width:2px; background:var(--ink); }',
      '.ffc-track .ov { position:absolute; top:0; bottom:0; border:2px solid var(--ink); border-radius:7px; background:rgba(202,217,66,.3); }',
      '.ffc-two { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:16px; }',
      '@media (max-width:640px){ .ffc-ls { grid-template-columns:minmax(0,1fr); } .ffc-ls .ffc-track { margin-bottom:6px; } .ffc-two { grid-template-columns:minmax(0,1fr); } .ffc-tl { grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr); } }',
      '.ffc-tl { display:grid; grid-template-columns:minmax(0,1fr) 60px minmax(0,1fr); gap:0 8px; }',
      '.ffc-tl .hd { font:700 18px/1.2 "Playfair Display",Georgia,serif; padding-bottom:8px; border-bottom:3px solid var(--c); } .ffc-tl .hd small { display:block; font:400 15px Inter,sans-serif; color:var(--muted); }',
      '.ffc-tl .r { text-align:right; }',
      '.ffc-tl .y { text-align:center; padding:8px 0; font:700 15px Inter,sans-serif; color:var(--muted); border-left:2px solid var(--hair); border-right:2px solid var(--hair); }',
      '.ffc-tl .e { padding:8px 0; border-top:1px dashed var(--hair); font:400 15px/1.45 Inter,sans-serif; }',
      '.ffc-tl .join { grid-column:1 / -1; margin:6px 0; padding:10px; border-radius:12px; background:rgba(202,217,66,.35); text-align:center; font:700 17px "Playfair Display",Georgia,serif; }',
      '.ffc-nl { display:grid; grid-template-columns:minmax(0,140px) minmax(0,1fr) 34px; gap:2px 10px; align-items:center; }',
      '.ffc-nl button { min-height:44px; min-width:0; overflow-wrap:anywhere; border:0; border-radius:8px; background:none; padding:0 8px; text-align:left; font:600 15px Inter,sans-serif; color:var(--ink); cursor:pointer; }',
      '.ffc-nl button[aria-pressed="true"] { background:var(--ink); color:#fff; }',
      '.ffc-nl .t { height:10px; border-radius:5px; background:var(--parch2); overflow:hidden; } .ffc-nl .t b { display:block; height:100%; border-radius:5px; background:var(--ink); }',
      '.ffc-nl .n { text-align:right; font:700 15px Inter,sans-serif; font-variant-numeric:tabular-nums; }',
      '.ffc-lnk { border:0; background:none; padding:0; font:inherit; color:inherit; text-decoration:underline; cursor:pointer; min-height:44px; min-width:44px; text-align:left; }',
      '.ffc-dec { display:flex; gap:2px; align-items:flex-end; min-height:80px; margin:8px 0 2px; border-bottom:1px solid var(--hair); }',
      '.ffc-dec .c { flex:1 1 0; min-width:0; display:flex; flex-direction:column-reverse; align-items:center; gap:3px; }',
      '.ffc-dec i { width:14px; height:14px; border-radius:14px; background:var(--c); } .ffc-dec i.est { background:transparent; border:2px solid var(--c); }',
      '.ffc-decl { display:flex; gap:2px; overflow:visible; font:400 15px Inter,sans-serif; color:var(--muted); } .ffc-decl span { flex:1 1 0; min-width:0; text-align:center; white-space:nowrap; }',
      '.ffc-ul { padding-left:18px; font:400 15px/1.6 Inter,sans-serif; } .ffc-ul small { color:var(--muted); }',
      '.ffc-months { display:grid; grid-template-columns:repeat(6, minmax(0,1fr)); gap:6px; max-width:760px; } @media (min-width:760px){ .ffc-months { grid-template-columns:repeat(12, minmax(0,1fr)); } }',
      '.ffc-months button { min-height:60px; border:1px solid var(--hair); border-radius:10px; cursor:pointer; display:flex; flex-direction:column; align-items:center; justify-content:center; font:600 15px Inter,sans-serif; color:var(--ink); background:color-mix(in srgb, var(--ink) var(--t), #fff); }',
      '.ffc-months button.dk { color:#fff; } .ffc-months button b { font-size:20px; } .ffc-months button[aria-pressed="true"] { outline:3px solid var(--ink); outline-offset:1px; }',
      '.ffc-days { display:grid; grid-template-columns:repeat(7, minmax(0,1fr)); gap:4px; } @media (max-width:640px){ .ffc-days { grid-template-columns:repeat(4, minmax(0,1fr)); } }',
      '.ffc-days > div { min-height:58px; padding:4px 5px; border:1px solid var(--hair); border-radius:8px; background:#fff; font:400 15px/1.3 Inter,sans-serif; }',
      '.ffc-days > div.has { border-color:var(--ink); } .ffc-days > div > b { display:block; font-size:15px; color:var(--muted); }',
      '.ffc-days .x { display:block; margin-top:2px; overflow-wrap:anywhere; } .ffc-days .x i { display:inline-block; width:7px; height:7px; border-radius:7px; margin-right:4px; vertical-align:1px; }',
      '.ffc-tw { border:1px solid var(--hair); border-radius:12px; overflow-x:auto; background:#fff; }',
      '.ffc-t { width:100%; border-collapse:collapse; font:400 15px/1.45 Inter,sans-serif; } .ffc-t th, .ffc-t td { text-align:left; vertical-align:top; padding:8px 10px; border-top:1px solid var(--hair); }',
      '.ffc-t th { font-weight:600; font-size:15px; color:var(--muted); background:var(--parch2); border-top:0; }',
      '@media (max-width:600px){ .ffc-t thead { display:none; } .ffc-t tr { display:grid; padding:8px 0; border-top:1px solid var(--hair); } .ffc-t td { border:0; padding:2px 10px 2px 8.5em; } .ffc-t td::before { content:attr(data-l); float:left; width:8em; margin-left:-8em; font-weight:600; color:var(--muted); } .ffc-t td:empty { display:none; } }'
    ].join('\n');
    document.head.appendChild(s);
  }

  window.FFCharts = {
    VIEWS: VIEWS.map(function (v) { return v[0]; }),
    view: function (v) { v = OLD[v] || v; return RENDER[v] ? v : 'age'; },
    /* ctx: P (people in the chosen family), all (every person), E (Calendar events in the chosen branches), col, link, where,
       cards (binder page or ''), countries (old Countries chart html), after (hook after Countries draws), set (view id -> page url) */
    render: function (el, ctx) {
      css(); C = ctx; BY = {}; (ctx.all || ctx.P).forEach(function (p) { BY[p.id] = p; });
      var scope = ctx.P.map(function (p) { return p.id; }).join(',');
      if (scope !== S.scope) { S.scope = scope; S.age = null; S.year = null; S.name = null; }
      // CHART-PICK-22DEC: Back (or a reload) brings the same age, year, pair and table choice for this family (Founder QC item 2)
      var hs = history.state && history.state.ffc; if (hs && hs.scope === scope) ['age', 'year', 'a', 'b', 'name', 'tbl'].forEach(function (k) { if (hs[k] !== undefined) S[k] = hs[k]; });
      S.v = this.view(ctx.view);
      if (host !== el) { host = el; wire(); try { new ResizeObserver(function () { if (host && host.clientWidth !== fitW) fitPick(); }).observe(host); } catch (e) {} if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitPick); }
      draw(true);
      return S.v;
    }
  };
})();
