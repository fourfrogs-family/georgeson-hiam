#!/usr/bin/env python3
"""Family lines row on Places, Discoveries, Across the ocean and Mysteries (Halley, 12 Dec 2026):
"this should stay in the same spot on each page in the same fixed spot and should carry over from page to page".

Same shared family-lines.js + family-lines-data.js as the Calendar and Family tree (pages_lines.py), same keys.
- Places: row after "All places"; the list keeps places where someone on the picked lines has an event; a place's
  page shows only their events. Branch pills start from the branches last picked anywhere and save their changes.
- Discoveries: row after the Discoveries page switch; Numbers and the fun facts count only people on the picked lines.
- Across the ocean: row after the page switch; only crossings made by people on the picked lines.
- Mysteries (example archive only): row in a bar under the header; only questions about people on the picked lines.
Idempotent. Usage: pages_lines2.py <repo> <version-tag>
"""
import re, sys, os

def sub1(s, old, new, what):
    if new in s: return s
    assert s.count(old) == 1, '%s: found %d' % (what, s.count(old))
    return s.replace(old, new)

def tags(v):
    return '<script src="family-lines-data.js?v=%s"></script><script src="family-lines.js?v=%s"></script>' % (v, v)

def head_tags(s, v):
    pat = r'<script src="family-lines-data\.js\?v=[^"]*"></script><script src="family-lines\.js\?v=[^"]*"></script>'
    if re.search(pat, s): return re.sub(pat, tags(v), s)
    i = s.index('</head>'); return s[:i] + tags(v) + '\n' + s[i:]

def tail(s, sid, body):
    s = re.sub(r'<script id="%s">.*?</script>\n' % sid, '', s, flags=re.S)
    i = s.rindex('</body>'); return s[:i] + '<script id="%s">\n%s</script>\n' % (sid, body) + s[i:]

def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)


# On a phone the Discoveries page switch moves up into the header (owner, 3 Dec 2026, C4). The lines row stays where
# it is on every other page: under the header and the five section tabs, before the page itself.
PHONE_PLACE = ("  (function () { var host = null; function place() { var box = document.getElementById('ff-lines'), sw = document.getElementById('switch'), head = document.querySelector('header.top'); if (!box || !sw || !head) return;\n"
  "    if (window.innerWidth < 900) { if (!host) { host = document.createElement('div'); host.id = 'fl-host'; } if (host.previousElementSibling !== head) head.after(host); if (box.parentNode !== host) host.appendChild(box); }\n"
  "    else { if (host && host.parentNode) host.remove(); if (box.previousElementSibling !== sw) sw.after(box); } }\n"
  "    if (window.FFLines) { place(); window.addEventListener('resize', place); } })();   // phone: under the header, as on every other page\n")
HOST_CSS = "#fl-host{display:flex;padding:8px 16px;border-bottom:1px solid var(--hair,#e4dccf)}#fl-host>#ff-lines{flex:1 1 0;min-width:0}"
def host_css(s):
    if '#fl-host{' in s: return s
    i = s.index('</head>'); return s[:i] + '<style id="fl-host-css">' + HOST_CSS + '</style>\n' + s[i:]

# ---------- Places ----------
PL_TAIL = '''// Family lines (12 Dec 2026): the same row as every other page, after "All places"
if (window.FFLines) {
  const _render = render;
  render = function () { _render(); FFLines.sync(state.sel.size ? [...state.sel] : []); };
  FFLines.mount({ after: document.getElementById('all-places'), branches: () => (state.sel.size ? [...state.sel] : Object.keys(BR)), onChange: () => _render() });
  _render();
}
'''
def patch_places(p, v):
    s = head_tags(rd(p), v)
    s = sub1(s, "const shown = (b) => !state.sel.size || !b || state.sel.has(b);",
             "const shown = (b) => !state.sel.size || !b || state.sel.has(b);\n"
             "// Family lines row (12 Dec 2026): an event shows only when someone in it is on the picked lines\n"
             "const onLines = (e) => !window.FFLines || FFLines.keep((e.p || []).map((x) => x[1]), e.b);\n"
             "if (window.FFLines) { const sb = FFLines.branches().filter((k) => BR[k]); if (sb.length) state.sel = new Set(sb); }   // the branches last picked on any page",
             'places shown')
    s = sub1(s, "let list = Object.entries(PLACES).filter(([id, p]) => (!state.sel.size || p.br.some((b) => state.sel.has(b))));",
             "let list = Object.entries(PLACES).filter(([id, p]) => (!state.sel.size || p.br.some((b) => state.sel.has(b))) && (!window.FFLines || !FFLines.active().length || p.ev.some((e) => shown(e.b) && onLines(e))));",
             'places index')
    s = sub1(s, "<span class=\"c\">${p.ev.length ? count(p.ev.length, 'event', 'events') : picWords(p.docs)}",
             "<span class=\"c\">${((n) => n ? count(n, 'event', 'events') : picWords(p.docs))(window.FFLines && FFLines.active().length ? p.ev.filter((e) => shown(e.b) && onLines(e)).length : p.ev.length)}", 'places count')
    s = sub1(s, "const evs = p.ev.filter((e) => shown(e.b));", "const evs = p.ev.filter((e) => shown(e.b) && onLines(e));", 'places evs')
    wr(p, tail(s, 'fl-places', PL_TAIL))

