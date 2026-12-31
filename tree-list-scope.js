/* LIST-SCOPE-21DEC (FQC-043/051, G11 20 Dec): "Show as a list" shows the same people the Wheel shows.
   A branch, a pair, a named line or a share link narrows the list as it narrows the drawing; the home generation and
   parents stay as the way in, said once in the line under the heading; "Show everyone" is a deliberate whole-family choice.
   Uses the Wheel's own scope test (outsideWheelScope), so the list and the drawing never disagree. Same file in all three archives. */
(function () {
  'use strict';
  // Halley 31 Dec 2026: the way back from the list is "Show the Wheel" (the engine button says "Show the drawing")
  (function wheelWord() {
    var fix = function () { document.querySelectorAll('.tl-toggle').forEach(function (b) { if (b.textContent === 'Show the drawing') b.textContent = 'Show the Wheel'; }); };
    new MutationObserver(fix).observe(document.documentElement, { subtree: true, childList: true, characterData: true }); fix();
  })();
  if (typeof ANCESTORS === 'undefined' || typeof outsideWheelScope !== 'function') return;
  var sec = null, base = '', last = '';
  function scope() {
    var s = window.FFExplore && FFExplore.state ? FFExplore.state() : null;
    return s && s.cmp && s.cmp.length && s.cmp.every(function (k) { return k.indexOf('|') < 0; }) ? new Set(s.cmp) : null;
  }
  function out(ahn, p, whole) {
    if (typeof getGen === 'function' && getGen(ahn) < 3) return false;
    if (state.colorMode === 'branch' && !whole && state.activeFilter && p.branch !== state.activeFilter) return true;
    return outsideWheelScope(ahn, p.branch, p, whole);
  }
  function refresh(force) {
    sec = sec || document.getElementById('tree-list'); if (!sec) return;
    var sub = sec.querySelector('.tl-sub'); if (!sub) return;
    if (!base) base = sub.textContent;
    if (sec.hidden && !force) return;
    var whole = scope(), key = JSON.stringify([window.FFExplore && FFExplore.state ? FFExplore.state() : null, Array.from(state.multiFilter || []), state.colorMode, state.activeFilter]);
    if (key === last && !force) return; last = key;
    var shown = 0, hid = 0;
    sec.querySelectorAll('li').forEach(function (li) {
      var b = li.querySelector(':scope > .tl-p[data-ahn]'); if (!b) { li.hidden = false; return; }
      var a = +b.getAttribute('data-ahn'), p = ANCESTORS[String(a)], o = !!(p && out(a, p, whole));
      li.hidden = o; if (o) hid++;
    });
    // count people, not places on the Wheel: someone who appears twice is one person (Council fix 05, 30 Dec 2026)
    var seen = {};
    sec.querySelectorAll('li:not([hidden]) > button.tl-p[data-ahn]').forEach(function (b) { if (b.closest('li[hidden]')) return; var q = ANCESTORS[b.getAttribute('data-ahn')], k = q && q.pid ? q.pid : 'a' + b.getAttribute('data-ahn'); if (!seen[k]) { seen[k] = 1; shown++; } });
    if (!hid) { sub.textContent = base.replace(/^\d+ people/, shown + ' people'); return; }
    var label = window.FFExplore && FFExplore.label ? FFExplore.label() : 'the family you chose';
    sub.innerHTML = '';
    sub.appendChild(document.createTextNode(label + ': ' + shown + ' people. The first generations are here too, as the way in. Under each person are their parents. Choose a name to open their page. '));
    if (!(window.FFShare && FFShare.on) && window.FFExplore && FFExplore.everyone) {
      var all = document.createElement('button'); all.type = 'button'; all.className = 'tl-all'; all.textContent = 'Show everyone';
      all.addEventListener('click', function () { FFExplore.everyone(); setTimeout(function () { var h = document.getElementById('tl-h'); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); } }, 0); });   // the button goes away with the narrower list, so focus moves to the heading (06 F-ls-a)
      sub.appendChild(all);
    }
  }
  var st = document.createElement('style');
  st.textContent = '#tree-list .tl-all{display:inline-flex;align-items:center;min-height:44px;padding:0 6px;border:0;background:none;color:#2a1a2c;font:600 15px/1.2 Inter,system-ui,sans-serif;text-decoration:underline;text-underline-offset:.25em;cursor:pointer}#tree-list .tl-all:focus-visible{outline:3px solid #2a1a2c;outline-offset:2px}';
  document.head.appendChild(st);
  var avs = window.applyVisualStates;
  if (typeof avs === 'function') window.applyVisualStates = function () { var r = avs.apply(this, arguments); refresh(false); return r; };
  document.addEventListener('click', function (e) { if (e.target.closest('.tl-toggle, .tl-skip')) setTimeout(function () { refresh(true); }, 0); });
  window.addEventListener('load', function () { setTimeout(function () { refresh(true); }, 0); });
})();
