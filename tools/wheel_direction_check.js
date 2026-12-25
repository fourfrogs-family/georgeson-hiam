// Wheel label direction audit (Founder QC item 21). Every ring: two names standing across the ring, side by side
// (blank slots between them do not break the run; 30 degrees or more of empty ring does), both within 45 degrees of
// upright, must not read in opposite directions. Also counts names tipped past the 10-degree limit.
// Usage: node tools/wheel_direction_check.js PORT [generations] [210|360] [width] [screenshot.png]
const { chromium } = require('playwright');
const [,, port, gen = '6', geom = '210', w = '1280', shot] = process.argv;
(async () => { const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: +w, height: 900 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.route(/^https?:\/\/(?!localhost)/, r => r.abort());
  await p.goto(`http://localhost:${port}/wheel.html`); await p.waitForTimeout(2000);
  if (geom === '360') await p.click('#geom-360').catch(() => {});
  await p.selectOption('#gen-select', gen).catch(e => console.log('no gen', gen)); await p.waitForTimeout(1200);
  const r = await p.evaluate(() => {
    const out = [];
    document.querySelectorAll('#fan-svg .wedge-label').forEach(g => {
      const ahn = +g.getAttribute('data-ahn'), tp = g.querySelector('textPath'), t = g.getAttribute('transform') || '';
      const gen = Math.floor(Math.log2(ahn)) + 1;
      if (tp) { const pa = document.getElementById(tp.getAttribute('href').slice(1)); const L = pa.getTotalLength(), q = pa.getPointAtLength(L / 2); out.push({ ahn, gen, kind: 'along', a: +(Math.atan2(q.x, -q.y) * 180 / Math.PI).toFixed(2), txt: tp.textContent }); return; }
      const m = t.match(/translate\(([-\d.e]+),\s*([-\d.e]+)\)\s*rotate\(([-\d.e]+)\)/); if (!m) return;
      const a = Math.atan2(+m[1], -+m[2]) * 180 / Math.PI; let rot = ((+m[3] % 360) + 540) % 360 - 180;
      out.push({ ahn, gen, kind: 'radial', a: +a.toFixed(2), rot: +rot.toFixed(2), txt: g.textContent });
    });
    return out;
  });
  const rings = {}; r.forEach(l => (rings[l.gen] = rings[l.gen] || []).push(l));
  let bad = 0, up = 0, past = 0;
  for (const g of Object.keys(rings)) {
    const rad = rings[g].slice().sort((x, y) => x.a - y.a);
    rad.forEach(l => { if (l.kind === 'radial' && (l.rot < -100.5 || l.rot > 80.5)) past++; });
    for (let i = 1; i < rad.length; i++) { const A = rad[i - 1], B = rad[i]; if (A.kind !== 'radial' || B.kind !== 'radial') continue;
      const nearV = (x) => Math.abs(Math.abs(x) - 90) <= 45;   // line within 45 degrees of upright
      const diff = Math.abs(((A.rot - B.rot) % 360 + 540) % 360 - 180);
      if (nearV(A.rot) && nearV(B.rot) && diff > 90 && B.a - A.a <= 30) { bad++; console.log(`  ring ${g}: ${A.ahn} (${A.a}°, rot ${A.rot}) next to ${B.ahn} (${B.a}°, rot ${B.rot}) reverse ${diff.toFixed(1)}° [${A.txt} | ${B.txt}]`); }
    }
  }
  console.log(`port ${port} gen ${gen} geom ${geom} w ${w}: labels ${r.length} (radial ${r.filter(l => l.kind === 'radial').length}, along ${r.filter(l => l.kind === 'along').length}), reversals ${bad}, past-upright ${past}, errors ${errs.length ? errs : 'none'}`);
  if (shot) await p.locator('#fan-svg').screenshot({ path: shot });
  await b.close(); })();
