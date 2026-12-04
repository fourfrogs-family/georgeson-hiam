"""Round 1 of the page-by-page QC fixes (3 Dec 2026): one look for the branch pills, the same top on every page.

Fix list: claude/page-qc-fix-list-4dec.md, items 1 to 4 (QC IDs H2.2, H-ALL.1, H4.1, H4.2, H6.1, H6.4).
- Branch pills look the same on every page: "All" is purple when every branch shows; a branch that shows is tinted
  in its colour with a coloured edge; a branch that doesn't is white. (Home's pills, which open a branch's Wheel,
  show the all-on look.) The shared part lives in brand.css (one-pill-look block).
- The StoryMap and the Timeline open on All when the visitor arrives without a branch, instead of jumping to Georgeson.
- The Timeline has no big heading or intro paragraph; on a phone its three switches and Compact / Waterfall fold
  behind one "View options" button.
- The Discoveries front page has no big heading or intro line; on a phone its own row sits right under the five tabs,
  above the branch pills.

Works on every family site (Discoveries is skipped where a site has none). Run from the repo root; safe to run again (each step says "already" when done). Every step asserts it found its target.
    python3 -I tools/round1_tops.py
"""
import sys, os

def load(p): return open(p, encoding='utf-8').read()
def save(p, s): open(p, 'w', encoding='utf-8').write(s)

def swap(s, old, new, label):
    if new in s: print('  already:', label); return s
    assert s.count(old) == 1, f'{label}: target found {s.count(old)} times'
    print('  done:', label); return s.replace(old, new)

def add_before(s, anchor, block, marker, label):
    if marker in s: print('  already:', label); return s
    assert s.count(anchor) >= 1, f'{label}: anchor missing'
    i = s.rindex(anchor)
    print('  done:', label); return s[:i] + block + s[i:]

# ---------- brand.css: the one pill look ----------
p = 'brand.css'; s = load(p); print(p)
s = add_before(s + '\n', '\n', '''
/* One pill look on every page (page QC, 3 Dec 2026): a branch that shows is tinted in its colour with a coloured
   edge; "All" (styled above) is purple. Home's pills open a branch's Wheel and show the all-on look. */
.fam a:not(.all) { background: color-mix(in srgb, var(--c) 12%, white); border-color: var(--c); box-shadow: inset 0 0 0 1px var(--c); }
/* Small phones (360 px): the five pills stay wholly on screen; the padding gives way, never the text size. */
@media (max-width: 380px) {
  .fam-phone a, #pills .pill, #all-branches-tab, .branch-tab, #branch-pills > button { padding-left: 7px !important; padding-right: 7px !important; gap: 4px !important; }
}
''', 'One pill look on every page', 'brand.css one-pill-look')
save(p, s.rstrip('\n') + '\n')

# ---------- wheel.html: All is purple ----------
p = 'wheel.html'; s = load(p); print(p)
s = swap(s, "if (none) { pillOn(allBtn, '#1E2421'); }",
         "if (none) { pillOn(allBtn, '#351f38'); } allBtn.setAttribute('aria-pressed', String(none));   // N22: All is purple only when it is on   // All branches: brand purple, like every page",
         'All branches pill purple')
save(p, s)

# ---------- discoveries.html (sites without Discoveries skip this) ----------
p = 'discoveries.html'
if not os.path.exists(p): print(p, 'not on this site: skipped')
else:
  s = load(p); print(p)
  s = swap(s, """class="pill' + (!isAll() && has(b[0]) ? ' on' : '') + '" style="--c:' + col(b[0]) + '" data-b="' + b[0] + '" aria-pressed="' + (!isAll() && has(b[0])) + '\"""",
              """class="pill' + (isAll() || has(b[0]) ? ' on' : '') + '" style="--c:' + col(b[0]) + '" data-b="' + b[0] + '" aria-pressed="' + (isAll() || has(b[0])) + '\"""",
           'branch pills tinted when All shows')
  s = swap(s, '  <h1>Discoveries</h1>\n  <p class="sub">Other ways to look at the family, worked out from the same records as the Wheel.</p>',
              '  <h1 class="sronly">Discoveries</h1>',
           'front page: no big heading or intro')
  PHONE_ROW = '''<script>
  /* On a phone Discoveries' own pages come straight after the five tabs, before the branch pills (owner, 3 Dec 2026, C4):
     the row moves into the header there, and back under it on a computer. */
  (function () {
    var sub = document.getElementById('disc-sub'), head = document.querySelector('header.top'), lead = head && head.querySelector('.lead');
    if (!sub || !head || !lead) return;
    function place() { if (window.innerWidth < 900) { if (sub.parentNode !== head) head.insertBefore(sub, lead); } else if (sub.parentNode === head) head.insertAdjacentElement('afterend', sub); }
    place(); window.addEventListener('resize', place);
  })();
  </script>
  '''
  anchor = '  <a href="discoveries.html?view=subway" data-view="subway" class="site-tab">Subway map</a>\n</span></div>\n'
  if 'the row moves into the header there' in s: print('  already: phone row above the pills (script)')
  else:
      assert s.count(anchor) == 1, 'phone row: anchor'
      s = s.replace(anchor, anchor + PHONE_ROW); print('  done: phone row above the pills (script)')
  s = swap(s, '@media (max-width: 899px) { #disc-sub { padding:6px 16px 8px; } }',
              '@media (max-width: 899px) { #disc-sub { padding:6px 16px 8px; }\n  header.top > #disc-sub { order:-1; flex:0 0 100%; padding:0; border:0; justify-content:flex-start; background:none; }\n  header.top > #disc-sub .dseg { width:100%; } header.top > #disc-sub .dseg .site-tab { flex:1 1 0; justify-content:center; padding:7px 6px; }\n  header.top > #disc-sub ~ .lead { flex:0 0 100%; } }',
           'phone row above the pills (CSS)')
  save(p, s)

