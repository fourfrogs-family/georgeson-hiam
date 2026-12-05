"""Set the Highlight_Box ("hb") of named pictures in a page's picture data, without a full sheet export.
Used for the 4 Dec 2026 image recuts (claude/handoff-image-recuts-to-site-chat-4dec.md): the sheet's Images V
already holds the new boxes; this copies those exact values onto every record of that picture in each page.
    python3 -I tools/images/set_boxes.py page.html [page.html ...]
A full refresh from the sheet is still tools/viewer_family_zoom.py SHEET_EXPORT page.html ...
"""
import json, re, sys
BOXES = {   # from the master sheet's Images tab, Highlight_Box, read 4 Dec 2026 6:45 pm
 'P202_Hoyum_census_1801_Hoyum.jpg': [0.52, 0.5842, 0.45, 0.2105],
 'P050-P051-P030_Dain_census_1850_Centerville-NY.jpg': [0.15, 0.1117, 0.72, 0.2793],
 'P050-P051-P030_Dain_census_1870_StLawrence.jpg': [0.035, 0.0, 0.745, 0.3575],
 'P076_Hoisington_census_1800_Bridgewater-VT.jpg': [0.18, 0.3956, 0.69, 0.0374],
}
def enclosing(t, i):
    """start and end of the innermost {...} around position i (skips strings)."""
    depth, j = 0, i
    while j > 0:
        j -= 1; c = t[j]
        if c == '}': depth += 1
        elif c == '{':
            if depth == 0: break
            depth -= 1
    start = j; k = start; depth = 0; s = False; esc = False
    while k < len(t):
        c = t[k]
        if s:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': s = False
        elif c == '"': s = True
        elif c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return start, k + 1
        k += 1
    raise ValueError('unbalanced')
for page in sys.argv[1:]:
    t = open(page, encoding='utf-8').read(); n = 0
    for f, box in BOXES.items():
        pos = 0
        while True:
            m = re.compile(r'"(?:f|u|url)":\s*"' + re.escape(f) + '"').search(t, pos)
            if not m: break
            a, b = enclosing(t, m.start())
            obj = t[a:b]; new = json.dumps(box)
            if re.search(r'"hb":\s*\[[^\]]*\]', obj): obj2 = re.sub(r'"hb":\s*\[[^\]]*\]', '"hb": ' + new, obj, count=1)
            else: obj2 = obj[:-1] + ', "hb": ' + new + '}'
            if obj2 != obj: n += 1
            t = t[:a] + obj2 + t[b:]; pos = a + len(obj2)
    open(page, 'w', encoding='utf-8').write(t); print(page, n, 'records updated')
