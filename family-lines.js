/* Family lines: one row, one place, the same on every page (Halley, 12 Dec 2026).
   "this should stay in the same spot on each page in the same fixed spot and should carry over from page to page.
    it should not jump around or behave different from page to page. it should be predictable and reliable and also can be hidden"
   Same file in every archive; each archive's lines come from family-lines-data.js (built from its StoryMap and Wheel).
   The StoryMap has its own copy of the row (famlines-js in storymap.html) that reads and writes the same keys:
   localStorage ff-family-lines = { branches: [...], lines: ["branch|Line", ...] }, ff-lines-hidden = "1" when folded. */
(function () {
  'use strict';
  var KEY = 'ff-family-lines', HKEY = 'ff-lines-hidden';
  var D = window.FF_LINES_DATA || { branches: [] };
  var BR = {}; D.branches.forEach(function (b) { BR[b.key] = b; });
  var ALL = D.branches.map(function (b) { return b.key; });
  function read() { try { return JSON.parse(localStorage.getItem(KEY) || 'null') || {}; } catch (e) { return {}; } }
  function write(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} }
  function hidden() { try { return localStorage.getItem(HKEY) === '1'; } catch (e) { return false; } }
  function lineOf(k) { var p = String(k).split('|'), b = BR[p[0]]; if (!b) return null; for (var i = 0; i < b.lines.length; i++) if (b.lines[i].key === p[1]) return b.lines[i]; return null; }
  function esc(t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
  var cfg = null, box = null, pidCache = { key: '', set: null };

  // branches the visitor last picked anywhere ([] = all of them)
  function branches() { var s = read().branches; if (!Array.isArray(s)) return []; s = s.filter(function (b) { return BR[b]; }); return s.length >= ALL.length ? [] : s; }
  function lines() { var s = read().lines; return Array.isArray(s) ? s.filter(lineOf) : []; }
  function shown() { var s = cfg && cfg.branches ? cfg.branches() : ALL; s = (s && s.length ? s : ALL).filter(function (b) { return BR[b]; }); return ALL.filter(function (b) { return s.indexOf(b) >= 0; }); }
  function active() { var f = shown(); return lines().filter(function (k) { return f.indexOf(k.split('|')[0]) >= 0; }); }
  function save(br, ln) { var o = read(); if (br) o.branches = br.length ? br : ALL.slice(); if (ln) o.lines = ln; write(o); }
  function pids() {
    var a = active(), key = a.join(',');
    if (pidCache.key !== key) { var s = new Set(); a.forEach(function (k) { (lineOf(k).pids || []).forEach(function (p) { s.add(p); }); }); pidCache = { key: key, set: s }; }
    return pidCache.set;
  }
  // should a record about these people (in branch b) show with the lines picked now?
  function keep(pidList, b) {
    var a = active(); if (!a.length) return true;
    if (b && BR[b] && !a.some(function (k) { return k.split('|')[0] === b; })) return false;   // lines picked, none in this branch
    var s = pids(); return (pidList || []).some(function (p) { return p && s.has(p); });
  }
  function summary(p) {
    if (!p.length) return 'All';
    var n = p.map(function (k) { return lineOf(k).label; });
    return n.length > 3 ? n.length + ' picked' : n.join(' + ');
  }
  function render(focus) {
    if (!box) return;
    var f = shown(), p = active(), many = f.length > 1, hide = hidden();
    var chev = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
    var h = '<button type="button" class="fl-toggle" aria-expanded="' + !hide + '" aria-controls="fl-chips" title="' + (hide ? 'Show' : 'Hide') + ' the family lines">' + chev + 'Family lines<span class="fl-sum">· ' + esc(summary(p)) + '</span></button>';
    h += '<div id="fl-chips" role="group" aria-label="Family lines"' + (hide ? ' hidden' : '') + '>';
    f.forEach(function (b) {
      var m = BR[b];
      m.lines.forEach(function (x) {
        var k = b + '|' + x.key, on = p.indexOf(k) >= 0;
        h += '<button type="button" class="fl-chip" data-k="' + esc(k) + '" aria-pressed="' + on + '" style="--fl-c:' + x.color + ';--fl-on:' + x.text + '" aria-label="' + esc(x.label) + ' line, ' + esc(m.name) + ' branch">' + esc(x.label) + '</button>';
      });
    });
    h += '</div>';
    if (p.length) h += '<button type="button" class="fl-chip fl-clear" data-k="" aria-label="Clear the picked lines and show all lines">Clear</button>';
    box.innerHTML = h;
    var ch = box.querySelector('#fl-chips');
    function edges() { ch.classList.toggle('fl-more-l', ch.scrollLeft > 2); ch.classList.toggle('fl-more-r', ch.scrollLeft + ch.clientWidth < ch.scrollWidth - 2); }
    ch.addEventListener('scroll', edges, { passive: true });
    ch.addEventListener('wheel', function (ev) { if (Math.abs(ev.deltaY) > Math.abs(ev.deltaX) && ch.scrollWidth > ch.clientWidth) { ch.scrollLeft += ev.deltaY; ev.preventDefault(); } }, { passive: false });
    requestAnimationFrame(edges);
    if (focus != null) {
      var el = box.querySelector(focus === '\u0000t' ? '.fl-toggle' : focus ? '.fl-chip[data-k="' + focus + '"]' : '#fl-chips .fl-chip');   // after Clear: the first chip (06 F-58a)
      if (!el || el.closest('[hidden]')) el = box.querySelector('.fl-toggle');   // folded: the toggle, never a hidden chip (06 F-55a)
      if (el) { el.focus({ preventScroll: true }); var r = el.getBoundingClientRect(), c = ch.getBoundingClientRect(); if (r.left < c.left || r.right > c.right) ch.scrollLeft += r.left - c.left - (c.width - r.width) / 2; edges(); }
    }
  }
  function click(ev) {
    var t = ev.target.closest('.fl-toggle, .fl-chip'); if (!t) return;
    if (t.classList.contains('fl-toggle')) { try { localStorage.setItem(HKEY, hidden() ? '0' : '1'); } catch (e) {} render('\u0000t'); return; }
    var k = t.dataset.k, p = active(), others = lines().filter(function (x) { return p.indexOf(x) < 0; });
    if (!k) p = []; else if (p.indexOf(k) >= 0) p = p.filter(function (x) { return x !== k; }); else p = p.concat(k);
    var total = shown().reduce(function (n, b) { return n + BR[b].lines.length; }, 0);
    if (p.length >= total) p = [];
    save(null, k ? others.concat(p) : others.filter(function (x) { return shown().indexOf(x.split('|')[0]) < 0; }));
    if (cfg && cfg.onChange) cfg.onChange();
    render(k);
  }
  var CSS = '#ff-lines{display:flex;align-items:center;gap:8px;flex:1 1 0;min-width:0}'
    + '#ff-lines .fl-toggle{flex:0 1 auto;min-width:0;display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 12px;border:1px solid #e4dccf;border-radius:10px;background:#fff;color:#2a1a2c;font:600 14px Inter,system-ui,sans-serif;cursor:pointer;white-space:nowrap}'
    + '#ff-lines .fl-toggle .fl-sum{display:inline-block;min-width:0;flex:0 1 auto;font-weight:500;color:#4a4250;max-width:220px;overflow:hidden;text-overflow:ellipsis}'
    + '#ff-lines .fl-toggle[aria-expanded="true"] .fl-sum{display:none}'
    + '#ff-lines .fl-toggle[aria-expanded="true"]{flex:none}'
    + '#ff-lines .fl-toggle svg{width:14px;height:14px;transition:transform .15s}#ff-lines .fl-toggle[aria-expanded="false"] svg{transform:rotate(-90deg)}'
    + '#ff-lines #fl-chips{display:flex;align-items:center;gap:6px;flex:0 1 auto;min-width:0;overflow-x:auto;flex-wrap:nowrap;scrollbar-width:thin;padding:2px 2px 2px 0}'
    + '#ff-lines #fl-chips[hidden]{display:none}#ff-lines #fl-chips>*{flex:none}'
    + '#ff-lines .fl-chip{min-height:44px;padding:0 14px;border-radius:999px;border:1px solid #e4dccf;background:#fff;color:#2a1a2c;font:500 14px Inter,system-ui,sans-serif;cursor:pointer;box-shadow:inset 4px 0 0 var(--fl-c,#2a1a2c);white-space:nowrap}'
    + '#ff-lines .fl-chip.fl-clear{flex:none;padding:0 8px;box-shadow:none;text-decoration:underline;text-underline-offset:.3em;border-color:transparent;background:none}'
    + '#ff-lines .fl-chip[aria-pressed="true"]{background:var(--fl-c,#2a1a2c);border-color:var(--fl-c,#2a1a2c);color:var(--fl-on,#fff);font-weight:600;box-shadow:none}'
    + '#ff-lines .fl-chip:focus-visible,#ff-lines .fl-toggle:focus-visible{outline:3px solid #2a1a2c;outline-offset:2px}'
    + '#ff-lines .fl-fam{display:inline-flex;align-items:center;gap:6px;margin-left:6px;font:600 12px Inter,system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#4a4250}'
    + '#ff-lines .fl-fam i{width:9px;height:9px;border-radius:50%;display:inline-block}'
    + '#ff-lines #fl-chips.fl-more-r{-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 40px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 40px),transparent)}'
    + '#ff-lines #fl-chips.fl-more-l{-webkit-mask-image:linear-gradient(90deg,transparent,#000 40px);mask-image:linear-gradient(90deg,transparent,#000 40px)}'
    + '#ff-lines #fl-chips.fl-more-l.fl-more-r{-webkit-mask-image:linear-gradient(90deg,transparent,#000 40px,#000 calc(100% - 40px),transparent);mask-image:linear-gradient(90deg,transparent,#000 40px,#000 calc(100% - 40px),transparent)}'
    + '.fl-row-host{display:flex;align-items:center;gap:10px;min-width:0}'
    // header pills: "All" is purple only while it is on (brand.css N22 paints every .all pill purple, so it stayed lit beside a picked branch)
    + 'html body #pills .pill.all[aria-pressed="false"]{background:#fff!important;border-color:#E2DDD3!important;color:#1E2421!important}'
    // the Family tree bar is full: there the row takes its own line under the pickers, at every width
    + '#wh-bar .tlb-row{flex-wrap:wrap}#wh-bar .tlb-row>#ff-lines{flex:1 0 100%;order:10}'
    + '#wh-toggle-row{flex-wrap:wrap}#wh-toggle-row>#ff-lines{flex:1 0 100%;padding-bottom:6px}'
    + '@media (max-width:1023px){#ff-lines.fl-wrap{flex:1 0 100%;order:10}}';
  function mount(o) {
    cfg = o || {};
    if (!document.getElementById('ff-lines-css')) { var st = document.createElement('style'); st.id = 'ff-lines-css'; st.textContent = CSS; document.head.appendChild(st); }
    box = document.getElementById('ff-lines') || document.createElement('div'); box.id = 'ff-lines'; box.className = 'fl-wrap';
    box.removeEventListener('click', click); box.addEventListener('click', click);
    if (cfg.after && cfg.after.parentElement) cfg.after.after(box); else if (cfg.into) cfg.into.appendChild(box);
    render();
  }
  // the page's own branch pills changed: remember them, and show their lines
  function sync(br) { if (br) save(br, null); render(); }
  window.FFLines = { branches: branches, lines: lines, active: active, keep: keep, pids: pids, mount: mount, sync: sync, data: D };
})();
