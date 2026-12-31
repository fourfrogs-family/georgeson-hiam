#!/usr/bin/env node
/* One search for the whole archive (Halley, 26 Dec 2026). Same file in all three archives. Needs only node.
     node tools/site_search_26dec.js            from the archive's root; safe to run again
     node tools/site_search_26dec.js --check    exit 1 if a file is out of date
   1. Writes site-search-data.js (window.FF_SEARCH) from what the archive's pages already show: the Wheel's people and the
      relatives on their cards, Everyone in the family tree, the map's places, graveyards, stories, photographs, records,
      newspapers, and one door to Family Mysteries (never its questions).
   2. Loads the engine's ff-search.js after nav-shell.js on every page that has the shared header.
   Never searched (fail closed): private people and their relatives; living relatives; an undated close relative (06 H-fs-a);
   newspaper items held for privacy (one shown only in brief is found by its headline and brief); anything with no family named.
   Run it after any builder that changes those pages, then version_tags.py. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), crypto = require('crypto');
const ROOT = path.resolve(__dirname, '..'), CHECK = process.argv.includes('--check');
const ENGINE = '/assets/engine/search/v1.0.2/ff-search.js', A = '<!-- SITE-SEARCH-26DEC -->', B = '<!-- /SITE-SEARCH-26DEC -->', OUT = 'site-search-data.js';
const has = (f) => fs.existsSync(path.join(ROOT, f)), rd = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
const die = (m) => { console.error('site_search: ' + m); process.exit(1); };
function data(files) { const w = {}; w.window = w; vm.createContext(w); files.filter(has).forEach((f) => vm.runInContext(rd(f), w)); return w; }
function inline(page, name) { const l = rd(page).split('\n').find((x) => new RegExp('^\\s*const ' + name + ' = [\\[{]').test(x)); if (!l) die('no ' + name + ' in ' + page); return JSON.parse(l.trim().replace(new RegExp('^const ' + name + ' = '), '').replace(/;\s*(\/\/.*)?$/, '')); }
const plain = (t) => String(t == null ? '' : t).replace(/<[^>]+>/g, ' ').replace(/&#x27;|&#39;|&rsquo;/g, '\u2019').replace(/&quot;/g, '"').replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
const life = (y) => String(y || '').replace(/\s*[\u2013-]\s*/, '\u2013').trim();
const MON = 'January February March April May June July August September October November December'.split(' ');
const when = (y) => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(y); return m ? +m[3] + ' ' + MON[m[2] - 1] + ' ' + m[1] : String(y); };
const put = (o, k, v) => { if (v && (!Array.isArray(v) || v.length)) o[k] = v; return o; };

const D = data(['family-lines-data.js', 'explore-people-data.js', 'whole-family-data.js', 'ff-linker-data.js', 'graveyards-data.js', 'album-records-data.js', 'papers-data.js', 'papers-text.js', 'discoveries-data.js', 'relatives-data.js']);
const KEYS = D.FF_LINES_DATA.branches.map((b) => b.key), FAM = Object.fromEntries(D.FF_LINES_DATA.branches.map((b) => [b.key, b.name]));
const known = (l) => [...new Set([].concat(l || []).map((b) => String(b).toLowerCase()).filter((b) => KEYS.includes(b)))];
const fams = (l) => { const n = known(l).map((k) => FAM[k]); return n.length ? (n.length > 2 ? n.slice(0, -1).join(', ') + ' and ' + n[n.length - 1] : n.join(' and ')) + ' family' : ''; };
const ANC = inline('wheel.html', 'ANCESTORS'), FAMILY = inline('wheel.html', 'FAMILY'), PLACES = has('places.html') ? inline('places.html', 'PLACES') : {};
const PH = inline('storymap.html', 'PH'), aka = (D.FF_LINK_DATA || {}).aka || {};
const S = { who: [], place: [], grave: [], story: [], photo: [], record: [], paper: [], mystery: [] };

