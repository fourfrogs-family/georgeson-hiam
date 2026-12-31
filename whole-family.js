/* Everyone in the family tree (family.html). Reads window.FF_WHOLE_FAMILY (whole-family-data.js, built by
   tools/whole_family_gedcom.py) and the archive's branch colours from window.FF_LINES_DATA, so the same file
   serves any archive. Halley, 13 Dec 2026: show the whole family from the tree, unconfirmed people marked
   "Family tree", never dropped. Where research disagrees with the tree the research is shown; the tree's version goes on a
   private keeper list, never on this page (Halley, 13 Dec: review bookkeeping is for the account holder, not visitors). */
(function () {
  'use strict';
  var D = window.FF_WHOLE_FAMILY; if (!D) return;
  var REL = {}, RP = (window.FF_RELATIVES || {}).people || {}; Object.keys(RP).forEach(function (id) { REL[RP[id].n + '|' + RP[id].y] = id; });
  var P = D.people, M = D.meta, byId = {}, byAhn = {};
  // A share link lists only the families it shares (27 Dec 2026), like every other page
  if (window.FFShare && FFShare.on) P = P.filter(function (p) { return p.br && FFShare.has(p.br); });
  P.forEach(function (p) { byId[p.id] = p; if (p.ahn) byAhn[p.ahn] = p; });
  var BR = {}, ORDER = [];
  ((window.FF_LINES_DATA || {}).branches || []).forEach(function (b) { BR[b.key] = { name: b.name, color: b.color }; ORDER.push(b.key); });
  if (M.order) ORDER.sort(function (a, b) { return M.order.indexOf(a) - M.order.indexOf(b); });
  var OTHER = { name: 'Married in, and other links', color: '#B8B0A0' };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function surname(p) { var w = p.n.replace(/\([^)]*\)|"[^"]*"/g, ' ').trim().split(/\s+/); var l = w[w.length - 1] || ''; return /^(sr|jr|i+|reverend|knight)\.?$/i.test(l) && w.length > 1 ? w[w.length - 2] : l; }
  var CONF = { records: ['records', 'Checked against records'], probable: ['probable', 'Probable'], guess: ['probable', 'Probable'],
               tree: ['tree', 'Family tree'], sheet: ['', 'From the family’s research'] };
  var state = { q: '', br: 'all' };
  var main = document.getElementById('wf');

  function link(id) {
    var p = byId[id]; if (!p) return '';
    return '<a href="#' + p.id + '" data-go="' + p.id + '">' + esc(p.n) + '</a>' + (p.y ? ' <span class="muted">' + esc(p.y) + '</span>' : '');
  }
  function list(ids) { return ids.map(link).join(', '); }
  function place(a) { return a ? [a[0], a[1] && window.FFPlace ? FFPlace.full(a[1]) : a[1]].filter(Boolean).map(esc).join(', ') : ''; }
  function row(p) {
    var b = BR[p.br] || OTHER, c = CONF[p.c] || CONF.tree, tags = '';
    if (p.ahn) tags += '<span class="tag line">Direct line</span>';
    tags += '<span class="tag ' + c[0] + '">' + esc(c[1]) + '</span>';
    var f = '';
    if (p.b) f += '<dt>Born</dt><dd>' + place(p.b) + '</dd>';
    if (p.d) f += '<dt>Died</dt><dd>' + place(p.d) + '</dd>';
    if (p.bu) f += '<dt>Buried</dt><dd>' + esc(window.FFPlace ? FFPlace.full(p.bu) : p.bu) + '</dd>';
    if (p.tn) f += '<dt>Note</dt><dd>' + esc(p.tn) + '</dd>';
    if (p.p.length) f += '<dt>Parents</dt><dd>' + list(p.p) + '</dd>';
    if (p.sp.length) f += '<dt>Married</dt><dd>' + p.sp.map(function (s) { return link(s.i) + (s.m ? ' <span class="muted">(' + esc(window.FFPlace ? FFPlace.full(s.m) : s.m) + ')</span>' : ''); }).join('; ') + '</dd>';
    if (p.k.length) f += '<dt>Children</dt><dd>' + list(p.k) + '</dd>';   // no hidden-people counts (Council 13 Dec)
    var src = p.c === 'tree' ? 'From ' + esc(M.tree) + '.' : 'From the family’s research.';
    var cf = '';
    var on = p.a || (!p.lv && REL[p.n + '|' + (p.y || '')]);   // a relative without a slice has a card too (relatives-data.js)
    var acts = on ? '<div class="acts"><a href="wheel.html?person=' + encodeURIComponent(on) + '">See ' + esc(p.lv ? 'them' : (/^(\S{1,4}\.|\S|Ma|Wm|Sir|Dame|Lord|Lady)\s/.test(p.n) ? p.n : p.n.split(' ')[0])) + ' on the Family Wheel</a></div>' : '';
    return '<details id="' + p.id + '" style="--c:' + b.color + '"><summary><span class="nm">' + esc(p.n) + (p.y ? '<small>' + esc(p.y) + '</small>' : '') + '</span>' +
      '<span class="tags">' + tags + '</span><span class="rel">' + esc(p.r) + '</span></summary>' +
      '<div class="body"><dl class="facts">' + f + '</dl><p class="src">' + src + '</p>' + cf + acts + '</div></details>';
  }
  function hay(p) { return (p.n + ' ' + (p.y || '') + ' ' + place(p.b) + ' ' + place(p.d) + ' ' + (p.bu || '') + ' ' + p.r).toLowerCase(); }
  P.forEach(function (p) { p._h = hay(p); p._s = surname(p).toLowerCase(); });

  function render() {
    var q = state.q.trim().toLowerCase();
    var show = P.filter(function (p) {
      if (state.br !== 'all' && (p.br || 'other') !== state.br) return false;
      return !q || q.split(/\s+/).every(function (w) { return p._h.indexOf(w) >= 0; });
    });
    var groups = ORDER.concat(['other']), html = '';
    groups.forEach(function (g) {
      var ps = show.filter(function (p) { return (p.br || 'other') === g; });
      if (!ps.length) return;
      ps.sort(function (a, b) { return a._s.localeCompare(b._s) || (parseInt(a.y, 10) || 9999) - (parseInt(b.y, 10) || 9999) || a.n.localeCompare(b.n); });
      var b = BR[g] || OTHER;
      html += '<h2 class="grp" id="g-' + g + '" style="--c:' + b.color + '"><i></i>' + esc(g === 'other' ? b.name : b.name + ' family') + ' <span>' + ps.length + '</span></h2><div class="ledger">' + ps.map(row).join('') + '</div>';
    });
    document.getElementById('wf-count').textContent = show.length === P.length ? P.length + ' people' : 'Showing ' + show.length + ' of ' + P.length + ' people';
    document.getElementById('wf-list').innerHTML = html || '<div class="none">Nobody matches that. Try fewer letters, or a different family line.</div>';
  }
  function go(id, scroll) {
    var p = byId[id]; if (!p) return;
    var el = document.getElementById(id);
    if (!el) { state.q = ''; state.br = 'all'; sync(); render(); el = document.getElementById(id); }
    if (!el) return;
    el.open = true; el.classList.add('flash'); setTimeout(function () { el.classList.remove('flash'); }, 1600);
    if (scroll !== false) el.scrollIntoView({ block: 'start' });
    var s = el.querySelector('summary'); if (s) s.focus({ preventScroll: true });
  }
  function sync() {
    document.getElementById('wf-q').value = state.q;
    [].forEach.call(document.querySelectorAll('[data-br]'), function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-br') === state.br)); });
  }

  var pills = '<button type="button" class="fb" data-br="all" aria-pressed="true">Everyone</button>' + ORDER.map(function (k) {
    return '<button type="button" class="fb" data-br="' + k + '" aria-pressed="false" style="--c:' + BR[k].color + '"><i></i>' + esc(BR[k].name) + '</button>';
  }).join('') + (P.some(function (p) { return !p.br; }) ? '<button type="button" class="fb" data-br="other" aria-pressed="false" style="--c:' + OTHER.color + '"><i></i>Married in</button>' : '');
  main.innerHTML =
    '<h1>Everyone in the family tree</h1>' +
    '<p class="lede"><b>' + P.length + ' people</b>' + (M.tree ? ' from ' + esc(M.tree) + ' (exported ' + esc(M.export) + '), going back ' + M.deepest + ' generations, together with the family’s own research. ' +
    'People marked <span class="tag tree" style="vertical-align:1px">Family tree</span> have not been checked against records yet.' : window.FFShare && FFShare.on ? '.' : ', going back ' + M.deepest + ' generations.') + '</p>' +
    '<div class="tools"><label class="search"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#4a4250" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4-4"/></svg>' +
    '<input id="wf-q" type="search" placeholder="Search a name, place or year" autocomplete="off" aria-label="Search a name, place or year"></label></div>' +
    '<div class="tools" role="group" aria-label="Family line">' + pills + '</div>' +
    '<p class="count" id="wf-count" aria-live="polite"></p><div id="wf-list"></div>';

  document.getElementById('wf-q').addEventListener('input', function (e) { state.q = e.target.value; render(); });
  [].forEach.call(document.querySelectorAll('[data-br]'), function (b) { b.addEventListener('click', function () { state.br = b.getAttribute('data-br'); sync(); render(); }); });
  document.getElementById('wf-list').addEventListener('click', function (e) {
    var a = e.target.closest('a[data-go]'); if (!a) return;
    e.preventDefault(); history.replaceState(null, '', '#' + a.getAttribute('data-go')); go(a.getAttribute('data-go'));
  });
  render();
  function fromHash() {
    var h = (location.hash || '').slice(1); if (!h) return;
    var m = /^a(\d+)$/.exec(h); if (m && byAhn[m[1]]) h = byAhn[m[1]].id;
    go(h);
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
