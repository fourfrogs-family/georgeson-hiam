/* Wheel person card in two levels, and the Wheel's controls in three groups (Council Wheel review, 14 Dec 2026, §1–5 and §7).
   Identical in every family archive (installed by tools/wheel_card_14dec.py; change all copies together).

   Level 1, "Meet this person": name, years, relationship, a one-line life summary, one family story, and only the ways in
   that have something behind them (stories, photographs, records, places, family, a real mystery). Level 2, "Explore
   their life": the full card the Wheel already draws, re-ordered and re-labelled, opened from Level 1 in the same panel.
   This file reads only what wheel.html already draws and its globals (ANCESTORS, BRANCHES, getImages, getLifeStops,
   STORY_PEOPLE, STORY_TEXT, renderDossier, selectAncestor, closeDossier, centreWheelOn ...). It changes no data.

   Look: the compact side panel (Halley's pick, 14 Dec 2026, over a 1970s album index card). */
(function () {
  'use strict';
  if (typeof renderDossier !== 'function' || !document.getElementById('dossier-content')) return;

  var esc = function (x) { return String(x == null ? '' : x).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  // One place-name rule (town + state or country). Pages without the place-names engine get the same shape from the sheet's form.
  var place = function (s) {
    if (!s) return '';
    if (window.FFPlace && FFPlace.short) return FFPlace.short(s);
    var town = String(s).split('(')[0].split(' / ')[0].trim().replace(/,$/, '');
    var last = (/\(([^()]*)\)\s*$/.exec(s) || [])[1] || '', st = last.split(',').pop().trim();
    if (/\b(Co\.|County|Twp\.)/.test(st) || st === town) st = '';
    return town.indexOf(',') < 0 && st ? town + ', ' + st : town;
  };
  // The name a visitor knows them by: a known-as name in quotes ("Bud", "Walt") beats the first name
  var firstName = function (p) { var k = /["“]([^"”]+)["”]/.exec(p.name || ''); if (k) return k[1].trim(); var g = String(p.given || p.name || '').replace(/["“”]/g, '').trim(); return (typeof ffCalled === 'function' ? ffCalled({ given: g, name: p.name || g, surname: p.surname, goesBy: p.goesBy }) : g.split(/\s+/)[0]) || 'them'; };   // NAMES-LEAD-31DEC
  var pron = function (p) { return p.sex === 'M' ? 'his' : p.sex === 'F' ? 'her' : 'their'; };
  var yearOf = function (d) {
    var s = String(d || '').trim(), y = /(\d{4})/.exec(s); if (!y) return '';
    var w = /^(c\.|ca\.?|about|abt\.?|circa|before|after|by(?=\s)|bef\.?|aft\.?)\s*/i.exec(s);
    return (w ? (/^(c|ca|abt|about|circa)/i.test(w[1]) ? 'about ' : /^bef/i.test(w[1]) ? 'before ' : /^by/i.test(w[1]) ? 'by ' : 'after ') : '') + y[1];
  };
  var cap = function (s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; };
  var isPhoto = function (im) { return /portrait|photo/i.test(String(im.type || '')); };

  // Research notes in plain words for visitors (Council §5: "14 June birth day is unsourced"). The sheet keeps the original.
  function plainNote(t) {
    return String(t)
      .replace(/\b(\d{1,2} [A-Z][a-z]+) birth ?day is unsourced\.?/g, 'The exact birthday ($1) has not been confirmed.')
      .replace(/\b([A-Za-z][\w ]{0,40}?) (?:is|are) unsourced\b/g, function (m, what) { return cap(what) + (/s$/.test(what) && !/ss$/.test(what) ? ' have' : ' has') + ' not been confirmed'; });
  }

  // ---------- children on the card (Halley, 15 Dec 2026: "his children ... on the card, not on the wheel") ----------
  // FAMILY[ahn].k holds the children who are not hidden. On the main Wheel the living children the keeper chose to name on
  // share links (script#card-children-data, from tools/branch_share_names.json) are added: names only, linked only when
  // that person is on this Wheel and not private. Share links already add them (branch-share hook). Nothing hidden is counted.
  (function () {
    if (typeof FAMILY === 'undefined' || (window.FFShare && FFShare.on)) return;
    var el = document.getElementById('card-children-data'), d;
    try { d = el && JSON.parse(el.textContent); } catch (e) { d = null; }
    if (!d) return;
    var byPid = {};
    Object.keys(ANCESTORS).forEach(function (k) { var q = ANCESTORS[k]; if (q && q.pid) byPid[q.pid] = q; });
    (d.families || []).forEach(function (g) {
      var list = (g.children || []).map(function (c) {
        if (!c.pid) return c.n ? { n: c.n, y: '' } : null;
        var nm = (d.people || {})[c.pid], q = byPid[c.pid];
        return nm && nm.name ? { n: nm.name, y: '', a: q && !q.private ? q.ahn : undefined } : null;
      }).filter(Boolean);
      (g.parents || []).forEach(function (pid) {
        var q = byPid[pid]; if (!q || q.private) return;
        var f = FAMILY[q.ahn] = Object.assign({}, FAMILY[q.ahn]), have = (f.k || []).map(function (x) { return x.n; });
        f.k = (f.k || []).concat(list.filter(function (c) { return have.indexOf(c.n) < 0; }));
      });
    });
  })();
  // Stay within the current share. Never join two people by display name.
  var trail = [], following = false;
  // Only use a single visible child as the anchor for a parent label or a correction.
  function visibleChild(ahn) {
    var a = Math.floor(ahn / 2);
    if (!readable(a)) return null;
    var child = ANCESTORS[a];
    if (a === 1 && /\s(?:&|and)\s|\bsiblings\b/i.test(child.name)) return null;
    return child;
  }
  function readable(a) {
    var q = ANCESTORS[a];
    return a > 0 && q && q.name && !q.private && (typeof underHome !== 'function' || underHome(a));
  }
  function slice(a) {
    return document.querySelector('#fan-svg path.wedge-path[data-ahn="' + a + '"]');
  }
  function neighbours(a) {
    var ring = Array.from(document.querySelectorAll('#fan-svg path.wedge-path')).map(function (el) {
      return +el.dataset.ahn;
    }).filter(function (n) {
      if (!readable(n) || getGen(n) !== getGen(a)) return false;
      var branch = getBranchForSlot(n);
      if (getGen(n) >= 3 && ((state.multiFilter.size && !state.multiFilter.has(branch)) ||
          (state.colorMode === 'branch' && state.activeFilter && state.activeFilter !== branch) ||
          (window.FFLines && !FFLines.keep([ANCESTORS[n].pid], String(branch || '').toLowerCase())))) return false;
      return true;
    }).sort(function (x,y) { return x-y; });
    var i = ring.indexOf(+a);
    if (i < 0 || ring.length < 2) return '';
    // Compact card (Halley 19 Dec): two small arrows that always sit in the same spot; the name is in the label and tooltip
    function arrow(n, prev) {
      var dir = prev ? 'Previous' : 'Next';
      if (!n) return '<button type="button" disabled aria-label="' + dir + ' in this generation: none">' + (prev ? '‹' : '›') + '</button>';
      var name = esc(ANCESTORS[n].name);
      return '<button type="button" data-wc-sel="' + n + '" aria-label="' + dir + ' in this generation, ' + name + '" title="' +
        dir + ': ' + name + '">' + (prev ? '‹' : '›') + '</button>';
    }
    return '<nav class="wc-ring" aria-label="Same generation">' + arrow(ring[i-1],true) + arrow(ring[i+1],false) + '</nav>';
  }
  function person(n) { return readable(n) ? {a:n,n:ANCESTORS[n].name} : null; }
  function rowsFor(a, extras) {
    return function row(title, entries, order) {
      var list = (entries || []).filter(function (c) {
        return c && c.n && !c.private && (!c.a || (+c.a !== a && readable(+c.a)));
      });
      if (!list.length) return '';
      if (order) list = byBirth(list);
      var names = list.map(function (c) {
        var attr = c.a ? 'data-wc-sel="' + (+c.a) + '"' : 'data-wc-extra="' +
          (extras.push({name:c.n, years:c.y, group:title})-1) + '"';
        return '<button type="button" class="wc-kid" ' + attr + '>' + esc(c.n) + '</button>';
      }).join('');
      // Halley 19 Dec: a long list sits in 2-3 columns (read down, then across) in birth order, never one long scroll
      return '<div class="wc-row' + (list.length > 3 ? ' wc-long' : '') + '"><strong>' + title + '</strong><div>' + names + '</div></div>';
    };
  }
  function familyRows(a, extras) {
    var f = typeof FAMILY !== 'undefined' && FAMILY[a] || {}, row = rowsFor(a, extras);
    var child = Math.floor(a/2), other = a%2 ? a-1 : a+1;
    var children = (f.k || []).slice();
    if (readable(child) && !children.some(function(c){return +c.a === child || c.n === ANCESTORS[child].name;})) children.unshift(person(child));
    var spouses = (marriages[ANCESTORS[a].pid] || []).filter(function(n){return readable(n.a) && ANCESTORS[n.a].pid === n.pid;});
    var rows = row('Parents',[person(a*2),person(a*2+1)]) +
      row(spouses.length > 1 ? 'Spouses' : 'Spouse',spouses.map(function(n){return person(n.a);})) +
      (a > 1 && !spouses.some(function(n){return n.a === other;}) ? row('Co-parent',[person(other)]) : '') +
      row('Children',children,1) + row('Siblings',f.s,1) + row('Half-siblings',f.h,1);
    return rows ? '<section class="wc-family" aria-label="Family">' + rows + '</section>' : '';
  }
  // AUNTS-UNCLES-31DEC (Council 31 Dec 2026, Halley "Yes, all four"): a brother, sister or child without a slice opens on a card
  // of their own. Who may appear, and every tie, comes only from this page's own FAMILY lists, so a shared part of the Wheel
  // never shows anyone it does not already name. Facts and memories: relatives-data.js (tools/relatives_31dec.py).
  var REL = window.FF_RELATIVES || { people: {}, memories: [] }, relKey = {}, relKin = null;
  Object.keys(REL.people).forEach(function (id) { var r = REL.people[id]; relKey[r.n + '|' + r.y] = id; });
  // someone who married a relative without a slice ("sp" in the data): shown wherever that relative is
  function mates(id) { return Object.keys(REL.people).filter(function (k) { return REL.people[k].sp === id || REL.people[id].sp === k; }); }
  function relId(c) { return relKey[c.n + '|' + (c.y || '')] || ''; }
  function kinOf(id) {   // [{a: slot, t: 's' | 'h' | 'k'}], brothers and sisters first
    if (!relKin) {
      relKin = {};
      Object.keys(typeof FAMILY !== 'undefined' ? FAMILY : {}).map(Number).sort(function (x, y) { return x - y; }).forEach(function (a) {
        if (!readable(a)) return;
        ['s','h','k'].forEach(function (t) { (FAMILY[a][t] || []).forEach(function (c) {
          var r = !c.a && !c.private && relId(c); if (!r) return;
          var l = relKin[r] = relKin[r] || [];
          if (!l.some(function (x) { return x.t === t && ANCESTORS[x.a].pid === ANCESTORS[a].pid; })) l.push({ a: a, t: t });
        }); });
      });
    }
    return (relKin[id] || []).slice().sort(function (x, y) { return 'shk'.indexOf(x.t) - 'shk'.indexOf(y.t); });
  }
  // "{P506:Sarah}" in a memory is a way to meet Sarah: a link when this Wheel shows them, plain words when it doesn't or it is their own card
  function nameLinks(t, self) {
    return esc(t).replace(/\{(P\d+):([^}]+)\}/g, function (_, id, n) {
      if (id === self) return n;
      var a = Object.keys(ANCESTORS).map(Number).filter(function (k) { return ANCESTORS[k].pid === id && readable(k); })[0];
      return a ? '<button type="button" class="wc-in" data-wc-sel="' + a + '">' + n + '</button>' : REL.people[id] && (kinOf(id).length || kinOf(REL.people[id].sp).length) ? '<button type="button" class="wc-in" data-wc-rel="' + id + '">' + n + '</button>' : n;
    });
  }
  function memoryHtml(id) {
    var l = REL.memories.filter(function (m) { return m.on.indexOf(id) >= 0; }).map(function (m) {
      return '<section class="wc-mem" aria-label="Family memory" tabindex="-1" data-wc-mem="' + esc(m.id) + '"><p class="wc-tell">' + nameLinks(m.text, id) + '</p>' + (m.by ? '<p>' + nameLinks(m.by, id) + '</p>' : '') +
        (m.src ? '<p>Source: ' + esc(m.src) + '</p>' : '') + '<div class="wc-memgo">' + (m.u ? '<a class="wc-link" data-wc-leave="1" href="' + esc(m.u) + '">Read the story</a>' : '') + '<button type="button" class="wc-link wc-memlink" data-wc-copy="' + esc(id) + '&amp;memory=' + esc(m.id) + '" aria-live="polite">Copy memory link</button></div></section>';
    });
    // one memory shows; the others wait behind one line, so the family rows stay near
    return (l[0] || '') + (l.length > 1 ? '<details class="wc-memmore"><summary>' + (l.length - 1) + (l.length > 2 ? ' more memories' : ' more memory') + '</summary>' + l.slice(1).join('') + '</details>' : '');
  }
  function relativeHtml(id, extras) {
    var r = REL.people[id], kin = kinOf(id), row = rowsFor(0, extras), first = kin[0];
    var word = function (t) { return t === 'k' ? (r.sx === 'm' ? 'Son' : r.sx === 'f' ? 'Daughter' : 'Child') : (t === 'h' ? 'Half-' : '') + (r.sx === 'm' ? 'brother' : r.sx === 'f' ? 'sister' : 'sibling'); };
    var cap = function (w) { return w.charAt(0).toUpperCase() + w.slice(1); };
    var sib = first && first.t === 's' ? FAMILY[first.a].s || [] : [], half = first && first.t === 's' ? FAMILY[first.a].h || [] : first && first.t === 'h' ? [person(first.a)] : [];
    var not = function (c) { return c && relId(c) !== id && (c.a || relId(c)); };   // someone who may be living has no entry, so a relative's card never names them
    var sum = [], at = function (v) { return /^Near /.test(v) ? ' n' + v.slice(1) : ' in ' + v; };
    if (r.by || r.bp) sum.push('Born' + (r.by ? ' ' + r.by : '') + (r.bp ? at(r.bp) : ''));
    if (r.dy || r.dp) sum.push('Died' + (r.dy ? ' ' + r.dy : '') + (r.dp ? at(r.dp) : ''));
    var wed = mates(id).map(function (k) { return { n: REL.people[k].n, y: REL.people[k].y }; });
    var rows = row('Parents', kin.filter(function (x) { return x.t === 'k'; }).map(function (x) { return person(x.a); })) + row('Spouse', wed) +
      row('Siblings', (first && first.t === 's' ? [person(first.a)] : []).concat(sib.filter(not)), 1) + row('Half-siblings', half.filter(not), 1);
    var add = '/add/?archive=GH&amp;person=' + encodeURIComponent(id) + '&amp;kind=';
    var tie = first ? cap(word(first.t)) + ' of ' + ANCESTORS[first.a].name : r.sp ? (r.sx === 'm' ? 'Husband' : r.sx === 'f' ? 'Wife' : 'Spouse') + ' of ' + REL.people[r.sp].n : '';
    return '<div class="wc-id"><div style="min-width:0;flex:1"><h2 tabindex="-1">' + esc(r.n) + '</h2>' +
      (sum.length ? '<p class="wc-sum">' + sum.map(function (v) { return '<span>' + esc(v) + '</span>'; }).join('') + '</p>' : r.y ? '<p class="wc-life">' + esc(r.y) + '</p>' : '') +
      '<p class="wc-anchor">' + esc([tie, r.job].filter(Boolean).join(' · ')) + '</p></div></div>' +
      memoryHtml(id) + (r.say ? '<section class="wc-mem" aria-label="About ' + esc(r.n) + '"><p class="wc-tell">' + esc(r.say) + '</p><p>Source: ' + esc(r.src) + '</p></section>' : '') +
      (rows ? '<section class="wc-family" aria-label="Family">' + rows + '</section>' : '') +
      '<div class="wc-acts"><button type="button" class="wc-btn" data-wc-copy="' + esc(id) + '" aria-live="polite">Copy link</button></div>' +
      (window.FFShare && FFShare.on ? '' : '<div class="wc-help" role="group" aria-label="Know something about ' + esc(r.n) + '?"><div>' +
        '<a class="wc-btn wc-dash" data-wc-leave="1" href="' + add + 'memory">Share a memory or photo</a>' +
        '<a class="wc-btn wc-dash" data-wc-leave="1" href="' + add + 'fix">Suggest a correction</a></div></div>');
  }
  function copyRelative(btn) {
    var url = location.origin + location.pathname + '?person=' + btn.getAttribute('data-wc-copy');
    var said = btn.dataset.wcSay = btn.dataset.wcSay || btn.textContent;
    var done = function (ok) { btn.textContent = ok ? 'Link copied' : 'The link wasn’t copied'; setTimeout(function () { btn.textContent = said; }, 2500); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(function () { done(true); }, function () { done(false); }); else done(false);
  }
  // Open one relative's card over the person they belong to. False when this Wheel doesn't name them.
  function openRelative(id) {
    var k = REL.people[id] && (kinOf(id)[0] || kinOf(REL.people[id].sp)[0]); if (!k) return false;
    selectAncestor(k.a, true);
    var root = document.querySelector('#dossier-content .wc-card, #dossier-content.wc-card') || document.querySelector('.wc-card');
    if (!root || !root.wcRelative) return false;
    root.wcRelative({ name: REL.people[id].n, years: REL.people[id].y, group: '' }, null);
    return true;
  }
  // "?person=P010&memory=uncle-roy": the card opens at that memory. A memory no longer there leaves the person's card as it is.
  function showMemory(id) {
    var m = [].filter.call(document.querySelectorAll('.wc-card [data-wc-mem="' + id + '"]'), function (x) { return (x.closest('details') || x).offsetParent; }).pop(); if (!m) return;
    if (m.closest('details')) m.closest('details').open = true;
    m.scrollIntoView({ block: m.offsetHeight > innerHeight * .4 ? 'start' : 'nearest' }); m.focus({ preventScroll: true });
  }
  // Birth order: the year in the list entry ("b. 1895", "1900–1931"), else the person's own birth date on the Wheel.
  // Undated people keep their recorded order and go after the dated ones.
  function byBirth(list) {
    var yr = function (c) {
      var m = /(\d{4})/.exec(String(c.y || '')) || (c.a && ANCESTORS[c.a] ? /(\d{4})/.exec(String(ANCESTORS[c.a].birthDate || ANCESTORS[c.a].lifespan || '')) : null);
      return m ? +m[1] : Infinity;
    };
    return list.map(function (c, i) { return { c: c, i: i, y: yr(c) }; })
      .sort(function (x, y) { return (x.y - y.y) || (x.i - y.i); }).map(function (x) { return x.c; });
  }
  // Level 2 lists (Siblings, Children): birth order, and the "your line" tag gives way to the years (visitor-text rule)
  function tidyL2Lists(root) {
    [].slice.call(root.querySelectorAll('.wc-l2 div[style*="columns"]')).forEach(function (box) {
      var items = [].slice.call(box.children);
      items.forEach(function (it) {
        [].slice.call(it.querySelectorAll('span')).forEach(function (sp) { if (/^\s*your line\s*$/i.test(sp.textContent)) sp.remove(); });
      });
      var yr = function (it) { var t = it.querySelector('.text-muted'), m = t && /(\d{4})/.exec(t.textContent); return m ? +m[1] : Infinity; };
      items.map(function (it, i) { return { it: it, i: i, y: yr(it) }; })
        .sort(function (x, y) { return (x.y - y.y) || (x.i - y.i); })
        .forEach(function (x) { box.appendChild(x.it); });
      box.classList.add('wc-l2-cols');
    });
  }
  // Only dated spouse links already recorded in this archive, checked against current IDs.
  var marriages = {};
  function bringIntoView(a) {
    var path = slice(a), d = path && path.__data__;
    if (!d || !path.getScreenCTM() || !svg.node().getScreenCTM()) return;
    var r = (d.innerR + d.outerR)/2, screen = new DOMPoint(r*Math.sin(d.midAngle),-r*Math.cos(d.midAngle)).matrixTransform(path.getScreenCTM());
    var box = svg.node().getBoundingClientRect(), edge = panel.getBoundingClientRect();
    var right = Math.min(box.right, edge.left > box.left + 160 ? edge.left : box.right);
    var bottom = Math.min(box.bottom, edge.top > box.top + 90 ? edge.top : box.bottom);
    if (screen.x >= box.left+16 && screen.x <= right-16 && screen.y >= box.top+16 && screen.y <= bottom-16) return;
    var inv = svg.node().getScreenCTM().inverse(), from = screen.matrixTransform(inv);
    var to = new DOMPoint((box.left+right)/2,(box.top+bottom)/2).matrixTransform(inv);
    svg.interrupt();
    var target = matchMedia('(prefers-reduced-motion: reduce)').matches ? svg : svg.transition().duration(240);
    target.call(zoomBehavior.translateBy,(to.x-from.x)/currentTransform.k,(to.y-from.y)/currentTransform.k);
  }
  function follow(a, n, back) {
    if (!readable(n)) return;
    if (back) trail.pop();
    else trail.push(a);
    following = true;
    try {
      if (slice(n)) selectAncestor(n,true);
      else {
        state.selectedAhn = n;
        renderDossier(n);
        applyVisualStates();
        syncSectionLinks();
      }
    } finally { following = false; }
    var heading = document.getElementById('wc-name');
    if (heading) heading.focus({preventScroll:true});
    requestAnimationFrame(function(){ if (state.selectedAhn === n) bringIntoView(n); });
  }
  // ---------- styles ----------
  var css = document.createElement('style');
  css.id = 'wheel-card-14dec-css';
  css.textContent = [
    '#dossier-panel.wc-on #dossier-content{padding:14px 16px 18px}',
    '#dossier-panel.wc-on #close-dossier{width:44px;height:44px;font-size:22px}',
    '#dossier-panel.wc-on .hidden.sm\\:flex.justify-end{position:absolute;right:8px;top:8px;z-index:3;padding:0;margin:0}',
    '.wc-l1,.wc-l2{font:400 15px/1.5 Inter,system-ui,sans-serif;color:#2a1a2c}',
    '.wc-ring{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 12px}.wc-ring button,.wc-prev,.wc-many summary{font:600 16px/1.3 Inter,system-ui,sans-serif;text-align:left;min-height:44px;cursor:pointer;color:#38203b;overflow-wrap:anywhere}.wc-ring button{background:#f6f4ed;border:1px solid #ddd7cb;border-radius:10px;padding:6px 9px}.wc-ring button:last-child{text-align:right}.wc-family{margin:12px 0;border-bottom:1px solid #ddd7cb}.wc-row,.wc-many{border-top:1px solid #ddd7cb}.wc-row{display:grid;grid-template-columns:30% minmax(0,1fr);align-items:baseline}.wc-row strong{font-size:15px;overflow-wrap:anywhere}.wc-family .wc-kid{display:flex;margin:0;max-width:100%;overflow-wrap:anywhere;white-space:normal}.wc-many summary{padding:12px 0}.wc-many button{margin-left:12px;max-width:calc(100% - 12px)}.wc-card button:focus-visible,.wc-many summary:focus-visible{outline:2px solid #513554;outline-offset:1px}',
    '.wc-eyebrow{font:600 15px/1.3 Inter,system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#6a5f6d;margin:2px 52px 8px 0;display:flex;align-items:center;gap:6px}',
    '.wc-eyebrow i{width:9px;height:9px;border-radius:999px;flex:none}',
    '.wc-id{display:flex;gap:12px;align-items:flex-start}',
    '.wc-id>.shrink-0{width:72px!important;height:90px!important}',
    '@media(max-width:480px){.wc-id>.shrink-0{width:48px!important;height:56px!important;font-size:18px!important}.wc-id>.shrink-0 span{font-size:18px!important}.wc-id h2{overflow-wrap:anywhere}}',
    '.wc-id h2{margin:0;font:600 22px/1.2 "Playfair Display",Georgia,serif;color:#2a1a2c;outline:none}',
    '.wc-life{margin:3px 0 0;font-weight:600;font-size:15px}',
    '.wc-rel{margin:2px 0 0;color:#4a4250;font-size:15px}',
    '.wc-id .ff-cousin-line{margin:2px 0 0;font-size:15px}',
    '.wc-badge{display:inline-flex;align-items:center;gap:6px;margin-top:6px;flex-wrap:wrap}',
    '.wc-badge a{display:inline-flex;align-items:center;min-height:44px;padding:0 6px;font-size:15px;color:#4a4250;text-decoration:underline}',
    '.wc-badge{margin-top:2px}',
    '.wc-sec button[onclick^="selectAncestor"]{display:inline-flex;align-items:center;min-height:44px;white-space:normal;max-width:100%;text-align:left}',
    '.wc-sec summary{min-height:44px;display:flex;align-items:center;gap:6px}',
    '.wc-sec .share-open-btn{display:inline-flex!important;align-items:center;min-height:44px;white-space:normal!important;max-width:100%;margin:3px 6px 3px 0!important}',
    '.wc-sec .flex.items-baseline{align-items:center;flex-wrap:wrap;row-gap:0}',
    '.wc-sec .ffar-open{min-height:44px}',
    '#wc-sec-stories summary span{color:#8A5A00!important}',
    '.wc-anchor{margin:3px 0;color:#594c57;font-size:15px}.wc-id h2,.wc-kids li,.wc-link{overflow-wrap:anywhere}.wc-l1,.wc-l2{box-sizing:border-box;min-width:0}.wc-kids .wc-kid{white-space:normal;text-align:left;min-height:44px;max-width:100%}.wc-sum>div{padding:3px 0;border-bottom:1px solid #e9e4db}.wc-sum>div:last-child{border-bottom:0}',
    '.wc-sum{margin:10px 0 0;color:#3A423E;font-size:15px;line-height:1.5}',
    '.wc-children{margin:10px 0 0}',
    '.wc-children .wc-h{margin:0 0 2px}',
    '.wc-kids{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;column-gap:14px;row-gap:0;align-items:center}',
    '.wc-kids li{display:flex;flex:1 0 100%;flex-wrap:wrap;align-items:baseline;gap:5px;min-height:28px;font-size:15px;color:#2a1a2c}',
    '.wc-kids li small{font-size:15px;color:#4a4250}',
    '.wc-kid{display:inline-flex;align-items:center;min-height:44px;padding:0 2px;margin:-8px 0;font:600 15px Inter,system-ui,sans-serif;color:#2a1a2c;text-decoration:underline;text-decoration-color:#B9B1A2;text-underline-offset:3px;background:none;border:0;cursor:pointer;text-align:left}',
    '.wc-kid:hover{text-decoration-color:#2a1a2c}',
    '.wc-kid:focus-visible{outline:3px solid #cad942;outline-offset:2px}',
    '.wc-feat{margin:12px 0 0;padding:10px 12px;border:1px solid #e4dccf;border-left:4px solid var(--wc-c,#B8860B);border-radius:10px;background:#fff}',
    '.wc-feat .wc-k{font:600 15px/1.2 Inter,system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#6a5f6d}',
    '.wc-feat h3{margin:4px 0 2px;font:600 15px/1.3 "Playfair Display",Georgia,serif;color:#2a1a2c}',
    '.wc-feat h3 span{font:600 15px Inter,system-ui,sans-serif;color:#8A5A00;margin-left:4px}',
    '.wc-feat p{margin:0;color:#3A423E;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}',
    '.wc-link{display:inline-flex;align-items:center;min-height:44px;padding:0 2px;font:600 15px Inter,system-ui,sans-serif;color:#2a1a2c;text-decoration:underline;text-underline-offset:3px;background:none;border:0;cursor:pointer}',
    '.wc-h{margin:14px 0 6px;font:600 15px/1.2 Inter,system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#6a5f6d}',
    '.wc-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}',
    '.wc-tile{display:flex;flex-direction:column;justify-content:center;min-height:52px;padding:6px 10px;border:1px solid #e4dccf;border-radius:10px;background:#fff;text-align:left;cursor:pointer;color:#2a1a2c;font:600 15px/1.25 Inter,system-ui,sans-serif}',
    '.wc-tile small{font:400 15px/1.3 Inter,system-ui,sans-serif;color:#4a4250;margin-top:2px}',
    '.wc-tile:hover{border-color:#2a1a2c}',
    '.wc-tile:focus-visible,.wc-btn:focus-visible,.wc-link:focus-visible,.wc-back:focus-visible{outline:3px solid #cad942;outline-offset:2px}',
    '.wc-acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}',
    '.wc-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:0 14px;border:1px solid #e4dccf;border-radius:999px;background:#fff;font:600 15px Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer;text-decoration:none;white-space:nowrap}',
    '.wc-btn:hover{border-color:#2a1a2c}',
    '.wc-btn.wc-dash{border-style:dashed;border-color:#B9B1A2;background:transparent}',
    '.wc-acts .ff-myst-link{min-height:44px}',
    '.wc-help{margin-top:12px;padding-top:10px;border-top:1px solid #e4dccf}',
    '.wc-help p{margin:0 0 6px;font-weight:600}',
    '.wc-help div{display:flex;flex-wrap:wrap;gap:6px}',
    '.wc-l2-top{position:sticky;top:-14px;z-index:2;display:flex;align-items:center;gap:8px;margin:-14px -16px 8px;padding:6px 60px 6px 8px;background:#FBFAF6;border-bottom:1px solid #e4dccf}',
    '.wc-back{display:inline-flex;align-items:center;gap:4px;min-height:44px;padding:0 12px;border:1px solid #e4dccf;border-radius:999px;background:#fff;font:600 15px Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer;white-space:nowrap}',
    '.wc-l2-top h2{margin:0;font:600 16px/1.25 "Playfair Display",Georgia,serif;outline:none;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.wc-sec{padding-top:12px;margin-top:12px;border-top:1px solid #e4dccf}',
    '.wc-sec:first-of-type{border-top:0;margin-top:0;padding-top:4px}',
    '.wc-sec>h3{margin:0 0 8px;font:600 15px/1.2 Inter,system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#6a5f6d;outline:none}',
    '.wc-sec .pt-3.border-t,.wc-sec .pt-4.border-t{border-top:0!important;padding-top:0!important}',
    '.wc-sec > div > .wc-old-h,.wc-old-h{display:none!important}',
    '.wc-sec .wc-more{margin-top:6px}',
    '.wc-sec .wc-extra[hidden]{display:none!important}',
    '.wc-sec .space-y-4>*+*{margin-top:10px}',
    '.wc-sec .divide-y .w-20{width:6.6rem!important}',
    '.wc-details{margin-top:12px;padding-top:8px;border-top:1px solid #e4dccf;font-size:15px;color:#4a4250}',
    '#dossier-panel.wc-on .ff-centre-btn{font-size:15px}',
    '.wc-plain>:first-child{margin-right:52px}',
    '.wc-gap{padding:12px 14px;border:1px dashed #C5BDB0;border-radius:10px;background:#F6F3EC}',
    '.wc-gap h2{margin:0 0 4px;font:600 20px/1.2 "Playfair Display",Georgia,serif}',
    // ---------- phone: a sheet over the lower part of the Wheel that opens to full height for Level 2 ----------
    '@media (max-width:639px){',
    '  #dossier-panel.wc-on{position:fixed!important;left:0;right:0;top:auto!important;bottom:var(--wc-bottom,0px)!important;height:min(56vh,520px,calc(100% - var(--wc-bottom,0px) - var(--wc-top,0px)))!important;width:100%!important;border-left:0;border-top:1px solid #e4dccf;border-radius:16px 16px 0 0;box-shadow:0 -10px 30px rgba(30,20,30,.18);z-index:950;transition:transform .2s,height .2s}',
    '  #dossier-panel.wc-on.translate-x-full{transform:translateY(110%)!important}',
    '  #dossier-panel.wc-on:not(.translate-x-full){transform:none!important}',
    '  #dossier-panel.wc-on.wc-full{height:calc(100% - var(--wc-bottom,0px) - var(--wc-top,0px))!important}',
    '  #dossier-panel.wc-on>.sm\\:hidden{display:none!important}',
    '  #dossier-panel.wc-on>.hidden.sm\\:flex{display:flex!important}',
    '  #dossier-panel.wc-on::before{content:"";position:absolute;left:50%;top:5px;width:40px;height:4px;margin-left:-20px;border-radius:4px;background:#cfc6b8;z-index:4}',
    '  .wc-l2-top{padding-right:8px}',
    '  body:has(#dossier-panel.wc-on:not(.translate-x-full):not(.dossier-closed)) .fffb{display:none}',
    '}',
    '@media (prefers-reduced-motion:reduce){#dossier-panel.wc-on{transition:none!important}}',
    // ---------- §7 controls: one "Explore patterns" control, grouped apart from the everyday Wheel controls ----------
    '#lens-btn::before{content:"Explore patterns"!important}',
    // Fixed places (Halley 14 Dec 11:17 pm PT): Explore patterns first, then Depth; the "N older · Show" button, which only
    // sometimes appears, comes after Depth, so neither of the two ever moves.
    '#wh-bar div.lens-pick{order:-1;margin-right:4px;padding-right:12px;border-right:1px solid #e4dccf}',
    // Arrows back on Explore patterns (Halley 15 Dec): the same < value > look as Depth. Up to 1199px the name box gives up
    // the arrows' width, so the control is as wide as before and Depth stays put; from 1200px there is room for a wider name.
    // The small "Explore patterns" caption sits above the pattern's name, so the name gets the whole box and is cut only
    // when it is very long (then the full name is in the tooltip and the menu).
    'html body:not(#ff-x):not(#ff-y) #wh-bar .lens-pick>#lens-btn{flex-direction:column!important;align-items:flex-start!important;justify-content:center!important;gap:3px!important}',
    'html body:not(#ff-x):not(#ff-y) #wh-bar #lens-btn::before{line-height:1!important;display:block!important;max-width:100%!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;text-align:left!important}',
    'html body:not(#ff-x):not(#ff-y) #wh-bar #lens-btn>span{display:block!important;flex:none!important;width:100%!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;line-height:1.2!important;-webkit-line-clamp:none!important}',
    '@media (min-width:641px){html body:not(#ff-x):not(#ff-y) #wh-bar .lens-pick>#lens-btn{width:218px!important}}',
    '@media (min-width:1200px){html body:not(#ff-x):not(#ff-y) #wh-bar .lens-pick>#lens-btn{width:262px!important}}',
    '@media (max-width:700px){#wh-bar div.lens-pick{margin-right:0;padding-right:0;border-right:0}}',
    // STEPPERS-19DEC (Halley 19 Dec): Depth is the same stepper as Explore patterns: caption above the value, same width and padding
    'html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{flex-direction:column!important;align-items:flex-start!important;justify-content:center!important;gap:3px!important;padding:0 6px 0 28px!important}',
    'html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box>label{margin:0!important;font:600 15px/1 Inter,system-ui,sans-serif!important;letter-spacing:.08em!important;text-transform:uppercase!important;color:#6a5f6d!important}',
    'html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box>#gen-select{width:100%!important;height:auto!important;padding:0!important;font:600 15px/1.2 Inter,system-ui,sans-serif!important;color:#2a1a2c!important}',
    '@media (min-width:641px){html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{width:218px!important}}',
    '@media (min-width:1200px){html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{width:262px!important}}',
    '@media (max-width:640px){html body:not(#ff-x):not(#ff-y) #wh-bar .lens-pick{display:flex!important;width:100%!important;max-width:100%!important;box-sizing:border-box!important}html body:not(#ff-x):not(#ff-y) #wh-bar .lens-pick>#lens-btn,html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{flex:1 1 0!important;width:auto!important;min-width:0!important;max-width:none!important}}',
    // ---------- compact card (Halley 19 Dec 2026: "bad bad use of space on the cards. total redo needed") ----------
    // Name, years and places sit beside the photo; the story is one line; Parents, Spouse and Children and an Explore row
    // share one narrow label column, names run along the line. Every control keeps a 44px tap height.
    '#dossier-panel.wc-on #dossier-content{padding:6px 14px 14px}',
    '.wc-top{display:flex;align-items:center;gap:6px;min-height:44px;margin:0 46px 2px 0}',
    '.wc-top .wc-eyebrow{margin:0;flex:1;min-width:0}.wc-top .wc-eyebrow span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.wc-nav{display:flex;align-items:center;gap:2px;flex:none}',
    '.wc-nav .wc-prev{min-height:44px;padding:0 6px;border:0;background:none;font:600 15px Inter,system-ui,sans-serif;color:#38203b;text-decoration:underline;text-underline-offset:3px;white-space:nowrap}',
    '.wc-ring{display:flex;gap:2px;margin:0}',
    '.wc-ring button{width:44px;min-height:44px;padding:0;border:1px solid #ddd7cb;border-radius:999px;background:#f6f4ed;font:600 20px/1 Inter,system-ui,sans-serif;text-align:center!important;color:#38203b}',
    '.wc-ring button:disabled{opacity:.35;cursor:default}',
    '.wc-ring button:focus-visible,.wc-prev:focus-visible,.wc-story:focus-visible{outline:3px solid #cad942;outline-offset:2px}',
    '.wc-id{gap:12px}.wc-id>.shrink-0{width:64px!important;height:80px!important}',
    '.wc-id h2{font-size:20px;line-height:1.15}',
    '.wc-l1 .wc-sum{margin:3px 0 0;font-size:15px;line-height:1.4;color:#3A423E}',
    '.wc-l1 .wc-sum span{display:inline}.wc-l1 .wc-sum span+span::before{content:" · ";color:#8a8090}',
    '.wc-l1 .wc-life{margin:2px 0 0}.wc-l1 .wc-anchor{margin:2px 0 0;font-size:15px;color:#594c57}',
    '.wc-story{display:flex;align-items:center;gap:8px;width:100%;min-height:44px;margin:8px 0 0;padding:0 10px;border:1px solid #e4dccf;border-left:4px solid var(--wc-c,#B8860B);border-radius:8px;background:#fff;cursor:pointer;color:#2a1a2c;text-align:left;font:600 15px/1.2 "Playfair Display",Georgia,serif}',
    '.wc-story svg{flex:none;color:#8A5A00}.wc-story span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-decoration:underline;text-decoration-color:#B9B1A2;text-underline-offset:3px}',
    '.wc-memmore>summary{min-height:44px;display:flex;align-items:center;gap:8px;cursor:pointer;font-weight:600;font-size:15px}.wc-memmore>summary::-webkit-details-marker{display:none}.wc-memmore>summary::before{content:"+";width:1em;text-align:center}.wc-memmore[open]>summary::before{content:"–"}.wc-memmore>.wc-mem:first-of-type{margin-top:0}' +
    '.wc-mem{margin:10px 0 0;padding:10px 12px;border:1px solid #e4dccf;border-left:4px solid var(--wc-c,#B8860B);border-radius:8px;background:#fff}.wc-mem p{margin:0;font-size:15px;line-height:1.45;color:#4a4250}.wc-mem{scroll-margin-top:68px}.wc-mem:focus{outline:3px solid #cad942;outline-offset:2px}.wc-memgo{display:flex;flex-wrap:wrap;column-gap:16px}.wc-memlink{min-width:11.5em;justify-content:flex-start}.wc-mem .wc-tell{margin:0 0 6px;font-size:16px;line-height:1.5;color:#2a1a2c}',
    '.wc-in{display:inline;padding:6px 0;margin:-6px 0;border:0;background:none;font:inherit;font-weight:600;color:#2a1a2c;text-decoration:underline;text-decoration-color:#B9B1A2;text-underline-offset:3px;cursor:pointer}.wc-in:focus-visible{outline:3px solid #cad942;outline-offset:2px}',
    'html body #dossier-panel .wc-rel .wc-id h2{outline:none!important}.wc-rel>[hidden],.wc-card>.wc-rel[hidden]{display:none!important}',
    '.wc-story small{flex:none;font:600 15px Inter,system-ui,sans-serif;color:#594c57}.wc-story:hover{border-color:#2a1a2c}',
    '.wc-l1 .wc-family{margin:8px 0 0;padding-top:2px;border-top:1px solid #e4dccf;border-bottom:0}.wc-l1 .wc-row{border-top:0}',
    '.wc-l1 .wc-row{grid-template-columns:80px minmax(0,1fr);column-gap:8px;padding:1px 0}',
    '.wc-l1 .wc-row strong{font-size:15px;color:#4a4250;padding-top:14px;line-height:1.2}',
    '.wc-l1 .wc-row>div{display:flex;flex-wrap:wrap;column-gap:14px;align-items:center;padding:0}',
    '.wc-l1 .wc-family .wc-kid{display:inline-flex;margin:0;padding:0;font-size:15px}',
    // CARD-ROWS-29DEC (Halley 29 Dec 2026, "bad padding"): names in one row that run onto a second line sit close together and
    // the space goes between the rows (Design Bible 04 §10). Each name still has its own full 44px tap area, none overlap:
    // only the word moves inside it, down on the first line and up on the last (packRows).
    '.wc-l1 .wc-family .wc-kid.wc-lo{align-items:flex-end;padding-bottom:6px;box-sizing:border-box}.wc-l1 .wc-family .wc-kid.wc-hi{align-items:flex-start;padding-top:6px;box-sizing:border-box}',
    // a long list: its label on top, the names in 2-3 columns across the whole card, one 44px tap line per name
    '.wc-l1 .wc-row.wc-long{grid-template-columns:1fr}.wc-l1 .wc-long strong{padding-top:4px}',
    '.wc-l1 .wc-long>div{display:block;columns:3 124px;column-gap:12px}',
    '.wc-l1 .wc-long .wc-kid{display:flex;margin:0;min-height:44px;width:fit-content;max-width:100%;break-inside:avoid;font-size:15px}',
    '.wc-l2-cols>div{break-inside:avoid}.wc-l2-cols>div>span.text-muted{white-space:nowrap}',
    '.wc-l1 .wc-rest{display:contents}.wc-l1 .wc-rest[hidden]{display:none}',
    '.wc-l1 .wc-more-k{color:#594c57}',
    '.wc-l1 .wc-go .wc-kid{font-weight:500}',
    '.wc-l1 .wc-acts{gap:4px;margin-top:8px}.wc-l1 .wc-btn{padding:0 11px;font-size:15px}',
    '.wc-l1 .wc-help{margin-top:6px;padding-top:6px}',
    '@media(max-width:480px){.wc-id>.shrink-0{width:56px!important;height:70px!important}.wc-id h2{font-size:19px}}',
    // MEDIA-29DEC: photos and records at the bottom of the card
    '.wc-media{margin-top:10px;border-top:1px solid #e4dccf;font:400 15px/1.5 Inter,system-ui,sans-serif;color:#2a1a2c}.wc-media[hidden],.wc-media .ff-img-family>div{display:none}',
    '.wc-media .wc-sec{margin-top:8px;padding-top:4px;border-top:0}.wc-media .wc-sec button:focus-visible{outline:3px solid #cad942;outline-offset:2px}',
    // SHORT-WINDOW-29DEC (Halley 29 Dec 2026, "it brings me to the top of the page and it looks like it broke"): in a short
    // window the page is as tall as its content, and the open card stretched it to the card's whole length, so the Wheel was
    // centred far below the screen and the card had nothing to scroll. The card now takes the Wheel's height and scrolls inside it.
    '@media (min-width:640px) and (max-height:700px){#dossier-panel.wc-on{height:auto!important;align-self:stretch;min-height:0}#dossier-panel.wc-on>#dossier-content{flex:1 1 0px!important;height:0;min-height:0}}'
  ].join('\n');
  document.head.appendChild(css);

  // ---------- §7: the toolbar ----------
  function tidyControls() {
    var hint = document.getElementById('chart-hint');
    // Halley 1 Jan: the hint reads on two lines, each kept whole
    if (hint && !hint.dataset.wc2) { hint.dataset.wc2 = '1'; hint.textContent = ''; ['Scroll to zoom • Drag to move', 'Tap a name to meet them'].forEach(function (t, i) { var s = document.createElement('span'); s.textContent = t; s.style.cssText = 'display:block;white-space:nowrap'; if (i) hint.appendChild(document.createTextNode(' ')); hint.appendChild(s); }); }
    var lp = document.querySelector('#wh-bar div.lens-pick');
    if (lp && !lp.getAttribute('role')) { lp.setAttribute('role', 'group'); lp.setAttribute('aria-label', 'Explore patterns'); }
    var lb = document.getElementById('lens-btn');
    // name + tooltip follow the pattern shown (the label used to be set once and went stale when the pattern changed)
    if (lb && !lb.dataset.wc) {
      lb.dataset.wc = '1';
      var name = function () { var t = (lb.textContent || '').trim(); lb.setAttribute('aria-label', 'Explore patterns: ' + t); lb.title = 'Explore patterns: ' + t; };
      name(); new MutationObserver(name).observe(lb, { childList: true, characterData: true, subtree: true });
    }
    [['lens-prev', 'Previous pattern'], ['lens-next', 'Next pattern']].forEach(function (a) {
      var b = document.getElementById(a[0]); if (b) { b.setAttribute('aria-label', a[1]); b.title = a[1]; }
    });
    var srch = document.getElementById('search-input');
    if (srch && !srch.getAttribute('aria-label')) srch.setAttribute('aria-label', 'Find someone on the Wheel');
    var ts = document.getElementById('tree-stats');
    if (ts && /documented/.test(ts.textContent)) ts.textContent = ts.textContent.replace(/(\d+) documented • (\d+) gaps/, 'Shown: $1 people found, $2 not found yet');
  }

  // ---------- return context (Council §5: closing, a source, the Map and back keep the person, depth and shape) ----------
  var RKEY = 'ff-wheel-return:' + location.pathname;
  function saveReturn(to) {
    try {
      var g360 = document.getElementById('geom-360');
      sessionStorage.setItem(RKEY, JSON.stringify({ a: state.selectedAhn, r: state.rootAhn, g: g360 && g360.classList.contains('active') ? 360 : 210, t: Date.now(), u: location.search, to: to || '' }));
    } catch (e) {}
  }
  // RETURN-DELIBERATE-21DEC (FQC-043/051, Council 20 Dec): the card comes back only on a return to this same Wheel address,
  // by Back or from the page the card opened. A new family or branch link (a card scan, /clint, ?branch=) always wins;
  // the saved return is kept, so nothing the visitor started elsewhere (a Share draft) is touched.
  function deliberateReturn(s) {
    if ((s.u || '') !== location.search) return false;
    var nav = ''; try { nav = (performance.getEntriesByType('navigation')[0] || {}).type || ''; } catch (e) {}
    if (nav === 'back_forward') return true;
    var ref = null; try { ref = new URL(document.referrer); } catch (e) { return false; }
    if (ref.origin !== location.origin || !s.to) return false;
    var to; try { to = new URL(s.to, location.href); } catch (e) { return false; }
    return ref.pathname === to.pathname;
  }
  function restoreReturn() {
    var s; try { s = JSON.parse(sessionStorage.getItem(RKEY) || 'null'); } catch (e) { s = null; }
    if (!s || Date.now() - s.t > 30 * 60 * 1000 || !s.a || !ANCESTORS[s.a]) { try { sessionStorage.removeItem(RKEY); } catch (e) {} return; }
    if (/[?&](person|p|pid)=/.test(location.search)) return;   // a direct link wins
    if (!deliberateReturn(s)) return;   // RETURN-DELIBERATE-21DEC
    try { sessionStorage.removeItem(RKEY); } catch (e) {}
    setTimeout(function () {
      if (s.g === 360) { var b = document.getElementById('geom-360'); if (b && !b.classList.contains('active')) b.click(); }
      if (s.r && s.r !== state.rootAhn && typeof centreWheelOn === 'function') centreWheelOn(s.r, false);
      selectAncestor(s.a, window.innerWidth < 640);
    }, 350);
  }

  // ---------- focus: back to what opened the card ----------
  var opener = null, byKey = false;
  document.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') byKey = true; }, true);
  document.addEventListener('pointerdown', function () { byKey = false; }, true);
  var panel = document.getElementById('dossier-panel');
  { var innerSel = selectAncestor;
    selectAncestor = function (ahn) {
      var a = document.activeElement;
      if (a && a !== document.body && !panel.contains(a)) opener = a;
      var wasClosed = panel.classList.contains('dossier-closed');
      if (!following) trail = [];
      var out = innerSel.apply(this, arguments);
      if ((byKey || (opener && opener.closest && opener.closest('#tree-list'))) && (wasClosed || !panel.contains(document.activeElement))) {
        var h = document.getElementById('wc-name'); if (h) h.focus({ preventScroll: true });
      }
      return out;
    }; window.selectAncestor = selectAncestor; }
  // The close buttons hold the original closeDossier, so watch the panel itself: when it closes, focus goes back to the opener.
  var wasOpen = false;
  new MutationObserver(function () {
    var open = !panel.classList.contains('dossier-closed') && (window.innerWidth >= 640 || !panel.classList.contains('translate-x-full'));
    if (wasOpen && !open) {
      trail = [];
      panel.classList.remove('wc-full');
      var a = document.activeElement;
      if ((!a || a === document.body || panel.contains(a)) && opener && document.contains(opener) && opener.offsetParent !== null) opener.focus({ preventScroll: true });
    }
    wasOpen = open;
  }).observe(panel, { attributes: true, attributeFilter: ['class'] });

  // ---------- phone sheet: sit above the bottom tab bar, below the header ----------
  function sheetBounds() {
    var tabs = document.querySelector('.ffs-tabs');
    var b = 0; if (tabs) { var r = tabs.getBoundingClientRect(); if (r.height > 0 && r.top > window.innerHeight / 2) b = Math.max(0, window.innerHeight - r.top); }
    panel.style.setProperty('--wc-bottom', b + 'px');
    // full height (Level 2) stops under the site header and the "Exploring" row, so the way out stays in sight
    var t = Math.max(0, Math.min(160, panel.parentElement ? panel.parentElement.getBoundingClientRect().top : 0));
    panel.style.setProperty('--wc-top', t + 'px');
  }
  window.addEventListener('resize', sheetBounds);

  // ---------- the card ----------
  function kindOf(el) {
    if (el.id === 'dossier-stories') return 'stories';
    if (el.id === 'deeper-block') return 'deeper';
    if (el.querySelector && el.querySelector('h2')) return 'identity';
    if (el.matches('.divide-y')) return 'facts';
    if (el.querySelector('#life-map') || /Life Map/.test(el.textContent)) return 'places';
    if (el.querySelector('.ff-centre-btn') || /^\s*Family\b/.test(el.textContent) && el.querySelector('button[onclick^="selectAncestor"],.italic')) return 'family';
    if (/^\s*(Siblings|Half-siblings|Children)/.test(el.textContent)) return 'family';
    if (el.matches('.ff-context')) return 'context';
    if (/Biographical Notes/.test(el.textContent)) return 'about';
    if (el.hasAttribute('data-mil')) return 'military';
    if (/Research Note/.test(el.textContent)) return 'research';
    if (el.matches('a.ff-myst-link') || el.querySelector('a.ff-myst-link')) return 'mystery';
    if (/Primary Sources &|Primary Sources \(|Shared by family|Primary Sources & Photos/.test(el.textContent) && el.querySelector('button[onclick^="openLightbox"]')) return 'records';
    if (el.querySelector('.share-open-btn')) return 'help';
    if (el.matches('details') || /Written source list|Primary Sources:/.test(el.textContent)) return 'sources';
    if (/further back than the wheel/i.test(el.textContent)) return 'offwheel';
    if (el.matches('.flex-wrap') && el.querySelector('span') && el.children.length && !el.querySelector('button')) return 'meta';
    return 'other';
  }

  function section(id, title, nodes) {
    var s = document.createElement('section');
    s.className = 'wc-sec'; s.id = 'wc-sec-' + id;
    var h = document.createElement('h3'); h.tabIndex = -1; h.id = 'wc-h-' + id; h.textContent = title;
    s.setAttribute('aria-labelledby', h.id);
    s.appendChild(h);
    nodes.forEach(function (n) { if (n) s.appendChild(n); });
    return s;
  }

  function preview(p, x, title) {
    var body = String(x.d || '').trim(), full = String(p.name || '').trim();
    if (!full || !body) return '';
    var lower = function (s) { return s.normalize('NFC').toLowerCase(); };
    var first = lower(full).split(/\s+/)[0];
    var others = Object.values(ANCESTORS).filter(function(q) {
      return q.pid !== p.pid && (STORY_PEOPLE[q.pid] || []).includes(title);
    });
    var sentences = body.split(/(?<=[.!?]["”’]?)\s+/);
    var starts = function(s,name) {
      var text = lower(s), key = lower(name);
      return text.startsWith(key) && /^[\s,.:;!?‘’']/.test(text.slice(key.length));
    };
    var exact = sentences.find(function(s) {
      return starts(s,full) && !others.some(function(q) { return q.name && starts(s,q.name) && q.name.length >= full.length; });
    });
    if (exact) return exact;
    if (/^Mildred Gibson\b/i.test(full) && /married Mildred Gibson in Manchester, Kentucky, on 27 August 1955/i.test(body))
      return 'Mildred Gibson married in Manchester, Kentucky, on August 27, 1955.';
    if (others.some(function(q){return !q.name || q.private || lower(q.name).split(/\s+/)[0] === first;})) return '';
    return sentences.find(function(s) {return starts(s,first) && !/^(he|she|they) /i.test(s);}) || '';
  }
  function pickStory(p, titles) {
    // Council §6 owns the featured-content rule. Until then: the story most about this person (fewest people in it), then the oldest.
    var n = function (t) { var c = 0; for (var k in STORY_PEOPLE) if ((STORY_PEOPLE[k] || []).indexOf(t) >= 0) c++; return c; };
    return titles.slice().sort(function (a, b) { return Number(!!preview(p,STORY_TEXT[b],b)) - Number(!!preview(p,STORY_TEXT[a],a)) || (n(a) - n(b)) || ((STORY_TEXT[a].y || 0) - (STORY_TEXT[b].y || 0)); })[0];
  }

  var lastTile = null;
  function showL2(card, target) {
    var l1 = card.querySelector('.wc-l1'), l2 = card.querySelector('.wc-l2'); if (!l1 || !l2) return;
    l1.hidden = true; l2.hidden = false; panel.classList.add('wc-full');
    var box = document.getElementById('dossier-content');
    var sec = target && document.getElementById('wc-sec-' + target);
    var h = sec ? sec.querySelector('h3') : l2.querySelector('.wc-l2-top h2');
    box.scrollTop = 0;
    if (sec) { box.scrollTop = Math.max(0, sec.offsetTop - 56); }
    if (h) h.focus({ preventScroll: true });
  }
  function showL1(card) {
    var l1 = card.querySelector('.wc-l1'), l2 = card.querySelector('.wc-l2'); if (!l1 || !l2) return;
    l2.hidden = true; l1.hidden = false; panel.classList.remove('wc-full');
    document.getElementById('dossier-content').scrollTop = 0;
    var back = lastTile && card.contains(lastTile) ? lastTile : document.getElementById('wc-name');
    if (back) back.focus({ preventScroll: true });
  }

  // MEDIA-29DEC (Halley 29 Dec 2026: "i miss being able to see all of someone's photos and documents at the bottom of their
  // detailed slice card"): every photo, then every record, always open, at the very bottom of the card on both levels. The
  // Explore links scroll down to them in the same card. The pictures are the buttons wheel.html already drew, in its order.
  function mediaBlock(p, who, imgs, nodes) {
    var thumbs = [];
    nodes.forEach(function (r) { [].slice.call(r.querySelectorAll('button[onclick^="openLightbox"]')).forEach(function (b) { thumbs.push(b); }); });
    if (!thumbs.length) return null;
    var group = { photos: [], records: [] };
    thumbs.forEach(function (b) {
      var n = /openLightbox\(\s*\d+\s*,\s*(\d+)/.exec(b.getAttribute('onclick')), im = n && imgs[+n[1]], pic = b.querySelector('img');
      b.setAttribute('aria-label', 'See the original: ' + (pic ? pic.alt : b.textContent.trim()));
      // Design Bible 04 §7a (ff-pictures.js): a document is shown whole, a photo is cropped only if every face stays in.
      // Turned or cut-out pictures keep the page's own framing. Until that file is here, a photo is cropped toward the top.
      if (pic && !pic.dataset.turn && !/transform|width|height|clip/.test(pic.getAttribute('style') || '')) pic.setAttribute('data-ffpic', '');
      if (im && isPhoto(im) && pic && /^(50% 50%)?$/.test(pic.style.objectPosition)) pic.style.objectPosition = '50% 8%';
      group[im && isPhoto(im) ? 'photos' : 'records'].push(b);
    });
    var out = document.createElement('div'); out.className = 'wc-media';
    [['photos', 'Photos'], ['records', 'Records']].forEach(function (g) {
      var list = group[g[0]]; if (!list.length) return;
      var grid = document.createElement('div'); grid.className = 'grid grid-cols-2 gap-2.5';
      list.forEach(function (b) { grid.appendChild(b); });
      var s = section(g[0], g[1] + ' (' + list.length + ')', [grid]);
      if (g[0] === 'records' && p.pid) {
        var rl = document.createElement('a'); rl.className = 'wc-link'; rl.dataset.wcLeave = '1';
        rl.href = 'discoveries.html?view=records&person=' + encodeURIComponent(p.pid); rl.textContent = 'Open ' + who + '’s records in Records';
        s.appendChild(rl);
      }
      out.appendChild(s);
    });
    return out;
  }
  var packer = null;   // one watcher, for the card that is open
  function packRows(l1) {
    [].slice.call(l1.querySelectorAll('.wc-row:not(.wc-long)>div')).forEach(function (d) {
      var names = [].slice.call(d.children).filter(function (n) { return n.offsetParent; }); if (!names.length) return;
      var tops = names.map(function (n) { return n.offsetTop; }), a = Math.min.apply(null, tops), z = Math.max.apply(null, tops);
      var few = tops.filter(function (t, i) { return tops.indexOf(t) === i; }).length < 4;   // four lines or more: only the ends could close up, so leave them even
      names.forEach(function (n, i) { n.classList.toggle('wc-lo', few && z > a && tops[i] === a); n.classList.toggle('wc-hi', few && z > a && tops[i] === z); });
    });
  }
  function showMedia(id) {
    var sec = document.getElementById('wc-sec-' + id), box = document.getElementById('dossier-content'); if (!sec) return;
    var h = sec.querySelector('h3'); if (h) h.focus({ preventScroll: true });
    var top = Math.max(0, sec.offsetTop - box.offsetTop - 26);   // offsets, not screen positions: Bigger text zooms the page; the heading sits beside the close button, the first row of pictures below it
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) box.scrollTop = top; else box.scrollTo({ top: top, behavior: 'smooth' });
  }

  function build(ahn) {
    var box = document.getElementById('dossier-content'), root = box && box.firstElementChild;
    if (!root || root.classList.contains('wc-card')) return;
    panel.classList.add('wc-on'); panel.classList.remove('wc-full');
    sheetBounds();
    var mlab = panel.querySelector('.sm\\:hidden span'); if (mlab) { mlab.textContent = ''; mlab.className = 'wc-mob-label'; }
    var mclose = document.getElementById('close-dossier-mobile'); if (mclose) mclose.innerHTML = '&larr; Back to the Wheel';
    var p = ANCESTORS[ahn], br = BRANCHES[getBranchForSlot(ahn)];
    var kids = [].slice.call(root.children), by = {};
    kids.forEach(function (el) { var k = kindOf(el); (by[k] = by[k] || []).push(el); });

    // Unknown ancestor: say whose parent is missing, in plain words (no slot numbers)
    if (!p) {
      var child = visibleChild(ahn);
      var gap = root.querySelector('.border-dashed');
      if (gap) {
        var role = ahn % 2 === 0 ? 'father' : 'mother';
        gap.className = 'wc-gap';
        gap.innerHTML = '<h2 id="wc-name" tabindex="-1">Not found yet</h2><p style="margin:0">' + (child && !child.private
          ? 'The ' + role + ' of <button type="button" class="wc-link" style="min-height:0;padding:0" onclick="selectAncestor(' + Math.floor(ahn / 2) + ', true)">' + esc(child.name) + '</button> has not been found yet.'
          : 'This ' + role + ' has not been found yet.') + '</p>' +
          (child && !child.private && child.pid ? '<div class="wc-acts"><a class="wc-btn wc-dash" href="/add/?archive=GH&amp;person=' + encodeURIComponent(child.pid) + '&amp;kind=fix&amp;parent=' + role + '">Tell the family about this ' + role + '</a></div>' : '');
      }
      (by.meta || []).forEach(function (m) { m.remove(); });
      root.classList.add('wc-card', 'wc-plain');
      return;
    }
    if (p.private) {
      (by.meta || []).forEach(function (m) { m.remove(); });
      var lab = root.querySelector('.text-muted.text-xs.font-medium'); if (lab) lab.remove();
      var h2p = root.querySelector('h2'); if (h2p) { h2p.id = 'wc-name'; h2p.tabIndex = -1; }
      var cbp = [].slice.call(root.querySelectorAll('button')).filter(function (x) { return /^\s*Centre the wheel on/.test(x.textContent); })[0]; if (cbp) cbp.textContent = 'Centre the Wheel here';
      root.classList.add('wc-plain');
      root.classList.add('wc-card');
      return;
    }

    var who = firstName(p), his = pron(p);
    var imgs = typeof getImages === 'function' ? getImages(p) : [];
    var nPhotos = imgs.filter(isPhoto).length, nRecords = imgs.length - nPhotos;
    var stops = typeof getLifeStops === 'function' ? getLifeStops(p) : [];
    var titles = (typeof STORY_PEOPLE !== 'undefined' && typeof STORY_TEXT !== 'undefined') ? (STORY_PEOPLE[p.pid] || []).filter(function (t) { return STORY_TEXT[t]; }) : [];
    var hasFamily = !!(ANCESTORS[ahn * 2] || ANCESTORS[ahn * 2 + 1] || (ahn > 1 && ANCESTORS[Math.floor(ahn / 2)]) || (by.family || []).length > 1);

    // ----- Level 2: the existing card, in a calmer order with plain headings -----
    var l2 = document.createElement('div'); l2.className = 'wc-l2'; l2.hidden = true;
    var top = document.createElement('div'); top.className = 'wc-l2-top';
    top.innerHTML = '<button type="button" class="wc-back" aria-label="Back to the short card for ' + esc(who) + '">&lsaquo; Back</button><h2 tabindex="-1">' + esc(who) + '’s life</h2>';
    l2.appendChild(top);
    var secs = [];
    if (by.stories) {
      by.stories.forEach(function (s) { var h = s.querySelector('h3'); if (h) h.classList.add('wc-old-h'); });
      secs.push(section('stories', 'Family stories (' + titles.length + ')', by.stories));
    }
    var aboutNodes = [].concat(by.facts || [], by.about || [], by.military || [], by.research || []);
    (by.about || []).forEach(function (a) {
      var h = a.querySelector('h3'); if (h) h.classList.add('wc-old-h');
      var t = a.querySelector('p'); if (t) t.innerHTML = plainNote(t.innerHTML);
    });
    (by.research || []).forEach(function (r) { var b = r.querySelector('.font-semibold'); if (b) b.textContent = 'How sure we are (' + (p.uncertainty || '') + '):'; });
    if (aboutNodes.length) secs.push(section('about', 'About ' + who, aboutNodes));
    if (by.family) {
      by.family.forEach(function (f) { var h = f.querySelector('.uppercase'); if (h && /^Family$/.test(h.textContent.trim())) h.classList.add('wc-old-h'); });
      var cb = [].slice.call(by.family[0].querySelectorAll('button')).filter(function (x) { return /Centre the wheel|whole family wheel again/i.test(x.textContent); })[0];
      if (cb && /Centre the wheel/.test(cb.textContent)) { cb.textContent = 'See ' + who + '’s ancestors'; cb.title = 'Redraw the Wheel with ' + p.name + ' in the middle. "Return to the whole family Wheel" brings it back.'; }
      if (cb && /whole family wheel again/.test(cb.textContent)) cb.textContent = 'Return to the whole family Wheel';
      secs.push(section('family', 'Family', by.family));
    }
    if (by.places) {
      var pl = by.places[0];
      var lm = pl.querySelector('#life-map'); if (lm) lm.remove();
      if (typeof destroyLifeMap === 'function') destroyLifeMap();
      var hd = pl.querySelector('.flex.items-center.justify-between'); if (hd) hd.classList.add('wc-old-h');
      var ml = document.createElement('a'); ml.className = 'wc-link'; ml.href = 'storymap.html'; ml.textContent = 'Open the Map of moves'; ml.dataset.wcLeave = '1';
      secs.push(section('places', 'Places (' + stops.length + ')', [pl, ml]));
    }
    if (by.context) secs.push(section('context', 'The place', by.context.map(function (c) { var h = c.querySelector('h3'); if (h) h.classList.add('wc-old-h'); return c; })));
    if (by.deeper) secs.push(section('deeper', 'Further back', by.deeper.map(function (d) { var h = d.querySelector('h3'); if (h) h.classList.add('wc-old-h'); return d; })));
    if (by.sources) secs.push(section('sources', 'Written sources', by.sources));
    if (by.offwheel) secs.unshift(section('offwheel', 'On the Wheel', by.offwheel));
    if (by.other) by.other.forEach(function (o) { secs.push(o); });
    if (by.help) {
      by.help.forEach(function (h) { h.classList.remove('pt-3', 'border-t'); });
      secs.push(section('help', 'Add what you know about ' + who, by.help));
    }
    secs.forEach(function (s) { l2.appendChild(s); });
    // Technical numbering goes in the details, after the family relationship (Council §5)
    var gen = typeof getGen === 'function' ? getGen(ahn) : p.gen;
    var det = document.createElement('p'); det.className = 'wc-details';
    det.textContent = (p.rel && !/^self$/i.test(p.rel) ? cap(p.rel) + ' on this Wheel · ' : '') + 'Generation ' + gen + (br ? ' · ' + br.name + ' branch' : '') + (p.otherNames ? ' · Also recorded as ' + p.otherNames : '');
    l2.appendChild(det);

    // ----- Level 1: meet this person -----
    var l1 = document.createElement('div'); l1.className = 'wc-l1';
    l1.setAttribute('role', 'region'); l1.setAttribute('aria-labelledby', 'wc-name');
    if (br) l1.style.setProperty('--wc-c', br.color);
    var idEl = (by.identity || [])[0];
    var portrait = idEl ? idEl.querySelector('.shrink-0') : null;
    var cousin = idEl ? idEl.querySelector('.ff-cousin-line') : null;
    var copyBtn = idEl ? idEl.querySelector('button[onclick^="copyPersonLink"]') : null;
    var badge = by.meta && by.meta[0] ? by.meta[0].querySelector('.uppercase.tracking-wide') : null;
    var surname = String(p.surname || '').trim();
    var line = br ? (br.name + ' branch' + (surname && surname !== br.name ? ' · ' + surname + ' line' : '')) : (surname ? surname + ' line' : '');
    // Who they are, without describing them relative to a viewer (visitor-text rule): parent of their child on this line
    var kid = visibleChild(ahn);
    var anchor = kid && !kid.private && kid.name ? (p.sex === 'M' ? 'Father' : p.sex === 'F' ? 'Mother' : 'Parent') + ' of ' + kid.name : '';
    var rel = window.FFFacts && window.FF_WORK ? FFFacts.workShort(p) : (p.occupation || '');   // FACTS-30DEC
    var sum = [];
    if (p.birthDate || p.birthPlace) sum.push((window.FFFacts ? FFFacts.bornWord(p) : 'Born') + (yearOf(p.birthDate) ? ' ' + yearOf(p.birthDate) : '') + (p.birthPlace ? ' in ' + place(p.birthPlace) : ''));
    if (p.deathDate || p.deathPlace) sum.push('Died' + (yearOf(p.deathDate) ? ' ' + yearOf(p.deathDate) : '') + (p.deathPlace ? ' in ' + place(p.deathPlace) : ''));
    var extras = [], kidsHtml = familyRows(+ahn,extras), previous = trail[trail.length-1];
    var allowMemory = true;
    var browse = (readable(previous) ? '<button type="button" class="wc-prev" data-wc-return>‹ Back to ' + esc(firstName(ANCESTORS[previous])) + '</button>' : '') +
      (!slice(+ahn) && typeof relOf === 'function' && relOf(+ahn) === null ? '<button type="button" class="wc-prev" data-wc-show>Show on Wheel</button>' : '') + neighbours(+ahn);
    // The story is one line: its title is the link (Halley 19 Dec, "bad use of space")
    var feat = '';
    if (titles.length) {
      var t = pickStory(p, titles);
      feat = '<button type="button" class="wc-story" data-wc-story="' + esc(t) + '"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 4h7a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H2zM22 4h-7a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h8z"/></svg><span>' +
        esc(t) + '</span>' + (titles.length > 1 ? '<small>+ ' + (titles.length - 1) + ' more</small>' : '') + '</button>';
    }
    // "Explore" is one row of plain links in the same label column as the family rows
    var tiles = [];
    if (titles.length > 1) tiles.push(['stories', titles.length + ' stories']);
    if (nPhotos) tiles.push(['photos', nPhotos + (nPhotos === 1 ? ' photo' : ' photos')]);
    if (nRecords) tiles.push(['records', nRecords + (nRecords === 1 ? ' record' : ' records')]);
    if (stops.length) tiles.push(['places', stops.length + (stops.length === 1 ? ' place' : ' places')]);
    if (hasFamily && by.family) tiles.push(['family', 'Family details']);
    if (aboutNodes.length) tiles.push(['about', 'Life details']);
    var centreBtn = '';
    if (ahn > 1 && state.rootAhn === ahn) centreBtn = '<button type="button" class="wc-btn" onclick="centreWheelOn(1)">Return to the whole family Wheel</button>';
    else if (ahn > 1 && (ANCESTORS[ahn * 2] || ANCESTORS[ahn * 2 + 1])) centreBtn = '<button type="button" class="wc-btn" data-wc-centre="1" title="Redraw the Wheel with ' + esc(p.name) + ' in the middle">See ' + esc(who) + '’s ancestors</button>';
    var exploreRow = tiles.length ? '<div class="wc-row wc-go"><strong>Explore</strong><div>' + tiles.map(function (t) {
      return '<button type="button" class="wc-kid wc-gol" data-wc-go="' + t[0] + '">' + esc(t[1]) + '</button>'; }).join('') + '</div></div>' : '';
    if (exploreRow) kidsHtml = kidsHtml ? kidsHtml.replace(/<\/section>$/, exploreRow + '</section>') : '<section class="wc-family" aria-label="Explore">' + exploreRow + '</section>';
    l1.innerHTML = '<div class="wc-top"><div class="wc-eyebrow">' + (br ? '<i style="background:' + esc(br.color) + '"></i>' : '') + '<span>' + esc(line) + '</span></div>' +
      (browse ? '<div class="wc-nav">' + browse + '</div>' : '') + '</div>' +
      '<div class="wc-id"><div class="wc-pic"></div><div style="min-width:0;flex:1"><h2 id="wc-name" tabindex="-1">' + esc(window.FFFacts ? FFFacts.heading(p).h : p.name) + '</h2>' + (window.FFFacts && FFFacts.heading(p).sub ? '<p class="wc-rec" style="margin:2px 0;font-size:15px">' + esc(FFFacts.heading(p).sub) + '</p>' : '') + (p.goesBy ? '<p style="margin:2px 0;font-size:15px">Goes by ' + esc(p.goesBy) + '</p>' : '') +
      (p.lifespan && !(yearOf(p.birthDate) && yearOf(p.deathDate)) ? '<p class="wc-life">' + esc(String(p.lifespan).replace(/\s*[–-]\s*/, '–')) + '</p>' : '') +
      (sum.length ? '<p class="wc-sum">' + sum.map(function (v) { return '<span>' + esc(v) + '</span>'; }).join('') + '</p>' : '') +
      (anchor || rel ? '<p class="wc-anchor">' + esc([anchor, rel].filter(Boolean).join(' · ')) + '</p>' : '') + '<div class="wc-cousin"></div>' +
      (badge ? '<div class="wc-badge"></div>' : '') + '</div></div>' +
      memoryHtml(p.pid) + ((REL.memories.filter(function (m) { return m.on.indexOf(p.pid) >= 0; })[0] || {}).u ? '' : feat) + kidsHtml +
      '<div class="wc-acts"></div>' +
      (p.pid ? '<div class="wc-help" role="group" aria-label="Know something about ' + esc(who) + '?"><div>' +
        '<a class="wc-btn wc-dash" data-wc-leave="1" href="/add/?archive=GH&amp;person=' + encodeURIComponent(p.pid) + '&kind=memory">Share a memory or photo</a>' +
        '<a class="wc-btn wc-dash" data-wc-leave="1" href="/add/?archive=GH&amp;person=' + encodeURIComponent(p.pid) + '&kind=fix">Suggest a correction</a></div></div>' : '');
    if (portrait) l1.querySelector('.wc-pic').replaceWith(portrait); else l1.querySelector('.wc-pic').remove();
    if (cousin) l1.querySelector('.wc-cousin').replaceWith(cousin); else l1.querySelector('.wc-cousin').remove();
    if (badge) {
      var bw = l1.querySelector('.wc-badge'); bw.appendChild(badge);
      /* WC-WHY-OFF-25DEC: Halley 25 Dec "remove the 'why' from the slice profiles. for now." The link beside the proof badge is off;
         set window.FF_WC_WHY = true before this file loads to bring it back. The About section it opened is unchanged. */
      if (by.research && window.FF_WC_WHY) { var why = document.createElement('a'); why.href = '#'; why.textContent = 'Why?'; why.dataset.wcGo = 'about'; bw.appendChild(why); }
    }
    var acts = l1.querySelector('.wc-acts');
    var myst = by.mystery ? (by.mystery[0].matches('a') ? by.mystery[0] : by.mystery[0].querySelector('a.ff-myst-link')) : null;
    if (myst) { myst.classList.add('wc-btn'); myst.style.cssText = ''; acts.appendChild(myst); if (by.mystery[0] !== myst) by.mystery[0].remove(); }
    if (centreBtn) acts.insertAdjacentHTML('beforeend', centreBtn);
    if (copyBtn) { copyBtn.className = 'wc-btn'; copyBtn.textContent = 'Copy link'; copyBtn.setAttribute('aria-label', 'Copy link to profile for ' + p.name); copyBtn.setAttribute('aria-live', 'polite'); acts.appendChild(copyBtn); }
    if (!acts.children.length) acts.remove();
    (by.identity || []).forEach(function (n) { n.remove(); });
    (by.meta || []).forEach(function (n) { n.remove(); });

    root.innerHTML = '';
    root.className = 'wc-card';
    root.appendChild(l1); root.appendChild(l2);
    var media = by.records ? mediaBlock(p, who, imgs, by.records) : null;
    if (media) root.appendChild(media);
    tidyL2Lists(root);
    packRows(l1); if (packer) packer.disconnect(); if (window.ResizeObserver) { packer = new ResizeObserver(function () { packRows(l1); }); packer.observe(l1); }
    if (typeof fixTurns === 'function') fixTurns(root);

    // a relative without a slice: one card at a time in the same place; Back goes to the name that was pressed
    var open = [];
    function openExtra(info, from) {
      var id = relId({ n: info.name, y: info.years }), detail = document.createElement('div'), scroll = box.scrollTop;
      var under = [].slice.call(root.children).filter(function (n) { return !n.hidden; });
      var back = under[0] && under[0].wcName || who;
      detail.className = 'wc-rel wc-l1'; detail.wcName = firstName({ name: info.name });
      detail.innerHTML = '<div class="wc-top"><button type="button" class="wc-back" aria-label="Back to ' + esc(back) + '">‹ Back</button></div>' + (id ? relativeHtml(id, extras) :
        '<h2 tabindex="-1" class="wc-life">' + esc(info.name) + '</h2><p>' + esc(info.years || '') + '</p>' + (info.group ? '<p>' + esc(who) + '’s family · ' + esc(info.group) + '</p>' : '') +
        (!(window.FFShare && FFShare.on) && allowMemory ? '<a class="wc-link" data-wc-leave="1" href="share.html?' + (named(info.name) ? '' : 'person=' + encodeURIComponent(info.name) + '&amp;') + 'kind=memory">Share a memory</a>' : ''));
      root.appendChild(detail); under.forEach(function (n) { n.hidden = true; }); box.scrollTop = 0;
      packRows(detail);
      detail.querySelector('h2').focus({preventScroll:true});
      function restore(quiet) {
        open.pop(); detail.remove(); under.forEach(function (n) { n.hidden = false; }); if (quiet) return;
        box.scrollTop = scroll; var f = from || l1.querySelector('#wc-name'); if (f) f.focus({preventScroll:true});
      }
      open.push(restore);
      detail.querySelector('.wc-back').onclick = function (ev) { ev.stopPropagation(); restore(); };
      detail.onkeydown = function (ev) { if (ev.key === 'Escape') { ev.stopPropagation(); restore(); } };
    }
    // a name someone on the Wheel also has is never sent on: the form would pick that person instead
    function named(n) { return Object.keys(ANCESTORS).some(function (k) { return ANCESTORS[k].name === n; }); }
    root.wcRelative = openExtra;
    root.addEventListener('click', function (e) {
      var go = e.target.closest('[data-wc-go]');
      if (go) { e.preventDefault(); if (go.classList.contains('wc-tile') || go.classList.contains('wc-gol')) lastTile = go; var to = go.getAttribute('data-wc-go'); if (to === 'photos' || to === 'records') showMedia(to); else showL2(root, to); return; }
      var st = e.target.closest('[data-wc-story]');
      if (st) {
        lastTile = st; showL2(root, 'stories');
        var want = st.getAttribute('data-wc-story');
        [].slice.call(root.querySelectorAll('#wc-sec-stories details')).forEach(function (d) { var s = d.querySelector('summary'); if (s && s.textContent.indexOf(want) >= 0) { d.open = true; s.focus(); } });
        return;
      }
      if (e.target.closest('.wc-back')) { showL1(root); return; }
      var moreK = e.target.closest('.wc-more-k');
      if (moreK) { var rest = moreK.previousElementSibling; rest.hidden = false; moreK.remove(); var nb = rest.querySelector('button'); if (nb) nb.focus(); return; }
      var copyRel = e.target.closest('[data-wc-copy]');
      if (copyRel) { copyRelative(copyRel); return; }
      var meet = e.target.closest('[data-wc-rel]'), mr = meet && REL.people[meet.getAttribute('data-wc-rel')];
      if (mr) { openExtra({ name: mr.n, years: mr.y, group: '' }, meet); return; }
      var extra = e.target.closest('[data-wc-extra]');
      if (extra) { openExtra(extras[+extra.dataset.wcExtra], extra); return; }
      var here = e.target.closest('.wc-rel [data-wc-sel="' + (+ahn) + '"]');
      if (here) { while (open.length) open[open.length - 1](true); var nm = l1.querySelector('#wc-name'); if (nm) nm.focus({preventScroll:true}); box.scrollTop = 0; return; }
      if (e.target.closest('[data-wc-return]')) { follow(+ahn,previous,true); return; }
      if (e.target.closest('[data-wc-show]')) { selectAncestor(+ahn,true); return; }
      var sel = e.target.closest('[data-wc-sel]');
      if (sel) { follow(+ahn,+sel.getAttribute('data-wc-sel'),false); return; }
      if (e.target.closest('[data-wc-centre]')) { centreWheelOn(ahn); return; }
      var leave = e.target.closest('a[data-wc-leave], a.ff-myst-link, a.share-open-btn, .share-open-btn');
      if (leave) saveReturn(leave.getAttribute('href'));
    });
    root.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !root.querySelector('.wc-l2').hidden) { e.stopPropagation(); showL1(root); }
    });
    box.scrollTop = 0;
  }

  var inner = renderDossier;
  renderDossier = function (ahn) {
    var out = inner.apply(this, arguments);
    try { build(ahn); } catch (e) { if (window.console) console.error('wheel-card', e); }
    return out;
  };
  window.renderDossier = renderDossier;

  // the shared picture rules, fetched once the Wheel is up (only the card uses them on this page)
  function loadPictures() {
    if (window.FFPic || document.getElementById('wc-frames')) return;
    var d = document.createElement('script'); d.id = 'wc-frames'; d.src = 'picture-frames-data.js';
    // Faces found by machine are sometimes hands or a collar, which cut the head off a tall portrait: on the card every
    // photo taller than its frame is shown whole.
    d.onload = function () {
      var D = window.FF_FRAMES || {}; Object.keys(D).forEach(function (k) { if (D[k][1] > D[k][0] * 0.8) D[k][5] = 'whole'; });
      var s = document.createElement('script'); s.src = 'ff-pictures.js'; document.head.appendChild(s);
    };
    document.head.appendChild(d);
  }
  // the Wheel's own search opens the relative it names, not the brother or sister they are listed under
  if (typeof ffOpenRelative === 'function') {
    var openRow = ffOpenRelative;
    ffOpenRelative = window.ffOpenRelative = function (i) {
      var e = (typeof ffRelCache !== 'undefined' && ffRelCache && ffRelCache.list || [])[i], id = e && relId({ n: e.n, y: e.y });
      if (id && openRelative(id)) { document.getElementById('search-results').classList.add('hidden'); return; }
      return openRow.apply(this, arguments);
    };
  }
  function start() {
    loadPictures();
    tidyControls(); sheetBounds();
    setTimeout(tidyControls, 600);
    // a card already open when this loads (a ?person= link) is redrawn in the new layout
    if (state.selectedAhn && !panel.classList.contains('dossier-closed')) renderDossier(state.selectedAhn);
    // A link that names a person (?person=, Back to the Family Wheel) opens their card on phones too, as the sheet
    if (state.selectedAhn && !panel.classList.contains('dossier-closed') && window.innerWidth < 640 && /[?&](person|p|pid)=/.test(location.search)) panel.classList.remove('translate-x-full');
    restoreReturn();
    var want = (/[?&]person=(P\d+)\b/i.exec(location.search) || [])[1];
    if (want && REL.people[want.toUpperCase()] && openRelative(want.toUpperCase()) && window.innerWidth < 640) panel.classList.remove('translate-x-full');
    var tell = (/[?&]memory=([a-z0-9-]+)/.exec(location.search) || [])[1];
    if (tell) setTimeout(function () { showMemory(tell); }, 400);   // after the sheet has opened
  }
  if (document.readyState === 'complete') start(); else window.addEventListener('load', start);
})();