# ---------- storymap.html ----------
p = 'storymap.html'; s = load(p); print(p)
s = swap(s, "all.style.backgroundColor = on ? '#1E2421' : '#FFFFFF';\n      all.style.borderColor = on ? '#1E2421' : '#E2DDD3';",
            "all.style.backgroundColor = on ? '#351f38' : '#FFFFFF';   // brand purple, like every page\n      all.style.borderColor = on ? '#351f38' : '#E2DDD3';",
         'All tab purple')
s = swap(s, "    paintBranchTabs();\n    syncWheelLink();\n    setTimeout(() => {\n      [map, americasMap, europeMap]",
            """    // Arriving with no branch in the link and none remembered: start on All, like every other page (page QC, 3 Dec 2026).
    if (!urlBranch && !saved && urlBranches.length < 2 && !urlParams.get('line') && !urlParams.get('stop')) {
      if (state.view === 'timeline') { tlAllBranches(); state.tlLines = new Set(); renderTimeline(); }
      else setTimeout(() => { if (state.view === 'storymap' && !state.overview) ovEnter(); }, 900);
    }
    paintBranchTabs();
    syncWheelLink();
    setTimeout(() => {
      [map, americasMap, europeMap]""",
         'start on All when no branch is given')
s = swap(s, '<p class="text-xs sm:text-sm text-inkMuted leading-relaxed">\n            Every dated era',
            '<p id="tl-intro" class="text-xs sm:text-sm text-inkMuted leading-relaxed">\n            Every dated era',
         'Timeline intro gets an id')
s = swap(s, '<div class="text-center max-w-2xl mx-auto mb-8">\n          <div id="tl-eyebrow"',
            '<div id="tl-top" class="text-center max-w-2xl mx-auto mb-5">\n          <div id="tl-eyebrow"',
         'Timeline top block gets an id')
TL_CSS = '''    <style id="tl-tidy-css">
      /* No big heading or intro on the Timeline (page QC, 3 Dec 2026): the content starts under the controls.
         The elements stay in the page (the code fills them) but are not shown. */
      #tl-eyebrow, #tl-heading, #tl-intro { display: none !important; }
      #share-tl-btn-top { margin-top: 0 !important; }
      /* Phone: the three switches and Compact / Waterfall fold behind one button */
      #tl-opts-btn { display: none; }
      @media (max-width: 700px) {
        #tl-opts-btn { display: inline-flex; align-items: center; gap: 6px; margin-left: auto; border: 1px solid #DDD6C8; background: #fff; border-radius: 999px; padding: 6px 12px; font: 600 13px Inter, system-ui, sans-serif; color: #1E2421; cursor: pointer; touch-action: manipulation; }
        #tl-opts-btn[aria-expanded="true"] { background: #351f38; border-color: #351f38; color: #fff; }
        #tl-bar:not(.opts-open) .tlb-right { display: none !important; }
        /* the family-line pills are one sideways row that fades at the edge, like the Wheel's key */
        #tl-line-filters { flex-wrap: nowrap !important; overflow-x: auto; width: 100%; scrollbar-width: none; padding-right: 28px;
          -webkit-mask-image: linear-gradient(90deg, #000 86%, transparent); mask-image: linear-gradient(90deg, #000 86%, transparent); }
        #tl-line-filters::-webkit-scrollbar { display: none; }
        #tl-line-filters > * { flex: none; }
      }
    </style>
'''
s = add_before(s, '    <div id="tl-bar" class="bg-parchment', TL_CSS, 'id="tl-tidy-css"', 'Timeline tidy CSS')
s = swap(s, '<button type="button" id="tl-docs-badge" title="Open the gallery of these documents and photos" class="hidden">0 documents</button>\n        <div class="tlb-right">',
            '<button type="button" id="tl-docs-badge" title="Open the gallery of these documents and photos" class="hidden">0 documents</button>\n          <button type="button" id="tl-opts-btn" aria-expanded="false" aria-controls="tl-bar" onclick="var b=document.getElementById(\'tl-bar\');var o=b.classList.toggle(\'opts-open\');this.setAttribute(\'aria-expanded\',o);">View options</button>\n        <div class="tlb-right">',
         'Timeline phone: View options button')
save(p, s)

# ---------- index.html: Discoveries card (item 12 is Round 3; nothing here in Round 1) ----------
print('Round 1 patch done.')
