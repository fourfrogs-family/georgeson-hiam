"""One rule and one look for every pill row (QC N22, Halley's pick B with rule 1A, and N4, 4 Dec 2026).

    python3 -I tools/pills_one_rule.py            # from the repo root; safe to run again

- Branch pills on every page: only a pill that is on is solid purple; with All on, only All is purple and the
  branches are plain white (each keeps its colour dot as the key). Every branch pill says on/off to screen readers.
- Rule 1A on every page: from All, a tap shows just that branch; more taps add or take away; the last one off,
  or All, shows everything again. (StoryMap and Timeline did the opposite.)
- A "Showing: ..." line under the pills names the branches that are on (brand.js); nothing when All is on.
- Wheel: coloured by Branch, the second row of branch names is gone (the header pills are the key).
  Country pills keep their colour dot and go purple only when picked.
- Colour-key pills (Wheel lenses): on = purple; the others stay fully readable, never faded.
- Every two-way switch uses the same purple "on": Fan / Wheel, Journeys / Everyone, the play speeds, Timeline lines.
Generators (tools/build_calendar.py, tools/build_places.py, tools/round1_tops.py, tools/discoveries/body.html, tools/highway/body.html; never tools/cards/)
get the same edits, so a rebuild keeps them.
"""
import glob, os, re, sys

N = 'N22'
def edit(t, old, new, count=1):
    if new in t or old not in t: return t, 0
    return t.replace(old, new, count), 1

