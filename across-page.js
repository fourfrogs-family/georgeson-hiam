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
      text: plain(c.note), facts: (c.src ? [['From', c.src]] : []).concat(c.slug ? [['The whole story', 'Who travelled, the ship and why', 'across.html?j=' + c.slug]] : []), pids: c.ppl.slice(), pts: pts, theory: true, guess: pts.slice(1).map(function () { return true; }), acc: c,
      people: c.ppl.map(function (id) { return person(c, id); }).filter(Boolean) };
  });
  function person(c, id) { var n = by[id] ? clean(by[id].n) : (c.names || {})[id]; return n ? { n: n, href: 'wheel.html?person=' + id } : null; }
  window.JM_DATA = { groups: CFG.groups, unit: 'journey', journeys: J };
  J = window.JM_DATA.journeys;   // branch-share.js may have cut it, and the four-family split re-keyed it
  var G = window.JM_DATA.groups;

  var ORDER = J.filter(function (j) { return !j.undated; }).concat(J.filter(function (j) { return j.undated; }).sort(function (a, b) { return a.title.localeCompare(b.title); }));
  var shown = ORDER.slice(), cur = null, stop = -1, listing = false;
  var card = $('card'), list = $('a-list'), svg = $('map'), stops = $('a-stops'), open = $('a-open'), prev = $('a-prev'), next = $('a-next'), read = $('a-read'), live = $('fstatus'), kin = $('a-kin'), facts = $('a-facts'), body = $('a-body'), pre = '', first = true;
  function el(t, cls, text) { var e = document.createElement(t); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function find(id) { return shown.filter(function (j) { return j.id === id || j.acc.slug === id || (j.acc.alias || []).indexOf(id) >= 0; })[0]; }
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
    // c.top: the record this page stands on, where no sailing date is known (2 Jan 2027, Council)
    var top = c.top || [c.y ? c.when : (c.tree ? 'Family tree' : 'Sailing year unknown'), c.y ? c.line : (c.tree ? 'Sailing year unknown' : c.line)];
    when.appendChild(el('b', '', top[0])); when.appendChild(document.createTextNode(' · ' + top[1]));
    a.appendChild(when);
    [c.note, c.more].forEach(function (t) { if (t) a.appendChild(words('j-tx', t)); });
    if (c.src) a.appendChild(el('p', 'a-src', 'From: ' + c.src));
    if (c.links && c.links.length) { var lk = el('p', 'a-links'); c.links.forEach(function (x) { var l = el('a', '', x[0]); l.href = x[1]; lk.appendChild(l); }); a.appendChild(lk); }
    var near = (c.with || []).map(function (w) { var p = person(c, w[0]); return p && { n: p.n, rel: w[1], href: p.href }; }).filter(Boolean);
    if (near.length) { a.appendChild(el('h3', 'a-h', 'Their family')); a.appendChild(chips(near)); }
    card.appendChild(a);
  }

  function words(cls, t, lead) {
    var p = el('p', cls); if (lead) { p.appendChild(el('b', '', lead)); p.appendChild(document.createTextNode(' ')); }
    t.split('*').forEach(function (x, i) { p.appendChild(i % 2 ? el('em', '', x) : document.createTextNode(x)); }); return p;
  }
  function chips(ps) { var w = el('p', 'j-who'); ps.forEach(function (p) { var l = el(p.href ? 'a' : 'span', p.href ? '' : 'plain', p.n + (p.rel ? ', ' + p.rel : '')); if (p.href) l.href = p.href; w.appendChild(l); }); return w; }
  // The same four questions on every journey (1 Jan 2027, Halley): what this family's records say first, then what was
  // usual at the time under its own heading, so the two are never mixed
  function drawFacts() {
    var c = cur ? cur.acc : {}, f = c.facts || {}, dl = el('dl', cur && cur.people.length > 4 ? 'jm many' : 'jm'); facts.innerHTML = '';
    [['who', 'Who travelled'], ['ship', 'The ship'], ['time', 'How long it took'], ['why', 'Why they moved']].forEach(function (r) {
      var v = f[r[0]] || {}, ps = cur && r[0] === 'who' ? cur.people.concat((c.plain || []).map(function (n) { return { n: n }; })) : [];   // c.plain: named in the account, with no card of their own
      if (!v.t && !v.u && !ps.length) return;
      var d = el('div'), dd = el('dd'); d.appendChild(el('dt', '', v.h || r[1]));   // v.h: the records name these people but no passage
     
      if (ps.length) dd.appendChild(chips(ps));
      if (v.t) dd.appendChild(words('', v.t));
      if (v.u) dd.appendChild(words('a-then', v.u, 'At the time:'));
      d.appendChild(dd); dl.appendChild(d);
    });
    if (dl.children.length) facts.appendChild(dl);
    if (c.bg && c.bg.length) {
      var bg = el('p', 'a-src', 'About the times and the ships: ');
      c.bg.forEach(function (x, i) { if (i) bg.appendChild(document.createTextNode('; ')); if (!x[1]) { bg.appendChild(document.createTextNode(x[0])); return; } var l = el('a', '', x[0]); l.href = x[1]; l.target = '_blank'; l.rel = 'noopener'; bg.appendChild(l); });
      facts.appendChild(bg);
    }
  }
  // other journeys on the same route, beside the places
  function drawKin() {
    var ks = cur && cur.acc.rt ? shown.filter(function (j) { return j !== cur && j.acc.rt === cur.acc.rt; }) : [], ul = kin.querySelector('ul');
    kin.hidden = !ks.length; ul.innerHTML = ''; if (!ks.length) return;
    $('a-kin-h').textContent = 'More from ' + cur.acc.rt;
    ks.forEach(function (j) {
      var li = el('li'), l = el('a'); l.href = '?j=' + (j.acc.slug || j.id); l.appendChild(el('b', '', j.title)); l.appendChild(el('span', '', j.when || 'Year unknown'));
      l.addEventListener('click', function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); mode(false); choose(j); show(); $('a-title').focus({ preventScroll: true }); });
      li.appendChild(l); ul.appendChild(li);
    });
  }

  // ---------- the stops, in order ----------
  function tree(p) { return cur.acc.tree || p.k === 'tree'; }
  function hollow(p) { return tree(p) || p.k === 'told' || p.k === 'maybe'; }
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
    if (P.some(function (p) { return !hollow(p); })) key.push(['<circle cx="13" cy="6" r="5" class="k-dot"/>', 'Recorded place']);
    [[tree, 'Family tree'], [function (p) { return !tree(p) && p.k === 'told'; }, 'Family’s account'], [function (p) { return p.k === 'maybe'; }, 'Probable match']].forEach(function (k) {
      if (P.some(k[0])) key.push(['<circle cx="13" cy="6" r="4.5" class="k-told"/>', k[1]]);
    });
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
    // Numbered dots, the same as the list below (31 Dec 2026, Halley): neighbours move apart, with a line back to the place
    var R = big ? 14 : 12, real = P.map(function (p) { return S(xy(p.at)); }), dots = real.map(function (q) { return q.slice(); });
    var inside = real.map(function (q) { return q[0] >= 0 && q[1] >= 0 && q[0] <= W && q[1] <= H; });
    for (var n = 0; n < 60; n++) {
      dots.forEach(function (q, i) { for (var j = i + 1; j < dots.length; j++) { if (!inside[i] || !inside[j]) continue; var o = dots[j], dx = o[0] - q[0], dy = o[1] - q[1], g = Math.hypot(dx, dy), m = (2 * R + 3 - g) / 2; if (m <= 0.05) continue; if (g < 0.5) { dx = 1; dy = 0.4; g = Math.hypot(dx, dy); } q[0] -= dx / g * m; q[1] -= dy / g * m; o[0] += dx / g * m; o[1] += dy / g * m; } });
      dots.forEach(function (q, i) { if (!inside[i]) return; q[0] = Math.min(Math.max(q[0], R + 3), W - R - 3); q[1] = Math.min(Math.max(q[1], R + 3), H - R - 3); });
    }
    var boxes = []; dots.forEach(function (q, i) { if (inside[i]) boxes.push([q[0] - R - 2, q[1] - R - 2, q[0] + R + 2, q[1] + R + 2]); });
    var hit = function (b) { return b[0] < 4 || b[1] < 4 || b[2] > W - 4 || b[3] > H - 4 || boxes.some(function (o) { return b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]; }); };
    var under = sv('g', {}, svg), names = sv('g', {}, svg), marks = sv('g', {}, svg);
    P.forEach(function (p, i) {
      if (!inside[i]) return;
      var q = dots[i], t0 = real[i];
      if (Math.hypot(q[0] - t0[0], q[1] - t0[1]) > R) { sv('path', { d: 'M' + t0 + 'L' + q, 'class': 'a-lead' }, under); sv('circle', { cx: t0[0], cy: t0[1], r: 3, 'class': 'a-true' }, under); }
      sv('circle', { cx: q[0], cy: q[1], r: R, 'class': 'a-dot' + (hollow(p) ? ' told' : '') + (i === stop ? ' on' : '') }, marks);
      var num = sv('text', { x: q[0], y: q[1], dy: '.36em', 'text-anchor': 'middle', 'class': 'a-num', style: 'font-size:' + (big ? 17 : 15) + 'px' }, marks); num.textContent = i + 1;
    });
    P.map(function (p, i) { return i; }).sort(function (a, b) { return (b === stop) - (a === stop); }).forEach(function (i) {
      if (!inside[i]) return;
      var q = dots[i], g = sv('g', { 'class': 'a-name' }, names), box = sv('rect', {}, g), t = sv('text', { style: 'font-size:' + fs + 'px' }, g); t.textContent = P[i].n.split(',')[0];
      var w = t.getComputedTextLength() + 14, h = fs + 9, e = R + 4, tries = [[e, h / 2], [-e - w, h / 2], [-w / 2, -e], [-w / 2, e + h], [0, -e], [-w, -e], [0, e + h], [-w, e + h]], r;
      [34, 58, 82].forEach(function (k) { tries.push([e, -k + h], [-e - w, -k + h], [e, k], [-e - w, k], [-w / 2, -k], [-w / 2, k + h]); });
      // a name touching two numbers would be unclear: take a spot with a line first
      var far = function (o, b) { return Math.hypot(Math.max(b[0] - o[0], 0, o[0] - b[2]), Math.max(b[1] - o[1], 0, o[1] - b[3])); };
      var unclear = function (b, k) { return k < 8 && dots.some(function (o, j) { return j !== i && inside[j] && far(o, b) < far(q, b) + 6; }); };
      for (var k = 0, n = tries.length; k < 2 * n; k++) { var a = tries[k % n]; r = [q[0] + a[0], q[1] + a[1] - h, q[0] + a[0] + w, q[1] + a[1]]; if (!hit(r) && (k >= n || !unclear(r, k))) break; r = null; }
      k = k % n;
      if (!r) { g.remove(); return; }   // no room: the name is in the list below with the same number
      boxes.push(r);
      Object.entries({ x: r[0], y: r[1], width: w, height: h, rx: 7 }).forEach(function (a) { box.setAttribute(a[0], a[1]); });
      t.setAttribute('x', r[0] + 7); t.setAttribute('y', r[1] + h / 2); t.setAttribute('dy', '.35em');
      if (k > 7) sv('path', { d: 'M' + q[0] + ' ' + q[1] + 'L' + Math.max(r[0] + 6, Math.min(q[0], r[2] - 6)) + ' ' + (r[1] > q[1] ? r[1] : r[3] < q[1] ? r[3] : (r[1] + r[3]) / 2), 'class': 'a-lead' }, under);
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
    drawCard(); drawFacts(); drawStops(); drawKin(); drawMap();
    tab();
    $('a-pos').textContent = cur ? (i + 1) + ' of ' + shown.length : '';
    step(prev, shown[i - 1]); step(next, i < 0 ? null : shown[i + 1]);
    Array.prototype.forEach.call(list.querySelectorAll('button'), function (b) { if (cur && b.dataset.id === cur.id) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
  }
  // the browser tab names the journey, in front of the page's own title (the shared header writes that one as it loads)
  function tab() {
    var t = document.title; if (pre && t.indexOf(pre) === 0) t = t.slice(pre.length);
    pre = cur ? cur.title + (cur.when ? ', ' + cur.when : '') + ' · ' : ''; document.title = pre + t;
  }
  window.addEventListener('load', function () { tab(); setTimeout(tab, 600); });
  function choose(j) {
    cur = j; stop = -1; draw(); address();
  }
  // every journey has its own address, from the first one shown (1 Jan 2027, Halley); the older ids still open it
  function address() {
    if (!cur) return;
    var u = new URL(location.href); u.searchParams.set('j', cur.acc.slug || cur.id); u.searchParams.delete('person'); history.replaceState(history.state, '', u);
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
  function mode(l) { listing = l; list.hidden = !l; card.hidden = l; body.classList.toggle('listing', l); open.setAttribute('aria-expanded', String(l)); }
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
    // a journey's own address always opens it, whichever branches were picked last time
    var want = first && new URLSearchParams(location.search).get('j'), w = want && !find(want) && ORDER.filter(function (j) { return j.id === want || j.acc.slug === want || (j.acc.alias || []).indexOf(want) >= 0; })[0];
    if (w) shown = ORDER.filter(function (j) { return j === w || shown.indexOf(j) >= 0; });
    var moved = !cur || shown.indexOf(cur) < 0; if (moved) { cur = start(); stop = -1; }
    $('a-none').hidden = shown.length > 0; $('a-body').hidden = !shown.length; open.hidden = !shown.length;
    drawList(); draw(); if (moved) address(); first = false;
    live.textContent = shown.length ? '' : 'No journeys here yet';
  }
  window.JM = { filter: filter };
  if (window.ResizeObserver) new ResizeObserver(function () { drawMap(); }).observe(svg); else window.addEventListener('resize', drawMap);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawMap);
})();

// 1 Jan 2027: each journey's own story and address
