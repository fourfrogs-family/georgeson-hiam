/* calendar-day-first.js: on phones the Calendar opens on the day itself; the month opens over the page from the date.
   Part of the one-decade-at-a-time work (31 Dec 2026). Computers keep the month beside the day. Identical in every
   archive that uses it; installed by tools/calendar_day_first_31dec.py. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); }, date = $('cdf-date'), pop = $('cdf-month');
  function open(on, back) {
    pop.classList.toggle('is-open', on); date.setAttribute('aria-expanded', String(on));
    if (!on && back) date.focus({ preventScroll: true });
  }
  function step(n) {
    var t = new Date(2024, state.m - 1, state.d + n);   // a leap year, so 29 February has its turn
    if (n > 0 && t.getMonth() === 0 && state.m === 12) state.y++;
    if (n < 0 && t.getMonth() === 11 && state.m === 1) state.y--;
    state.m = t.getMonth() + 1; state.d = t.getDate(); rememberDay(); render();
  }
  function paint() {
    var name = function (n) { var t = new Date(2024, state.m - 1, state.d + n); return t.getDate() + ' ' + MN[t.getMonth()]; };
    $('cdf-day').textContent = name(0); date.setAttribute('aria-label', name(0) + '. Choose another day');
    $('cdf-prev').setAttribute('aria-label', 'Previous day, ' + name(-1)); $('cdf-next').setAttribute('aria-label', 'Next day, ' + name(1));
  }
  var was = render;
  render = function () { was.apply(this, arguments); paint(); };
  $('cdf-prev').addEventListener('click', function () { open(false); step(-1); });
  $('cdf-next').addEventListener('click', function () { open(false); step(1); });
  $('cdf-today').addEventListener('click', function () { open(false); $('today').click(); });
  date.addEventListener('click', function () { open(!pop.classList.contains('is-open')); });
  $('grid').addEventListener('click', function (e) { if (e.target.closest('.day[data-d]')) setTimeout(function () { if (pop.classList.contains('is-open')) open(false, true); }, 0); }, true);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && pop.classList.contains('is-open')) open(false, true); });
  document.addEventListener('click', function (e) { if (document.contains(e.target) && !e.target.closest('#cdf, #cdf-month')) open(false); });
  paint();
  new MutationObserver(paint).observe($('month-title'), { childList: true });   // the family choice and Back redraw the page by their own route
  new MutationObserver(paint).observe($('day-title'), { childList: true });
})();
