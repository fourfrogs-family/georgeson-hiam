"""Home: the "Have a photo, a paper or a date we are missing?" row moves below the What's new list
(Halley, 4 Dec 2026, 2:25 am). It stays inside the What's new section, after the dated entries.
Run from the repo root: python3 -I tools/home/add_row_below_news.py   (safe to run twice)
"""
import re
p = 'index.html'; s = open(p, encoding='utf-8').read()
m = re.search(r'    <div id="add-row".*?\n    </div>\n', s, re.S)
assert m, 'add row not found'
row = m.group(0)
log = re.search(r'    <div class="wn-log">.*?\n    </div>\n', s, re.S)
assert log, 'What\'s new list not found'
if s.find(row) > log.start():
    print('already below the list')
else:
    s = s.replace(row, '', 1)
    log = re.search(r'    <div class="wn-log">.*?\n    </div>\n', s, re.S)
    s = s[:log.end()] + row + s[log.end():]
    open(p, 'w', encoding='utf-8').write(s); print('add row moved below the What\'s new list')
