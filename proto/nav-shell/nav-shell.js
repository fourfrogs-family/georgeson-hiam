/* Navigation shell prototypes (Council navigation review, 14 Dec 2026). REVIEW COPY: not for the live archive yet.
   Three materially different shells on the SAME selection state (explore.js) and the same permission rule
   (a share link's scope is cut before anything here reads it). Pick one with ?shell=a|b|c (kept for this tab).
     A  Family Home: logo + family name go Home; Home, Family Wheel, Map, Finds, More; Account top right;
        a quiet "You're exploring: Everyone · Change" line under it. Phone: five fixed tabs at the bottom.
     B  One row: logo, then "Exploring: Everyone" as the first thing, then the destinations, Account at the end.
        Phone: one top row and a Menu button that opens a full list; no bottom bar.
     C  A sentence: "[Family Wheel] of [everyone in the family]": where you are and whose family, read as one line,
        each part a button. Account top right. Phone: the same sentence; no bottom bar.
   Every page's old header stays in the page, out of sight, because its scripts still write to it. Its Account and
   Bigger text buttons are moved into the shell (they keep their own behaviour).
*/
(function () {
  'use strict';
  var Q = new URLSearchParams(location.search), SK = 'ff-shell-proto';
  var v = (Q.get('shell') || '').toLowerCase();
  if (v === 'off') { try { sessionStorage.removeItem(SK); } catch (e) {} return; }
  if (!/^[abc]$/.test(v)) { try { v = sessionStorage.getItem(SK) || 'a'; } catch (e) { v = 'a'; } }
  try { sessionStorage.setItem(SK, v); } catch (e) {}
  var path = location.pathname, base = path.slice(0, path.lastIndexOf('/') + 1), page = path.slice(base.length) || 'index.html';
  var view = new URLSearchParams(location.search).get('view') || '';

  var SITE = window.FF_SHELL_SITE || {};
  // the family's names come from the (share-cut) branch list, so a share link never names a branch it leaves out
  var FAMILY = (window.FFExplore ? FFExplore.order() : ((window.FF_LINES_DATA || {}).branches || []).map(function (b) { return b.name; })).join(' \u00b7 ');
  var ICON = {
    home: '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/><path d="M10 19.5v-5h4v5"/>',
    wheel: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v6M12 15v6M3 12h6M15 12h6"/>',
    map: '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
    finds: '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="m21 17-5-5-8 7"/>',
    more: '<circle cx="5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="19" cy="12" r="1.6"/>',
    menu: '<path d="M4 7h16M4 12h16M4 17h16"/>'
  };
  function ic(k) { return '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICON[k] + '</svg>'; }
  var MAIN = [
    { k: 'home', t: 'Home', s: 'Home', href: 'index.html', on: /^index\.html$/ },
    { k: 'wheel', t: 'Family Wheel', s: 'Wheel', href: 'wheel.html', on: /^wheel\.html$/ },
    { k: 'map', t: 'Map', s: 'Map', href: 'storymap.html', on: /^storymap\.html$/, not: 'timeline' },
    { k: 'finds', t: 'Finds', s: 'Finds', href: 'discoveries.html', on: /^discoveries\.html$/ }
  ];
  var MORE = [
    { t: 'Timeline', d: 'Every event in order', href: 'storymap.html?view=timeline', on: function () { return page === 'storymap.html' && view === 'timeline'; } },
    { t: 'Family Calendar', d: 'Birthdays and anniversaries by day', href: 'calendar.html', on: function () { return page === 'calendar.html'; } },
    { t: 'Family Mysteries', d: 'Questions the family can help answer', href: 'mysteries.html', on: function () { return page === 'mysteries.html'; } },
    { t: 'Add a date', d: 'Tell us about a birthday or anniversary', href: 'add-date.html', on: function () { return page === 'add-date.html'; } }
  ];
  function isHere(m) { return m.on.test(page) && !(m.not && view === m.not); }
  var here = MAIN.filter(isHere)[0] || null, hereMore = MORE.filter(function (m) { return m.on(); })[0] || null;
  function esc(t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
  // links into the Wheel carry the person being explored, so the Wheel opens on them
  function href(h) { var p = window.FFExplore && FFExplore.person(); return p && /^wheel\.html$/.test(h) ? h + '?person=' + encodeURIComponent(p) : h; }

  var CSS = ''
    + 'header:has(nav.site-nav):not(#ffs *), .sitebar:not(#ffs *), header.top:not(#ffs *):has(#pills), .ff-sticky-head:has(nav.site-nav){display:none!important}'
    + '#ffs .ff-textsize, #ffs .ff-acct-w, #ffs .ff-acct{position:relative!important;left:auto!important;right:auto!important;top:auto!important;margin:0!important;transform:none!important;order:0!important}'
    + '#ffs .ff-textsize{width:auto!important;min-width:44px;height:44px!important}'
    + '#ffs .ffx-done{color:#fff!important}'
    + '@media (max-width:760px){#ffs .ff-textsize{padding:0 10px!important;font-size:0!important;gap:0!important}#ffs .ff-textsize .aa{font-size:16px!important}'
    + ' .ffs-a .ffx{flex-wrap:wrap;row-gap:0}.ffs-a .ffx-eyebrow{display:none}.ffs-a .ffx-now{flex:0 1 auto;min-width:0}.ffs-a .ffx-now::before{content:"Exploring:";font-weight:500;color:#5c5262;margin-right:2px}'
    + ' .ffs-brand b{overflow:hidden;text-overflow:ellipsis}.ffs-brand{flex:1 1 auto}'
    + ' #ffs .ffx-tmp{order:9;flex:1 0 100%;font-size:14px;padding-bottom:4px}#ffs .ffx-back{white-space:nowrap;margin-left:auto}#ffs .ffx-now{flex:0 0 auto}}'
    + '@media (max-width:900px){.ffs-b .ffs-row{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:4px 8px}.ffs-b .ffs-ctxslot{grid-column:1/-1;grid-row:2}.ffs-b .ffs-nav{display:none}.ffs-b .ffs-brand{min-width:0}.ffs-b .ffs-brand b{overflow:hidden;text-overflow:ellipsis}.ffs-b .ffs-menu-b{margin-left:0!important}.ffs-b .ffs-ctxslot{order:5;flex:1 0 100%}}'
    + '.ffs{--ink:#2a1a2c;--hair:#e4dccf;--paper:#fbf8f2;font:400 15px/1.35 Inter,system-ui,sans-serif;color:var(--ink);background:var(--paper);border-bottom:1px solid var(--hair);position:relative;z-index:1100;flex:none}'
    + '.ffs a,.ffs button{color:inherit}.ffs :focus-visible{outline:3px solid var(--ink);outline-offset:2px}'
    + '.ffs-row{display:flex;align-items:center;gap:12px;padding:6px 20px;min-height:56px;box-sizing:border-box}'
    + '.ffs-brand{display:inline-flex;align-items:center;gap:10px;min-height:44px;text-decoration:none;color:var(--ink);min-width:0}'
    + '.ffs-brand img{width:36px;height:36px;flex:none}.ffs-brand .n{display:flex;flex-direction:column;min-width:0}'
    + '.ffs-brand b{font:700 17px/1.15 "Playfair Display",Georgia,serif;white-space:nowrap}.ffs-brand small{font:500 13px/1.2 Inter,system-ui,sans-serif;color:#5c5262;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
    + '.ffs-nav{display:flex;align-items:center;gap:2px;margin-left:auto}'
    + '.ffs-nav a,.ffs-nav button.ffs-more-b{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 14px;border-radius:999px;text-decoration:none;font:600 15px Inter,system-ui,sans-serif;border:0;background:none;cursor:pointer;white-space:nowrap}'
    + '.ffs-nav a:hover,.ffs-nav button:hover{background:#f1ebe0}.ffs-nav [aria-current="page"],.ffs-nav button.ffs-more-b[aria-current="page"]{background:var(--ink);color:#fff!important}'
    + '.ffs-end{display:flex;align-items:center;gap:6px;flex:none}'
    + '.ffs .ff-acct-w{position:relative}.ffs .ff-textsize{min-height:44px}'
    + '.ffs-ctx{display:flex;align-items:center;gap:12px;padding:4px 20px 6px;min-height:48px;box-sizing:border-box;border-top:1px solid #efe8dc}'
    + '.ffs-more{position:relative}.ffs-mpan{position:absolute;right:0;top:calc(100% + 4px);z-index:1300;width:300px;background:#fff;border:1px solid #d8cfc0;border-radius:14px;box-shadow:0 12px 32px rgba(42,26,44,.2);padding:8px;list-style:none;margin:0}'
    + '.ffs-mpan[hidden]{display:none}.ffs-mpan a{display:flex;flex-direction:column;justify-content:center;align-items:flex-start;text-align:left;min-height:52px;padding:4px 12px;border-radius:10px;text-decoration:none;font-weight:600}'
    + '.ffs-mpan a span{font-weight:400;font-size:14px;color:#5c5262}.ffs-mpan a:hover{background:#f6f1e8}.ffs-mpan a[aria-current="page"]{background:#f3ede3}'
    /* A: phone bottom bar */
    + '.ffs-tabs{display:none}'
    + '@media (max-width:760px){'
    + ' .ffs-a .ffs-nav{display:none}.ffs-a .ffs-row{padding:4px 12px}.ffs-a .ffs-ctx{padding:2px 12px 4px}'
    + ' .ffs-a .ffs-brand small{display:none}.ffs-a .ff-textsize .w,.ffs-a .ff-textsize span:not([aria-hidden]){display:none}'
    + ' .ffs-tabs{display:grid;grid-template-columns:repeat(5,1fr);position:fixed;left:0;right:0;bottom:0;z-index:1250;background:#fff;border-top:1px solid #d8cfc0;padding:0 0 env(safe-area-inset-bottom)}'
    + ' .ffs-tabs a,.ffs-tabs button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:60px;border:0;background:none;text-decoration:none;font:600 13px Inter,system-ui,sans-serif;color:var(--ink);cursor:pointer}'
    + ' .ffs-tabs [aria-current="page"]{color:var(--ink);background:#f3ede3;box-shadow:inset 0 3px 0 var(--ink)}'
    + ' html.ffs-has-tabs body{padding-bottom:64px!important}html.ffs-has-tabs{--ffx-bottom:64px}'
    + ' .ffs-tabs .ffs-mpan{position:fixed;left:8px;right:8px;bottom:72px;top:auto;width:auto}'
    + '}'
    /* B: one row */
    + '.ffs-b .ffs-row{gap:16px}.ffs-b .ffx{flex:0 1 auto;border-left:1px solid var(--hair);padding-left:16px}.ffs-b .ffx-eyebrow{display:none}'
    + '.ffs-b .ffx-now::before{content:"Exploring:";font-weight:500;color:#5c5262;margin-right:2px}'
    + '.ffs-b .ffs-menu-b{display:none}'
    + '@media (max-width:1100px){.ffs-b .ffs-nav a{padding:0 10px}}'
    + '@media (max-width:900px){.ffs-b .ffs-row{flex-wrap:wrap;padding:4px 12px}.ffs-b .ffs-nav{display:none}.ffs-b .ffs-menu-b{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 12px;border:1px solid var(--hair);border-radius:999px;background:#fff;font:600 15px Inter,system-ui,sans-serif;cursor:pointer;margin-left:auto}'
    + ' .ffs-b .ffx{border-left:0;padding:0}.ffs-b .ffs-brand small{display:none}}'
    + '.ffs-sheet{position:fixed;inset:0;z-index:1400;background:rgba(42,26,44,.35);display:flex;justify-content:flex-end}.ffs-sheet[hidden]{display:none}'
    + '.ffs-sheet .in{background:#fff;width:min(360px,100%);height:100%;overflow:auto;padding:12px 16px;box-sizing:border-box}'
    + '.ffs-sheet a{display:flex;align-items:center;gap:12px;min-height:56px;padding:0 8px;border-radius:10px;text-decoration:none;font:600 17px Inter,system-ui,sans-serif;color:var(--ink)}.ffs-sheet a[aria-current="page"]{background:#f3ede3}'
    + '.ffs-sheet a small{display:block;font:400 14px Inter,system-ui,sans-serif;color:#5c5262}.ffs-sheet h2{font:700 13px Inter,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#5c5262;margin:16px 8px 4px}'
    + '.ffs-sheet .x{min-height:44px;min-width:44px;border:1px solid var(--hair);border-radius:999px;background:#fff;font:600 15px Inter,system-ui,sans-serif;cursor:pointer;padding:0 14px}'
    /* C: a sentence */
    + '.ffs-c .ffs-row{gap:10px}.ffs-c .ffs-brand .n{display:none}'
    + '.ffs-sent{display:flex;align-items:center;flex-wrap:wrap;gap:2px 6px;min-width:0;font:600 20px/1.25 "Playfair Display",Georgia,serif}'
    + '.ffs-sent .of{font:400 17px Inter,system-ui,sans-serif;color:#5c5262}'
    + '.ffs-sent .where{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 10px;border:1px solid var(--hair);border-radius:12px;background:#fff;font:inherit;cursor:pointer}'
    + '.ffs-c .ffx{display:inline-flex}.ffs-c .ffx-eyebrow{display:none}.ffs-c .ffx-now{display:none}'
    + '.ffs-c .ffx-chg{font:inherit;text-decoration:none;min-height:44px;padding:0 10px;border:1px solid var(--hair);border-radius:12px;background:#fff}'
    + '.ffs-c .ffx-chg::after,.ffs-sent .where::after{content:"";width:8px;height:8px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg) translateY(-3px);margin-left:8px;display:inline-block}'
    + '.ffs-c .ffx-tmp{font:400 14px Inter,system-ui,sans-serif}.ffs-c .ffx-back{font:600 15px Inter,system-ui,sans-serif}'
    + '.ffs-c .ffs-wpan{left:0;right:auto}'
    + '@media (max-width:760px){.ffs-c .ffs-row{flex-wrap:wrap;padding:4px 12px}.ffs-sent{order:5;flex:1 0 100%;font-size:18px}.ffs-c .ff-textsize .w,.ffs-c .ff-textsize span:not([aria-hidden]){display:none}}'
    + '@media (prefers-reduced-motion:reduce){.ffs *{transition:none!important}}';

  function logo() {
    var src = (document.querySelector('link[rel="icon"][type="image/svg+xml"]') || {}).href || 'favicon.svg';
    return '<a class="ffs-brand" href="index.html" aria-label="' + esc(FAMILY || 'Family archive') + ', Home"' + (page === 'index.html' ? ' aria-current="page"' : '') + '><img src="' + esc(src) + '" alt=""><span class="n"><b>' + esc(SITE.title || 'Family Archive') + '</b><small>' + esc(FAMILY) + '</small></span></a>';
  }
  function navLinks() {
    return MAIN.map(function (m) { return '<a href="' + esc(href(m.href)) + '"' + (here === m ? ' aria-current="page"' : '') + '>' + esc(m.t) + '</a>'; }).join('')
      + '<span class="ffs-more"><button type="button" class="ffs-more-b" aria-expanded="false" aria-controls="ffs-mpan"' + (hereMore ? ' aria-current="page"' : '') + '>' + (hereMore ? esc(hereMore.t) : 'More') + ' <span aria-hidden="true">&#9662;</span></button>' + morePanel('ffs-mpan') + '</span>';
  }
  function morePanel(id) {
    return '<ul class="ffs-mpan" id="' + id + '" hidden>' + MORE.map(function (m) { return '<li><a href="' + esc(m.href) + '"' + (m.on() ? ' aria-current="page"' : '') + '>' + esc(m.t) + '<span>' + esc(m.d) + '</span></a></li>'; }).join('') + '</ul>';
  }
  function tabs() {
    return '<nav class="ffs-tabs" aria-label="Main">' + MAIN.map(function (m) { return '<a href="' + esc(href(m.href)) + '"' + (here === m ? ' aria-current="page"' : '') + '>' + ic(m.k) + esc(m.s) + '</a>'; }).join('')
      + '<span class="ffs-more" style="display:contents"><button type="button" class="ffs-more-b" aria-expanded="false" aria-controls="ffs-mpan2"' + (hereMore ? ' aria-current="page"' : '') + '>' + ic('more') + 'More</button>' + morePanel('ffs-mpan2') + '</span></nav>';
  }
  function sheet() {
    return '<div class="ffs-sheet" id="ffs-sheet" hidden><div class="in" role="dialog" aria-modal="true" aria-label="Menu"><button type="button" class="x" data-close>Close</button>'
      + '<h2>Go to</h2>' + MAIN.map(function (m) { return '<a href="' + esc(href(m.href)) + '"' + (here === m ? ' aria-current="page"' : '') + '>' + ic(m.k) + '<span>' + esc(m.t) + '</span></a>'; }).join('')
      + '<h2>More</h2>' + MORE.map(function (m) { return '<a href="' + esc(m.href) + '"' + (m.on() ? ' aria-current="page"' : '') + '><span>' + esc(m.t) + '<small>' + esc(m.d) + '</small></span></a>'; }).join('') + '</div></div>';
  }
  function whereName() { return here ? here.t : hereMore ? hereMore.t : 'This page'; }

  function build() {
    if (document.getElementById('ffs')) return;
    var st = document.createElement('style'); st.id = 'ffs-css'; st.textContent = CSS; document.head.appendChild(st);
    var el = document.createElement('div'); el.id = 'ffs'; el.className = 'ffs ffs-' + v; el.setAttribute('data-shell', v);
    var h;
    if (v === 'a') {
      h = '<div class="ffs-row">' + logo() + '<nav class="ffs-nav" aria-label="Main">' + navLinks() + '</nav><div class="ffs-end"></div></div>'
        + '<div class="ffs-ctx"></div>' + tabs();
      document.documentElement.classList.add('ffs-has-tabs');
    } else if (v === 'b') {
      h = '<div class="ffs-row">' + logo() + '<span class="ffs-ctxslot"></span><nav class="ffs-nav" aria-label="Main">' + navLinks() + '</nav>'
        + '<button type="button" class="ffs-menu-b" aria-expanded="false" aria-controls="ffs-sheet">' + ic('menu') + 'Menu</button><div class="ffs-end"></div></div>' + sheet();
    } else {
      h = '<div class="ffs-row">' + logo() + '<div class="ffs-sent"><span class="ffs-more"><button type="button" class="where ffs-more-b" aria-expanded="false" aria-controls="ffs-wpan" aria-label="You are on ' + esc(whereName()) + '. Go somewhere else">' + esc(whereName()) + '</button>'
        + '<ul class="ffs-mpan ffs-wpan" id="ffs-wpan" hidden>' + MAIN.concat(MORE).map(function (m) { var cur = m.on && (typeof m.on === 'function' ? m.on() : isHere(m)); return '<li><a href="' + esc(href(m.href)) + '"' + (cur ? ' aria-current="page"' : '') + '>' + esc(m.t) + (m.d ? '<span>' + esc(m.d) + '</span>' : '') + '</a></li>'; }).join('') + '</ul></span>'
        + '<span class="of">of</span><span class="ffs-ctxslot"></span></div><div class="ffs-end" style="margin-left:auto"></div></div>';
    }
    el.innerHTML = h;
    document.body.insertBefore(el, document.body.firstChild);
    // the chooser, in the spot this shell gives it
    var slot = el.querySelector('.ffs-ctx, .ffs-ctxslot');
    if (window.FFExplore && slot) FFExplore.control(slot);
    if (v === 'c') { var t = el.querySelector('.ffx-chg'); if (t) relabelC(); document.addEventListener('ff-family-change', relabelC); }
    // Bigger text and Account keep their own buttons and behaviour: they are moved in, not copied
    var end = el.querySelector('.ffs-end');
    function move() {
      var tx = document.querySelector('body > :not(#ffs) .ff-textsize'), ac = document.querySelector('body > :not(#ffs) .ff-acct-w');
      if (tx) end.appendChild(tx); if (ac) end.appendChild(ac);
      return !!ac;
    }
    if (!move()) { var n = 0, iv = setInterval(function () { if (move() || ++n > 40) clearInterval(iv); }, 100); }
    // menus
    el.addEventListener('click', function (ev) {
      var mb = ev.target.closest('.ffs-more-b');
      if (mb) { var p = document.getElementById(mb.getAttribute('aria-controls')), o = p.hidden; closeAll(); p.hidden = !o; mb.setAttribute('aria-expanded', String(o)); if (o) { var a = p.querySelector('a'); if (a) a.focus(); } return; }
      var m = ev.target.closest('.ffs-menu-b'); if (m) { var s = document.getElementById('ffs-sheet'); s.hidden = false; m.setAttribute('aria-expanded', 'true'); s.querySelector('[data-close]').focus(); return; }
      if (ev.target.closest('[data-close]') || ev.target.classList.contains('ffs-sheet')) { document.getElementById('ffs-sheet').hidden = true; var mm = el.querySelector('.ffs-menu-b'); mm.setAttribute('aria-expanded', 'false'); mm.focus(); }
    });
    function closeAll(back) { el.querySelectorAll('.ffs-mpan').forEach(function (p) { if (!p.hidden && back) { var b = el.querySelector('[aria-controls="' + p.id + '"]'); if (b) b.focus(); } p.hidden = true; }); el.querySelectorAll('.ffs-more-b').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); }); }
    document.addEventListener('keydown', function (ev) { if (ev.key !== 'Escape') return; closeAll(true); var s = document.getElementById('ffs-sheet'); if (s && !s.hidden) { s.hidden = true; el.querySelector('.ffs-menu-b').focus(); } });
    document.addEventListener('pointerdown', function (ev) { if (!ev.target.closest('.ffs-more')) closeAll(false); }, true);
  }
  // C reads as a sentence: "[Family Wheel] of [everyone in the family]"
  function relabelC() {
    var b = document.querySelector('.ffs-c .ffx-chg'); if (!b || !window.FFExplore) return;
    var l = FFExplore.label(); b.textContent = /^Everyone/.test(l) ? l.charAt(0).toLowerCase() + l.slice(1) : 'the ' + l.replace(/^the /, '');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
  // the chooser repaints itself on change; C's sentence follows
  document.addEventListener('click', function () { if (v === 'c') setTimeout(relabelC, 0); }, true);
})();
