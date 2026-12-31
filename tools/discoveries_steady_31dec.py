"""Halley, 31 Dec 2026: the numbered fun facts are back and nothing in the box moves; the date is on the bottom line of every card; Kitchen is a topic on the Bookshelf, not a way
to sort. Identical in georgeson-hiam and harris-ledford-archive. Safe to run again. From the archive root, after tools/council_31dec.py:
    python3 -I tools/discoveries_steady_31dec.py [--check]      then tools/version_tags.py"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = 'discoveries.html'; t0 = t = open(D, encoding='utf-8').read(); bad = []


def rep(old, new):
    global t
    if new in t and (old in new or old not in t): return
    if t.count(old) != 1: bad.append(old[:70]); return
    t = t.replace(old, new)


# the box keeps the height of its longest fact, so the arrows, the counter and the button stay exactly where they are
rep(" function deal(){\n   deck=round(pool,seed);", """ /* FACT-STEADY-31DEC */
 function steady(){
   const p=caption, stack=p.parentNode;
   if(!root.isConnected||!stack.offsetParent||!deck.length)return;
   stack.style.minHeight='';
   const ghost=p.cloneNode(false); ghost.removeAttribute('id'); ghost.removeAttribute('role'); ghost.className='reserve'; ghost.setAttribute('aria-hidden','true');
   stack.append(ghost);
   let h=parseFloat(getComputedStyle(stack).minHeight)||0;
   for(const f of deck){ghost.innerHTML=f.html||opts.esc(f.text||f.t);h=Math.max(h,Math.ceil(ghost.offsetHeight)+1)}
   ghost.remove(); stack.style.minHeight=h+'px';
 }
 let wait=0; const later=()=>{clearTimeout(wait);wait=setTimeout(steady,120)};
 if(window.FFRevealWatch)window.FFRevealWatch.disconnect();
 window.FFRevealWatch=new ResizeObserver(later); window.FFRevealWatch.observe(root.querySelector('.ff-copy'));
 if(document.fonts&&document.fonts.ready)document.fonts.ready.then(later);
 function deal(){
   deck=round(pool,seed);""")
rep("   counter.deal(deck.length, show);\n", "   counter.deal(deck.length, show); steady();\n")

# every card on All: the kind at the top, the date always on the bottom line
rep("(yk ? '<span>' + esc(yk) + '</span>' : '') + '</span><span class=\"fr-t\">'", "'</span><span class=\"fr-t\">'")
rep("esc(String(o.d).replace(/\\s+/g, ' ')) + '</span>' : '') + '</span></button></li>';", "esc(String(o.d).replace(/\\s+/g, ' ')) + '</span>' : '') + (yk ? '<span class=\"fr-y\">' + esc(yk) + '</span>' : '') + '</span></button></li>';")
rep(".fr-k i { width:8px;", """li:not(.fr-feat) > .fr-it > .fr-tx { flex:1 1 auto; } .fr-grid > .fr-feat .fr-tx { padding-bottom:10px; } .fr-tx > .fr-y { margin-top:auto; padding-top:2px; font:500 15px/1.3 Inter,sans-serif; color:var(--muted); }   /* DATE-LINE-31DEC */
.fr-k { flex-wrap:nowrap !important; } .fr-k > span { min-width:0; } @media (max-width:360px) { .fr-k { letter-spacing:0 !important; text-transform:none !important; } html.ff-big .fr-grid.fr-grid { grid-template-columns:minmax(0,1fr) !important; } html.ff-big .fr-grid > li { grid-column:auto !important; } }
.fr-k i { width:8px;""")

if 'var KITCHEN = {' in t and 'BOOKSHELF-SPINES-31DEC' not in t:   # bookshelf_spines_31dec.py redrew the shelf after this
    rep("    topic: ['By topic', function (x) { return x.tp || 'Not sorted yet'; }],\n    gen: ['Generation', function (x) { return genLabel(storyGen(x)); }],\n    kitchen: ['Kitchen', function () { return 'Stories'; }]\n",
        "    topic: ['By topic', function (x) { return KITCHEN.stories.indexOf((window.DISCOVERY_STORIES || []).indexOf(x)) >= 0 ? 'Kitchen' : x.tp || 'Not sorted yet'; }],\n    gen: ['Generation', function (x) { return genLabel(storyGen(x)); }]\n")
    rep("  /* The Kitchen shelf (Halley, 25 Dec 2026): the food stories,", "  /* Kitchen, a topic (Halley, 31 Dec 2026; a shelf of its own from 25 Dec): the food stories,")
    rep("mysteries, on one shelf. To add one:", "mysteries, together at the end of By topic. To add one:")
    rep("No entries: no Kitchen button. */", "No entries: no Kitchen topic. */")
    rep(", ['gen', 'Generation']].concat(KITCHEN.stories.length ? [['kitchen', 'Kitchen']] : []);", ", ['gen', 'Generation']];")
    rep("    if (wantBook !== null && wantBook !== undefined && KITCHEN.stories.indexOf(wantBook) < 0 && state.sort === 'kitchen') state.sort = 'time';   // a link to any other book needs the whole shelf\n    var kitchen = state.sort === 'kitchen';\n", "    var toKitchen = state.toKitchen; state.toKitchen = false;\n")
    rep("return storySeen(x) && (!kitchen || KITCHEN.stories.indexOf(i) >= 0); });", "return storySeen(x); });")
    rep("    shelf.extra = kitchen ? kitchenExtras() : [];\n", "    shelf.extra = state.sort === 'topic' ? kitchenExtras() : [];\n")
    rep(".textContent = kitchen ? (S.length + shelf.extra.length) + ' on the Kitchen shelf' + selIn() : state.draft", ".textContent = state.draft")
    rep("return (a === 'Not sorted yet') - (b === 'Not sorted yet') || groups[b]", "return (a === 'Kitchen') - (b === 'Kitchen') || (a === 'Not sorted yet') - (b === 'Not sorted yet') || groups[b]")
    rep("    if (wasOpen) { shelf.open = shelf.list.indexOf(wasOpen);", "    if (shelf.extra.length) shelf.extra[0].lab = groups.Kitchen ? '' : 'Kitchen';\n    if (wasOpen) { shelf.open = shelf.list.indexOf(wasOpen);")
    rep("return k !== 'gen' && (k !== 'kitchen' || KITCHEN.stories.length); })", "return k !== 'gen'; })")
    rep("    packShelves();\n    if (wantBook !== null", "    if (toKitchen && shelf.label.indexOf('Kitchen') >= 0) arx.books = Math.max(arx.books, Math.ceil((shelf.label.indexOf('Kitchen') + LIST_STEP) / LIST_STEP) * LIST_STEP);\n    packShelves();\n    if (toKitchen) setTimeout(function () { var d = Array.prototype.filter.call(document.querySelectorAll('#st-list .divider, #st-list .li-h'), function (e) { return e.textContent === 'Kitchen'; })[0]; if (d) d.scrollIntoView({ block: 'center' }); }, 400);   // an old Kitchen link opens at that topic\n    if (wantBook !== null")
    rep("(i === L.length || S[i - 1].kind !== x.kind ? x.kind : '')", "x.lab || ''")
    rep("extra.map(function (x, k) { return k && extra[k - 1].kind === x.kind ? '' : x.kind; })", "extra.map(function (x) { return x.lab || ''; })")
    rep("(state.sort === 'kitchen' ? 'Nothing on the Kitchen shelf' : 'No stories')", "'No stories'")
    rep(" if (state.view === 'stories' && state.sort === 'kitchen') q.push('shelf=kitchen');", "")
    rep("    if (q.get('shelf') === 'kitchen' && KITCHEN.stories.length) state.sort = 'kitchen'; else if (state.sort === 'kitchen') state.sort = 'time';", "    if (q.get('shelf') === 'kitchen' && KITCHEN.stories.length) { state.sort = 'topic'; state.toKitchen = true; }")
if '--check' in sys.argv or bad:
    print('discoveries_steady_31dec:', 'OK' if t == t0 and not bad else 'NOT APPLIED %s' % bad); sys.exit(0 if t == t0 and not bad else 1)
open(D, 'w', encoding='utf-8').write(t); print('discoveries_steady_31dec: done')
