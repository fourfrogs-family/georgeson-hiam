/* timeline-decades.js: the Timeline opens on one decade (Halley, 31 Dec 2026: "One decade at a time").
   Identical in every archive that uses it. storymap.html builds the entries; this file decides which of them show,
   draws the list, and runs the arrows, Jump to and View options. Installed by tools/timeline_decades_31dec.py.
   - Every control keeps its place and size: a disabled arrow keeps its slot, both panels open over the page.
   - ?dec=1880, ?dec=all, ?tlwho=P014 or ?tlat=Hamilton, Ohio keeps the choice on Back and in a copied address.
     ?year= opens that year's decade.
   - With nothing in the address it opens on the decade with the most family stories.
   - Search words (?tlq=) look through every year. */
(function () {
  'use strict';
  var all = [], shown = null, last = null, pick = null;
  var q0 = new URLSearchParams(location.search), want = q0.get('dec'), yr = parseInt(q0.get('year'), 10);
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var dec = function (y) { return Math.floor(y / 10) * 10; };
  var narrow = function () { return matchMedia('(max-width:700px)').matches; };
  want = want === 'all' ? 'all' : /^\d{3,4}$/.test(want || '') ? dec(+want) : null;
  if (yr >= 1000 && yr <= 2100) want = 'y' + yr;
  if (q0.get('tlwho')) pick = { k: 'person', v: q0.get('tlwho') }; else if (q0.get('tlat')) pick = { k: 'place', v: q0.get('tlat') };
  function decades() { var s = {}; all.forEach(function (i) { s[dec(i.year)] = 1; }); return Object.keys(s).map(Number).sort(function (a, b) { return a - b; }); }
  function near(y) { return all.reduce(function (a, b) { return Math.abs(b.year - y) < Math.abs(a.year - y) ? b : a; }).year; }
  function best() {
    var n = {};
    all.forEach(function (i) { var d = dec(i.year); n[d] = (n[d] || 0) + (i.isLore ? 100 : i.isHist ? 0 : 1); });
    return +Object.keys(n).sort(function (a, b) { return n[b] - n[a] || a - b; })[0];
  }
  function place(p) { p = String(p || '').trim(); try { return window.FFPlace ? FFPlace.short(p) : p; } catch (e) { return p; } }
  /* "Sand Lick & Waneta, Kentucky" is found under each of its two towns */
  function each(p) {
    var m = /^(.+) & ([^,&]+), ([^,]+)$/.exec(p); if (!m) return p ? [p] : [];
    var co = / Counties$/.test(m[2]);
    return m[1].split(', ').concat(m[2].replace(/ Counties$/, '')).map(function (x) { return x + (co ? ' County' : '') + ', ' + m[3]; });
  }
  function places(i) {
    if (i.isHist || i.isDoc) return [];
    return (i.from ? [i.from, i.to] : [i.isLore ? i.place : i.title]).reduce(function (a, p) { return a.concat(each(place(p))); }, []);
  }
  function linked(i) {
    if (i._h === undefined) i._h = i.descHtml || (window.FFLink && i.desc && !i.isHist ? FFLink.html(String(i.desc), i.who || []) : i.desc || '');
    return i._h;
  }
  function people(i) {
    if (i._p) return i._p;
    var o = {}, m, re = /person=(P\d+)[^>]*>([^<]+)</g, h = linked(i) + (i.whoName && window.FFLink ? FFLink.html(i.whoName, []) : '');
    while ((m = re.exec(h))) o[m[1]] = o[m[1]] || m[2];
    ((i.doc && i.doc.pp) || []).forEach(function (x) { if (x[1]) o[x[1]] = x[0]; });
    (i.who || []).forEach(function (id) { o[id] = o[id] || ''; });
    return (i._p = o);
  }
  /* history sits under the family story it explains (Halley, 31 Dec 2026). timeline-history.js says which goes where. */
  function attach(items) {
    for (var n = items.length; n--;) if (items[n].isHist) items.splice(n, 1);
    if (!state.tlShowHistory) return;
    (window.TL_HISTORY || []).forEach(function (h) { var i = items.filter(function (x) { return hosts(h, x); })[0]; if (i) i.hist = h; });
  }
  function hosts(h, i) {
    var k = h.at[0], t = h.at[1];
    if (i.isDoc) return false;
    return k === 'l' ? !!i.isLore && i.title === t : k === 'e' ? i.kind === 'e' && i.title === t : i.kind === 'm' && i.whoName === t && i.to === h.at[2];
  }
  function hist(i) {
    var h = i.hist; if (!h) return '';
    return '<details class="tld-hist"><summary>What was happening then: <b>' + esc(h.t) + '</b>, ' + esc(h.w) + '</summary><p>' + esc(h.d) + (h.u ? ' <a href="' + esc(h.u) + '" target="_blank" rel="noopener">' + esc(h.s) + '</a>' : '') + '</p></details>';
  }
  /* storymap.html calls this with every entry the switches and the family choice allow, oldest first */
  function view(items) {
    all = items;
    if (!all.length) { shown = null; paint(); return all; }
    if (state.tlSearch.trim()) { shown = 'search'; paint(); return all; }
    if (pick) {
      var r = all.filter(function (i) { return pick.k === 'person' ? people(i)[pick.v] !== undefined : places(i).indexOf(pick.v) >= 0; });
      if (r.length) {
        if (!pick.t) pick.t = pick.k === 'place' ? pick.v : r.map(function (i) { return people(i)[pick.v]; }).sort(function (a, b) { return b.length - a.length; })[0] || 'One person';
        shown = 'pick'; paint(); return r;
      }
    }
    if (want === 'all') { shown = 'all'; paint(); return all; }
    if (typeof want === 'string') { var y = +want.slice(1); shown = dec(near(y)); }
    else {
      var ds = decades(), d = want == null ? best() : want;
      shown = ds.reduce(function (a, b) { return Math.abs(b - d) < Math.abs(a - d) ? b : a; });
    }
    last = shown; paint();
    return all.filter(function (i) { return dec(i.year) === shown; });
  }
  function base() { return typeof shown === 'number' ? shown : last; }
  function step(n) {
    var ds = decades(), b = base();
    if (b == null) return n > 0 ? ds[0] : null;
    return n > 0 ? ds.filter(function (d) { return d > b; })[0] : ds.filter(function (d) { return d < b; }).pop();
  }
  function paint() {
    [].forEach.call(document.querySelectorAll('.tl-layout-btn'), function (b) { b.setAttribute('aria-pressed', String(b.dataset.layout === state.tlLayout)); });
    [['tld-prev', -1, 'Earlier'], ['tld-next', 1, 'Later']].forEach(function (x) {
      var b = $(x[0]); if (!b) return;
      var d = step(x[1]);
      b.setAttribute('aria-disabled', String(d == null));
      b.setAttribute('aria-label', d == null ? x[2] + ': no more entries' : x[2] + ': ' + d + 's');
    });
  }
  function title() {
    if (shown === 'search') return 'Search: ' + state.tlSearch.trim();
    if (shown === 'pick') return pick.t;
    if (shown === 'all') return 'All years';
    return shown == null ? '' : shown + 's';
  }
  function head() {
    return shown == null || shown === 'search' ? '' : '<div class="tld-head"><h2 id="tld-h" tabindex="-1">' + esc(title()) + '</h2></div>';   // a search is already named on the page
  }
  function foot() {
    var d = step(1);
    if (typeof shown !== 'number') return shown !== 'pick' ? '' : '<p class="tld-foot"><button type="button" class="tld-link" data-dec="back">Back to one decade</button></p>';
    return d == null ? '' : '<p class="tld-foot"><button type="button" class="tld-link" data-dec="' + d + '">Next: ' + d + 's</button></p>';
  }
  function row(i) {
    var kind = i.isLore ? 'lore' : i.isDoc ? 'doc' : '';
    var k = [i.kl, i.rest].filter(Boolean).map(esc).join(' &middot; ');
    var docs = i.isDoc ? i.docList : (state.tlShowDocs && i.docs) || [], at = i.isDoc ? i.docPos : 0, d = DOCS[docs[at]];
    var pic = d ? '<button type="button" class="tld-pic" onclick="openDocs([' + docs.join(',') + '],' + at + ')" aria-label="' + esc('Open ' + d.t + (!i.isDoc && docs.length > 1 ? ' and ' + (docs.length - 1) + ' more' : '')) + '"><img src="' + esc(d.u) + '" alt="" loading="lazy" width="84" height="84" style="object-position:' + imgFocus(d.u) + '">' + (!i.isDoc && docs.length > 1 ? '<span>+' + (docs.length - 1) + '</span>' : '') + '</button>' : '';
    return '<li class="tld-row' + (i.dashed ? ' is-dash' : '') + '" data-year="' + i.year + '" style="--c:' + i.col + '"><div class="y">' + esc(i.yt || i.year) + '</div><div class="b"><h3>' + i.title + '</h3>' +
      '<p class="k">' + (kind ? '<i class="' + kind + '"></i>' : '') + k + '</p><p class="d">' + linked(i) + '</p>' + hist(i) +
      (i.kind ? '<a class="tld-map" href="' + tlHref(i.kind, i.idx) + '" onclick="return tlGo(\'' + i.kind + '\',' + i.idx + ',event)">Locate on Map &rarr;</a>' : '') + '</div>' + pic + '</li>';
  }
  function list(items) { return head() + '<ol class="tld-list">' + items.map(row).join('') + '</ol>' + foot(); }

  /* ---- going somewhere */
  function save() {
    try {
      var q = new URLSearchParams(location.search); ['year', 'dec', 'tlwho', 'tlat'].forEach(function (k) { q.delete(k); });
      if (want != null) q.set('dec', want);
      if (pick) q.set(pick.k === 'person' ? 'tlwho' : 'tlat', pick.v);
      history.replaceState(history.state, '', location.pathname + '?' + q.toString() + location.hash);
    } catch (e) {}
  }
  function clearSearch() {
    if (!state.tlSearch) return;
    var i = $('tl-search-input'); i.value = ''; i.dispatchEvent(new Event('input', { bubbles: true }));   // the page and the header search both follow the field
  }
  /* a computer scrolls the list; a phone scrolls the page, and the controls stay at its top edge under the same finger */
  function top() {
    $('timeline-scroll').scrollTop = 0;
    var v = $('view-timeline').getBoundingClientRect().top; if (v < 0) window.scrollBy(0, v);
  }
  function to(el) { el.scrollIntoView({ block: 'start', behavior: 'instant' }); }
  function go(w, y, from) {
    pick = null; want = w; clearSearch();
    top(); save(); renderTimeline(); top();
    var target = null;
    if (y) target = first(y);
    if (target) to(target);
    say(title());
    if (from !== 'arrow') { var f = target || $('tld-h'); if (f) { if (!f.hasAttribute('tabindex')) f.setAttribute('tabindex', '-1'); f.focus({ preventScroll: true }); } }
  }
  function first(y) { return [].slice.call(document.querySelectorAll('#timeline-content [data-year]')).filter(function (e) { return +e.dataset.year >= y; })[0]; }
  function choose(k, v, t) {
    clearSearch(); pin(); pick = { k: k, v: v, t: t }; top(); save(); renderTimeline(); top(); say(t);
    var h = $('tld-h'); if (h) h.focus({ preventScroll: true });
  }
  /* once someone uses the page, the decade they are on stays, whatever they switch on or off */
  function pin() { if (state.view === 'timeline' && typeof shown === 'number' && typeof want !== 'number') { want = shown; save(); } }
  function say(t) { var s = $('tld-say'); if (s) s.textContent = t; }

  /* ---- the two panels */
  function shut(back) {
    [['tld-jump', 'tld-jump-pop'], ['tl-opts-btn', 'tl-bar']].forEach(function (x) {
      var b = $(x[0]), p = $(x[1]);
      if (b.getAttribute('aria-expanded') === 'true') { p.classList.remove('is-open'); b.setAttribute('aria-expanded', 'false'); if (back) b.focus(); }
    });
  }
  function open(bid, pid) {
    var b = $(bid), p = $(pid), on = b.getAttribute('aria-expanded') === 'true';
    shut(false); if (on) return;
    p.classList.add('is-open'); b.setAttribute('aria-expanded', 'true');
    var z = p.getBoundingClientRect().width / p.offsetWidth || 1;
    if (pid === 'tld-jump-pop' || narrow()) p.style.maxHeight = Math.max(200, (innerHeight - p.getBoundingClientRect().top - (narrow() ? 72 : 16)) / z) + 'px';
  }
  function fill() {
    var ds = decades(), ppl = {}, pls = {};
    all.forEach(function (i) { var p = people(i); Object.keys(p).forEach(function (id) { if (p[id].length > (ppl[id] || '').length) ppl[id] = p[id]; }); places(i).forEach(function (x) { pls[x] = 1; }); });
    $('tld-decs').innerHTML = ds.map(function (d) { return '<button type="button" data-dec="' + d + '"' + (d === shown ? ' aria-current="true"' : '') + '>' + d + 's</button>'; }).join('') + '<button type="button" id="tld-all" data-dec="all"' + (shown === 'all' ? ' aria-current="true"' : '') + '>All years</button>';
    var opt = function (first, rows, cur) { return '<option value="">' + first + '</option>' + rows.map(function (r) { return '<option value="' + esc(r[0]) + '"' + (r[0] === cur ? ' selected' : '') + '>' + esc(r[1]) + '</option>'; }).join(''); };
    var az = function (a, b) { return a[1].localeCompare(b[1]); };
    $('tld-person').innerHTML = opt('Choose a person', Object.keys(ppl).filter(function (id) { return ppl[id]; }).map(function (id) { return [id, ppl[id]]; }).sort(az), pick && pick.k === 'person' ? pick.v : '');
    $('tld-place').innerHTML = opt('Choose a place', Object.keys(pls).map(function (x) { return [x, x]; }).sort(az), pick && pick.k === 'place' ? pick.v : '');
  }
  function wire() {
    if (!$('tld-bar')) return;
    $('tld-prev').addEventListener('click', function () { var d = step(-1); if (d != null) { shut(); go(d, 0, 'arrow'); } });
    $('tld-next').addEventListener('click', function () { var d = step(1); if (d != null) { shut(); go(d, 0, 'arrow'); } });
    $('tld-jump').addEventListener('click', function () { if (this.getAttribute('aria-expanded') !== 'true') fill(); open('tld-jump', 'tld-jump-pop'); });
    $('tl-opts-btn').addEventListener('click', function () { open('tl-opts-btn', 'tl-bar'); });
    $('tld-jump-pop').addEventListener('click', function (e) { var b = e.target.closest('[data-dec]'); if (b) { shut(); go(b.dataset.dec === 'all' ? 'all' : +b.dataset.dec); } });
    $('tld-go').addEventListener('submit', function (e) {
      e.preventDefault();
      var y = parseInt($('tld-year').value, 10), err = $('tld-err');
      if (!(y >= 1000 && y <= 2100)) { err.textContent = 'Type a year with four numbers, such as 1900.'; $('tld-year').focus(); return; }
      if (!all.length) return;
      err.textContent = ''; shut();
      var n = near(y); go(dec(n), n);
      if (n !== y) { var t = 'No entries in ' + y + '. The nearest is ' + n + '.', h = document.querySelector('.tld-head'); say(t); if (h) h.insertAdjacentHTML('beforeend', '<p>' + t + '</p>'); top(); }
    });
    ['person', 'place'].forEach(function (k) { $('tld-' + k + '-go').addEventListener('click', function () { var s = $('tld-' + k); if (!s.value) { s.focus(); return; } shut(); choose(k, s.value, s.options[s.selectedIndex].text); }); });
    $('timeline-content').addEventListener('click', function (e) { var b = e.target.closest('.tld-link'); if (!b) return; if (b.dataset.dec === 'back') go(last); else go(+b.dataset.dec); });
    ['pointerdown', 'keydown'].forEach(function (k) { $('view-timeline').addEventListener(k, pin, true); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && $('tl-key-pop').hidden) shut(true); });
    document.addEventListener('click', function (e) { if (!e.target.closest('#tld-top, #tl-key-pop, #doc-lightbox') && document.contains(e.target)) shut(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire); else wire();
  window.TLD = { history: attach, hist: hist, to: to, view: view, list: list, head: head, foot: foot };
})();
