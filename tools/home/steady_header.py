"""Steady StoryMap header: the branch pills sit where they sit on the Wheel, so switching pages does not hop.
usage: python3 steady_header.py storymap.html
Moved here from otd_card.py on 3 Dec 2026 (owner's yes). Measure first on a customer site
(tools/phone_test/header_positions.py at 1440, 1024 and 393 px) and add it only where there is a gap."""
import sys, re
HDR = """<style id="hdr-steady-css">
  /* pills sit where they sit on the Wheel, so switching pages does not hop */
  @media(max-width:1199px){body>header.shrink-0{align-content:flex-start}}
  @media(min-width:1200px){body>header.shrink-0>[role=tablist]{margin-top:-2px}}
</style>"""
def storymap(path):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<style id="hdr-steady-css">.*?</style>\n?', '', s, flags=re.S)
    if '</head>' not in s: sys.exit('steady_header.py: no </head> in ' + path)
    s = s.replace('</head>', HDR + '\n</head>', 1)
    open(path, 'w', encoding='utf-8').write(s)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        storymap(p); print('ok', p)
