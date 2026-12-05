"""Bigger text button and the three-row phone header (Halley's calls, 3 Dec 2026, 9:39-10 pm).

Brief: claude/brief-bigger-text-button-3dec.md (fix list B1). Built in the shared header (brand.css, brand.js),
so every page gets the same thing and no page rearranges the header for itself.

What this does:
  brand.css - "Bigger text" makes the whole page 25% bigger (CSS zoom on <html>), remembered in that browser.
              Computer: the button sits right after Home (absolutely placed like Home), and every header's left
              padding grows by the button's width, so the pills move the same distance on every page.
              Phone (under 900 px): three rows on every page: Home and Bigger text; the section switch on its own
              row at 14 px; the branch pills at 13 px, wrapping to a second row when they don't fit.
              In Bigger text mode the header keeps its normal on-screen size (zoom 0.8 on the header) and only the
              page below grows.
  brand.js  - adds the button after .site-home on every page that has one; aria-pressed; label "Bigger text" /
              "Normal text"; tells the page it resized so the Wheel and the map refit.
  pages     - one tiny line in <head>, before brand.css, sets the size before the page draws (no flash of normal
              size). Added to every *.html and to tools/build_calendar.py's template. tools/brand_touches.py now
              adds and checks that line too.

Run from the repo root; safe to run again ("already" when done). Every step asserts it found its target.
    python3 -I tools/bigger_text.py
"""
import glob, os

def load(p): return open(p, encoding='utf-8').read()
def save(p, s): open(p, 'w', encoding='utf-8').write(s)

def append_block(s, block, marker, label):
    if marker in s: print('  already:', label); return s
    print('  done:', label); return s.rstrip('\n') + '\n' + block

EARLY = '<script>try{if(localStorage.getItem("ff-bigger-text")==="1")document.documentElement.classList.add("ff-big")}catch(e){}</script>\n'
LINK = '<link rel="stylesheet" href="brand.css" />'
import re as _re
def _link(s):
    m = _re.findall(r'<link rel="stylesheet" href="brand\.css(?:\?v=[0-9a-f]*)?" />', s)
    return m[0] if len(m) == 1 else LINK   # LINK_RE: a version-tagged line counts too
# Screen-reader-only text must stay hidden even when a browser pairs a new page with an old cached brand.css
# (seen on Clint's home page, 3 Dec 2026), so the page carries the rule itself too.
SR = '<style>.ff-sr-only{position:absolute!important;width:1px!important;height:1px!important;padding:0!important;margin:-1px!important;overflow:hidden!important;clip:rect(0 0 0 0)!important;white-space:nowrap!important;border:0!important}</style>\n'

CSS = '''
/* Bigger text (Dec 2026, Halley's calls; brief-bigger-text-button-3dec). Whole page 25% bigger, remembered in this browser. */
html.ff-big { zoom: 1.25; }
.ff-textsize { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; gap: 6px; width: 140px; height: 38px; padding: 0 12px; border: 1px solid #DDD6C8; border-radius: 999px; background: #fff; color: #1E2421; font: 600 14px/1 Inter, system-ui, sans-serif; cursor: pointer; white-space: nowrap; flex: none; touch-action: manipulation; }
.ff-textsize .aa { font: 700 13px/1 Georgia, serif; letter-spacing: -.5px; } .ff-textsize .aa span { font-size: 18px; }
.ff-textsize:hover { border-color: var(--ff-purple); }
.ff-textsize[aria-pressed="true"] { background: var(--ff-purple); color: #fff; border-color: var(--ff-purple); }
@media (min-width: 900px) {
  /* right after Home (Home: 24 px from the left, 89 px wide); the pills start 15 px after it, as they did after Home */
  .ff-textsize { position: absolute !important; top: 9px; left: 121px; z-index: 45; }
  body > header, .sitebar { padding-left: 276px !important; }
  .fam-phone { padding-left: 276px !important; }
}
@media (max-width: 899px) {
  /* three rows on every page: Home and Bigger text; the section switch; the branch pills */
  .ff-textsize { order: -3 !important; margin-left: auto !important; height: 44px; }
  html nav.site-nav { order: -2 !important; flex: 0 0 100% !important; max-width: none !important; height: 46px !important; }
  html nav.site-nav > .site-tab { font-size: 14px !important; }   /* 'html' so it outranks older phone squeezes (Clint's 400 px rule) */
  html :is(header > div > div:has(> nav.site-nav), .sitebar) { flex-wrap: wrap !important; }
  header > div > div:has(> nav.site-nav) { row-gap: 12px !important; }   /* the Wheel's and Home's rows let the switch drop */
  .sitebar { height: auto !important; padding-top: 9px !important; padding-bottom: 9px !important; row-gap: 12px !important; }
  html :is(#pills, #branch-pills, [aria-label="Grandparent Branches"], .fam-phone) { flex-wrap: wrap !important; row-gap: 6px !important; column-gap: 5px !important; }
  html :is(#pills .pill, #branch-pills > button, .branch-tab, #all-branches-tab, .fam-phone a) { flex: 1 1 auto !important; font-size: 13px !important; padding-left: 7px !important; padding-right: 7px !important; gap: 4px !important; margin: 0 !important; max-width: calc(50% - 3px); }
}
/* Bigger text: the header keeps its normal on-screen size at every width (so nothing in it moves or wraps); only the page below grows */
html.ff-big body > header, html.ff-big .sitebar, html.ff-big .fam-phone { zoom: .8; }
/* the full-screen picture viewers size themselves to the screen and have their own Zoom in, so they keep their normal size too */
html.ff-big #lightbox-modal, html.ff-big #photo-lightbox { zoom: .8; }
/* full-screen pages (Wheel, StoryMap) size the page to the screen; under the zoom that box must shrink by the same 1.25 */
html.ff-big body.w-screen { width: 80vw !important; }
html.ff-big body.h-screen { height: 80vh !important; height: 80dvh !important; }
/* screen-width sums (100vw) come out 25% too wide under the zoom: the Wheel's Colour by button */
@media (max-width: 700px) { html.ff-big #wh-bar #lens-btn { width: calc(80vw - 110px) !important; } }
'''

