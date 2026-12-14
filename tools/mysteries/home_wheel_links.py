"""Family Mysteries entry points (13 Dec 2026): the Home row and the Wheel card link, from solve-data.json.

    python3 -I tools/mysteries/home_wheel_links.py <archive-dir>

Home: one compact row "Family Mysteries" at the end of the home page (style id myst-home-css), as on the example archive.
Wheel: on the card of the person a question is about (its first family-tree link), an "Investigate in Family Mysteries"
link under the research note. Safe to run again.
"""
import sys, os, re, json
repo = sys.argv[1]
data = json.load(open(os.path.join(repo, 'tools', 'mysteries', 'solve-data.json'), encoding='utf-8'))
WORDS = {1: 'One question', 2: 'Two questions', 3: 'Three questions', 4: 'Four questions', 5: 'Five questions', 6: 'Six questions'}
n = len(data['questions'])
CSS = '''<style id="myst-home-css">
/* Family Mysteries entry (12 Dec 2026): one compact row under Discoveries. */
#myst { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 20px; margin: 0 0 28px; padding: 16px 20px; border: 1px solid var(--hair); border-radius: 16px; background: var(--paper, #fff); text-align: left; }
#myst h2 { margin: 0; font: 700 1.35rem/1.2 "Playfair Display", Georgia, serif; }
#myst h2 span { font: 600 15px Inter, system-ui, sans-serif; color: var(--muted); margin-left: 6px; }
#myst p { margin: 4px 0 0; color: var(--muted); font-size: 15px; }
#myst .myst-go { display: inline-flex; align-items: center; min-height: 46px; padding: 0 16px; border: 1px solid var(--ink); border-radius: 12px; background: #fff; color: var(--ink); font: 600 15px Inter, system-ui, sans-serif; text-decoration: none; }
#myst .myst-go:hover, #myst .myst-go:focus-visible { background: var(--ink); color: #fff; outline: none; }
@media (max-width: 760px) { #myst { padding: 16px; } #myst .myst-go { flex: 1 1 100%; justify-content: center; } }
</style>
'''
SEC = '''
    <section id="myst" aria-labelledby="myst-h">
      <div><h2 id="myst-h">Family Mysteries <span>Open questions</span></h2>
      <p>%s the records haven't settled yet, with each clue laid out, and who to ask for the missing records.</p></div>
      <a class="myst-go" href="mysteries.html">See the open questions</a>
    </section>
''' % WORDS.get(n, '%d questions' % n)
p = os.path.join(repo, 'index.html'); s = open(p, encoding='utf-8').read()
if 'id="myst-home-css"' not in s:
    s = s.replace('</head>', CSS + '</head>', 1)
s = re.sub(r'\n    <section id="myst" aria-labelledby="myst-h">.*?</section>\n', '\n', s, flags=re.S)
i = s.index('  </main>'); s = s[:i] + SEC.lstrip('\n') + '\n' + s[i:]
s = re.sub(r'\n{3,}(    <section id="myst")', r'\n\n\1', s)
open(p, 'w', encoding='utf-8').write(s)
# Wheel: "Solve a mystery" on the cards of the people the questions link to (wheel_solve_link.py, 14 Dec).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wheel_solve_link
wp, ws, m = wheel_solve_link.build(repo)
open(wp, 'w', encoding='utf-8').write(ws)
js = '%d people' % len(m)
print('home + wheel links:', n, 'questions;', js)
