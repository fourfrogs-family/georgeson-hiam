"""The Bookshelf's fun spines and its one still row of controls (Halley's pick, 30 Dec 2026). Identical in every family archive.
Puts bookshelf-spines.css and .js on discoveries.html and takes out the old spines, the "Sort the shelf" bar and the ?draft=1
shelf controls. Run from anywhere, then version_tags.py; safe to run again; --check changes nothing.
    python3 -I tools/bookshelf_spines_31dec.py [--check]"""
import os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F, bad = 'discoveries.html', []
t = was = open(F, encoding='utf-8').read()


def rep(old, new, gone=False):
    """One exact swap. gone: new is empty, so done means old is absent."""
    global t
    if (gone and old not in t) or (not gone and new in t): return
    if t.count(old) != 1: bad.append('%d places for %s' % (t.count(old), old[:80])); return
    t = t.replace(old, new)


def cut(start, end, new, mark):
    """Swap everything from start up to (not including) end."""
    global t
    if mark in t:
        a = t.index(mark); b = t.find(end, a)
        if b < 0 or t[a:b] != new: bad.append('changed by hand: ' + mark[:60]) if CHECK or b < 0 else None
        if b >= 0: t = t[:a] + new + t[b:]
        return
    a = t.find(start); b = t.find(end, a)
    if a < 0 or b < 0 or t.count(start) != 1: bad.append('not found: ' + start[:80]); return
    t = t[:a] + new + t[b:]


CHECK = '--check' in sys.argv
if 'bookshelf-spines.css' not in t:
    at = '<style id="collection-31dec">'   # before the later blocks, whose own tools keep them last
    if t.count(at) != 1: bad.append('no collection-31dec block')
    t = t.replace(at, '<link rel="stylesheet" href="bookshelf-spines.css">\n<script src="bookshelf-spines.js"></script>\n' + at, 1)
cut('  <!-- The top of the bookcase: name plate', '</main>', """  <!-- BOOKSHELF-SPINES-31DEC: every control keeps its place and size, whatever is on the shelf. -->
  <div class="spn-bar">
    <h1>Bookshelf</h1><p id="st-count"></p>
    <div class="spn-by"><span id="st-sortlab">Arrange by</span><span class="spn-sort" id="st-sort" role="group" aria-labelledby="st-sortlab"></span></div>
    <button type="button" id="st-view" data-st-view="list">List</button>
    <button type="button" id="st-surprise">Surprise me</button>
  </div>
  <div class="spn-case" id="st-list"></div>
""", '  <!-- BOOKSHELF-SPINES-31DEC:')
# ---- names of the three ways to arrange ----
rep("time: ['Oldest first', function", "time: ['Year', function")
rep("place: ['By place', function", "place: ['Place', function")
rep("topic: ['By topic', function", "topic: ['Topic', function")
rep("Object.keys(SORTS).filter(function (k) { return k !== 'gen'; }).map(", "['time', 'topic', 'place'].map(")
rep("state.draft ? shelfCount(S.length) : S.length + (S.length === 1 ? ' family story' : ' family stories') + selIn()", "S.length + (S.length === 1 ? ' story' : ' stories')")   # the family is named by its lit button above, so the line never wraps
rep("document.getElementById('st-list').classList.toggle('as-list', arx.shelf === 'list');", "document.getElementById('st-list').className = arx.shelf === 'list' ? 'as-list' : 'spn-case';")
rep("""Array.prototype.forEach.call(document.querySelectorAll('[data-st-view]'), function (b) { var on = b.getAttribute('data-st-view') === arx.shelf; b.setAttribute('aria-pressed', String(on)); b.classList.toggle('on', on); });""",
    """var vb = document.getElementById('st-view'), asList = arx.shelf === 'list'; vb.setAttribute('data-st-view', asList ? 'shelf' : 'list'); vb.textContent = asList ? 'Shelf' : 'List'; vb.setAttribute('aria-label', asList ? 'Shelf: show the books on the shelf' : 'List: show the books as a list');""")
