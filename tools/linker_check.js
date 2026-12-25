#!/usr/bin/env node
/* LINKER-25DEC check: fails any caption, story, Gazette article, Wheel card note or StoryMap text that
   breaks the one linking rule (engineering-handbook standards/linking-in-text.md). Same file in every archive.
   node tools/linker_check.js            (exit 1 on any failure)
   It runs the archive's own ff-linker.js over every text, then checks the result:
     F1 every full date is inside a link            F2 a place phrase is one link (no split ", " chains,
     F3 every link carries the one look (ff-ln)         no state left outside its place link)
     F4 the first mention of each of the text's own people, by full name, is linked
     F5 links go only to a Wheel card, a family-map place or a Calendar day
     F6 no link to a person who died 100+ years before the text, unless the text tags them (06 F-lr-a)
     W1 pages that show these texts load ff-linker.js   W2 ff-linker-data.js is up to date (tools/linker_25dec.py --check) */
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const ROOT = path.resolve(__dirname, '..');
global.window = global;
const need = (f) => { const p = path.join(ROOT, f); if (fs.existsSync(p)) { require(p); return true; } return false; };
need('discoveries-data.js'); need('papers-data.js'); need('album-records-data.js'); need('ff-linker-data.js'); need('ff-linker.js');
const fails = [], seen = {};
let texts = 0, links = 0;
const fail = (code, where, msg) => { fails.push(code + ' ' + where + ': ' + msg); };

const MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December';
const REGION = 'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|Norway|Sweden|Denmark|Germany|England|Ireland|Scotland|Canada|Czech Republic';
const reDate = new RegExp('\\b(?:\\d{1,2} (?:' + MONTHS + '),? \\d{4}|(?:' + MONTHS + ') \\d{1,2},? \\d{4})\\b', 'g');
const unesc = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');
const PEOPLE = {};
(window.FF_LINK_DATA.people || []).forEach((p) => { PEOPLE[p.id] = p; });
const full = (p) => String(p.n).replace(/\s*["(][^")]+[")]\s*/g, ' ').replace(/\s+/g, ' ').trim();

function check(where, text, who, self, yr) {
  if (!text || !String(text).trim()) return;
  texts++;
  const html = window.FFLink.html(text, who || [], self || '', yr);
  if (process.env.LINK_DUMP) (html.match(/<a [^>]*>[\s\S]*?<\/a>/g) || []).forEach((a) => console.log('LINK\t' + where + '\t' + a.replace(/<[^>]+>/g, '') + '\t' + (a.match(/href="([^"]+)"/) || [])[1]));
  // split the output into plain runs and links
  const parts = [], re = /<a ([^>]*)>([\s\S]*?)<\/a>/g; let m, at = 0;
  while ((m = re.exec(html))) { parts.push({ t: unesc(html.slice(at, m.index)) }); parts.push({ a: m[1], t: unesc(m[2]) }); at = m.index + m[0].length; }
  parts.push({ t: unesc(html.slice(at)) });
  let plain = '';
  parts.forEach((p, i) => {
    if (p.a) { links++; if (!/class="[^"]*\bff-ln\b/.test(p.a)) fail('F3', where, 'link without the one look: ' + p.t);
      const pm = p.a.match(/person=(P\d+)/), pq = pm && (window.FF_LINK_DATA.people || []).find((q) => q.id === pm[1]);
      if (pq && pq.dy && +yr && +yr > pq.dy + 100 && (who || []).indexOf(pm[1]) < 0) fail('F6', where, 'a person who died 100+ years before this text and is not tagged: ' + p.t);
      if (!/href="(wheel\.html\?person=P\d+|storymap\.html\?place=[^"]+|calendar\.html\?d=\d{1,2}-\d{1,2})"/.test(p.a)) fail('F5', where, 'link to something other than a person, a place or a date: ' + p.t); return; }
    plain += p.t + '\u0000';
    const nx = parts[i + 1], pv = parts[i - 1];
    if (nx && nx.a && /data-ln="place"/.test(nx.a) && /(^|[^\w\u00c0-\u024f])[A-Z][\w\u00c0-\u024f.'-]*(?: [A-Z][\w\u00c0-\u024f.'-]*){0,3}, $/.test(p.t) && !/(^|\s)(?:In|At|Of|From|To|Near|And|The|On|By|For|With)? ?(?:[A-Z][a-z]+day|January|February|March|April|May|June|July|August|September|October|November|December|Mr|Mrs|Dr), $/.test(p.t))
      fail('F2', where, 'part of a place left outside its link: "' + p.t.slice(-30) + nx.t + '"');
    if (pv && pv.a && /data-ln="place"/.test(pv.a)) {
      if (new RegExp('^, (?:' + REGION + ')(?![A-Za-z])').test(p.t)) fail('F2', where, 'state left outside "' + pv.t + '"');
      if (/^, $/.test(p.t) && nx && nx.a && /data-ln="place"/.test(nx.a)) fail('F2', where, 'one place split in two: "' + pv.t + p.t + nx.t + '"');
    }
  });
  let d; reDate.lastIndex = 0;
  const runs = plain.split('\u0000');
  runs.forEach((r) => { reDate.lastIndex = 0; while ((d = reDate.exec(r))) fail('F1', where, 'date not linked: ' + d[0]); });
  (who || []).forEach((id) => {
    const p = PEOPLE[id]; if (!p || id === self) return;
    const f = full(p); if (f.indexOf(' ') < 0) return;
    // the first mention that is this person: not "Jr." (the son), not "Mrs. ..." alone (the wife), whole words only
    const rx = new RegExp('(^|[^\\wÀ-ɏ])' + f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![\\wÀ-ɏ])', 'gi'); let mm, i = -1;
    while ((mm = rx.exec(text))) { const s = mm.index + mm[1].length, after = text.slice(s + f.length, s + f.length + 5), before = text.slice(Math.max(0, s - 14), s);
      // nor the tail of another tagged person's longer name ("Friedrich Wilhelm Rosenow" inside "Ernst Friedrich Wilhelm Rosenow")
      if ((who || []).some((o) => { const g = PEOPLE[o] && o !== id ? full(PEOPLE[o]) : '', at = g.toLowerCase().indexOf(f.toLowerCase()); return at >= 0 && g.length > f.length && s >= at && text.substr(s - at, g.length).toLowerCase() === g.toLowerCase(); })) continue;
      if (/^,? Jr\b/.test(after) || (/Mrs\.? $/.test(before) && !/Mr\.? and Mrs\.? $/.test(before))) continue; i = s; break; }
    if (i < 0) return;
    if ((who || []).some((o) => o !== id && PEOPLE[o] && full(PEOPLE[o]) === f)) return;   // two people share the name: plain is right
    // the first time the full name appears it must sit inside a link
    // ...or the person is already linked earlier, by another form of their name ("Gertrude Yorkson" before "Gjertrud Hansdatter")
    let pos = 0, ok = false;
    for (const q of parts) { const end = pos + q.t.length; if (q.a && new RegExp('person=' + id + '"').test(q.a) && pos <= i) { ok = true; break; } if (pos > i) break; pos = end; }
    // a hand-picked plain phrase (tools/stories/name_links.json "plain") is allowed to keep a name plain
    if (!ok && !(window.FF_LINK_DATA.plain || []).some((w) => text.indexOf(w) >= 0 && w.indexOf(f) >= 0)) fail('F4', where, 'first mention of ' + id + ' "' + f + '" not linked');
  });
}

(window.DISCOVERY_STORIES || []).forEach((x, i) => check('story ' + i + ' "' + (x.t || '') + '"', x.d, x.who));
[['record', window.FF_RECORDS], ['album', window.FF_ALBUM]].forEach(([k, L]) => (Array.isArray(L) ? L : Object.values(L || {})).forEach((x, i) => {
  check(k + ' ' + i + ' "' + (x.t || '') + '"', x.c, (x.pp || []).map((q) => q[1]).filter(Boolean), '', x.y);
}));
(window.DISCOVERY_PAPERS || []).forEach((x, i) => {
  if (!x) return;
  const ids = (x.who || []).map((w) => Array.isArray(w) ? w[1] : w).filter((id) => id && PEOPLE[id]);
  check('paper ' + i + ' caption', x.cap, ids, '', x.y);
  if (x.body && x.body.length) check('paper ' + i + ' article', x.body.join('\n\n'), ids, '', x.y);
});
// Wheel card notes (the main Wheel; the share copies are made from it)
const wheel = fs.existsSync(path.join(ROOT, 'wheel.html')) ? fs.readFileSync(path.join(ROOT, 'wheel.html'), 'utf8') : '';
const am = wheel.match(/const ANCESTORS = (\{[\s\S]*?\});\n/);
if (am) {
  const A = JSON.parse(am[1]);
  Object.values(A).forEach((p) => { if (!p || p.private) return; ['notes', 'proofNote'].forEach((k) => check('wheel ' + p.pid + ' ' + k, p[k], [], p.pid)); });
}
// StoryMap text
const sm = fs.existsSync(path.join(ROOT, 'storymap.html')) ? fs.readFileSync(path.join(ROOT, 'storymap.html'), 'utf8') : '';
(sm.match(/"(?:hook|theory|bridge)"\s*:\s*"(?:[^"\\]|\\.)*"/g) || []).forEach((s, i) => { const v = JSON.parse(s.slice(s.indexOf(':') + 1).trim()); check('storymap text ' + i, v, []); });

// Mysteries: what the question says, what it suggests, what we need (people: the question's Wheel links)
const my = fs.existsSync(path.join(ROOT, 'mysteries.html')) ? fs.readFileSync(path.join(ROOT, 'mysteries.html'), 'utf8') : '';
const strip = (h) => unesc(h.replace(/<span class="lab">[^<]*<\/span>/g, '').replace(/<[^>]+>/g, '')).replace(/&#x27;/g, "'").replace(/&#39;/g, "'");
(my.match(/<details class="my" id="[^"]+"[\s\S]*?<\/details>/g) || []).forEach((q) => {
  const id = q.match(/id="([^"]+)"/)[1], who = [...q.matchAll(/<p class="links">([\s\S]*?)<\/p>/g)].map((m) => [...m[1].matchAll(/person=(P\d+)/g)].map((x) => x[1])).flat();
  [...q.matchAll(/<p class="(?:inf|my-need)">([\s\S]*?)<\/p>/g)].forEach((m, i) => check('mystery ' + id + ' ' + i, strip(m[1]), who));
  [...q.matchAll(/<ul class="next">([\s\S]*?)<\/ul>/g)].forEach((u) => [...u[1].matchAll(/<li>([\s\S]*?)<\/li>/g)].forEach((m, i) => check('mystery ' + id + ' next ' + i, strip(m[1]), who)));
});

