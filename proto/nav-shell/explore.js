/* "Who would you like to explore?"  One selection state for the whole archive (nav shell prototype, 14 Dec 2026).
   Council navigation review, Halley agreed 14 Dec 2026: "a visitor chooses whose family they want to explore, and the site remembers."

   ONE authoritative state per archive (localStorage "ff-explore:<archive path>"): it follows the visitor across pages and
   never crosses into another archive. Three ways in, then "More ways to choose":
     Everyone  |  a family ("Hiam family")  |  a person, with an explicit relationship scope
     More ways: a smaller family line ("Dailey line"), or Compare family lines (removable chips; "anyone in either"
     or "only where these lines connect").
   Everything reads this state:
     - window.FFLines keeps its old API (branches, lines, active, keep, pids, mount, sync), so every page's own filters
       read this state instead of their own copies;
     - the page's own branch buttons stay in the page, out of sight, as the page's way in: they are pressed to match the
       state, and a change the page makes by itself (a ?branch= link, a Wheel wedge) is read back into the state;
     - the StoryMap's own line row is pressed the same way;
     - "ff-family-change" fires on document after every change.
   Not access control: a branch share link (?share=, branch-share.js) cuts FF_LINES_DATA and FF_PEOPLE before this file
   reads them, so the chooser can only offer what the link shares and "Everyone" means everyone the link shares.
   A direct link to a person, photo or mystery opens that item: if the saved choice would hide it, this page shows
   everyone and says so, with one button back. The saved choice is kept.
   The Wheel's generation depth ("how far back?") is a different question and stays its own control.

   Load in <head>, without defer, after branch-share.js and family-lines-data.js (and people-data.js):
     <script src="proto/nav-shell/people-data.js"></script><script src="proto/nav-shell/explore.js"></script>
   The shell (nav-shell.js) shows it with FFExplore.control(where) and FFExplore.open().
*/
(function () {
  'use strict';
  var D = window.FF_LINES_DATA || { branches: [] };
  var BR = {}, ALL = [], LINE = {};
  D.branches.forEach(function (b) { if (b && b.key) { BR[b.key] = b; ALL.push(b.key); } });
  // the archive's own order (branch-share.js has it: "Georgeson, Rosenow, Hiam, Berg"), not the data file's
  if (window.FFShare && FFShare.known && FFShare.known.length) { var ORD = FFShare.known; ALL.sort(function (a, b) { var x = ORD.indexOf(a), y = ORD.indexOf(b); return (x < 0 ? 99 : x) - (y < 0 ? 99 : y); }); }
  ALL.forEach(function (k) { (BR[k].lines || []).forEach(function (x) { LINE[k + '|' + x.key] = x; }); });
  // people a visitor can pick: only those the Wheel names, only in branches this visit may see
  var PEOPLE = (window.FF_PEOPLE || []).filter(function (p) { return p && p.id && p.n && (!p.b || BR[p.b]) && (!window.FFShare || !FFShare.on || (p.b && FFShare.has(p.b))); });
  var PBY = {}, PBA = {};
  PEOPLE.forEach(function (p) { PBY[p.id] = p; if (p.a) PBA[p.a] = p; });

  var path = location.pathname, base = path.slice(0, path.lastIndexOf('/') + 1);
  var page = path.slice(base.length) || 'index.html';
  var KEY = 'ff-explore:' + base;
  var LEGACY = 'ff-family-lines';   // the StoryMap's own row reads this shared key when it starts

  /* ------------------------------------------------------------------ state ------------------------------------------------------------------ */
  // { b: family, l: line "b|L", p: person id, sc: 'up' | 'both', cmp: [families or lines] or null, all: only where they connect }
  function blank() { return { b: '', l: '', p: '', sc: 'up', cmp: null, all: false }; }
  function clean(s) {
    var o = blank(); if (!s || typeof s !== 'object') return o;
    if (Array.isArray(s.cmp)) {
      var c = []; s.cmp.forEach(function (k) { if ((BR[k] || LINE[k]) && c.indexOf(k) < 0) c.push(k); });
      if (c.length) { o.cmp = c; o.all = !!s.all; return o; }
    }
    if (s.p && PBY[s.p]) { o.p = s.p; o.sc = s.sc === 'both' ? 'both' : 'up'; return o; }
    if (BR[s.b]) { o.b = s.b; if (LINE[s.l] && s.l.split('|')[0] === s.b) o.l = s.l; }
    return o;
  }
  function read() { try { return clean(JSON.parse(localStorage.getItem(KEY) || 'null')); } catch (e) { return blank(); } }
  var S = read();
  function persist() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} legacy(); }
  function legacy() { try { localStorage.setItem(LEGACY, JSON.stringify({ branches: branches().length ? branches() : ALL.slice(), lines: lineKeys() })); } catch (e) {} }

  /* ------------------------------------------------------------ what it means ------------------------------------------------------------ */
  function bOf(k) { return String(k).split('|')[0]; }
  function inOrder(list) { return ALL.filter(function (k) { return list.indexOf(k) >= 0; }); }
  function branches() {
    if (S.p) return PBY[S.p].b ? [PBY[S.p].b] : [];
    if (S.cmp) { var b = []; S.cmp.forEach(function (k) { if (b.indexOf(bOf(k)) < 0) b.push(bOf(k)); }); b = inOrder(b); return b.length >= ALL.length && !S.cmp.some(function (k) { return LINE[k]; }) ? [] : b; }
    return S.b ? [S.b] : [];
  }
  function lineKeys() {
    if (!S.cmp) return S.l ? [S.l] : [];
    if (!S.cmp.some(function (k) { return LINE[k]; })) return [];
    var out = []; S.cmp.forEach(function (k) { if (LINE[k]) out.push(k); else (BR[k].lines || []).forEach(function (x) { out.push(k + '|' + x.key); }); });
    return out;
  }
  var cache = {};
  function pidsOf(k) {
    if (cache[k]) return cache[k];
    var s = new Set();
    if (LINE[k]) (LINE[k].pids || []).forEach(function (p) { s.add(p); });
    else if (BR[k]) (BR[k].lines || []).forEach(function (x) { (x.pids || []).forEach(function (p) { s.add(p); }); });
    return (cache[k] = s);
  }
  // a person's scope, from the Wheel's numbering: "up" = them, their parents, grandparents and further back;
  // "both" = that, plus the line down from them to the centre of the archive (their child, grandchild ... on the Wheel)
  function personSet(id, sc) {
    var k = 'P:' + id + ':' + sc; if (cache[k]) return cache[k];
    var me = PBY[id], s = new Set(); if (!me) return s;
    var n = me.a;
    Object.keys(PBA).forEach(function (a) { var m = +a; while (m > n) m = Math.floor(m / 2); if (m === n) s.add(PBA[a].id); });
    if (sc === 'both') { var d = Math.floor(n / 2); while (d >= 1) { if (PBA[d]) s.add(PBA[d].id); s.add('@' + d); d = Math.floor(d / 2); } }
    return (cache[k] = s);
  }
  function pids() {
    if (S.p) return new Set([].slice.call(personSet(S.p, S.sc)).filter(function (x) { return x[0] !== '@'; }));
    var s = new Set(); lineKeys().forEach(function (k) { pidsOf(k).forEach(function (p) { s.add(p); }); }); return s;
  }
  var perPerson = /^(wheel|storymap)/.test(page);   // pages that ask about one person at a time
  function meetMode() { return !!(S.cmp && S.all && S.cmp.length > 1 && !perPerson); }
  // should a record about these people (in branch b) show now?
  function keep(pidList, b) {
    var list = (pidList || []).filter(Boolean);
    if (S.p) { var ps = personSet(S.p, S.sc); return list.some(function (p) { return ps.has(p); }); }
    if (S.cmp) {
      var hit = function (k) { return list.length ? list.some(function (p) { return pidsOf(k).has(p); }) : (!LINE[k] && b === k); };
      return meetMode() ? S.cmp.every(hit) : S.cmp.some(hit);
    }
    if (S.l) { if (b && BR[b] && b !== bOf(S.l)) return false; return list.some(function (p) { return pidsOf(S.l).has(p); }); }
    if (S.b && b && BR[b]) return b === S.b;
    return true;
  }
  function personBranch(id) { if (PBY[id] && PBY[id].b) return PBY[id].b; for (var i = 0; i < ALL.length; i++) if (pidsOf(ALL[i]).has(id)) return ALL[i]; return ''; }

  /* ------------------------------------------------------------- words ------------------------------------------------------------- */
  function esc(t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
  function fam(k) { return BR[k] ? BR[k].name + ' family' : ''; }
  function itemName(k) { return LINE[k] ? LINE[k].label + ' line' : fam(k); }
  function and(n) { return n.length < 2 ? (n[0] || '') : n.slice(0, -1).join(', ') + ' and ' + n[n.length - 1]; }
  var SCOPE = { up: 'their parents, grandparents and further back', both: 'their parents and grandparents, and their children and grandchildren on the Wheel' };
  function label() {
    if (S.p) return PBY[S.p].n + "'s family";
    if (S.cmp) {
      if (S.cmp.length === 1) return itemName(S.cmp[0]);
      var ln = S.cmp.every(function (k) { return LINE[k]; }), fm = S.cmp.every(function (k) { return BR[k]; });
      return ln || fm ? and(S.cmp.map(function (k) { return LINE[k] ? LINE[k].label : BR[k].name; })) + (ln ? ' lines' : ' families') : and(S.cmp.map(itemName));
    }
    if (S.l) return LINE[S.l].label + ' line, ' + fam(bOf(S.l));
    if (S.b) return fam(S.b);
    return window.FFShare && FFShare.on ? 'Everyone shared with you' : 'Everyone in the family';
  }
  function sentence() {
    if (S.p) return 'Showing ' + PBY[S.p].n + ' and ' + SCOPE[S.sc] + '.';
    if (S.cmp) return S.cmp.length === 1 ? 'Showing the ' + itemName(S.cmp[0]) + '.' : (meetMode() ? 'Showing only where the ' + and(S.cmp.map(itemName)) + ' connect.' : 'Showing anyone in the ' + and(S.cmp.map(itemName)) + '.');
    if (S.l) return 'Showing the ' + LINE[S.l].label + ' line of the ' + fam(bOf(S.l)) + '.';
    if (S.b) return 'Showing the ' + fam(S.b) + '.';
    return 'Showing ' + label().toLowerCase() + '.';
  }
  function colourOf(k) { return LINE[k] ? LINE[k].color : BR[k] ? BR[k].color : '#2a1a2c'; }
  function items() { return S.p ? (PBY[S.p].b ? [PBY[S.p].b] : []) : S.cmp ? S.cmp : S.l ? [S.l] : S.b ? [S.b] : []; }

  /* ------------------------------------------------------- the page's own controls ------------------------------------------------------- */
  var NATIVE = '#pills, #branch-pills, header [aria-label="Grandparent Branches"], .sitebar > .fam';
  function nativeBox() { return document.querySelector(NATIVE); }
  function btnKey(el) {
    var k = el.getAttribute('data-b'); if (k == null) k = el.getAttribute('data-branch');
    if (k != null) { k = String(k).toLowerCase(); return k === 'all' ? '' : k; }
    if (el.id === 'all-branches-tab') return '';
    var t = (el.textContent || '').replace(/\s+/g, ' ').trim().toLowerCase();
    if (/^all\b/.test(t)) return '';
    for (var i = 0; i < ALL.length; i++) if (t.indexOf(BR[ALL[i]].name.toLowerCase()) === 0) return ALL[i];
    return null;
  }
  function nativeBtns() { var box = nativeBox(); if (!box) return []; return [].slice.call(box.querySelectorAll('button, [role="tab"]')).filter(function (el) { return btnKey(el) !== null; }); }
  function isOn(el) {
    var a = el.getAttribute('aria-pressed') || el.getAttribute('aria-selected');
    if (a === 'true') return true; if (a === 'false') return false;
    return el.classList.contains('on') || el.classList.contains('active') || el.classList.contains('is-active');
  }
  function nativeState() {
    var b = nativeBtns(); if (!b.length) return null;
    var on = []; b.forEach(function (el) { var k = btnKey(el); if (k && isOn(el) && on.indexOf(k) < 0) on.push(k); });
    on = inOrder(on); return on.length >= ALL.length ? [] : on;
  }
  function same(a, b) { return a.length === b.length && a.every(function (x) { return b.indexOf(x) >= 0; }); }
  function press(k) { var el = nativeBtns().filter(function (x) { return btnKey(x) === k; })[0]; if (el) el.click(); return !!el; }
  var busy = 0;
  // Add what is missing, wait for the page to redraw, then take off what is extra. Some pages redraw their buttons a
  // moment later (the StoryMap), so the buttons are read again only after a pause, never straight after a press.
  // Only if the page still disagrees does it go through "All" first.
  var driving = 0;
  function driveBranches(want, done) {
    var now = nativeState(); if (now === null || same(now, want)) { if (done) done(); return; }
    busy++; driving++;
    var step = 0, finish = function () { setTimeout(function () { busy--; driving--; if (done) done(); }, 60); };
    function next() {
      var n = nativeState() || [];
      if (same(n, want) || step > 3) return finish();
      step++;
      if (!want.length) press('');
      else if (step === 1) { var add = want.filter(function (k) { return n.indexOf(k) < 0; }); add.length ? press(add[0]) : press(n.filter(function (k) { return want.indexOf(k) < 0; })[0]); }
      else if (step === 2) { var extra = n.filter(function (k) { return want.indexOf(k) < 0; }), miss = want.filter(function (k) { return n.indexOf(k) < 0; }); if (miss.length) press(miss[0]); else if (extra.length) press(extra[0]); }
      else { press(''); }
      setTimeout(next, 220);
    }
    next();
  }
  function driveStoryLines() {
    var row = document.getElementById('ff-lines'); if (!row || !document.getElementById('famlines-js')) return;
    var chips = [].slice.call(row.querySelectorAll('.fl-chip[data-k]')).filter(function (c) { return c.getAttribute('data-k'); });
    if (!chips.length) return;
    var avail = chips.map(function (c) { return c.getAttribute('data-k'); });
    var on = chips.filter(function (c) { return c.getAttribute('aria-pressed') === 'true'; }).map(function (c) { return c.getAttribute('data-k'); });
    var want = lineKeys().filter(function (k) { return avail.indexOf(k) >= 0; });
    if (same(on, want)) return;
    busy++;
    try {
      var clr = row.querySelector('.fl-clear'); if (clr && on.length) clr.click();
      want.forEach(function (k) { var c = [].slice.call(document.querySelectorAll('#ff-lines .fl-chip')).filter(function (x) { return x.getAttribute('data-k') === k; })[0]; if (c && c.getAttribute('aria-pressed') !== 'true') c.click(); });
    } finally { busy--; }
  }
  var cfg = null;
  var seq = 0;
  function applyToPage() {
    if (temp) return;
    var my = ++seq;
    driveBranches(branches(), function () {
      if (my !== seq) return;   // a newer choice is on its way
      driveStoryLines();
      if (cfg && typeof cfg.onChange === 'function') { busy++; try { cfg.onChange(); } catch (e) {} finally { busy--; } }
      try { document.dispatchEvent(new CustomEvent('ff-family-change', { detail: { branches: branches(), lines: lineKeys(), person: S.p, meet: meetMode() } })); } catch (e) {}
    });
  }
  // The page's branch changed. If the visitor just did it (a Wheel wedge, a map branch card, a link), it becomes the
  // choice. If the page did it by itself (starting up with its own default), the page is put back in line.
  var lastUser = 0;
  ['click', 'keydown'].forEach(function (t) { document.addEventListener(t, function (ev) { if (ev.isTrusted && !(host && host.contains(ev.target))) lastUser = Date.now(); }, true); });
  function adopt() {
    if (busy || driving || !ready || temp) return;
    var n = nativeState(); if (n === null || same(n, branches())) return;
    if (Date.now() - lastUser > 1500) { applyToPage(); return; }
    if (!n.length) S = blank();
    else if (n.length === 1) { var l = S.l && bOf(S.l) === n[0] ? S.l : ''; S = blank(); S.b = n[0]; S.l = l; }
    else { S = blank(); S.cmp = n.slice(); }
    persist(); paint(); say(sentence());
  }

  /* ------------------------------------------------------------- the chooser ------------------------------------------------------------- */
  var CSS = ''
    + '[data-ffx-native]{display:none!important}#ff-lines{display:none!important}'
    + '.ffx{position:relative;display:flex;align-items:center;flex-wrap:wrap;gap:4px 10px;min-width:0;font:400 15px/1.35 Inter,system-ui,sans-serif;color:#2a1a2c}'
    + '.ffx-eyebrow{font:700 12px/1 Inter,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#5c5262}'
    + '.ffx-now{display:inline-flex;align-items:center;gap:8px;font-weight:700;min-width:0}.ffx-now .t{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
    + '.ffx-dots{display:inline-flex;gap:3px;flex:none}.ffx-dot{width:10px;height:10px;border-radius:50%;display:inline-block;flex:none;box-shadow:0 0 0 1px rgba(42,26,44,.25)}'
    + '.ffx-chg,.ffx-back{display:inline-flex;align-items:center;min-height:44px;min-width:44px;padding:0 6px;border:0;background:none;color:#2a1a2c;font:600 15px Inter,system-ui,sans-serif;text-decoration:underline;text-underline-offset:.25em;cursor:pointer}'
    + '.ffx-tmp{font-size:14px;color:#4a4250}'
    + '.ffx-pan{position:absolute;z-index:1300;top:calc(100% + 4px);left:0;width:min(420px,calc(100vw - 16px));max-height:min(76vh,680px);overflow:auto;background:#fff;border:1px solid #d8cfc0;border-radius:14px;box-shadow:0 12px 32px rgba(42,26,44,.2);padding:16px;text-align:left;font-size:15px}'
    + '.ffx-pan[hidden]{display:none}'
    + '.ffx-pan h2{margin:0 0 10px;font:700 18px/1.3 Inter,system-ui,sans-serif;color:#2a1a2c;letter-spacing:0;text-transform:none}'
    + '.ffx-pan h3{margin:12px 0 6px;font:700 15px/1.3 Inter,system-ui,sans-serif;color:#2a1a2c;letter-spacing:0;text-transform:none}'
    + '.ffx-pan p{margin:0 0 8px;color:#4a4250}'
    + '.ffx-opts{display:flex;flex-direction:column;gap:2px;margin:0 0 8px}'
    + '.ffx-opt{display:flex;align-items:center;gap:10px;min-height:44px;padding:0 10px;border-radius:10px;cursor:pointer;font-weight:500}'
    + '.ffx-opt:hover{background:#f6f1e8}.ffx-opt input{width:20px;height:20px;margin:0;flex:none;accent-color:#2a1a2c}.ffx-opt.on{background:#f3ede3;font-weight:600}'
    + '.ffx-opt .sub{display:block;font-weight:400;font-size:14px;color:#5c5262}'
    + '.ffx-ind{margin-left:30px}'
    + '.ffx-find{width:100%;box-sizing:border-box;min-height:44px;padding:0 12px;border:1px solid #bfb4a3;border-radius:10px;font:inherit;color:inherit;background:#fbf8f2}'
    + '.ffx-res{list-style:none;margin:6px 0 8px;padding:0}.ffx-res button{display:flex;width:100%;justify-content:space-between;gap:10px;align-items:center;min-height:44px;padding:0 10px;border:0;border-radius:10px;background:none;font:500 15px Inter,system-ui,sans-serif;color:#2a1a2c;text-align:left;cursor:pointer}'
    + '.ffx-res button:hover{background:#f6f1e8}.ffx-res .y{color:#5c5262;font-size:14px;white-space:nowrap}'
    + '.ffx-link{display:inline-flex;align-items:center;min-height:44px;padding:0 4px;border:0;background:none;color:#2a1a2c;font:600 15px Inter,system-ui,sans-serif;cursor:pointer;text-decoration:underline;text-underline-offset:.25em}'
    + '.ffx-foot{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;border-top:1px solid #ece5d9;margin-top:6px;padding-top:8px}'
    + '.ffx-done{min-height:44px;padding:0 20px;border-radius:999px;border:1px solid #2a1a2c;background:#2a1a2c;color:#fff;font:600 15px Inter,system-ui,sans-serif;cursor:pointer}'
    + '.ffx-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px;padding:0;list-style:none}'
    + '.ffx-chip{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 6px 0 12px;border:1px solid #d8cfc0;border-radius:999px;background:#fff;font:600 14px Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer}'
    + '.ffx-chip .x{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;background:#f3ede3;font-size:17px}'
    + '.ffx-note{background:#f8f5ee;border-radius:10px;padding:8px 10px;font-size:14px}'
    + '.ffx-sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}'
    + '.ffx :focus-visible{outline:3px solid #2a1a2c;outline-offset:2px}'
    + '@media (max-width:700px){.ffx-pan{position:fixed;left:8px;right:8px;top:auto;bottom:calc(8px + var(--ffx-bottom,0px));width:auto;max-height:80vh}}';

  var host = null, pan = null, live = null, view = 'main', moreOpen = false, temp = false, tempWhat = '', ready = false, savedLabel = '';
  function dots(list) { return list.length ? '<span class="ffx-dots" aria-hidden="true">' + list.slice(0, 4).map(function (k) { return '<i class="ffx-dot" style="background:' + colourOf(k) + '"></i>'; }).join('') + '</span>' : ''; }
  function say(t) { if (live) { live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30); } }
  function paint() {
    if (!host) return;
    var h = '<span class="ffx-eyebrow" id="ffx-ey">You’re exploring</span>'
      + '<span class="ffx-now">' + dots(items()) + '<span class="t">' + esc(temp ? 'Everyone' : label()) + '</span></span>';
    if (temp) h += '<span class="ffx-tmp">so the ' + esc(tempWhat) + ' you opened is in view.</span><button type="button" class="ffx-back">Back to ' + esc(savedLabel) + '</button>';
    else h += '<button type="button" class="ffx-chg" aria-haspopup="true" aria-expanded="' + (pan && !pan.hidden) + '" aria-controls="ffx-pan" aria-label="Change who you’re exploring. Now: ' + esc(label()) + '">Change</button>';
    var bar = host.querySelector('.ffx-bar'); bar.innerHTML = h;
    if (pan && !pan.hidden) panel();
  }
  function opt(type, name, value, checked, text, colour, sub, cls) {
    return '<label class="ffx-opt' + (checked ? ' on' : '') + (cls ? ' ' + cls : '') + '"><input type="' + type + '" name="' + name + '" value="' + esc(value) + '"' + (checked ? ' checked' : '') + '>'
      + (colour ? '<i class="ffx-dot" style="background:' + colour + '" aria-hidden="true"></i>' : '') + '<span>' + esc(text) + (sub ? '<span class="sub">' + esc(sub) + '</span>' : '') + '</span></label>';
  }
  var way = '';   // which of the three ways is open in the panel: '', 'family', 'person'
  var findText = '';
  function panel() {
    var h = '';
    if (view === 'main') {
      var w = way || (S.p ? 'person' : (S.b || S.l) ? 'family' : S.cmp ? 'more' : 'everyone');
      h += '<h2 id="ffx-h">Who would you like to explore?</h2><div class="ffx-opts" role="radiogroup" aria-labelledby="ffx-h">'
        + opt('radio', 'ffx-way', 'everyone', w === 'everyone', window.FFShare && FFShare.on ? 'Everyone shared with you' : 'Everyone', '', 'The whole family')
        + (ALL.length > 1 ? opt('radio', 'ffx-way', 'family', w === 'family', 'A family', '', and(ALL.map(function (k) { return BR[k].name; }))) : '')
        + (PEOPLE.length ? opt('radio', 'ffx-way', 'person', w === 'person', 'A person', '', 'Someone and their relatives') : '') + '</div>';
      if (w === 'family' && ALL.length > 1) {
        h += '<h3 id="ffx-fh">Which family?</h3><div class="ffx-opts" role="radiogroup" aria-labelledby="ffx-fh">';
        ALL.forEach(function (k) { h += opt('radio', 'ffx-fam', k, (S.b === k) && !S.cmp && !S.p, fam(k), BR[k].color, (BR[k].lines || []).length > 1 ? 'With the ' + and(BR[k].lines.slice(0, 4).map(function (x) { return x.label; })) + ' lines' : ''); });
        h += '</div>';
      }
      if (w === 'person') {
        var me = S.p && PBY[S.p];
        h += '<h3 id="ffx-ph">Which person?</h3>';
        if (me) h += '<p><strong>' + esc(me.n) + '</strong>' + (me.y ? ' (' + esc(me.y) + ')' : '') + ' <button type="button" class="ffx-link" data-act="other">Choose someone else</button></p>';
        else {
          h += '<label class="ffx-sr" for="ffx-find">Find a person by name</label><input id="ffx-find" class="ffx-find" type="search" autocomplete="off" placeholder="Type a name" value="' + esc(findText) + '">';
          var q = findText.trim().toLowerCase(), list = q ? PEOPLE.filter(function (p) { return p.n.toLowerCase().indexOf(q) >= 0; }).slice(0, 8) : [];
          h += '<ul class="ffx-res" aria-label="People found">' + list.map(function (p) { return '<li><button type="button" data-pid="' + esc(p.id) + '"><span>' + esc(p.n) + '</span><span class="y">' + esc(p.y || '') + '</span></button></li>'; }).join('') + '</ul>';
          if (q && !list.length) h += '<p role="status">No one by that name is in this archive yet.</p>';
        }
        h += '<h3 id="ffx-sh">Show which relatives?</h3><div class="ffx-opts" role="radiogroup" aria-labelledby="ffx-sh">'
          + opt('radio', 'ffx-sc', 'up', S.sc !== 'both', 'Them and the people before them', '', 'Parents, grandparents and further back')
          + opt('radio', 'ffx-sc', 'both', S.sc === 'both', 'Before them and after them', '', 'Also their children and grandchildren on the Wheel') + '</div>'
          + '<p class="ffx-note">Brothers, sisters and cousins are not included yet.</p>';
      }
      var lines = S.b && !S.cmp && (BR[S.b].lines || []).length > 1;
      h += '<div class="ffx-foot"><button type="button" class="ffx-link" data-act="more" aria-expanded="' + (moreOpen || !!S.l) + '">More ways to choose</button><button type="button" class="ffx-done" data-act="done">Done</button></div>';
      if (moreOpen || S.l) {
        h += '<div>';
        if (lines) {
          h += '<h3 id="ffx-lh">Part of the ' + esc(fam(S.b)) + '</h3><div class="ffx-opts" role="radiogroup" aria-labelledby="ffx-lh">' + opt('radio', 'ffx-line', '', !S.l, 'All of the ' + fam(S.b), BR[S.b].color);
          BR[S.b].lines.forEach(function (x) { var k = S.b + '|' + x.key; h += opt('radio', 'ffx-line', k, S.l === k, x.label + ' line', x.color); });
          h += '</div>';
        } else h += '<p>To see one part of a family, choose a family first.</p>';
        h += '<button type="button" class="ffx-link" data-act="cmp">Compare family lines</button></div>';
      }
    } else {
      var c = S.cmp || [];
      h += '<h2 id="ffx-ch" tabindex="-1">Compare family lines</h2><p>Tick two or more families or lines.</p>';
      if (c.length) h += '<ul class="ffx-chips" aria-label="Being compared">' + c.map(function (k) { return '<li><button type="button" class="ffx-chip" data-rm="' + esc(k) + '" aria-label="Remove the ' + esc(itemName(k)) + '"><i class="ffx-dot" style="background:' + colourOf(k) + '" aria-hidden="true"></i>' + esc(LINE[k] ? LINE[k].label : fam(k)) + '<span class="x" aria-hidden="true">&times;</span></button></li>'; }).join('') + '</ul>';
      if (c.length > 1) {
        h += '<div class="ffx-opts" role="radiogroup" aria-label="Which results">' + opt('radio', 'ffx-mode', 'any', !S.all, 'Anyone in any of these', '') + opt('radio', 'ffx-mode', 'all', !!S.all, 'Only where these lines connect', '', 'For example a marriage between them') + '</div>';
        if (S.all && perPerson) h += '<p class="ffx-note">This page shows one person at a time, so here it shows anyone in these lines.</p>';
      }
      ALL.forEach(function (k) {
        h += '<div role="group" aria-label="' + esc(fam(k)) + '">' + opt('checkbox', 'ffx-c', k, c.indexOf(k) >= 0, 'All of the ' + fam(k), BR[k].color);
        if ((BR[k].lines || []).length > 1 && c.indexOf(k) < 0) BR[k].lines.forEach(function (x) { var lk = k + '|' + x.key; h += opt('checkbox', 'ffx-c', lk, c.indexOf(lk) >= 0, x.label + ' line', x.color, '', 'ffx-ind'); });
        h += '</div>';
      });
      h += '<div class="ffx-foot"><button type="button" class="ffx-link" data-act="leave">Stop comparing</button><button type="button" class="ffx-done" data-act="done">Done</button></div>';
    }
    var a = document.activeElement, fk = a && pan.contains(a) ? keyOf(a) : null;
    pan.innerHTML = h;
    if (fk) { var el = pan.querySelector(fk); if (el) { el.focus({ preventScroll: true }); if (el.id === 'ffx-find') { try { el.setSelectionRange(el.value.length, el.value.length); } catch (e) {} } } }
  }
  function keyOf(el) {
    if (el.id === 'ffx-find') return '#ffx-find';
    if (el.matches('input')) return 'input[name="' + el.name + '"][value="' + String(el.value).replace(/"/g, '') + '"]';
    if (el.dataset && el.dataset.act) return '[data-act="' + el.dataset.act + '"]';
    return null;
  }
  function change(n, msg) { temp = false; S = clean(n); persist(); paint(); applyToPage(); say(msg || sentence()); }
  function open() {
    if (!pan) return;
    view = S.cmp ? 'cmp' : 'main'; way = ''; moreOpen = !!S.l; findText = '';
    pan.hidden = false; var c = host.querySelector('.ffx-chg'); if (c) c.setAttribute('aria-expanded', 'true');
    panel(); var f = pan.querySelector('input:checked') || pan.querySelector('input,button'); if (f) f.focus();
  }
  function close(back) {
    if (!pan || pan.hidden) return; pan.hidden = true;
    var c = host.querySelector('.ffx-chg'); if (c) { c.setAttribute('aria-expanded', 'false'); if (back) c.focus(); }
  }
  function onPanel(ev) {
    var t = ev.target, n;
    if (ev.type === 'input' && t.id === 'ffx-find') { findText = t.value; panel(); return; }
    if (ev.type === 'change' && t.name === 'ffx-way') {
      way = t.value;
      if (way === 'everyone') { change(blank()); way = ''; }
      else panel();
      return;
    }
    if (ev.type === 'change' && t.name === 'ffx-fam') { n = blank(); n.b = t.value; way = 'family'; change(n); return; }
    if (ev.type === 'change' && t.name === 'ffx-line') { n = blank(); n.b = S.b; n.l = t.value; change(n); return; }
    if (ev.type === 'change' && t.name === 'ffx-sc') { if (S.p) { n = clean(S); n.sc = t.value; way = 'person'; change(n); } else { S.sc = t.value; } return; }
    if (ev.type === 'change' && t.name === 'ffx-mode') { n = clean(S); n.all = t.value === 'all'; change(n); return; }
    if (ev.type === 'change' && t.name === 'ffx-c') {
      var c = (S.cmp || []).slice(), k = t.value;
      if (t.checked) { if (BR[k]) c = c.filter(function (x) { return bOf(x) !== k; }); c.push(k); } else c = c.filter(function (x) { return x !== k; });
      n = blank(); n.cmp = c.length ? c : null; n.all = S.all; change(n); view = 'cmp'; panel(); return;
    }
    if (ev.type !== 'click') return;
    var p = t.closest('[data-pid]'); if (p) { n = blank(); n.p = p.dataset.pid; n.sc = S.sc || 'up'; way = 'person'; findText = ''; change(n); var sc = pan.querySelector('input[name="ffx-sc"]:checked'); if (sc) sc.focus(); return; }
    var a = t.closest('[data-act],[data-rm]'); if (!a) return;
    if (a.dataset.rm) { var r = (S.cmp || []).filter(function (x) { return x !== a.dataset.rm; }); n = blank(); n.cmp = r.length ? r : null; n.all = S.all; change(n, 'Removed the ' + itemName(a.dataset.rm) + '. ' + (r.length ? sentence() : '')); view = 'cmp'; panel(); var nx = pan.querySelector('.ffx-chip') || pan.querySelector('input'); if (nx) nx.focus(); return; }
    var act = a.dataset.act;
    if (act === 'more') { moreOpen = !moreOpen; panel(); }
    else if (act === 'other') { n = clean(S); n.p = ''; S = n; way = 'person'; panel(); var f = pan.querySelector('#ffx-find'); if (f) f.focus(); }
    else if (act === 'cmp') { var st = S.p ? [] : items(); n = blank(); n.cmp = st.length ? st : null; view = 'cmp'; change(n, 'Compare family lines. Tick two or more.'); panel(); var g = pan.querySelector('#ffx-ch'); if (g) g.focus(); }
    else if (act === 'leave') { var one = S.cmp && S.cmp.length === 1 ? S.cmp[0] : ''; n = blank(); if (one) { n.b = bOf(one); if (LINE[one]) n.l = one; } view = 'main'; change(n); panel(); var d = pan.querySelector('input:checked'); if (d) d.focus(); }
    else if (act === 'done') close(true);
  }
  // FFExplore.control(where): draw "You're exploring: ... Change" inside where (the shell decides where)
  function control(where) {
    if (!where || host || !ALL.length) return null;
    if (!document.getElementById('ffx-css')) { var st = document.createElement('style'); st.id = 'ffx-css'; st.textContent = CSS; document.head.appendChild(st); }
    host = document.createElement('div'); host.className = 'ffx'; host.id = 'ffx';
    host.innerHTML = '<div class="ffx-bar" role="group" aria-labelledby="ffx-ey" style="display:contents"></div><div class="ffx-pan" id="ffx-pan" role="group" aria-label="Who you’re exploring" hidden></div><span class="ffx-sr" role="status" aria-live="polite"></span>';
    pan = host.querySelector('.ffx-pan'); live = host.querySelector('[role="status"]');
    where.appendChild(host);
    host.addEventListener('click', function (ev) {
      if (ev.target.closest('.ffx-chg')) { if (pan.hidden) open(); else close(true); return; }
      if (ev.target.closest('.ffx-back')) { temp = false; S = read(); paint(); applyToPage(); say(sentence()); var c = host.querySelector('.ffx-chg'); if (c) c.focus(); }
    });
    pan.addEventListener('change', onPanel); pan.addEventListener('click', onPanel); pan.addEventListener('input', onPanel);
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && pan && !pan.hidden) { ev.preventDefault(); close(true); } });
    document.addEventListener('pointerdown', function (ev) { if (pan && !pan.hidden && !host.contains(ev.target)) close(false); }, true);
    paint();
    return host;
  }

  /* ------------------------------------------------------------- start ------------------------------------------------------------- */
  // a direct link opens what it names; if the saved choice would hide it, this page shows everyone and says so
  var Q = new URLSearchParams(location.search);
  var linkBranch = Q.get('branch') || Q.get('branches');
  var linkPerson = Q.get('person') || Q.get('p') || '';
  var linkItem = Q.get('photo') || Q.get('img') || Q.get('book') || Q.get('story') || Q.get('id') || (page.indexOf('mysteries') === 0 && location.hash.length > 1 ? location.hash : '');
  var narrowed = !!(S.b || S.cmp || S.p);
  if (narrowed && linkPerson) {
    var pb = personBranch(linkPerson);
    if (!keep([linkPerson], pb)) { savedLabel = label(); temp = true; tempWhat = 'person'; }
  } else if (narrowed && linkItem) {
    savedLabel = label(); temp = true; tempWhat = page.indexOf('mysteries') === 0 ? 'mystery' : Q.get('photo') || Q.get('img') ? 'photo' : 'item';
  }
  var SAVED = S;
  if (temp) S = blank();
  if (!linkBranch) legacy();

  function start() {
    var box = nativeBox();
    if (box) { box.setAttribute('data-ffx-native', ''); box.setAttribute('aria-hidden', 'true'); }
    // a ?branch= link is an explicit choice: read what the page drew from it, once it has drawn it
    function settle() {
      if (linkBranch && !temp && !settled) { var n = nativeState(); if (n !== null) { settled = true; lastUser = Date.now(); ready = true; adopt(); return; } }
      applyToPage();
    }
    var settled = false;
    function late() { setTimeout(function () { ready = true; settle(); paint(); }, /^storymap/.test(page) ? 1800 : 500); }
    if (document.readyState === 'complete') late(); else window.addEventListener('load', late);
    var b2 = box;
    if (b2 && window.MutationObserver) new MutationObserver(function () { if (!busy) setTimeout(adopt, 0); }).observe(b2, { subtree: true, childList: true, attributes: true, attributeFilter: ['aria-pressed', 'aria-selected', 'class'] });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(start, 0); }); else setTimeout(start, 0);
  if (temp) savedLabel = (function () { var k = S; S = SAVED; var l = label(); S = k; return l; })();

  window.FFLines = {
    branches: function () { return branches(); }, lines: function () { return lineKeys(); }, active: function () { return lineKeys(); },
    keep: function (p, b) { return keep(p, b); }, pids: function () { return pids(); },
    mount: function (o) { cfg = o || {}; }, sync: function () { if (!busy) setTimeout(adopt, 0); }, data: D
  };
  window.FFExplore = {
    control: control, order: function () { return ALL.map(function (k) { return BR[k].name; }); }, open: open, close: close, state: function () { return clean(S); }, branches: branches, lines: lineKeys, person: function () { return S.p; },
    keep: keep, label: label, sentence: sentence, set: function (n) { change(n); }, everyone: function () { change(blank()); }, key: KEY, temp: function () { return temp; }
  };
})();