# ---------- Discoveries ----------
DISC_MOUNT = '''  // Family lines (12 Dec 2026): the same row as every other page, after the Discoveries page switch
  if (window.FFLines) FFLines.mount({ after: document.getElementById('switch'), branches: function () { return isAll() ? [] : SEL(); },
    onChange: function () { state.factFor = null; renderPills(); if (VIEWS[state.view]) VIEWS[state.view][1](); else renderFact(); } });
''' + PHONE_PLACE
def patch_discoveries(p, v):
    s = head_tags(rd(p), v)
    s = sub1(s, "  function pick() { return isAll() ? PEOPLE : PEOPLE.filter(function (p) { return has(p.br); }); }",
             "  function pick() { var P = isAll() ? PEOPLE : PEOPLE.filter(function (p) { return has(p.br); });\n"
             "    return window.FFLines ? P.filter(function (p) { return FFLines.keep([p.id], p.br); }) : P; }   // and only people on the picked family lines (12 Dec 2026)",
             'disc pick')
    s = sub1(s, "    document.getElementById('pills').innerHTML = h;\n",
             "    document.getElementById('pills').innerHTML = h;\n    if (window.FFLines) FFLines.sync(isAll() ? [] : SEL());   // remember the branches for the other pages\n",
             'disc pills')
    s = sub1(s, "    state.branch = 'all'; (b || '').split(',').forEach(function (k) { if (BRNAME[k]) toggleBranch(k); });\n",
             "    state.branch = 'all'; (b || '').split(',').forEach(function (k) { if (BRNAME[k]) toggleBranch(k); });\n"
             "    if (!b && window.FFLines) FFLines.branches().forEach(function (k) { if (BRNAME[k]) toggleBranch(k); });   // the branches last picked on any page\n",
             'disc read')
    s = sub1(s, "\n  read();\n", "\n" + DISC_MOUNT + "  read();\n", 'disc mount')
    wr(p, host_css(s))

# ---------- Across the ocean ----------
def patch_across(p, v):
    s = head_tags(rd(p), v)
    s = sub1(s, "      theory: theory, pts: c.path,", "      pids: (c.ppl || []).slice(), theory: theory, pts: c.path,", 'across pids')
    old_q = "  var q = new URLSearchParams(location.search); (q.get('branch') || '').split(',').forEach(function (k) { if (G[k]) sel.push(k); });\n"
    s = sub1(s, old_q, old_q + "  if (!q.get('branch') && window.FFLines) FFLines.branches().forEach(function (k) { if (G[k] && sel.indexOf(k) < 0) sel.push(k); });   // the branches last picked on any page\n", 'across q')
    # the engine filters by group; a crossing off the picked lines gets no group, so no branch list shows it
    old_f = "  window.JM_READY = function (jm) { if (sel.length) jm.filter(sel.slice()); };\n"
    new_f = ("  function lines() { (window.JM_DATA.journeys || []).forEach(function (j) { j.groups = !window.FFLines || FFLines.keep(j.pids, j.group) ? [j.group] : []; }); }\n"
             "  function apply(jm) { lines(); jm.filter(sel.length ? sel.slice() : Object.keys(G)); }\n"
             "  window.JM_READY = function (jm) { apply(jm); };\n")
    s = sub1(s, old_f, new_f, 'across ready')
    s = sub1(s, "      render(); if (window.JM) window.JM.filter(sel.slice());\n", "      render(); if (window.JM) apply(window.JM);\n", 'across click')
    old_r = "    box.innerHTML = h;\n    box.querySelectorAll('.pill').forEach(function (b) { b.addEventListener('click', function () {\n      var k = b.dataset.b;\n      if (!k) sel = []; else if (sel.indexOf(k) >= 0)"
    s = sub1(s, old_r, old_r.replace("    box.innerHTML = h;\n", "    box.innerHTML = h;\n    if (window.FFLines) FFLines.sync(sel.slice());   // remember the branches for the other pages\n"), 'across sync')
    old_e = "  window.JM_READY = function (jm) { apply(jm); };\n  render();\n"
    s = sub1(s, old_e, old_e + "  // Family lines (12 Dec 2026): the same row as every other page, after the page switch\n"
             "  if (window.FFLines) FFLines.mount({ after: document.getElementById('switch'), branches: function () { return sel.length ? sel.slice() : Object.keys(G); }, onChange: function () { if (window.JM) apply(window.JM); } });\n" + PHONE_PLACE, 'across mount')
    wr(p, host_css(s))

