"""All-branches StoryMap: Family lines chips pick lines, and lines from different families combine
(Halley, 12 Dec 2026: "how do i view the brandt and penrose lines?").

In the all-branches view each Family lines chip is a toggle (aria-pressed). With none picked the map shows each
branch's own path, as before. With some picked the map, the play years, the crossings list, the counts and the
"Everyone" dots follow just those lines, each in its line colour and labelled with the line's name. "All lines"
clears the picks. A path or a label still opens that branch's own map.
Shared code: the same patch runs on all three archives. Safe to run twice.
Usage: python3 -I ovlines.py storymap.html
"""
import re
import sys

PATH = sys.argv[1]
s = open(PATH, encoding='utf-8').read()
if 'function ovLineKeys()' in s:
    print('already patched', PATH); sys.exit(0)

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:90], n)
    s = s.replace(old, new)

# 1. picked lines and their chains
rep("    function ovSelChains() { return ovChains().filter((c) => ovList().includes(c.b)); }\n",
    """    function ovSelChains() { const lk = ovLineKeys(); if (!lk.length) return ovChains().filter((c) => ovList().includes(c.b)); return lk.map((k, i) => ovLineChain(k, i)).filter(Boolean); }
    // Family lines picked in the all-branches view (founder, 12 Dec 2026): "branch|line" keys, from any of the picked branches
    function ovLineKeys() { const l = ovList(); return OV.lines ? [...OV.lines].filter((k) => l.includes(k.split('|')[0])) : []; }
    function ovLineLabel(k) { const [b, key] = k.split('|'); return ((BRANCH_META[b].lineFilters.find((f) => f.key === key) || {}).label) || key; }
    function ovLineOn(b, text) { const lk = ovLineKeys(); return !lk.length || lk.some((k) => k.split('|')[0] === b && matchesLineFilter(text, k.split('|')[1])); }
    function ovLineChain(k, i) {
      const [b, key] = k.split('|');
      const route = (ROUTES[k] || []).filter((st) => ALL_ERAS[st.g] && Number.isFinite(ALL_ERAS[st.g].lat));
      if (!route.length) return null;
      const groups = [], grp = [];
      route.forEach((st) => {
        const e = ALL_ERAS[st.g], g = groups[groups.length - 1];
        if (g && haversineKm(g.lat, g.lng, e.lat, e.lng) < OV_LOCAL_KM) g.members.push(st);
        else groups.push({ lat: e.lat, lng: e.lng, y: st.y, members: [st] });
        grp.push(groups.length - 1);
      });
      const hops = routeChainOne(b, key).filter((h, n) => route[n + 1] && grp[n] !== grp[n + 1]);
      return { b, i, route, groups, hops, key, label: ovLineLabel(k), col: lineTintsFor(b)[key] || BRANCH_META[b].color };
    }
""")
rep("    function ovStops() { const l = ovList(); return OV.stops.filter((e) => l.includes(e.branch)); }",
    "    function ovStops() { const l = ovList(); return OV.stops.filter((e) => l.includes(e.branch) && ovLineOn(e.branch, e.lines)); }")
rep("    function ovWaves() { const l = ovList(); return OV_WAVES.map((w, n) => ({ w, n })).filter((x) => l.includes(x.w.b)); }",
    "    function ovWaves() { const l = ovList(); return OV_WAVES.map((w, n) => ({ w, n })).filter((x) => l.includes(x.w.b) && ovLineOn(x.w.b, x.w.who)); }")

# 2. drawing: line colour and line name
rep("        const col = BRANCH_META[c.b].color;\n        const reached = c.groups.filter((g) => g.y <= year);",
    "        const col = c.col || BRANCH_META[c.b].color;\n        const reached = c.groups.filter((g) => g.y <= year);")
rep(".bindTooltip(`${ovName(c.b)}: ${ovShort(e.loc)}, ${e.era}`, { direction: 'top', offset: [0, -6] })\n            .on('click', () => ovOpenBranch(c.b))",
    ".bindTooltip(`${c.label || ovName(c.b)}: ${ovShort(e.loc)}, ${e.era}`, { direction: 'top', offset: [0, -6] })\n            .on('click', () => ovOpenBranch(c.b))")
