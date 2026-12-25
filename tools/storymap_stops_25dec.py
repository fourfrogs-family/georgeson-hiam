#!/usr/bin/env python3
"""StoryMap stop card, Timeline start and Locate on Map (Christmas review, 25 Dec 2026).

Same change in every family archive. Edits storymap.html in place; safe to run twice.

  1. Previous / Next on the stop card can be tapped again. The card kept z-index 450 from when it floated over the
     map, so inside the side panel it lay on top of its own arrows (z-index 2).
  2. "Everything that happened in ..." belongs to the stop on show. The link is hidden for a stop with no place page
     (a display rule was beating the hidden attribute) and is refreshed whenever the card is filled.
  3. "Birthplaces by generation" fits the screen with Bigger text on (only where the page has that view).
  4. The Timeline opens on the family already chosen, instead of showing everyone for two seconds first.
  5. "Locate on Map" follows its own link, so it opens that exact stop and Back returns to the Timeline.

Run:  python3 tools/storymap_stops_25dec.py [--check]
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'storymap.html')
CHECK = '--check' in sys.argv

CSS = '''<style id="stops-25dec-css">
  #mf-side #mf-strip #mf-card { z-index: auto !important; }
  html body #mf-side #mf-strip #mf-card .mf-place[hidden] { display: none !important; }
  html.ff-big #birth-view { width: min(75vw, 744px); max-width: 76vw; max-height: 72dvh; }
</style>
'''

# Runs before the shared explore bar reads the chosen family: a stop's link names one family, so Back puts the earlier
# choice back. Used once, then forgotten.
HEAD = '''<script id="stops-25dec-back">
(function () {
  try {
    var t = history.state && history.state.ffTimeline; if (!t) return;
    var key = 'ff-explore:' + location.pathname.replace(/[^/]*$/, '');
    if (t.visit) sessionStorage.setItem('ff-visit:' + key, t.visit); else sessionStorage.removeItem('ff-visit:' + key);
    if (t.chosen) localStorage.setItem(key, t.chosen); else localStorage.removeItem(key);
    window.ffTimelineBack = t;
    var rest = Object.assign({}, history.state); delete rest.ffTimeline; history.replaceState(rest, '');
  } catch (e) {}
})();
</script>
'''
EDITS = [
    # 2. the link follows the card, whichever way the card was filled
    ("the place link follows the card",
     "$('mf-next').disabled = pos === -1 || pos >= list.length - 1;\n  }",
     "$('mf-next').disabled = pos === -1 || pos >= list.length - 1;\n"
     "    if (window.ffPlaceLinkSync) window.ffPlaceLinkSync();   /* stops-25dec */\n  }"),
    ("no place page, no address",
     "    a.hidden = !hit;\n    if (hit) {",
     "    a.hidden = !hit;\n    if (!hit) { a.removeAttribute('href'); a.textContent = ''; }   /* stops-25dec */\n    if (hit) {"),
    # 4. first paint
    ("the Timeline starts on the chosen family",
     "if (state.view === 'timeline') { tlAllBranches(); state.tlLines = new Set(); renderTimeline(); }",
     "if (state.view === 'timeline') {\n"
     "        // stops-25dec: the family chosen on another page is already known here, so start on it\n"
     "        const pick = chosenFamilies();\n"
     "        if (pick.length === 1) { state.tlBranches = new Set(pick); state.tlLines = new Set(); if (state.branch !== pick[0]) { buildBranchExperience(pick[0]); state.tlBranches = new Set(pick); } paintBranchTabs(); renderTimeline(); syncWheelLink(); }\n"
     "        else if (pick.length > 1) { state.tlBranches = new Set(pick); state.tlLines = new Set(); paintBranchTabs(); renderTimeline(); }\n"
     "        else { tlAllBranches(); state.tlLines = new Set(); renderTimeline(); }\n"
     "      }"),
    ("read the chosen family",
     "    const urlParams = new URLSearchParams(window.location.search);\n    let saved = null;",
     "    const urlParams = new URLSearchParams(window.location.search);\n"
     "    function chosenFamilies() {   /* stops-25dec */\n"
     "      try {\n"
     "        const key = 'ff-explore:' + location.pathname.replace(/[^/]*$/, '');\n"
     "        const s = JSON.parse(sessionStorage.getItem('ff-visit:' + key) || localStorage.getItem(key) || 'null') || {};\n"
     "        const ks = (Array.isArray(s.cmp) ? s.cmp : s.b ? [s.b] : []).map((k) => String(k).split('|')[0]);\n"
     "        const list = SHAREABLE_BRANCHES.filter((b) => ks.includes(b));\n"
     "        return list.length < SHAREABLE_BRANCHES.length ? list : [];\n"
     "      } catch (e) { return []; }\n"
     "    }\n"
     "    let saved = null;"),
    # 5. a real visit to the stop; the Timeline left behind keeps its families, filters and place for Back
    ("Back finds the Timeline as it was",
     "    try { saved = JSON.parse(sessionStorage.getItem('familySiteStoryMap') || 'null'); } catch (e) { saved = null; }",
     "    try { saved = window.ffTimelineBack || JSON.parse(sessionStorage.getItem('familySiteStoryMap') || 'null'); } catch (e) { saved = null; }   /* stops-25dec */"),
    ("Locate on Map follows its link",
     "      if (ev) ev.preventDefault();\n      const x = tlTarget(kind, idx);",
     "      if (ev && ev.currentTarget && ev.currentTarget.href) {   /* stops-25dec: opens that stop; Back returns here */\n"
     "        try {\n"
     "          const sc = document.getElementById('timeline-scroll'), key = 'ff-explore:' + location.pathname.replace(/[^/]*$/, '');\n"
     "          history.replaceState(Object.assign({}, history.state, { ffTimeline: { branch: state.branch, line: state.activeLine, explicit: state.branchExplicit,\n"
     "            tlBranches: [...state.tlBranches], tlLines: [...state.tlLines], hist: state.tlShowHistory, lore: state.tlShowLore, docs: state.tlShowDocs,\n"
     "            tlScroll: sc ? sc.scrollTop : 0, visit: sessionStorage.getItem('ff-visit:' + key), chosen: localStorage.getItem(key) } }), '');\n"
     "        } catch (e) {}\n"
     "        return true;\n"
     "      }\n"
     "      if (ev) ev.preventDefault();\n      const x = tlTarget(kind, idx);"),
]

html = open(PAGE, encoding='utf-8').read()
out, todo = html, []
if 'id="stops-25dec-css"' not in out:
    at = '<style id="mapside-css">'
    if out.count(at) != 1: sys.exit('storymap_stops_25dec: no single mapside-css block')
    # after the block that sizes the side panel
    i = out.index('</style>', out.index(at)) + len('</style>\n')
    out = out[:i] + CSS + out[i:]; todo.append('styles')
if 'id="stops-25dec-back"' not in out:
    at = out.find('/branch-share.js"')
    if at < 0: at = out.find('<!-- EXPLORE-NAV-14DEC -->')
    if at < 0: sys.exit('storymap_stops_25dec: explore bar not found')
    i = max(out.rfind('<script', 0, at), out.rfind('\n', 0, at) + 1)
    out = out[:i] + HEAD + out[i:]; todo.append('earlier choice')
for name, old, new in EDITS:
    if new in out: continue
    if out.count(old) != 1: sys.exit('storymap_stops_25dec: "%s" expected once, found %d' % (name, out.count(old)))
    out = out.replace(old, new); todo.append(name)
if CHECK:
    print('storymap_stops_25dec: ' + ('needs ' + ', '.join(todo) if todo else 'ok')); sys.exit(1 if todo else 0)
if out != html: open(PAGE, 'w', encoding='utf-8').write(out)
print('storymap_stops_25dec: ' + (', '.join(todo) if todo else 'nothing to do'))