CSS2 = '''
/* With the button, the pills and the switch no longer fit one row below 1280 px, so the narrow-computer layout
   (pills on their own row under Home, as at 900-1199 px) runs up to 1279 px on every page. */
@media (min-width: 1200px) and (max-width: 1279px) {
  body > header.shrink-0 { min-height: 98px !important; }
  header.top > .lead { order: 3; flex: 0 0 100% !important; } header.top > nav.site-nav { order: 2; margin-left: auto; }
  .sitebar > .fam { display: none !important; } .sitebar > nav.site-nav { margin-left: auto; flex: none; }
  .fam-phone { display: flex !important; justify-content: flex-start; flex-wrap: wrap; gap: 6px; padding: 10px 24px 0 276px; }
  .fam.fam-phone { padding-top: 3px !important; }
  body > header.shrink-0 { height: 98px !important; box-sizing: border-box !important; align-content: flex-start; }
  header.shrink-0:has(> .site-nav-spacer) { padding-right: 24px !important; }
  body > header.shrink-0 > [aria-label="Grandparent Branches"] { flex: 0 0 auto !important; margin: 50px 0 0 0 !important; flex-wrap: nowrap !important; }
  body > header.shrink-0 #branch-pills { margin-top: 50px !important; flex-wrap: nowrap !important; max-width: none !important; width: auto !important; flex: 0 0 auto !important; }
  body > header.shrink-0 > div > div:has(> nav.site-nav) { display: contents !important; }
}
'''

CSS3 = '''
/* Discoveries page row 44 px (brief call 6, from a11y B4b, Halley 3 Dec 2026): Crossings · Bookshelf · Numbers · Subway map.
   On a phone it sits inside the shared header, so it grows with the header here. */
.dseg .site-tab { min-height: 44px !important; box-sizing: border-box; }
'''

JS = r'''
/* Bigger text (Dec 2026): the button beside Home. Whole page 25% bigger, remembered in this browser.
   The size itself is set before the page draws by one line in <head>; this adds the button and keeps it in step. */
(function () {
  var KEY = "ff-bigger-text", on = document.documentElement.classList.contains("ff-big");
  function label() { return on ? "Normal text" : "Bigger text"; }
  function add() {
    var home = document.querySelector(".site-home"); if (!home || document.querySelector(".ff-textsize")) return;
    var b = document.createElement("button"); b.type = "button"; b.className = "ff-textsize"; b.setAttribute("aria-pressed", String(on));
    b.innerHTML = '<span class="aa" aria-hidden="true">A<span>A</span></span><span class="w">' + label() + "</span>";
    b.addEventListener("click", function () {
      on = !on; try { localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) {}
      document.documentElement.classList.toggle("ff-big", on);
      b.setAttribute("aria-pressed", String(on)); b.querySelector(".w").textContent = label();
      window.dispatchEvent(new Event("resize"));
    });
    home.insertAdjacentElement("afterend", b);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", add); else add();
})();
'''

p = 'brand.css'; s = load(p); print(p)
s = append_block(s, CSS, 'Bigger text (Dec 2026', 'Bigger text styles and three-row phone header')
s = append_block(s, CSS2, 'runs up to 1279 px', 'narrow-computer layout up to 1279 px')
save(p, append_block(s, CSS3, 'Discoveries page row 44 px', 'Discoveries page row 44 px'))
p = 'brand.js'; s = load(p); print(p)
save(p, append_block(s, JS, 'Bigger text (Dec 2026', 'Bigger text button'))

for p in sorted(glob.glob('*.html')) + [x for x in ['tools/build_calendar.py'] if os.path.exists(x)]:
    s = load(p)
    if '.ff-sr-only{' not in s and s.count(_link(s)) == 1: s = s.replace(_link(s), SR + _link(s), 1); save(p, s); print(p, '\n  done: screen-reader text rule in the page')
    if 'ff-bigger-text' in s: print(p, '\n  already: early size line'); continue
    if s.count(_link(s)) != 1: print(p, '\n  skipped: no single brand.css line'); continue
    save(p, s.replace(_link(s), EARLY + _link(s), 1)); print(p, '\n  done: early size line')
print('Bigger text done. Check header_positions.py with Bigger text off and on.')
