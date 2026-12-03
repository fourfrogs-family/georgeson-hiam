"""Swap the all-branches view inside a StoryMap page for the current overview_block.html.
python3 -I tools/overview/update_overview.py storymap.html OUT.html [--trial]"""
import sys, os
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
mark = '  <!-- All four branches on one map.'
if s.count(mark) != 1 or s.count('</body>') != 1:
    sys.exit('Could not find the all-branches view in ' + src)
# Small edits outside the block. Each is skipped when already made.
EDITS = [
    ("(btn.dataset.branch === branchKey && !(state.view !== 'timeline' && state.overview));",
     "(state.overview ? ovList().includes(btn.dataset.branch) : btn.dataset.branch === branchKey);"),
    (": !!state.overview;\n", ": (!!state.overview && ovIsAll());\n"),
    ("(state.overview ? Object.keys(BRANCH_META) : [state.branch]);", "(state.overview ? ovList() : [state.branch]);"),
    ("        else buildBranchExperience(btn.dataset.branch);\n", "        else ovPick(btn.dataset.branch);\n"),
    ("        q.set('branch', state.branch);\n", "        q.set('branch', state.overview ? 'all' : state.branch);\n"),
]
for old, new in EDITS:
    if new in s:
        continue
    if s.count(old) != 1:
        sys.exit('Page has changed; could not find exactly one of: ' + old.strip())
    s = s.replace(old, new)
block = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overview_block.html'), encoding='utf-8').read()
s = s[:s.index(mark)] + block + s[s.index('</body>'):]
if '--trial' in sys.argv:
    s = s.replace('<head>', '<head>\n  <meta name="robots" content="noindex">\n  <!-- TRIAL COPY of storymap.html. Not linked from the site. Delete once the change is live. -->', 1)
open(dst, 'w', encoding='utf-8').write(s)
print('Wrote ' + dst)
