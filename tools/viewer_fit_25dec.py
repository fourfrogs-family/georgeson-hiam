#!/usr/bin/env python3
"""Nothing covered or cut off in the picture viewer and on the Wheel (Halley, 25 Dec 2026). Same rules in every archive.
  - Phones: Next and Previous sit on the middle of the picture, never on the caption (they did with Bigger text).
  - Phones: the title has the full width under Back and the count, so it no longer ends in "…".
  - A caption that scrolls shows a soft shadow at the edge with more to read, and never stops halfway through a line.
  - Wheel: the "Now showing only" line stays clear of the Fan, Wheel and Reset buttons.
    python3 tools/viewer_fit_25dec.py [--check]"""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SH = ('background-color:var(--vf-bg,#f8f5ee);background-image:linear-gradient(var(--vf-bg,#f8f5ee) 35%,rgba(248,245,238,0)),linear-gradient(rgba(248,245,238,0),var(--vf-bg,#f8f5ee) 65%),linear-gradient(rgba(42,26,44,.22),rgba(42,26,44,0)),linear-gradient(rgba(42,26,44,0),rgba(42,26,44,.22));'
      'background-position:0 0,0 100%,0 0,0 100%;background-size:100% 36px,100% 36px,100% 10px,100% 10px;background-repeat:no-repeat;background-attachment:local,local,scroll,scroll;')
D = '''<style id="viewer-fit-25dec">
#viewer #v-caption, #viewer:not(.np) #v-caption.pc { ''' + SH + ''' }
@media (max-width: 640px) {
  #viewer:not(.np) .viewer-frame .varrow { position: absolute; top: min(50%, var(--v-arrow-y, 50%)); }
  #viewer:not(.np) .vtop { flex-wrap: wrap; justify-content: space-between; row-gap: 4px; padding: 6px 14px 8px; }   /* Back and the count on one row, the title across the screen */
  #viewer:not(.np) #v-count { order: 2; }
  #viewer:not(.np) .vhead { order: 3; flex: 1 1 100%; }
  #viewer:not(.np) #v-title { line-height: 1.3; min-height: 2.6em; }
  #viewer:not(.np) #v-caption, #viewer:not(.np) #v-caption.pc { height: 4.65em; }
}
@media (max-width: 999px) and (min-height: 701px) { #viewer.np #v-caption { height: 9.3em; } }
</style>
'''
s0 = s = open('discoveries.html', encoding='utf-8').read()
s = re.sub(r'<style id="viewer-fit-25dec">.*?</style>\n', '', s, flags=re.S)
i = s.index('</head>', s.index('<style id="viewer-stable-23dec">')); s = s[:i] + D + s[i:]
W = '''<style id="wheel-banner-25dec">/* the "Now showing only" line stays clear of the Fan, Wheel and Reset buttons */
@media (min-width: 641px) { #root-banner { margin-left: 312px !important; margin-right: 12px !important; white-space: normal !important; border-radius: 16px; } }
@media (max-width: 640px) { #root-banner { margin-bottom: 68px !important; } }
</style>
'''
out = {'discoveries.html': (s0, s)}
for f in glob.glob('wheel*.html'):
    a = b = open(f, encoding='utf-8').read()
    if 'id="root-banner"' not in b: continue
    b = re.sub(r'<style id="wheel-banner-25dec">.*?</style>\n', '', b, flags=re.S)
    i = b.index('</head>'); out[f] = (a, b[:i] + W + b[i:])
bad = [f for f, (a, b) in out.items() if a != b]
if '--check' not in sys.argv:
    for f in bad: open(f, 'w', encoding='utf-8').write(out[f][1])
print('up to date' if not bad else ('would change ' if '--check' in sys.argv else 'updated ') + ', '.join(re.sub(r'wheel-[0-9a-f]{8,}', 'wheel*', f) for f in bad))
sys.exit(bool(bad) and '--check' in sys.argv)
