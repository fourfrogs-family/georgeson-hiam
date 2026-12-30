/* The person whose card is open stands out on the Wheel (Halley, 30 Dec 2026). Same file in every archive;
   tools/wheel_selected_30dec.py adds it. Their slice turns gold inside a heavy dark line, edged in the colour it
   had, so the branch or pattern colour is still there. When the person sits further back than the Wheel shows, the
   slice their line runs through gets the edge only: gold always means the name on the card. */
(function () {
  if (typeof applyVisualStates !== 'function' || typeof renderChart !== 'function' || !window.d3) return;
  var GOLD = '#FFC83D', INK = '#2a1a2c';
  function texts(a) {
    var out = [];
    document.querySelectorAll('#fan-svg .wedge-label[data-ahn="' + a + '"]:not(.deeper-plus):not(.ff-twin-mark)').forEach(function (l) {
      l.classList.remove('dimmed');
      if (l.tagName.toLowerCase() === 'text') out.push(l); else out.push.apply(out, l.querySelectorAll('text'));
    });
    return out;
  }
  function paint() {
    document.querySelectorAll('#fan-svg .ff-sel').forEach(function (n) { n.remove(); });
    document.querySelectorAll('#fan-svg [data-sel-was]').forEach(function (n) { n.setAttribute('fill', n.dataset.selWas); delete n.dataset.selWas; });
    var at = state.selectedAhn, a = at && getVisibleAnchorAhn(at);
    var w = a && document.querySelector('#fan-svg path.wedge-path[data-ahn="' + a + '"]');
    if (!w) return;
    var d = d3.select(w).datum(), own = a === at, m = w.getScreenCTM(), k = m ? Math.hypot(m.a, m.b) : 1;
    // the narrow side of the slice in screen pixels: the edge thins out with it and never fills a deep slice
    var mid = (d.innerR + d.outerR) / 2, side = Math.min(d.outerR - d.innerR, (d.endAngle - d.startAngle) * mid) * k;
    var edge = Math.max(0.75, Math.min(3, side * 0.06)), full = d.endAngle - d.startAngle > 6.2;
    var g = d3.select(w.parentNode).append('g').attr('class', 'ff-sel').attr('pointer-events', 'none');
    // each layer is the slice drawn `inset` screen pixels smaller, so a neighbour's name is never covered
    function layer(inset, fill, stroke, px) {
      var i = inset / k, turn = full ? 0 : i / mid;
      g.append('path').attr('d', d3.arc()({ innerRadius: d.innerR ? d.innerR + i : 0, outerRadius: d.outerR - i, startAngle: d.startAngle + turn, endAngle: d.endAngle - turn }))
        .attr('fill', fill).attr('stroke', stroke).attr('stroke-width', px).attr('stroke-linejoin', 'round').attr('vector-effect', 'non-scaling-stroke');
    }
    var was = w.getAttribute('fill');
    layer(0, INK, '#fff', edge * 2 + 2);
    layer(0, INK, INK, edge * 1.4);
    layer(edge, was, 'none', 0);
    if (own) layer(edge * 2, GOLD, 'none', 0);
    if (own) texts(a).forEach(function (t) { t.dataset.selWas = t.getAttribute('fill') || ''; t.setAttribute('fill', INK); });
  }
  ['applyVisualStates', 'renderChart'].forEach(function (name) {
    var inner = window[name];
    window[name] = function () { var out = inner.apply(this, arguments); paint(); return out; };
  });
  paint();
})();
