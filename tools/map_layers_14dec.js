#!/usr/bin/env node
/* Map of moves layers (Halley, 14 Dec 2026: "move onto the main map"). Builds map-layers-data.js: every journey and
   graveyard map listed under Big journeys, read from its own page and put back into latitude and longitude, so the
   Map of moves can draw them as layers (engine map-layers.js, v1.6.0). The journey pages stay the source: change a
   page, then run this again. Needs the archive served at --base with /assets/engine on the same host, and Playwright.

   Usage: node tools/map_layers_14dec.js --base http://localhost:8090/<archive>/ [--check]
*/
const fs = require('fs'), path = require('path');
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const base = arg('--base'), check = process.argv.includes('--check');
if (!base) { console.error('need --base http://host/<archive>/'); process.exit(2); }
const root = path.resolve(__dirname, '..'), out = path.join(root, 'map-layers-data.js');
const esc = (s) => String(s).replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();

/* the list: the journey cards that Finds used to show (discoveries.html, hidden view), in the same order */
const un = (s) => s.replace(/&amp;/g, '&').replace(/&#39;|&rsquo;/g, '’').replace(/&quot;/g, '"');
const disc = fs.readFileSync(path.join(root, 'discoveries.html'), 'utf8');
const mig = (disc.match(/<main id="view-migrations"[^>]*>([\s\S]*?)<\/main>/) || [])[1] || '';
const LIST = [...mig.matchAll(/<a class="card" href="([^"]+)"[^>]*>[\s\S]*?<span class="eyebrow">([^<]*)<\/span>\s*<h2>([^<]*)<\/h2>/g)]
  .map((m) => ({ href: m[1], sub: un(m[2]), title: un(m[3]) })).filter((j) => /^[a-z-]+\.html$/.test(j.href));
if (!LIST.length) { console.error('discoveries.html: no journey cards found'); process.exit(1); }
const smPath = path.join(root, 'storymap.html');

(async () => {
  const { chromium } = require('playwright');
  const b = await chromium.launch(), page = await b.newPage();
  const layers = [], problems = [];
  for (const it of LIST) {
    await page.goto(base + it.href, { waitUntil: 'load' });
    await page.waitForFunction(() => window.JM_DATA && window.JM_DATA.journeys, null, { timeout: 8000 });
    const r = await page.evaluate(() => {
      const D = window.JM_DATA, L = window.DISCOVERY_LAND, src = document.documentElement.innerHTML;
      let inv;
      if (window.HW_PLACES || /function xy\(la, lo\)/.test(src)) {   /* Up the road: its own flat projection */
        const k = src.match(/K = Math\.cos\(([\d.]+) \* Math\.PI \/ 180\), LON0 = (-?[\d.]+), LAT1 = (-?[\d.]+)/);
        const K = Math.cos(+k[1] * Math.PI / 180), LON0 = +k[2], LAT1 = +k[3];
        inv = (p) => [LAT1 - p[1] / 100, p[0] / (K * 100) + LON0];
      } else inv = (p) => [L.lat1 - p[1], p[0] / L.k + L.lng0];
      const r4 = (v) => Math.round(v * 1e4) / 1e4;
      return { unit: D.unit, groups: D.groups, journeys: D.journeys.filter((j) => !j.undated).map((j) => {   /* undated: Across the ocean keeps them, with no sailing to draw */
        const o = { id: j.id, group: j.group, groups: j.groups || [j.group], title: j.title, when: j.when, y0: j.y0, y1: j.y1,
          eyebrow: j.eyebrow || '', from: j.from || '', to: j.to || '', text: j.text || '', facts: j.facts || [],
          people: (j.people || []).map((p) => ({ n: p.n, href: p.href || '' })), theory: !!j.theory,
          pts: (j.farPts || j.pts || []).map((p) => { const q = inv(p); return [r4(q[0]), r4(q[1])]; }),
          guess: j.guess || [], modes: j.modes || [] };
        if (j.far) o.far = j.far.label;   /* a start far outside the frame (journey_frame_31dec.js) */
        return o; }) };
    });
    r.journeys.forEach((j) => j.pts.forEach((p) => {
      if (!(p[0] > -60 && p[0] < 80 && p[1] > -180 && p[1] < 180)) problems.push(it.href + ' ' + j.id + ' point off the world ' + p);
    }));
    layers.push({ id: it.href.replace('.html', ''), kind: r.unit === 'graveyard' ? 'places' : 'journeys', title: it.title,
      sub: it.sub, href: it.href, unit: r.unit, groups: r.groups, journeys: r.journeys });
  }
  await b.close();
  if (problems.length) { console.error(problems.join('\n')); process.exit(1); }
  const text = '/* Map of moves layers: written by tools/map_layers_14dec.js from the journey pages. Do not edit by hand. */\n' +
    'window.FF_MAP_LAYERS = ' + JSON.stringify({ layers }) + ';\n';
  const old = fs.existsSync(out) ? fs.readFileSync(out, 'utf8') : '';
  const n = layers.reduce((s, l) => s + l.journeys.length, 0);
  const tag = require('crypto').createHash('sha256').update(text).digest('hex').slice(0, 8);
  const sm = fs.readFileSync(smPath, 'utf8'), sm2 = sm.replace(/map-layers-data\.js\?v=[0-9a-z]+/, 'map-layers-data.js?v=' + tag);
  if (check) { const ok = old === text && sm2 === sm; console.log(ok ? 'map-layers-data.js up to date' : 'map-layers-data.js OUT OF DATE'); process.exit(ok ? 0 : 1); }
  fs.writeFileSync(out, text);
  if (sm2 !== sm) fs.writeFileSync(smPath, sm2);
  console.log('wrote map-layers-data.js:', layers.length, 'layers,', n, 'journeys,', text.length, 'bytes');
})();
