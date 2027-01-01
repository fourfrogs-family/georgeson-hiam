// Finding a person by name in every script (1 Jan 2027), in photo tagging, Family Mysteries and Add a date. Made-up names.
//   node tools/names_find_test.js                 from the repo root; no browser needed
//   node tools/names_find_test.js --old <folder>  today's people: everyone an older copy found is found at least as well
// It runs the pages' own code, not a copy.
const fs = require('fs'), path = require('path'); let bad = 0;
const ok = (w, x) => { if (!x) { bad++; console.log('FAIL', w); } };
const cut = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw new Error('not found: ' + a); return s.slice(i, j); };
const score = (f) => { const s = fs.readFileSync(f, 'utf8'); return new Function(cut(s, '  var FF_NICK', '    return s;\n  }') + '    return s;\n  }\nreturn nameScore;')(); };
const date = (f) => { const s = fs.readFileSync(f, 'utf8'), i = s.indexOf('  // NAMES-SCRIPTS-01JAN'), a = i < 0 ? '  function norm(t)' : '  // NAMES-SCRIPTS-01JAN';
  return new Function(cut(s, a, '\n  // ---- People on the family wheel') + '\nreturn { norm: norm, has: function (q, n, o) { q = norm(q).split(" ").filter(Boolean); return q.length ? +has(norm(n).split(" ").concat(norm(o || "").split(" ")), q) : 0; } };')(); };
const old = process.argv[2] === '--old' ? process.argv[3] : '';
if (old) {
  global.window = {}; eval(fs.readFileSync('photo-tags-data.js', 'utf8')); const P = window.FF_TAGS.P, Q = new Set();
  P.forEach((p) => { [p[1]].concat(p[6] || []).forEach((n) => { Q.add(n); n.split(/\s+/).forEach((w) => { for (let i = 1; i <= w.length; i++) Q.add(w.slice(0, i)); if (w.length > 5) Q.add(w.slice(0, 2) + w.slice(3)); }); }); });
  for (const f of ['photo-tags.js', 'mysteries-page.js', 'add-date.html']) {
    const d = f.endsWith('.html'), A = d ? date(path.join(old, f)).has : score(path.join(old, f)), B = d ? date(f).has : score(f); let lost = 0, half = 0, more = new Set();
    // the older copy broke a word at ø or æ, so "rgensdatter" found Jørgensdatter: count that apart, by asking it again with the letter written out
    const X = { 'ø': 'o', 'æ': 'ae', 'Ø': 'O', 'Æ': 'Ae', 'ß': 'ss' }, x = (t) => t.replace(/[øæØÆß]/g, (c) => X[c]), has = (F, q, p) => F(q, p[0], d ? p[1].join(' ') : p[1]);
    for (const q of Q) for (const p of P) { const o = (p[6] || []), a = A(q, p[1], d ? o.join(' ') : o), b = B(q, p[1], d ? o.join(' ') : o); if (b < a) { if (has(A, x(q), [x(p[1]), o.map(x)]) <= b) { half++; continue; } lost++; if (lost < 6) console.log('  lost', f, JSON.stringify(q), p[0], a, b); } else if (b > a) more.add(q); }
    console.log(`${f}: ${Q.size} typed words and names, ${P.length} people, ${lost} found less well, ${half} no longer found by half a word, ${more.size} found better${more.size ? ' (' + [...more].slice(0, 8).join(', ') + ')' : ''}`); if (lost) bad++;
  }
} else {
  const T = [   // typed, recorded, other names, found?
    ['山田花子', '山田花子', '', 1], ['花子', '山田花子', '', 1], ['山田 花子', '山田花子', '', 1], ['山田花子', '山田 花子', '', 1], ['林', '林 花', '', 1], ['次郎', '山田花子', '', 0], ['かくじ', 'がくじ はなこ', '', 0],
    ['がくじ'.normalize('NFD'), 'がくじ はなこ', '', 1], ['민수', '김민수', '', 1], ['Hanako', '山田花子', 'Hanako Yamada', 1],
    ['கமலா', 'ரா. கமலா', '', 1], ['ரா. கமலா', 'ரா. கமலா', '', 1], ['கம', 'கமலா சுப்பிரமணியம்', '', 1], ['ராமன்', 'கமலா சுப்பிரமணியம்', '', 0], ['கமலி', 'கமலா சுப்பிரமணியம்', '', 0],
    ['Naruseb', 'Petrus ǃNaruseb', '', 1], ['ǃNaruseb', 'Petrus ǃNaruseb', '', 1], ['!Naruseb', 'Petrus ǃNaruseb', '', 1], ['Huaman', 'María Elena Quispe Huamán', '', 1], ['Jorgen', 'Jørgen Dvořák', '', 1], ['Jørgen Dvorak', 'Jørgen Dvořák', '', 1],
    ["O'Brien", 'Mary O’Brien', '', 1], ['Smith', 'Mary-Ann Berg', '', 0], ['ann', 'Mary-Ann Berg', '', 1], ['hanako', 'Yamada Hanako', '', 1], ['lie', 'Charlie Berg', '', 0]];
  for (const f of ['photo-tags.js', 'mysteries-page.js', 'add-date.html']) { const d = f.endsWith('.html'), F = d ? date(f) : score(f);
    T.forEach(([q, n, o, want]) => { const got = d ? F.has(q, n, o) : F(q, n, o ? [o] : []); ok(`${f}: ${q} for ${n} is ${got}`, !!got === !!want); });
    if (d) ok('two Tamil names typed one after the other are two people', F.norm('கமலா') !== F.norm('ராமன்') && F.norm('花子') !== ''); }
  console.log(bad ? bad + ' failed' : 'finding names in every script: all good');
}
process.exit(bad ? 1 : 0);