/* people on the Wheel */
const PUB = {}, seen = new Set(), key = (n, y) => (n + '|' + life(y)).toLowerCase();
D.FF_PEOPLE.forEach((p) => {
  const at = Object.keys(ANC).find((k) => ANC[k] && ANC[k].pid === p.id), a = ANC[at]; if (!a || a.private) return;
  PUB[p.id] = a; seen.add(key(p.n, p.y));
  const lp = (a.life || []).map((l) => (PLACES[l[2]] || {}).n).filter(Boolean);
  const o = { n: p.n, u: 'wheel.html?person=' + p.id, w: Math.max(0.02, 0.15 - 0.01 * Math.floor(Math.log2(+at || 1))) };   // w: nearer generations first, and ahead of a cousin of the same name
  put(o, 'y', life(p.y)); put(o, 's', fams(p.b)); put(o, 'b', known(p.b));
  put(o, 'a', [...new Set([p.aka, a.goesBy, a.otherNames, ...(aka[p.id] || [])].filter(Boolean).map((t) => plain(t).replace(/\(.*?\)/g, '')))].join('; '));
  put(o, 'x', [...new Set([a.birthPlace, a.deathPlace, a.burial, a.countryDisplay, ...lp].filter(Boolean).map(plain))].join('; '));
  S.who.push(o);
});
/* relatives named on a public card, then the rest of the family tree (the Wheel search's own rules, item 22) */
const wf = ((D.FF_WHOLE_FAMILY || {}).people || []), WORD = { s: 'Sibling of ', h: 'Half-sibling of ', k: 'Child of ' };
const REL = {}, RP = (D.FF_RELATIVES || {}).people || {}; Object.keys(RP).forEach((id) => { REL[key(RP[id].n, RP[id].y)] = id; });   // relatives with a card of their own (tools/relatives_31dec.py)
const free = wf.filter((p) => !p.lv && !p.ahn), left = new Set(free);
Object.keys(FAMILY).map(Number).sort((a, b) => a - b).forEach((n) => {
  const a = ANC[n]; if (!a || a.private || !PUB[a.pid]) return;
  ['s', 'h', 'k'].forEach((t) => (FAMILY[n][t] || []).forEach((x) => {
    if (x.a || /&\s*siblings/i.test(x.n) || (n <= 7 && !/\d{4}/.test(String(x.y || '')))) return;
    if (wf.some((p) => p.lv && key(p.n, p.y) === key(x.n, x.y))) return;
    const k = key(x.n, x.y); if (seen.has(k)) return; seen.add(k);
    const same = free.filter((p) => key(p.n, p.y) === k); if (same.length === 1) left.delete(same[0]);
    const o = { n: x.n, u: 'wheel.html?person=' + (REL[k] || a.pid) }; put(o, 'y', life(x.y)); put(o, 'a', (RP[REL[k]] || {}).aka); o.s = WORD[t] + a.name; put(o, 'b', known(a.branch)); S.who.push(o);
  }));
});
Object.keys(RP).forEach((id) => {   // someone who married a relative with no slice ("sp")
  const r = RP[id], w = RP[r.sp], o = w && S.who.find((x) => x.u === 'wheel.html?person=' + r.sp); if (!o || seen.has(key(r.n, r.y))) return; seen.add(key(r.n, r.y));
  S.who.push(put(put(put({ n: r.n, u: 'wheel.html?person=' + id }, 'y', life(r.y)), 'a', r.aka), 'b', o.b)); S.who[S.who.length - 1].s = (r.sx === 'm' ? 'Husband of ' : r.sx === 'f' ? 'Wife of ' : 'Spouse of ') + w.n;
});
left.forEach((p) => { if (seen.has(key(p.n, p.y))) return; const o = { n: p.n, u: 'family.html#' + encodeURIComponent(p.id) }; put(o, 'y', life(p.y)); put(o, 's', p.r); put(o, 'b', known(p.br)); S.who.push(o); });

/* a photograph or record belongs to a place when its own title or caption names that town (and the state or county too, where
   places on the map share the name) and it is about a family that lived there */
