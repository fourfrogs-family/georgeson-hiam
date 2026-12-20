#!/usr/bin/env node
/* Name-linking check for one archive (sitewide QC, 19 Dec 2026; Halley: proper nouns are linked, consistently).
   Runs the page's own story linker (the STORY-PEOPLE-JS block in discoveries.html) over every story text and
   story fact in discoveries-data.js, and lists what is still plain:
     person   a name of someone on the Wheel that was not linked
     partial  a link that stops before the surname ("Margaret" linked, "Hoisington" plain)
     noun     any other capitalised name of two words or more (people not on the Wheel, homes, events, places)
   Already-linked places are not re-checked here (the map/fact place linker adds them at render time).

   node name_link_check.js <archive folder> [--json out.json] [--all]
   Exit 1 if any person or partial finding is left. "noun" lines are listed for review (decide in
   tools/stories/name_links.json: link it, or add it to "plain" with a reason).
*/
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dir = process.argv[2] || '.';
const args = process.argv.slice(3);
const page = fs.readFileSync(path.join(dir, 'discoveries.html'), 'utf8');
const data = fs.readFileSync(path.join(dir, 'discoveries-data.js'), 'utf8');
const blk = page.match(/\/\*STORY-PEOPLE-JS:[\s\S]*?\/\*STORY-PEOPLE-JS-END\*\//);
if (!blk) { console.error('no STORY-PEOPLE-JS block in discoveries.html'); process.exit(2); }
const ctx = { window: {} }; vm.createContext(ctx);
vm.runInContext(data, ctx);
const PEOPLE = ctx.window.DISCOVERY_PEOPLE || [], STORIES = ctx.window.DISCOVERY_STORIES || [];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const run = new vm.Script('var PEOPLE = __P; var esc = __esc;\n' + blk[0] + '\n__out.spText = spText; __out.spForms = spForms; __out.SP_BY = SP_BY; __out.spAll = typeof spAll === "function" ? spAll : null;');
const sb = { __P: PEOPLE, __esc: esc, __out: {} }; vm.createContext(sb); run.runInContext(sb);
const { spText, spForms, spAll } = sb.__out;
let cfg = {}; try { cfg = JSON.parse(fs.readFileSync(path.join(dir, 'tools/stories/name_links.json'), 'utf8')); } catch (e) {}
const PLAIN = new Set((cfg.plain || []).map(x => x.text || x));

const surnames = new Set(), forms = new Map();
if (spAll) { for (const [f, id] of Object.entries(spAll())) if (id !== '-') { forms.set(f, id); surnames.add(f.split(' ').pop()); } }
else for (const p of PEOPLE) for (const f of spForms(p)) { if (f.includes(' ')) forms.set(f, p.id); const l = f.split(' ').pop(); if (/^[A-Z]/.test(l) && f.includes(' ')) surnames.add(l); }
const STOP = /^(The|A|An|In|On|At|Of|And|But|When|Where|After|Before|His|Her|Their|Its|This|That|These|Those|It|He|She|They|We|You|I|For|From|By|With|As|To|Then|There|Here|One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Both|Each|Every|Some|Mr|Mrs|Miss|Ms|Dr|St|Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|January|February|March|April|May|June|July|August|September|October|November|December|Christmas|Eve|Day|What|Who|How|Why|Which|If|So|Yet|Not|No|Only|Also|Later|Today|Years|Our|My|Your)$/;
const decode = h => h.replace(/<[^>]+>/g, '\u2016').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"');
const out = [];
function check(where, text, who) {
  const html = spText({ d: text, who: who || [] });
  const plain = decode(html.replace(/<a [^>]*>[^<]*<\/a>/g, '\u2016'));
  const links = [...html.matchAll(/<a [^>]*>([^<]*)<\/a>/g)].map(m => m[1]);
  const linkedIds = new Set([...html.matchAll(/person=(P\d+)/g)].map(m => m[1]));   // first mention only: a later mention of someone already linked is fine
  let rest = plain;
  for (const x of cfg.plain || []) if (x.block) rest = rest.split(x.text).join('\u2016');   // kept plain on purpose ("block": true)
  for (const [f] of [...forms].sort((a, b) => b[0].length - a[0].length)) {
    const re = new RegExp('(^|[^\\p{L}])' + f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![\\p{L}])', 'u');
    const mm = rest.match(re); if (mm && !linkedIds.has(forms.get(f)) && !/^,? ?Jr\b/.test(rest.slice(mm.index + mm[0].length, mm.index + mm[0].length + 5)) && !/Mrs\.? $/.test(rest.slice(Math.max(0, mm.index + mm[1].length - 5), mm.index + mm[1].length)) && !/\bthe name $/i.test(rest.slice(Math.max(0, mm.index + mm[1].length - 9), mm.index + mm[1].length))) { out.push({ where, kind: 'person', text: f, line: text.slice(0, 160) }); rest = rest.replace(f, '\u2016'); }
  }
  for (const m of html.matchAll(/<a [^>]*>([^<]*)<\/a> ([A-Z][\p{L}'’-]+)/gu)) if (surnames.has(m[2].replace(/[’']s$/, ''))) out.push({ where, kind: 'partial', text: m[1] + ' | ' + m[2], line: text.slice(0, 160) });
  const re = /(?:[A-Z][\p{L}'’.-]+)(?:\s+(?:of |de |van |von |la |der |den |Van |De )?[A-Z][\p{L}'’.-]+)+/gu;
  for (const seg of rest.split('\u2016')) {
    let m; while ((m = re.exec(seg))) {
      let w = m[0].split(/\s+/); while (w.length && STOP.test(w[0].replace(/[.,]$/, ''))) w.shift(); while (w.length && STOP.test(w[w.length - 1].replace(/[.,’']$/, ''))) w.pop();
      const n = w.join(' ').replace(/[.,;:]$/, '').replace(/[’']s$/, '');
      if (w.length >= 2 && !PLAIN.has(n) && !links.includes(n) && !linkedIds.has(forms.get(n))) out.push({ where, kind: 'noun', text: n, line: text.slice(0, 160) });
    }
  }
  return links;
}
STORIES.forEach((x, k) => {
  check('story ' + k + ' "' + x.t + '"', x.d || '', x.who);
  for (const f of [x.fact, x.fact2, ...(Array.isArray(x.facts) ? x.facts : [])]) if (f && f.t) check('find from story ' + k, f.t, x.who);
});
const seen = new Set(), uniq = out.filter(o => { const k = o.kind + o.text + o.where; if (seen.has(k)) return false; seen.add(k); return true; });
const count = k => uniq.filter(o => o.kind === k).length;
if (args.includes('--json')) fs.writeFileSync(args[args.indexOf('--json') + 1], JSON.stringify(uniq, null, 1));
const nouns = {}; uniq.filter(o => o.kind === 'noun').forEach(o => nouns[o.text] = (nouns[o.text] || 0) + 1);
console.log(path.basename(path.resolve(dir)) + ': ' + STORIES.length + ' stories; person ' + count('person') + ', partial ' + count('partial') + ', noun ' + count('noun') + ' (' + Object.keys(nouns).length + ' different)');
for (const o of uniq.filter(o => o.kind !== 'noun')) console.log('  ' + o.kind.padEnd(8) + o.text + '   [' + o.where + ']');
if (args.includes('--all')) for (const [n, c] of Object.entries(nouns).sort((a, b) => b[1] - a[1])) console.log('  noun    ' + n + (c > 1 ? '  x' + c : ''));
process.exit(count('person') + count('partial') ? 1 : 0);
