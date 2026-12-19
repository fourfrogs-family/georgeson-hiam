#!/usr/bin/env python3
"""FQC record viewer fix (Halley 19 Dec): the picture keeps its own room (caption never covers it),
one People list (the button goes to the list in the caption), Highlight names on every record with people."""
import sys, re
MARK = 'VIEWER-FIX-19DEC'
CSS = '''<style id="viewer-fix-19dec-css">/* VIEWER-FIX-19DEC (Halley 19 Dec): the scan keeps its own room; the caption below never covers it */
#viewer:not(.np) .viewer-frame .zoom-box { height:auto; }
@media (min-width:641px) { #viewer:not(.np) .viewer-frame { max-height:calc(92vh - 300px); min-height:200px; } }
#v-caption .pc-who.vf-flash { background:rgba(250,214,46,.28); border-radius:4px; transition:background .8s; }
#v-caption mark { background:#fbe36a; color:inherit; padding:0 .08em; border-radius:2px; }
</style>
'''
JS = r'''  /* VIEWER-FIX-19DEC (Halley 19 Dec, "highlighter not an option"; one list of people): every record with people offers
     Highlight names (the names in the caption are marked, and on the scan too where the page has marked names), and the
     People button goes to the list already in the caption instead of opening a second one. */
  function vfUnmark(root) { root.querySelectorAll('mark').forEach(function (m) { var p = m.parentNode; p.replaceChild(document.createTextNode(m.textContent), m); p.normalize(); }); }
  function vfCaption() {
    var d = viewer.list[viewer.pos], cap = document.getElementById('v-caption'); if (!d || d.np) return;
    vfUnmark(cap); if (pd.hl && d.hlx && d.names && d.names.length) vfMark(cap, d.names);
  }
  function vfMark(root, names) {   // like pdMark, but a name ending in a letter such as á or ý still counts as a whole word
    var alt = names.map(function (n) { return n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|');
    var re = new RegExp('(?<![\\p{L}\\p{M}])(' + alt + ')(?![\\p{L}\\p{M}])', 'giu'), one = new RegExp(re.source, 'iu');
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), list = [], n;
    while ((n = w.nextNode())) if (one.test(n.nodeValue) && !n.parentNode.closest('mark')) list.push(n);
    list.forEach(function (t) { re.lastIndex = 0; var s = document.createElement('span'); s.innerHTML = esc(t.nodeValue).replace(re, '<mark>$1</mark>'); t.parentNode.replaceChild(s, t); });
  }
  var vfShowBase = showInViewer;
  showInViewer = function () {
    vfShowBase();
    var d = viewer.list[viewer.pos]; if (!d || d.np) return;
    if (d.pp && d.pp.length && !d.hlx) { if (!d.names) d.names = pdNames({ who: d.pp }); d.hlx = true; if (!d.bx) d.bx = []; }
    VHL.hidden = !d.hlx; VHL.disabled = false; VHL.setAttribute('aria-pressed', String(!!(d.hlx && pd.hl)));
    vfCaption();
  };
  VHL.addEventListener('click', vfCaption);
  var vfPanelBase = showPanel;
  showPanel = function (k) {
    var d = viewer.list[viewer.pos], cap = document.getElementById('v-caption'), w = cap && cap.querySelector('.pc-who');
    if (k === 'ppl' && w && d && !d.np) {
      if (viewer.open) vfPanelBase(viewer.open);   // close Source or Transcript, so the list is in view
      cap.scrollTop += w.getBoundingClientRect().top - cap.getBoundingClientRect().top - 4;
      var a = w.querySelector('a'); (a || cap).focus({ preventScroll: true });
      w.classList.add('vf-flash'); setTimeout(function () { w.classList.remove('vf-flash'); }, 1200);
      return;
    }
    vfPanelBase(k);
  };
  /* /VIEWER-FIX-19DEC */
'''
ANCHOR = '  /* <!-- /PAPERS-DAILY-15DEC --> */\n'
def main(path, check=False):
    s = open(path, encoding='utf-8').read(); o = s
    if MARK not in s:
        assert s.count(ANCHOR) == 1, 'anchor'
        s = s.replace(ANCHOR, ANCHOR.replace('\n', '\n\n') + JS, 1)
        assert s.count('</head>') == 1
        s = s.replace('</head>', CSS + '</head>', 1)
    if check: print(path, 'OK' if s == o else 'would change'); return s == o
    if s != o: open(path, 'w', encoding='utf-8').write(s); print(path, 'updated')
    else: print(path, 'unchanged')
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--check']
    for p in a: main(p, '--check' in sys.argv)
