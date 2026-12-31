#!/usr/bin/env node
/* Family and place on the map's labels (Halley, 31 Dec 2026: "the locations look like surnames"). Same file in all three archives.
     node tools/map_labels_31dec.js            from the archive's root; safe to run again
     node tools/map_labels_31dec.js --check    exit 1 if storymap.html is out of date
   A label said "Hiam · Puyallup" in one weight on one line. It now has two lines: "Hiam family" in bold, and under it a pin and
   the place with its state or country in regular weight ("Puyallup, Washington"). Where a stop names two towns, the label names
   the one its dot stands on; the tooltip still names them all. Each label takes the spot near its dot that covers the least of
   the other labels, the dots, the paths and the zoom buttons, with a short line to its dot when it stands away from it. Rewrites ovLabels() and the two dot tooltips in place. */
'use strict';
const fs = require('fs'), path = require('path');
const FILE = path.join(path.resolve(__dirname, '..'), 'storymap.html'), CHECK = process.argv.includes('--check');
const NEW = String.raw`    // One label per branch at the head of its path: the family in bold, the place under it (tools/map_labels_31dec.js).
    // The town a stop's dot stands on, with its state or country. AT holds the stops whose dot is not on the first town they name.
    function ovTown(loc) {
      const AT = { 'St. Clair Township & Hamilton': 'Hamilton, Ohio', 'Delaware & Floyd Counties': 'Floyd County, Iowa', 'Washington & Scott Counties': 'Scott County, Virginia', 'McLeod, Carver & Douglas Counties': 'McLeod County, Minnesota', 'Benton, Illinois, and West Grove': 'West Grove, Iowa', 'Radsted (Lolland)': 'Sønder Alslev, Denmark' };
      const raw = String(loc || ''), k = Object.keys(AT).find((x) => raw.startsWith(x)); if (k) return AT[k];
      const parts = (window.FFPlace ? FFPlace.short(raw) : raw.replace(/\s*\([^)]*\)/g, '')).split(/[,;]/).map((x) => x.trim()).filter(Boolean);
      if (!parts.length) return '';
      let town = parts[0].split(/ & | and /)[0]; const region = parts[parts.length - 1];
      if (town !== parts[0]) town += / Counties$/.test(parts[0]) ? ' County' : / Townships$/.test(parts[0]) ? ' Township' : '';
      return parts.length > 1 ? town + ', ' + region : town;
    }
    function ovDotTip(who, e) { return escAttr(who + ' family in ' + (window.FFPlace ? FFPlace.short(e.loc) : e.loc).replace(/ & /g, ' and ') + ', ' + e.era); }
    function ovLabels() {
      OV.labels.clearLayers();
      // Labels stay inside the map (founder, 12 Dec 2026: "name falls off the page") and never touch each other (13 Dec 2026).
      const size = map.getSize(), M = 6;
      const ctx = (ovLabels.c || (ovLabels.c = document.createElement('canvas'))).getContext('2d');
      const big = document.documentElement.classList.contains('ff-big') ? 1.2 : 1, H = Math.ceil(36 * big) + 9;   // two 18 px lines, 3 px padding, 1.5 px border
      const width = (font, t) => { ctx.font = font + ' 15px Inter, system-ui, sans-serif'; return ctx.measureText(t).width * big; };
      const all = (OV.heads || []).map((h) => { const fam = (h.c.label || ovName(h.c.b)) + ' family', at = ovTown(h.e.loc);
        return { h, fam, at, p: map.latLngToContainerPoint([h.lat, h.lng]), w: Math.ceil(Math.max(width('700', fam), width('400', at) + 16 * big)) + 20 }; }).sort((a, b) => a.p.y - b.p.y);
      // what a label should not cover: the paths (a point every 10 px), the dots, and on a phone the buttons that stand on the map
      const pts = [], blocks = [], z = map.getContainer().getBoundingClientRect(), k = z.width / size.x || 1;
      OV.layer.eachLayer((l) => {
        if (!l.getLatLngs || (l.options.className || '') === 'ov-hit' || !(l.options.opacity > 0.05)) return;
        const run = (a) => { if (a.length && Array.isArray(a[0])) return a.forEach(run); let q = null; a.forEach((ll) => { const c = map.latLngToContainerPoint(ll);
          if (q && Math.max(q.x, c.x) > 0 && Math.min(q.x, c.x) < size.x && Math.max(q.y, c.y) > 0 && Math.min(q.y, c.y) < size.y) { const n = Math.min(200, Math.ceil(Math.hypot(c.x - q.x, c.y - q.y) / 10)); for (let i = 0; i < n; i++) pts.push([q.x + (c.x - q.x) * i / n, q.y + (c.y - q.y) * i / n]); } q = c; }); };
        run(l.getLatLngs());
      });
      document.querySelectorAll('#mf-tools > .mc-row > *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width && r.bottom > z.top && r.top < z.bottom && r.left < z.right) blocks.push({ x: (r.left - z.left) / k - 4, y: (r.top - z.top) / k - 4, x2: (r.right - z.left) / k + 4, y2: (r.bottom - z.top) / k + 4 }); });
      const over = (a, b) => Math.max(0, Math.min(a.x2, b.x2) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y2, b.y2) - Math.max(a.y, b.y));
      const was = ovLabels.was || {}, now = {}, hits = (a, b, r) => { for (let i = 0; i <= 12; i++) { const x = a.x + (b.x - a.x) * i / 12, y = a.y + (b.y - a.y) * i / 12; if (x > r.x && x < r.x2 && y > r.y && y < r.y2) return true; } return false; };
      // every spot for every label, with what it would cover: right, left or centred on the dot, in steps up and down
      all.forEach((o) => { const { h, p, w } = o; o.id = h.c.b + '|' + (h.c.key || ''); o.spots = [];
        [11, -11 - w, -w / 2].forEach((dx, i) => { for (let j = -6; j <= 6; j++) {
          const dy = i === 2 ? (j < 0 ? -12 - H + (j + 1) * (H + 3) : 12 + j * (H + 3)) : -H / 2 + j * (H / 2 + 2);
          const x = Math.max(M, Math.min(size.x - M - w, p.x + dx)), y = Math.max(M, Math.min(size.y - M - H, p.y + dy)), r = { x, y, x2: x + w, y2: y + H }, slot = i + ':' + j;
          const at = { x: Math.max(x, Math.min(p.x, r.x2)), y: Math.max(y, Math.min(p.y, r.y2)) }, far = Math.hypot(at.x - p.x, at.y - p.y);
          let s = far * 5 + blocks.reduce((n, q) => n + (over(r, q) ? 5000 + over(r, q) : 0), 0) - (was[o.id] === slot ? 600 : 0);   // while Play runs a label keeps its side unless another is clearly better
          all.forEach((q) => { if (q.p.x > x - 7 && q.p.x < r.x2 + 7 && q.p.y > y - 7 && q.p.y < r.y2 + 7) s += q === o ? 400 : 250; });
          pts.forEach((q) => { if (q[0] > x && q[0] < r.x2 && q[1] > y && q[1] < r.y2) s += 6; });
          o.spots.push({ s, r, slot, far, at, p });
        } }); });
      // place them one after another, starting from each in turn, both ways round, and keep the best whole set
      const gap = (r) => ({ x: r.x - 3, y: r.y - 3, x2: r.x2 + 3, y2: r.y2 + 3 }); let set = null;
      const runs = all.map((_, i) => all.slice(i).concat(all.slice(0, i))); runs.concat(runs.map((r) => r.slice().reverse())).forEach((order) => {
        let sum = 0; const got = new Map();
        order.forEach((o) => { let best = null; o.spots.forEach((c) => { let s = c.s; got.forEach((q) => { const v = over(gap(c.r), q.r); if (v) s += 5000 + v; if (c.far > 14 && hits(c.p, c.at, q.r)) s += 300; if (q.far > 14 && hits(q.p, q.at, c.r)) s += 300; }); if (!best || s < best.s) best = { ...c, s }; }); sum += best.s; got.set(o, best); });
        if (!set || sum < set.sum) set = { sum, got };
      });
      all.forEach((o) => { const { h, fam, at, p, id } = o, best = set.got.get(o); now[id] = best.slot;
        const col = h.c.col || BRANCH_META[h.c.b].color;
        // a label that stands away from its dot is tied to it by a short line in the family's colour
        if (best.far > 14) [['#fff', 4], [col, 2]].forEach(([color, weight]) => L.polyline([[h.lat, h.lng], map.containerPointToLatLng([best.at.x, best.at.y])], { color, weight, opacity: 1, interactive: false, className: 'ov-tie' }).addTo(OV.labels));
        const html = ${'`'}<span class="ov-label" style="display:block;width:max-content;transform:translate(${'$'}{Math.round(best.r.x - p.x)}px,${'$'}{Math.round(best.r.y - p.y)}px);white-space:nowrap;color:${'$'}{readableOn(col)};background:${'$'}{col};padding:3px 9px;border:1.5px solid #fff;border-radius:10px;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.25)"><span style="display:block;font:700 15px/18px Inter,system-ui,sans-serif">${'$'}{escAttr(fam)}</span> <span style="display:flex;align-items:center;gap:4px;font:400 15px/18px Inter,system-ui,sans-serif"><svg width="12" height="14" viewBox="0 0 12 14" aria-hidden="true" style="flex:none"><path d="M6 .8a4.7 4.7 0 0 0-4.7 4.7C1.3 9 6 13.2 6 13.2S10.7 9 10.7 5.5A4.7 4.7 0 0 0 6 .8Zm0 6.5a1.8 1.8 0 1 1 0-3.6 1.8 1.8 0 0 1 0 3.6Z" fill="currentColor"/></svg>${'$'}{escAttr(at)}</span></span>${'`'};
        L.marker([h.lat, h.lng], { icon: L.divIcon({ className: '', html, iconSize: [0, 0] }), zIndexOffset: 600 }).on('click', () => ovOpenBranch(h.c.b)).on('keypress', (e) => { const k = e.originalEvent && e.originalEvent.key; if (k === 'Enter' || k === ' ') ovOpenBranch(h.c.b); }).addTo(OV.labels);   // a11y B6: Enter opens the branch from the marker itself
      });
      ovLabels.was = now;
      // if the font or the buttons settle after this (first load, Bigger text), place the labels once more
      const sign = () => (document.fonts ? document.fonts.status : '') + [...document.querySelectorAll('#mf-tools > .mc-row > *')].map((e) => { const r = e.getBoundingClientRect(), m = map.getContainer().getBoundingClientRect(); return Math.round(r.left - m.left) + ',' + Math.round(r.top - m.top) + ',' + Math.round(r.width); }).join(' ');
      const seen = sign(); clearTimeout(ovLabels.t); ovLabels.t = setTimeout(() => { if (OV.labels && sign() !== seen) ovLabels(); }, 400);
    }
`;
const was = fs.readFileSync(FILE, 'utf8'); let s = was;
const die = (m) => { console.error('map_labels: ' + m); process.exit(1); };
const RE = /    \/\/ One label per branch at the head of its path[^\n]*\n[\s\S]*?\n    \}\n(?=\n    function ovStop\(\))/;
if (!RE.test(s)) die('ovLabels() not found'); s = s.replace(RE, () => NEW);
[["bindTooltip(`${ovName(e.branch)}: ${ovShort(e.loc)}, ${e.era}`", 'bindTooltip(ovDotTip(ovName(e.branch), e)'], ["bindTooltip(`${c.label || ovName(c.b)}: ${ovShort(e.loc)}, ${e.era}`", 'bindTooltip(ovDotTip(c.label || ovName(c.b), e)']]
  .forEach(([a, b]) => { if (s.includes(a)) s = s.replace(a, () => b); else if (!s.includes(b)) die('tooltip not found: ' + a); });
// Every stop is drawn at its own place (31 Dec 2026): stops within 150 km used to share the first one's dot, so Lisbon stood on Fargo.
s = s.replace(/    \/\/ A move shorter than this is[^\n]*\n    \/\/ twitch,[^\n]*\n    const OV_LOCAL_KM = [\d.]+;/, () => `    // Stops closer than this are one place, told in two ways. Anything farther apart gets its own dot, so a label never names\n    // a town its dot does not stand on (tools/map_labels_31dec.js; checked by tools/storymap/check_moves.py E6).\n    const OV_LOCAL_KM = 3;`);
if (!s.includes('const OV_LOCAL_KM = 3;')) die('OV_LOCAL_KM not found');
if (CHECK) { if (s !== was) { console.error('storymap.html is out of date: run node tools/map_labels_31dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (s !== was) fs.writeFileSync(FILE, s); console.log('storymap.html: ' + (s === was ? 'no change' : 'written'));
