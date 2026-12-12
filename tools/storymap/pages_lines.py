#!/usr/bin/env python3
"""Family lines row on the Calendar and the Family tree (Wheel), same spot as on the StoryMap (Halley, 12 Dec 2026).

Adds family-lines-data.js + family-lines.js to calendar.html and wheel.html and wires them in:
- Calendar: the row sits after Day by day / Year by year; events show only for people on the picked lines;
  the branch pills start from the branches last picked anywhere and save their changes.
- Family tree: the row sits after Colour by / Depth; people off the picked lines are dimmed (like a branch pick);
  the wheel starts on the branches last picked anywhere (unless the address names one) and saves its changes.
Idempotent. Usage: pages_lines.py <repo> <version-tag>
"""
import re, sys, os

def sub1(s, old, new, what):
    if new in s: return s
    assert s.count(old) == 1, '%s: found %d' % (what, s.count(old))
    return s.replace(old, new)

def tags(v):
    return '<script src="family-lines-data.js?v=%s"></script><script src="family-lines.js?v=%s"></script>' % (v, v)

def strip_tags(s):
    return re.sub(r'<script src="family-lines-data\.js\?v=[^"]*"></script><script src="family-lines\.js\?v=[^"]*"></script>\n?', '', s)

CAL_TAIL = '''<script id="fl-calendar">
// Family lines (12 Dec 2026): the same row as the StoryMap, after Day by day / Year by year
if (window.FFLines) {
  const _render = render;
  render = function () { _render(); FFLines.sync(state.sel.size ? [...state.sel] : []); };
  FFLines.mount({ after: document.querySelector('.bar > .seg'), branches: () => (state.sel.size ? [...state.sel] : Object.keys(BR)), onChange: () => _render() });
  _render();
}
</script>
'''

WHEEL_TAIL = '''<script id="fl-wheel">
// Family lines (12 Dec 2026): the same row as the StoryMap, after Colour by / Depth; people off the picked lines are dimmed
(function () {
  if (!window.FFLines) return;
  const Q0 = location.search;
  const cap = (b) => Object.keys(BRANCH_ROOT).find((k) => k.toLowerCase() === b);
  const shownBranches = () => (state.multiFilter.size ? [...state.multiFilter] : (branchOfRoot() ? [branchOfRoot()] : [])).map((k) => k.toLowerCase());
  function start() {
    if (typeof BRANCH_ROOT === 'undefined' || !document.querySelector('#wh-bar .tlb-row > .tlb-right')) return setTimeout(start, 150);
    const q = new URLSearchParams(Q0);
    if (!q.has('branch') && !q.has('branches') && !q.has('person') && !q.has('p')) {
      const sb = FFLines.branches().map(cap).filter(Boolean);
      if (sb.length === 1) centreWheelOn(BRANCH_ROOT[sb[0]], false);
      else if (sb.length > 1 && sb.length < Object.keys(BRANCH_ROOT).length) { state.multiFilter = new Set(sb); centreWheelOn(1, false, true); applyVisualStates(); }
    }
    const _legend = renderLegend;
    renderLegend = function () { const r = _legend.apply(this, arguments); try { FFLines.sync(shownBranches()); } catch (e) {} return r; };
    FFLines.mount({ after: document.querySelector('#wh-bar .tlb-row > .tlb-right'), branches: shownBranches, onChange: () => applyVisualStates() });
    // on a phone the bar folds behind "Search and filters": the lines stay out, under that button
    const mq = window.matchMedia('(max-width: 640px)');
    const place = () => { const box = document.getElementById('ff-lines'), tr = document.getElementById('wh-toggle-row'), a = document.querySelector('#wh-bar .tlb-row > .tlb-right');
      if (!box) return; if (mq.matches && tr) { if (box.parentElement !== tr) tr.appendChild(box); } else if (a && box.previousElementSibling !== a) a.after(box); };
    mq.addEventListener('change', place); place();
    applyVisualStates();
  }
  if (document.readyState === 'complete') setTimeout(start, 300); else window.addEventListener('load', () => setTimeout(start, 300));
})();
</script>
'''

def patch_calendar(p, v):
    s = strip_tags(open(p, encoding='utf-8').read())
    i = s.index('</head>'); s = s[:i] + tags(v) + '\n' + s[i:]
    s = sub1(s, "const shown = (e) => !state.sel.size || state.sel.has(e.b) || !e.b;",
             "const shown = (e) => (!state.sel.size || state.sel.has(e.b) || !e.b) && (!window.FFLines || FFLines.keep((e.p || []).map((x) => x[1]), e.b));   // Family lines row (12 Dec 2026)",
             'cal shown')
    anchor = "{ const q = /[?&]d=(\\d{1,2})-(\\d{1,2})/.exec(location.search);"
    restore = "if (window.FFLines) { const sb = FFLines.branches().filter((k) => BR[k]); if (sb.length) state.sel = new Set(sb); }   // the branches last picked on any page\n"
    if restore not in s:
        assert s.count(anchor) == 1, 'cal anchor'
        s = s.replace(anchor, restore + anchor)
    s = re.sub(r'<script id="fl-calendar">.*?</script>\n', '', s, flags=re.S)
    i = s.rindex('</body>'); s = s[:i] + CAL_TAIL + s[i:]
    open(p, 'w', encoding='utf-8').write(s)

def patch_wheel(p, v):
    s = strip_tags(open(p, encoding='utf-8').read())
    i = s.index('</head>'); s = s[:i] + tags(v) + '\n' + s[i:]
    s = sub1(s, "        if (state.multiFilter.size && getGen(d.ahn) >= 3 && !state.multiFilter.has(d.branch)) dimmed = true;\n",
             "        if (state.multiFilter.size && getGen(d.ahn) >= 3 && !state.multiFilter.has(d.branch)) dimmed = true;\n"
             "        // 1c. Family lines picked in the row: people off them are dimmed (12 Dec 2026)\n"
             "        if (window.FFLines && getGen(d.ahn) >= 3 && !FFLines.keep(d.person && !d.person.private ? [d.person.pid] : [], String(d.branch || '').toLowerCase())) dimmed = true;\n",
             'wheel path dim')
    s = sub1(s, "        if (state.multiFilter.size && getGen(ahn) >= 3 && !state.multiFilter.has(getBranchForSlot(ahn))) dimmed = true;\n",
             "        if (state.multiFilter.size && getGen(ahn) >= 3 && !state.multiFilter.has(getBranchForSlot(ahn))) dimmed = true;\n"
             "        if (window.FFLines && getGen(ahn) >= 3 && !FFLines.keep(ANCESTORS[ahn] && !ANCESTORS[ahn].private ? [ANCESTORS[ahn].pid] : [], String(getBranchForSlot(ahn) || '').toLowerCase())) dimmed = true;\n",
             'wheel label dim')
    s = re.sub(r'<script id="fl-wheel">.*?</script>\n', '', s, flags=re.S)
    i = s.rindex('</body>'); s = s[:i] + WHEEL_TAIL + s[i:]
    open(p, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    repo, v = sys.argv[1], sys.argv[2]
    patch_calendar(os.path.join(repo, 'calendar.html'), v)
    patch_wheel(os.path.join(repo, 'wheel.html'), v)
    print('ok', repo)
