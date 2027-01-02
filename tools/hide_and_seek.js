#!/usr/bin/env node
/* Family hide and seek: builds hide-and-seek-data.js, hide-and-seek.html and its row on discoveries.html.
   Halley, 25 Dec 2026: "we need to add a 'guess who' style game for the kids". An original game of asking yes or no
   questions; no other game's name, art or board. Same file in georgeson-hiam, harris-ledford-archive and
   mustermann-vandersample, as are hide-and-seek.js and hide-and-seek.css. Needs only node.

     node tools/hide_and_seek.js            from the archive's root; safe to run again
     node tools/hide_and_seek.js --check    exit 1 if a file is out of date (same rule as the other tools)

   Run after wheel.html or tools/profile_photos.json change, then python3 -I tools/version_tags.py.

   Who: only people the public Wheel names (never a private one) who have a death date, or were born before 1900.
   Picture: the Wheel's own pick (its ffProfile code is run here), so a new profile picture is picked up on the next run.
   Facts: a year, month or age counts only when the Wheel gives it exactly, a state only when the place name ends in one, and
   an ocean crossing only when the places of a life show it; anything else is left unknown and never answered in the game.
   Kept by hand in tools/hide_and_seek.json, tied to the picture's file name:
     "names"   the name on the card where the Wheel's known-as name isn't in quotes
     "see"     person id -> [picture file, letters that are true, letters nobody can tell, [face centre x %, y %, width %]]
               the letters are only the words a screen reader gives for the picture (SEE in hide-and-seek.js); nothing is asked about them
   If a person's picture changes, its line no longer matches and the tool says so. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = process.cwd(), CHECK = process.argv.includes('--check'), M = 'HIDE-SEEK-25DEC';
const rd = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8'), has = (f) => fs.existsSync(path.join(ROOT, f));
const die = (m) => { console.error('hide_and_seek: ' + m); process.exit(1); };
const cfg = JSON.parse(rd('tools/hide_and_seek.json'));

/* ---- the Wheel's people, and the Wheel's own choice of picture ---- */
const W = rd('wheel.html');
function json(name) { const l = W.split('\n').find((x) => new RegExp('^\\s*const ' + name + ' = ').test(x)); if (!l) die('no ' + name + ' in wheel.html'); return l.trim().replace(new RegExp('^const ' + name + ' = '), '').replace(/;\s*(\/\/.*)?$/, ''); }
const between = (a, b) => { const i = W.indexOf(a), j = W.indexOf(b, i); if (i < 0 || j < 0) die('wheel.html has no ' + a); return W.slice(i, j); };
const imgs = W.slice(W.indexOf('function getImages(p) {')), getImages = imgs.slice(0, imgs.indexOf('\n    }\n') + 7);
const box = { window: {} }; vm.createContext(box);
vm.runInContext('const escapeHtml = String; const ANCESTORS = ' + json('ANCESTORS') + ';\nconst SRC = ' + json('SRC') + ';\nconst IMG_DIR = ' + json('IMG_DIR') + ';\n'
  + between('Object.values(SRC).forEach(', '// ff-profile-photos:end') + '\n' + getImages
  + '\nthis.out = Object.values(ANCESTORS).filter((a) => a && !a.private && a.pid).map((a) => ({ a, f: ffProfile(a, getImages(a)) }));', box);
const FRAMES = has('picture-frames-data.js') ? (vm.runInNewContext('var window = {};' + rd('picture-frames-data.js') + ';window.FF_FRAMES', {}) || {}) : {};
const HEADS = has('tools/picture_heads.json') ? JSON.parse(rd('tools/picture_heads.json')).heads : {};   // where each head is, looked at by eye

