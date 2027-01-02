/* The Bookshelf's spines (Halley, 30 Dec 2026: "more fun with the spines ... fatter or taller or shorter depending on what we
   have on the spine"). The same file in every family archive. Draws only: discoveries.html decides which books and in what order.
   A book's height, width and lettering come from its title, measured from the real lettering, so a title is never cut off. Its
   colour is one of its family's shades. Everything about a book is steady per title, however the shelf is arranged. */
(function () {
  var TONES = {   // four cloths a family; the third is the light one
    georgeson: ['#2F5688', '#3F6FA8', '#A9C8E8', '#24406A'], rosenow: ['#7E3A5C', '#A34A72', '#EBB6CB', '#5E2A45'],
    hiam: ['#2B6650', '#3A7D62', '#A9D3B5', '#1F4C3C'], berg: ['#8A5420', '#A0601C', '#EFC27E', '#6A3F16'],
    harris: ['#8A3D1E', '#AD4B22', '#F0B08F', '#6B2D14'], lunsford: ['#1C6266', '#287A7E', '#9FD3D2', '#14494C'],
    ledford: ['#5E4591', '#7559AE', '#C9B8E8', '#463270'], gibson: ['#E0B044', '#F2CF72', '#F6DE9C', '#8A6512']
  };
  /* The same lettering, stand-ins included, as .spn-f0 to .spn-f2 in bookshelf-spines.css, so titles still fit when a font never loads. */
  var FACES = ['700 $px "Playfair Display",Georgia,serif', '600 $px Inter,sans-serif', '700 $px Grandstander,"Trebuchet MS",sans-serif'];
  var HEAD = 30, FOOT = 34, NOYEAR = 10, INK = '#24142A', GAP = 2, EDGE = 46;   // EDGE: the shelf board (38) and the air over the books (8)
  var ctx = document.createElement('canvas').getContext('2d');

  function lum(h) { var c = [1, 3, 5].map(function (i) { var v = parseInt(h.substr(i, 2), 16) / 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; }
  function hash(t) { var h = 7; for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) % 99991; return h; }
  function wide(t, f, s) { ctx.font = FACES[f].replace('$', s); return ctx.measureText(t).width; }
  /* The fewest lines that fit the room, then the most even break for that many lines. */
  function wrap(t, f, s, room) {
    var words = t.split(' ');
    function fill(w) { var L = [], cur = ''; words.forEach(function (x) { var n = cur ? cur + ' ' + x : x; if (cur && wide(n, f, s) > w) { L.push(cur); cur = x; } else cur = n; }); L.push(cur); return L; }
    function long(L) { return Math.max.apply(null, L.map(function (l) { return wide(l, f, s); })); }
    var best = fill(room), n = best.length, lo = 0, hi = room;
    if (n > 1) for (var i = 0; i < 9; i++) { var mid = (lo + hi) / 2, L = fill(mid); if (L.length === n && long(L) <= room) { best = L; hi = mid; } else lo = mid; }
    return { lines: best, w: long(best) };
  }
  function spec(x, tall) {
    var h = hash(x.t), T = TONES[x.b] || TONES.georgeson, c = T[[0, 1, 2, 0, 3, 1, 2][h % 7]], light = 1.05 / (lum(c) + .05) < 4.5;
    var f = (h >> 2) % 3, n = x.t.length, s = n <= 12 ? 23 : n <= 18 ? 20 : n <= 25 ? 18 : 17, j = h % 5, foot = x.y ? FOOT : NOYEAR;
    var room = tall - HEAD - foot - 10, m = wrap(x.t, f, s, room);
    if (m.lines.length > 1 && s > 17 || m.w > room) { s = 17; m = wrap(x.t, f, s, room); }
    var k = m.lines.length;
    return { x: x, c: c, k: light ? INK : '#FFFFFF', a: light ? '#5A2F5F' : ['#F2C75C', '#F1E7CF', '#CAD942', '#F2C75C', T[2]][(h >> 3) % 5], f: f, s: s, lines: m.lines,
      h: Math.max(120, Math.min(tall, Math.ceil(m.w) + HEAD + foot + 10 + j * 5)), w: Math.max(46, Math.ceil(s * 1.14 * k) + (k > 1 ? 18 + (j % 3) * 3 : 22 + [0, 3, 8, 12, 5][j])),
      band: (h >> 4) % 8, block: !light && (h >> 5) % 3 === 0, long: Math.ceil(wide(x.t, f, 17)) };
  }
  var uid = 0;
  function band(n, a, w) {
    function bars(L) { return '<svg>' + L.map(function (b) { return '<rect y="' + b[0] + '" width="100%" height="' + b[1] + '" fill="' + a + '"/>'; }).join('') + '</svg>'; }
    function rep(body, pw, ph) { var id = 'spb' + uid++; return '<svg style="width:' + Math.floor((w - 6) / pw) * pw + 'px"><defs><pattern id="' + id + '" width="' + pw + '" height="' + ph + '" patternUnits="userSpaceOnUse">' + body + '</pattern></defs><rect width="100%" height="100%" fill="url(#' + id + ')"/></svg>'; }
    if (n === 0) return bars([[0, 2], [5, 2]]);
    if (n === 1) return bars([[2, 11]]);
    if (n === 2) return rep('<path d="M6 1l5 7-5 7-5-7z" fill="' + a + '"/>', 12, 20);
    if (n === 3) return rep('<circle cx="6" cy="8" r="3.2" fill="' + a + '"/>', 12, 20);
    if (n === 4) return rep('<path d="M0 14L7 3l7 11" fill="none" stroke="' + a + '" stroke-width="3"/>', 14, 20);
    if (n === 5) return bars([[0, 3], [7, 3], [14, 3]]);
    if (n === 6) return rep('<path d="M0 0h6v6H0zM6 6h6v6H6z" fill="' + a + '"/>', 12, 12);
    return bars([[0, 2], [4, 8], [14, 2]]);
  }
  /* o: { items: [{x, label, tag, end}], width, phone, tall, esc }. tag is the opening tag without its class or style. */
  function draw(o) {
    var esc = o.esc, items = o.items.map(function (it) { return { it: it, z: spec(it.x, o.tall) }; });
    function open(q, cls, css) { var z = q.z; return q.it.tag + ' class="spine-bk st-b' + cls + (z.block ? ' spn-block' : '') + '" style="--c:' + z.c + ';--k:' + z.k + ';--a:' + z.a + ';' + css + '">'; }
    function push(n) { return n > 0 ? ';margin-left:' + n + 'px' : ''; }
    function stands(q, add, gap) {
      var z = q.z, w = z.w + add;
      return open(q, z.x.y ? '' : ' spn-noyear', 'width:' + w + 'px;height:' + z.h + 'px' + push(gap)) + '<span class="spn-band">' + band(z.band, z.a, w) + '</span><span class="spn-t spn-f' + z.f + '" style="font-size:' + z.s + 'px"><span>' + z.lines.map(esc).join('<br>') + '</span></span>' + (z.x.y ? '<span class="spn-y">' + z.x.y + '</span>' : '') + q.it.end;
    }
    function lies(L, w, gap) {
      return '<span class="spn-pile" style="width:' + w + 'px' + push(gap) + '">' + L.map(function (q, i) {
        var z = q.z, less = [0, 10, 4, 14][i], mine = z.long + 112 < w ? w - less : w;
        return head(q) + open(q, ' spn-flat', 'width:' + mine + 'px') + '<span class="spn-bars"></span><span class="spn-t spn-f' + z.f + '">' + esc(z.x.t) + '</span>' + (z.x.y ? '<span class="spn-y">' + z.x.y + '</span>' : '') + q.it.end;
      }).join('') + '</span>';
    }
    function head(q) { return q.it.label ? '<h2 class="spn-h" data-group="' + esc(q.it.label) + '">' + esc(q.it.label) + '</h2>' : ''; }
    /* every so often four neighbours of one group lie flat, when some of them have long titles */
    var units = [], since = o.phone ? 6 : 7, group = '', i = 0;
    while (i < items.length) {
      var run = items.slice(i, i + 4), pile = Math.max.apply(null, run.map(function (q) { return q.z.long; })) + 104;
      if (items[i].it.label) group = items[i].it.label;
      if (since >= (o.phone ? 9 : 15) && run.length === 4 && run.every(function (q, n) { return !n || !q.it.label; }) && run.filter(function (q) { return q.z.x.t.length >= 26; }).length > 1 && pile + 12 <= (o.phone ? o.width : Math.min(o.width, 460))) {
        units.push({ pile: run, w: pile, group: group, first: !!run[0].it.label }); i += 4; since = 0;
      } else { units.push({ one: items[i], w: items[i].z.w, group: group, first: !!items[i].it.label }); i++; since++; }
    }
    /* Groups stand APART from each other by one set gap, whatever their names (Halley, 31 Dec 2026: "what's the rule?"). A name sits on
       the board under its group's first book. When it is wider than its books, the books are made fatter to fill it; when that
       would take too much, as for one book with a long name, they lie flat instead. The last group on a shelf needs neither. */
    var APART = o.phone ? 22 : 28, AIR = 8, FATTER = 40, rows = [], row = null, g = null;
    function lab(t) { ctx.font = FACES[1].replace('$', 18); return Math.ceil(ctx.measureText(t).width) + 25; }
    function sep(a, b) { return GAP + (a.pile ? 6 : 0) + (b.pile ? 6 : 0); }
    function begin(u) { g = { name: u.group, lab: lab(u.group), u: [u], w: u.w, ones: u.one ? 1 : 0 }; }
    function closed(g) {   // the group as it stands with another group after it
      var need = g.lab + AIR - APART, flat = 0;
      if (g.w >= need) return { w: g.w, need: 0 };
      if (g.ones === g.u.length && g.ones < 5 && (need - g.w) / g.ones > FATTER) flat = Math.max.apply(null, g.u.map(function (u) { return u.one.z.long + 104; }).concat(need));
      return flat && flat <= o.width ? { w: flat, need: 0, flat: true } : { w: need, need: need };
    }
    units.forEach(function (u) {
      if (row && !u.first) {
        var w = g.w + sep(g.u[g.u.length - 1], u) + u.w;
        if (row.x + Math.max(w, g.lab) <= o.width) { g.u.push(u); g.w = w; if (u.one) g.ones++; return; }
      } else if (row) {
        var c = closed(g), at = row.x + c.w + APART;
        if (at + Math.max(u.w, lab(u.group)) <= o.width) {
          g.need = c.need; if (c.flat) { g.u = [{ pile: g.u.map(function (v) { return v.one; }) }]; g.w = g.u[0].w = c.w; g.ones = 0; }
          begin(u); row.g.push(g); row.x = at; return;
        }
      }
      begin(u); rows.push(row = { g: [g], x: 0 });
    });
    return rows.map(function (r, ri) {
      function size(g, a) { return Math.max(g.w + a * g.ones, g.need || 0); }
      function total(a) { return r.g.reduce(function (t, g, n) { return t + (n ? APART : 0) + (n === r.g.length - 1 ? Math.max(size(g, a), g.lab) : size(g, a)); }, 0); }
      var add = ri === rows.length - 1 ? 0 : o.phone ? 26 : 22, x = 0, labs = '';
      while (add && total(add) > o.width) add--;
      var books = r.g.map(function (g, n) {
        var more = size(g, add) - g.w, left = g.ones, first = x += n ? APART : 0;
        labs += '<b style="left:' + first + 'px">' + esc(g.name) + '</b>'; x += g.w + more;
        return g.u.map(function (u, k) {
          var gap = (k ? sep(g.u[k - 1], u) : n ? APART : GAP) - GAP;
          if (!u.one) return lies(u.pile, u.w, gap);
          var mine = Math.round(more / left); more -= mine; left--;
          return head(u.one) + stands(u.one, mine, gap);
        }).join('');
      }).join('');
      return '<div class="spn-row" style="height:' + (o.tall + 8) + 'px">' + books + '</div><div class="spn-board" aria-hidden="true">' + labs + '</div>';
    }).join('');
  }
  /* The height that makes a computer's first screen end on a whole shelf (Halley, 14 Dec 2026). 184 to 300 leaves no window size without an answer. */
  function tall(room) {
    var usual = 228, best = usual, off = 1e9;
    for (var k = 1; k < 9; k++) { var h = Math.floor(room / k) - EDGE; if (h >= 184 && h <= 300 && Math.abs(h - usual) < off) { off = Math.abs(h - usual); best = h; } }
    return best;
  }
  function ready() { return !document.fonts || !document.fonts.load ? Promise.resolve() : Promise.all(FACES.map(function (f) { return document.fonts.load(f.replace('$', 17), 'A\u00f8'); })); }
  /* The open book's picture page: one large picture at a time, its caption under it, small ones to choose from when there are more, and
     one "Enlarge photo" button at the foot. Every picture has the same cell, sized for the largest, so choosing one moves nothing. */
  function pictures(list, esc, src) {
    var name = function (f) { return 'Enlarge photo: ' + f.t; }, n = list.length;
    return '<div class="pic"><div class="opx-figs">' + list.map(function (f, i) {
      return '<figure class="opx' + (i ? '' : ' on') + '" data-n="' + i + '"><button type="button" class="open" data-view-pic="' + i + '" aria-label="' + esc(name(f)) + '"><img alt="' + esc(f.t) + '" src="' + src(f.f) + '"></button><figcaption><b>' + esc(f.t) + '</b>' + esc([f.k, f.kd].filter(Boolean).join(' \u00B7 ')) + '</figcaption></figure>';
    }).join('') + '</div>' + (n < 2 ? '' : '<div class="opx-row" role="group" aria-label="Pictures in this story">' + list.map(function (f, i) {
      return '<button type="button" data-opx="' + i + '" aria-pressed="' + !i + '" aria-label="' + esc('Picture ' + (i + 1) + ' of ' + n + ': ' + f.t) + '"><img alt="" src="' + src(f.f) + '"></button>';
    }).join('') + '</div>') + '<button type="button" class="ss-enl" data-view-pic="0" aria-label="' + esc(name(list[0])) + '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>Enlarge photo</button></div>';
  }
  function choose(pic, n) {
    pic.querySelectorAll('.opx').forEach(function (g) { g.classList.toggle('on', g.getAttribute('data-n') === n); });
    pic.querySelectorAll('[data-opx]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-opx') === n)); });
    var big = pic.querySelector('.ss-enl'), open = pic.querySelector('.opx.on .open');
    if (big && open) { big.setAttribute('data-view-pic', n); big.setAttribute('aria-label', open.getAttribute('aria-label')); }
  }
  /* The pictures take the room the page has left, so the book does not scroll. */
  function fit(pic, avail) {
    var L = pic.querySelectorAll('.opx img');
    L.forEach(function (im) { im.style.display = 'none'; });
    var room = Math.max(40, Math.floor(avail - pic.offsetHeight) - 4);
    L.forEach(function (im) { im.style.display = ''; });
    for (var i = 0; i < 3; i++) {   // the lines can wrap differently once the pictures are back, so look again
      L.forEach(function (im) { im.style.maxHeight = room + 'px'; });
      var over = pic.offsetHeight - avail; if (over <= 0 || room <= 40) break;
      room = Math.max(40, room - Math.ceil(over) - 2);
    }
  }
  /* links are added to the words a moment after the page is laid out, which can make them a line longer. When that pushes the
     button off its place the picture gives way first, then a very long story is set a little closer (.snug). */
  function keep(pic, avail) {
    if (pic.ffSeen) pic.ffSeen.disconnect();
    if (!window.ResizeObserver) return;
    var over = function () { var z = pic.lastElementChild; return z && z.offsetTop + z.offsetHeight - pic.offsetTop > avail - parseFloat(getComputedStyle(pic).paddingBottom) + .5; };
    pic.ffSeen = new ResizeObserver(function () {
      var el = pic.closest('.openbook'); if (!el || !over()) return;
      var again = function () { if (!pic.querySelector('.opx')) return; el.classList.add('measuring'); fit(pic, avail); el.classList.remove('measuring'); };
      again(); if (over() && !el.classList.contains('snug')) { el.classList.add('snug'); again(); }
    });
    pic.querySelectorAll('.spill, .opx figcaption').forEach(function (n) { pic.ffSeen.observe(n); });
  }
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-opx]'); if (b) choose(b.closest('.pic'), b.getAttribute('data-opx')); });
  document.addEventListener('error', function (e) {   // a picture that does not load leaves the row; the last one is handled by the page (viewer-return-25dec)
    var g = e.target.closest && e.target.closest('.opx'), pic = g && g.closest('.pic'); if (!pic || pic.querySelectorAll('.opx').length < 2 || e.target.hasAttribute('data-ff-family')) return;   // private clippings answer for themselves (ff-family-media.js)
    var n = g.getAttribute('data-n'), t = pic.querySelector('[data-opx="' + n + '"]'); g.remove(); if (t) t.remove();
    if (pic.querySelectorAll('.opx').length < 2) pic.querySelector('.opx-row').remove();
    choose(pic, (pic.querySelector('.opx.on') || pic.querySelector('.opx')).getAttribute('data-n'));
  }, true);
  /* A book's cloth, lettering and bands on their own, for its cover (book-opening.js). */
  function look(x) { var z = spec(x, 200); return { c: z.c, k: z.k, a: z.a, f: z.f, block: z.block, band: band(z.band, z.a, 606) }; }
  window.FF_SPINES = { look: look, draw: draw, tall: tall, ready: ready, pictures: pictures, fit: fit, keep: keep };
})();