PAGE_EDITS = [
 # Wheel: branch pills
 ("if (isActive) headPillOn(btn, b.color);",
  "btn.setAttribute('aria-pressed', String(isActive && !wholeFamily));   // N22: only a picked branch is on (purple, brand.css); with All on, only All"),
 ("if (none) { pillOn(allBtn, byBranch ? '#351f38' : '#1E2421'); }",
  "if (none) { pillOn(allBtn, '#351f38'); } allBtn.setAttribute('aria-pressed', String(none));   // N22: All is purple only when it is on"),
 # Wheel: country pills keep their dot; purple only when picked
 ("btn.innerHTML = isActive ? `<span>${c.label}</span>` : `<span style=",
  "btn.innerHTML = /* N22: the dot always shows */ `<span style="),
 ("if (isActive) { pillOn(btn, c.color); btn.style.padding = '4px 18px'; }   // 7px each side stands in for the dot, so the pill keeps its width",
  "btn.setAttribute('aria-pressed', String(!state.countryNone && state.countrySel.has(key)));   // N22: purple only when picked; the dot is the key"),
 # Wheel: no second row of branch names
 ("row.style.display = state.colorMode === 'country' && !l ? 'none' : '';",
  "row.style.display = !l || l.key === 'branch' ? 'none' : '';   // N22: coloured by branch, the header pills (with their dots) are the key; Country has its own row"),
 # an earlier run of this tool
 ("row.style.display = !l ? \'none\' : \'\';   // N22: coloured by branch, the header pills (with their dots) are the key; Country has its own row", "row.style.display = !l || l.key === \'branch\' ? \'none\' : \'\';   // N22: coloured by branch, the header pills (with their dots) are the key; Country has its own row"),
 # Wheel: the banner on the fan said the same as the Showing line; it stays only for a wheel centred on a person
 ("      if (state.rootAhn === 1 && state.multiFilter.size) {\n        document.getElementById('root-banner-text')",
  "      if (state.multiFilter.size || Object.values(BRANCH_ROOT).includes(state.rootAhn)) { el.classList.add('hidden'); return; }   // N22: the Showing line under the pills says it\n      if (state.rootAhn === 1 && state.multiFilter.size) {\n        document.getElementById('root-banner-text')"),
 # Calendar (and its builders): on only when picked
 ("const on = all || state.sel.has(k); h += `<button class=\"pill ${on ? 'on' : ''}\"",
  "const on = state.sel.has(k); h += `<button class=\"pill ${on ? 'on' : ''}\" aria-pressed=\"${on}\""),
 ("let h = `<button class=\"pill all ${all ? 'on' : ''}\" data-b=\"\">",
  "let h = `<button class=\"pill all ${all ? 'on' : ''}\" aria-pressed=\"${all}\" data-b=\"\">"),
 # Halley's Discoveries
 ("(isAll() || has(b[0]) ? ' on' : '')", "(!isAll() && has(b[0]) ? ' on' : '')"),
 ("aria-pressed=\"' + (isAll() || has(b[0])) + '\"", "aria-pressed=\"' + (!isAll() && has(b[0])) + '\""),
 # Clint's Discoveries (built from tools/discoveries/body.html)
 ("var on = all || sel.has(k);", "var on = !all && sel.has(k);"),
 ("var on = all || state.sel.has(k);", "var on = !all && state.sel.has(k);"),
 # StoryMap map view: rule 1A
 ("if (sel.has(k)) { if (sel.size === 1) return; sel.delete(k); } else sel.add(k);",
  "if (state.overview && sel.size === Object.keys(BRANCH_META).length) sel.clear();   // N22 rule 1A: from All, a tap shows just that branch\n      if (sel.has(k)) { if (sel.size === 1) return; sel.delete(k); } else sel.add(k);"),
 ("function ovToggle() { if (state.overview && ovIsAll()) { ovTeardown(); buildBranchExperience(state.branch); ovLink(); } else ovShow(Object.keys(BRANCH_META)); }",
  "function ovToggle() { if (state.overview && ovIsAll()) return; ovShow(Object.keys(BRANCH_META)); }   // N22: All when everything already shows changes nothing"),
 # Timeline: rule 1A
 ("      if (!s.size) s.add(state.branch);\n      if (s.has(k)) {\n        if (s.size === 1) return;",
  "      if (!s.size) s.add(state.branch);\n      if (s.size === Object.keys(BRANCH_META).length) {   // N22 rule 1A: from All, a tap shows just that branch\n        state.tlBranches = new Set([k]); state.tlLines = new Set();\n        if (state.branch !== k) { buildBranchExperience(k); state.tlBranches = new Set([k]); }\n        paintBranchTabs(); renderTimeline(); syncWheelLink(); return;\n      }\n      if (s.has(k)) {\n        if (s.size === 1) { tlAllBranches(); return; }   // the last one off: everything again"),
 ("      if (state.tlBranches.size === all.length) {\n        state.tlBranches = new Set([state.branch]);\n        state.tlLines = new Set();\n      } else {",
  "      if (state.tlBranches.size === all.length) {   // N22: All when everything already shows changes nothing\n        state.tlLines = new Set();\n      } else {"),
 # StoryMap / Timeline: say on/off
 ("all.style.color = on ? '#FFFFFF' : '#1E2421';",
  "all.style.color = on ? '#FFFFFF' : '#1E2421'; all.setAttribute('aria-pressed', String(on));"),
 # Timeline line pills: lit only when picked
 ("const on = picked.includes(f.key) || !state.tlLines.size;", "const on = picked.includes(f.key);   // N22: lit only when picked; All lines is on otherwise"),
 ("data-b=\"${b}\" data-line=\"${f.key}\"", "data-b=\"${b}\" data-line=\"${f.key}\" aria-pressed=\"${on}\""),
 ("data-line=\"ALL\" class=\"tl-line-pill", "data-line=\"ALL\" aria-pressed=\"${none}\" class=\"tl-line-pill"),
]
STORYMAP_ONLY = [
 ("        const bMeta = BRANCH_META[btn.dataset.branch];\n        if (isActive) {",
  "        const bMeta = BRANCH_META[btn.dataset.branch];\n        { const allOn = state.view === 'timeline' ? state.tlBranches.size === Object.keys(BRANCH_META).length : (!!state.overview && ovIsAll()); btn.setAttribute('aria-pressed', String(isActive && !allOn)); }   // N22\n        if (isActive) {"),
]
# The single-branch map: tapping the branch that is showing (the last one on) brings back everything.
STORYMAP_RE = [(re.compile(r"if \(!state\.overview && k === state\.branch\) \{ buildBranchExperience\(k\);[^\n]*\n"),
                "if (!state.overview && k === state.branch) { ovShow(Object.keys(BRANCH_META)); syncWheelLink(); return; }   // N22: the last branch off shows everything\n")]

CSS = r"""
/* N22-PILLS (Halley's pick B and rule 1A, 4 Dec 2026; tools/pills_one_rule.py). One look for every branch pill:
   only a pill that is on is solid purple; with All on, only All. A pill that is off is white and fully readable,
   and keeps its colour dot as the key. */
:is(#pills .pill, #branch-pills > button, #legend-items > button, #all-branches-tab, .branch-tab, .fam a, .fam-phone a) {
  background: #fff !important; border-color: #E2DDD3 !important; box-shadow: none !important; color: #1E2421 !important; opacity: 1 !important; }
:is(#pills .pill, #branch-pills > button, #legend-items > button, #all-branches-tab, .branch-tab, .fam a, .fam-phone a):is([aria-pressed="true"], .all) {
  background: var(--ff-purple) !important; border-color: var(--ff-purple) !important; color: #fff !important; }
:is(#pills .pill, #branch-pills > button, #legend-items > button, .branch-tab)[aria-pressed="true"] :is(.dot, span[style*="border-radius:999px"], span[style*="border-radius: 999px"]) {
  box-shadow: 0 0 0 1.5px #fff; }
/* the line under the pills naming what is on (brand.js) */
.ff-showing { flex: 0 0 100%; display: block; margin: 4px 0 0; font: 500 13px/18px Inter, system-ui, sans-serif; color: #3D4541; white-space: normal; }
.ff-showing b { font-weight: 600; color: #1E2421; }
/* every two-way switch and colour key: the same purple "on"; nothing unselected fades */
.seg-btn.active, [data-ov-mode][aria-pressed="true"], .speed-btn[aria-pressed="true"], .tl-layout-btn.bg-ink,
.tl-line-pill[aria-pressed="true"], .lens-chip.on {
  background: var(--ff-purple) !important; border-color: var(--ff-purple) !important; color: #fff !important; box-shadow: none !important; }
.tl-line-pill[aria-pressed="false"] { background: #fff !important; color: #1E2421 !important; border: 1px solid #E2DDD3 !important; }
.lens-chip.on b { color: #fff !important; }
.lens-chip.off { opacity: 1 !important; }
/* the Wheel's key row closes up when it has nothing in it (coloured by branch, the header pills are the key) */
#wh-row2:not(:has(#wh-lens-row:not([style*="none"]))):not(:has(#wh-country-row.is-shown)) { display: none !important; }
/* /N22-PILLS */
"""

