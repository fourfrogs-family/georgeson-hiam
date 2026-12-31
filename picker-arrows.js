/* Picker arrows (Halley 15 Dec 2026: "navigation arrows ... should be a sitewide default when possible / relevant").
   A picker whose choices run in an order (years, generations, patterns) gets < > on either side, the same look as the
   Wheel's Depth control: < steps back one choice, > steps on one, each fades at its end and nothing wraps.
   The picker keeps its place and size (fixed rule); the arrows sit outside it.
   Which pickers: PICKERS below, by id. Same file in all three archives; tools/picker_arrows_15dec.py loads it. */
(function () {
  'use strict';
  var PICKERS = {
    'rc-dec': ['Earlier years', 'Later years']     // Finds > Records: Years
    // Not here on purpose: the Newspapers Years picker (its paper already has < Page >), Graphs First/Second (a pair,
    // not a sequence), search boxes and on/off switches.
  };
  var css = document.createElement('style');
  css.id = 'picker-arrows-css';
  css.textContent = [
    '.ffpa{display:inline-flex;align-items:stretch;flex:0 1 auto;min-width:0;max-width:100%;vertical-align:middle}',
    '.ffpa>select{margin:0 -1px!important;border-radius:0!important;border-color:#e4dccf!important;min-height:44px;min-width:0;flex:1 1 auto;width:auto;position:relative;z-index:1}',
    '.ffpa>select:hover{border-color:#2a1a2c!important}',
    '.ffpa>.ffpa-arr{flex:none;min-width:44px;min-height:44px;padding:0;border:1px solid #e4dccf;background:#fff;color:#2a1a2c;font:600 18px/1 Inter,system-ui,sans-serif;cursor:pointer;position:relative;z-index:0}',
    // the ring round a chosen box is drawn inside it and on top, so an arrow never covers it (Halley, 31 Dec)
    '.ffpa>select:focus,.ffpa>select:focus-visible{outline:3px solid #351f38!important;outline-offset:-3px!important;box-shadow:none!important;z-index:4}',
    '.ffpa>.ffpa-arr:first-child{border-radius:9px 0 0 9px}',
    '.ffpa>.ffpa-arr:last-child{border-radius:0 9px 9px 0}',
    '.ffpa>.ffpa-arr:hover{border-color:#2a1a2c;z-index:2}',
    '.ffpa>.ffpa-arr:focus-visible{outline:3px solid #351f38;outline-offset:2px;z-index:3}',
    '.ffpa>.ffpa-arr[aria-disabled="true"]{opacity:.35;cursor:default}',
    '.ffpa>.ffpa-arr[aria-disabled="true"]:hover{border-color:#e4dccf}'
  ].join('\n');
  document.head.appendChild(css);

  function wire(sel, names) {
    if (!sel || sel.parentNode.classList.contains('ffpa')) return;
    var wrap = document.createElement('span'); wrap.className = 'ffpa';
    var mk = function (d, label, ch) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'ffpa-arr'; b.innerHTML = ch;
      b.setAttribute('aria-label', label); b.title = label;
      b.addEventListener('click', function () {
        var i = sel.selectedIndex + d;
        if (i < 0 || i >= sel.options.length) return;
        sel.selectedIndex = i;
        sel.dispatchEvent(new Event('change', { bubbles: true }));
        ends();
      });
      return b;
    };
    var prev = mk(-1, names[0], '&lsaquo;'), next = mk(1, names[1], '&rsaquo;');
    function ends() {
      prev.setAttribute('aria-disabled', String(sel.selectedIndex <= 0));
      next.setAttribute('aria-disabled', String(sel.selectedIndex >= sel.options.length - 1));
    }
    sel.parentNode.insertBefore(wrap, sel);
    wrap.append(prev, sel, next);
    sel.addEventListener('change', ends);
    sel.addEventListener('ffpa-sync', ends);
    // the page refills some pickers (a new branch or kind of record changes the years); keep the ends right
    new MutationObserver(ends).observe(sel, { childList: true });
    ends();
  }
  function run() { Object.keys(PICKERS).forEach(function (id) { wire(document.getElementById(id), PICKERS[id]); }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
  // programmatic value changes (back to "Any year" when a filter is cleared) don't fire change: catch them on the next frame
  document.addEventListener('click', function () { requestAnimationFrame(function () {
    Object.keys(PICKERS).forEach(function (id) { var s = document.getElementById(id); if (s && s.parentNode.classList.contains('ffpa')) s.dispatchEvent(new CustomEvent('ffpa-sync')); });
  }); }, true);
})();
