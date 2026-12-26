#!/usr/bin/env python3
"""ADD-15DEC: an "Add something" button in every archive header (First Family Contributions, Halley 14 Dec 2026).
Byte-identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample (one look, Halley 11 Dec).
Appends one marked block to brand.js and brand.css (idempotent: an existing block is replaced).
  python3 tools/add_something_15dec.py          # install or refresh
  python3 tools/add_something_15dec.py --check  # exit 1 if missing or out of date
The button sits right before My account, in the same place and size on every page: inside the dark menu bar on a
computer, in the Home / Bigger text / Account row on a phone. It always shows and always says "Add something": signed
in on this device, /add/ opens the camera form; signed out, /add/ says to sign in or ask the keeper for an invite link.
"""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = r'''/* ADD-15DEC (Halley, 14 Dec 2026: "an immediately recognizable Add something action"). tools/add_something_15dec.py,
   same in all three archives. Always shown, before My account (under it, full width, below 375 px). */
(function () {
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>';
  function add() {
    if (document.querySelector(".ff-add")) return;
    var acct = document.querySelector(".ff-acct-w"); if (!acct) return false;
    var a = document.createElement("a"); a.className = "ff-add"; a.href = "add.html";   /* ADD-PAGE-26DEC: the family's own Add something page */
    a.innerHTML = ICON + '<span>Add something</span>'; a.title = 'Add something';
    acct.insertAdjacentElement("beforebegin", a);
    // keep it beside My account when the account button moves between the phone row and the menu bar
    new MutationObserver(function () { if (a.nextElementSibling !== acct && acct.parentElement) acct.insertAdjacentElement("beforebegin", a); })
      .observe(document.body, { childList: true, subtree: true });
    return true;
  }
  function go() { if (add() === false) setTimeout(go, 50); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
/* /ADD-15DEC */'''
CSS = r'''/* ADD-15DEC: Add something, before My account (tools/add_something_15dec.py, same in all three archives) */
html body a.ff-add { display: inline-flex; align-items: center; justify-content: center; gap: 6px; height: 44px; min-width: 44px; flex: none;
  padding: 0 14px; border-radius: 999px; border: 2px solid #b8c636; background: #cad942; color: #2a1a2c; text-decoration: none;
  font: 600 15px/1 Inter, system-ui, sans-serif; box-sizing: border-box; white-space: nowrap; }
html body a.ff-add svg { width: 18px; height: 18px; flex: none; }
html body a.ff-add:hover { background: #d7e45a; }
html body a.ff-add:focus-visible { outline: 3px solid #351F38; outline-offset: 2px; }
@media (min-width: 900px) { html body :is(header, .sitebar) a.ff-add { order: 4; } html body nav.site-nav > a.ff-add { order: 98; margin: 0 4px; padding: 0 10px; gap: 4px; }
  /* where the bar has no room left (about 900-960 px), it wraps inside itself rather than pushing the page sideways */
  html body nav.site-nav:has(> a.ff-add) { flex-wrap: wrap; justify-content: flex-end; row-gap: 4px; min-width: 0; flex-shrink: 1 !important; } }
@media (max-width: 899px) { html body :is(header, .sitebar) a.ff-add { order: -4 !important; } }
/* 375 px and wider: "+ Add" (the full words stay for screen readers): on a phone it fits the Home / Bigger text / Account
   row without moving Account; on a computer the menu bar keeps its one row (C5 FIX 1, 15 Dec) */
@media (min-width: 375px) { html body a.ff-add { padding: 0 12px; } html body a.ff-add span { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  html body a.ff-add::after { content: "Add"; } }
/* the narrowest phones (under 375 px). In the one-row header (.ffs-end: Bigger text, Add, Account; it never wraps) the
   short "+ Add" stays, so My account is never pushed off the screen, Bigger text included (06 F-as-a, 15 Dec).
   An older header that can wrap gives Add something its own whole row under Home, Bigger text and Account. */
@media (max-width: 374px) { html body .ffs-end > a.ff-add { padding: 0 12px; }
  html body .ffs-end > a.ff-add span { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  html body .ffs-end > a.ff-add::after { content: "Add"; }
  html body :is(header, .sitebar) a.ff-add:not(.ffs-end > *) { order: -3 !important; flex: 1 1 100%; } }
/* computers 900-1099 px with Bigger text: the menu bar and the one-row header share the width, so Add something shows
   its + alone (a 44 px round button, full words for screen readers and as a tooltip) and My account stays on screen (06 F-as-b) */
@media (min-width: 900px) and (max-width: 1099px) { html.ff-big body .ffs-end > a.ff-add { width: 44px; padding: 0; gap: 0; }
  html.ff-big body .ffs-end > a.ff-add::after { content: none; } }
/* /ADD-15DEC */'''
def put(path, block, start, end):
    p = ROOT / path; s = p.read_text(encoding="utf-8")
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    new = pat.sub(lambda m: block, s) if pat.search(s) else s.rstrip("\n") + "\n\n" + block + "\n"
    return p, s, new
check = "--check" in sys.argv; bad = 0
for path, block, start, end in [("brand.js", JS, "/* ADD-15DEC", "/* /ADD-15DEC */"), ("brand.css", CSS, "/* ADD-15DEC", "/* /ADD-15DEC */")]:
    p, s, new = put(path, block, start, end)
    if check:
        if s != new: print("OUT OF DATE", path); bad = 1
        else: print("ok", path)
    elif s != new: p.write_text(new, encoding="utf-8"); print("wrote", path)
    else: print("unchanged", path)
sys.exit(bad)
