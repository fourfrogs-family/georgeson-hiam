#!/usr/bin/env python3
"""Map of moves + Wheel repairs from the Council map review (Halley, 14 Dec 2026, "Map UX and Persona Review").

Pass 1, "repair first". Identical in all three archives; safe to run again; --check reports without writing.

  M02  A branch picked from All opens on the whole branch, and the story card under the map follows the branch
       (it kept the last branch's stop, or went blank, after All -> Places -> Back -> a branch).
  M03  The Wheel link follows what the map shows: All -> wheel.html?branch=all, two or three branches ->
       ?branches=a,b. The page address says the same, and a link with ?branches= (or branch=all) opens that view.
       The Wheel's own Map link carries every branch it is showing, not just the first.
  M04  The Wheel keeps a Depth picked for the person in the centre when the visitor comes back in the same visit.
  M06  Picking a place from the Places list shows its story where it can be seen, and moves focus to its name.
       Less motion: the map jumps instead of flying.
  M10  Story pins on a branch map have names ("Claydon, 1525-1638").
  (M01 and M09 are engine fixes: /assets/engine/v1.6.1/, pinned with tools/engine/pin_engine.py.)

Usage: python3 tools/map_repairs_14dec.py [--check]   (run from the archive root)
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHECK = '--check' in sys.argv
TAG = 'map-repairs-14dec'

SM = [
    # M02: from All, a single branch opens whole (Harris and Mustermann already had this; Georgeson drifted)
    ("    function ovOpenBranch(b) { state.branchExplicit = true; buildBranchExperience(b); syncWheelLink(); ovLink(); }",
     "    function ovOpenBranch(b) { state.branchExplicit = true; buildBranchExperience(b); { const allL = BRANCH_META[b].lineFilters.map((f) => f.key).filter((x) => x !== 'ALL'); if (allL.length > 1) { state.multiLines = allL; setActiveLine('MULTI'); } } syncWheelLink(); ovLink(); }"),
    # M03: the Wheel link follows the shared map
    ("    function syncWheelLink() {\n      const a = document.querySelector('nav.site-nav a.site-tab');\n      if (!a) return;\n",
     "    function syncWheelLink() {\n      const a = document.querySelector('nav.site-nav a.site-tab');\n      if (!a) return;\n"
     "      if (state.view !== 'timeline' && state.overview) { const ob = ovList(); a.href = ovIsAll() ? 'wheel.html?branch=all' : ob.length === 1 ? 'wheel.html?branch=' + ob[0] : 'wheel.html?branches=' + ob.join(','); return; }   /* " + TAG + " M03 */\n"),
    # M10: story pins are named
    ("L.marker([era.lat, era.lng], { icon: makeIcon(), zIndexOffset: 200 })",
     "L.marker([era.lat, era.lng], { icon: makeIcon(), zIndexOffset: 200, title: [String(era.loc || '').split(';')[0].split('(')[0].split(',')[0].trim(), era.era].filter(Boolean).join(', ') })", 2),
    # M02: the story card follows a branch change
    ("      const l = visibleIdx(); state.activeEraIndex = l.length ? l[0] : null; fillCard(l[0]);\n      return r;\n    };\n",
     "      const l = visibleIdx(); state.activeEraIndex = l.length ? l[0] : null; fillCard(l[0]);\n      return r;\n    };\n"
     "    // " + TAG + " M02: a new branch starts its card at its own first stop, never the last branch's stop or an empty card\n"
     "    const origBuild = window.buildBranchExperience;\n"
     "    if (typeof origBuild === 'function') window.buildBranchExperience = function () {\n"
     "      const r = origBuild.apply(this, arguments);\n"
     "      const l = visibleIdx(); state.activeEraIndex = l.length ? l[0] : null; fillCard(l[0]);\n"
     "      return r;\n    };\n"),
    # M06: a place picked from the list shows its story in view; Less motion: no flying
    ("    panel.querySelectorAll('.ph-list button').forEach((b) => b.addEventListener('click', () => show(+b.dataset.i)));",
     "    panel.querySelectorAll('.ph-list button').forEach((b) => b.addEventListener('click', () => { show(+b.dataset.i); const h = body.querySelector('.ph-name'); if (h) { h.tabIndex = -1; body.scrollIntoView({ block: 'nearest' }); h.focus({ preventScroll: true }); } }));   // " + TAG + " M06"),
    ("    if (!quiet) map.flyTo([p.lat, p.lng], Math.max(map.getZoom(), 6), { duration: 0.8 });",
     "    if (!quiet) map.flyTo([p.lat, p.lng], Math.max(map.getZoom(), 6), { duration: 0.8, animate: !matchMedia('(prefers-reduced-motion: reduce)').matches });"),
    ("    if (!quiet && !wide()) panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });",
     "    if (!quiet && !wide()) panel.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest' });"),
    ("map.flyToBounds(L.latLngBounds(PH.map((q) => [q.lat, q.lng])), { padding: [24, 24], duration: 0.8 })",
     "map.flyToBounds(L.latLngBounds(PH.map((q) => [q.lat, q.lng])), { padding: [24, 24], duration: 0.8, animate: !matchMedia('(prefers-reduced-motion: reduce)').matches })"),
    # M03: the page address names the branches showing, so a copied link opens the same view
    ("        q.set('branch', state.overview ? 'all' : state.branch);\n",
     "        if (state.overview && !ovIsAll()) { q.delete('branch'); q.set('branches', ovList().join(',')); } else { if (state.view !== 'timeline') q.delete('branches'); q.set('branch', state.overview ? 'all' : state.branch); }   /* " + TAG + " */\n", 2),
]

SM_SCRIPT = """<script id="%s">
/* Council map review, 14 Dec 2026 (tools/map_repairs_14dec.py): a link to All or to two or three branches opens that shared map;
   the Wheel link is checked again as it is used, so it always says what the map is showing. */