if "const text = `${ovName(h.c.b)} \\u00b7 ${ovShort(h.e.loc)}`;" in s:
    rep("const text = `${ovName(h.c.b)} \\u00b7 ${ovShort(h.e.loc)}`;", "const text = `${h.c.label || ovName(h.c.b)} \\u00b7 ${ovShort(h.e.loc)}`;")
m = re.search(r"        const html = `<span style=\"display:inline-block;transform:translate.*?</span>`;\n", s)
assert m
line = m.group(0).replace('font:600 11.5px Inter', 'font:600 15px Inter').replace('color:${inkOn(BRANCH_META[h.c.b].color)};', 'color:#fff;').replace('color:#fff;background:${BRANCH_META[h.c.b].color}', 'color:${readableOn(h.c.col || BRANCH_META[h.c.b].color)};background:${BRANCH_META[h.c.b].color}').replace('BRANCH_META[h.c.b].color', '(h.c.col || BRANCH_META[h.c.b].color)').replace('${ovName(h.c.b)} &middot;', '${escAttr(h.c.label || ovName(h.c.b))} &middot;')
s = s[:m.start()] + line + s[m.end():]

# 2b. one look (founder, 12 Dec 2026): the "Open the X branch" button in a dot's card is the same readable size everywhere
s = s.replace("color:#fff;font:600 12px Inter,system-ui,sans-serif;cursor:pointer\">Open the ${ovName(e.branch)} branch", "color:${readableOn(col)};font:600 15px Inter,system-ui,sans-serif;min-height:44px;cursor:pointer\">Open the ${ovName(e.branch)} branch")

# 3. counts and people follow the picked lines
rep("      if (state.overview) return ovList().reduce((n, b) => { const seen = new Set(); BRANCH_META[b].lineFilters.forEach((f) => ((LINE_PEOPLE[b + '|' + f.key] || {}).a || []).forEach((x) => seen.add(x))); return n + seen.size; }, 0);",
    "      if (state.overview) { const lk = ovLineKeys(); return ovList().reduce((n, b) => { const seen = new Set(); BRANCH_META[b].lineFilters.filter((f) => !lk.length || lk.includes(b + '|' + f.key)).forEach((f) => ((LINE_PEOPLE[b + '|' + f.key] || {}).a || []).forEach((x) => seen.add(x))); return n + seen.size; }, 0); }")
rep("      if (state.overview) { const fams = ovList(); DOCS.forEach((d, i) => { if (!d.x && fams.some((b) => d.b.includes(b))) out.push(i); }); return out.sort((a, b) => (DOCS[a].y || 9999) - (DOCS[b].y || 9999) || a - b); }",
    "      if (state.overview) { const fams = ovList(), lk = ovLineKeys(); DOCS.forEach((d, i) => { if (!d.x && fams.some((b) => d.b.includes(b) && (!lk.length || lk.some((k) => k.split('|')[0] === b && docInLine(d, k.split('|')[1]))))) out.push(i); }); return out.sort((a, b) => (DOCS[a].y || 9999) - (DOCS[b].y || 9999) || a - b); }")
rep("""        const fams = ovList();
        const q2 = 'branches=' + fams.join(',');
        document.getElementById('people-modal-title').textContent = `${fams.map(ovName).join(' + ')}: ${activePeopleCount()} ancestors`;""",
    """        const lk = ovLineKeys(), one = lk.length === 1 ? LINE_PEOPLE[lk[0]] : null;
        const fams = lk.length ? ovList().filter((b) => lk.some((k) => k.startsWith(b + '|'))) : ovList();
        const q2 = one ? 'centre=' + one.pid : 'branches=' + fams.join(',');
        document.getElementById('people-modal-title').textContent = one ? `${ovLineLabel(lk[0])} line: ${one.who} and the ${one.n - 1} ancestors behind`
          : `${lk.length ? lk.map(ovLineLabel).join(' + ') : fams.map(ovName).join(' + ')}: ${activePeopleCount()} ancestors`;""")

