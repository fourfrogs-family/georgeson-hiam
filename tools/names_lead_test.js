// Short names on the Wheel (31 Dec 2026): no form of a name is an abbreviation or a title on its own.
// Usage: node tools/names_lead_test.js   (from the repo root; reads wheel*.html, no browser needed)
const fs = require('fs'); let bad = 0;
const T = [
  [{ name: 'Ma. Teresa Santos Reyes', given: 'Ma. Teresa', surname: 'Reyes' }, 'Ma. Teresa Santos Reyes|Ma. Teresa Reyes|Teresa Reyes|Ma. Teresa|Teresa', 'Ma. Teresa'],
  [{ name: 'Ma Teresa Reyes', given: 'Ma Teresa', surname: 'Reyes' }, 'Ma Teresa Reyes|Teresa Reyes|Ma Teresa|Teresa', 'Ma Teresa'],
  [{ name: 'Ma. Teresa "Tess" Reyes', given: 'Ma. Teresa', surname: 'Reyes' }, 'Ma. Teresa "Tess" Reyes|Tess Reyes|Ma. Teresa Reyes|Teresa Reyes|Tess|Ma. Teresa|Teresa', 'Ma. Teresa'],
  [{ name: 'Ma. Corazon de la Cruz', given: 'Ma. Corazon', surname: 'de la Cruz' }, 'Ma. Corazon de la Cruz|Corazon de la Cruz|Ma. Corazon|Corazon', 'Ma. Corazon'],
  [{ name: 'Ma. Teresa', given: 'Ma. Teresa', surname: '' }, 'Ma. Teresa|Teresa', 'Ma. Teresa'],
  [{ name: 'Wm. Smith', given: 'Wm.', surname: 'Smith' }, 'Wm. Smith|Smith', 'Wm. Smith'],
  [{ name: 'J. R. Smith', given: 'J. R.', surname: 'Smith' }, 'J. R. Smith|Smith', 'J. R. Smith'],
  [{ name: 'J. Edgar Smith', given: 'J. Edgar', surname: 'Smith' }, 'J. Edgar Smith|Edgar Smith|J. Edgar|Edgar', 'J. Edgar'],
  [{ name: 'Sir John Percy Harris', given: 'John', surname: 'Harris' }, 'Sir John Percy Harris|Sir John Harris|John Harris|Sir John|John', 'John'],
  [{ name: 'Col. Joab Hoisington', given: 'Joab', surname: 'Hoisington' }, 'Joab Hoisington|Joab', 'Joab'],
  [{ name: 'Ma Long', given: 'Long', surname: 'Ma' }, null, 'Long'],
  [{ name: 'Maria Clara Santos', given: 'Maria Clara', surname: 'Santos' }, 'Maria Clara Santos|Maria Santos|Maria', 'Maria'],
  [{ name: 'Margaret Ann "Peggy" Berg', given: 'Margaret Ann', surname: 'Berg' }, 'Margaret Ann "Peggy" Berg|Peggy Berg|Margaret Ann Berg|Margaret Berg|Peggy|Margaret', 'Margaret'],
];
for (const f of fs.readdirSync('.').filter((x) => /^wheel.*\.html$/.test(x))) {
  const s = fs.readFileSync(f, 'utf8'); if (!s.includes('KNOWN-AS-30DEC')) continue;
  const N = new Function(s.slice(s.indexOf('const FF_TITLE'), s.indexOf('// a = the slice')) + ';return { ffNameChoices, ffCalled, ffLeads };')();
  const say = (x) => { bad++; console.log('FAIL', f, x); };
  T.forEach(([p, want, call]) => { const got = N.ffNameChoices(p).join('|').replace(/\u00A0/g, ' '), c = N.ffCalled(p).replace(/\u00A0/g, ' ');
    if (want !== null && got !== want) say(`${p.name}: ${got}`); if (c !== call) say(`${p.name} is called ${c}`); });
  const m = s.match(/const ANCESTORS = (\{.*\});?\n/), all = m ? Object.values(JSON.parse(m[1])).filter((p) => !p.private) : [];
  all.forEach((p) => N.ffNameChoices(p).concat(N.ffCalled(p)).forEach((c) => { if (N.ffLeads(c) && p.name !== c) say(`${p.name} can shrink to ${c}`); }));
  console.log(f, all.length, 'people checked');
}
process.exit(bad ? 1 : 0);
