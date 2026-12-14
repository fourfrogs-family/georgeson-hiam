#!/usr/bin/env python3
"""Open-book flow: a long story runs on to the right-hand page (Halley, 14 Dec 2026).

On a computer the open book is two pages. When the story, "People in this story", "Back then" and the
year line don't fit on the left page, they continue at the top of the right page instead of running off
the bottom. With no picture, the right page gives the story the room and the big year shrinks to a small
line; with a picture, the text comes first and the picture moves to the bottom, shrinking to fit.
It re-flows on resize, on Bigger text and when pictures load. Phones (one page) are unchanged.

Same file in harris-ledford-archive, georgeson-hiam and mustermann-vandersample; change all 3 together.
Usage: python3 tools/stories/openbook_flow.py [--check]
"""
import sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
F = ROOT / 'discoveries.html'
CSS_A, CSS_B = '/*OPENBOOK-FLOW-CSS*/', '/*/OPENBOOK-FLOW-CSS*/'
JS_A, JS_B = '  /*OPENBOOK-FLOW-JS*/', '  /*/OPENBOOK-FLOW-JS*/'
HOOK_AT = "stage.hidden = false; document.body.classList.add('reading');"
OLD_HOOK_AT = "stage.appendChild(out);   // F6: the way out sits below the book, outside the page (owner, 3 Dec)"
HOOK = "\n    bookFlow(el);   // a long story runs on to the right-hand page (tools/stories/openbook_flow.py)"
JS_AT = '  /*STORY-PEOPLE-JS:'

CSS = CSS_A + r"""
/* A long story runs on to the right-hand page (tools/stories/openbook_flow.py, Halley 14 Dec 2026) */
.openbook.measuring .page, .openbook.measuring .pic { min-height:0 !important; align-self:start; }
.openbook.measuring .page .pfoot { margin-top:16px; }
.openbook .pic.flowed { display:flex; flex-direction:column; min-height:100%; }
.openbook .pic.flowed .spill { text-align:left; }
.openbook .pic .spill > :first-child { margin-top:0; border-top:0; padding-top:0; }
.openbook .pic .spill p { font:400 16px/1.6 Georgia,'Times New Roman',serif; color:#2B241B; text-align:left; }
.openbook .pic .spill > p.cont { margin:0; }
.openbook .pic .spill .backthen p { margin:0 0 4px; font-size:15px; line-height:1.5; }
.openbook .pic .spill .backthen p.src { font:400 13px/1.45 Inter,sans-serif; color:#4a4250; }
.openbook .pic .spill p a.who { color:inherit; text-decoration:underline; text-decoration-color:var(--c, #4a4250); text-decoration-thickness:1.5px; text-underline-offset:2px; }
.openbook .pic.flowed:not(.blank) .spill + button.open { margin-top:auto; padding-top:14px; }
.openbook .pic:not(.blank) > button.open:first-of-type { margin-top:auto; }   /* a picture sits just above its caption, the same distance from the foot of the page every time */
.openbook .pic.flowed:not(.blank) > .pfoot { margin-top:8px; }
.openbook .pic.blank.flowed { align-items:stretch; }
/* The year and branch sit in one place on every story: beside the place, under the title (Halley, 14 Dec 2026) */
.openbook .where { flex-wrap:wrap; row-gap:2px; }
.openbook .where > .yb { margin-left:8px; font:600 12px/1.3 Inter,sans-serif; letter-spacing:.07em; text-transform:uppercase; color:#4a4250; }
.openbook .where > .yb:first-child { margin-left:0; }
.openbook .where > .yb::before { content:''; display:inline-block; width:9px; height:9px; margin-right:7px; border-radius:999px; background:var(--c); box-shadow:inset 0 0 0 1px rgba(42,26,44,.5); vertical-align:0; }
/* "No picture yet" and the share button sit the same distance from the foot of the page on every story;
   the story's run-on text, when there is one, fills the page above them */
@media (min-width:641px) {
.openbook .pic.blank { display:flex; flex-direction:column; justify-content:flex-start; min-height:100%; padding:0 12px 6px; }
.openbook .pic.blank.flowed { padding:0 0 6px; }
.openbook .pic.blank .by { margin-top:auto; padding-top:14px; font-size:48px; text-align:center; align-self:center; }
.openbook .pic.blank > p { margin-top:6px; align-self:center; text-align:center; }
.openbook .pic.blank > .btn { align-self:center; margin-top:12px; }
.openbook .pic.blank.tight .by, .openbook .pic.blank.tight > p { display:none; }
.openbook .pic.blank.tight > .btn { margin-top:auto; }
}
@media (max-width:640px) { #bookstage .openbook.opened { display:block; } }   /* on a phone the pages stack, so the story never runs under the picture page */
@media (min-width:641px) { #bookstage .openbook { width:min(1000px, max(calc(100% - 190px), min(100%, 760px))); } }   /* the Previous and Next arrows never cover the story */
@media (min-width:641px) { #bookstage .openbook.opened > .page, #bookstage .openbook.opened > .pic { grid-row:1 / -1; } }   /* both pages run the full height of the book */
""" + CSS_B + "\n"

