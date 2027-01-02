/* The pictures on the three Discoveries links (Halley, 2 Jan 2027: "A. Pictures on the three links"). Same file in every family archive.
   Data: window.FF_LINKS, written into discoveries.html by tools/discoveries_links_2jan.py from hide-and-seek-data.js and cards.html,
   so only people the public Wheel shows who have died. On a branch share only the shared families' people and deck are drawn.
   Every picture here is decoration beside a link that is already named, so screen readers hear only the three names. */
(function () {
  'use strict';
  var D = window.FF_LINKS, nav = document.getElementById('fm-more'); if (!D || !nav) return;
  var S = window.FFShare, ok = function (b) { return !(S && S.on) || (S.keys || []).indexOf(b) >= 0; };
  var all = D.people.filter(function (p) { return ok(p.b); }), deck = D.decks.filter(function (d) { return ok(d.k); })[0];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var col = {}; D.decks.forEach(function (d) { col[d.k] = d.c; });
  function face(p, c) { return '<span class="' + c + '"><img src="' + esc(p.src) + '" alt="" decoding="async" style="width:' + p.at[0] + '%;left:' + p.at[1] + '%;top:' + p.at[2] + '%"></span>'; }
  function put(k, h) { var e = nav.querySelector('[data-pic="' + k + '"]'); if (e) e.innerHTML = h; }

  // two lives on one scale: the archive's own pair, or the first two of the shared families whose years are known
  var known = all.filter(function (p) { return p.y && p.d; }), two = known.filter(function (p) { return p.two; });
  if (two.length < 2) two = known.slice(0, 2);
  if (two.length === 2) {
    two.sort(function (p, q) { return p.y - q.y; });   // the earlier life first
    var a = Math.min(two[0].y, two[1].y), z = Math.max(two[0].d, two[1].d);
    put('lives', '<span class="fl-two">' + two.map(function (p) {
      return '<span class="fl-row">' + face(p, 'fl-face') + '<span class="fl-line"><i style="left:' + (p.y - a) / (z - a) * 100 + '%;right:' + (z - p.d) / (z - a) * 100 + '%;background:' + col[p.b] + '"></i></span></span>';
    }).join('') + '</span>');
  } else put('lives', '<svg class="fl-art" viewBox="0 0 200 120"><rect x="20" y="30" width="96" height="18" rx="9" fill="#6b4a70"/><rect x="62" y="72" width="118" height="18" rx="9" fill="#8a6a1e"/></svg>');

  // the top of the card binder: the surprise card beside the first family's deck
  put('cards', '<span class="fl-cards"><span class="fl-card" style="--c:#8a6a1e;background:#e9cd7b">' + D.surprise + '</span>' + (deck ?
    '<span class="fl-card" style="--c:' + deck.c + ';background:' + deck.c + '">' + deck.art + '</span>' : '') + '</span>');

  // six faces, or three where a shared branch has fewer
  var six = all.slice(0, all.length >= 6 ? 6 : all.length >= 3 ? 3 : 0);
  put('seek', six.length ? '<span class="fl-faces">' + six.map(function (p) { return face(p, 'fl-sq'); }).join('') + '</span>' : D.frog);
})();
