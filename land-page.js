/* One family move, or one graveyard, at a time (2 Jan 2027, Halley picked "The same, with Play and Map style"): the layout
   of Across the ocean (across-page.css) on the journeys over land and on Family graveyards. The map is framed on the one
   that is open, its account is beside it, and the list opens in the same reading place. Play runs only when pressed.
   Identical in every family archive. The words come from the page's own data: window.HISTORIC (moves, with the facts of
   tools/land_facts.json) or window.GRAVEYARDS. A move may have one place or none (no line, no Play) and any fact may be
   missing. Its year may be in words (w), it may pass through places between (via), and it may name people with no card of
   their own (plain) or, in its story, a child born once the family was there (born), who is not among the travellers. The page sets ACROSS_CFG first, and calls JM.filter() to start and when the branches or family lines change. */
(function () {
  'use strict';
  var L = window.DISCOVERY_LAND, CFG = window.ACROSS_CFG, H = window.HISTORIC, Y = window.GRAVEYARDS, LM = window.JM_LOCAL || null, SH = LM || window.JM_LAND || null, MD = window.FF_MAP_DETAIL || {};
  var $ = function (id) { return document.getElementById(id); }, UNIT = H ? 'move' : 'graveyard';
  var P = function (t) { return window.FFPlace && t ? window.FFPlace.short(t) : t || ''; };
  // L.merc: the web map's projection, when a tile style is picked (journey-styles)
  function ll(lat, lng) { return L.merc ? [(lng - L.lng0) * L.k, (L.merc(L.lat1) - L.merc(lat)) * L.k] : [(lng - L.lng0) * L.k, L.lat1 - lat]; }
  function num(v) { return typeof v === 'number' && isFinite(v); }

  // ---------- JM_DATA: the shape the branch links, the four-family split and tools/map_layers_14dec.js read ----------
  function years(a, b) { return !a ? '' : a === b || !b ? String(a) : a + ' to ' + b; }
  function move(m) {
    var a = num(m.flat) && num(m.flon) ? ll(m.flat, m.flon) : null, b = num(m.tlat) && num(m.tlon) ? ll(m.tlat, m.tlon) : null, pts = [], N = 24, k;
    var mid = (m.via || []).map(function (v) { return { n: v.n, p: ll(v.lat, v.lon), t: v.t }; }), way = [a].concat(mid.map(function (v) { return v.p; }), [b]).filter(Boolean);
    var j = { id: 'mv-' + m.id.toLowerCase(), group: m.group, title: m.who, y0: m.y0, y1: m.y1, when: m.w || years(m.y0, m.y1), w: m.w, from: m.from, to: m.to, plain: m.plain || [],
      text: m.line, facts: m.facts || [], people: m.people || [], born: m.born || [], pids: (m.people || []).map(function (p) { return p.pid; }) };
    if (m.route) {   // the usual route of its time: the vehicle changes along it
      j.theory = true; j.pts = m.route.map(function (q) { return ll(q[0], q[1]); }); j.modes = m.modes;
      j.art = m.y0 < 1800 ? { sail: m.y0 < 1700 ? 'w14' : 'w15' } : null; j.guess = m.modes.map(function () { return true; });
    } else {
      way.forEach(function (q, i) { var o = way[i - 1]; if (!o) pts.push(q); else for (k = 1; k <= N; k++) pts.push([o[0] + (q[0] - o[0]) * k / N, o[1] + (q[1] - o[1]) * k / N]); });
      j.theory = m.dashed; j.pts = pts; j.modes = pts.slice(1).map(function () { return m.way || 'mark'; }); j.art = null; j.guess = pts.slice(1).map(function () { return m.dashed; });
    }
    j.at = [a && { n: m.from, p: a, k: 'from' }].concat(mid, b && { n: m.to, p: b, k: 'to' }).filter(Boolean);
    var f = LM && LM.far && LM.far[j.id]; if (f) { j.far = f; if (f.href) j.facts = j.facts.concat([['The crossing', f.say, f.href]]); }
    return j;
  }
  function yard(s, seen) {
    var n = s.people.length, SURE = { 'Working Theory': 'From a family tree', 'Probable': 'Probable' }, two = seen[s.place] > 1 && CFG.groups[s.group];
    var said = function (p) { return p.text + (SURE[p.sure] ? ' (' + SURE[p.sure].toLowerCase() + ')' : ''); };
    var facts = s.people.map(function (p) { return [p.n + (p.y ? ', died ' + p.y : ''), said(p)]; });
    s.people.forEach(function (p) { if (p.link) facts.push([p.n, p.link[0], p.link[1]]); });
    var title = window.FFPlace ? FFPlace.full(s.place) : s.place, at = ll(s.lat, s.lon);
    return { id: s.id, group: s.group, title: title, y0: s.y0, y1: s.y1, when: years(s.y0, s.y1), eyebrow: s.town ? 'Pin at the town, not the graveyard' : 'Pin at the graveyard',
      from: (two ? CFG.groups[s.group][0] + ' branch, ' : '') + (n === 1 ? (two ? 'one burial' : 'One burial') : n + ' burials'), to: '', text: '', facts: facts,
      people: s.people.map(function (p) { return { n: p.n, href: 'wheel.html?person=' + p.pid }; }), pids: s.people.map(function (p) { return p.pid; }),
      theory: false, pts: [at], modes: [], art: null, guess: [], at: [{ n: title, p: at }], town: s.town,
      dead: s.people.map(function (p) { return { n: p.n, href: 'wheel.html?person=' + p.pid, y: p.y, t: said(p), link: p.link }; }) };
  }
  var seen = {}; if (Y) Y.stops.forEach(function (s) { seen[s.place] = (seen[s.place] || 0) + 1; });
  window.JM_DATA = { groups: CFG.groups, unit: UNIT, journeys: H ? H.moves.map(move) : Y.stops.map(function (s) { return yard(s, seen); }) };
  var J = window.JM_DATA.journeys, G = window.JM_DATA.groups;   // branch-share.js may have cut it, and the four-family split re-keyed it
  // oldest first; the ones with no year last
  var ORDER = J.map(function (j, i) { return [j.y0 || 9999, i, j]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; });

  var shown = ORDER.slice(), cur = null, stop = -1, pre = '', first = true;
  var card = $('card'), list = $('a-list'), svg = $('map'), stops = $('a-stops'), open = $('a-open'), prev = $('a-prev'), next = $('a-next'), read = $('a-read'), live = $('fstatus'), kin = $('a-kin'), facts = $('a-facts'), body = $('a-body'), play = $('a-play'), year = $('year');
  function el(t, cls, text) { var e = document.createElement(t); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function link(text, href) { var l = el('a', '', text); l.href = href; if (/^https?:/.test(href)) { l.target = '_blank'; l.rel = 'noopener'; } return l; }
  function find(id) { return shown.filter(function (j) { return j.id === id; })[0]; }
  function asked() { var q = new URLSearchParams(location.search); return q.get('j') || q.get('trip') || q.get('boat'); }
  function start() {
    var p = new URLSearchParams(location.search).get('person');
    return find(asked()) || (p && shown.filter(function (j) { return j.pids.indexOf(p) >= 0; })[0]) || shown[0] || null;
  }

  function ends(j, to) { return [P(j.from), P(j.to)].filter(Boolean).join(to); }   // a move with no known start names only where they went

  // ---------- the account ----------
  function drawCard() {
    card.innerHTML = ''; if (!cur) return;
    var a = el('article', 'jm'), h = el('h2', '', cur.title), w = el('p', 'a-when'), at = ends(cur, ', to ');
    h.id = 'a-title'; h.tabIndex = -1; a.appendChild(h);
    if (cur.when) w.appendChild(el('b', '', cur.when)); if (cur.when && at) w.appendChild(document.createTextNode(' · ')); w.appendChild(document.createTextNode(at)); a.appendChild(w);
    if (cur.text) a.appendChild(el('p', 'j-tx', cur.text));
    var go = cur.facts.filter(function (f) { return f[0] === 'The whole story' && f[2]; })[0];
    if (go) { var g = el('p', 'a-links'); g.appendChild(link(go[1], go[2])); a.appendChild(g); }
    if (cur.dead) {
      var ul = el('ul', 'a-dead');
      cur.dead.forEach(function (p) {
        var li = el('li'), n = el('p'); n.appendChild(link(p.n, p.href)); if (p.y) n.appendChild(document.createTextNode(', died ' + p.y)); li.appendChild(n);
        li.appendChild(el('p', '', p.t)); if (p.link) { var x = el('p'); x.appendChild(link(p.link[0], p.link[1])); li.appendChild(x); } ul.appendChild(li);
      });
      a.appendChild(ul);
    }
    card.appendChild(a);
  }
  function words(t, lead) {
    var p = el('p'), m = /^At the time: ?/.exec(t); if (lead || m) { p.appendChild(el('b', '', 'At the time:')); p.appendChild(document.createTextNode(' ')); }
    t = m ? t.slice(m[0].length) : t; p.appendChild(document.createTextNode(m || lead ? t.charAt(0).toUpperCase() + t.slice(1) : t)); return p;
  }
  // the same four boxes as on Across the ocean; how long it took sits with how far
  var FAR = 'How far', LONG = 'How long it took';
  function drawFacts() {
    if (!facts) return; facts.innerHTML = ''; if (!cur) return;
    var box = [], last = null, src = [], by = {};
    cur.facts.forEach(function (f) {
      if (f[0] === 'The whole story' || f[0] === 'The crossing' || !f[1]) return;
      if (f[0] === 'About the times') { src.push(f); return; }
      if (f[0] === 'At the time') { if (last) last.p.push([f[1], true]); return; }
      if (f[0] === LONG && by[FAR]) { last = by[FAR]; last.t = 'How far and how long'; last.p.push([f[1]]); return; }
      last = by[f[0]] = { t: f[0], p: [[f[1]]] }; box.push(last);
    });
    var all = cur.people.filter(function (p) { return (cur.born || []).indexOf(p.pid) < 0; }).concat((cur.plain || []).map(function (n) { return { n: n }; })), who = by['Who travelled'] || by.Who;
    if (all.length && !who) box.unshift(who = { t: 'Who travelled', p: [] });
    if (!box.length) return;
    var dl = el('dl', 'jm' + (all.length > 1 ? ' many' : '')); dl.dataset.n = box.length;
    box.forEach(function (b) {
      var d = el('div'), dd = el('dd'); d.appendChild(el('dt', '', b.t));
      if (b === who && all.length) { var w = el('p', 'j-who'); all.forEach(function (p) { w.appendChild(p.href ? link(p.n, p.href) : el('span', 'plain', p.n)); }); dd.appendChild(w); }
      b.p.forEach(function (x) { if (b === who && all.length === 1 && x[0].replace(/\.$/, '') === all[0].n) return; dd.appendChild(words(x[0], x[1])); }); d.appendChild(dd); dl.appendChild(d);
    });
    facts.appendChild(dl);
    if (src.length) { var s = el('p', 'a-src', 'About the times: '); src.forEach(function (f, i) { if (i) s.appendChild(document.createTextNode('; ')); s.appendChild(f[2] ? link(f[1], f[2]) : document.createTextNode(f[1])); }); facts.appendChild(s); }
  }
  // other moves of the same people or the same surname in the branch
  function names(j) { return j.title.replace(/\([^)]*\)/g, '').replace(/ in [A-Z].*/, '').split(/&| and /).map(function (t) { return t.replace(/[’']s? (family|parents)\b.*|\b(family|and (family|children))\b.*/, '').trim().split(' ').pop().replace(/s$/, ''); }).filter(function (w) { return w.length > 2 && /^[A-Z]/.test(w); }); }
  function drawKin() {
    if (!kin) return; var me = cur && names(cur), ul = kin.querySelector('ul');
    var ks = cur ? shown.filter(function (j) { return j !== cur && j.group === cur.group && (j.pids.some(function (p) { return cur.pids.indexOf(p) >= 0; }) || names(j).some(function (w) { return me.indexOf(w) >= 0; })); }) : [];
    if (ks.length > 4) { var i = ORDER.indexOf(cur); ks = ks.sort(function (a, b) { return Math.abs(ORDER.indexOf(a) - i) - Math.abs(ORDER.indexOf(b) - i); }).slice(0, 4).sort(function (a, b) { return ORDER.indexOf(a) - ORDER.indexOf(b); }); }
    kin.hidden = !ks.length; ul.innerHTML = '';
    ks.forEach(function (j) {
      var li = el('li'), l = el('a'), u = new URL(location.href); u.searchParams.set('j', j.id); l.href = u.search; l.appendChild(el('b', '', j.title)); l.appendChild(el('span', '', j.when || 'Year unknown'));
      l.addEventListener('click', function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); mode(false); choose(j); show(); $('a-title').focus({ preventScroll: true }); });
      li.appendChild(l); ul.appendChild(li);
    });
  }
  function drawStops() {
    if (Y) { $('a-fine').textContent = cur && cur.town ? 'The pin is at the town, not the graveyard.' : 'The pin is at the graveyard.'; return; }
    stops.innerHTML = ''; if (!cur) return;
    var two = cur.at.length > 1, b = cur.y1 || cur.y0;
    cur.at.forEach(function (p, i) {
      var li = el('li'), t = el('span'), x = el('button'), say = p.t || (p.k === 'from' ? (two ? 'Where they left from' : '') : cur.w ? cur.w.replace(/^By /, 'There by ') : b ? 'There by ' + b : 'Where they went');
      x.type = 'button'; x.setAttribute('aria-pressed', String(stop === i)); x.appendChild(el('i', 'a-n', String(i + 1)));
      t.appendChild(el('b', '', P(p.n))); if (say) t.appendChild(el('span', '', say)); x.appendChild(t);
      x.addEventListener('click', function () { halt(); stop = stop === i ? -1 : i; press(); drawMap(); });
      li.appendChild(x); stops.appendChild(li);
    });
    $('a-fine').hidden = !two;
  }
  function press() { Array.prototype.forEach.call(stops.querySelectorAll('button'), function (x, k) { x.setAttribute('aria-pressed', String(k === stop)); }); }

  // ---------- the map ----------
  var NS = 'http://www.w3.org/2000/svg';
  function sv(t, at, par) { var e = document.createElementNS(NS, t); Object.keys(at || {}).forEach(function (k) { e.setAttribute(k, at[k]); }); if (par) par.appendChild(e); return e; }
  function line(ps) { return ps.length ? 'M' + ps.map(function (p) { return p[0].toFixed(3) + ' ' + p[1].toFixed(3); }).join('L') : ''; }
  function lines(ls, shut) { return ls.map(function (r) { return line(r.map(function (q) { return ll(q[0], q[1]); })) + (shut ? 'Z' : ''); }).join(''); }
  // The drawing stays one element for good: the map styles lay their tiles under it and follow it (journey-styles)
  sv('rect', { x: 0, y: 0, width: '100%', height: '100%', 'class': 'j-sea' }, svg);
  var world = sv('g', { 'class': 'j-world', transform: 'translate(0 0) scale(1)' }, svg), over = sv('g', {}, svg), ride = sv('g', { 'aria-hidden': 'true' }, svg);
  sv('path', { d: SH ? SH.land.map(function (p) { return lines(p, true); }).join('') : L.d, 'class': 'j-land', 'fill-rule': 'evenodd' }, world);
  var det = sv('g', { 'class': 'j-local' }, world), rivers = [], borders = [], states = null;
  if (SH) {
    if (SH.lakes.length) sv('path', { 'class': 'j-lake', d: lines(SH.lakes, true) }, det);
    states = sv('path', { 'class': 'j-states', d: lines(SH.states) }, det);
  }
  (LM ? LM.rivers : MD.rivers || []).forEach(function (r) { sv('path', { 'class': 'j-river', d: lines(r.lines) }, det); var n = LM ? r.name : r.lab ? r.name + ' River' : ''; if (n) rivers.push([n, [].concat.apply([], r.lines).map(function (q) { return ll(q[0], q[1]); })]); });
  (LM ? [] : MD.borders || []).forEach(function (b) { borders.push([sv('path', { 'class': 'j-border', d: lines([b.pts]) }, det), b]); });
  if (LM && LM.roads.length) sv('path', { 'class': 'j-oldroad', d: lines(LM.roads.map(function (r) { return r.pts; })) }, world);
  // names to find your way by: [name, latitude, longitude, from year, to year]
  var WIDE = [['United States', 39.5, -98.5, 1776], ['Canada', 56, -105, 1867]], LANDS = /^(Norway|Sweden|Denmark|England|Scotland|Ireland|Germany|Poland|Finland|France|Iceland|Holy|Russian)/;
  var AREAS = [['Maine', 45.3, -69.2, 1820], ['Vermont', 44.3, -72.75, 1760], ['New Hampshire', 43.9, -71.5, 0], ['Massachusetts', 42.35, -72.3, 0], ['Connecticut', 41.6, -72.7, 0], ['New York', 43, -75.5, 0], ['Pennsylvania', 41, -77.6, 0], ['New Jersey', 40.1, -74.6, 0],
    ['Maryland', 39.4, -76.9, 0], ['Virginia', 37.5, -78.6, 0], ['West Virginia', 38.7, -80.7, 1863], ['North Carolina', 35.6, -79.2, 0], ['South Carolina', 33.9, -80.9, 0], ['Georgia', 32.8, -83.4, 0], ['Tennessee', 35.8, -86.3, 1796], ['Kentucky', 37.5, -85.2, 1792], ['Ohio', 40.3, -82.8, 1803], ['Indiana', 40, -86.2, 1816],
    ['Illinois', 40.1, -89.2, 1818], ['Michigan', 43.5, -84.7, 1837], ['Wisconsin', 44.6, -89.9, 1848], ['Minnesota', 46.1, -94.6, 1858], ['Iowa', 42.1, -93.5, 1846], ['Missouri', 38.4, -92.5, 1821], ['Arkansas', 34.8, -92.4, 1836], ['Kansas', 38.5, -98.4, 1861], ['Nebraska', 41.5, -99.7, 1867], ['Oklahoma', 35.6, -97.5, 1907], ['Texas', 31.5, -99.2, 1845],
    ['Dakota Territory', 45.9, -100.3, 1861, 1888], ['North Dakota', 47.4, -100.4, 1889], ['South Dakota', 44.5, -100.3, 1889], ['Montana', 47, -109.5, 1889], ['Wyoming', 43, -107.5, 1890], ['Colorado', 39, -105.5, 1876], ['Idaho', 44.2, -114.6, 1890], ['Washington Territory', 47.4, -120.3, 1853, 1888], ['Washington', 47.4, -120.3, 1889], ['Oregon', 43.9, -120.6, 1859], ['California', 37, -119.6, 1850],
    ['Alberta', 54.3, -114.6, 1905], ['Saskatchewan', 53.6, -106, 1905], ['Manitoba', 52.5, -98, 1870], ['Ontario', 49.5, -86.5, 1867], ['Quebec', 50.5, -72.5, 1867], ['British Columbia', 54, -124.5, 1871],
    ['Norway', 61.6, 9.2, 0], ['Sweden', 60.9, 15, 0], ['Denmark', 56.1, 9.3, 0], ['England', 52.7, -1.6, 0], ['Scotland', 56.8, -4.4, 0], ['Ireland', 53.3, -7.9, 0], ['Germany', 51.2, 10.4, 1871], ['Poland', 52.1, 19.3, 1918], ['Finland', 63, 26.5, 1917], ['France', 47, 2.5, 0], ['Iceland', 64.9, -18.6, 0],
    ['Holy Roman Empire', 50.9, 11.2, 0, 1806], ['Poland-Lithuania', 52.4, 24.6, 1569, 1795], ['Russian Empire', 55.2, 36.5, 1721, 1917]];
  (LM && LM.states_at || []).forEach(function (s) { var n = s[0].toLowerCase().replace(/\b\w/g, function (c) { return c.toUpperCase(); }); AREAS.unshift([n, s[1], s[2], n === 'Kentucky' || n === 'Tennessee' ? 1790 : n === 'Nebraska' ? 1854 : n === 'Montana' ? 1864 : 0]); });

  var NOW = null;   // the frame as drawn: {S, path, s}
  function drawMap() {
    if ($('a-whole')) $('a-whole').hidden = stop < 0 || !cur;
    over.textContent = ''; if (!cur) return;
    var W = svg.clientWidth, Hh = svg.clientHeight; if (!W || !Hh) return;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + Hh);
    var big = document.documentElement.classList.contains('ff-big'), fs = big ? 18 : 15, A = cur.at, path = cur.pts.length > 1 ? cur.pts : [];
    var far = cur.far && LM && path.length, nw, se, lb = [0, 0, L.w, L.h];
    if (SH) { nw = ll(SH.box[3], SH.box[0]); se = ll(SH.box[2], SH.box[1]); lb = [nw[0], nw[1], se[0], se[1]]; }
    var see = A.length ? A.map(function (p) { return p.p; }).concat(path) : [];
    if (stop >= 0 && A[stop]) see = [A[stop].p];
    if (far) { nw = ll(LM.frame[3], LM.frame[0]); se = ll(LM.frame[2], LM.frame[1]); if (path.length) { if (path[0][0] > se[0]) se[0] = Math.min(lb[2], se[0] + (se[0] - nw[0]) * 0.14); else if (path[0][0] < nw[0]) nw[0] = Math.max(lb[0], nw[0] - (se[0] - nw[0]) * 0.14); } see = [nw, se]; }
    // no known place: the whole area of the page
    if (!see.length) { var bx = (H || Y).box; see = [ll(bx[3], bx[0]), ll(bx[2], bx[1])]; }
    var X = see.map(function (p) { return p[0]; }), V = see.map(function (p) { return p[1]; });
    var x0 = Math.min.apply(null, X), x1 = Math.max.apply(null, X), y0 = Math.min.apply(null, V), y1 = Math.max.apply(null, V);
    var pad = far ? 8 : Math.min(84, W * 0.13), least = Y ? 7 : stop >= 0 ? 4 : 3.4;
    var s = Math.min((W - 2 * pad) / Math.max(x1 - x0, least), (Hh - 2 * (far ? 8 : Math.min(56, Hh * 0.18))) / Math.max(y1 - y0, least));
    s = Math.max(s, Math.min(W / (lb[2] - lb[0]), Hh / (lb[3] - lb[1])));
    // stay on the drawn land and sea; a frame larger than that is centred on it
    var keep = function (c, a, b, half) { return b - a < 2 * half ? (a + b) / 2 : Math.min(Math.max(c, a + half), b - half); };
    var cx = keep((x0 + x1) / 2, lb[0], lb[2], W / 2 / s), cy = keep((y0 + y1) / 2, lb[1], lb[3], Hh / 2 / s);
    var S = function (p) { return [(p[0] - cx) * s + W / 2, (p[1] - cy) * s + Hh / 2]; };
    world.setAttribute('transform', 'translate(' + (W / 2 - cx * s).toFixed(2) + ' ' + (Hh / 2 - cy * s).toFixed(2) + ') scale(' + s.toFixed(4) + ')');
    var line2 = path.map(S), real = A.map(function (p) { return S(p.p); });
    if (far && line2.length) {   // a start far outside the drawn land comes in from the edge of the map
      var z = line2[line2.length - 1], o = line2[0], t = 1, m = 26;
      [[o[0] - z[0], m - z[0], W - m - z[0]], [o[1] - z[1], m - z[1], Hh - m - z[1]]].forEach(function (c) { if (c[0] > 0) t = Math.min(t, c[2] / c[0]); else if (c[0] < 0) t = Math.min(t, c[1] / c[0]); });
      var e0 = [z[0] + (o[0] - z[0]) * t, z[1] + (o[1] - z[1]) * t]; real[0] = e0;
      line2 = line2.map(function (q, i) { var f = i / (line2.length - 1); return [e0[0] + (z[0] - e0[0]) * f, e0[1] + (z[1] - e0[1]) * f]; });
    }
    NOW = { path: line2 };
    var labs = sv('g', { 'class': 'a-areas', 'aria-hidden': 'true' }, over), under = sv('g', {}, over);
    if (line2.length) { var d = 'M' + line2.map(function (q) { return q[0].toFixed(1) + ' ' + q[1].toFixed(1); }).join('L'); sv('path', { d: d, 'class': 'a-case' }, under); sv('path', { d: d, 'class': 'a-path' + (cur.guess[0] ? '' : ' sure') }, under); }
    var boxes = [], small = [], R = big ? 14 : 12;
    // the other graveyards, small; a tap on one opens it
    if (Y) { NOW.near = []; var was = {}; shown.forEach(function (j) { var q = S(j.at[0].p), k = q.map(Math.round).join(); if (j === cur || q[0] < 0 || q[1] < 0 || q[0] > W || q[1] > Hh) return; NOW.near.push([q, j]); if (Math.hypot(q[0] - real[0][0], q[1] - real[0][1]) < 2 || was[k]) return; was[k] = 1; sv('circle', { cx: q[0], cy: q[1], r: 6, 'class': 'a-dot' }, under); small.push([q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8]); }); }
    // numbered dots, as on Across the ocean: neighbours move apart, with a line back to the place
    var dots = real.map(function (q) { return q.slice(); }), inside = real.map(function (q) { return q[0] >= 0 && q[1] >= 0 && q[0] <= W && q[1] <= Hh; });
    for (var turn = 0; turn < 12; turn++) dots.forEach(function (o, i) { dots.slice(i + 1).forEach(function (q, n) {
      if (!inside[i] || !inside[i + 1 + n]) return; var dx = q[0] - o[0], dy = q[1] - o[1], g = Math.hypot(dx, dy), mv = (2 * R + 8 - g) / 2; if (mv <= 0.1) return;
      if (g < 0.5) { dx = 1; dy = 0; g = 1; } o[0] -= dx / g * mv; o[1] -= dy / g * mv; q[0] += dx / g * mv; q[1] += dy / g * mv;
    }); });
    dots.forEach(function (q, i) { if (!inside[i]) return; q[0] = Math.min(Math.max(q[0], R + 3), W - R - 3); q[1] = Math.min(Math.max(q[1], R + 3), Hh - R - 3); });
    var cross = function (b, o) { return b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]; }, onSmall = function (b) { return small.some(function (o) { return cross(b, o); }); };
    var hit = function (b) { return b[0] < 4 || b[1] < 4 || b[2] > W - 4 || b[3] > Hh - 4 || boxes.some(function (o) { return cross(b, o); }); };
    var onPath = function (b) { return line2.some(function (q, i) { if (!i) return false; var o = line2[i - 1]; for (var k = 0; k <= 6; k++) { var x = o[0] + (q[0] - o[0]) * k / 6, y = o[1] + (q[1] - o[1]) * k / 6; if (x > b[0] - 4 && x < b[2] + 4 && y > b[1] - 4 && y < b[3] + 4) return true; } return false; }); };
    var tags = sv('g', {}, over), marks = sv('g', {}, over);
    dots.forEach(function (q, i) {
      if (!inside[i]) return; var t0 = real[i]; boxes.push([q[0] - R - 2, q[1] - R - 2, q[0] + R + 2, q[1] + R + 2]);
      if (Math.hypot(q[0] - t0[0], q[1] - t0[1]) > R) { sv('path', { d: 'M' + t0 + 'L' + q, 'class': 'a-lead' }, under); sv('circle', { cx: t0[0], cy: t0[1], r: 3, 'class': 'a-true' }, under); }
      sv('circle', { cx: q[0], cy: q[1], r: R, 'class': 'a-dot' + (i === stop ? ' on' : '') }, marks);
      sv('text', { x: q[0], y: q[1], dy: '.36em', 'text-anchor': 'middle', 'class': 'a-num', style: 'font-size:' + (big ? 17 : 15) + 'px' }, marks).textContent = Y ? shown.indexOf(cur) + 1 : i + 1;
    });
    dots.forEach(function (q, i) {
      if (!inside[i]) return;
      var g = sv('g', { 'class': 'a-name' }, tags), box = sv('rect', {}, g), t = sv('text', { style: 'font-size:' + fs + 'px' }, g); t.textContent = far && !i ? cur.far.label : P(A[i].n).split(',')[0];
      var w = t.getComputedTextLength() + 14, h = fs + 9, e = R + 4, r = null, under1 = Math.max(6, Math.min(W - 6 - w, q[0] - w / 2)) - q[0];
      // under the dot, then over it, then beside it; clear of the line first
      var tries = [[under1, e + h], [under1, -e], [e, h / 2], [-e - w, h / 2], [0, e + h], [-w, e + h], [0, -e], [-w, -e], [under1, e + h + 24], [under1, -e - 24]], n = tries.length;
      for (var k = 0; k < 2 * n; k++) { var a = tries[k % n]; r = [q[0] + a[0], q[1] + a[1] - h, q[0] + a[0] + w, q[1] + a[1]]; if (!hit(r) && (k >= n || !(onPath(r) || onSmall(r)))) break; r = null; }
      if (!r) { g.remove(); return; }   // no room: the name is in the list below with the same number
      boxes.push(r);
      Object.entries({ x: r[0], y: r[1], width: w, height: h, rx: 7 }).forEach(function (a) { box.setAttribute(a[0], a[1]); });
      t.setAttribute('x', r[0] + 7); t.setAttribute('y', r[1] + h / 2); t.setAttribute('dy', '.35em');
    });
    // states, countries and rivers, where there is room
    var yr = Y ? 9999 : cur.y1 || cur.y0 || 9999, done = {}, put = function (n, p, cls, shifts) {
      var t = sv('text', { 'class': cls, 'text-anchor': 'middle', style: 'font-size:' + fs + 'px' }, labs); t.textContent = n; var w = t.getComputedTextLength() + 10;
      for (var k = 0; k < shifts.length; k++) { var x = p[0] + shifts[k][0], y = p[1] + shifts[k][1], b = [x - w / 2, y - fs, x + w / 2, y + 7]; if (hit(b) || onPath(b) || onSmall(b)) continue; t.setAttribute('x', x); t.setAttribute('y', y); boxes.push(b); return true; }
      t.remove(); return false;
    };
    // a wide map names countries, a close one states; a name moves a little to find room, but never off its own place
    var give = Math.min(46, s * 1.3), near = [[0, 0], [0, 14], [0, -14], [0, 26], [0, -26], [0, 46], [0, -46]].filter(function (m) { return Math.abs(m[1]) <= give; });
    if (states) states.style.display = s < (LM ? 10 : 14) ? 'none' : '';
    (s < (LM ? 10 : 14) ? WIDE.concat(AREAS.filter(function (a) { return LANDS.test(a[0]); })) : AREAS).forEach(function (a) { if (done[a[0]] || yr < a[3] || (a[4] && yr > a[4])) return; done[a[0]] = put(a[0], S(ll(a[1], a[2])), 'a-area', near); });
    rivers.forEach(function (r) {
      var v = r[1].map(S).filter(function (q) { return q[0] > 60 && q[0] < W - 60 && q[1] > 30 && q[1] < Hh - 20; }); if (v.length < 3) return;
      [0.5, 0.25, 0.75].some(function (f) { return put(r[0], v[Math.floor(v.length * f)], 'j-lab j-d-river', [[0, 5]]); });
    });
    borders.forEach(function (b) { var on = yr >= b[1].years[0] && yr <= b[1].years[1]; b[0].style.display = on ? '' : 'none'; if (on && b[1].lab) put(b[1].name, S(ll(b[1].lab[0], b[1].lab[1])), 'j-lab j-d-border', [[0, 0], [0, 20], [0, -20]]); });
    svg.setAttribute('aria-label', 'Map for ' + cur.title + '. ' + (Y ? (cur.town ? 'The pin is at the town, not the graveyard.' : 'The pin is at the graveyard.') : A.map(function (p, i) { return (i + 1) + ', ' + P(p.n); }).join('; ') + (A.length ? '. The same places are in the list.' : 'The place is not known.')));
    if (trip) ahead();
  }
  if (Y) svg.addEventListener('click', function (e) {
    if (!NOW || !NOW.near) return;
    var r = svg.getBoundingClientRect(), z = r.width / svg.clientWidth, x = (e.clientX - r.left) / z, y = (e.clientY - r.top) / z, best = null, d = 22;
    NOW.near.forEach(function (n) { var k = Math.hypot(n[0][0] - x, n[0][1] - y); if (k < d) { d = k; best = n[1]; } });
    if (best) { mode(false); choose(best); live.textContent = best.title; }
  });

  // ---------- Play: the open move, once, only when asked ----------
  var still = matchMedia('(prefers-reduced-motion: reduce)'), trip = null;
  function ease(x) { return x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; }
  function halt() { if (trip) { cancelAnimationFrame(trip.raf); trip = null; } ride.textContent = ''; svg.classList.remove('riding'); if (year) year.hidden = true; label(); }
  function label() {
    if (!play) return; var on = trip && !trip.paused;
    play.firstElementChild.textContent = on ? '❚❚' : '▶'; play.lastElementChild.textContent = on ? 'Pause' : trip ? 'Play on' : 'Play this move';
    play.hidden = still.matches; play.style.visibility = cur && cur.pts.length > 1 ? '' : 'hidden';
  }
  function ahead() {   // draw the traveller where the trip stands, on the map as it is now
    var ps = NOW.path, cum = [0], i, f = ease(Math.min(1, trip.t / trip.dur)); for (i = 1; i < ps.length; i++) cum.push(cum[i - 1] + Math.hypot(ps[i][0] - ps[i - 1][0], ps[i][1] - ps[i - 1][1]));
    var d = f * cum[cum.length - 1]; for (i = 0; i < ps.length - 2 && cum[i + 1] < d; i++);
    var g = (d - cum[i]) / (cum[i + 1] - cum[i] || 1), x = ps[i][0] + (ps[i + 1][0] - ps[i][0]) * g, y = ps[i][1] + (ps[i + 1][1] - ps[i][1]) * g, way = (cur.modes && cur.modes[i]) || 'mark', sym = (cur.art && cur.art[way]) || way;
    var dd = 'M' + ps.slice(0, i + 1).concat([[x, y]]).map(function (q) { return q[0].toFixed(1) + ' ' + q[1].toFixed(1); }).join('L');
    trip.cas.setAttribute('d', dd); trip.trail.setAttribute('d', dd);
    if (sym !== trip.sym) { trip.sym = sym; trip.use.setAttribute('href', '#v-' + sym); }
    var ex = ps[ps.length - 1][0] - ps[i][0]; if (Math.abs(ex) > 4) trip.face = ex < 0 ? -1 : 1;
    trip.car.setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ') scale(' + 1.7 * (way === 'mark' ? 1 : trip.face) + ' 1.7)');
    if (year && !cur.w && cur.y1 > cur.y0) { year.hidden = false; year.textContent = Math.round(cur.y0 + (cur.y1 - cur.y0) * f); }
  }
  function tick(now) {
    if (!trip || trip.paused) return; trip.t += Math.min(50, now - (trip.last || now)); trip.last = now; ahead();
    if (trip.t >= trip.dur) { halt(); live.textContent = 'The move has finished'; return; }
    trip.raf = requestAnimationFrame(tick);
  }
  if (play) play.addEventListener('click', function () {
    if (trip) { trip.paused = !trip.paused; trip.last = 0; if (!trip.paused) trip.raf = requestAnimationFrame(tick); label(); return; }
    if (!cur || cur.pts.length < 2 || still.matches) return;
    if (stop >= 0) { stop = -1; press(); drawMap(); }
    var ps = NOW.path, n = 0; for (var i = 1; i < ps.length; i++) n += Math.hypot(ps[i][0] - ps[i - 1][0], ps[i][1] - ps[i - 1][1]);
    ride.textContent = ''; svg.classList.add('riding');
    trip = { t: 0, dur: Math.max(3600, Math.min(11000, 1600 + n * 9)), face: 1, cas: sv('path', { 'class': 'j-trail-case' }, ride), trail: sv('path', { 'class': 'j-trail' }, ride), car: sv('g', { 'class': 'j-car' }, ride) };
    trip.use = sv('use', { x: -12, y: -10 }, trip.car); label(); trip.raf = requestAnimationFrame(tick);
    var r = svg.getBoundingClientRect(); if (r.top < 0) svg.scrollIntoView({ block: 'nearest', behavior: 'auto' });
  });
  if (still.addEventListener) still.addEventListener('change', halt);
  // the map-style button comes from the engine as a round icon: give it its words
  (function name(n) { var b = document.querySelector('.a-ctl .jsty-btn'); if (b) { if (!b.querySelector('span')) b.appendChild(el('span', '', 'Map style')); } else if (n) setTimeout(name, 60, n - 1); })(100);

  // ---------- one of many ----------
  function step(btn, j) {
    btn.setAttribute('aria-disabled', j ? 'false' : 'true');
    btn.setAttribute('aria-label', j ? (btn === prev ? 'Previous ' : 'Next ') + UNIT + ': ' + j.title : (btn === prev ? 'No previous ' : 'No next ') + UNIT);
  }
  function draw() {
    halt(); var i = shown.indexOf(cur);
    drawCard(); drawFacts(); drawStops(); drawKin(); drawMap(); tab();
    $('a-pos').textContent = cur ? (i + 1) + ' of ' + shown.length : '';
    step(prev, shown[i - 1]); step(next, i < 0 ? null : shown[i + 1]);
    Array.prototype.forEach.call(list.querySelectorAll('button'), function (b) { if (cur && b.dataset.id === cur.id) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
  }
  function tab() {
    var t = document.title; if (pre && t.indexOf(pre) === 0) t = t.slice(pre.length);
    pre = cur ? cur.title + (cur.when ? ', ' + cur.when : '') + ' · ' : ''; document.title = pre + t;
  }
  window.addEventListener('load', function () { tab(); setTimeout(tab, 600); });
  function choose(j) { cur = j; stop = -1; draw(); address(); }
  function address() {
    if (!cur) return; var u = new URL(location.href); ['trip', 'boat', 'person'].forEach(function (k) { u.searchParams.delete(k); });
    u.searchParams.set('j', cur.id); history.replaceState(history.state, '', u);
  }
  function go(d) { var j = shown[shown.indexOf(cur) + d]; if (!j) return; mode(false); choose(j); live.textContent = j.title; }
  prev.addEventListener('click', function () { go(-1); });
  next.addEventListener('click', function () { go(1); });
  if ($('a-whole')) $('a-whole').addEventListener('click', function () { var n = stop; stop = -1; press(); drawMap(); var b = stops.querySelectorAll('button')[n]; if (b) b.focus({ preventScroll: true }); });

  // ---------- the list, in the same reading place ----------
  function era(y) { if (!y) return 'Year unknown'; if (y < 1800) return Math.floor(y / 100) * 100 + 's'; var a = Math.floor(y / 20) * 20; return a + 's and ' + (a + 10) + 's'; }
  function drawList() {
    list.innerHTML = ''; var last = null, ul = null, few = shown.length < 8, h = el('h2', '', Y ? 'Choose a graveyard' : 'Choose a family move'); h.id = 'a-list-h'; h.tabIndex = -1; list.appendChild(h);
    shown.forEach(function (j) {
      var e = few ? '' : era(j.y0); if (e !== last) { if (e) list.appendChild(el('h3', 'a-h', e)); ul = el('ul'); list.appendChild(ul); last = e; }
      var li = el('li'), b = el('button'), g = G[j.group]; b.type = 'button'; b.dataset.id = j.id; if (g) b.style.setProperty('--g', g[1]);
      b.appendChild(el('b', '', j.title)); b.appendChild(el('span', '', [j.when, ends(j, ' to ')].filter(Boolean).join(' · ')));
      b.addEventListener('click', function () { choose(j); mode(false); show(); $('a-title').focus({ preventScroll: true }); });
      li.appendChild(b); ul.appendChild(li);
    });
  }
  function mode(l) { list.hidden = !l; card.hidden = l; body.classList.toggle('listing', l); open.setAttribute('aria-expanded', String(l)); }
  function show() { var r = read.getBoundingClientRect(); if (r.top < 0 || r.top > innerHeight * 0.45) read.scrollIntoView({ block: 'start', behavior: 'auto' }); }
  open.addEventListener('click', function () {
    mode(list.hidden); show(); if (list.hidden) return;
    var b = list.querySelector('[aria-current]'); if (b) { b.focus({ preventScroll: true }); b.scrollIntoView({ block: 'nearest', behavior: 'auto' }); }
  });
  list.addEventListener('keydown', function (e) { if (e.key === 'Escape') { mode(false); open.focus(); } });

  // ---------- branches and family lines ----------
  function filter(g) {
    var many = [].concat(g), want = first && asked();
    shown = ORDER.filter(function (j) { return (j.groups || [j.group]).some(function (k) { return many.indexOf(k) >= 0; }); });
    // an address always opens its own move, whichever branches were picked last time
    var w = want && !find(want) && ORDER.filter(function (j) { return j.id === want; })[0];
    if (w) shown = ORDER.filter(function (j) { return j === w || shown.indexOf(j) >= 0; });
    var moved = !cur || shown.indexOf(cur) < 0; if (moved) { cur = start(); stop = -1; }
    $('a-none').hidden = shown.length > 0; body.hidden = !shown.length; open.hidden = !shown.length;
    drawList(); draw(); if (moved) address(); first = false;
    live.textContent = shown.length ? '' : 'No ' + UNIT + 's here yet';
  }
  window.JM = { filter: filter };
  if (window.ResizeObserver) new ResizeObserver(function () { drawMap(); }).observe(svg); else window.addEventListener('resize', drawMap);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawMap);
})();