JS = JS_A + r"""
  // A long story runs on to the right-hand page instead of off the bottom (Halley, 14 Dec 2026).
  // Re-flowing rebuilds the pages, so keyboard focus is put back on the same title or link afterwards.
  function bookFlow(el) {
    if (!el || !el.isConnected) return;
    var fa = document.activeElement, fk = null;
    if (fa && fa !== el && el.contains(fa)) fk = [fa.tagName, fa.textContent, fa.getAttribute('href')];
    bookFlowRun(el);
    if (fk && !el.contains(document.activeElement)) {
      var hit = Array.prototype.filter.call(el.querySelectorAll(fk[0]), function (n) { return n.textContent === fk[1] && n.getAttribute('href') === fk[2]; })[0];
      if (hit) hit.focus({ preventScroll: true });
    }
  }
  function bookFlowRun(el) {
    var page = el.querySelector('.page'), pic = el.querySelector('.pic');
    if (!page || !pic) return;
    if (el.ffPage == null) {   // the year and branch line moves up beside the place, under the title, on every story
      var yb = page.querySelector(':scope > .pfoot.k');
      if (yb) {
        var where = page.querySelector(':scope > .where');
        if (!where) { where = document.createElement('div'); where.className = 'where'; page.querySelector('h3').insertAdjacentElement('afterend', where); }
        yb.className = 'yb'; where.appendChild(yb);
      }
    }
    if (el.ffPage == null) el.ffPage = page.innerHTML;
    var old = pic.querySelector('.spill'); if (old) old.remove();
    if (page.innerHTML !== el.ffPage) page.innerHTML = el.ffPage;
    pic.classList.remove('flowed', 'tight');
    var imgs = pic.querySelectorAll('img');
    Array.prototype.forEach.call(imgs, function (im) { im.style.maxHeight = ''; });
    if (window.innerWidth <= 640) return;   // a phone shows one page that scrolls
    el.classList.add('measuring');
    var cs = getComputedStyle(el), avail = el.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    var over = function () { return page.offsetHeight > avail + 1; };
    if (over()) {
      var spill = document.createElement('div'); spill.className = 'spill';
      pic.insertBefore(spill, pic.firstChild); pic.classList.add('flowed');
      // whole blocks go over from the end; the year line never goes over on its own
      var foot = page.querySelector(':scope > .pfoot'), blocks = [page.querySelector(':scope > .backthen'), page.querySelector(':scope > .whois')].filter(Boolean);
      if (foot) spill.appendChild(foot);   // the year line goes over with the block before it
      blocks.forEach(function (b, k) { if (k === 0 || over()) spill.insertBefore(b, spill.firstChild); });
      var p = page.querySelector(':scope > p');
      if (over() && p) {
        var p2 = document.createElement('p'); p2.className = 'cont'; spill.insertBefore(p2, spill.firstChild);
        for (var g = 0; over() && p.lastChild && g < 500; g++) {
          var n = p.lastChild, t = n.nodeType === 3 ? n.nodeValue : '', m, cut = -1, re = /\s+(?=\S)/g;
          while ((m = re.exec(t))) cut = m.index;   // move one word at a time, like a printed page
          if (cut > 0) { n.nodeValue = t.slice(0, cut); p2.insertBefore(document.createTextNode(t.slice(cut)), p2.firstChild); }
          else p2.insertBefore(n, p2.firstChild);
        }
        if (p2.firstChild && p2.firstChild.nodeType === 3) p2.firstChild.nodeValue = p2.firstChild.nodeValue.replace(/^\s+/, '');
        if (!p2.textContent) p2.remove();
      }
      if (!imgs.length && pic.offsetHeight > avail + 1) pic.classList.add('tight');   // no room for the year and the note: keep only the share button
    }
    if (imgs.length && pic.offsetHeight > avail + 1) {   // the picture shrinks to fit the page (at the bottom when the story runs on)
      var ih = 0; Array.prototype.forEach.call(imgs, function (im) { ih += im.offsetHeight; });
      var per = Math.max(120, Math.floor((avail - (pic.offsetHeight - ih)) / imgs.length));
      Array.prototype.forEach.call(imgs, function (im) { im.style.maxHeight = per + 'px'; });
    }
    el.classList.remove('measuring');
    Array.prototype.forEach.call(imgs, function (im) { if (!im.complete) im.addEventListener('load', function () { bookFlow(el); }, { once: true }); });
  }
  (function () {
    var t, again = function () { clearTimeout(t); t = setTimeout(function () { bookFlow(document.querySelector('#bookstage .openbook')); }, 120); };
    window.addEventListener('resize', again);
    if (window.MutationObserver) new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    if (document.fonts) { if (document.fonts.ready) document.fonts.ready.then(again); if (document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', again); }
  })();
""" + JS_B + "\n"


def cut(s, a, b):
    i = s.find(a)
    if i < 0: return s
    j = s.index(b, i) + len(b)
    if s[j:j + 1] == '\n': j += 1
    return s[:i] + s[j:]


def build(s):
    s = cut(cut(s, CSS_A, CSS_B), JS_A, JS_B).replace(HOOK_AT + HOOK, HOOK_AT).replace(OLD_HOOK_AT + HOOK, OLD_HOOK_AT)
    head = s.index('</head>'); st = s.rindex('</style>', 0, head)
    s = s[:st] + CSS + s[st:]
    if s.count(HOOK_AT) != 1: sys.exit('hook point not found once in discoveries.html')
    s = s.replace(HOOK_AT, HOOK_AT + HOOK)
    if s.count(JS_AT) != 1: sys.exit('STORY-PEOPLE-JS marker not found once')
    return s.replace(JS_AT, JS + JS_AT)


s = F.read_text(encoding='utf-8'); n = build(s)
if '--check' in sys.argv:
    print('up to date' if n == s else 'out of date: run tools/stories/openbook_flow.py'); sys.exit(0 if n == s else 1)
F.write_text(n, encoding='utf-8'); print('updated' if n != s else 'no change', F.name)
