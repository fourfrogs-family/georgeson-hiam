#!/usr/bin/env node
/* Curated Big journeys on the Map of moves (Council map review pass 4, 14 Dec 2026). Writes map-stories-data.js from
   tools/map_stories.json, which names existing journeys to copy (by id, from map-layers-data.js) and adds a few new legs
   taken from the Wheel's own records. Nothing new is claimed: dates stay as windows where the records give windows, a
   route the records don't give is drawn dotted, and a meeting place never implies shared travel. Each story becomes one
   more layer at the top of "Show on map" → Big journeys. Run after tools/map_layers_14dec.js; safe to rerun.

     node tools/map_stories_14dec.js           # apply
     node tools/map_stories_14dec.js --check   # exit 1 if map-stories-data.js or storymap.html is out of date
*/
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check');
const cfgPath = path.join(ROOT, 'tools', 'map_stories.json');
if (!fs.existsSync(cfgPath)) { console.log('no tools/map_stories.json: nothing to do'); process.exit(0); }
const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const win = {}; new Function('window', fs.readFileSync(path.join(ROOT, 'map-layers-data.js'), 'utf8'))(win);
const byId = {}; win.FF_MAP_LAYERS.layers.forEach((l) => l.journeys.forEach((j) => { if (!byId[j.id]) byId[j.id] = j; }));
const wheel = fs.readFileSync(path.join(ROOT, 'wheel.html'), 'utf8');
const person = (pid) => { const i = wheel.indexOf('"pid": "' + pid + '"'); if (i < 0) throw new Error('not on the Wheel: ' + pid);
  const w = wheel.slice(i, i + 400); if (/"private": true/.test(w)) throw new Error('private person: ' + pid); return pid; };
const problems = [];
const layers = cfg.stories.map((s) => {
  const js = [];
  (s.copy || []).forEach((id) => {
    const src = byId[id]; if (!src) { problems.push(s.id + ': no journey ' + id); return; }
    const j = JSON.parse(JSON.stringify(src)), p = (s.patch || {})[id] || {};
    j.id = s.id + ':' + id;
    ['text', 'title', 'from', 'to', 'when', 'theory'].forEach((k) => { if (k in p) j[k] = p[k]; });
    if (p.facts) j.facts = p.facts;
    if (p.people) j.people = p.people.map(([n, pid]) => ({ n, href: 'wheel.html?person=' + person(pid) }));
    // a stretch the records don't give is drawn dotted: every stretch that ends west of this longitude
    if (p.start) j.pts = [p.start].concat(j.pts.slice(1));   // a corrected first pin (same number of stretches)
    if (p.guessAll) j.guess = j.guess.map(() => true);   // the whole route is inferred
    if (typeof p.guessWestOf === 'number') j.guess = j.guess.map((g, i) => g || j.pts[i + 1][1] < p.guessWestOf);
    if (p.group) { j.group = p.group; j.groups = [p.group]; }
    (p['facts~'] || []).forEach(([a, b]) => { let hit = false; j.facts = (j.facts || []).map(([k, v]) => { if (v.includes(a)) hit = true; return [k, v.split(a).join(b)]; }); if (!hit) problems.push(s.id + ': facts~ ' + id + ' found no "' + a + '"'); });
    if (p['facts+']) j.facts = (j.facts || []).concat(p['facts+']);
    if (!s.groups[j.group]) problems.push(s.id + ': group ' + j.group + ' not in the story');
    js.push(j);
  });
  (s.legs || []).forEach((l) => {
    const j = { id: l.id, group: l.group, groups: [l.group], title: l.title, when: l.when, y0: l.y0, y1: l.y1, eyebrow: '', from: l.from, to: l.to,
      text: l.text, facts: l.facts || [], people: (l.people || []).map(([n, pid]) => ({ n, href: 'wheel.html?person=' + person(pid) })),
      theory: !!l.theory, pts: l.pts, guess: l.guess || [], modes: l.modes || [] };
    if (j.pts.length < 2 || j.guess.length !== j.pts.length - 1) problems.push(l.id + ': pts/guess mismatch');
    js.push(j);
  });
  js.sort((a, b) => (a.y0 - b.y0) || (a.y1 - b.y1));
  return { id: s.id, kind: 'journeys', title: s.title, sub: s.sub, href: s.href, unit: 'journey', groups: s.groups, journeys: js };
});
if (problems.length) { console.error(problems.join('\n')); process.exit(1); }
const DATA = '/* Curated Big journeys: written by tools/map_stories_14dec.js from tools/map_stories.json. Do not edit by hand. */\n' +
  '(function () { var S = ' + JSON.stringify(layers) + ';\n' +
  '  var D = window.FF_MAP_LAYERS = window.FF_MAP_LAYERS || { layers: [] };\n' +
  '  /* A branch share (branch-share.js, e.g. ?share=hiam,berg) keeps only the stories that have one of the shared branches. */\n' +
  '  var F = window.FFShare; if (F && F.on && F.keys) S = S.filter(function (l) { return Object.keys(l.groups).some(function (g) { return F.keys.indexOf(g) >= 0; }); });\n' +
  '  D.layers = S.concat(D.layers.filter(function (l) { return !/^story-/.test(l.id); })); })();\n';
const dataPath = path.join(ROOT, 'map-stories-data.js');
const smPath = path.join(ROOT, 'storymap.html'), sm = fs.readFileSync(smPath, 'utf8');
// the tag carries a hash of the data, so a browser never keeps an old copy after the stories change (C7 L-ms-cache)
const TAG = '<script src="map-stories-data.js?v=' + require('crypto').createHash('sha256').update(DATA).digest('hex').slice(0, 10) + '"></script>';
let out = sm.replace(/<script src="map-stories-data\.js[^"]*"><\/script>/, TAG);
if (!out.includes(TAG)) {
  const m = out.match(/<script src="map-layers-data\.js[^"]*"><\/script>\n?/); if (!m) { console.error('storymap.html: map-layers-data.js tag not found'); process.exit(1); }
  out = out.replace(m[0], m[0].replace(/\n?$/, '\n') + TAG + '\n');
}
const old = fs.existsSync(dataPath) ? fs.readFileSync(dataPath, 'utf8') : '';
if (CHECK) { if (old !== DATA || out !== sm) { console.error('out of date: run node tools/map_stories_14dec.js'); process.exit(1); } console.log('ok'); process.exit(0); }
if (old !== DATA) fs.writeFileSync(dataPath, DATA);
if (out !== sm) fs.writeFileSync(smPath, out);
console.log('map-stories-data.js: ' + layers.map((l) => l.title + ' (' + l.journeys.length + ')').join(', '));
