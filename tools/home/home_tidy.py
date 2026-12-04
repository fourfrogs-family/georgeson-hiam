"""Home page tidy (owner's notes, 3 Dec 2026).
usage: python3 home_tidy.py index.html [--trial]
- Branch pills in the home bar open that branch's Wheel; All still opens the shared StoryMap.
- Fun fact of the day: the label sits at the top of the card, level with "Discoveries" beside it;
  the big number sits right against the words (no empty column) and is the link to more
  fun facts, so the separate "More fun facts" link goes (the same as the On this day leaf).
- "Something different" above "Discoveries" goes: the heading says it.
A page without the Discoveries card (a customer site before Discoveries) gets the pills only.
Every patch stops if its target is missing."""
import sys, re

CSS = """<style id="home-tidy-css">
  .disc-fact { display:block !important; padding:20px 24px !important; }
  .disc-fact[hidden] { display:none !important; }
  .disc-fact > .eyebrow { margin:0 0 10px; }
  .disc-row { display:flex; align-items:flex-start; gap:14px; }
  .disc-num { flex:none; min-width:0 !important; text-align:left; color:#fff; text-decoration:none; border-radius:10px; }
  .disc-num b { font-size:54px !important; line-height:.9 !important; }
  .disc-num:hover b, .disc-num:focus-visible b { text-decoration:underline; text-decoration-thickness:2px; text-underline-offset:6px; }
  .disc-t { margin:2px 0 10px !important; font-size:17px !important; line-height:1.45 !important; }
  .disc-body { padding:20px 24px !important; }
  #disc h2 { margin-top:0 !important; }
  @media (max-width:760px) { .disc-num b { font-size:46px !important; } }
</style>"""

def must(s, a, why):
    if a not in s: sys.exit('home_tidy.py: could not find ' + why)

def run(path, trial=False):
    s = open(path, encoding='utf-8').read()
    # 1. Branch pills -> that branch's Wheel (All stays on the shared map). Both bars (computer and phone).
    pills = re.findall(r'href="storymap\.html\?branch=(\w+)&amp;line=all"', s)
    if pills:
        s = re.sub(r'href="storymap\.html\?branch=(\w+)&amp;line=all"', r'href="wheel.html?branch=\1"', s)
    elif 'href="wheel.html?branch=' not in s:
        sys.exit('home_tidy.py: could not find the branch pills')
    s = re.sub(r'(<a style="--c:var\(--\w+\)" href="wheel\.html\?branch=\w+" title=")([^"]*)(")',
               lambda m: m.group(1) + m.group(2) + (' (opens the Wheel)' if 'opens the Wheel' not in m.group(2) else '') + m.group(3), s)
    # 2-3. The Discoveries card, where there is one.
    if 'id="disc-fact"' in s:
        s = re.sub(r'<style id="home-tidy-css">.*?</style>\n?', '', s, flags=re.S)
        s = s.replace('</head>', CSS + '\n</head>', 1)
        old = ('<span class="disc-num"><small id="disc-pre"></small><b id="disc-n"></b></span>\n'
               '        <span class="disc-say"><span class="eyebrow">Fun fact of the day</span><span class="disc-t" id="disc-t"></span><a id="disc-more" href="discoveries.html">More fun facts</a></span>')
        new = ('<span class="eyebrow">Fun fact of the day</span>\n'
               '        <div class="disc-row"><a class="disc-num" id="disc-num" href="discoveries.html" title="More fun facts"><small id="disc-pre"></small><b id="disc-n"></b><span class="ff-sr-only"> (more fun facts)</span></a>\n'
               '        <span class="disc-say"><span class="disc-t" id="disc-t"></span><span id="disc-more"></span></span></div>')
        if 'id="disc-num"' not in s:
            must(s, old, 'the fun fact block'); s = s.replace(old, new, 1)
        o2 = "var a = document.createElement('a'); a.href = f.href; a.textContent = 'Read the story'; a.style.marginRight = '14px';\n    document.getElementById('disc-more').before(a);"
        n2 = "var a = document.createElement('a'); a.href = f.href; a.textContent = 'Read the story';\n    document.getElementById('disc-more').appendChild(a);"
        if o2 in s: s = s.replace(o2, n2, 1)
        must(s, "getElementById('disc-more').appendChild(a)", 'the Read the story line')
        s = s.replace('<span class="eyebrow">Something different</span>\n        ', '', 1)
        if 'Something different' in s: sys.exit('home_tidy.py: "Something different" is still there')
    if trial and 'TRIAL COPY' not in s:
        s = s.replace('<head>', '<head>\n<!-- TRIAL COPY of index.html. Not linked from the site. Delete once the change is live. -->', 1)
    open(path, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for p in args:
        run(p, '--trial' in sys.argv); print('ok', p)
