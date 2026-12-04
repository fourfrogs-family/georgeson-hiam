"""Round 7a: accessibility fixes that change nothing for a visitor who taps or clicks (3 Dec 2026).

From the a11y audit (axe-core + keyboard walk-throughs, 1440 px and 393 px). Fix list: claude/a11y-round7-fix-list.md.
Round 7b (text size, tap targets, Wheel name size) needs Halley's pick from drawn options first and is NOT in here.

What this does:
  A7.1 brand.css  - a visible focus ring for keyboard users on every control (purple; lime on dark areas), replacing
                    the many `outline: none` rules that left Home, the Wheel search box, the generations menu and the
                    Wheel's document thumbnails with no ring. Only shows when moving with the keyboard (:focus-visible),
                    plus text fields when tapped (as today, purple instead of blue).
  A7.2 brand.css  - honour the phone's "reduce motion" setting for CSS animations and transitions on every page.
  A7.3 brand.js   - the picture viewer and pop-ups (Wheel, StoryMap): focus moves into them when they open, Tab stays
                    inside, Esc closes the StoryMap viewer (it had no Esc), and focus goes back to the button that
                    opened them when they close. They are announced
                    as pop-ups (role=dialog). Choosing a person on the Wheel moves focus to their card's name.
  A7.4 brand.js   - the viewer's picture carries its heading as its alt text (was empty).
  A7.5 brand.js   - Wheel animations (d3) skip their motion when "reduce motion" is on.
  A7.6 calendar   - day numbers with nothing recorded go from 2.6:1 to 4.9:1 contrast (#9AA19C -> #6B736E),
                    in calendar.html and its generator tools/build_calendar.py.
  A7.7 wheel      - a name on a coloured wedge switches to whichever of near-black or white reads better when its
                    colouring's own text colour reads below 4.5:1 (worst case 2.97:1 -> 4.0:1). Mid-tone wedge colours
                    that neither reaches 4.5:1 on are left for Round 7b (a colour change Halley sees first).
  A7.8 wheel, storymap - a hidden main heading for screen readers ("Family wheel", "StoryMap").
  A7.9 storymap   - the branch pills are marked as a group of toggles, not as tabs (screen readers were told
                    "tab 1 of 0"); its three layout rules follow the new mark-up so nothing moves.
  A7.10 storymap  - the viewer's close button is named "Close" (was read as "times").
  A7.11 home      - the "On this day" leaf and the fun-fact number are named by what they show ("Open the calendar on
                    Dec 3", "68 (more fun facts)"), so a voice command naming them works. Also in tools/home/otd_card.py
                    and tools/home/home_tidy.py.

Works on every family site (trial pages and Discoveries are patched only where they exist). Run from the repo root;
safe to run again (each step says "already" when done). Every step asserts it found its target.
    python3 -I tools/a11y_round7.py
"""
import os

def load(p): return open(p, encoding='utf-8').read()
def save(p, s): open(p, 'w', encoding='utf-8').write(s)

def swap(s, old, new, label, count=1):
    if new in s: print('  already:', label); return s
    n = s.count(old)
    assert n == count, f'{label}: target found {n} times (expected {count})'
    print('  done:', label); return s.replace(old, new)

def append_block(s, block, marker, label):
    if marker in s: print('  already:', label); return s
    print('  done:', label); return s.rstrip('\n') + '\n' + block

# ---------------------------------------------------------------- brand.css
CSS = '''
/* a11y Round 7 (Dec 2026). A7.1: a visible focus ring for keyboard users on every control, whatever the page set.
   Shows only when moving with the keyboard (and in text fields), so taps and clicks look as before. */
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible,
summary:focus-visible, [tabindex]:focus-visible, [role="button"]:focus-visible {
  outline: 3px solid #351f38 !important; outline-offset: 2px !important;
}
.ff-band :focus-visible, .zoom-box :focus-visible, #photo-lightbox [class*="bg-ink"] :focus-visible { outline-color: #cad942 !important; }
/* A7.8: text for screen readers only. */
.ff-sr-only { position: absolute !important; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
/* A7.2: the phone's "reduce motion" setting turns off CSS movement on every page. */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; scroll-behavior: auto !important; }
}
'''

