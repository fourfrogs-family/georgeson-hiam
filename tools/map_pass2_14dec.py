#!/usr/bin/env python3
"""Map of moves, pass 2 of the Council map review (Halley, 14 Dec 2026): fewer rows, a place search, plain names.

Identical in all three archives; safe to run again; --check reports without writing. Run after map_repairs_14dec.py.

  M07  Map style and Fit move onto the map, under + and -: one "Map style" button that opens Four Frogs / Canvas /
       Terrain / Satellite, and a Fit button. A phone loses a whole row of controls before the map; a computer keeps
       them in the same place on every page size (the "fixed" rule).
  M05  Places follows what the map shows (one branch, several, or All), with "Every place in the archive" to widen it,
       and a "Find a place" box that searches the places the archive already has (no outside geocoder).
  M08  The year range over the All panel says what it counts: "On the map, 1762-1987".
  -    "Reset the map" only ever re-framed the map, so it is called "Fit the map".
  -    The All panel's Play button is 44 px, like every other control.

Usage: python3 tools/map_pass2_14dec.py [--check]   (run from the archive root)
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHECK = '--check' in sys.argv
TAG = 'map-pass2-14dec'

SM = [
    # M08: name the population of the range
    ('text-transform:uppercase;color:#4a4250">${OV.min}–${OV.max}</div>',
     'text-transform:uppercase;color:#4a4250">On the map, ${OV.min}–${OV.max}</div>', 'optional'),   # the example archive has no range line
    # the All panel's Play button is 44 px
    ('<button type="button" id="ov-play" aria-label="Play" style="width:40px;height:40px;',
     '<button type="button" id="ov-play" aria-label="Play" style="width:44px;height:44px;'),
    # Fit, not Reset
    ('            Reset the map\n', '            Fit the map\n'),
    # M05: Places follows the map, with a search box
    ("      '<div class=\"ph-body\"></div>' +\n      '<details class=\"ph-listbox\"><summary>All places (' + PH.length + ')</summary>' +",
     "      '<div class=\"ph-find\"><label for=\"ph-find\">Find a place</label><input id=\"ph-find\" type=\"search\" autocomplete=\"off\" spellcheck=\"false\" aria-describedby=\"ph-found\"><span id=\"ph-found\" class=\"ph-found\" aria-live=\"polite\"></span></div>' +\n"
     "      '<div class=\"ph-body\"></div>' +\n"
     "      '<details class=\"ph-listbox\"><summary><span class=\"ph-sum\">All places (' + PH.length + ')</span></summary>' +\n"
     "      '<label class=\"ph-scope\"><input type=\"checkbox\" id=\"ph-allp\"> Every place in the archive</label>' +"),
    ("    panel.querySelector('.ph-prev').addEventListener('click', () => show(cur - 1));\n    panel.querySelector('.ph-next').addEventListener('click', () => show(cur + 1));",
     "    panel.querySelector('.ph-prev').addEventListener('click', () => stepPlace(-1));\n    panel.querySelector('.ph-next').addEventListener('click', () => stepPlace(1));\n"
     "    wireFind();   // " + TAG + " M05"),
    ("      map.fitBounds(L.latLngBounds(PH.map((p) => [p.lat, p.lng])), { padding: [34, 34], maxZoom: 7 });\n    }, 30);\n    show(0, true);",
     "      map.fitBounds(L.latLngBounds(scoped().map((j) => [PH[j].lat, PH[j].lng])), { padding: [34, 34], maxZoom: 7 });\n    }, 30);\n"
     "    refreshPlaces(); show(scoped()[0] || 0, true);"),
    ("    panel.querySelector('.ph-pos').textContent = (i + 1) + ' of ' + PH.length;\n    panel.querySelector('.ph-prev').disabled = i === 0;\n    panel.querySelector('.ph-next').disabled = i === PH.length - 1;",
     "    { const sc = scoped(), k = sc.indexOf(i);\n"
     "      panel.querySelector('.ph-pos').textContent = k < 0 ? '' : (k + 1) + ' of ' + sc.length;\n"
     "      panel.querySelector('.ph-prev').disabled = k <= 0;\n"
     "      panel.querySelector('.ph-next').disabled = k < 0 || k >= sc.length - 1; }"),
    ("  const wide = () => window.matchMedia('(min-width:1024px)').matches;\n",
     "  const wide = () => window.matchMedia('(min-width:1024px)').matches;\n"
     "  // " + TAG + " M05: the places of what the map shows (one branch, several, or All); \"Every place in the archive\" widens it\n"
     "  const norm = (t) => String(t || '').normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();\n"
     "  function shownBranches() { try { return state.overview ? ovList() : [state.branch]; } catch (e) { return null; } }\n"
     "  function everyPlace() { const a = document.getElementById('ph-allp'); const s = shownBranches(); return (a && a.checked) || !s || s.length >= Object.keys(BRANCH_META).length; }\n"
     "  function scoped() { const s = shownBranches(), all = everyPlace(); return PH.map((p, j) => j).filter((j) => all || (PH[j].br || [PH[j].b]).some((b) => s.includes(b))); }\n"
     "  function stepPlace(d) { const sc = scoped(), k = sc.indexOf(cur); const n = k < 0 ? 0 : k + d; if (n >= 0 && n < sc.length) show(sc[n]); }\n"
     "  function refreshPlaces() {\n"
     "    if (!panel) return;\n"
     "    const sc = new Set(scoped()), q = norm((document.getElementById('ph-find') || {}).value).trim();\n"
     "    let found = 0;\n"
     "    panel.querySelectorAll('.ph-list li').forEach((li) => { const j = +li.firstChild.dataset.i; const ok = sc.has(j) && (!q || norm(PH[j].n).includes(q)); li.hidden = !ok; if (ok) found++; });\n"
     "    if (layer) PH.forEach((p, j) => { if (sc.has(j) || j === cur) { if (!layer.hasLayer(p.m)) layer.addLayer(p.m); } else if (layer.hasLayer(p.m)) layer.removeLayer(p.m); });\n"
     "    const s = shownBranches() || [], all = everyPlace();\n"
     "    panel.querySelector('.ph-sum').textContent = (all ? 'All places' : 'Places for ' + (s.length === 1 ? (NAME[s[0]] || BRANCH_META[s[0]].name.split(' ')[0]) : 'these branches')) + ' (' + sc.size + ')';\n"
     "    const a = document.getElementById('ph-allp'); if (a) a.parentElement.hidden = !s.length || s.length >= Object.keys(BRANCH_META).length;\n"
     "    const f = document.getElementById('ph-found'); if (f) f.textContent = q ? (found ? found + (found === 1 ? ' place' : ' places') : 'No place by that name here') : '';\n"
     "  }\n"
     "  function wireFind() {\n"
     "    const box = document.getElementById('ph-find'), lb = panel.querySelector('.ph-listbox');\n"
     "    box.addEventListener('input', () => { refreshPlaces(); if (box.value.trim()) lb.open = true; });\n"
     "    box.addEventListener('keydown', (e) => { if (e.key !== 'Enter') return; e.preventDefault(); const first = panel.querySelector('.ph-list li:not([hidden]) button'); if (first) first.click(); });\n"
     "    { const z = panel.querySelector('.ph-zoom'), z2 = z.cloneNode(true); z.replaceWith(z2);   // 'Show all on the map' shows the places in view, not every place\n"
     "      z2.addEventListener('click', () => map.flyToBounds(L.latLngBounds(scoped().map((j) => [PH[j].lat, PH[j].lng])), { padding: [24, 24], duration: 0.8, animate: !matchMedia('(prefers-reduced-motion: reduce)').matches })); }\n"
     "    document.getElementById('ph-allp').addEventListener('change', () => { refreshPlaces(); const sc = scoped(); if (sc.indexOf(cur) < 0 && sc.length) show(sc[0]); else show(cur, true); });\n"
     "    // the places follow a branch change while the panel is open\n"
     "    const tabs = document.querySelectorAll('.branch-tab, #all-branches-tab');\n"
     "    tabs.forEach((t) => t.addEventListener('click', () => setTimeout(() => { if (!on) return; refreshPlaces(); const sc = scoped(); if (sc.indexOf(cur) < 0 && sc.length) show(sc[0], true); else show(cur, true); }, 400)));\n"
     "  }\n"),
]

SM_CSS = """<style id="%s">
  /* Council map review pass 2 (tools/map_pass2_14dec.py) */
  #ph-panel .ph-find { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin: 0 0 10px; }
  #ph-panel .ph-find label { font: 600 14px Inter, sans-serif; color: #2a1a2c; }
  #ph-panel #ph-find { flex: 1 1 160px; min-width: 0; min-height: 44px; box-sizing: border-box; padding: 0 12px; border: 1px solid #C9C2B4; border-radius: 10px; background: #fff; font: 400 16px Inter, sans-serif; color: #2a1a2c; }
  #ph-panel .ph-found { flex-basis: 100%%; font: 500 13px Inter, sans-serif; color: #4a4250; min-height: 0; }
  #ph-panel .ph-found:empty { display: none; }
  #ph-panel .ph-scope { display: flex; align-items: center; gap: 10px; min-height: 44px; font: 500 14px Inter, sans-serif; color: #2a1a2c; cursor: pointer; }
  #ph-panel .ph-scope[hidden], #ph-panel .ph-list li[hidden] { display: none; }
  #ph-panel .ph-scope input { width: 20px; height: 20px; accent-color: #351f38; }
  /* M07: map style + Fit live on the map, under + and - */
  html body #mf-tools .mf-maps.ffs-moved { display: none !important; }
  html body #mf-tools #reset-overview-btn { display: none !important; }
  .ffs-ctl { position: relative; display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
  .leaflet-top.ffs-raised { z-index: 1200; }
  .leaflet-container.ffs-map-raised { z-index: 30 !important; }   /* while the style menu is open the map sits above the bar's overflow (06 F-mm-a) */   /* the open menu sits above the play bar (C7, 14 Dec) */
  .ffs-ctl > button { display: inline-flex; align-items: center; justify-content: center; gap: 6px; min-width: 44px; min-height: 44px; padding: 0 12px; border: 1px solid #C9C2B4; border-radius: 10px; background: #fff; color: #2a1a2c; font: 600 14px Inter, sans-serif; box-shadow: 0 1px 4px rgba(42,26,44,.18); cursor: pointer; }
  .ffs-ctl > button:focus-visible, .ffs-menu button:focus-visible { outline: 3px solid #b79fba; outline-offset: 2px; }
  .ffs-ctl svg { width: 18px; height: 18px; flex: none; }
  .ffs-menu { position: absolute; left: calc(100%% + 8px); top: 0; z-index: 2; display: flex; flex-direction: column; gap: 2px; padding: 4px; background: #fff; border: 1px solid #e4dccf; border-radius: 12px; box-shadow: 0 10px 28px rgba(42,26,44,.22); }
  .ffs-menu[hidden] { display: none; }
  .ffs-menu .basemap-btn { min-height: 44px !important; min-width: 150px; justify-content: flex-start; text-align: left; padding: 0 14px !important; border-radius: 8px !important; font: 500 15px Inter, sans-serif !important; }
  .ffs-menu .basemap-btn.ffs-on { background: #351f38 !important; color: #fff !important; }
</style>
""" % TAG

SM_SCRIPT = r"""<script id="%s">
/* Council map review pass 2 (tools/map_pass2_14dec.py): Map style and Fit sit on the map, under + and -.
   The style buttons are the page's own (moved, not copied), so the Four Frogs style and every basemap keep working. */
(function () {
  const ICON_FIT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>';
  const ICON_STYLE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linejoin="round" d="M12 3 3 8l9 5 9-5-9-5zM3 13l9 5 9-5"/></svg>';
  function build() {
    const maps = document.querySelector('#mf-tools .mf-maps'), reset = document.getElementById('reset-overview-btn');
    if (!maps || !reset || typeof map === 'undefined' || typeof L === 'undefined') return setTimeout(build, 150);
    if (document.getElementById('ffs-style')) return;
    const ctl = L.control({ position: 'topleft' });
    ctl.onAdd = function () {
      const d = L.DomUtil.create('div', 'ffs-ctl');
      d.innerHTML = '<button type="button" id="ffs-fit" aria-label="Fit the map to what is showing" title="Fit the map to what is showing">' + ICON_FIT + '<span>Fit</span></button>' +
        '<button type="button" id="ffs-style" aria-expanded="false" aria-controls="ffs-menu">' + ICON_STYLE + '<span class="ffs-name"></span></button>' +
        '<div class="ffs-menu" id="ffs-menu" role="group" aria-label="Map style" hidden></div>';
      L.DomEvent.disableClickPropagation(d); L.DomEvent.disableScrollPropagation(d);
      return d;
    };
    ctl.addTo(map);
    const menu = document.getElementById('ffs-menu'), sb = document.getElementById('ffs-style');
    [].slice.call(maps.querySelectorAll('.basemap-btn')).forEach((b) => menu.appendChild(b));
    maps.classList.add('ffs-moved');
    const name = () => { const on = [].slice.call(menu.querySelectorAll('.basemap-btn')).find((b) => /(^|\s)(bg-branch|text-white)(\s|$)/.test(b.className)) || menu.querySelector('.basemap-btn');
      [].forEach.call(menu.querySelectorAll('.basemap-btn'), (b) => { const me = b === on; b.classList.toggle('ffs-on', me); b.setAttribute('aria-pressed', String(me)); });
      sb.querySelector('.ffs-name').textContent = on ? on.textContent.trim() : 'Map style';
      sb.setAttribute('aria-label', 'Map style: ' + (on ? on.textContent.trim() : '')); };
    // the menu opens beside the buttons and is kept inside the map, so a short window never pushes it under the play bar
    const place = () => { const m = map.getContainer().getBoundingClientRect(), c = menu.parentElement.getBoundingClientRect(), b = sb.getBoundingClientRect(), z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1;
      let bar = Math.min(m.bottom, window.innerHeight); [].forEach.call(document.querySelectorAll('#play-pause-btn, #ov-controls'), (e) => { const r = e.getBoundingClientRect(); if (r.height && r.top > b.top && r.top < bar) bar = r.top; });
      const h = menu.getBoundingClientRect().height, top = Math.max(m.top + 8, Math.min(b.top, bar - 8 - h));
      menu.style.top = ((top - c.top) / z) + 'px'; };
    const open = (v) => { menu.hidden = !v; sb.setAttribute('aria-expanded', String(v)); const lt = menu.closest('.leaflet-top'); if (lt) lt.classList.toggle('ffs-raised', !!v); map.getContainer().classList.toggle('ffs-map-raised', !!v); if (v) place(); };
    sb.addEventListener('click', () => { open(menu.hidden); if (!menu.hidden) { const f = menu.querySelector('.ffs-on') || menu.querySelector('button'); if (f) f.focus(); } });
    menu.addEventListener('click', (e) => { if (e.target.closest('.basemap-btn')) setTimeout(() => { name(); open(false); sb.focus(); }, 0); });
    menu.addEventListener('keydown', (e) => { if (e.key === 'Escape') { open(false); sb.focus(); } });
    document.addEventListener('click', (e) => { if (e.isTrusted && !e.target.closest('.ffs-ctl')) open(false); });
    new MutationObserver(name).observe(menu, { attributes: true, subtree: true, attributeFilter: ['class'] });
    document.getElementById('ffs-fit').addEventListener('click', () => reset.click());
    name();
  }
  if (document.readyState === 'complete') setTimeout(build, 700); else window.addEventListener('load', () => setTimeout(build, 700));
})();
</script>
""" % TAG


def block(out, tag, text, kind):
    start = out.find('<%s id="%s">' % (kind, tag))
    if start < 0:
        i = out.rfind('</body>')
        return out[:i] + text + out[i:], 1
    end = out.index('</%s>\n' % kind, start) + len('</%s>\n' % kind)
    if out[start:end] == text:
        return out, 0
    return out[:start] + text + out[end:], 1


def main():
    path = ROOT / 'storymap.html'
    s = path.read_text(encoding='utf-8')
    out, todo = s, 0
    for r in SM:
        old, new = r[0], r[1]
        if out.count(new) == 1:
            continue
        if len(r) > 2 and out.count(old) == 0:
            continue
        if out.count(old) != 1:
            raise SystemExit('storymap.html: expected one %r, found %d' % (old[:70], out.count(old)))
        out = out.replace(old, new)
        todo += 1
    out, n1 = block(out, TAG, SM_CSS, 'style')
    out, n2 = block(out, TAG + '-js', SM_SCRIPT.replace('<script id="%s">' % TAG, '<script id="%s-js">' % TAG), 'script')
    todo += n1 + n2
    if todo and not CHECK:
        path.write_text(out, encoding='utf-8')
    print(('%d change(s) needed' if CHECK else '%d change(s) made') % todo)
    if CHECK and todo:
        sys.exit(1)


if __name__ == '__main__':
    main()