# 4. the story card names the picked lines
rep("      const every = OV.mode === 'everyone', all = ovIsAll();", "      const every = OV.mode === 'everyone', lk = ovLineKeys(), all = ovIsAll() && !lk.length;")
rep("${all ? 'All four branches' : ovList().map(ovName).join(' + ')}", "${all ? 'All four branches' : (lk.length ? lk.map(ovLineLabel).join(' + ') : ovList().map(ovName).join(' + '))}")
s, n = re.subn(r"\$\{all \? OV_LINE : ('[^']*')\}", lambda m: "${all ? OV_LINE : (lk.length ? (lk.length === 1 ? 'The journeys of this family line, oldest first.' : 'The journeys of these family lines, oldest first.') : " + m.group(1) + ")}", s)
assert n == 1, 'card line'


# 5. chips are toggles; "All lines" clears
m = re.search(r'          \+ keys\.map\(\(f\) => `<button type="button" data-b="\$\{b\}" data-line="\$\{f\.key\}" title="Open the \$\{f\.label\} line" aria-label="\$\{f\.label\} line, \$\{ovName\(b\)\} branch" (class="[^"]*") style="box-shadow:inset 4px 0 0 \$\{tints\[f\.key\] \|\| meta\.color\}">\$\{f\.label\}</button>`\)\.join\(\'\'\)', s)
assert m, 'chip template'
cls = m.group(1)
s = s[:m.start()] + ('          + keys.map((f) => { const k = b + \'|\' + f.key, on = OV.lines && OV.lines.has(k), c = tints[f.key] || meta.color;\n'
    '            return `<button type="button" data-b="${b}" data-line="${f.key}" aria-pressed="${!!on}" title="Show the ${f.label} line on the map" aria-label="${f.label} line, ${ovName(b)} branch" ' + cls +
    ' style="box-shadow:inset 4px 0 0 ${c};${on ? `background:${c};border-color:${c};color:${readableOn(c)}` : \'\'}">${f.label}</button>`; }).join(\'\')') + s[m.end():]
rep("      el.querySelectorAll('.ov-line').forEach((btn) => btn.addEventListener('click', () => { ovOpenBranch(btn.dataset.b); setActiveLine(btn.dataset.line); }));",
    """      if (ovLineKeys().length) {
        const clr = document.createElement('div'); clr.className = 'ov-fam ov-clear';
        clr.innerHTML = '<button type="button" class="ov-clear-btn">All lines</button>';
        clr.firstChild.addEventListener('click', () => { OV.lines = new Set(); ovLinesChanged('.ov-line'); });
        el.appendChild(clr);
      }
      el.querySelectorAll('.ov-line').forEach((btn) => btn.addEventListener('click', () => {
        const k = btn.dataset.b + '|' + btn.dataset.line;
        OV.lines = new Set(ovLineKeys());
        if (OV.lines.has(k)) OV.lines.delete(k); else OV.lines.add(k);
        ovLinesChanged(`.ov-line[data-b="${btn.dataset.b}"][data-line="${btn.dataset.line}"]`);
      }));""")
rep("    function ovPanelRender() {",
    """    // a line was picked or cleared: the map, years, list and counts follow; the focus stays on the chip
    function ovLinesChanged(focusSel) {
      ovStop(); map.closePopup(); ovWaveClear();
      ovRange(); ovPanelRender(); ovSlider();
      OV.fresh = true; ovFit('all'); ovDraw(OV.open);
      const f = document.querySelector('#line-filters ' + focusSel); if (f) f.focus();
    }
    function ovPanelRender() {""")
rep("    function ovTeardown() {\n      if (!state.overview) return;\n",
    "    function ovTeardown() {\n      if (!state.overview) return;\n      OV.lines = new Set();\n")

# 5b. the counts row also shows when the lines sit in the computer side panel
rep("      if (el.closest('#mf-bar')) {", "      if (el.closest('#mf-bar, #mf-side-lines')) {")

# 6. style for the clear button (beside the existing family-line group styles)
rep('<style id="ov-line-groups">', '<style id="ov-line-groups">\n  #line-filters .ov-clear-btn { min-height: 44px; padding: 0 14px; border: 1px solid #2a1a2c; border-radius: 999px; background: #fff; color: #2a1a2c; font: 600 15px Inter, system-ui, sans-serif; cursor: pointer; }')
open(PATH, 'w', encoding='utf-8').write(s)
print('ok', PATH)
