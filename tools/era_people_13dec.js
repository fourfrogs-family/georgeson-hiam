#!/usr/bin/env node
/* Names on the Map of moves and Timeline link to their Family tree cards (Halley, 13 Dec 2026: "how we link to people,
   gets a pass"; stories rule 13 Dec: every name links to its card, so same-name people can be told apart).
   Same file in all three archives; safe to rerun.

     node tools/era_people_13dec.js           # apply
     node tools/era_people_13dec.js --check   # exit 1 if storymap.html is out of date

   It reads the Wheel's people (wheel.html ANCESTORS) and the Map of moves stops (storymap.html ALL_ERAS). For each stop,
   a full name written in its text links to that person's card when exactly one person on the Wheel has that name and
   lived around that time. Names shared by two people of that time stay plain text (never a guess). The text itself
   is unchanged: links are added when the page draws, from the ERA_PEOPLE list this writes into storymap.html, keyed
   by each stop's branch, years and map point (not its position in the list, so adding a stop can't shift the links). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const CHECK = process.argv.includes('--check');
const START = '/* ERA-PEOPLE-13DEC */', END = '/* /ERA-PEOPLE-13DEC */';

function literal(src, marker) {   // the array or object literal that follows marker, evaluated
  const at = src.indexOf(marker); if (at < 0) throw new Error('not found: ' + marker);
  const i = src.slice(at).search(/[\[{]/) + at;
  let d = 0, q = null, k = i;
  for (; k < src.length; k++) {
    const c = src[k];
    if (q) { if (c === '\\') { k++; continue; } if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === '`') { q = c; continue; }
    if (c === '/' && src[k + 1] === '/') { k = src.indexOf('\n', k); continue; }
    if (c === '[' || c === '{') d++;
    else if (c === ']' || c === '}') { d--; if (d === 0) break; }
  }
  return Function('"use strict"; return (' + src.slice(i, k + 1) + ');')();
}
const norm = (n) => String(n || '').replace(/"[^"]*"/g, '').replace(/\s+/g, ' ').trim();
const years = (p) => { const m = String(p.lifespan || '').match(/\d{4}/g) || []; return [m[0] ? +m[0] : null, m.length > 1 ? +m[m.length - 1] : null]; };
const key = (e) => [e.branch, e.s, e.e, e.lat, e.lng].join('|');

const wheel = fs.readFileSync(path.join(ROOT, 'wheel.html'), 'utf8');
const people = Object.values(literal(wheel, 'const ANCESTORS = ')).filter((p) => !p.private && p.pid && p.name);
const byName = {};
people.forEach((p) => { const n = norm(p.name); if (n.split(' ').length >= 2) (byName[n] = byName[n] || []).push(p); });
const names = Object.keys(byName).sort((a, b) => b.length - a.length);

const file = path.join(ROOT, 'storymap.html');
let sm = fs.readFileSync(file, 'utf8');
const eras = literal(sm, 'const ALL_ERAS = ');
const map = {}; let links = 0, plain = 0;
eras.forEach((e) => {
  const text = [e.hook, e.bridge, e.theory].filter(Boolean).join(' ');
  const got = {};
  names.forEach((n) => {
    if (!text.includes(n) || Object.keys(got).some((g) => g.includes(n))) return;   // "John William Stenson" before "John Stenson"
    let c = byName[n];
    c = c.filter((p) => { const [b, d] = years(p); return (b || 0) - 10 <= e.e && (d || 9999) + 10 >= e.s; });   // always: the right time, too
    if (c.length === 1) { got[n] = c[0].pid; links++; } else plain++;
  });
  if (Object.keys(got).length) map[key(e)] = got;
});

const block = START + `
    // Names on the Map of moves and Timeline link to their Family tree cards. tools/era_people_13dec.js writes this list.
    const ERA_PEOPLE = ${JSON.stringify(map)};
    function ffEscText(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
    function ffLinkPeople(html, era) {
      const m = era && ERA_PEOPLE[[era.branch, era.s, era.e, era.lat, era.lng].join('|')];
      if (!m || !html) return html || '';
      let out = String(html);
      Object.keys(m).forEach((name) => {
        // the first time each name appears, outside any tag or existing link
        const parts = out.split(/(<a\\b[\\s\\S]*?<\\/a>|<[^>]+>)/);
        for (let i = 0; i < parts.length; i += 2) {
          const at = parts[i].indexOf(name);
          if (at < 0) continue;
          parts[i] = parts[i].slice(0, at) + '<a class="ff-person" href="wheel.html?person=' + m[name] + '" onclick="event.stopPropagation()">' + name + '</a>' + parts[i].slice(at + name.length);
          break;
        }
        out = parts.join('');
      });
      return out;
    }
    ${END}`;

let t = sm;
if (t.includes(START)) t = t.slice(0, t.indexOf(START)) + block.trimStart() + t.slice(t.indexOf(END) + END.length);
else t = t.replace(/(\n(\s*)const ALL_ERAS = )/, (all, a, ind) => '\n' + ind + block.trimStart() + a);

const swaps = [
  // the stop's card on the map
  [/(<p class="text-xs text-ink italic mb-2 pl-2\.5" style="border-left: 2px solid \$\{branchColor\};">)\$\{era\.hook\}(<\/p>)/, '$1${ffLinkPeople(era.hook, era)}$2'],
  // the line between two stops in the list
  [/bridgeEl\.textContent = era\.bridge;/, 'bridgeEl.innerHTML = ffLinkPeople(ffEscText(era.bridge), era);'],
  // the stop's card in the list
  [/(<p class="text-xs text-ink\/90 leading-relaxed mb-2\.5">)\$\{era\.hook\}(<\/p>)/, '$1${ffLinkPeople(era.hook, era)}$2'],
  [/(\n\s*)\$\{era\.theory\}(\n\s*<\/div>)/, '$1${ffLinkPeople(era.theory, era)}$2'],
  // the Timeline
  [/desc: e\.hook, (?!descHtml)/, 'desc: e.hook, descHtml: ffLinkPeople(e.hook, e), '],
  [/(<p class="text-xs text-ink\/90 leading-relaxed">)\$\{it\.desc\}(<\/p>)/g, '$1${it.descHtml || it.desc}$2'],
];
const missing = [];
swaps.forEach(([re, to]) => {
  const before = t; t = t.replace(re, to);
  if (t === before && !new RegExp(String(to).replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\\\$[12]/g, '[\\s\\S]*?')).test(t)) missing.push(String(re));
});
if (missing.length) { console.error('storymap.html: not in the expected form:\n  ' + missing.join('\n  ')); process.exit(1); }

if (t !== sm) {
  if (CHECK) { console.error('storymap.html: person links out of date (run node tools/era_people_13dec.js)'); process.exit(1); }
  fs.writeFileSync(file, t);
}
console.log(`era_people_13dec: ${links} names link to their cards; ${plain} left plain (no single person of that name and time)` + (CHECK ? ' (check ok)' : ''));