JS = r"""
/* N22-SHOWING (Halley's pick B, 4 Dec 2026; tools/pills_one_rule.py): a short line under the branch pills names
   what is on ("Showing: Georgeson and Rosenow"). Nothing when All is on. Reads each pill's aria-pressed. */
(function () {
  var ROWS = ["#pills", "#branch-pills", "#all-branches-tab"];
  function rowOf(sel) { var el = document.querySelector(sel); return el && sel === "#all-branches-tab" ? el.parentElement : el; }
  function words(list) { return list.length < 2 ? list.join("") : list.slice(0, -1).join(", ") + " and " + list[list.length - 1]; }
  function paint(row) {
    var btns = Array.prototype.filter.call(row.querySelectorAll("button"), function (b) { return b.hasAttribute("aria-pressed"); });
    if (!btns.length) return;
    var all = btns.filter(function (b) { return /^All\b/.test(b.textContent.trim()); })[0];
    var on = btns.filter(function (b) { return b !== all && b.getAttribute("aria-pressed") === "true"; })
      .map(function (b) { return b.textContent.replace(/\s+/g, " ").trim(); });
    var line = row.querySelector(":scope > .ff-showing");
    var text = (all && all.getAttribute("aria-pressed") === "true") || !on.length ? "" : "Showing: " + words(on);
    if (!text) { if (line) line.remove(); return; }
    if (!line) { line = document.createElement("span"); line.className = "ff-showing"; line.setAttribute("aria-live", "polite"); row.appendChild(line); }
    if (line.textContent !== text) line.textContent = text;
    if (getComputedStyle(row).flexWrap === "nowrap") row.style.flexWrap = "wrap";
  }
  function watch() {
    ROWS.forEach(function (sel) {
      var row = rowOf(sel); if (!row || row.dataset.ffShowing) return;
      row.dataset.ffShowing = "1";
      var busy = false;
      new MutationObserver(function () { if (busy) return; busy = true; paint(row); busy = false; })
        .observe(row, { childList: true, subtree: true, attributes: true, attributeFilter: ["aria-pressed"] });
      paint(row);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", watch); else watch();
  window.addEventListener("load", watch);
})();
/* /N22-SHOWING */
"""

def main():
    rep = []
    files = [f for f in sorted(glob.glob('*.html'))] + [f for f in ['tools/build_calendar.py', 'tools/build_places.py', 'tools/round1_tops.py', 'tools/discoveries/body.html', 'tools/highway/body.html'] if os.path.exists(f)]
    for f in files:
        if f in ('cards-trial.html',): continue   # the trading cards chat's page
        t = open(f, encoding='utf-8').read(); n = 0
        for old, new in PAGE_EDITS + (STORYMAP_ONLY if f.startswith('storymap') else []):
            t, k = edit(t, old, new); n += k
        if f.startswith('storymap'):
            for rx, new in STORYMAP_RE:
                if new not in t: t, k = rx.subn(new, t, count=1); n += k
        if n: open(f, 'w', encoding='utf-8').write(t); rep.append('%s: %d edits' % (f, n))
    c = open('brand.css', encoding='utf-8').read()
    if 'N22-PILLS' not in c: open('brand.css', 'a', encoding='utf-8').write(CSS); rep.append('brand.css: pill block added')
    else:
        a = c.index('\n/* N22-PILLS'); b = c.index('/* /N22-PILLS */') + len('/* /N22-PILLS */\n')
        if c[a:b] != CSS: open('brand.css', 'w', encoding='utf-8').write(c[:a] + CSS + c[b:]); rep.append('brand.css: pill block updated')
    j = open('brand.js', encoding='utf-8').read()
    if 'N22-SHOWING' not in j: open('brand.js', 'a', encoding='utf-8').write(JS); rep.append('brand.js: Showing line added')
    print('\n'.join(rep) or 'nothing to change')

if __name__ == '__main__': main()
