"""Add the all-branches overview ("Journeys") to storymap.html. Trial builder: python3 -I apply_overview.py IN OUT"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
if 'ov-panel' in s:
    sys.exit('Already applied.')


def swap(old, new):
    global s
    if s.count(old) != 1:
        sys.exit('storymap.html has changed; could not find exactly one of: ' + old[:80])
    s = s.replace(old, new)


# 1. The All pill shows on the map too, and is "on" while the overview is open.
swap("""      all.classList.toggle('hidden', state.view !== 'timeline');
      const on = state.tlBranches.size === Object.keys(BRANCH_META).length;""",
     """      all.classList.remove('hidden');
      all.title = state.view === 'timeline' ? 'Show all four branches on the Timeline' : 'Show all four branches on one map';
      const on = state.view === 'timeline' ? state.tlBranches.size === Object.keys(BRANCH_META).length : !!state.overview;""")
swap("""        const isActive = state.view === 'timeline' && state.tlBranches.size ? state.tlBranches.has(btn.dataset.branch) : btn.dataset.branch === branchKey;""",
     """        const isActive = state.view === 'timeline' && state.tlBranches.size ? state.tlBranches.has(btn.dataset.branch) : (btn.dataset.branch === branchKey && !(state.view !== 'timeline' && state.overview));""")
swap("""    document.getElementById('all-branches-tab').addEventListener('click', tlAllBranches);""",
     """    document.getElementById('all-branches-tab').addEventListener('click', () => { if (state.view === 'timeline') tlAllBranches(); else ovToggle(); });""")
# 2. Opening any branch, or leaving the map, closes the overview first.
swap("""    function buildBranchExperience(branchKey) {
      stopTimeline();""",
     """    function buildBranchExperience(branchKey) {
      if (state.overview) { try { ovTeardown(); } catch (e) {} }
      stopTimeline();""")
swap("""    function switchView(viewName) {
      state.view = viewName;""",
     """    function switchView(viewName) {
      if (viewName !== 'storymap' && state.overview) { try { ovTeardown(); buildBranchExperience(state.branch); } catch (e) {} }
      state.view = viewName;""")
swap("""      const bs = state.view === 'timeline' ? tlBranchList() : [state.branch];""",
     """      const bs = state.view === 'timeline' ? tlBranchList() : (state.overview ? Object.keys(BRANCH_META) : [state.branch]);""")
# 3. A place for the overview's story column.
swap("""      <!-- Scrollable Intro + Era Cards -->
      <div id="sidecar-scroll-container\"""",
     """      <!-- All-branches overview: fills the story column while the All pill is on -->
      <div id="ov-panel" class="hidden flex-1 overflow-y-auto sidecar-scroll p-4 sm:p-5 space-y-3"></div>

      <!-- Scrollable Intro + Era Cards -->
      <div id="sidecar-scroll-container\"""")
# 4. The overview itself.
swap("</body>", open(__file__.replace('apply_overview.py', 'overview_block.html'), encoding='utf-8').read() + "</body>")
open(dst, 'w', encoding='utf-8').write(s)
print('Applied to ' + dst)