# ---------------------------------------------------------------- brand.js
JS = r'''
/* a11y Round 7 (Dec 2026): keyboard and screen-reader help for the viewer and pop-ups. Works on any page that has them;
   does nothing on pages that don't. A7.3 focus in and back, A7.4 picture alt text, A7.5 reduced motion for d3. */
(function () {
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  // A7.5: d3 transitions (the Wheel) run instantly when the visitor asked for less motion.
  if (reduce && window.d3 && d3.transition && d3.transition.prototype) {
    var tp = d3.transition.prototype, dur = tp.duration, del = tp.delay;
    tp.duration = function () { return arguments.length ? dur.call(this, 0) : dur.call(this); };
    tp.delay = function () { return arguments.length ? del.call(this, 0) : del.call(this); };
  }
  var lastAct = 0;
  ["keydown", "pointerdown"].forEach(function (t) { document.addEventListener(t, function () { lastAct = Date.now(); }, true); });
  function visible(el) { return !!el && !el.classList.contains("hidden") && getComputedStyle(el).display !== "none" && el.getClientRects().length > 0; }
  function focusables(el) {
    return [].slice.call(el.querySelectorAll('a[href],button,input,select,textarea,[tabindex]:not([tabindex="-1"])'))
      .filter(function (x) { return !x.disabled && x.getClientRects().length > 0 && getComputedStyle(x).visibility !== "hidden"; });
  }
  // A7.3: the viewer and pop-ups. [box, title id, first control to focus]
  var MODALS = [["lightbox-modal", "lb-title", "lb-close"], ["photo-lightbox", "lightbox-title", "lightbox-close-btn"],
                ["share-modal", "share-title", null], ["people-modal", null, null]];
  var open = [];
  function setup() {
    MODALS.forEach(function (m) {
      var el = document.getElementById(m[0]); if (!el) return;
      var box = el.querySelector('[role="dialog"]') || el;
      if (!box.getAttribute("role")) box.setAttribute("role", "dialog");
      box.setAttribute("aria-modal", "true");
      if (m[1] && document.getElementById(m[1]) && !box.getAttribute("aria-labelledby")) box.setAttribute("aria-labelledby", m[1]);
      var was = visible(el), opener = null;
      new MutationObserver(function () {
        var now = visible(el); if (now === was) return; was = now;
        if (now) {
          opener = document.activeElement; open.push(el);
          setTimeout(function () {
            var first = (m[2] && document.getElementById(m[2])) || focusables(el)[0];
            if (first && !el.contains(document.activeElement)) first.focus();
          }, 60);
        } else {
          open = open.filter(function (x) { return x !== el; });
          if (opener && document.contains(opener) && opener.getClientRects().length) opener.focus();
          opener = null;
        }
      }).observe(el, { attributes: true, attributeFilter: ["class", "style", "hidden"] });
    });
    // Tab stays inside the pop-up that is open.
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Tab" || !open.length) return;
      var el = open[open.length - 1], f = focusables(el); if (!f.length) return;
      var a = f[0], z = f[f.length - 1];
      if (!el.contains(document.activeElement)) { e.preventDefault(); a.focus(); }
      else if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    });
    // Esc closes the viewer on pages whose viewer had no Esc of its own (the StoryMap). Pages that already close it
    // on Esc have hidden it by now, so this does nothing there.
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !open.length) return;
      var el = open[open.length - 1]; if (!visible(el)) return;
      var m = MODALS.filter(function (x) { return x[0] === el.id; })[0], c = m && m[2] && document.getElementById(m[2]);
      if (c) c.click();
    });
    // A7.4: the viewer's picture is described by its heading.
    [["lb-img", "lb-title"], ["lightbox-img", "lightbox-title"]].forEach(function (p) {
      var img = document.getElementById(p[0]), t = document.getElementById(p[1]); if (!img || !t) return;
      function sync() { img.alt = (t.textContent || "").trim() || "Family record"; }
      new MutationObserver(sync).observe(img, { attributes: true, attributeFilter: ["src"] });
      new MutationObserver(sync).observe(t, { childList: true, characterData: true, subtree: true });
    });
    // A7.3: choosing a person on the Wheel (from search or a wedge) moves focus to their card's name.
    if (typeof window.selectAncestor === "function" && document.getElementById("dossier-content")) {
      var sa = window.selectAncestor;
      window.selectAncestor = function () {
        var r = sa.apply(this, arguments), userAct = Date.now() - lastAct < 800;
        if (userAct) setTimeout(function () {
          var h = document.querySelector("#dossier-content h1, #dossier-content h2, #dossier-content h3");
          if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
        }, 120);
        return r;
      };
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", setup); else setup();
})();
'''

p = 'brand.css'; s = load(p); print(p)
s = append_block(s, CSS, 'a11y Round 7', 'A7.1, A7.2, A7.8 focus ring, reduced motion, sr-only')
save(p, s)

p = 'brand.js'; s = load(p); print(p)
s = append_block(s, JS, 'a11y Round 7', 'A7.3, A7.4, A7.5 viewer focus, alt text, d3 reduced motion')
save(p, s)

# ---------------------------------------------------------------- Calendar and its generator
for p in ['calendar.html', 'tools/build_calendar.py']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = load(p); print(p)
    s = swap(s, '.day.none .n { color:#9AA19C; font-weight:600; }',
                '.day.none .n { color:#6B736E; font-weight:600; }  /* a11y A7.6: 4.9:1, was 2.6:1 */',
             'A7.6 empty-day number contrast')
    save(p, s)

