/* Family hide and seek (HIDE-SEEK-25DEC; Halley, 25 Dec 2026: a guessing game for the kids). Same file in every archive.
   One relative is hiding. Ask yes or no questions about the pictures and the family facts; the cards that don't fit turn
   over; then type who it is. No score, no count of questions, no timer, nothing saved or sent.
   Halley, 26 Dec 2026: no names on the cards, only the years they lived; the guess is typed and found in the family tree
   the way the site's search does it (FFSearch.find, the same index and spelling help). A name never shows, not even to a
   screen reader, until it is guessed or the last card is opened.
   Data: hide-and-seek-data.js (tools/hide_and_seek.js): only people the public Wheel shows who have died.
   A question is offered only when every card still up has a known answer to it, and only when it would turn a card over. */
(function () {
  'use strict';
  var D = window.FF_HIDE || { people: [], ask: '', families: {} }, PICS = window.FF_PROFILE || {};
  var MAX = 12, MIN = 8, SMALL = window.matchMedia('(max-width: 560px)');
  function SHOW() { return SMALL.matches ? 2 : 4; }   // two at a time on a phone, so the cards show too
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  /* what can be seen in the picture: letter -> [question, yes, no, short yes, short no] */
  var SEE = {
    g: ['Are they wearing glasses?', 'They are wearing glasses.', 'They are not wearing glasses.', 'Glasses', 'No glasses'],
    h: ['Are they wearing something on their head?', 'They are wearing something on their head.', 'They have nothing on their head.', 'Something on their head', 'Nothing on their head'],
    b: ['Do they have a beard?', 'They have a beard.', 'They do not have a beard.', 'A beard', 'No beard'],
    m: ['Do they have a moustache?', 'They have a moustache.', 'They do not have a moustache.', 'A moustache', 'No moustache'],
    t: ['Are they wearing a tie or bow tie?', 'They are wearing a tie or bow tie.', 'They are not wearing a tie.', 'A tie', 'No tie'],
    o: ['Was their picture taken outside?', 'Their picture was taken outside.', 'Their picture was not taken outside.', 'Outside', 'Not outside'],
    a: ['Can you see their hands?', 'You can see their hands.', 'You can’t see their hands.', 'Hands showing', 'Hands not showing'],
    s: ['Are they sitting down?', 'They are sitting down.', 'They are not sitting down.', 'Sitting down', 'Not sitting down'],
    l: ['Are they holding something?', 'They are holding something.', 'They are not holding anything.', 'Holding something', 'Not holding anything'],
    c: ['Is their picture in color?', 'Their picture is in color.', 'Their picture is not in color.', 'A color picture', 'Not a color picture'],
    w: ['Are they wearing a shawl?', 'They are wearing a shawl.', 'They are not wearing a shawl.', 'A shawl', 'No shawl'],
    v: ['Are they bright green?', 'They are bright green.', 'They are not bright green.', 'Bright green', 'Not bright green']
  };

  var deck = [], up = {}, hidden = null, asked = {}, page = 0, opener = null, over = false;
  var FAM = {};   // a share link can split a side into its families: explore-people-data.js then carries the family
  (window.FF_PEOPLE || []).forEach(function (p) { if (p && p.id && p.b) FAM[p.id] = p.b; });
  var FNAME = {}; ((window.FF_LINES_DATA || {}).branches || []).forEach(function (b) { FNAME[b.key] = b.name; });
  function fam(p) { return FAM[p.id] || p.b; }
  function standing() { return deck.filter(function (p) { return up[p.id]; }); }

  /* ---- questions: {k, q, yes, no, sy, sn, f(person) -> true, false or undefined when it isn't known} ---- */
  function questions(list) {
    var out = [], n = list.length;
    function add(k, w, f, kind) {
      if (asked[k]) return;
      var y = 0; for (var i = 0; i < n; i++) { var v = f(list[i]); if (v === undefined) return; if (v) y++; }
      if (y && y < n) out.push({ k: k, q: w[0], yes: w[1], no: w[2], sy: w[3], sn: w[4], f: f, kind: kind, y: y });
    }
    D.ask.split('').forEach(function (c) {
      add('see-' + c, SEE[c], function (p) { return !p.pic ? false : p.see == null || p.un.indexOf(c) >= 0 ? undefined : p.see.indexOf(c) >= 0; }, 'see');
    });
    function nearest(kind, marks, mk) {   // of several marks (1850, 1860 ...) keep the one that splits the cards most evenly
      var s = out.length; marks.forEach(mk);
      var c = out.splice(s); c.sort(function (a, b) { return Math.abs(a.y - n / 2) - Math.abs(b.y - n / 2); });
      if (c[0]) out.push(c[0]);
    }
    var yrs = []; for (var y = 1700; y <= 1950; y += 10) yrs.push(y);
    nearest('born', yrs, function (y) { add('born-' + y, ['Were they born before ' + y + '?', 'They were born before ' + y + '.', 'They were not born before ' + y + '.', 'Born before ' + y, 'Not born before ' + y],
      function (p) { return p.y ? p.y < y : undefined; }, 'fact'); });
    nearest('age', [70, 80, 90, 100], function (a) { add('age-' + a, ['Did they live to be ' + a + '?', 'They lived to be ' + a + ' or older.', 'They did not live to be ' + a + '.', 'Lived to be ' + a, 'Did not live to be ' + a],
      function (p) { return p.age ? p.age >= a : undefined; }, 'fact'); });
    nearest('first', ['D', 'G', 'J', 'L', 'M', 'P', 'S'], function (c) { add('first-' + c, ['Does their first name start with a letter from A to ' + c + '?', 'Their first name starts with a letter from A to ' + c + '.', 'Their first name starts with a letter after ' + c + '.', 'First name A to ' + c, 'First name after ' + c],
      function (p) { return p.n.normalize('NFD').charAt(0).toUpperCase() <= c; }, 'fact'); });
    add('half', ['Is their birthday between January and June?', 'Their birthday is between January and June.', 'Their birthday is between July and December.', 'Birthday January to June', 'Birthday July to December'], function (p) { return p.m ? p.m <= 6 : undefined; }, 'fact');
    var seen = {}; list.forEach(function (p) { if (p.c) seen[p.c] = 1; });
    Object.keys(seen).sort().forEach(function (c) { add('in-' + c, ['Were they born in ' + c + '?', 'They were born in ' + c + '.', 'They were not born in ' + c + '.', 'Born in ' + c, 'Not born in ' + c], function (p) { return p.c ? p.c === c : undefined; }, 'fact'); });
    var fs = {}; list.forEach(function (p) { fs[fam(p)] = 1; });
    Object.keys(fs).sort().forEach(function (b) { var nm = FNAME[b]; if (nm) add('fam-' + b, ['Are they on the ' + nm + ' side of the family?', 'They are on the ' + nm + ' side of the family.', 'They are not on the ' + nm + ' side of the family.', nm + ' side', 'Not the ' + nm + ' side'], function (p) { return fam(p) === b; }, 'fact'); });
    return out;
  }
  var order = {};   // each game shuffles the questions once, so they don't change places while you play
  function menu() {
    var q = questions(standing());
    q.forEach(function (x) { if (order[x.k] == null) order[x.k] = Math.random(); });
    var by = function (a, b) { return order[a.k] - order[b.k]; };
    var see = q.filter(function (x) { return x.kind === 'see'; }).sort(by), fact = q.filter(function (x) { return x.kind !== 'see'; }).sort(by), out = [];
    while (see.length || fact.length) { if (see.length) out.push(see.shift()); if (fact.length) out.push(fact.shift()); }
    return out;
  }

  /* ---- the deal ---- */
  function pool() {
    var S = window.FFShare, br = [];
    try { br = (window.FFExplore && FFExplore.branches()) || []; } catch (e) {}
    return D.people.map(function (p) { p.pic = PICS[p.id] || null; return p; }).filter(function (p) {
      return (!S || !S.on || S.has(fam(p))) && (!br.length || br.indexOf(fam(p)) >= 0);
    });
  }
  function pick(all) {
    var used = {}, out = [];
    function take(list, max) { list.forEach(function (p) { if (out.length < max && !used[p.n]) { used[p.n] = 1; out.push(p); } }); }
    take(shuffle(all.filter(function (p) { return p.pic; })), MAX);
    if (out.length < MIN) take(shuffle(all.filter(function (p) { return !p.pic; }).slice(0, 16)), MIN);
    return shuffle(out);
  }
  var from = '';   // who the cards were dealt from
  function ids(l) { return l.map(function (p) { return p.id; }).join(); }
  function deal() {
    var all = pool(), best = null, score = -1; from = ids(all);
    asked = {}; page = 0; order = {}; over = false;
    for (var i = 0; i < 6; i++) { var d = pick(all), s = questions(d).length; if (s > score) { score = s; best = d; } }   // of six deals, the one with the most to ask
    deck = best || []; up = {}; deck.forEach(function (p) { up[p.id] = 1; });
    hidden = deck[Math.floor(Math.random() * deck.length)] || null;
    var few = deck.length < 4;
    $('hs-few').hidden = !few; $('hs-play').hidden = few;
    if (few) return;
    $('hs-know').textContent = ''; $('hs-name').disabled = false; $('hs-name').value = ''; shut();
    say('', 'Someone in the family is hiding. Ask questions, then type who it is.');
    board(); ask();
  }

  /* ---- drawing ---- */
  function looks(p) {   // the picture in words, for someone who can't see it
    if (!p.pic) return 'no picture';
    var t = (p.see || '').split('').filter(function (c) { return SEE[c]; }).map(function (c) { return SEE[c][3].charAt(0).toLowerCase() + SEE[c][3].slice(1); });
    return 'picture' + (t.length ? ': ' + t.join(', ') : '');
  }
  function label(p) { return 'Card ' + (deck.indexOf(p) + 1) + ', ' + p.l + ', '; }
  function face(p) {
    var w = el('span', 'hs-in'), f = el('span', 'hs-pic');
    if (p.pic) { var im = el('img'); im.alt = ''; im.src = p.pic.s || p.pic.src; im.decoding = 'async'; im.style.cssText = 'width:' + p.pic.at[0] + '%;left:' + p.pic.at[1] + '%;top:' + p.pic.at[2] + '%'; f.appendChild(im); }
    else { var i = el('i'); i.innerHTML = SHY; f.appendChild(i); }
    w.appendChild(f); return w;
  }
  var PAD = '<svg viewBox="0 0 100 84" aria-hidden="true"><path d="M50 14C78 14 96 30 96 48S76 80 50 80 4 66 4 48 22 14 50 14l-7 32z" fill="#688243"/><path d="M43 46 14 42M43 46l-14 24M43 46l12 30M43 46l38 20M43 46l46-6M43 46l26-24" stroke="#dfe6cd" stroke-width="2" fill="none" stroke-linecap="round"/></svg>';
  var FROG = '<svg class="hs-hop" viewBox="0 0 80 60" aria-hidden="true"><ellipse cx="40" cy="38" rx="30" ry="20" fill="#cad942"/><circle cx="24" cy="17" r="11" fill="#cad942"/><circle cx="56" cy="17" r="11" fill="#cad942"/><circle cx="24" cy="16" r="5" fill="#351f38"/><circle cx="56" cy="16" r="5" fill="#351f38"/><path d="M24 40q16 11 32 0" fill="none" stroke="#351f38" stroke-width="3" stroke-linecap="round"/></svg>';
  var SHY = '<svg viewBox="0 0 80 60" aria-hidden="true"><g fill="#b7a58f"><ellipse cx="40" cy="38" rx="30" ry="20"/><circle cx="24" cy="17" r="11"/><circle cx="56" cy="17" r="11"/></g></svg>';   // no picture
  function board() {
    var b = $('hs-board'); b.textContent = '';
    deck.forEach(function (p) {
      var li = el('li'), c = el('button', 'hs-card'); c.type = 'button'; c.id = 'hs-' + p.id;
      c.setAttribute('aria-label', label(p) + looks(p)); c.appendChild(face(p)); c.appendChild(el('span', 'hs-yr', p.l));
      var pad = el('span', 'hs-pad'); pad.innerHTML = PAD; c.appendChild(pad);
      c.addEventListener('click', function () { look(p, c); });
      li.appendChild(c); b.appendChild(li);
    });
  }
  function turn(list) { list.forEach(function (p) { delete up[p.id]; var c = $('hs-' + p.id); c.disabled = true; c.setAttribute('aria-label', label(p) + 'turned over'); }); }
  function say(strong, text) { var s = $('hs-say'), d = el('span'); s.textContent = ''; if (strong) { d.appendChild(el('b', '', strong)); d.appendChild(document.createTextNode(' ')); } d.appendChild(document.createTextNode(text)); s.appendChild(d); }
  function cards(n) { return n === 1 ? '1 card turned over.' : n + ' cards turned over.'; }
  function ask() {
    var list = menu(), box = $('hs-qs'), more = $('hs-more'); box.textContent = '';
    if (page * SHOW() >= list.length) page = 0;
    list.slice(page * SHOW(), page * SHOW() + SHOW()).forEach(function (q) {
      var li = el('li'), b = el('button', 'hs-q', q.q); b.type = 'button'; b.addEventListener('click', function () { answer(q, b); }); li.appendChild(b); box.appendChild(li);
    });
    more.hidden = list.length <= SHOW();
  }
  function answer(q, btn) {
    if (over) return;
    var at = Array.prototype.indexOf.call($('hs-qs').querySelectorAll('button'), btn), yes = q.f(hidden);
    var out = standing().filter(function (p) { return q.f(p) !== yes; });
    asked[q.k] = 1; turn(out); page = 0;
    $('hs-know').appendChild(el('li', '', yes ? q.sy : q.sn));
    ask();
    var left = standing().length, none = !$('hs-qs').children.length;
    say(yes ? 'Yes!' : 'No.', (yes ? q.yes : q.no) + ' ' + cards(out.length) + (left === 1 ? ' One card is left. Type who it is.' : none ? ' Type who you think it is.' : ''));
    var bs = $('hs-qs').querySelectorAll('button'), to = bs[Math.min(at, bs.length - 1)] || $('hs-' + standing()[0].id);
    to.focus({ preventScroll: bs.length > 0 });
  }

  /* ---- one card, large ---- */
  function big(p, box, named) {
    if (p.pic) { var im = el('img', 'hs-big'); im.alt = named ? p.pic.alt || p.n : looks(p); im.src = p.pic.src; box.appendChild(im); } else { var i = el('div', 'hs-init'); i.innerHTML = SHY; box.appendChild(i); }
  }
  function look(p, c) {
    var d = $('hs-dlg'); opener = c; d.textContent = '';
    if (over) { found(null, p); return; }
    big(p, d); var h = el('h2', '', p.l); h.id = 'hs-dlg-h'; d.appendChild(h);
    var a = el('div', 'hs-acts'), last = standing().length === 1;
    function act(cls, text, f) { var b = el('button', cls, text); b.type = 'button'; b.addEventListener('click', f); a.appendChild(b); return b; }
    act('hs-btn go', 'Type who it is', function () { opener = null; d.close(); $('hs-name').focus(); });
    if (last) act('hs-btn', 'Show me who it is', function () { end(false); });   // nobody is stuck on a name they don't know
    var k = act('hs-btn', 'Keep looking', function () { d.close(); });
    d.appendChild(a); if (!d.open) d.showModal(); d.scrollTop = 0; k.focus({ preventScroll: true });
  }
  function end(won) { over = true; shut(); $('hs-name').value = ''; $('hs-name').disabled = true; found(won ? hidden : null, hidden); }

  /* ---- the typed guess: the same search as the one at the top of the page, people only ---- */
  var seq = 0, timer = 0;
  function shut() { seq++; clearTimeout(timer); $('hs-out').hidden = true; $('hs-out').textContent = ''; $('hs-hear').textContent = ''; }
  // the search files a relative's brothers, sisters and children under that relative's own link: they are not the person on the card
  function idOf(x) { if (/^\S+ of /.test(x.s || '')) return ''; var m = /[?&]person=([^&#]+)/.exec(x.u || ''); return m ? decodeURIComponent(m[1]) : ''; }
  function people(q, then) {
    if (!window.FFSearch) return then(null);
    FFSearch.find(q, function (r) {
      if (!window.FF_SEARCH) return then(null);
      then({ loose: r.loose, list: (r.out.who || []).map(function (h) { return h.r.x; }).filter(function (x) { return x.y && !/^b\.\D*(19|20)/.test(x.y); }) });   // the game is about people who have died: no years, or only a birth since 1900, not offered
    });
  }
  function hunt(enter) {
    var q = $('hs-name').value.trim(), mine = ++seq, out = $('hs-out'); clearTimeout(timer);
    if (!/[^\s\d.,'-]/.test(q)) { shut(); return; }
    people(q, function (r) {
      if (mine !== seq || over) return;
      out.textContent = ''; out.hidden = false;
      var list = r ? r.list : [], cap = 6, note = !r ? 'The names didn\u2019t load. Check the connection and type again.' : !list.length ? 'Nobody in the family tree is called \u201c' + q + '\u201d. Try a first name or a last name.' : r.loose ? 'Nothing is spelled that way. These are close.' : '';
      if (enter && list.length === 1) { guess(list[0]); return; }
      if (note) out.appendChild(el('p', '', note));
      var ul = el('ul'); if (list.length) out.appendChild(ul);
      function rows(from, to) {
        list.slice(from, to).forEach(function (x) {
          var li = el('li'), b = el('button', 'hs-who'); b.type = 'button'; b.appendChild(el('b', '', x.n)); b.appendChild(document.createTextNode(' ')); b.appendChild(el('small', '', x.y));
          b.addEventListener('click', function () { guess(x); }); li.appendChild(b); ul.appendChild(li);
        });
      }
      rows(0, cap);
      if (list.length > cap) {
        var m = el('button', 'hs-all', 'Show all ' + list.length); m.type = 'button'; out.appendChild(m);
        m.addEventListener('click', function () { m.remove(); rows(cap, list.length); ul.children[cap].firstChild.focus(); });
      }
      $('hs-hear').textContent = note || list.length + (list.length === 1 ? ' name' : ' names');
      if (enter && list.length) ul.querySelector('button').focus();   // Enter never guesses for you when there is more than one name
    });
  }
  function guess(x) {
    var id = idOf(x), p = deck.filter(function (d) { return id && d.id === id; })[0]; shut(); $('hs-name').value = '';
    if (id === hidden.id) { opener = null; end(true); return; }
    var on = p && up[id]; if (on) { turn([p]); ask(); }
    say('Not ' + x.n + '.', on ? 'That card is turned over.' + (standing().length === 1 ? ' One card is left.' : ' Keep looking!') : p ? 'That card was already turned over.' : 'They are not on these cards.');
    $('hs-name').focus({ preventScroll: true });
  }
  function found(win, p) {
    var d = $('hs-dlg'); d.textContent = '';
    if (win) { var f = el('div'); f.innerHTML = FROG; d.appendChild(f); }
    big(p, d, true);
    var h = el('h2', '', win ? 'You found ' + p.n + '!' : p.n); h.id = 'hs-dlg-h'; h.tabIndex = -1; d.appendChild(h);
    var t = el('p'); t.innerHTML = ''; var fact = p.t || '';
    if (window.FFLink && fact) t.innerHTML = FFLink.html(fact, [p.id], p.id); else t.textContent = fact;   // the one linking rule
    d.appendChild(t);
    var a = el('div', 'hs-acts'), n = el('button', 'hs-btn go', 'Play again'), w = el('a', 'hs-btn', 'See ' + p.n + ' on the Family Wheel'); n.type = 'button';
    w.href = 'wheel.html?person=' + encodeURIComponent(p.id);
    n.addEventListener('click', function () { d.close(); deal(); $('hs-new').focus(); });
    a.appendChild(n); a.appendChild(w); d.appendChild(a); if (!d.open) d.showModal(); d.scrollTop = 0; h.focus({ preventScroll: true });
    if (p === hidden) { $('hs-qs').textContent = ''; $('hs-more').hidden = true; say(win ? 'You found ' + p.n + '!' : p.n + ' was hiding.', 'Choose New game to play again.'); }
  }

  function start() {
    $('hs-new').addEventListener('click', deal);
    $('hs-more').addEventListener('click', function () { page++; ask(); });
    var d = $('hs-dlg');
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
    d.addEventListener('close', function () { if (opener && !opener.disabled && document.body.contains(opener)) opener.focus({ preventScroll: true }); opener = null; });
    document.addEventListener('ff-family-change', function () { if (ids(pool()) !== from) deal(); });   // the header also sends this once as the page settles: the game in play stays
    var inp = $('hs-name'), g = $('hs-guess');
    inp.addEventListener('focus', function () { if (window.FFSearch) FFSearch.data(function () {}); if (SMALL.matches) g.scrollIntoView({ block: 'start' }); });   // room for the names above a phone's keyboard
    inp.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(hunt, 90); });
    g.addEventListener('keydown', function (e) {
      var l = [].slice.call($('hs-out').querySelectorAll('button')), i = l.indexOf(document.activeElement);
      if (e.key === 'Escape' && !$('hs-out').hidden) { e.preventDefault(); shut(); inp.focus({ preventScroll: true }); }
      else if (e.key === 'ArrowDown' && l.length) { e.preventDefault(); l[Math.min(l.length - 1, i + 1)].focus(); }
      else if (e.key === 'ArrowUp' && i >= 0) { e.preventDefault(); (i ? l[i - 1] : inp).focus(); }
      else if (e.key === 'Enter' && e.target === inp) { e.preventDefault(); hunt(true); }
    });
    document.addEventListener('pointerdown', function (e) { if (!g.contains(e.target)) shut(); });
    g.addEventListener('focusout', function (e) { if (e.relatedTarget && !g.contains(e.relatedTarget)) shut(); });
    SMALL.addEventListener('change', function () { if (!over && deck.length) { page = 0; ask(); } });
    deal();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
