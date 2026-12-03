"""Year by year on the Calendar: a compact ledger (one line per event, tap for the full card) under a strip of
decade bars that doubles as the way to jump around. The same edit works on calendar.html and on the page
template inside tools/build_calendar.py.   python3 -I tools/calendar/years_ledger.py IN OUT [--trial]"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
if 'function yearGroups' in s:
    sys.exit('Already has the ledger.')
a = s.find('function renderYears() {'); b = s.find("state.view = /[?&]view=years/", a)
css_at = '  .yjump { display:flex;'
if a < 0 or b < 0 or s.count(css_at) != 1:
    sys.exit('Calendar page has changed; not edited.')
JS = r'''// Year by year. A century with fewer than this many events is not split into decades: it is shown as one group,
// and small centuries next to each other are joined ("Before 1700"). Set per family.
const SMALL_CENTURY = 20;
function yearGroups(all) {
  const perC = new Map(); all.forEach((e) => { const c = Math.floor(e.y / 100) * 100; perC.set(c, (perC.get(c) || 0) + 1); });
  const cs = [...perC.keys()].sort((a, b) => a - b), first = cs[0], last = cs[cs.length - 1], groups = [];
  let run = null;
  const close = () => { if (!run) return; const lo = run[0], hi = run[run.length - 1];
    groups.push({ id: 'g' + lo, merged: true, from: lo, to: hi + 100, label: lo === first ? 'Before ' + (hi + 100) : hi === last ? lo + ' and after' : lo === hi ? lo + 's' : lo + ' to ' + (hi + 99), short: lo === first ? 'Before ' + (hi + 100) : String(lo) }); run = null; };
  cs.forEach((c) => {
    if (perC.get(c) < SMALL_CENTURY) { if (run && run[run.length - 1] !== c - 100) close(); (run = run || []).push(c); return; }
    close();
    for (let d = c; d < c + 100; d += 10) groups.push({ id: 'd' + d, from: d, to: d + 10, label: d + 's', short: d % 100 === 0 ? String(d) : '' });
  });
  close();
  groups.forEach((g) => { g.list = all.filter((e) => e.y >= g.from && e.y < g.to); });
  // empty decades at the two ends are dropped; empty ones in the middle stay so the strip keeps its time scale
  while (groups.length && !groups[0].list.length) groups.shift();
  while (groups.length && !groups[groups.length - 1].list.length) groups.pop();
  return groups;
}
function yearRow(e, prev) {
  const c = (BR[e.b] || ['', '#545E58'])[1];
  const who = e.p.map((p) => p[1] ? `<a href="wheel.html?person=${esc(p[1])}" title="Open on the Wheel">${esc(p[0])}</a>` : esc(p[0])).join(' &amp; ');
  return `<details class="yr" style="--c:${c}"><summary><span class="y">${e.y !== prev ? e.y : ''}</span><span class="t">${iconFor(e.e)}<span>${esc(e.e)}</span></span><span class="w"><b>${who}</b>${e.pl ? `<i>${esc(e.pl)}</i>` : ''}</span></summary>${card(e, true)}</details>`;
}
function renderYears() {
  const all = EVENTS.concat(UNDATED).filter((e) => e.y && shown(e)).sort((a, b) => a.y - b.y || a.m - b.m || a.d - b.d);
  const wide = window.matchMedia('(min-width:1000px)').matches, lanes = wide && state.lanes;
  const sub = document.getElementById('yrs-sub');
  sub.innerHTML = (all.length ? `${all.length} dated events, from ${all[0].y} to ${all[all.length - 1].y}, oldest first. Tap a line for the details.` : 'Nothing to show for this choice of branches')
    + `<span class="seg ylay" role="group" aria-label="Layout"><button class="segb ${lanes ? '' : 'on'}" data-lay="list">One list</button><button class="segb ${lanes ? 'on' : ''}" data-lay="lanes">Side by side</button></span>`;
  sub.querySelectorAll('[data-lay]').forEach((b) => b.addEventListener('click', () => { state.lanes = b.dataset.lay === 'lanes'; renderYears(); }));
  document.getElementById('years').classList.toggle('lanes-on', lanes);
  const groups = yearGroups(all), allKeys = Object.keys(BR), keys = allKeys.filter((k) => !state.sel.size || state.sel.has(k));
  // where each branch's own events begin, so a late-starting branch is one tap away and not a long scroll
  const starts = keys.map((k) => { const e = all.find((x) => x.b === k); const g = e && groups.find((gr) => e.y >= gr.from && e.y < gr.to); return e ? [k, e.y, g.id] : null; }).filter(Boolean);
  let h = lanes ? `<div class="lanehead" style="grid-template-columns:repeat(${keys.length}, minmax(0,1fr))">${keys.map((k) => { const st = starts.find((x) => x[0] === k); return `<button type="button" style="--c:${BR[k][1]}" ${st ? `data-go="${st[2]}"` : 'disabled'} title="Go to where the ${BR[k][0]} events begin"><i></i>${BR[k][0]}${st ? `<small>from ${st[1]} &darr;</small>` : ''}</button>`; }).join('')}</div>`
    : (starts.length > 1 ? `<div class="ystarts"><span>Go to the first</span>${starts.map((st) => `<button type="button" style="--c:${BR[st[0]][1]}" data-go="${st[2]}"><i></i>${BR[st[0]][0]} ${st[1]}</button>`).join('')}</div>` : '');
  groups.forEach((g) => {
    if (!g.list.length) return;
    h += `<h2 class="decade" id="${g.id}">${g.label}<span>${g.list.length} ${g.list.length === 1 ? 'event' : 'events'}</span></h2>`;
    if (lanes) {
      // one column for each branch, so the same years can be read across the family
      h += `<div class="lanes" style="grid-template-columns:repeat(${keys.length}, minmax(0,1fr))">` + keys.map((k) => { let prev = null; const mine = g.list.filter((e) => e.b === k);
        return `<div class="ledger${mine.length ? '' : ' none'}">${mine.map((e) => { const r = yearRow(e, prev); prev = e.y; return r; }).join('')}</div>`; }).join('') + '</div>';
      const rest = g.list.filter((e) => !BR[e.b]);
      if (rest.length) { let prev = null; h += '<div class="ledger" style="margin-top:8px">' + rest.map((e) => { const r = yearRow(e, prev); prev = e.y; return r; }).join('') + '</div>'; }
    } else {
      let prev = null;
      h += '<div class="ledger">' + g.list.map((e) => { const r = yearRow(e, prev); prev = e.y; return r; }).join('') + '</div>';
    }
  });
  document.getElementById('yrs-list').innerHTML = h;
  document.querySelectorAll('#yrs-list [data-go]').forEach((b) => b.addEventListener('click', () => document.getElementById(b.dataset.go).scrollIntoView({ behavior: 'smooth', block: 'start' })));
  // the strip: one bar per decade (or per joined group), coloured by branch; tap a bar to go there
  const j = document.getElementById('yrs-jump');
  j.className = 'ystrip';
  if (j.parentElement.id !== 'years') document.getElementById('years').insertBefore(j, document.getElementById('yrs-list'));
  if (!all.length) { j.innerHTML = ''; return; }
  let max = 1; groups.forEach((g) => { if (!g.merged && g.list.length > max) max = g.list.length; });
  j.innerHTML = groups.map((g, n) => {
    const list = g.list;
    const segs = allKeys.map((k) => { const c = list.filter((e) => e.b === k).length; return c ? `<span style="flex:${c};background:${BR[k][1]}"></span>` : ''; }).join('')
      + (list.some((e) => !BR[e.b]) ? `<span style="flex:${list.filter((e) => !BR[e.b]).length};background:#8A918C"></span>` : '');
    const lastOne = n === groups.length - 1;
    return `<button type="button" class="yb${g.merged ? ' merged' : ''}${n && groups[n - 1].merged ? ' am' : ''}" data-g="${g.id}" ${list.length ? '' : 'disabled'} title="${g.label}: ${list.length} ${list.length === 1 ? 'event' : 'events'}" aria-label="${g.label}, ${list.length} events"><span class="col" style="height:${list.length ? Math.max(6, Math.min(100, Math.round(list.length / max * 100))) : 0}%">${segs}</span>${g.short ? `<em${lastOne && g.merged ? ' style="left:auto;right:0"' : ''}>${g.short}</em>` : ''}</button>`;
  }).join('');
  j.querySelectorAll('.yb:not([disabled])').forEach((b) => b.addEventListener('click', () => document.getElementById(b.dataset.g).scrollIntoView({ behavior: 'smooth', block: 'start' })));
  // the bar for the group being read is marked as the page scrolls
  const heads = [...document.querySelectorAll('#yrs-list h2.decade')];
  const spy = () => {
    if (document.getElementById('years').hidden) return;
    const line = j.getBoundingClientRect().bottom + 60; let cur = heads[0];
    heads.forEach((hd) => { if (hd.getBoundingClientRect().top <= line) cur = hd; });
    j.querySelectorAll('.yb').forEach((b) => b.classList.toggle('now', !!cur && b.dataset.g === cur.id));
  };
  if (!window.__yrsSpy) { window.__yrsSpy = true; window.addEventListener('scroll', () => window.__yrsSpyFn && window.__yrsSpyFn(), { passive: true }); window.addEventListener('resize', () => { if (!document.getElementById('years').hidden) renderYears(); }); }
  window.__yrsSpyFn = spy; spy();
}
'''
CSS = '''  /* Year by year: decade bars on top (they stay in view), a compact ledger underneath */
  .ystrip { position:sticky; top:0; z-index:6; display:flex; align-items:flex-end; gap:2px; height:92px; margin:0 -8px 6px; padding:10px 8px 20px; background:var(--parch); border-bottom:1px solid var(--hair); }
  .ystrip .yb { position:relative; flex:1 1 0; min-width:0; height:100%; padding:0; border:0; background:transparent; cursor:pointer; display:flex; align-items:flex-end; }
  .ystrip .yb[disabled] { cursor:default; }
  .ystrip .yb .col { display:flex; flex-direction:column-reverse; width:100%; border-radius:3px 3px 0 0; overflow:hidden; opacity:.8; }
  .ystrip .yb:hover .col, .ystrip .yb.now .col { opacity:1; }
  .ystrip .yb.now::after { content:''; position:absolute; left:0; right:0; bottom:-5px; height:3px; border-radius:2px; background:var(--ink); }
  .ystrip .yb em { position:absolute; left:0; bottom:-18px; font:600 10px/1 Inter,sans-serif; font-style:normal; color:var(--muted); }
  #yrs-list h2.decade { scroll-margin-top:104px; display:flex; align-items:baseline; gap:10px; }
  #yrs-list h2.decade span { font:500 12px Inter,sans-serif; color:var(--muted); letter-spacing:0; }
  .ledger { border:1px solid var(--hair); border-radius:12px; background:#fff; overflow:hidden; }
  .yr + .yr { border-top:1px solid #F0ECE3; }
  .yr > summary { list-style:none; display:grid; grid-template-columns:50px 104px minmax(0,1fr); align-items:baseline; gap:0 10px; padding:4px 14px 4px 10px; border-left:5px solid var(--c); cursor:pointer; }
  .yr > summary::-webkit-details-marker { display:none; }
  .yr > summary:hover, .yr[open] > summary { background:#FAF8F4; }
  .yr .y { font:700 15px/1.3 'Playfair Display',Georgia,serif; font-variant-numeric:tabular-nums; }
  .yr .t { display:inline-flex; align-items:center; gap:6px; font:600 10.5px/1.3 Inter,sans-serif; letter-spacing:.07em; text-transform:uppercase; color:var(--c); }
  .yr .t svg { flex:none; width:14px; height:14px; }
  .yr .w b { font:600 14px/1.3 Inter,sans-serif; }
  .yr .w b a { text-decoration:none; }
  .yr .w b a:hover { text-decoration:underline; text-underline-offset:3px; }
  .yr .w i { font:400 13px/1.4 Inter,sans-serif; font-style:normal; color:var(--muted); margin-left:8px; }
  .yr > .ev { margin:0 12px 12px 15px; }
  .ystrip .yb.merged { flex:4 1 0; }
  .ystrip .yb em { white-space:nowrap; }
  .ylay { display:none; margin-left:14px; vertical-align:middle; }
  @media (min-width:1000px){ .ylay { display:inline-flex; } }
  /* Side by side: one column for each branch */
  #years.lanes-on { max-width:1320px; }
  .lanehead, .lanes { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:10px; }
  .lanehead { position:sticky; top:92px; z-index:5; padding:10px 0 8px; background:var(--parch); }
  .lanehead button, .ystarts button { display:flex; align-items:center; gap:7px; padding:0; border:0; background:transparent; font:600 13px Inter,sans-serif; color:var(--ink); cursor:pointer; text-align:left; }
  /* each column heading is one large button: the branch and the year its events begin */
  .lanehead button, .ystarts button { display:inline-flex; align-items:center; gap:9px; justify-self:start; padding:9px 18px; border:2px solid var(--c); border-radius:999px; background:#fff; font:700 16px Inter,sans-serif; color:var(--ink); }
  .lanehead small { font:600 14px Inter,sans-serif; color:var(--ink); }
  .lanehead button:hover, .ystarts button:hover { background:color-mix(in srgb, var(--c) 10%, white); text-decoration:none; }
  .lanehead + h2.decade { margin-top:8px; padding-top:0; border-top:0; }
  .lanehead button:hover small, .ystarts button:hover { text-decoration:underline; text-underline-offset:3px; }
  .ystarts { display:flex; flex-wrap:wrap; align-items:center; gap:6px 16px; padding:10px 2px 0; font:500 12px Inter,sans-serif; color:var(--muted); }
  .ystarts > span { font:600 11px Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; }
  .ystarts i { width:9px; height:9px; border-radius:999px; background:var(--c); }
  .lanehead i { width:9px; height:9px; border-radius:999px; background:var(--c); }
  #years.lanes-on #yrs-list h2.decade { scroll-margin-top:160px; }
  .lanes { align-items:start; }
  .lanes .ledger.none { border-style:dashed; background:transparent; min-height:38px; }
  .lanes .yr > summary { grid-template-columns:40px minmax(0,1fr); padding:4px 10px 4px 8px; grid-template-columns:40px auto minmax(0,1fr); gap:0 8px; }
  .lanes .yr .t span { display:none; }
  .lanes .yr .w i { display:inline; margin-left:6px; font-size:12px; }
  .lanes .yr > .ev { margin:0 8px 8px 10px; padding:10px 12px; }
  .lanes .yr > .ev .who { font-size:16px; }
  @media (max-width:640px){
    .ystrip .yb.am em { display:none; }
    .yr > summary { grid-template-columns:44px minmax(0,1fr); padding:8px 10px 8px 8px; }
    .yr .t { grid-column:2; }
    .yr .w { grid-column:2; }
    .yr .w i { display:block; margin-left:0; }
    .ystrip { height:78px; gap:1px; }
  }
'''
s = s[:a] + JS + s[b:]
s = s.replace(css_at, CSS + css_at, 1)
if '--trial' in sys.argv:
    s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex">\n<!-- TRIAL COPY of calendar.html. Not linked from the site. Delete once the change is live. -->', 1)
open(dst, 'w', encoding='utf-8').write(s)
print('Wrote ' + dst)
