/* Checks the titles and captions people read in Discoveries and Collection (Halley, 30 Dec 2026: "redundant or not
   compelling or not formatted right"). It can't judge voice; it catches what a script can. Identical in every family archive.
   Run from anywhere:  node tools/copy_check.js [--selftest] [--list]     exit 1 = something to fix
   Rules: Q straight quote marks | L title too long for its card | R a word said twice in a title | K title repeats its label or date
          C caption only repeats the title | O title or caption describes the object ("Photo of", "2 of 3") | P our own process notes */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.dirname(__dirname), MAX = 60;
const SMALL = new Set('the a an and or of in on at to for by from with his her their its he she they is was were as it s'.split(' '));
const words = (s) => (String(s || '').toLowerCase().match(/[\p{L}\p{N}]+/gu) || []).filter((w) => !SMALL.has(w));
// quoted words belong to the record, so they are not held against the title
const unquoted = (s) => String(s || '').replace(/[“"][^”"]*[”"]/g, ' ').replace(/(^|\s)[‘'][^’']*[’'](?=[\s,.;:]|$)/g, ' ');
const OBJECT = /^(?:(?:a|an|the|another|later|third)\s+)?(?:photo(?:graph)?|picture|image|scan|clipping|newspaper item)\b(?!\s+(?:shows|album))|\(\d+ of \d+\)|\bsecond clipping\b/i;
const PROCESS = /\bnot named\b|isn['’]t named|identities? (?:is |are )?not confirmed|\buploaded\b|\bAncestry (?:member|image)|\bthis archive\b|\bsecondary source\b|remains unverified|clipping is preserved|\bfiled under\b/i;

function problems(x) {   // x = { t: title, c: caption, k: label shown above it, y: date shown beside it, names: [people] }
  const out = [], t = String(x.t || ''), c = String(x.c || '');
  if (/["']/.test(t)) out.push('Q title');
  if (/["']/.test(c)) out.push('Q caption');
  if (t.length > MAX) out.push('L ' + t.length + ' characters');
  const names = new Set(words((x.names || []).join(' '))), tw = words(unquoted(t)), seen = new Set(), dup = new Set();
  tw.forEach((w) => { if (seen.has(w) && !names.has(w)) dup.add(w); seen.add(w); });   // two people may share a surname
  if (dup.size) out.push('R ' + [...dup].join(', '));
  const label = words(x.k).filter((w) => tw.includes(w)), year = (String(x.y || '').match(/\b1[4-9]\d\d\b|\b20\d\d\b/) || [])[0];
  if (label.length && label.length === new Set(words(x.k)).size) out.push('K label "' + x.k + '"');
  if (year && tw.includes(year)) out.push('K year ' + year);
  const tset = new Set(words(t)), extra = new Set(words(c).filter((w) => !tset.has(w)));
  if (c && tset.size && extra.size <= 2) out.push('C');
  if (OBJECT.test(t) || OBJECT.test(c)) out.push('O');
  if (PROCESS.test(t) || PROCESS.test(c)) out.push('P');
  return out;
}

// a word said twice on purpose ("Two sisters, two brothers") is listed in copy_31dec.json
const OKP = path.join(ROOT, "tools", "copy_31dec.json"), OK = new Set(fs.existsSync(OKP) ? JSON.parse(fs.readFileSync(OKP, "utf8")).repeats_on_purpose || [] : []);

function load() {
  const w = {}; w.window = w; const ctx = vm.createContext(w);
  for (const f of ['album-records-data.js', 'papers-data.js', 'papers-text.js', 'discoveries-data.js']) {
    const p = path.join(ROOT, f); if (!fs.existsSync(p)) throw new Error('missing ' + f);
    vm.runInContext(fs.readFileSync(p, 'utf8').replace(/^(?:const|let|var) (\w+)\s*=/gm, 'window.$1 ='), ctx, { filename: f });
  }
  const L = [], pp = (x) => (x.pp || x.who || []).map((p) => Array.isArray(p) ? p[0] : ''), people = {};
  (w.DISCOVERY_PEOPLE || []).forEach((p) => { people[p.id] = p.n; });
  (w.FF_ALBUM || []).forEach((x) => L.push({ in: 'photo', id: x.f, t: x.t, c: x.c, k: 'Photograph', y: x.yl, names: pp(x) }));
  (w.FF_RECORDS || []).forEach((x) => L.push({ in: 'record', id: x.f, t: x.t, c: x.c, k: x.k, y: x.yl, names: pp(x) }));
  (w.DISCOVERY_PAPERS || []).forEach((x) => { if (x.head !== 'Held for review') L.push({ in: 'newspaper', id: x.img || x.head, t: x.head, c: x.cap, k: '', y: x.y, names: pp(x) }); });
  (w.DISCOVERY_STORIES || []).forEach((x) => L.push({ in: 'story', id: x.t, t: x.t, c: x.d, k: '', y: x.y, names: (x.who || []).map((i) => people[i] || '') }));
  if (!L.length) throw new Error('nothing to check');
  return L;
}

if (process.argv.includes('--selftest')) {
  const T = [
    [{ t: '"Gr Gma\'s 90th": Kirsten\'s 90th birthday', c: 'Her daughters are not named.', k: 'Photograph' }, ['Q', 'P']],
    [{ t: "Backs of the two portraits, labeled 'Jan Rayman' and 'Marie Raymanová'", c: "The backs of the two portraits, labeled 'Jan Rayman' and 'Marie Raymanová'.", k: 'Photograph' }, ['Q', 'L', 'C']],
    [{ t: 'Photo of Jenny (Johanna) Rosenow (2 of 3)', c: 'Another family photograph of Jenny Rosenow.', k: 'Photograph' }, ['O']],
    [{ t: 'Marriage of Robert White and Bridget Allgar', c: 'Robert White married Bridget Allgar.', k: 'Marriage' }, ['K', 'C']],
    [{ t: '1910 census: George and Thea Hiam', c: 'A year after the wedding they were farming in North Dakota with a baby.', k: 'Census', y: '1910' }, ['K']],
    [{ t: 'Mary White’s family, in a White family genealogy', c: 'A long enough caption about something else entirely here.', k: 'Book page', names: ['Mary White'] }, ['R']],
    [{ t: 'Kirsten turns 90 in Pasadena', c: 'Kirsten Georgson wore a corsage for her 90th birthday, and five of her daughters came.', k: 'Photograph', y: 'June 1946' }, []],
    [{ t: 'Robert White and Bridget Allgar', c: 'They married at Shalford, Essex. Thirty-two years later, Robert’s will left their daughter Mary one pewter platter.', k: 'Marriage', y: '24 June 1585' }, []],
    [{ t: 'Leonard B. Harris and Leonard Stenson Harris', c: 'Three generations stood for this one in Washington in 1893.', k: 'Photograph', names: ['Leonard B. Harris', 'Leonard Stenson Harris'] }, []],
  ];
  let bad = 0;
  T.forEach(([x, want]) => { const got = [...new Set(problems(x).map((p) => p[0]))]; if (got.slice().sort().join() !== want.slice().sort().join()) { bad++; console.log('SELFTEST FAIL', x.t, 'want', want.join(), 'got', got.join()); } });
  console.log(bad ? bad + ' failed' : 'selftest: all ' + T.length + ' passed'); process.exit(bad ? 1 : 0);
}
const items = load(), tally = {}; let n = 0;
for (const x of items) {
  const p = problems(x).filter((q) => !(OK.has(x.t) && /^[RC]/.test(q))); if (!p.length) continue; n++;
  p.forEach((r) => { const k = x.in + ' ' + r[0]; tally[k] = (tally[k] || 0) + 1; });
  if (process.argv.includes('--list')) console.log([x.in, p.join('; '), x.t, x.id].join(' | '));
}
console.log((n ? 'FAIL ' : 'PASS ') + n + ' of ' + items.length + ' titles and captions need work');
Object.keys(tally).sort().forEach((k) => console.log('  ' + k + ': ' + tally[k]));
process.exit(n ? 1 : 0);