# ---------------------------------------------------------------- Wheel (and its trial copy)
WEDGE_OLD = '    function getWedgeTextColor(slot) {\n      if (!slot.person) return \'#8B8376\';'
WEDGE_NEW = '''    // a11y A7.7: a name always reads at 4.5:1 or better on its wedge; near-black or white when the colouring's own
    // text colour would read worse.
    function a11yLum(c) {
      c = String(c || '').trim(); let r, g, b, m;
      if ((m = c.match(/^#([0-9a-f]{3})$/i))) { [r, g, b] = m[1].split('').map(x => parseInt(x + x, 16)); }
      else if ((m = c.match(/^#([0-9a-f]{6})/i))) { r = parseInt(m[1].slice(0, 2), 16); g = parseInt(m[1].slice(2, 4), 16); b = parseInt(m[1].slice(4, 6), 16); }
      else if ((m = c.match(/^rgba?\\(([^)]+)\\)/i))) { [r, g, b] = m[1].split(',').map(parseFloat); }
      else return null;
      const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
      return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
    }
    function a11yRatio(a, b) { const x = a11yLum(a), y = a11yLum(b); return x == null || y == null ? null : (Math.max(x, y) + .05) / (Math.min(x, y) + .05); }
    function getWedgeTextColor(slot) {
      const fg = getWedgeTextColorBase(slot), bg = getWedgeFill(slot), r = a11yRatio(fg, bg);
      if (r == null || r >= 4.5) return fg;
      return a11yRatio('#1E2421', bg) >= a11yRatio('#FFFFFF', bg) ? '#1E2421' : '#FFFFFF';
    }
    function getWedgeTextColorBase(slot) {
      if (!slot.person) return '#8B8376';'''
for p in ['wheel.html', 'wheel-trial-order.html']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = load(p); print(p)
    s = swap(s, WEDGE_OLD, WEDGE_NEW, 'A7.7 readable names on every colouring')
    s = swap(s, '    <main class="flex-1 flex flex-col min-w-0 relative bg-parchment">\n',
                '    <main class="flex-1 flex flex-col min-w-0 relative bg-parchment">\n      <h1 class="ff-sr-only">Family wheel</h1>\n',
             'A7.8 hidden main heading')
    save(p, s)

# ---------------------------------------------------------------- StoryMap (and its trial copy)
for p in ['storymap.html', 'storymap-trial-order.html']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = load(p); print(p)
    s = swap(s, 'role="tablist" aria-label="Grandparent Branches"', 'role="group" aria-label="Grandparent Branches"',
             'A7.9 pills are a group, not tabs')
    s = swap(s, 'header > div[role="tablist"] { flex:0 0 100%; }', 'header > div[aria-label="Grandparent Branches"] { flex:0 0 100%; }',
             'A7.9 layout rule 1 follows the mark-up')
    s = swap(s, 'body>header.shrink-0>[role=tablist]{margin-top:-2px}', 'body>header.shrink-0>[aria-label="Grandparent Branches"]{margin-top:-2px}',
             'A7.9 layout rule 2 follows the mark-up')
    s = swap(s, 'body > header.shrink-0 > [role=tablist] { flex:0 0 auto !important;', 'body > header.shrink-0 > [aria-label="Grandparent Branches"] { flex:0 0 auto !important;',
             'A7.9 layout rule 3 follows the mark-up')
    s = swap(s, '<button type="button" id="lightbox-close-btn" class=', '<button type="button" id="lightbox-close-btn" aria-label="Close" class=',
             'A7.10 close button named')
    s = swap(s, '    <main class="flex-1 flex flex-col h-[54vh] lg:h-full bg-[#E5E9EC] min-h-0">\n',
                '    <main class="flex-1 flex flex-col h-[54vh] lg:h-full bg-[#E5E9EC] min-h-0">\n      <h1 class="ff-sr-only">StoryMap</h1>\n',
             'A7.8 hidden main heading')
    assert 'role="tablist"' not in s and '[role=tablist]' not in s, f'{p}: a tablist reference is left'
    save(p, s)

# ---------------------------------------------------------------- Home and its generators
# A7.11: a link's spoken name holds the words it shows, so "tap 3 December" or "tap 68" works by voice.
LEAF_OLD = '<a class="leaf" id="otd-leaf" href="calendar.html" aria-label="Open the calendar on this day"><span class="mo" id="otd-mo"></span>'
LEAF_NEW = '<a class="leaf" id="otd-leaf" href="calendar.html"><span class="ff-sr-only">Open the calendar on </span><span class="mo" id="otd-mo"></span>'
NUM_OLD = 'href="discoveries.html" aria-label="More fun facts" title="More fun facts"><small id="disc-pre"></small><b id="disc-n"></b></a>'
NUM_NEW = 'href="discoveries.html" title="More fun facts"><small id="disc-pre"></small><b id="disc-n"></b><span class="ff-sr-only"> (more fun facts)</span></a>'
for p in ['index.html', 'tools/home/otd_card.py', 'tools/home/home_tidy.py']:
    if not os.path.exists(p): print(p, 'not on this site: skipped'); continue
    s = load(p); print(p)
    if p != 'tools/home/home_tidy.py': s = swap(s, LEAF_OLD, LEAF_NEW, 'A7.11 date leaf named by its date')
    if p != 'tools/home/otd_card.py':
        if 'id="disc-num"' not in s: print('  skipped: no fun-fact card on this site')
        else: s = swap(s, NUM_OLD, NUM_NEW, 'A7.11 fun-fact number named by its number')
    save(p, s)
print('Round 7a done. Next: run the audit, header_positions.py before/after, brand_touches.py.')