function size(f) {   // width and height of a JPEG or PNG
  const b = fs.readFileSync(path.join(ROOT, f));
  if (b.readUInt32BE(0) === 0x89504e47) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  let i = 2, turned = false;
  while (i < b.length) {
    const m = b[i + 1], n = b.readUInt16BE(i + 2);
    if (m === 0xe1 && b.toString('latin1', i + 4, i + 8) === 'Exif') {   // a photo stored on its side is shown upright
      const t = i + 10, le = b.toString('latin1', t, t + 2) === 'II', u16 = (o) => le ? b.readUInt16LE(o) : b.readUInt16BE(o), u32 = (o) => le ? b.readUInt32LE(o) : b.readUInt32BE(o);
      const d = t + u32(t + 4); for (let k = 0; k < u16(d); k++) if (u16(d + 2 + k * 12) === 0x0112) turned = u16(d + 2 + k * 12 + 8) >= 5;
    }
    if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) { const h = b.readUInt16BE(i + 5), w = b.readUInt16BE(i + 7); return turned ? [h, w] : [w, h]; }
    i += 2 + n;
  }
  die('cannot read the size of ' + f);
}
const COUNTRY = { 'United States': 'the United States', 'Czech Republic/Bohemia/Moravia': 'the Czech Republic', Netherlands: 'the Netherlands', 'Russia/Volga': 'Russia', 'British America (colony)': 'a British colony in America', Unknown: '', '': '' };
const PLACES = vm.runInNewContext('(' + json('PLACES') + ')');
const STATE = 'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming';
const state = (s) => (new RegExp('(?:^|[,(] ?)(' + STATE + ')(?: \\([^()]*\\))?\\)*$').exec(String(s || '').trim()) || [])[1] || '';   // the state a place name ends in
const west = (code) => PLACES[code] && typeof PLACES[code].lon === 'number' ? PLACES[code].lon < -30 : undefined;   // which side of the Atlantic
function crossed(a, c) {   // did they cross the ocean to live? undefined when the records don't say
  if (a.emigrationYear) return true;
  const ev = (a.life || []).map((x) => [x[0], west(x[2])]).filter((x) => x[1] !== undefined), born = ev.find((x) => x[0] === 'Born');
  const from = born ? born[1] : c === 'the United States' ? true : undefined, later = ev.filter((x) => x[0] !== 'Born');
  if (from === undefined || !later.length) return undefined;
  if (later.some((x) => x[1] !== from)) return true;
  return from || later.some((x) => x[0] === 'Died' || x[0] === 'Buried') ? false : undefined;
}
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const exact = (d) => { const m = /^(?:(\d{1,2}) )?(?:([A-Z][a-z]+) )?(\d{4})$/.exec(String(d || '').trim()); return m && (!m[2] || MON.includes(m[2])) ? { d: +m[1] || 0, m: m[2] ? MON.indexOf(m[2]) + 1 : 0, y: +m[3] } : null; };
function short(a) {
  if (cfg.names[a.pid]) return cfg.names[a.pid];
  const nick = /["“]([^"”]+)["”]/.exec(a.name), w = a.name.replace(/["“][^"”]*["”]/g, '').replace(/\([^)]*\)/g, '').replace(/,? (Jr|Sr)\.?$/, '').trim().split(/\s+/);
  return (nick ? nick[1] : w[0]) + (w.length > 1 ? ' ' + w[w.length - 1] : '');
}
const LINES = vm.runInNewContext('var window = {};' + rd('family-lines-data.js') + ';window.FF_LINES_DATA', {}), KEYS = LINES.branches.map((b) => b.key);
const people = [], pics = {}, todo = [];
let plain = 0;
box.out.sort((x, y) => x.a.ahn - y.a.ahn).forEach(({ a, f }) => {
  if (f && /^https?:/.test(f.url)) f = null;   // a picture that isn't on the site itself
  const b = exact(a.birthDate), d = exact(a.deathDate), key = String(a.branch || '').toLowerCase();
  const by = +(String(a.birthDate || a.lifespan).match(/\d{4}/) || [0])[0];
  if (!(String(a.deathDate || '').match(/\d{4}/) || (by && by < 1900)) || !KEYS.includes(key)) return;
  if (!f && (!b || !d || ++plain > 40)) return;   // people without a picture only fill a small family's game
  let age = null;
  if (b && d) { age = d.y - b.y; if (b.m && d.m && (d.m !== b.m ? d.m < b.m : b.d && d.d ? d.d < b.d : false)) age--; else if (!(b.m && d.m) || (b.m === d.m && !(b.d && d.d))) age = typeof a.ageAtDeath === 'number' && age - a.ageAtDeath <= 1 && age >= a.ageAtDeath ? a.ageAtDeath : null; }
  const c = COUNTRY[a.country] === undefined ? a.country : COUNTRY[a.country], n = short(a);
  const p = { id: a.pid, n, l: String(a.lifespan || '').replace(/\s*[–-]\s*/, '–').replace(/^b\. /, 'born '), b: key };
  if (b) { p.y = b.y; if (b.m) p.m = b.m; }
  if (age) p.age = age;
  if (d) p.d = d.y;
  if (c) p.c = c;
  const st = /^(United States|British America)/.test(a.country) && state(a.birthPlace); if (st) p.s = st;
  const wed = (a.life || []).filter((x) => x[0] === 'Married').map((x) => state((PLACES[x[2]] || {}).n) || (west(x[2]) === false ? '-' : ''));
  if (wed.length && wed.every(Boolean)) p.w = [...new Set(wed)].filter((x) => x !== '-');   // [] = every wedding was across the ocean
  const sea = crossed(a, c); if (sea !== undefined) p.sea = +sea;
  const full = a.name;   // the card's sentence when the relative is found
  const at = st || c;
  p.t = full + (b ? ' was born ' + (b.d ? 'on ' : 'in ') + a.birthDate + (at ? ' in ' + at : '') : at ? ' was born in ' + at : '') + (age >= 60 ? (b || at ? ' and lived to be ' : ' lived to be ') + age : '') + '.';
  if (f) {
    const url = f.url.replace(/^\.\//, ''), file = url.split('/').pop(), s = cfg.see[a.pid], ok = s && s[0] === file;
    if (!ok) todo.push(a.pid + ' ' + n + ' (' + file + ')');
    p.see = ok ? s[1] : '';
    const [w, h] = size(url), [cx, cy, fw] = (ok && s[3]) || cfg.face, r = (x) => Math.round(x * 10) / 10;
    const hd = HEADS[file.replace(/\.\w+$/, '')] || [50, 50, 50, 50], [l, u, q, d] = [w * hd[0] / 100, h * hd[1] / 100, w * hd[2] / 100, h * hd[3] / 100];
    // the square is never smaller than the head, and slides until the whole head is in it (Halley, 2 Jan 2027: tools/picture_heads_2jan.py)
    const side = Math.min(w, h, Math.max(w * fw / 100, (q - l) * 1.08, (d - u) * 1.08)), air = (len) => Math.max(0, Math.min(len * 0.04, (side - len) / 2));
    const put = (c, a, b, len) => Math.max(0, Math.min(len - side, Math.max(b + air(b - a) - side, Math.min(a - air(b - a), c - side / 2))));
    const x0 = put(w * cx / 100, l, q, w), y0 = put(h * cy / 100, u, d, h);
    const fr = FRAMES[file.replace(/\.\w+$/, '')], sm = fr && fr[4] && fr[4].m && has(fr[4].m) ? fr[4].m : null;
    pics[a.pid] = Object.assign({ src: url }, sm ? { s: sm } : {}, { alt: 'Picture of ' + n, at: [r(w / side * 100), r(-x0 / side * 100), r(-y0 / side * 100)] });
  }
  people.push(p);
});
const J = (o) => JSON.stringify(o);
const DATA = '/* Family hide and seek (' + M + '). Built by tools/hide_and_seek.js from wheel.html and tools/hide_and_seek.json; do not edit by hand.\n'
  + '   Only people the public Wheel names who have died. FF_PROFILE: the Wheel\'s own profile pictures. */\n'
  + 'window.FF_PROFILE = ' + J(pics) + ';\nwindow.FF_HIDE = ' + J({ people }) + ';\n';

/* ---- the page: the same head and header as the archive's other pages (copied once from across.html, then kept up by the shared tools) ---- */
function shell() {
  let s = rd('across.html');
  const cut = (re, to, what) => { if (!re.test(s)) die('across.html: ' + what + ' not found'); s = s.replace(re, () => to); };
  cut(/<title>Across the ocean/, '<title>Family hide and seek', 'title');
  s = s.replace(/(property="og:title" content=")(?:Across the ocean|Discoveries): /, '$1Family hide and seek: ').replace(/(property="og:url" content="[^"]*\/)[^"\/]*"/, '$1hide-and-seek.html"');
  cut(/\n  main \{ max-width:1040px[\s\S]*?<\/style>/, '\n</style>', 'page styles');
  for (const id of ['disc-sub-place-css', 'disc-sub-css', 'book-pages-css', 'bookshelf-round1-css', 'bookshelf-brand-css', 'bookshelf-openbook-css', 'j-ctx-css', 'map-ctl-stable-23dec', 'journey-list-21dec'])
    s = s.replace(new RegExp('<style id="' + id + '"[^>]*>[\\s\\S]*?</style>\\n?'), '');
  s = s.replace(/<link rel="stylesheet" href="\/assets\/engine\/[^"]*\/journeys\.css" \/>\n/, '');
  s = s.replace(/<script>\s*\/\* On a phone Discoveries' own pages[\s\S]*?<\/script>\n/, '');
  s = s.replace(/<a href="storymap\.html" class="site-tab is-current" aria-current="page">/, '<a href="storymap.html" class="site-tab">').replace(/<a href="discoveries\.html" class="site-tab">/, '<a href="discoveries.html" class="site-tab is-current" aria-current="page">');
  s = s.replace(/<!-- The same header as every other page[\s\S]*?-->/, '<!-- The same header as every other page. -->');
  const i = s.indexOf('</header>') + 9; if (i < 9) die('across.html: no header');
  return s.slice(0, i) + '\n<!-- ' + M + ' --><!-- /' + M + ' -->\n</body>\n</html>\n';
}
const GAME = '<!-- ' + M + ' (tools/hide_and_seek.js) -->\n<link rel="stylesheet" href="hide-and-seek.css" />\n<main class="hs">\n'
  + '  <div class="hs-head"><h1>Family hide and seek</h1><button type="button" class="hs-btn" id="hs-new">New game</button></div>\n'
  + '  <p class="hs-few" id="hs-few" hidden>There are not enough relatives here for a game. Choose Everyone at the top of the page to play.</p>\n'
  + '  <div class="hs-play" id="hs-play">\n'
  + '    <section class="hs-ask" aria-label="Questions"><p class="hs-say" id="hs-say" role="status"></p><ul class="hs-qs" id="hs-qs"></ul><button type="button" class="hs-btn hs-more" id="hs-more">Different questions</button></section>\n'
  + '    <section class="hs-side" aria-label="Cards">\n'
  + '      <span class="hs-hear" id="hs-hear" role="status"></span>\n'
  + '      <ul class="hs-board" id="hs-board" aria-label="Relatives"></ul>\n    </section>\n'
  + '    <ul class="hs-know" id="hs-know" aria-label="What you know"></ul>\n  </div>\n'
  + '</main>\n<dialog class="hs-dlg" id="hs-dlg" aria-labelledby="hs-dlg-h"></dialog>\n'
  + '<script src="ff-linker-data.js"></script><script src="ff-linker.js"></script>\n<script src="hide-and-seek-data.js"></script><script src="hide-and-seek.js"></script>\n<!-- /' + M + ' -->';
const page = (has('hide-and-seek.html') ? rd('hide-and-seek.html') : shell()).replace(new RegExp('<!-- ' + M + '[\\s\\S]*?<!-- /' + M + ' -->'), () => GAME);

/* ---- its row on Discoveries, under the boat race, in the same frame (discoveries_blocks_19dec.py owns the frame) ---- */
const FROG = '<svg viewBox="0 0 40 40" aria-hidden="true"><ellipse cx="20" cy="24" rx="14" ry="10" fill="#ffda8a"/><circle cx="12" cy="13" r="5.5" fill="#ffda8a"/><circle cx="28" cy="13" r="5.5" fill="#ffda8a"/><circle cx="12" cy="13" r="2.4" fill="#2e1b32"/><circle cx="28" cy="13" r="2.4" fill="#2e1b32"/><path d="M13 25q7 5 14 0" fill="none" stroke="#2e1b32" stroke-width="2" stroke-linecap="round"/></svg>';
const ROW = '<!-- ' + M + ' (tools/hide_and_seek.js) -->\n<div class="dz" id="dz-seek-row"><section class="dz-card" id="dz-seek" aria-labelledby="dz-seek-h"><div class="dz-head"><h2 id="dz-seek-h">' + FROG + 'Family hide and seek</h2></div>\n'
  + '    <div class="dz-row"><div class="dz-board" aria-hidden="true">' + FROG + '<b>A game for the kids</b></div>\n'
  + '      <div class="dz-copy"><p class="q">One relative is hiding. Ask yes or no questions to find them.</p></div><a class="dz-go" href="hide-and-seek.html">Play the game</a></div></section></div>\n<!-- /' + M + ' -->\n';
let disc = rd('discoveries.html');
if (disc.includes('<!-- ' + M)) disc = disc.replace(new RegExp('<!-- ' + M + '[\\s\\S]*?<!-- /' + M + ' -->\\n'), () => ROW);
else { const a = '<!-- /DISC-BLOCKS-19DEC -->\n'; if (disc.split(a).length !== 2) die('discoveries.html: run discoveries_blocks_19dec.py first'); disc = disc.replace(a, () => a + ROW); }

/* ---- write or check (the ?v= tags belong to version_tags.py) ---- */
const bare = (s) => s.replace(/((?:src|href)="[^":]+\.(?:js|css))\?v=[^"]*"/g, '$1"');
const drift = [];
for (const [f, s] of [['hide-and-seek-data.js', DATA], ['hide-and-seek.html', page], ['discoveries.html', disc]]) {
  if (has(f) && bare(rd(f)) === bare(s)) continue;
  drift.push(f); if (!CHECK) fs.writeFileSync(path.join(ROOT, f), s);
}
console.log('hide_and_seek: ' + people.length + ' people, ' + Object.keys(pics).length + ' with a picture; ' + (drift.length ? (CHECK ? 'OUT OF DATE: ' : 'wrote ') + drift.join(', ') : 'nothing to change'));
if (todo.length) console.log('hide_and_seek: pictures nobody has described yet (tools/hide_and_seek.json "see"): ' + todo.join('; '));
if (CHECK && drift.length) process.exit(1);
