#!/usr/bin/env python3
"""StoryMap: one Family lines row in one fixed spot (Halley, 12 Dec 2026).

"this should stay in the same spot on each page in the same fixed spot and should carry over from
page to page. it should not jump around or behave different from page to page. it should be
predictable and reliable and also can be hidden"

Adds <style id="famlines-css"> and <script id="famlines-js"> before </body> of storymap.html.
Same code in every archive (data-driven from BRANCH_META). Idempotent: replaces its own blocks.
Usage: famlines.py path/to/storymap.html
"""
import re, sys

CSS = r'''<style id="famlines-css">
  /* One Family lines row (12 Dec 2026): on the map it sits between the map styles and Places; on the Timeline
     it is the first row. Same chips, same order, same behaviour everywhere; it can be folded away. */
  #ff-lines { display: flex; align-items: center; gap: 8px; flex: 1 1 auto; min-width: 0; }
  #ff-lines .fl-toggle { flex: 0 1 auto; min-width: 0; display: inline-flex; align-items: center; gap: 6px; min-height: 44px; padding: 0 12px; border: 1px solid #e4dccf; border-radius: 10px; background: #fff; color: #2a1a2c; font: 600 14px Inter, system-ui, sans-serif; cursor: pointer; white-space: nowrap; }
  #ff-lines .fl-toggle .fl-sum { display: inline-block; min-width: 0; flex: 0 1 auto; font-weight: 500; color: #4a4250; max-width: 220px; overflow: hidden; text-overflow: ellipsis; }   /* folded: the summary gives way, so Clear always fits (06 F-55b) */
  #ff-lines .fl-toggle[aria-expanded="true"] .fl-sum { display: none; }
  #ff-lines .fl-toggle[aria-expanded="true"] { flex: none; }
  /* phone and tablet: the bar is one column; never wrap it into a second column off the screen (Bigger text at 320 px, 06 F-55b) */
  @media (max-width: 1023px) { html body #mf-bar { flex-wrap: nowrap; } }
  #ff-lines .fl-toggle svg { width: 14px; height: 14px; transition: transform .15s; }
  #ff-lines .fl-toggle[aria-expanded="false"] svg { transform: rotate(-90deg); }
  #ff-lines #fl-chips { display: flex; align-items: center; gap: 6px; flex: 0 1 auto; min-width: 0; overflow-x: auto; flex-wrap: nowrap; scrollbar-width: thin; padding: 2px 2px 2px 0; }
  #ff-lines #fl-chips[hidden] { display: none; }
  #ff-lines #fl-chips > * { flex: none; }
  #ff-lines .fl-chip { min-height: 44px; padding: 0 14px; border-radius: 999px; border: 1px solid #e4dccf; background: #fff; color: #2a1a2c; font: 500 14px Inter, system-ui, sans-serif; cursor: pointer; box-shadow: inset 4px 0 0 var(--fl-c, #2a1a2c); white-space: nowrap; }
  #ff-lines .fl-chip.fl-clear { flex: none; padding: 0 8px; box-shadow: none; background: none; border-color: transparent; text-decoration: underline; text-underline-offset: .3em; }
  #ff-lines .fl-chip[aria-pressed="true"] { background: var(--fl-c, #2a1a2c); border-color: var(--fl-c, #2a1a2c); color: var(--fl-on, #fff); font-weight: 600; box-shadow: none; }
  #ff-lines .fl-chip:focus-visible, #ff-lines .fl-toggle:focus-visible { outline: 3px solid #2a1a2c; outline-offset: 2px; }
  #ff-lines .fl-fam { display: inline-flex; align-items: center; gap: 6px; margin-left: 6px; font: 600 12px Inter, system-ui, sans-serif; letter-spacing: .06em; text-transform: uppercase; color: #4a4250; }
  #ff-lines .fl-fam i { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
  /* the old chip rows give way to this one; the counts (ancestors, photos) stay where they were */
  html body:not(#ff-r4):not(.ff-r4) #line-filters > :not(.ov-counts) { display: none !important; }
  html body:not(#ff-r4):not(.ff-r4) #line-filters:not(:has(.ov-counts)) { display: none !important; }
  html body:not(#ff-r4):not(.ff-r4) #mf-side-lines:not(:has(.ov-counts)) { display: none !important; }
  html body:not(#ff-r4):not(.ff-r4) #tl-line-filters, #tl-bar .tlb-lines > .tlb-label { display: none !important; }
  html body:not(#ff-r4):not(.ff-r4) #mf-side-lines { padding: 6px 18px 0 !important; }
  html body:not(#ff-r4):not(.ff-r4) #line-filters .ov-counts { display: flex !important; flex-direction: row !important; flex-wrap: wrap; align-items: center; gap: 0 18px; margin: 0 !important; padding: 0 !important; border: 0 !important; }
  html body:not(#ff-r4):not(.ff-r4) #line-filters .ov-counts .ov-count { min-height: 44px; }
  /* the chip row scrolls sideways when it is long: the edge fades where there is more, and a mouse wheel scrolls it */
  #ff-lines #fl-chips.fl-more-r { -webkit-mask-image: linear-gradient(90deg, #000 calc(100% - 40px), transparent); mask-image: linear-gradient(90deg, #000 calc(100% - 40px), transparent); }
  #ff-lines #fl-chips.fl-more-l { -webkit-mask-image: linear-gradient(90deg, transparent, #000 40px); mask-image: linear-gradient(90deg, transparent, #000 40px); }
  #ff-lines #fl-chips.fl-more-l.fl-more-r { -webkit-mask-image: linear-gradient(90deg, transparent, #000 40px, #000 calc(100% - 40px), transparent); mask-image: linear-gradient(90deg, transparent, #000 40px, #000 calc(100% - 40px), transparent); }
  html body.mf-ov:not(#ff-r4):not(.ff-r4) #mf-side > #mf-strip { display: none !important; }   /* no stop card in the all-branches view */
  html body:not(#ff-r4):not(.ff-r4) #mf-side > #mf-side-lines:not([hidden]) + * + * + #ov-panel, html body:not(#ff-r4):not(.ff-r4) #mf-side-lines:not([hidden]) ~ #ov-panel { padding-top: 8px !important; }
  #tl-bar .tlb-lines > #ff-lines { margin-right: 10px; }
  html body:not(#ff-r4):not(.ff-r4) #mf-tools { min-width: 0 !important; }
  html body:not(#ff-r4):not(.ff-r4) #mf-tools > #ff-lines { margin: 0 4px; flex: 1 1 0; min-width: 0; }
  #mf-tools > #ff-lines ~ .mf-space { display: none; }
  html body:not(#ff-r4):not(.ff-r4) [data-ov-wave][aria-current="step"] { outline: 3px solid #2a1a2c; outline-offset: -1px; background: #F3EFE6 !important; }
  @media (max-width: 1023px) {
    html body:not(#ff-r4):not(.ff-r4) #mf-tools > #ff-lines { order: 10; flex: 1 0 100%; margin: 0; }
  }
  @media (max-width: 700px) {
    #tl-bar .tlb-lines > #ff-lines { flex: 1 0 100%; margin: 0 0 8px; }
  }
</style>'''