const PICS = [].concat((D.FF_ALBUM || []).map((x) => [x, 1]), (D.FF_RECORDS || []).map((x) => [x, 0])).filter(([x]) => x && !x.privacyHold).map(([x, ph]) => ({ x, ph, f: x.f.split('/').pop(), text: plain([x.t, x.pl, x.c].join(' . ')) }));
const FB = {}; PICS.forEach((d) => { FB[d.f] = known(d.x.bs); });   // which families a picture is about, for share links
const same = (p, k) => PH.filter((q) => { const a = p.n.split(', '), b = q.n.split(', '); return a[0] === b[0] && (!k || a[a.length - 1] === b[b.length - 1]); }).length > 1;
function pictures(p) {
  const part = p.n.split(', '), town = part[0]; if (part.length < 2) return [];
  const re = new RegExp('(^|[^\\p{L}])' + town.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![\\p{L}])(?! (County|Township|Hospital|Street|Avenue|Road))', 'u'), state = part[part.length - 1];
  return PICS.filter((d) => re.test(d.text) && (!same(p) || d.text.includes(state)) && (!same(p, 1) || d.text.includes(part[1])) && known(d.x.bs).some((b) => (p.br || [p.b]).includes(b)));
}
/* places on the family map, with who and what is there (the map's count icons open these lists) */
const byName = {};
PH.forEach((p) => {
  const P = PLACES[p.id] || { ev: [], docs: [] }, pp = [], got = new Set();
  P.ev.forEach((e) => (e.p || []).forEach((x) => { const k = x[1] || x[0]; if (!got.has(k)) { got.add(k); pp.push(PUB[x[1]] ? [x[0], x[1]] : [x[0]]); } }));
  const o = { i: p.id, n: p.n, u: 'storymap.html?branch=all&place=' + encodeURIComponent(p.id) };
  put(o, 'y', p.yr && p.yr.length ? (p.yr[0] === p.yr[1] ? String(p.yr[0]) : p.yr[0] + '\u2013' + p.yr[1]) : ''); put(o, 's', fams(p.br || p.b)); put(o, 'b', known(p.br || p.b)); put(o, 'a', plain(P.a));
  put(o, 'pp', pp); const ds = (P.docs || []).map((d) => [d.f.split('/').pop(), plain(d.t), d.y || '', d.k === 'photo' ? 1 : 0, known(d.b).length ? known(d.b) : FB[d.f.split('/').pop()] || []]), fs1 = new Set(ds.map((d) => d[0]));
  pictures(p).forEach((d) => { if (!fs1.has(d.f)) ds.push([d.f, plain(d.x.t), d.x.yl || d.x.y || '', d.ph, known(d.x.bs)]); });
  put(o, 'd', ds.sort((a, b) => (parseInt(a[2]) || 9999) - (parseInt(b[2]) || 9999)));
  o.w = Math.min(0.09, p.ev / 200); S.place.push(o); byName[p.n] = o;
});
/* a hospital, church, school or cemetery named in the stories, where the map has its town: found as a place of its own */
((D.FF_LINK_DATA || {}).links || []).forEach((l) => { const at = l[1] === 'place' && byName[l[2]]; if (!at || at.n.toLowerCase().startsWith(l[0].toLowerCase())) return; const o = { i: at.i, n: l[0], u: at.u, s: at.n }; put(o, 'b', at.b); S.place.push(o); });

/* states and countries (tools/places_regions_31dec.js): "wisconsin" or "czechia" leads to everything that happened there.
   No totals here, because a share link shows fewer. A place that is only a state or country in the record says so. */
const REGIONS = has('places.html') && /const REGIONS = /.test(rd('places.html')) ? inline('places.html', 'REGIONS') : {};
const ALSO_CALLED = { 'czech-republic': 'Czechia; Bohemia; Moravia; Czechoslovakia', 'united-states': 'USA; US; America', 'united-kingdom': 'UK; Great Britain; England; Scotland; Wales', germany: 'Deutschland; Prussia', norway: 'Norge', sweden: 'Sverige', denmark: 'Danmark' };
Object.keys(REGIONS).forEach((r) => {
  const R = REGIONS[r], bs = known([...new Set(R.p.flatMap((id) => (PLACES[id] || { br: [] }).br))].filter(Boolean));
  S.place.filter((o) => o.n === R.n).forEach((o) => { o.n = 'Somewhere in ' + R.n; });
  const o = { i: 'in:' + r, n: R.n, u: 'storymap.html?branch=all&place=in:' + r, s: 'Everything that happened there', w: 0.09 }; put(o, 'a', ALSO_CALLED[r]); put(o, 'b', bs); S.place.push(o);
});