// W1: every page that shows these texts loads the one linker
['discoveries.html', 'storymap.html', 'cards.html', 'calendar.html', 'mysteries.html']
  .concat(fs.readdirSync(ROOT).filter((f) => /\.html$/.test(f) && !/^wheel/.test(f) && /<script src="\/assets\/engine\/v[\d.]+\/journeys\.js/.test(fs.readFileSync(path.join(ROOT, f), 'utf8')))).concat(fs.readdirSync(ROOT).filter((f) => /^wheel.*\.html$/.test(f) && /function ffNoteHtml/.test(fs.readFileSync(path.join(ROOT, f), 'utf8'))))
  .forEach((f) => { const p = path.join(ROOT, f); if (fs.existsSync(p) && !/<script src="ff-linker\.js(\?v=\w+)?"><\/script>/.test(fs.readFileSync(p, 'utf8'))) fail('W1', f, 'does not load ff-linker.js'); });
// W2: data and wiring up to date
try { cp.execFileSync('python3', [path.join(ROOT, 'tools/linker_25dec.py'), '--check'], { stdio: 'pipe' }); }
catch (e) { fail('W2', 'tools/linker_25dec.py', String(e.stdout || e.message).trim()); }

console.log(texts + ' texts, ' + links + ' links, ' + fails.length + ' failures');
fails.slice(0, 60).forEach((f) => console.log('  ' + f));
if (fails.length > 60) console.log('  ... ' + (fails.length - 60) + ' more');
process.exit(fails.length ? 1 : 0);
