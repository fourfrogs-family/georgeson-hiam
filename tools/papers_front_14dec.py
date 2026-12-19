#!/usr/bin/env python3
"""Newspapers opens on a whole paper (Halley, 14 Dec 2026, 12:52 am PT).

Same file in every archive (georgeson-hiam, harris-ledford-archive, mustermann-vandersample). Idempotent.
Run AFTER tools/finds_nav_13dec.py (it adds the Newspapers view this builds on).

  python3 tools/papers_front_14dec.py           # apply
  python3 tools/papers_front_14dec.py --check   # exit 1 if discoveries.html would change

Halley: "when you click on newspaper it shouldn't open to a random newspaper article, it should open to a
newspaper. And when you filter by Section etc the paper changes but the size of the images stays the same,
they don't jump all around."

What it does to discoveries.html (everything between PAPERS-FRONT-14DEC markers):
  1. Finds > Newspapers (?view=papers) opens on "the front page": one newsprint sheet with a masthead and the
     clippings laid out in fixed slots (8 on a wide screen, 6 on a tablet, 4 on a phone). Every slot has the
     same size whatever the picture, and a page always keeps all its slots, so changing Section, Years, the
     branches or the page changes what is on the paper, never the size or place of anything (the "fixed" rule).
  2. The tool bar stays where it was. On the front page it holds: page back, "Page 1 of 4", page on,
     Section (All sections, Obituaries, Weddings, Family news) and Years (the decades the paper covers).
  3. A slot opens the clipping in the existing reader (turn, zoom, highlight, transcript), which now has
     "Back to the paper". Previous/Next turn through the same clippings the front page shows.
     ?view=papers&paper=N (a clipping chosen in the Finds room) still opens straight on that clipping.
  4. Pictures follow Design Bible 04 §7a through ff-pictures.js (img[data-ffpic]): clippings are shown
     whole on a paper mount, never cropped, never bigger than their own pixels.

Privacy: shows only what papers-data.js already publishes (privacy-filtered by its builder) and follows the
branch pills like the reader. Sections are worked out from the headline only, for browsing; they add no facts.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
PAGE = os.path.join(ROOT, 'discoveries.html')
M = 'PAPERS-FRONT-14DEC'


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


CSS = '''<style id="papers-front-css">
/* PAPERS-FRONT-14DEC: Newspapers opens on a whole paper. Slots never change size (the "fixed" rule). */
#view-papers[data-mode="front"] .pp-bar > :not(.pp-f) { display: none !important; }
#view-papers[data-mode="read"] .pp-bar > .pp-f { display: none !important; }
#view-papers[data-mode="front"] .pp-view { display: none; }
#view-papers[data-mode="read"] .pp-front { display: none; }
.pp-bar .pp-f.lab { display: inline-flex; align-items: center; gap: 6px; margin-left: 6px; font: 600 13px/1 Inter, system-ui, sans-serif; color: #f1e7cf; }
.pp-bar select { width: 9.5em; min-height: 36px; padding: 0 6px; border: 0; border-radius: 7px; background: #f1e7cf; color: #2a1a2c; font: 600 13px/1 Inter, system-ui, sans-serif; cursor: pointer; }
.pp-bar select:focus-visible { outline: 3px solid #cad942; outline-offset: 1px; }
#pp-fn { min-width: 6.6em; text-align: center; font: 600 13px/1 Inter, system-ui, sans-serif; color: #f1e7cf; }
.pp-bar .tb[disabled] { opacity: .45; cursor: default; }
.pp-front { padding: 14px; background: #5a5257; border-radius: 0 0 10px 10px; }
.pp-page { --cols: 4; --pic: 200px; box-sizing: border-box; margin: 0 auto; padding: 12px 16px 16px; color: #1d1b19;
  background-color: #ece8de; background-image: linear-gradient(170deg, #f1eee6, #e6e1d5 60%, #ddd6c6);
  box-shadow: 0 2px 8px rgba(0,0,0,.35); }
.pp-mast { margin: 0 0 10px; text-align: center; font-family: 'Times New Roman', Times, Georgia, serif; }
.pp-mast .nm { margin: 0; font-weight: 700; font-size: 34px; line-height: 1.05; letter-spacing: -.01em; }
.pp-mast .ln { display: flex; justify-content: space-between; gap: 12px; margin: 6px 0 0; padding: 3px 0; border-top: 3px double #1d1b19; border-bottom: 1px solid #1d1b19;
  font-size: 13px; line-height: 1.3; letter-spacing: .06em; text-transform: uppercase; white-space: nowrap; }
.pp-mast .ln span { overflow: hidden; text-overflow: ellipsis; }
.pp-grid { display: grid; grid-template-columns: repeat(var(--cols), minmax(0, 1fr)); gap: 0; }
.pp-slot { display: flex; flex-direction: column; gap: 6px; min-width: 0; margin: 0; padding: 8px 10px 10px; border: 0; border-right: 1px solid #8f877a; border-bottom: 1px solid #8f877a;
  border-radius: 0; background: transparent; color: inherit; text-align: left; font: inherit; cursor: pointer; }
.pp-grid > :nth-child(4n) { border-right: 0; }
.pp-slot.empty { cursor: default; }
.pp-slot:not(.empty):hover .pp-h { text-decoration: underline; text-underline-offset: .2em; }
.pp-slot:focus-visible { outline: 3px solid #351f38; outline-offset: -3px; }
.pp-pic { position: relative; display: block; height: var(--pic); overflow: hidden; background: #efe8da; }
.pp-pic > img { position: absolute; inset: 0; margin: auto; max-width: calc(100% - 12px); max-height: calc(100% - 12px); object-fit: contain; }
.pp-mini { position: absolute; inset: 6px; overflow: hidden; padding: 8px 10px; background: #f4f1ea; box-shadow: 0 1px 3px rgba(42,26,44,.28);
  font-family: 'Times New Roman', Times, Georgia, serif; text-align: center; }
.pp-mini small { display: block; padding-bottom: 3px; border-bottom: 1px solid #1d1b19; font-size: 11px; letter-spacing: .05em; text-transform: uppercase; }
.pp-mini b { display: block; margin: 8px 0 6px; font-size: 19px; line-height: 1.05; text-transform: uppercase; }
.pp-mini i { display: block; font-style: normal; font-size: 13px; line-height: 1.25; text-transform: uppercase; }
.pp-h { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; height: 3.75em; margin: 0;
  font: 700 16px/1.25 'Times New Roman', Times, Georgia, serif; }
.pp-m { display: block; overflow: hidden; height: 1.3em; white-space: nowrap; text-overflow: ellipsis; font: 400 13px/1.3 Inter, system-ui, sans-serif; color: #4a4250; }
.pp-m .dot { display: inline-block; width: 8px; height: 8px; margin-right: 5px; border-radius: 50%; vertical-align: 1px; }
.pp-slot.empty > * { visibility: hidden; }
.pp-page { position: relative; }
.pp-empty { position: absolute; left: 16px; right: 16px; top: 40%; margin: 0; padding: 12px; text-align: center; background: #f4f1ea; font: 400 15px/1.4 Inter, system-ui, sans-serif; color: #4a4250; }
.pp-empty[hidden] { display: none; }
@media (max-width: 900px) { .pp-page { --cols: 3; --pic: 180px; } .pp-grid > :nth-child(4n) { border-right: 1px solid #8f877a; } .pp-grid > :nth-child(3n) { border-right: 0; } }
@media (max-width: 600px) { .pp-front { padding: 8px; } .pp-page { --cols: 2; --pic: 150px; padding: 10px 10px 12px; } .pp-mast .nm { font-size: 26px; }
  .pp-grid > :nth-child(3n) { border-right: 1px solid #8f877a; } .pp-grid > :nth-child(2n) { border-right: 0; }
  .pp-mast .ln span + span { display: none; } .pp-mast .ln { justify-content: center; }
  #pp-fn { flex: 1 0 calc(100% - 100px); } .pp-bar .pp-f.lab { flex: 1 1 calc(50% - 4px); margin: 0; } .pp-bar .pp-f.lab .lb { display: none; } .pp-bar select { width: 100%; } .pp-slot { padding: 6px 6px 8px; } .pp-h { font-size: 15px; } }
</style>
'''

BACK_BTN = ('    <button type="button" class="tb" id="pp-back"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16v14H4zM8 9h8M8 13h8"/></svg><span>Back to the paper</span></button>\n'
            '    <span class="sep" aria-hidden="true"></span>\n')
FRONT_BAR = ('    <!-- ' + M + ' bar -->\n'
             '    <button type="button" class="tb pp-f" id="pp-fprev" aria-label="Previous page"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg></button>\n'
             '    <span class="pp-f" id="pp-fn" aria-live="polite"></span>\n'
             '    <button type="button" class="tb pp-f" id="pp-fnext" aria-label="Next page"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg></button>\n'
             '    <label class="pp-f lab" for="pp-sec"><span class="lb">Section</span><select id="pp-sec" aria-label="Section"><option value="">All sections</option><option value="obit">Obituaries</option><option value="wed">Weddings</option><option value="news">Family news</option><option value="cook">Cooking</option><option value="travel">Travel</option></select></label>\n'
             '    <label class="pp-f lab" for="pp-yrs"><span class="lb">Years</span><select id="pp-yrs" aria-label="Years"><option value="">All years</option></select></label>\n'
             '    <!-- /' + M + ' bar -->\n')
FRONT_DIV = ('  <!-- ' + M + ' page -->\n'
             '  <div class="pp-front" id="pp-front"><div class="pp-page" id="pp-page">\n'
             '    <header class="pp-mast"><p class="nm">The Family Papers</p><p class="ln"><span id="pp-span"></span><span>Clippings from the family archive</span></p></header>\n'
             '    <div class="pp-grid" id="pp-grid" role="list" aria-label="Clippings on this page"></div>\n'
             '    <p class="pp-empty" id="pp-empty" hidden>No clippings here yet. Try All sections or All years.</p>\n'
             '  </div></div>\n'
             '  <!-- /' + M + ' page -->\n')

JS = r'''  /* <!-- PAPERS-FRONT-14DEC --> Newspapers opens on a whole paper (Halley, 14 Dec 2026): a front page of fixed slots.
     Section, Years, branches and pages change what is on the paper, never the size or place of a slot. */
  papers.mode = 'front'; papers.pg = 0; papers.sec = ''; papers.dec = '';
  function ppSec(x) { var h = String(x.head || '') + ' ' + String(x.deck || '');
    if (/\bfalse report\b|\bown obituary\b/i.test(h)) return 'news';
    if (/obituar|\bdies\b|\bdied\b|\bdeath\b|\bfuneral\b/i.test(h)) return 'obit';
    if (/wedding|\bmarri|anniversar|licen[cs]e\b/i.test(h)) return 'wed';
    if (/recipe|\bcook|\bbak(?:e|ed|er|ing)\b|\bcanning\b|kitchen|potluck|\bpies?\b|\bcakes?\b|\bpreserves\b|\bmenus?\b|\bcafe\b/i.test(h)) return 'cook';   // Halley 19 Dec: a Cooking section
    if (/\btrip\b|\bvisit(?:s|ed|ing|ors?)?\b|vacation|\btour(?:s|ed|ing)?\b|journey|travel|\babroad\b|\bvoyage\b|\bhomecoming\b/i.test(h)) return 'travel';   // and a Travel section
    return 'news'; }
  function ppDec(x) { return x.y ? String(Math.floor(x.y / 10) * 10) : ''; }
  function ppPass(x) { return (!papers.sec || ppSec(x) === papers.sec) && (!papers.dec || ppDec(x) === papers.dec); }
  var ppListAll = paperList;
  paperList = function () { return ppListAll().filter(ppPass); };
  function ppPer() { return window.matchMedia('(max-width: 600px)').matches ? 4 : window.matchMedia('(max-width: 900px)').matches ? 6 : 8; }
  function ppGlobal(x) { return (window.DISCOVERY_PAPERS || []).indexOf(x); }
  function ppPic(x) {
    if (x.img) { var th = (typeof frThumb === 'function' && frThumb(x.img)) || x.img; return '<img data-ffpic src="' + esc(th) + '" alt="" loading="lazy" decoding="async">'; }
    return '<span class="pp-mini"><small>' + esc(x.mast ? 'The ' + x.mast : 'Newspaper') + '</small><b>' + esc(x.head) + '</b>' + (x.deck ? '<i>' + esc(x.deck) + '</i>' : '') + '</span>';
  }
  function ppFront() {
    var all = ppListAll(), L = paperList(), per = ppPer(), pages = Math.max(1, Math.ceil(L.length / per));
    papers.pg = Math.min(Math.max(0, papers.pg), pages - 1);
    var ys = all.map(function (z) { return z.y; }).filter(Boolean).sort(function (a, b) { return a - b; });
    document.getElementById('pp-span').textContent = ys.length ? ys[0] + (ys[ys.length - 1] !== ys[0] ? ' to ' + ys[ys.length - 1] : '') : '\u00a0';   // never empty, so the masthead keeps its height (06 L-np-a)
    document.getElementById('pp-fn').textContent = 'Page ' + (papers.pg + 1) + ' of ' + pages;
    document.getElementById('pp-fprev').disabled = papers.pg <= 0; document.getElementById('pp-fnext').disabled = papers.pg >= pages - 1;
    var cells = [];
    for (var k = 0; k < per; k++) {
      var x = L[papers.pg * per + k];
      if (!x) { cells.push('<span class="pp-slot empty" role="presentation"><span class="pp-pic"></span><span class="pp-h"></span><span class="pp-m"></span></span>'); continue; }
      var bs = x.bs || (x.b ? [x.b] : []), when = x.y ? String(x.y) : 'Undated', paper = x.mast ? 'The ' + x.mast : '';
      cells.push('<button type="button" class="pp-slot" role="listitem" data-pp="' + ppGlobal(x) + '" aria-label="' + esc(x.head + (String(x.head).indexOf(when) >= 0 ? '' : ', ' + when)) + '"><span class="pp-pic">' + ppPic(x) + '</span>' +
        '<span class="pp-h">' + esc(x.head) + '</span><span class="pp-m">' + bs.filter(function (b) { return BRNAME[b]; }).slice(0, 1).map(function (b) { return '<span class="dot" style="background:' + col(b) + '"></span>'; }).join('') + esc([when, paper].filter(Boolean).join(' · ')) + '</span></button>');
    }
    document.getElementById('pp-grid').innerHTML = cells.join('');
    var em = document.getElementById('pp-empty'); em.hidden = L.length > 0;
    em.textContent = all.length ? 'No clippings here yet. Try All sections or All years.' : 'No clippings for this family yet.';   // 06 L-np-b
  }
  function ppYears() {
    var sel = document.getElementById('pp-yrs'), seen = {};
    (window.DISCOVERY_PAPERS || []).forEach(function (x) { var d = ppDec(x); if (d) seen[d] = 1; });
    sel.innerHTML = '<option value="">All years</option>' + Object.keys(seen).sort().map(function (d) { return '<option value="' + d + '">' + d + 's</option>'; }).join('');
    sel.value = papers.dec;
  }
  var ppReadBase = renderPapers;
  renderPapers = function () {
    var v = document.getElementById('view-papers');
    if (state.paper !== null && state.paper !== undefined) {
      var want = (window.DISCOVERY_PAPERS || [])[state.paper];
      if (want && !ppPass(want)) { papers.sec = ''; papers.dec = ''; document.getElementById('pp-sec').value = ''; document.getElementById('pp-yrs').value = ''; }
      papers.mode = 'read';
    }
    v.setAttribute('data-mode', papers.mode);
    if (papers.mode === 'front') { ppFront(); return; }
    ppReadBase();
  };
  var ppTurnBase = turnPaper;
  turnPaper = function (d) {
    var a = document.activeElement; if (a && a.tagName === 'SELECT') return;   // arrow keys inside a list change the list, not the page
    if (papers.mode === 'front') { papers.pg += d; ppFront(); return; }
    ppTurnBase(d);
  };
  function ppOpen(i) {
    papers.mode = 'read'; papers.tx = false; papers.from = i;
    var L = paperList(), w = L.indexOf((window.DISCOVERY_PAPERS || [])[i]); papers.i = w >= 0 ? w : 0;
    try { history.pushState({ ppRead: 1 }, '', url() + (url().indexOf('?') < 0 ? '?' : '&') + 'paper=' + i); } catch (e) {}
    renderPapers(); ppLand(); var im = document.querySelector('#pp-stage img'); if (im && !im.complete) im.addEventListener('load', ppLand, { once: true });
    var n = document.getElementById('pp-back'); if (n) n.focus({ preventScroll: true });
  }
  function ppBack() {
    if (history.state && history.state.ppRead) { history.back(); return; }
    papers.mode = 'front'; try { history.replaceState(null, '', url()); } catch (e) {}
    renderPapers(); ppLand(); ppFocusFrom();
  }
  function ppFocusFrom() { var s = papers.from != null && document.querySelector('#pp-grid [data-pp="' + papers.from + '"]'); if (s) s.focus({ preventScroll: true }); }
  /* the front page shows the page that holds the clipping you were reading */
  function ppPageOf() { var L = paperList(), cur = L[papers.i], w = cur ? L.indexOf(cur) : -1; if (w >= 0) { papers.pg = Math.floor(w / ppPer()); papers.from = ppGlobal(cur); } }
  document.getElementById('pp-grid').addEventListener('click', function (e) { var s = e.target.closest('button[data-pp]'); if (s) ppOpen(+s.getAttribute('data-pp')); });
  document.getElementById('pp-back').addEventListener('click', function () { ppPageOf(); ppBack(); });
  document.getElementById('pp-fprev').addEventListener('click', function () { papers.pg -= 1; ppFront(); });
  document.getElementById('pp-fnext').addEventListener('click', function () { papers.pg += 1; ppFront(); });
  document.getElementById('pp-sec').addEventListener('change', function (e) { papers.sec = e.target.value; papers.pg = 0; ppFront(); });
  document.getElementById('pp-yrs').addEventListener('change', function (e) { papers.dec = e.target.value; papers.pg = 0; ppFront(); });
  /* Back (or Forward) in the browser: the address says which; a clipping in it (paper=) opens the reader again */
  window.addEventListener('popstate', function () { if (papers.mode === 'read') { ppPageOf(); papers.mode = 'front'; setTimeout(ppFocusFrom, 0); } });
  (function () { var per = ppPer(); window.addEventListener('resize', function () { var n = ppPer(); if (n !== per) { papers.pg = Math.floor(papers.pg * per / n); per = n; if (papers.mode === 'front' && state.view === 'papers') ppFront(); } }); })();
  ppYears();
  /* <!-- /PAPERS-FRONT-14DEC --> */
'''

GO_OLD = "  function go(view, push) { state.view = view; if (push) history.pushState(null, '', url()); show(); window.scrollTo(0, 0); ppLand(); }"
GO_NEW = ("  function go(view, push) { if (view === 'papers' && (state.paper === null || state.paper === undefined)) papers.mode = 'front';   // PAPERS-FRONT-14DEC: the Newspapers tab opens on the paper\n"
          "    state.view = view; if (push) history.pushState(null, '', url()); show(); window.scrollTo(0, 0); ppLand(); }")


def apply(t):
    if M in t:
        # strip the old blocks so the current version is always what is installed
        t = re.sub(r'<style id="papers-front-css">.*?</style>\n', '', t, flags=re.S)
        t = re.sub(r'    <!-- ' + M + r' bar -->\n.*?    <!-- /' + M + r' bar -->\n', '', t, flags=re.S)
        t = re.sub(r'  <!-- ' + M + r' page -->\n.*?  <!-- /' + M + r' page -->\n', '', t, flags=re.S)
        t = re.sub(r'  /\* <!-- ' + M + r' --> .*?/\* <!-- /' + M + r' --> \*/\n', '', t, flags=re.S)
        t = t.replace(BACK_BTN, '').replace(GO_NEW, GO_OLD).replace('<main id="view-papers" hidden data-mode="front">', '<main id="view-papers" hidden>')
    def one(old, new, what):
        nonlocal t
        if t.count(old) != 1:
            raise SystemExit('papers_front: cannot find ' + what + ' (' + str(t.count(old)) + ')')
        t = t.replace(old, new)
    m = re.search(r'<style id="papers-css">.*?</style>\n', t, flags=re.S)
    if not m:
        raise SystemExit('papers_front: no papers-css (run finds_nav_13dec.py first)')
    t = t[:m.end()] + CSS + t[m.end():]
    one('<main id="view-papers" hidden>', '<main id="view-papers" hidden data-mode="front">', 'view-papers')
    bar = '  <div class="pp-bar" role="group" aria-label="Clipping tools">\n'
    one(bar, bar + FRONT_BAR + BACK_BTN, 'pp-bar')
    vw = '  <div class="pp-view">\n'
    i = t.index('<main id="view-papers"'); j = t.index(vw, i)
    t = t[:j] + FRONT_DIV + t[j:]
    end = "if (e.key === 'ArrowRight') turnPaper(1); });\n"
    one(end, end + JS, 'papers JS end')
    one(GO_OLD, GO_NEW, 'go()')
    return t


t0 = rd(PAGE)
t1 = apply(t0)
if CHECK:
    print('papers_front: ' + ('up to date' if t1 == t0 else 'discoveries.html would change'))
    sys.exit(0 if t1 == t0 else 1)
if t1 != t0:
    with open(PAGE, 'w', encoding='utf-8') as f:
        f.write(t1)
    print('papers_front: discoveries.html updated')
else:
    print('papers_front: already up to date')