JS = r'''<script id="famlines-js">
(function () {
  // the picks belong to this archive (C7 L-fl-1, 14 Dec 2026): one origin serves every archive, so the key carries its folder
  const KEY = 'ff-family-lines:' + location.pathname.slice(0, location.pathname.lastIndexOf('/') + 1), OLDKEY = 'ff-family-lines', HKEY = 'ff-lines-hidden';
  const Q0 = location.search;   // the address as it arrived (the page rewrites it once it starts)
  const $ = (id) => document.getElementById(id);
  const esc = (t) => String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
  const real = (b) => ((BRANCH_META[b] || {}).lineFilters || []).filter((f) => f.key !== 'ALL');
  const famName = (b) => BRANCH_META[b].name.split(' ')[0];
  // which branches show right now, in archive order
  function fams() {
    if (state.view === 'timeline') return tlBranchList();
    if (state.overview) return ovList();
    return [state.branch];
  }
  // which lines are picked right now ([] = every line of the branches showing)
  function picks() {
    if (state.view === 'timeline') { const f = fams(); return [...state.tlLines].filter((k) => f.includes(k.split('|')[0])); }
    if (state.overview) return ovLineKeys();
    const all = real(state.branch).map((f) => f.key);
    const cur = isMulti() ? state.multiLines.slice() : [state.activeLine];
    if (cur.length >= all.length) return [];
    return cur.map((k) => state.branch + '|' + k);
  }
  let busy = false;
  function apply(keys) {
    busy = true;
    try {
      const f = fams(); keys = keys.filter((k) => f.includes(k.split('|')[0]) && real(k.split('|')[0]).some((x) => x.key === k.split('|')[1]));
      if (state.view === 'timeline') { state.tlLines = new Set(keys); renderTimeline(); }
      else if (state.overview) { OV.lines = new Set(keys); ovLinesChanged('.fl-none'); }
      else {
        const b = state.branch, all = real(b).map((x) => x.key);
        const mine = keys.map((k) => k.slice(b.length + 1));
        if (!mine.length || mine.length >= all.length) { if (all.length > 1) { state.multiLines = all.slice(); setActiveLine('MULTI'); } else setActiveLine(all[0]); }
        else if (mine.length === 1) setActiveLine(mine[0]);
        else { state.multiLines = all.filter((x) => mine.includes(x)); setActiveLine('MULTI'); }
      }
    } finally { busy = false; }
    save(); render();
  }
  // what this page shows is saved for the other pages only once the visitor has picked something here,
  // so a first visit's default branch does not narrow the Calendar or the Family tree
  let touched = false;
  document.addEventListener('click', (ev) => { if (ev.target.closest && ev.target.closest('.branch-tab, #all-branches-tab, #ff-lines button, #tab-timeline, #tab-storymap, [data-ov-branch], .line-pill')) touched = true; }, true);
  function save() {
    if (!touched) return;
    try { localStorage.setItem(KEY, JSON.stringify({ branches: fams(), lines: picks() })); } catch (e) {}
  }
  function saved() { try { return JSON.parse(localStorage.getItem(KEY) || localStorage.getItem(OLDKEY) || 'null'); } catch (e) { return null; } }
  function hidden() { try { return localStorage.getItem(HKEY) === '1'; } catch (e) { return false; } }
  function summary(p) {
    if (!p.length) return 'All';
    const names = p.map((k) => { const [b, l] = k.split('|'); const f = real(b).find((x) => x.key === l); return f ? f.label : l; });
    return names.length > 3 ? names.length + ' picked' : names.join(' + ');
  }
  let box = null;
  function render(focusKey) {
    if (!box) return;
    const f = fams(), p = picks(), many = f.length > 1, hide = hidden();
    const chev = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
    let h = `<button type="button" class="fl-toggle" aria-expanded="${!hide}" aria-controls="fl-chips" title="${hide ? 'Show' : 'Hide'} the family lines">${chev}Family lines<span class="fl-sum">· ${esc(summary(p))}</span></button>`;
    h += `<div id="fl-chips" role="group" aria-label="Family lines"${hide ? ' hidden' : ''}>`;
    f.forEach((b) => {
      const tints = lineTintsFor(b), meta = BRANCH_META[b];
      real(b).forEach((x) => {
        const k = b + '|' + x.key, on = p.includes(k), c = tints[x.key] || meta.color;
        h += `<button type="button" class="fl-chip" data-k="${esc(k)}" aria-pressed="${on}" style="--fl-c:${c};--fl-on:${readableOn(c)}" aria-label="${esc(x.label)} line, ${esc(famName(b))} branch">${esc(x.label)}</button>`;
      });
    });
    // no "All lines" chip and no family names (Halley, 12 Dec: the header pills already say which families): a Clear button shows only once a line is picked
    h += '</div>';
    if (p.length) h += `<button type="button" class="fl-chip fl-clear" data-k="" aria-label="Clear the picked lines and show all lines">Clear</button>`;
    box.innerHTML = h;
    const ch = box.querySelector('#fl-chips');
    const edges = () => { ch.classList.toggle('fl-more-l', ch.scrollLeft > 2); ch.classList.toggle('fl-more-r', ch.scrollLeft + ch.clientWidth < ch.scrollWidth - 2); };
    ch.addEventListener('scroll', edges, { passive: true });
    ch.addEventListener('wheel', (ev) => { if (Math.abs(ev.deltaY) > Math.abs(ev.deltaX) && ch.scrollWidth > ch.clientWidth) { ch.scrollLeft += ev.deltaY; ev.preventDefault(); } }, { passive: false });
    requestAnimationFrame(edges);
    if (focusKey != null) { let el = box.querySelector(focusKey === '\u0000t' ? '.fl-toggle' : `.fl-chip[data-k="${focusKey}"]`); if (!el || el.closest('[hidden]')) el = box.querySelector('.fl-toggle');   /* folded: focus the toggle, never a hidden chip (06 F-55a) */ if (el) { el.focus({ preventScroll: true }); const r = el.getBoundingClientRect(), c = ch.getBoundingClientRect(); if (r.left < c.left || r.right > c.right) ch.scrollLeft += r.left - c.left - (c.width - r.width) / 2; edges(); } }
  }
  function click(ev) {
    const t = ev.target.closest('.fl-toggle, .fl-chip'); if (!t) return;
    if (t.classList.contains('fl-toggle')) {
      try { localStorage.setItem(HKEY, hidden() ? '0' : '1'); } catch (e) {}
      render('\u0000t'); return;
    }
    const k = t.dataset.k;
    let p = picks();
    if (!k) p = [];
    else if (p.includes(k)) p = p.filter((x) => x !== k);
    else p = p.concat(k);
    const total = fams().reduce((n, b) => n + real(b).length, 0);
    if (p.length >= total) p = [];
    apply(p);
    render(k || (box.querySelector('.fl-chip') || {}).dataset?.k);
  }
  // put the row in its spot: on the map between the map styles and Places; on the Timeline first in its bar
  function mount() {
    if (!box) return;
    const tl = state.view === 'timeline';
    const spot = tl ? document.querySelector('#tl-bar .tlb-lines') : $('mf-tools');
    if (!spot) return;
    if (tl) { const s = $('tl-search-box'); if (box.parentElement !== spot || box.nextElementSibling !== s) spot.insertBefore(box, s || null); }
    else { const m = spot.querySelector('.mf-maps'); if (m && box.previousElementSibling !== m) m.after(box); }
  }
  // the story panel: the stop or crossing that is playing stays in view
  function keepInView(el) {
    if (!el) return;
    let sc = el.parentElement;
    while (sc && sc !== document.body) { const o = getComputedStyle(sc).overflowY; if ((o === 'auto' || o === 'scroll') && sc.scrollHeight > sc.clientHeight + 2) break; sc = sc.parentElement; }
    if (!sc || sc === document.body) return;
    const r = el.getBoundingClientRect(), s = sc.getBoundingClientRect();
    if (r.top < s.top + 8) sc.scrollTop += r.top - s.top - 8;
    else if (r.bottom > s.bottom - 8) sc.scrollTop += Math.min(r.bottom - s.bottom + 8, r.top - s.top - 8);
  }
  const wrap = (name, after) => {
    const orig = window[name]; if (typeof orig !== 'function') return;
    window[name] = function () { const r = orig.apply(this, arguments); try { after.apply(this, arguments); } catch (e) {} return r; };
  };
  function build() {
    if (!$('mf-tools') || typeof BRANCH_META === 'undefined') return setTimeout(build, 120);
    if ($('ff-lines')) return;
    box = document.createElement('div'); box.id = 'ff-lines';
    box.addEventListener('click', click);
    // a view switch carries the branches and the lines over (Map and Timeline used to keep their own)
    const origSwitch = window.switchView;
    window.switchView = function (v) {
      const from = state.view, keepB = fams(), keepL = picks();
      const r = origSwitch.apply(this, arguments);
      try {
        if (from !== v) {
          busy = true;
          if (v === 'timeline') { state.tlBranches = new Set(keepB); state.tlLines = new Set(keepL); paintBranchTabs(); syncWheelLink(); renderTimeline(); }
          else if (keepB.length > 1) { ovShow(keepB); if (keepL.length) { OV.lines = new Set(keepL); ovLinesChanged('.fl-none'); } }
          else if (keepB.length === 1) { if (state.branch !== keepB[0]) buildBranchExperience(keepB[0]); busy = false; apply(keepL); }
          busy = false;
        }
      } catch (e) { busy = false; }
      mount(); render(); save(); return r;
    };
    ['setActiveLine', 'buildBranchExperience', 'ovPanelRender', 'renderTimeline', 'ovTeardown', 'paintBranchTabs'].forEach((n) => wrap(n, () => { if (!busy) { mount(); render(); save(); } }));
    wrap('ovWaveMarks', () => keepInView(document.querySelector('#mf-side [data-ov-wave][aria-pressed="true"]')));
    // while the shared map plays, the crossing it has reached is marked in the list and kept in view
    wrap('ovDraw', (year) => {
      const rows = [...document.querySelectorAll('[data-ov-wave]')];
      rows.forEach((r) => r.removeAttribute('aria-current'));
      if (!OV.timer || year == null) return;
      let cur = null;
      rows.forEach((r) => { const w = OV_WAVES[Number(r.dataset.ovWave)]; if (w && w.y0 <= year) cur = r; });
      if (cur) { cur.setAttribute('aria-current', 'step'); keepInView(cur); }
    });
    wrap('ovStop', () => document.querySelectorAll('[data-ov-wave][aria-current]').forEach((r) => r.removeAttribute('aria-current')));
    mount(); render();
    // a visit with no branch or line in the address picks up where the last page left off
    const q = new URLSearchParams(Q0), sv = saved();
    if (sv && !['branch', 'branches', 'line', 'era', 'view', 'j'].some((x) => q.has(x)) && Array.isArray(sv.branches) && sv.branches.length) {
      const B = sv.branches.filter((b) => BRANCH_META[b]), L = (sv.lines || []).filter((k) => B.includes(k.split('|')[0]));
      const same = B.join() === fams().join() && L.slice().sort().join() === picks().slice().sort().join();
      if (B.length && !same) {
        try {
          busy = true;
          if (state.view === 'timeline') { state.tlBranches = new Set(B); state.tlLines = new Set(L); paintBranchTabs(); renderTimeline(); }
          else if (B.length > 1) { ovShow(B); if (L.length) { OV.lines = new Set(L); ovLinesChanged('.fl-none'); } }
          else { if (state.branch !== B[0]) buildBranchExperience(B[0]); busy = false; apply(L); }
        } catch (e) {} finally { busy = false; }
        mount(); render();
      }
    }
    save();
  }
  if (document.readyState === 'complete') setTimeout(build, 700); else window.addEventListener('load', () => setTimeout(build, 700));
})();
</script>'''


def main(path):
    s = open(path, encoding='utf-8').read()
    for blk_id in ('famlines-css', 'famlines-js'):
        s = re.sub(r'\n?<(style|script) id="%s">.*?</\1>' % blk_id, '', s, flags=re.S)
    i = s.rindex('</body>')
    s = s[:i] + CSS + '\n' + JS + '\n' + s[i:]
    open(path, 'w', encoding='utf-8').write(s)
    print('ok', path)


if __name__ == '__main__':
    main(sys.argv[1])
