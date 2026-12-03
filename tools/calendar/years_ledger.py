"""Year by year on the Calendar: a compact ledger (one line per event, tap for the full card) under a strip of
decade bars that doubles as the way to jump around. The same edit works on calendar.html and on the page
template inside tools/build_calendar.py.   python3 -I tools/calendar/years_ledger.py IN OUT [--trial]"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
if 'class="ledger"' in s:
    sys.exit('Already has the ledger.')
a = s.find('function renderYears() {'); b = s.find("state.view = /[?&]view=years/", a)
css_at = '  .yjump { display:flex;'
if a < 0 or b < 0 or s.count(css_at) != 1:
    sys.exit('Calendar page has changed; not edited.')
JS = r'''function renderYears() {
  const all = EVENTS.concat(UNDATED).filter((e) => e.y && shown(e)).sort((a, b) => a.y - b.y || a.m - b.m || a.d - b.d);
  document.getElementById('yrs-sub').textContent = all.length ? `${all.length} dated events, from ${all[0].y} to ${all[all.length - 1].y}, oldest first. Tap a line for the details.` : 'Nothing to show for this choice of branches';
  const byDec = new Map();
  all.forEach((e) => { const d = Math.floor(e.y / 10) * 10; if (!byDec.has(d)) byDec.set(d, []); byDec.get(d).push(e); });
  // the ledger: one line per event, the year shown once
  let h = '';
  byDec.forEach((list, d) => {
    h += `<h2 class="decade" id="d${d}">${d}s<span>${list.length} ${list.length === 1 ? 'event' : 'events'}</span></h2><div class="ledger">`;
    let prev = null;
    list.forEach((e) => {
      const c = (BR[e.b] || ['', '#545E58'])[1];
      const who = e.p.map((p) => p[1] ? `<a href="wheel.html?person=${esc(p[1])}" title="Open on the Wheel">${esc(p[0])}</a>` : esc(p[0])).join(' &amp; ');
      h += `<details class="yr" style="--c:${c}"><summary><span class="y">${e.y !== prev ? e.y : ''}</span><span class="t">${iconFor(e.e)}<span>${esc(e.e)}</span></span><span class="w"><b>${who}</b>${e.pl ? `<i>${esc(e.pl)}</i>` : ''}</span></summary>${card(e, true)}</details>`;
      prev = e.y;
    });
    h += '</div>';
  });
  document.getElementById('yrs-list').innerHTML = h;
  // the strip: one bar per decade, coloured by branch; tap a bar to go there
  const j = document.getElementById('yrs-jump');
  j.className = 'ystrip';
  if (j.parentElement.id !== 'years') document.getElementById('years').insertBefore(j, document.getElementById('yrs-list'));
  if (!all.length) { j.innerHTML = ''; return; }
  const d0 = Math.floor(all[0].y / 10) * 10, d1 = Math.floor(all[all.length - 1].y / 10) * 10;
  let max = 1; byDec.forEach((l) => { if (l.length > max) max = l.length; });
  let bars = '';
  for (let d = d0; d <= d1; d += 10) {
    const list = byDec.get(d) || [];
    const segs = Object.keys(BR).map((k) => { const n = list.filter((e) => e.b === k).length; return n ? `<span style="flex:${n};background:${BR[k][1]}"></span>` : ''; }).join('')
      + (list.some((e) => !BR[e.b]) ? `<span style="flex:${list.filter((e) => !BR[e.b]).length};background:#8A918C"></span>` : '');
    bars += `<button type="button" class="yb" data-d="${d}" ${list.length ? '' : 'disabled'} title="${d}s: ${list.length} ${list.length === 1 ? 'event' : 'events'}" aria-label="${d}s, ${list.length} events"><span class="col" style="height:${list.length ? Math.max(6, Math.round(list.length / max * 100)) : 0}%">${segs}</span>${d % 100 === 0 ? `<em>${d}</em>` : ''}</button>`;
  }
  j.innerHTML = bars;
  j.querySelectorAll('.yb:not([disabled])').forEach((b) => b.addEventListener('click', () => document.getElementById('d' + b.dataset.d).scrollIntoView({ behavior: 'smooth', block: 'start' })));
  // the bar for the decade being read is marked as the page scrolls
  const heads = [...document.querySelectorAll('#yrs-list h2.decade')];
  const spy = () => {
    if (document.getElementById('years').hidden) return;
    const line = j.getBoundingClientRect().bottom + 30; let cur = heads[0];
    heads.forEach((hd) => { if (hd.getBoundingClientRect().top <= line) cur = hd; });
    j.querySelectorAll('.yb').forEach((b) => b.classList.toggle('now', cur && 'd' + b.dataset.d === cur.id));
  };
  if (!window.__yrsSpy) { window.__yrsSpy = true; window.addEventListener('scroll', () => window.__yrsSpyFn && window.__yrsSpyFn(), { passive: true }); }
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
  .yr > summary { list-style:none; display:grid; grid-template-columns:50px 104px minmax(0,1fr); align-items:baseline; gap:0 10px; padding:9px 14px 9px 10px; border-left:5px solid var(--c); cursor:pointer; }
  .yr > summary::-webkit-details-marker { display:none; }
  .yr > summary:hover, .yr[open] > summary { background:#FAF8F4; }
  .yr .y { font:700 15px/1.3 'Playfair Display',Georgia,serif; font-variant-numeric:tabular-nums; }
  .yr .t { display:inline-flex; align-items:center; gap:6px; font:600 10.5px/1.3 Inter,sans-serif; letter-spacing:.07em; text-transform:uppercase; color:var(--c); }
  .yr .t svg { flex:none; width:14px; height:14px; }
  .yr .w b { font:600 14.5px/1.4 Inter,sans-serif; }
  .yr .w b a { text-decoration:none; }
  .yr .w b a:hover { text-decoration:underline; text-underline-offset:3px; }
  .yr .w i { font:400 13px/1.4 Inter,sans-serif; font-style:normal; color:var(--muted); margin-left:8px; }
  .yr > .ev { margin:0 12px 12px 15px; }
  @media (max-width:640px){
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
