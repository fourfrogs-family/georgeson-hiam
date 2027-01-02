#!/usr/bin/env node
/* Across the ocean: the accounts (30 Dec 2026, Council review). tools/across_accounts.json is the source. This writes
     1. DISCOVERY_CROSSINGS in discoveries-data.js (what across.html, Discoveries and the Map read)
     2. the moves in DISCOVERY_MOVES that repeated a birth, marriage or death year as a sailing year
     3. the same dates and words on the Map's own rows (storymap.html)
   Run it after tools/build_discoveries.py, then tools/map_layers_14dec.js, then tools/version_tags.py.
     node tools/across_accounts.js [--check]                                                    */
const fs = require('fs'), path = require('path'), root = path.resolve(__dirname, '..'), check = process.argv.includes('--check');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'across_accounts.json'), 'utf8'));
const die = (m) => { console.error('across_accounts: ' + m); process.exit(1); };
const seen = {};
D.accounts.forEach((c) => {
  if (seen[c.id]) die('two accounts called ' + c.id); seen[c.id] = 1;
  ['b', 'who', 'note', 'from', 'to', 'places'].forEach((k) => { if (!c[k]) die(c.id + ' has no ' + k); });
  if (!c.places.length || c.places.some((p) => !p.n || !p.t || !Array.isArray(p.at))) die(c.id + ' has a place with no name, words or position');
  if (c.y && (!c.when || !c.line)) die(c.id + ' has a year but no words for it');
  if (!c.y && c.route) die(c.id + ' has a route but no year: a route needs a dated passage');
  (c.route || []).forEach((i) => { const p = c.places[i]; if (!p || (p.k && p.k !== 'maybe')) die(c.id + ' draws a route to a place no record gives'); });
});
const files = {};
const read = (f) => files[f] || (files[f] = { old: fs.readFileSync(path.join(root, f), 'utf8') }, files[f].now = files[f].old, files[f]);
const dd = read('discoveries-data.js');
const line = (name, fn) => {
  const re = new RegExp('^(window\\.' + name + '=)(.*);$', 'm'), m = dd.now.match(re); if (!m) die(name + ' not found');
  dd.now = dd.now.replace(re, () => m[1] + JSON.stringify(fn(JSON.parse(m[2]))) + ';');
};
// yL/yA/ship/path stay for the pages that count crossings by year; an undated account has no year there either
line('DISCOVERY_CROSSINGS', () => D.accounts.map((c) => Object.assign({}, c, { ppl: c.ppl || [], yL: c.y || null, yA: c.y || null, ship: {}, path: [], dots: [] })));
line('DISCOVERY_MOVES', (M) => {
  (D.moves || []).forEach((r) => {
    const i = M.findIndex((m) => m[5] === r.who && (r.from ? m[3] === r.from : true));
    if (r.drop) { if (i >= 0) M.splice(i, 1); return; }
    if (r.add) { if (!M.some((m) => JSON.stringify(m) === JSON.stringify(r.add))) M.push(r.add); return; }
    if (i >= 0) { if (r.y) M[i][1] = r.y; if (r.name) M[i][5] = r.name; }
  });
  return M.map((m, i) => [m, i]).sort((a, b) => a[0][1] - b[0][1] || a[1] - b[1]).map((x) => x[0]);
});
const sm = read('storymap.html');
Object.keys(D.map || {}).forEach((id) => {
  const want = D.map[id], re = new RegExp('^(\\s*\\{ ?"?id"?: ?["\']' + id + '["\'].*)$', 'm'), m = sm.now.match(re); if (!m) die('storymap.html has no row ' + id);
  const js = !/"id"/.test(m[1]); let row = m[1];
  Object.keys(want).forEach((k) => {
    const v = typeof want[k] === 'number' ? String(want[k]) : js ? "'" + want[k].replace(/\\/g, '\\\\').replace(/'/g, "\\'") + "'" : JSON.stringify(want[k]);
    const q = js ? k : '"' + k + '"', r = new RegExp('([,{] ?' + q + ': ?)(?:\'(?:[^\'\\\\]|\\\\.)*\'|"(?:[^"\\\\]|\\\\.)*"|-?[\\d.]+)');
    if (r.test(row)) row = row.replace(r, (_, a) => a + v); else row = row.replace(/ ?\}(,?)\s*$/, (_, c) => ', ' + q + ': ' + v + (js ? ' }' : '}') + c);
  });
  sm.now = sm.now.replace(re, () => row);
});
const stale = Object.keys(files).filter((f) => files[f].old !== files[f].now);
if (check) { console.log(stale.length ? 'OUT OF DATE: ' + stale.join(', ') : 'accounts up to date'); process.exit(stale.length ? 1 : 0); }
stale.forEach((f) => fs.writeFileSync(path.join(root, f), files[f].now));
console.log(D.accounts.length + ' accounts, ' + D.accounts.filter((c) => c.y).length + ' dated; ' + (stale.length ? 'wrote ' + stale.join(', ') : 'nothing to change'));