if 'toKitchen' in t: rep("document.querySelectorAll('#st-list .divider, #st-list .li-h')", "document.querySelectorAll('#st-list .spn-h, #st-list .li-h')")
if 'toKitchen' in t: rep("[0]; if (d) d.scrollIntoView({ block: 'center' }); }, 400);", "[0]; if (d && d.matches('.spn-h')) d = d.nextElementSibling; if (d) d.scrollIntoView({ block: 'center' }); }, 400);")
rep("if (so) { state.sort = so.getAttribute('data-sort'); renderStories(); return; }", "if (so) { state.sort = so.getAttribute('data-sort'); history.replaceState(null, '', url()); renderStories(); var on = document.querySelector('[data-sort=\"' + state.sort + '\"]'); if (on) on.focus({ preventScroll: true }); return; }")   # the button just pressed keeps the focus
# ---- the old drawing and the unused draft controls go ----
cut('  /* Book size (brand pass, 8 Dec 2026)', '  /* Ways to sort the shelf:', '', '\x00') if '/* Book size (brand pass' in t else None
cut('  /* Draft: the count line has some fun', '  /* Surprise me draws from', '', '\x00') if '/* Draft: the count line' in t else None
rep("    if (state.draft) { buildShelfDraft(); document.getElementById('st-arr').value = sort; }\n", '', True)
if '  var GOLDBOOK = ' in t: t = re.sub(r"  var GOLDBOOK = .*\n", '', t, count=1)
cut('  function packShelves() {', "  window.addEventListener('load', function () { setTimeout(function () { var v = document.getElementById('view-stories');", """  /* BOOKSHELF-SPINES-31DEC: bookshelf-spines.js draws the books; this says which, in what order, and what each opens. */
  function packShelves() {
    var box = document.getElementById('st-list');
    if (box.classList.contains('as-list')) { shelfAsList(box); return; }
    var nBooks = shelf.list.length, extra = shelf.extra || [], S = shelf.list.concat(extra), phone = window.innerWidth <= 640;
    var label = shelf.label.concat(extra.map(function (x) { return x.lab || ''; }));
    if (!S.length) { box.innerHTML = '<div class="empty">No stories in this branch yet.</div>'; return; }
    if (!shelf.fonts) { shelf.fonts = 'coming'; var go = function () { if (shelf.fonts === 'here') return; shelf.fonts = 'here'; var v = document.getElementById('view-stories'); if (!v.hidden) packShelves(); else box.classList.remove('spn-wait'); }; FF_SPINES.ready().then(function () { if (shelf.fonts === 'here' && !document.getElementById('view-stories').hidden) packShelves(); else go(); }, go); setTimeout(go, 1500); }
    box.classList.toggle('spn-wait', shelf.fonts !== 'here');   // the books show once their lettering has loaded, so none of them jumps
    var cs = getComputedStyle(box), big = document.documentElement.classList.contains('ff-big');
    var room = window.innerHeight - (box.getBoundingClientRect().top + window.scrollY) - parseFloat(cs.borderTopWidth) - 2;
    box.innerHTML = FF_SPINES.draw({
      width: box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), phone: phone, tall: phone || big ? 228 : FF_SPINES.tall(room), esc: esc,
      items: S.map(function (x, i) {
        var own = i < nBooks, say = esc([x.t, x.say, x.y || (x.say ? '' : 'date not recorded'), BRNAME[x.b] + ' branch'].filter(Boolean).join(', '));
        return { x: x, label: label[i] || '', tag: (own ? '<button type="button" data-book="' + i + '" aria-expanded="false"' : '<a href="' + esc(x.href) + '"') + ' aria-label="' + say + '"', end: own ? '</button>' : '</a>' };
      })
    });
    shelf.width = box.clientWidth; shelf.vh = window.innerHeight;
    if (shelf.open >= 0) { var o = shelf.open; shelf.open = -1; openBook(o, true); }
  }
""", '  /* BOOKSHELF-SPINES-31DEC: bookshelf-spines.js draws')
t = re.sub(r"\n    if \(arr\) \{ var ks = ARRANGE.*", '', t)
t = re.sub(r"\n    var arr = [^\n]*data-arr[^\n]*", '', t)
# ---- styles nothing uses any more ----
DEAD = re.compile(r'^\s*(?:/\*.*?\*/\s*)?(?:a?\.(?:book|goldbook|divider|crown|crownctl|sortseg|sortlab|surprise|shelfhits|shelfsearch|shelfdraft|arrange|shelfrow|bookcase|book-probe)\b[^{}]*\{[^{}]*\}\s*)+(?:/\*.*?\*/)?\s*$')
def dead(line):
    if not DEAD.match(line): return False
    return all(all(re.match(r'a?\.(?:book|goldbook|divider|crown|crownctl|sortseg|sortlab|surprise|shelfhits|shelfsearch|shelfdraft|arrange|shelfrow|bookcase|book-probe)(?![\w-])', s.strip()) for s in sel.split(',')) for sel in re.findall(r'([^{}]+)\{[^{}]*\}', re.sub(r'/\*.*?\*/', '', line)))
t = '\n'.join(l for l in t.split('\n') if not dead(l))
t = re.sub(r'(?m)^[ ]*\.(?:book|goldbook|bookcase|shelfrow) \{[^{}]*\}[ \t]*\n', '', t)   # the same, over several lines
t = re.sub(r'(?m)^@media[^\n]*\.(?:sortseg|goldbook)\b[^\n]*\n', '', t)
t = re.sub(r'(?m)^[ ]*@media \(prefers-reduced-motion: reduce\) \{ \.book \{[^{}]*\} \}\n', '', t)
t = re.sub(r'(?m)^(?:@media[^\n]*)?\.(?:crownctl )?\.?sortseg\.st-view[^\n]*\n', '', t)
for w in ('bookSize(', 'GOLDBOOK', 'buildShelfDraft', 'applySearch', 'shelfFit(', 'ARRANGE', 'data-arr'):
    if w in t: bad.append('still there: ' + w)
if bad: sys.exit('\n'.join(['bookshelf_spines_31dec: FAIL'] + bad))
if t != was:
    if CHECK: sys.exit('bookshelf_spines_31dec: discoveries.html is out of date')
    open(F, 'w', encoding='utf-8').write(t)
print('bookshelf_spines_31dec: ok' + ('' if CHECK or t == was else ', discoveries.html written'))