(function () {
  function want() {
    const q = new URLSearchParams(location.search);
    if (q.get('view') === 'timeline') return null;
    const ok = (b) => BRANCH_META[b] && (!window.FFShare || !FFShare.has || FFShare.has(b));
    if (q.get('branch') === 'all') return Object.keys(BRANCH_META).filter(ok);
    const l = (q.get('branches') || '').split(',').map((x) => x.trim().toLowerCase()).filter(ok);
    return l.length >= 2 ? l : null;
  }
  function go() {
    const w = want(); if (!w || typeof ovShow !== 'function') return;
    if (state.view === 'timeline') return;
    if (state.overview && ovList().join() === Object.keys(BRANCH_META).filter((b) => w.includes(b)).join()) return;
    ovShow(w.length === Object.keys(BRANCH_META).length ? Object.keys(BRANCH_META) : w);
  }
  function hook() {
    const a = document.querySelector('nav.site-nav a.site-tab'); if (!a || typeof syncWheelLink !== 'function') return;
    ['pointerdown', 'focus', 'click'].forEach((t) => a.addEventListener(t, () => { try { syncWheelLink(); } catch (e) {} }, true));
  }
  const run = () => {
    hook(); setTimeout(go, 950);
    if (typeof ovEnter === 'function') { const oe = ovEnter; window.ovEnter = function () { const r = oe.apply(this, arguments); try { syncWheelLink(); } catch (e) {} return r; }; }
    setTimeout(() => { try { syncWheelLink(); } catch (e) {} }, 1000);
  };
  if (document.readyState === 'complete') run(); else window.addEventListener('load', run);
})();
</script>
""" % TAG

WH = [
    # M04: a Depth picked here is remembered for this visit, for the person it was picked on
    ("        state.depthPickedFor = state.rootAhn;\n",
     "        state.depthPickedFor = state.rootAhn;\n"
     "        try { sessionStorage.setItem('ff-wheel-depth', JSON.stringify({ root: state.rootAhn, gen: state.maxGen })); } catch (e) {}   // " + TAG + " M04\n"),
    ("      if (state.depthPickedFor === state.rootAhn) return state.maxGen;\n",
     "      if (state.depthPickedFor !== state.rootAhn) { try { const d = JSON.parse(sessionStorage.getItem('ff-wheel-depth') || 'null'); if (d && d.root === state.rootAhn && d.gen >= 3) { state.maxGen = d.gen; state.depthPickedFor = d.root; } } catch (e) {} }   // " + TAG + " M04: back in the same visit\n"
     "      if (state.depthPickedFor === state.rootAhn) return state.maxGen;\n"),
    # M03 (other way): the Map link carries every branch the Wheel is showing
    ("        if (ls[0]) ls[0].href = 'storymap.html?branch=' + many[0];",
     "        if (ls[0]) ls[0].href = 'storymap.html?branches=' + many.join(',');   // " + TAG + " M03"),
]


def apply(path, rules, script=None):
    s = path.read_text(encoding='utf-8')
    out, done, todo = s, 0, 0
    for r in rules:
        old, new = r[0], r[1]
        n = r[2] if len(r) > 2 else 1
        if out.count(new) == n:
            done += 1
            continue
        if out.count(old) != n:
            raise SystemExit('%s: expected %d of %r, found %d' % (path.name, n, old[:70], out.count(old)))
        out = out.replace(old, new)
        todo += 1
    if script:
        start = out.find('<script id="%s">' % TAG)
        if start < 0:
            i = out.rfind('</body>')
            out = out[:i] + script + out[i:]
            todo += 1
        else:
            end = out.index('</script>\n', start) + len('</script>\n')
            if out[start:end] != script:
                out = out[:start] + script + out[end:]
                todo += 1
    if todo and not CHECK:
        path.write_text(out, encoding='utf-8')
    return todo


def main():
    n = apply(ROOT / 'storymap.html', SM, SM_SCRIPT) + apply(ROOT / 'wheel.html', WH)
    print(('%d change(s) needed' if CHECK else '%d change(s) made') % n)
    if CHECK and n:
        sys.exit(1)


if __name__ == '__main__':
    main()
