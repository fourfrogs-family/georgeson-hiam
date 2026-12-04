"""Home page tidy from Halley's QC (4 Dec 2026, about 1:20 am), for both family sites.

1. The proven/probable note at the foot runs as wide as the cards and What's new (it was boxed at 720 px).
2. Calendar card, option A ("slim strip"): a small date leaf, today's lines on one row where they fit,
   and "Open the Calendar ›" at the right. About half its old height.
3. "Add to the archive", option A: the big block goes; a slim row sits in What's new, under the totals:
   "Have a photo, a paper or a date we are missing?" with the small line that nothing appears until it
   has been looked over, and the two buttons.

Run from the repo root: python3 -I tools/home/home_tidy_4dec.py
Safe to run twice.
"""
import re

p = 'index.html'
s = open(p, encoding='utf-8').read()
print(p)


def once(s, old, new, label):
    if new in s:
        print('  already:', label); return s
    assert s.count(old) == 1, f'{label}: target found {s.count(old)} times'
    print('  done:', label); return s.replace(old, new)


CSS = '''<style id="home-tidy-4dec">
  /* Calendar card as a slim strip (Halley, 4 Dec 2026) */
  #otd { align-items: center; gap: 14px; padding: 8px 16px 8px 10px; }
  #otd .leaf { width: 44px; align-self: center; }
  #otd .leaf .mo { font-size: 9px; padding: 3px 0 3px; }
  #otd .leaf .dd { height: 19px !important; padding: 4px 0 5px !important; font-size: 19px; }
  #otd .ln { display: inline-block !important; margin: 2px 22px 2px 0 !important; }
  #otd .ln + .ln { margin-top: 2px !important; }
  #otd .ln .sub { display: inline !important; margin: 0 0 0 6px !important; }
  #otd .ln .sub::before { content: "\\00B7\\00A0"; }
  #otd .otd-all { flex: none; font: 600 14px/1.3 Inter, system-ui, sans-serif; color: var(--ink); text-decoration: underline; text-decoration-color: #B9B1A2; text-underline-offset: 3px; padding: 10px 0; }
  @media (max-width: 640px) { #otd { flex-wrap: wrap; } #otd .lines { flex: 1 1 calc(100% - 60px); } #otd .otd-all { flex: 1 1 100%; padding: 4px 0 2px; } }
  /* "Add to the archive" as a slim row inside What's new */
  #add-row { display: flex; align-items: center; justify-content: space-between; gap: 10px 16px; flex-wrap: wrap; margin: 22px 0 0; padding: 10px 14px; border: 1px solid var(--hair); border-radius: 12px; background: var(--paper); }
  #add-row p { margin: 0; font: 500 15px/1.4 Inter, system-ui, sans-serif; color: var(--ink); }
  #add-row p span { display: block; margin-top: 2px; font: 400 13px/1.35 Inter, system-ui, sans-serif; color: var(--muted); }
  #add-row .add-btns { flex-wrap: nowrap; gap: 10px; }
  #add-row .add-btn { min-height: 44px; padding: 0 16px; font-size: 14.5px; }
  #add-row .add-btn:focus-visible { outline: 3px solid #351f38; outline-offset: 2px; }
  @media (max-width: 640px) { #add-row .add-btns { flex: 1 1 100%; } #add-row .add-btn { flex: 1 1 0; padding: 0 10px; } }
</style>
'''
if '<style id="home-tidy-4dec">' in s:
    s = re.sub(r'<style id="home-tidy-4dec">.*?</style>\n', CSS, s, flags=re.S); print('  refreshed: styles')
else:
    s = once(s, '</head>', CSS + '</head>', 'styles')

# 1. proof note width
s = re.sub(r'<div class="proof-foot" style="[^"]*">', '<div class="proof-foot" style="margin:28px 0 0">', s)
print('  done: proof note as wide as the page column')

# 2. calendar card link
s = once(s, '      <span class="lines"><span id="otd-list"></span></span>\n    </section>',
         '      <span class="lines"><span id="otd-list"></span></span>\n      <a class="otd-all" href="calendar.html">Open the Calendar ›</a>\n    </section>',
         'calendar card: Open the Calendar link')

# 3. Add to the archive -> a row in What's new
m = re.search(r'\n    <section id="add-to" aria-labelledby="add-h">.*?</section>\n', s, re.S)
if m:
    btns = re.search(r'<div class="add-btns">.*?</div>', m.group(0), re.S).group(0)
    s = s.replace(m.group(0), '\n')
    row = ('    <div id="add-row" role="group" aria-label="Add to the archive">\n'
           '      <p>Have a photo, a paper or a date we are missing?<span>Nothing appears on the site until it has been looked over.</span></p>\n'
           '      ' + btns + '\n    </div>\n')
    t = re.search(r'    <div class="wn-tally">.*?\n    </div>\n', s, re.S)
    assert t, 'totals not found'
    s = s.replace(t.group(0), t.group(0) + row, 1)
    print('  done: Add to the archive is a row in What\'s new')
else:
    assert 'id="add-row"' in s; print('  already: Add to the archive row')

open(p, 'w', encoding='utf-8').write(s)
print('Home tidy done.')
