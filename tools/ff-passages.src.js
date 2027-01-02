/* FFPassages: the one place every viewer asks what to highlight.
   passage(src) -> { b, q, who } or null; boxes(src) -> [[x, y, w, h], ...]; quotes(src) -> [[start, end], ...];
   mark(root, quotes) marks those words in typed text, and clears older marks first. */
(function () {
  var P = window.FF_HL_PASS, B = window.FF_HL_BOXES;
  function keys(s) {   // web copies swap .png for .jpg
    s = String(s || ''); if (s.slice(0, 5) === 'head:') return [s];
    s = s.split('?')[0].split('#')[0]; s = s.slice(s.lastIndexOf('/') + 1);
    var stem = s.replace(/\.[a-z0-9]+$/i, '');
    return [s].concat(['.jpg', '.png', '.jpeg', '.webp'].map(function (e) { return stem + e; }));
  }
  function find(M, s) { var k = keys(s); for (var i = 0; i < k.length; i++) if (Object.prototype.hasOwnProperty.call(M, k[i])) return M[k[i]]; return null; }
  function passage(s) { return find(P, s); }
  function boxes(s) { var p = passage(s), b = find(B, s); return p && p.b ? p.b : b ? [b] : []; }
  function quotes(s) { var p = passage(s); return p && p.q || []; }
  function clear(root) { [].slice.call(root.querySelectorAll('mark.ff-pass')).forEach(function (m) { var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); p.removeChild(m); p.normalize(); }); }
  function mark(root, q) {
    var key = JSON.stringify(q || []), one = root.firstElementChild;
    if (root._ffKey === key && root._ffOne === one) return;   // already marked; a scroll or a resize asks again
    clear(root); root._ffKey = key; root._ffOne = one;
    [].slice.call(root.querySelectorAll('p, dd, li')).forEach(function (el) {
      q.forEach(function (w) {
        var t = el.textContent, a = t.indexOf(w[0]), z = a < 0 ? -1 : t.indexOf(w[1], a); if (z < 0) return;
        z += w[1].length; if (/[.,;:!?)\u201d"]/.test(t.charAt(z))) z++;
        var walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), at = 0, list = [], x;
        while ((x = walk.nextNode())) { var e = at + x.nodeValue.length; if (e > a && at < z) list.push([x, Math.max(0, a - at), Math.min(x.nodeValue.length, z - at)]); at = e; }
        list.forEach(function (c) { var r = document.createRange(), m = document.createElement('mark'); m.className = 'ff-pass'; r.setStart(c[0], c[1]); r.setEnd(c[0], c[2]); r.surroundContents(m); });
      });
    });
  }
  var css = document.createElement('style');
  css.textContent = 'mark.ff-pass{background:#fbe36a;color:inherit;padding:0;border-radius:0;-webkit-box-decoration-break:clone;box-decoration-break:clone}';
  document.head.appendChild(css);
  window.FFPassages = { passage: passage, boxes: boxes, quotes: quotes, mark: mark, clear: clear };
  var T = window.FF_PAPER_TEXT = window.FF_PAPER_TEXT || { texts: {}, boxes: {} }; T.boxes = T.boxes || {};   // the viewers that read FF_PAPER_TEXT.boxes get the same answer
  Object.keys(T.boxes).forEach(function (k) { T.boxes[k] = boxes(k); });
  [P, B].forEach(function (M) { for (var k in M) if (k.slice(0, 5) !== 'head:') keys(k).forEach(function (j) { T.boxes[j] = boxes(k); }); });
})();
