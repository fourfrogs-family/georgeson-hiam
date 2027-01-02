/* How a book opens on the Bookshelf, and goes back (Halley, 2 Jan 2027: "Your book, opened quickly"). The same file in every archive.
   The spine you picked comes off the shelf and turns to show its own cover, the cover opens, and one marbled page turns onto the story.
   Closing plays the same thing backwards, faster, into the gap the book left. discoveries.html decides which book and when.
   The page itself is never moved: everything here is drawn over it and taken away at the end. */
(function () {
  var FLY = 400, END = 1100, BACK = 2.4, run = null;   // ms to the closed cover; ms until the story is clear; how much faster it goes back

  function can() { return !!(Element.prototype.animate && !window.matchMedia('(prefers-reduced-motion: reduce)').matches); }
  /* The book's cloth, lettering and bands. Spines drawn by bookshelf-spines.js say so themselves; the example archive's are read off the spine. */
  function look(btn, x) {
    if (window.FF_SPINES && FF_SPINES.look) return FF_SPINES.look(x);
    var s = getComputedStyle(btn), g = s.getPropertyValue('--gilt').trim() || '#E6CB7C';
    return { c: s.backgroundColor, k: s.color, a: g, f: 1, block: false, band: '<svg><rect y="0" width="100%" height="2" fill="' + g + '"/><rect y="5" width="100%" height="2" fill="' + g + '"/></svg>' };
  }
  function dress(el, btn, x) {
    el.bko = look(btn, x); el.bko.x = x; el.style.setProperty('--cv', el.bko.c);
    bar(el); ['load', 'error'].forEach(function (k) { el.addEventListener(k, function () { bar(el); }, true); }); if (document.fonts) document.fonts.ready.then(function () { bar(el); });
  }
  /* On a narrow window a page can fit without its scrollbar and not fit with it. Left alone, the browser settles on either one, depending
     on what loaded first, and the same book's words and buttons sit in two places. So a page that fits without its scrollbar never has one. */
  function bar(el) {
    if (!el.isConnected) return;
    if (window.innerWidth > 640) { el.style.overflowY = ''; return; }
    el.style.overflowY = 'hidden'; var over = el.scrollHeight > el.clientHeight;
    el.style.overflowY = over ? 'scroll' : '';
  }
  window.addEventListener('resize', function () { var el = document.querySelector('#bookstage > .openbook'); if (el && el.bko) bar(el); });
  function div(cls, css) { var d = document.createElement('div'); d.className = cls; d.style.cssText = css || ''; return d; }

  /* When a turn that runs from 'from' to 'to' on this easing curve is half done, which is when the page stands on edge. */
  function edge(c, from, to) { var lo = 0, hi = 1, m, i; function b(u, p, q) { return 3 * u * (1 - u) * (1 - u) * p + 3 * u * u * (1 - u) * q + u * u * u; } for (i = 0; i < 24; i++) { m = (lo + hi) / 2; if (b(m, c[1], c[3]) < .5) lo = m; else hi = m; } return from + (to - from) * b(lo, c[0], c[2]); }

  /* Each face (spine, cover, its marbled inside, both sides of the page) is its own flat sheet hung on the hinge, never nested in
     3D, which browsers draw differently. A sheet that faces away is hidden twice, so no page ever shows in mirror writing: by the
     browser (backface-visibility), which holds on a busy device, and by the clock as it stands on edge, for browsers without that. */
  function scene(stage, el, btn) {
    var L = el.bko, x = L.x, phone = window.innerWidth <= 640, O = phone ? 0 : 10, e = el.getBoundingClientRect(), W = phone ? e.width : e.width / 2, hx = phone ? e.left : e.left + W, H = e.height + 2 * O;
    var anims = [], own = getComputedStyle(el), pb = div('bko');
    pb.setAttribute('aria-hidden', 'true'); pb.style.perspectiveOrigin = hx + 'px ' + (e.top + e.height / 2) + 'px';
    [['--marble', own.getPropertyValue('--marble')], ['--c', L.c], ['--k', L.k], ['--a', L.a]].forEach(function (v) { pb.style.setProperty(v[0], v[1]); });
    // every part shares one clock that ends at END, so the whole scene can also be played backwards
    function add(n, frames, from, to, ease, fill) { var a = n.animate(frames, { delay: from, duration: to - from, endDelay: END - to, easing: ease || 'linear', fill: fill || 'both' }); a.pause(); anims.push(a); }
    function shown(n, from, to) { add(n, [[0, from === 0], [from / END, true], [to / END, to >= END], [1, to >= END]].map(function (f) { return { offset: f[0], visibility: f[1] ? 'visible' : 'hidden', easing: 'step-end' }; }), 0, END); }
    function sheet(cls, left, wide, over) { var n = div(cls, 'left:' + (left ? hx - wide : hx) + 'px;transform-origin:' + (left ? '100%' : '0') + ' 50%;top:' + (e.top - over) + 'px;width:' + wide + 'px;height:' + (e.height + 2 * over) + 'px'); pb.appendChild(n); return n; }

    // the spine, exactly as it stands (or lies) on the shelf
    var r = btn.isConnected ? btn.getBoundingClientRect() : { left: hx, top: e.top, width: 0, height: 0 }, flat = btn.classList.contains('spn-flat'), real = (flat || btn.matches('.spine-bk, .book')) && r.height > 0;
    var sh = flat ? r.width : r.height, sw = flat ? r.height : r.width, s = real ? sh / H : .12, z = flat ? -90 : 0;
    var cx = Math.max(-r.width, Math.min(window.innerWidth + r.width, r.left + (real ? r.width / 2 : 40))), cy = Math.max(-r.height, Math.min(window.innerHeight + r.height, r.top + r.height / 2));
    var tx = cx - hx + (real && !flat ? sw / 2 : 0), ty = cy - (e.top + e.height / 2) - (flat ? sw / 2 : 0);
    function fly(n, turn) {   // turn: how this face stands to the spine
      function at(x, y, zz, k, yy) { return 'translate(' + x + 'px,' + y + 'px) rotateZ(' + zz + 'deg) scale(' + k + ') rotateY(' + (yy + turn) + 'deg)'; }
      add(n, [{ transform: at(tx, ty, z, s, real ? 0 : -90), easing: 'cubic-bezier(.3,.6,.4,1)' }, { transform: at(tx * .55, ty * .6 - 10, z * .35, s + (1 - s) * .42, real ? -22 : -90), offset: .38, easing: 'cubic-bezier(.3,.3,.3,1)' }, { transform: at(0, 0, 0, 1, -90) }], 0, FLY);
    }
    if (real) {
      var sp = sheet('bko-sp', true, sw / s, O), copy = document.createElement('span');
      copy.className = btn.className.replace(/\bout\b/, ''); copy.style.cssText = btn.style.cssText; copy.style.width = r.width + 'px'; copy.style.height = r.height + 'px';
      if (btn.hasAttribute('data-b')) copy.setAttribute('data-b', btn.getAttribute('data-b'));
      copy.innerHTML = btn.innerHTML.replace(/spb(\d)/g, 'spc$1');
      copy.style.transform = 'scale(' + 1 / s + ')' + (flat ? ' translateX(' + sw + 'px) rotate(90deg)' : '');
      sp.appendChild(copy); fly(sp, 0); shown(sp, 0, FLY);
    }

    // the cover: the same cloth, bands and lettering as the spine, with marbled paper inside
    var front = sheet('bko-f' + (L.block ? ' bko-block' : ''), false, W + O, O), t = div('bko-t bko-f' + L.f), b = div('bko-band');
    b.innerHTML = L.band.replace(/spb(\d)/g, 'spd$1'); t.textContent = x.t; t.style.fontSize = Math.round((phone ? 40 : 54) * (x.t.length > 34 ? .72 : x.t.length > 22 ? .86 : 1)) + 'px';
    front.appendChild(b); front.appendChild(t);
    if (x.y) { var y = div('bko-y'); y.textContent = x.y; front.appendChild(y); }
    fly(front, 90);
    function turn(f, k, curve, from, to) {   // f goes over, and k is its other side
      var ease = 'cubic-bezier(' + curve + ')';
      add(f, [{ transform: 'rotateY(0deg)' }, { transform: 'rotateY(-180deg)' }], from, to, ease, 'forwards'); add(k, [{ transform: 'rotateY(180deg)' }, { transform: 'rotateY(0deg)' }], from, to, ease);
      var m = edge(curve, from, to); shown(k, m - 15, END); return m + 15;   // both for a moment on edge, so there is never a gap
    }
    var inside = sheet('bko-in', true, W + O, O); shown(front, 0, turn(front, inside, [.45, .05, .35, 1], FLY + 30, FLY + 570));

    // one marbled page: on a computer the story's left-hand page is on its back
    var face = sheet('bko-pf', false, W, 0), back = sheet('bko-pb', true, W, 0); shown(face, FLY, turn(face, back, [.4, .1, .35, 1], FLY + 170, END));
    if (phone) { add(back, [{ opacity: 1 }, { opacity: 0 }], 830, 990); add(inside, [{ opacity: 1 }, { opacity: 0 }], 750, 910); }
    function page() {   // copied as late as possible, so a picture that has just arrived has already set the page
      if (phone || back.firstChild || !el.isConnected) return;
      var q = el.cloneNode(true); q.removeAttribute('id'); q.querySelectorAll('[id]').forEach(function (n) { n.removeAttribute('id'); }); q.inert = true;
      q.style.cssText += ';width:' + e.width + 'px;height:' + e.height + 'px'; back.appendChild(q); q.scrollTop = el.scrollTop;
    }
    // the real book waits under the cover: its right half first, all of it at the end
    add(el, [{ opacity: 0 }, { opacity: 1 }], FLY - 1, FLY);
    if (!phone) add(el, [{ clipPath: 'inset(-40px -40px -80px 50%)' }, { clipPath: 'inset(-40px -40px -80px 50%)', offset: .999 }, { clipPath: 'inset(-40px -40px -80px -40px)' }], 0, END);
    var dark = getComputedStyle(stage).backgroundColor; add(stage, [{ backgroundColor: 'rgba(0,0,0,0)' }, { backgroundColor: dark }], 0, 300);
    stage.appendChild(pb);
    return { anims: anims, pb: pb, page: page };
  }
  function stop() { if (!run) return; var r = run; run = null; clearTimeout(r.timer); clearTimeout(r.end); r.anims.forEach(function (a) { a.onfinish = null; a.cancel(); }); r.pb.remove(); }
  function play(r, rate, done) {
    run = r;
    r.anims.forEach(function (a) { a.playbackRate = rate; a.currentTime = rate < 0 ? END : 0; a.play(); });
    function over() { if (run !== r) return; if (done) done(); stop(); }
    r.anims[0].onfinish = over; r.end = setTimeout(over, END / Math.abs(rate) + 300);   // the clock is the spare: a browser that never says "finished" still gives the book back
  }
  function open(stage, el, btn) { stop(); var r = scene(stage, el, btn); play(r, 1); r.timer = setTimeout(r.page, FLY + 60); }
  /* done() takes the book and the dark away; it runs before the last drawing goes, so the shelf never blinks. */
  function close(stage, el, btn, done) { stop(); var r = scene(stage, el, btn); r.page(); play(r, -BACK, done); }
  window.FF_BOOK = { can: can, dress: dress, open: open, close: close, stop: stop };
})();