/* graveyards: the named ones, from where people are buried */
const stops = (D.GRAVEYARDS || { stops: [] }).stops, yards = {};
const YARD = /cemeter|churchyard|graveyard|burial|memorial (park|gardens)|gardens|mausoleum/i;
const yard = (n, town, s, who) => { const k = (n + '|' + town).toLowerCase(), y = yards[k] = yards[k] || { n, u: 'graveyards.html?j=' + encodeURIComponent(s.id), s: town, b: [], a: 'graveyard cemetery grave', x: [] }; y.b = known(y.b.concat(s.group)); y.x.push(who); };
stops.forEach((s) => s.people.forEach((p) => {
  if (p.pid && !PUB[p.pid]) return;
  const parts = plain(p.text).split(/\.\s/)[0].split(/,\s*/), at = parts.findIndex((t) => YARD.test(t));
  if (at < 0) return yard('Buried in ' + s.place.split(',')[0], s.place.split(', ').slice(1).join(', '), s, p.n);   // the town, where the graveyard's own name isn't known
  yard(parts[at].replace(/\s*\(.*$/, ''), parts.slice(at + 1).join(', ').replace(/\.$/, '') || s.place, s, p.n);
}));
Object.values(yards).forEach((y) => { y.x = [...new Set(y.x)].join('; '); S.grave.push(put(y, 's', y.s)); });

/* stories, photographs, records, newspapers: the page's own number or file name opens each one */
const names = (l) => (l || []).map((w) => Array.isArray(w) ? w[0] : (PUB[w] || {}).name).filter(Boolean).join('; ');
const item = (k, n, u, y, s, b, x) => { b = known(b); if (!b.length || !plain(n)) return; const o = { n: plain(n), u }; put(o, 'y', y ? when(y) : ''); put(o, 's', plain(s)); o.b = b; put(o, 'x', plain(x)); S[k].push(o); };
(D.DISCOVERY_STORIES || []).forEach((x, i) => { if (!x || x.privacyHold || x.off) return; item('story', x.t, 'discoveries.html?view=stories&book=' + i, x.y, x.pl, x.b, [names(x.who), x.d].join('; ')); });
const pic = (k) => (x) => { if (!x || x.privacyHold || x.off) return; item(k, x.t, 'discoveries.html?view=' + (k === 'photo' ? 'album' : 'records') + '&photo=' + encodeURIComponent(x.f.split('/').pop()), x.yl || x.y, x.pl, x.bs, [names(x.pp), x.k, x.c].join('; ')); };
(D.FF_ALBUM || []).forEach(pic('photo')); (D.FF_RECORDS || []).forEach(pic('record'));
(D.DISCOVERY_PAPERS || []).forEach((x, i) => { if (!x || x.privacyHold || x.aside) return; item('paper', x.head, 'discoveries.html?view=papers&paper=' + i, x.date || x.y, x.mast || '', x.bs || x.b, [names(x.who), x.cap || x.deck, x.cite].join('; ')); });
/* Family Mysteries: one plain door to the page. The questions themselves appear only in Family Mysteries (Halley, 25 Dec), so none is searched or listed here. */
if (has('mysteries.html')) S.mystery.push({ n: 'Family Mysteries', u: 'mysteries.html', s: 'What the family is still working out', b: KEYS.slice(), a: 'mystery mysteries unsolved puzzle unknown' });

const text = '/* Search index for ff-search.js: written by tools/site_search_26dec.js. Do not edit by hand. */\nwindow.FF_SEARCH = {\n' + Object.keys(S).map((k) => JSON.stringify(k) + ':[\n' + S[k].map((x) => JSON.stringify(x)).join(',\n') + ']').join(',\n') + '};\n';
const stale = [];
const write = (f, t) => { if (has(f) && rd(f) === t) return; stale.push(f); if (!CHECK) fs.writeFileSync(path.join(ROOT, f), t); };
write(OUT, text);
const tag = A + '<script src="' + ENGINE + '" data-index="' + OUT + '?v=' + crypto.createHash('sha1').update(text).digest('hex').slice(0, 8) + '"></script>' + B, END = '<!-- /EXPLORE-NAV-14DEC -->';
fs.readdirSync(ROOT).filter((f) => f.endsWith('.html')).forEach((f) => {
  const s = rd(f), bare = s.split(A).map((p, i) => i ? p.slice(p.indexOf(B) + B.length) : p).join(''), at = bare.indexOf(END);
  write(f, at < 0 ? bare : bare.slice(0, at + END.length) + tag + bare.slice(at + END.length));
});
console.log(Object.keys(S).map((k) => k + ' ' + S[k].length).join(', ') + ', ' + Math.round(text.length / 1024) + ' KB');
if (CHECK && stale.length) { console.error('out of date: ' + stale.join(', ')); process.exit(1); }
console.log(stale.length ? 'written: ' + stale.length + ' files' : 'ok');
