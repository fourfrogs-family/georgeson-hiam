/* Across the ocean (30 Dec 2026, Council review): one family passage at a time. A still map framed on the places the
   records name, the account beside it, and the list of journeys in the same reading place. No playback, no moving ship,
   no camera flight. Identical in every family archive; the accounts come from DISCOVERY_CROSSINGS
   (tools/across_accounts.json, written by tools/across_accounts.js). The page's own small script sets ACROSS_CFG first
   and calls JM.filter() to start, and again when the branches or family lines change. */
(function () {
  'use strict';
  var L = window.DISCOVERY_LAND, C = window.DISCOVERY_CROSSINGS || [], CFG = window.ACROSS_CFG, by = {};
  (window.DISCOVERY_PEOPLE || []).forEach(function (p) { by[p.id] = p; });
  var $ = function (id) { return document.getElementById(id); };
  function xy(at) { return [(at[1] - L.lng0) * L.k, L.lat1 - at[0]]; }
  function plain(t) { return String(t || '').replace(/\*/g, ''); }   // *Suevia* = a ship's name, in italics on the card
  function clean(n) { return String(n).replace(/"[^"]*" /, ''); }
  // a long leg bows a little, so nobody takes it for a track that was followed
  function arc(a, b) {
    var dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy), n = d > 12 ? 16 : 1, c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (n > 1 ? d * 0.16 : 0)], out = [];
    for (var i = 0; i <= n; i++) { var t = i / n, u = 1 - t; out.push([u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]]); }
    return out;
  }
  function join(ps) { return ps.reduce(function (r, p, i) { return i ? r.concat(arc(ps[i - 1], p).slice(1)) : [p]; }, []); }

  // JM_DATA keeps the shape the branch links, the four-family split and tools/map_layers_14dec.js read
  var J = C.map(function (c) {
    var pts = join(c.places.filter(function (p) { return p.k !== 'area'; }).map(function (p) { return xy(p.at); }));
    return { id: c.id, group: c.b, title: c.who, when: c.w || (c.y ? String(c.y) : ''), y0: c.y || 0, y1: c.y || 0, undated: !c.y, from: c.from, to: c.to,
      text: plain(c.note), facts: c.src ? [['From', c.src]] : [], pids: c.ppl.slice(), pts: pts, theory: true, guess: pts.slice(1).map(function () { return true; }), acc: c,
      people: c.ppl.map(function (id) { return person(c, id); }).filter(Boolean) };
  });
  function person(c, id) { var n = by[id] ? clean(by[id].n) : (c.names || {})[id]; return n ? { n: n, href: 'wheel.html?person=' + id } : null; }
  window.JM_DATA = { groups: CFG.groups, unit: 'journey', journeys: J };
  J = window.JM_DATA.journeys;   // branch-share.js may have cut it, and the four-family split re-keyed it
  var G = window.JM_DATA.groups;

  var ORDER = J.filter(function (j) { return !j.undated; }).concat(J.filter(function (j) { return j.undated; }).sort(function (a, b) { return a.title.localeCompare(b.title); }));
  var shown = ORDER.slice(), cur = null, stop = -1, listing = false;
  var card = $('card'), list = $('a-list'), svg = $('map'), stops = $('a-stops'), open = $('a-open'), prev = $('a-prev'), next = $('a-next'), read = $('a-read'), live = $('fstatus'), hist = $('a-hist'), more = $('a-hist-more');
  // The history (31 Dec 2026, Halley: it got lost at the bottom): under the account; a phone shows two lines and Read more
  more.addEventListener('click', function () { var o = hist.classList.toggle('open'); more.setAttribute('aria-expanded', String(o)); more.textContent = o ? 'Show less' : 'Read more'; });
  function el(t, cls, text) { var e = document.createElement(t); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function find(id) { return shown.filter(function (j) { return j.id === id || (j.acc.alias || []).indexOf(id) >= 0; })[0]; }
  function start() {
    var q = new URLSearchParams(location.search), p = q.get('person');
    return find(q.get('j')) || (p && shown.filter(function (j) { return j.pids.indexOf(p) >= 0; })[0]) || find(CFG.first) || shown.filter(function (j) { return j.acc.route; })[0] || shown[0] || null;
  }

  // ---------- the account ----------
  function drawCard() {
    card.innerHTML = '';
    if (!cur) return;
    var c = cur.acc, a = el('article', 'jm'), h = el('h2', '', cur.title), when = el('p', 'a-when');
    h.id = 'a-title'; h.tabIndex = -1; a.appendChild(h);
    when.appendChild(el('b', '', c.y ? c.when : (c.tree ? 'Family tree' : 'Sailing year unknown')));
    when.appendChild(document.createTextNode(' · ' + (c.y ? c.line : (c.tree ? 'Sailing year unknown' : c.line))));
    a.appendChild(when);
    [c.note, c.more].forEach(function (t) { if (!t) return; var p = el('p', 'j-tx'); t.split('*').forEach(function (x, i) { p.appendChild(i % 2 ? el('em', '', x) : document.createTextNode(x)); }); a.appendChild(p); });
    if (c.src) a.appendChild(el('p', 'a-src', 'From: ' + c.src));
    if (c.links && c.links.length) { var lk = el('p', 'a-links'); c.links.forEach(function (x) { var l = el('a', '', x[0]); l.href = x[1]; lk.appendChild(l); }); a.appendChild(lk); }
    var near = (c.with || []).map(function (w) { var p = person(c, w[0]); return p && { n: p.n, rel: w[1], href: p.href }; }).filter(Boolean);
    if (cur.people.length || near.length) {
      a.appendChild(el('h3', 'a-h', 'On the Wheel'));
      var who = el('p', 'j-who');
      cur.people.concat(near).forEach(function (p) { var l = el('a', '', p.n + (p.rel ? ', ' + p.rel : '')); l.href = p.href; who.appendChild(l); });
      a.appendChild(who);
    }
    card.appendChild(a);
  }

  // ---------- the stops, in order ----------
  function hollow(p) { return cur.acc.tree || p.k === 'told'; }
  function drawStops() {
    stops.innerHTML = '';
    if (!cur) return;
    cur.acc.places.forEach(function (p, i) {
      var li = el('li'), b = el('button'); b.type = 'button'; b.setAttribute('aria-pressed', String(stop === i));
      b.appendChild(el('i', 'a-n' + (hollow(p) ? ' told' : ''), String(i + 1)));
      var t = el('span'); t.appendChild(el('b', '', p.n)); t.appendChild(el('span', '', p.t)); b.appendChild(t);
      b.addEventListener('click', function () { stop = stop === i ? -1 : i; Array.prototype.forEach.call(stops.querySelectorAll('button'), function (x, k) { x.setAttribute('aria-pressed', String(k === stop)); }); drawMap(); });
      li.appendChild(b); stops.appendChild(li);
    });
    var P = cur.acc.places, key = [];
    if (P.some(function (p) { return !hollow(p) && p.k !== 'area'; })) key.push(['<circle cx="13" cy="6" r="5" class="k-dot"/>', 'Recorded place']);
    if (P.some(function (p) { return hollow(p) && p.k !== 'area'; })) key.push(['<circle cx="13" cy="6" r="4.5" class="k-told"/>', cur.acc.tree ? 'From the family tree' : 'From the family’s account']);
    if (cur.acc.route) key.push(['<path d="M1 6h24" class="k-path"/>', 'Approximate path']);
    var ul = $('a-key'); ul.innerHTML = '';
    key.forEach(function (k) { var li = el('li'); li.innerHTML = '<svg width="26" height="12" aria-hidden="true">' + k[0] + '</svg>'; li.appendChild(document.createTextNode(k[1])); ul.appendChild(li); });
    $('a-fine').hidden = !cur.acc.route;
  }

  // ---------- the map: one journey, framed at once ----------
  var NS = 'http://www.w3.org/2000/svg';
  function sv(t, at, par) { var e = document.createElementNS(NS, t); Object.keys(at || {}).forEach(function (k) { e.setAttribute(k, at[k]); }); if (par) par.appendChild(e); return e; }
  function drawMap() {
    $('a-whole').hidden = stop < 0 || !cur;
    svg.textContent = '';
    if (!cur) return;
    var W = svg.clientWidth, H = svg.clientHeight; if (!W || !H) return;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    var P = cur.acc.places, big = document.documentElement.classList.contains('ff-big'), fs = big ? 18 : 15;
    var line = (cur.acc.route || []).map(function (i) { return xy(P[i].at); }), path = line.length > 1 ? join(line) : [];
    var see = stop >= 0 ? [xy(P[stop].at)] : P.map(function (p) { return xy(p.at); }).concat(path);
    var x0 = Math.min.apply(null, see.map(function (p) { return p[0]; })), x1 = Math.max.apply(null, see.map(function (p) { return p[0]; })), y0 = Math.min.apply(null, see.map(function (p) { return p[1]; })), y1 = Math.max.apply(null, see.map(function (p) { return p[1]; }));
    var pad = Math.min(56, W * 0.1), s = Math.min((W - 2 * pad) / Math.max(x1 - x0, 9), (H - 2 * Math.min(40, H * 0.15)) / Math.max(y1 - y0, 9));
    var cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    // stay on the drawn land and sea
    cy = Math.min(Math.max(cy, H / 2 / s), Math.max(L.h - H / 2 / s, H / 2 / s)); cx = Math.min(Math.max(cx, W / 2 / s), Math.max(L.w - W / 2 / s, W / 2 / s));
    var S = function (p) { return [(p[0] - cx) * s + W / 2, (p[1] - cy) * s + H / 2]; };
    sv('rect', { width: W, height: H, 'class': 'j-sea' }, svg);
    sv('path', { d: L.d, 'class': 'j-land', transform: 'translate(' + (W / 2 - cx * s) + ' ' + (H / 2 - cy * s) + ') scale(' + s + ')' }, svg);
    if (path.length) { var d = 'M' + path.map(function (p) { var q = S(p); return q[0].toFixed(1) + ' ' + q[1].toFixed(1); }).join('L'); sv('path', { d: d, 'class': 'a-case' }, svg); sv('path', { d: d, 'class': 'a-path' }, svg); }
    var boxes = [], dots = P.map(function (p) { var q = S(xy(p.at)); if (p.k !== 'area') boxes.push([q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8]); return q; });
    var hit = function (b) { return b[0] < 4 || b[1] < 4 || b[2] > W - 4 || b[3] > H - 4 || boxes.some(function (o) { return b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]; }); };
    P.forEach(function (p, i) {
      var q = dots[i], area = p.k === 'area';
      if (q[0] < -20 || q[1] < -20 || q[0] > W + 20 || q[1] > H + 20) return;
      if (!area) sv('circle', { cx: q[0], cy: q[1], r: i === stop ? 9 : 6.5, 'class': 'a-dot' + (hollow(p) ? ' told' : '') + (i === stop ? ' on' : '') }, svg);
    });
    P.map(function (p, i) { return i; }).sort(function (a, b) { return (b === stop) - (a === stop); }).forEach(function (i) {
      var p = P[i], q = dots[i], area = p.k === 'area'; if (q[0] < 0 || q[1] < 0 || q[0] > W || q[1] > H) return;
      var t = sv('text', { 'class': 'j-lab', style: 'font-size:' + fs + 'px' }, svg); t.textContent = (i + 1) + ' ' + p.n.split(',')[0];
      var w = t.getComputedTextLength() + 6, h = fs + 6, tries = area ? [[-w / 2, h / 2]] : [], r;
      [[12, h / 2 - 2], [-12 - w, h / 2 - 2], [-w / 2, -12], [-w / 2, h + 10]].forEach(function (o) { tries.push(o); });
      [30, 52, 74].forEach(function (g) { tries.push([12, -g + h], [-12 - w, -g + h], [12, g], [-12 - w, g], [-w / 2, -g], [-w / 2, g + h]); });
      for (var k = 0; k < tries.length; k++) { r = [q[0] + tries[k][0], q[1] + tries[k][1] - h, q[0] + tries[k][0] + w, q[1] + tries[k][1]]; if (!hit(r)) break; r = null; }
      if (!r) { t.remove(); return; }   // no room: the stop is in the list below with the same number
      boxes.push(r); t.setAttribute('x', r[0] + 3); t.setAttribute('y', r[3] - 6);
      if (k > 4) { var ln = sv('path', { d: 'M' + q[0] + ' ' + q[1] + 'L' + Math.max(r[0], Math.min(q[0], r[2])) + ' ' + (r[1] > q[1] ? r[1] : r[3] < q[1] ? r[3] : q[1]), 'class': 'a-lead' }); svg.insertBefore(ln, svg.querySelector('.a-dot')); }
    });
    var at = S(xy([44, -40])); if (at[0] > 90 && at[0] < W - 90 && at[1] > 30 && at[1] < H - 16 && !hit([at[0] - 80, at[1] - 20, at[0] + 80, at[1] + 8])) { var o = sv('text', { x: at[0], y: at[1], 'class': 'j-lab sea', 'text-anchor': 'middle' }, svg); o.textContent = 'Atlantic Ocean'; }
    svg.setAttribute('aria-label', 'Map for ' + cur.title + '. ' + P.map(function (p, i) { return (i + 1) + ', ' + p.n; }).join('; ') + '. The same places are in the list.');
  }

  // ---------- one of many ----------
  function step(btn, j) {
    btn.setAttribute('aria-disabled', j ? 'false' : 'true');
    btn.setAttribute('aria-label', j ? (btn === prev ? 'Previous' : 'Next') + ' journey: ' + j.title : (btn === prev ? 'No previous journey' : 'No next journey'));
  }
  function draw() {
    var i = shown.indexOf(cur);
    drawCard(); drawStops(); drawMap();
    $('a-pos').textContent = cur ? (i + 1) + ' of ' + shown.length : '';
    step(prev, shown[i - 1]); step(next, i < 0 ? null : shown[i + 1]);
    Array.prototype.forEach.call(list.querySelectorAll('button'), function (b) { if (cur && b.dataset.id === cur.id) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
  }
  function choose(j) {
    cur = j; stop = -1; draw();
    var u = new URL(location.href); u.searchParams.set('j', j.id); u.searchParams.delete('person'); history.replaceState(history.state, '', u);
  }
  function go(d) { var j = shown[shown.indexOf(cur) + d]; if (!j) return; mode(false); choose(j); live.textContent = j.title; }
  prev.addEventListener('click', function () { go(-1); });
  next.addEventListener('click', function () { go(1); });
  $('a-whole').addEventListener('click', function () { var n = stop; stop = -1; drawStops(); drawMap(); var b = stops.querySelectorAll('button')[n]; if (b) b.focus({ preventScroll: true }); });

  // ---------- the list, in the same reading place ----------
  function era(y) { if (y < 1800) return Math.floor(y / 100) * 100 + 's'; if (y >= 1900) return '1900s to 1920s'; var a = Math.floor(y / 20) * 20; return a + 's and ' + (a + 10) + 's'; }
  function drawList() {
    list.innerHTML = ''; var last = null, ul = null, few = shown.length < 8;
    var h = el('h2', '', 'Choose a family journey'); h.id = 'a-list-h'; h.tabIndex = -1; list.appendChild(h);
    shown.forEach(function (j) {
      var e = j.undated ? 'Sailing year unknown' : few ? '' : era(j.y0);
      if (e !== last) { if (e) list.appendChild(el('h3', 'a-h', e)); ul = el('ul'); list.appendChild(ul); last = e; }
      var li = el('li'), b = el('button'), g = G[j.group]; b.type = 'button'; b.dataset.id = j.id; if (g) b.style.setProperty('--g', g[1]);
      b.appendChild(el('b', '', j.title));
      b.appendChild(el('span', '', [j.when, j.acc.also, g && g[0] + ' family'].filter(Boolean).join(' · ')));
      b.addEventListener('click', function () { choose(j); mode(false); show(); $('a-title').focus({ preventScroll: true }); });
      li.appendChild(b); ul.appendChild(li);
    });
  }
  function mode(l) { listing = l; list.hidden = !l; card.hidden = l; hist.hidden = l; open.setAttribute('aria-expanded', String(l)); }
  function show() { var r = read.getBoundingClientRect(); if (r.top < 0 || r.top > innerHeight * 0.45) read.scrollIntoView({ block: 'start', behavior: 'auto' }); }
  open.addEventListener('click', function () {
    mode(!listing); show();
    if (!listing) return;
    var b = list.querySelector('[aria-current]'); if (b) { b.focus({ preventScroll: true }); b.scrollIntoView({ block: 'nearest', behavior: 'auto' }); }
  });
  list.addEventListener('keydown', function (e) { if (e.key === 'Escape') { mode(false); open.focus(); } });

  // ---------- branches and family lines ----------
  function filter(g) {
    var many = [].concat(g);
    shown = ORDER.filter(function (j) { return (j.groups || [j.group]).some(function (k) { return many.indexOf(k) >= 0; }); });
    if (!cur || shown.indexOf(cur) < 0) { cur = start(); stop = -1; }
    $('a-none').hidden = shown.length > 0; $('a-body').hidden = !shown.length; open.hidden = !shown.length;
    drawList(); draw();
    live.textContent = shown.length ? '' : 'No journeys here yet';
  }
  window.JM = { filter: filter };
  if (window.ResizeObserver) new ResizeObserver(function () { drawMap(); }).observe(svg); else window.addEventListener('resize', drawMap);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawMap);
})();
