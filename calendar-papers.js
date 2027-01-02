/* calendar-papers.js: the Newspapers filter on the Calendar (Halley, 2 Jan 2027: "incorporate newspapers into calendar? Add
   it as a filter"). Off until someone taps it; ?papers=1 opens the page with it on. An article sits on the day its paper was
   printed and says "Printed", so a funeral notice never reads as a second death. An article whose printing day is not known
   is listed under Year by year only. Identical in every archive; installed by tools/calendar_papers_2jan.py, which also
   writes the list in calendar-papers-data.js. */
(function () {
  'use strict';
  var D = window.FAMILY_PAPERS, btn = document.getElementById('cal-papers');
  if (!D || !btn) return;
  var on = /[?&]papers=1(?:&|$)/.test(location.search), list = D.list.slice(), more = D.more ? 'wait' : 'done';
  ICON.Newspaper = ICON.Paper;

  /* which articles this visitor's choice of families lets through: the same test the events get, for each family an article has */
  function branchOf(x) {
    var S = window.FFShare;
    return x.b.filter(function (b) {
      return BR[b] && !(S && S.on && !S.has(b)) && (!state.sel.size || state.sel.has(b)) && (!window.FFLines || FFLines.keep(x.w, b));
    })[0];
  }
  function row(x) {   // an article in the shape of the Calendar's own rows
    var b = branchOf(x);
    return b ? { paper: 1, m: x.m, d: x.d, y: x.y, e: 'Newspaper', p: [[x.t, '']], pl: x.p, b: b, h: 'discoveries.html?view=papers&paper=' + x.i, q: x.q || '' } : null;
  }
  function onDate(m, d) { return on ? list.filter(function (x) { return x.d && x.m === m && x.d === d; }).map(row).filter(Boolean).sort(function (a, b) { return a.y - b.y; }) : []; }

  var wasCard = card;
  card = function (e, full) {
    if (!e.paper) return wasCard.apply(this, arguments);
    var a = '<a class="ff-ln" href="' + esc(e.h) + '">', day = e.d ? e.d + ' ' + MN[e.m - 1] + ' ' + e.y : String(e.y), ago = now.getFullYear() - e.y;
    var line = full ? ['Printed ' + day, esc(e.q), a + 'Read the article</a>'] : ['Printed ' + e.y, ago + ' years ago', esc(e.pl), esc(e.q)];
    return '<article class="ev np-ev" style="--c:' + BR[e.b][1] + '" aria-label="Newspaper article, ' + BR[e.b][0] + ' branch">' + (full ? '' : iconFor('Newspaper') + '<div class="nm">' + a + esc(e.p[0][0]) + '</a></div>') +
      '<div class="k">' + line.filter(Boolean).join(' &middot; ') + '</div></article>';
  };

  var wasGrid = renderGrid;
  renderGrid = function () {
    wasGrid.apply(this, arguments);
    if (!on) return;
    document.querySelectorAll('#grid .day[data-d]').forEach(function (c) {
      var n = onDate(state.m, +c.dataset.d).length; if (!n) return;
      c.classList.add('has-np');
      c.setAttribute('aria-label', c.getAttribute('aria-label') + ', ' + n + (n === 1 ? ' newspaper article' : ' newspaper articles'));
      c.insertAdjacentHTML('beforeend', '<span class="np">' + ICON.Paper + '</span>');
    });
  };

  /* gift-connections.js lists articles by printing day under "Named in the collection" ("Newspaper issue"): those follow this
     filter too. An article, record or story that only names the day in its text stays, as before. */
  var wasMentions = mentions;
  mentions = function () { var m = wasMentions.apply(this, arguments); return on ? m : m.filter(function (x) { return x.k !== 'Newspaper issue'; }); };

  var wasDay = renderDay;
  renderDay = function () {
    wasDay.apply(this, arguments);
    if (!on) return;
    var box = document.getElementById('day-list'), got = onDate(state.m, state.d), add = box.querySelector('.day-add');
    if (got.length) {
      box.querySelectorAll('.none-msg, .near').forEach(function (n) { n.remove(); });
      document.getElementById('day-title').style.display = '';
      // an article that also names this day is listed once
      box.querySelectorAll('.ment li').forEach(function (li) { var h = li.querySelector('a').getAttribute('href'); if (got.some(function (e) { return e.h === h; })) li.remove(); });
      var ment = box.querySelector('.ment'); if (ment && !ment.querySelector('li')) { ment.remove(); ment = null; }
      (ment || add).insertAdjacentHTML('beforebegin', got.map(function (e) { return card(e, false); }).join(''));
    }
    if (more === 'failed') {
      add.insertAdjacentHTML('beforebegin', '<p class="np-note" role="status">Some newspapers didn’t load. <button type="button">Try again</button></p>');
      box.querySelector('.np-note button').addEventListener('click', fetchMore);
    }
  };

  var wasYears = renderYears;
  renderYears = function () {
    var mine = on ? list.filter(function (x) { return x.y; }).map(row).filter(Boolean) : [], n = UNDATED.length;
    Array.prototype.push.apply(UNDATED, mine);
    try { wasYears.apply(this, arguments); } finally { UNDATED.length = n; }
    if (!mine.length) return;
    var say = function (t) { return t.replace(/\b(\d+) dated events\b/, '$1 dated events and newspaper articles').replace(/\b1 events?\b/, '1 item').replace(/\b(\d+) events?\b/, '$1 items'); };
    var sub = document.getElementById('yrs-sub').firstChild; if (sub && sub.nodeType === 3) sub.nodeValue = say(sub.nodeValue);
    document.querySelectorAll('#yrs-list h2.decade span, #yrs-dlist button span').forEach(function (s) { s.textContent = say(s.textContent); });
    document.querySelectorAll('#yrs-jump .yb').forEach(function (b) { var l = b.getAttribute('aria-label'); b.title = say(b.title); if (l) b.setAttribute('aria-label', say(l)); });
  };

  /* Articles kept in the family's private store (papers-gift.js) are never written into this site's files: the page asks for
     their list only once the filter is on. An article whose link to the family is still open stays in Newspapers. */
  var MO = MN.map(function (x) { return x.slice(0, 3); }), ONE = MO.join('|'),
    RX = new RegExp('\\b(?:(\\d{1,2}) (' + ONE + ')[a-z]*\\.?,? (\\d{4})|(' + ONE + ')[a-z]*\\.? (\\d{1,2}), (\\d{4}))\\b');
  function printed(t, y) { var m = RX.exec(t || ''); if (!m || +(m[3] || m[6]) !== y) return null; return { m: MO.indexOf(m[2] || m[4]) + 1, d: +(m[1] || m[5]) }; }
  function fetchMore() {
    if (!on || more === 'done' || more === 'busy' || !window.FFGiftPapers || !FFGiftPapers.catalog) return;
    more = 'busy'; btn.setAttribute('aria-busy', 'true');
    FFGiftPapers.catalog().then(function (rows) {
      rows.forEach(function (x, i) {
        var cite = String(x.cite || '').replace(/^Source:\s*/, '');
        if (x.deck === 'Family connection open' || /recollection|census|funeral-home/i.test(x.date + ' ' + cite) || !/\d{4}/.test(x.date)) return;
        var at = printed(x.date, x.y) || printed(cite, x.y) || { m: 0, d: 0 }, p = cite.split(/\s*[,(;·]/)[0].trim();
        list.push({ i: D.n + i, y: x.y, m: at.m, d: at.d, t: x.head, p: /clipping|obituar|^newspaper|notice|account/i.test(p) ? '' : p, b: x.bs, w: (x.who || []).map(function (w) { return Array.isArray(w) ? w[1] : w; }), q: x.deck || '' });
      });
      more = 'done';
    }).catch(function () { more = 'failed'; }).then(function () { btn.removeAttribute('aria-busy'); render(); });
  }

  function paint() { btn.setAttribute('aria-pressed', String(on)); }
  btn.addEventListener('click', function () {
    on = !on; paint();
    var u = new URL(location.href); if (on) u.searchParams.set('papers', '1'); else u.searchParams.delete('papers');
    history.replaceState(history.state, '', u.href);
    render(); fetchMore();
  });
  paint(); if (on) { render(); fetchMore(); }
})();
