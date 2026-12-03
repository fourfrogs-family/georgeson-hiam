"""Swap the all-branches view inside a StoryMap page for the current overview_block.html.
python3 -I tools/overview/update_overview.py storymap.html OUT.html [--trial]"""
import sys, os
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
mark = '  <!-- All four branches on one map.'
if s.count(mark) != 1 or s.count('</body>') != 1:
    sys.exit('Could not find the all-branches view in ' + src)
block = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overview_block.html'), encoding='utf-8').read()
s = s[:s.index(mark)] + block + s[s.index('</body>'):]
if '--trial' in sys.argv:
    s = s.replace('<head>', '<head>\n  <meta name="robots" content="noindex">\n  <!-- TRIAL COPY of storymap.html. Not linked from the site. Delete once the change is live. -->', 1)
open(dst, 'w', encoding='utf-8').write(s)
print('Wrote ' + dst)
