"""Home page wasted-space cuts W1-W4 (owner's go, 4 Dec 2026; claude/wasted-space-check-4dec.md).
usage: python3 tools/home/space_tidy_4dec.py index.html [harris]      (safe to run twice)
- W1: the line under the title ("A living archive that grows...") is removed.
- W2: the three tiles keep their picture, name and "Open the ..." link; the small-capitals line and the description go
      (the phone tiles already hid them).
- W3 (pages with Discoveries on Home): the paragraph is one short line, and the three buttons share one row at every
      width (on a phone the icon sits above the word; each button at least 44 px tall). The fun-fact box shrinks with it.
- W4: the proof note at the foot is slimmer (smaller seal, less padding). With 'harris', the last What's new line on
      Clint's site, which repeated the proof note, is removed.
Also: two stray NUL bytes in the On this day CSS (a middle dot written as "\\0" + "0B7") become the CSS escapes
"\\00B7\\00A0" they were meant to be."""
import re, sys
p = sys.argv[1]; harris = 'harris' in sys.argv[2:]
s = open(p, encoding='utf-8').read()
n0 = len(s)
s = s.replace('"\x00B7\x00A0"', '"\\00B7\\00A0"')                         # NUL fix
s = re.sub(r'\n?\s*<p class="lede">[^<]*</p>', '', s, count=1)              # W1
s = s.replace('<p>Three playful ways into the family: every ocean crossing as a boat race, the family stories as books on a shelf, and charts you can play with.</p>',
              '<p>Boat races, a shelf of stories and charts to play with.</p>')  # W3 words
if harris:
    s = re.sub(r"\n?\s*<li>Built from John Harris's family tree\. Each link between generations is rated proven, probable or a working theory\.</li>", '', s)
CSS = """<style id="space-tidy-css">
  /* Wasted-space cuts W2-W4 (owner's go, 4 Dec 2026). */
  .cards .card .eyebrow, .cards .card p { display: none !important; }
  .cards .card h2 { margin-bottom: 6px !important; }
  .disc-links { flex-wrap: nowrap !important; gap: 8px !important; }
  .disc-links a { flex: 1 1 auto !important; min-width: 0; justify-content: center; text-align: center; padding: 0 10px !important; line-height: 1.2; white-space: nowrap; gap: 6px !important; }
  #disc p { margin-bottom: 12px !important; }
  @media (max-width: 760px) {
    .disc-links a { flex: 1 1 0 !important; flex-direction: column; gap: 4px !important; padding: 8px 4px !important; min-height: 44px; font-size: 13px !important; white-space: normal; }
  }
  .proof-foot .proof-note { padding: 8px 14px !important; margin-top: 8px !important; margin-bottom: 16px !important; font-size: 15px !important; }
  .proof-foot .proof-note svg.seal { width: 26px !important; height: 28px !important; }
</style>"""
s = re.sub(r'<style id="space-tidy-css">.*?</style>\n?', '', s, flags=re.S)
if s.count('</head>') != 1: sys.exit('space_tidy_4dec.py: no single </head> in ' + p)
s = s.replace('</head>', CSS + '\n</head>', 1)
open(p, 'w', encoding='utf-8').write(s); print('ok', p, len(s) - n0, 'chars')
