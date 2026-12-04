"""StoryMap "All four branches" intro: title plus one line, the full paragraph behind the (i) button (W5, owner's go, 4 Dec 2026;
claude/wasted-space-check-4dec.md, QC item 5).
usage: python3 tools/storymap/intro_one_line.py storymap.html "One short line."      (safe to run twice: the line is replaced)
The panel shows OV_LINE where it showed OV_SUMMARY; the (i) button now opens OV_SUMMARY above the map note, and is named
"More about these journeys". OV_SUMMARY itself is untouched, so the full words stay in the page."""
import re, sys, json
p, line = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
js_line = "    const OV_LINE = " + json.dumps(line, ensure_ascii=False) + ";  // W5: the one line the panel shows; OV_SUMMARY sits behind the (i)"
s = re.sub(r'\n    const OV_LINE = .*', '', s)
m = re.search(r'^    const OV_SUMMARY = .*$', s, re.M)
if not m: sys.exit('intro_one_line.py: no OV_SUMMARY in ' + p)
s = s[:m.end()] + '\n' + js_line + s[m.end():]
old_p = "${all ? OV_SUMMARY : 'The ocean crossings in these branches"
if old_p in s: s = s.replace(old_p, "${all ? OV_LINE : 'The ocean crossings in these branches", 1)
elif "${all ? OV_LINE :" not in s: sys.exit('intro_one_line.py: panel paragraph not found in ' + p)
old_i = '<p id="ov-info-text" hidden style="margin:8px 0 0;font:400 12.5px/1.5 Inter,system-ui,sans-serif;color:#545E58">${note}</p>'
new_i = '<p id="ov-info-text" hidden style="margin:8px 0 0;font:400 12.5px/1.5 Inter,system-ui,sans-serif;color:#545E58">${all ? `<span style="display:block;margin:0 0 8px;font-size:14.5px;line-height:1.6;color:#1E2421">${OV_SUMMARY}</span>` : \'\'}${note}</p>'
if old_i in s: s = s.replace(old_i, new_i, 1)
elif 'display:block;margin:0 0 8px;font-size:14.5px' not in s: sys.exit('intro_one_line.py: info text not found in ' + p)
s = s.replace('id="ov-info" aria-label="How to read this map"', 'id="ov-info" aria-label="More about these journeys"', 1)
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
