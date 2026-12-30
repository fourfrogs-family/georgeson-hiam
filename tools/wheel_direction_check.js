// Wheel label audit (Halley, 25 Dec 2026: names in one ring face one way). For every ring, on the fan and the full circle:
//   - every name stands the same way: all along the ring, or all out from the centre
//   - two neighbours turn by exactly the angle between them, except where the ring's one turn falls: on the fan, the top (names
//     standing out only); on the full circle, top and bottom (out) or the two sides (along)
//   - the turn may sit up to 30 degrees away from there, at a gap between two couples; a couple's two names always face the same way
//     (Halley, 30 Dec 2026), unless that would put one of them more than 30 degrees past upright (big slices on the full circle)
//   - no name leans more than 30 degrees past upright, none is missing, and none is longer than its slice has room for
// Usage: node tools/wheel_direction_check.js PORT_OR_URL [generations] [210|360] [width] [height] [screenshot.png]
const { chromium } = require('playwright');
const [,, port, gen = '6', geom = '210', w = '1280', h = '900', shot] = process.argv;
(async () => { const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: +w, height: +h } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  const url = /^http/.test(port) ? port : `http://localhost:${port}/wheel.html`;
  if (!/^http/.test(port)) await p.route(/^https?:\/\/(?!localhost)/, r => r.abort());
  await p.goto(url); await p.waitForTimeout(2000);
  await p.evaluate(([g, full]) => { if (full) document.getElementById('geom-360').click(); const s = document.getElementById('gen-select'); s.value = g; s.dispatchEvent(new Event('change', { bubbles: true })); }, [gen, geom === '360']); await p.waitForTimeout(1200);
  const r = await p.evaluate((fan) => {
    const out = { rings: {}, bad: [] }, norm = (x) => ((x % 360) + 540) % 360 - 180, k = a11yFitScale(), rings = {};
    buildSlots().filter((d) => d.person && d.gen > 1).forEach((d) => (rings[d.gen] = rings[d.gen] || []).push(d));
    for (const [g, ds] of Object.entries(rings)) {
      const seen = [];
      for (const d of ds) {
        const el = document.querySelector(`g.wedge-label[data-ahn="${d.ahn}"]:not(.deeper-plus):not(.ff-twin-mark)`), texts = el ? [...el.querySelectorAll('text')] : [];
        if (!texts.length) { out.bad.push(`G${g} no name: ${d.ahn}`); continue; }
        const mid = d.midAngle * 180 / Math.PI, along = !!el.querySelector('textPath'), px = parseFloat(texts[0].getAttribute('font-size')) * k; let rot;
        if (along) { const q = el.querySelector('path'), L = q.getTotalLength(), a = q.getPointAtLength(L * 0.49), z = q.getPointAtLength(L * 0.51); rot = Math.atan2(z.y - a.y, z.x - a.x) * 180 / Math.PI;
          texts.forEach((t, i) => { const L2 = el.querySelectorAll('path')[i].getTotalLength(), W = ffTextW(t.textContent, parseFloat(t.getAttribute('font-size')), +t.getAttribute('font-weight')); if (W > L2) out.bad.push(`G${g} too long: ${t.textContent}`); }); }
        else { rot = +/rotate\(([-\d.e]+)\)/.exec(el.getAttribute('transform'))[1]; texts.forEach((t) => { if (ffTextW(t.textContent, parseFloat(t.getAttribute('font-size')), +t.getAttribute('font-weight')) > d.outerR - d.innerR) out.bad.push(`G${g} too long: ${t.textContent}`); }); }
        rot = norm(rot); if (Math.abs(rot) > 120) out.bad.push(`G${g} leans ${Math.round(rot)}: ${d.ahn}`);
        seen.push({ ahn: d.ahn, mid: norm(mid), along, rot, px, name: texts.map((t) => t.textContent).join(' ') });
      }
      if (new Set(seen.map((x) => x.along)).size > 1) out.bad.push(`G${g} mixes names along the ring and out from the centre`);
      const home = (x) => (x.along ? (fan ? 0 : Math.abs(x.mid) <= 90 ? 0 : 180) : x.mid <= 0 ? 90 : -90);
      const near = (x) => (x.along ? !fan && Math.abs(Math.abs(x.mid) - 90) : Math.min(Math.abs(x.mid), 180 - Math.abs(x.mid)));   // degrees from the usual turn
      const turned = (x) => Math.abs(norm(x.rot - x.mid - home(x))) > 1.5, face = (x) => Math.round(Math.abs(norm(x.rot - x.mid)) / 10) * (x.along ? 1 : Math.sign(norm(x.rot - x.mid)));
      seen.forEach((x) => { const n = near(x); if (turned(x) && (n === false || n > 30)) out.bad.push(`G${g} turned the other way: ${x.name}`); });
      for (const x of seen) { const y = seen.find((z) => z.ahn === x.ahn + 1); if (x.ahn % 2 || !y || face(x) === face(y) || Math.abs(norm(x.rot - y.rot)) <= 20) continue;   // across the circle from each other, both may read the same way on screen
        const lean = (a, b) => Math.abs(norm(a.mid + (b.rot - b.mid)));   // how far a would lean if it faced b's way
        if (Math.min(lean(x, y), lean(y, x)) <= 90 + 12) out.bad.push(`G${g} couple faces two ways: ${x.name} / ${y.name}`); }
      if (!seen.length) continue;
      const s = seen.map((x) => x.px).sort((a, z) => a - z);
      out.rings['G' + g] = `${seen[0] && seen[0].along ? 'along' : 'out'}, ${seen.length} names, ${s[0].toFixed(1)} to ${s[s.length - 1].toFixed(1)} px`;
    }
    return out;
  }, geom !== '360');
  if (shot) await p.screenshot({ path: shot });
  console.log(JSON.stringify(r.rings), r.bad.length ? 'FAIL ' + r.bad.slice(0, 12).join('; ') : 'PASS', errs.length ? 'errors: ' + errs.slice(0, 3).join(' | ') : ''); await b.close(); process.exit(r.bad.length || errs.length ? 1 : 0); })();
