#!/usr/bin/env node
/* Map styles on the closer-look journey maps (Halley 19 Dec 2026): loads Leaflet and the engine's journey-styles file
   right after discoveries-data.js, and lets the page's ll() use the Mercator land the engine provides (L.merc).
   Every page that draws with journeys.js from DISCOVERY_LAND gets it; a diagram page without DISCOVERY_LAND is skipped.
   Usage: node tools/journey_styles_19dec.js [--check] */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check');
const ENGINE = '/assets/engine/journey-styles-1.0.1.js';
const TAGS = `<link rel="stylesheet" href="vendor/leaflet/leaflet.css" data-jsty="1" />\n<script src="vendor/leaflet/leaflet.js" data-jsty="1"></script>\n<script src="${ENGINE}" data-jsty="1"></script>\n`;
const OLD_LL = 'function ll(lat, lng) { return [(lng - L.lng0) * L.k, L.lat1 - lat]; }';
const NEW_LL = 'function ll(lat, lng) { return L.merc ? [(lng - L.lng0) * L.k, (L.merc(L.lat1) - L.merc(lat)) * L.k] : [(lng - L.lng0) * L.k, L.lat1 - lat]; }   // L.merc: journey-styles (map styles, 19 Dec 2026)';
let bad = 0, done = [];
fs.readdirSync(ROOT).filter((f) => f.endsWith('.html')).sort().forEach((f) => {
  const p = path.join(ROOT, f); let s = fs.readFileSync(p, 'utf8');
  if (!/\/journeys\.js/.test(s) || !s.includes('DISCOVERY_LAND')) return;
  if (s.includes('/*HIGHWAY-START*/')) return;   // the highway page sets its own (tools/journey_list_21dec.js)
  // the three tags sit right after discoveries-data.js; version_tags.py may have stamped ?v= on them, which is kept
  const BLOCK = /<link rel="stylesheet" href="vendor\/leaflet\/leaflet\.css(?:\?v=[\w.-]*)?" data-jsty="1" \/>\n<script src="vendor\/leaflet\/leaflet\.js(?:\?v=[\w.-]*)?" data-jsty="1"><\/script>\n<script src="([^"]*)" data-jsty="1"><\/script>\n/;
  const AFTER = /(<script src="discoveries-data\.js[^"]*"><\/script>\n)/;
  let o = s, m = o.match(AFTER), have = o.match(BLOCK);
  const placed = m && have && o.indexOf(have[0]) === o.indexOf(m[0]) + m[0].length && have[1].split('?')[0] === ENGINE;
  if (!placed) { o = o.split('\n').filter((l) => !/ data-jsty="1"/.test(l)).join('\n'); o = o.replace(AFTER, '$1' + TAGS); }
  if (!o.includes(ENGINE)) { console.error(f + ': no discoveries-data.js tag'); bad++; return; }
  if (o.includes(OLD_LL)) o = o.split(OLD_LL).join(NEW_LL);
  if (!o.includes(NEW_LL)) { console.error(f + ': ll() not found'); bad++; return; }
  if (o !== s) { if (CHECK) { console.error(f + ': would change'); bad++; } else fs.writeFileSync(p, o); }
  done.push(f);
});
console.log((CHECK ? 'checked ' : 'journey styles: ') + done.join(', '));
process.exit(bad ? 1 : 0);