# ---------- Mysteries ----------
def patch_mysteries(p, v):
    s = rd(p)
    # bar spacing matches the page's column
    if '.fl-bar{' not in s: s = sub1(s, "</style>\n</head>", ".fl-bar{max-width:60rem;margin:0 auto;padding:8px 24px 0;display:flex;box-sizing:border-box}@media (max-width:640px){.fl-bar{padding:8px 16px 0}}\n</style>\n</head>", 'my css')
    s = head_tags(s, v)
    s = sub1(s, "</header>\n<main class=\"my-wrap\" id=\"main\">",
             "</header>\n<div class=\"bar fl-bar\" id=\"my-bar\"></div>\n<main class=\"my-wrap\" id=\"main\">", 'my bar')
    s = sub1(s, "var on = !sel.size || sel.has(li.dataset.b); li.hidden = !on;",
             "var on = (!sel.size || sel.has(li.dataset.b)) && onLines(li); li.hidden = !on;", 'my filter')
    s = sub1(s, "  var sel = new Set();\n",
             "  var sel = new Set();\n"
             "  // Family lines row (12 Dec 2026): a question shows when someone it names is on the picked lines; an opened question always shows\n"
             "  function onLines(li) { if (!window.FFLines) return true; var d = li.querySelector('details'); if (d && location.hash && d.id === decodeURIComponent(location.hash.slice(1))) return true;\n"
             "    var ids = Array.prototype.map.call(li.querySelectorAll('a[href*=\"person=\"]'), function (a) { return (/person=(P\\d+)/i.exec(a.getAttribute('href')) || [])[1]; }).filter(Boolean);\n"
             "    return FFLines.keep(ids, li.dataset.b); }\n"
             "  if (window.FFLines) FFLines.branches().forEach(function (k) { if (BR[k]) sel.add(k); });   // the branches last picked on any page\n",
             'my sel')
    s = sub1(s, "    document.getElementById('my-none').hidden = shown > 0;\n",
             "    var none = document.getElementById('my-none'); none.hidden = shown > 0;\n"
             "    if (!none.dataset.t) none.dataset.t = none.textContent; none.textContent = window.FFLines && FFLines.active().length ? 'No open questions about the family lines picked.' : none.dataset.t;\n", 'my none')
    s = sub1(s, "    var box = document.getElementById('pills'); box.innerHTML = h;\n",
             "    var box = document.getElementById('pills'); box.innerHTML = h;\n    if (window.FFLines) FFLines.sync(Array.from(sel));   // remember the branches for the other pages\n", 'my sync')
    s = sub1(s, "  if (q && BR[q.toLowerCase()]) sel.add(q.toLowerCase());\n",
             "  if (q && BR[q.toLowerCase()]) sel = new Set([q.toLowerCase()]);\n"
             "  if (window.FFLines) { FFLines.mount({ into: document.getElementById('my-bar'), branches: function () { return sel.size ? Array.from(sel) : Object.keys(BR); }, onChange: filter }); filter(); }\n", 'my mount')
    wr(p, s)

if __name__ == '__main__':
    repo, v = sys.argv[1], sys.argv[2]
    j = lambda n: os.path.join(repo, n)
    patch_places(j('places.html'), v)
    patch_discoveries(j('discoveries.html'), v)
    if os.path.exists(j('across.html')): patch_across(j('across.html'), v)
    if os.path.exists(j('mysteries.html')): patch_mysteries(j('mysteries.html'), v)
    print('ok', repo)
