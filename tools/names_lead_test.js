// Short names on the Wheel (31 Dec 2026): no form of a name is an abbreviation or a title on its own,
// Jr., Sr., II and III stay with the surname, with no stray comma, and no family name is drawn twice.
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
  [{ name: 'Isaac Boardman Jr.', given: 'Isaac', surname: 'Boardman' }, 'Isaac Boardman Jr.|Isaac Boardman|Isaac', 'Isaac'],
  [{ name: 'Juan Santos Reyes, Jr.', given: 'Juan', surname: 'Reyes' }, 'Juan Santos Reyes Jr.|Juan Reyes Jr.|Juan Santos Reyes|Juan Reyes|Juan', 'Juan'],
  [{ name: 'Juan Reyes, Jr.', given: 'Juan', surname: 'Reyes, Jr.' }, 'Juan Reyes Jr.|Juan Reyes|Juan', 'Juan'],
  [{ name: 'Leonard Burt "Bud" Harris Sr', given: 'Leonard', surname: 'Harris' }, 'Leonard Burt "Bud" Harris Sr|Bud Harris Sr|Leonard Burt Harris Sr|Leonard Harris Sr|Bud Harris|Leonard Burt Harris|Leonard Harris|Bud|Leonard', 'Leonard'],
  [{ name: 'John Hoisington (III)', given: 'John', surname: 'Hoisington' }, 'John Hoisington (III)|John Hoisington III|John Hoisington|John', 'John'],
  [{ name: 'Ma. Teresa Reyes III', given: 'Ma. Teresa', surname: 'Reyes' }, 'Ma. Teresa Reyes III|Teresa Reyes III|Ma. Teresa Reyes|Teresa Reyes|Ma. Teresa|Teresa', 'Ma. Teresa'],
  [{ name: 'Maria Clara Santos Reyes', goesBy: 'Maria Clara Reyes', given: 'Maria Clara', surname: 'Reyes' }, 'Maria Clara Reyes|Maria Clara', 'Maria Clara'],
  [{ name: 'Ma. Teresa Santos Reyes', goesBy: 'Ma. Teresa Reyes', given: 'Ma. Teresa', surname: 'Reyes' }, 'Ma. Teresa Reyes|Ma. Teresa', 'Ma. Teresa'],
  [{ name: 'Maria Clara Reyes', goesBy: 'Maria Clara', given: 'Maria Clara', surname: 'Reyes' }, 'Maria Clara|Maria Clara', 'Maria Clara'],   // on one line, or on two
  [{ name: 'Constance Michele Harris', goesBy: 'Michele D. Harris', given: 'Michele', surname: 'Harris' }, 'Michele D. Harris|Michele Harris|Michele', 'Michele'],
  [{ name: 'Juan Jr.', given: 'Juan', surname: '' }, 'Juan Jr.|Juan', 'Juan'],
  [{ name: 'Ma Long', given: 'Long', surname: 'Ma' }, 'Ma Long|Long', 'Long'],
  [{ name: 'Yamada Hanako', given: 'Hanako', surname: 'Yamada' }, 'Yamada Hanako|Hanako', 'Hanako'],   // the family name written first, as recorded
  [{ name: 'Yamada Hanako Jr.', given: 'Hanako', surname: 'Yamada' }, 'Yamada Hanako Jr.|Yamada Hanako|Hanako', 'Hanako'],
  [{ name: 'van der Merwe Johanna', given: 'Johanna', surname: 'van der Merwe' }, 'van der Merwe Johanna|Johanna', 'Johanna'],
  [{ name: '山田花子', given: '花子', surname: '山田' }, '山田花子|花子', '花子'],
  [{ name: 'Hanako Yamada', given: 'Hanako', surname: 'Yamada' }, 'Hanako Yamada|Hanako', 'Hanako'],
  [{ name: 'Thomas Thomas', given: 'Thomas', surname: 'Thomas' }, 'Thomas Thomas|Thomas', 'Thomas'],
  // NAMES-SHORT-01JAN: the name the family chose, or a part the record itself names; never a guess
  [{ name: 'Yamada Hanako', given: '', surname: '' }, 'Yamada Hanako', 'Yamada Hanako'],   // nobody has said which is which
  [{ name: 'ரா. கமலா', given: 'ரா. கமலா', surname: '' }, 'ரா. கமலா|கமலா', 'ரா. கமலா'],
  [{ name: 'ரா. கமலா', given: 'கமலா', surname: 'ரா.' }, 'ரா. கமலா|கமலா', 'கமலா'],
  [{ name: 'R. Kamala', given: '', surname: '' }, 'R. Kamala|Kamala', 'R. Kamala'],
  [{ name: '山田 花', given: '花', surname: '山田' }, '山田 花|花', '花'],
  [{ name: 'Rosina van de Caab', given: 'Rosina', surname: '' }, 'Rosina van de Caab|Rosina', 'Rosina'],
  [{ name: 'Rosina van de Caab', given: 'Rosina', surname: 'van de Caab' }, 'Rosina van de Caab|Rosina', 'Rosina'],
  [{ name: 'Petrus ǃNaruseb', given: 'Petrus', surname: 'ǃNaruseb' }, 'Petrus ǃNaruseb|Petrus', 'Petrus'],
  [{ name: 'María Elena Quispe Huamán', goesBy: 'María Quispe', given: 'María', surname: 'Quispe Huamán' }, 'María Quispe|María', 'María'],
  [{ name: 'María Elena Quispe Huamán', goesBy: 'María Elena Quispe Huamán', given: 'María Elena', surname: 'Quispe Huamán' }, 'María Elena Quispe Huamán|María Elena', 'María Elena'],
  [{ name: 'Yamada Hanako', goesBy: 'Yamada Hanako', given: 'Hanako', surname: 'Yamada' }, 'Yamada Hanako|Hanako', 'Hanako'],
  [{ name: '山田花子', goesBy: '花子', given: '花子', surname: '山田' }, '花子', '花子'],
  [{ name: 'Yamada', given: '', surname: 'Yamada' }, 'Yamada', 'Yamada'],
  [{ name: 'Kelly Ann', given: 'Kelly Ann', surname: 'Kelly' }, 'Kelly Ann|Kelly Kelly|Kelly', 'Kelly'],   // the surname isn't in the name, so both are hers
  [{ name: 'Marian Maria', given: 'Marian', surname: 'Maria' }, 'Marian Maria|Marian', 'Marian'],
  [{ name: 'Maria Clara Santos', given: 'Maria Clara', surname: 'Santos' }, 'Maria Clara Santos|Maria Santos|Maria', 'Maria'],
  [{ name: 'Margaret Ann "Peggy" Berg', given: 'Margaret Ann', surname: 'Berg' }, 'Margaret Ann "Peggy" Berg|Peggy Berg|Margaret Ann Berg|Margaret Berg|Peggy|Margaret', 'Margaret'],
];
for (const f of fs.readdirSync('.').filter((x) => /^wheel.*\.html$/.test(x))) {
  const s = fs.readFileSync(f, 'utf8'); if (!s.includes('KNOWN-AS-30DEC')) continue; const goes = s.includes('GOES-BY-25DEC');   // two share pages have no goes-by code
  const N = new Function(s.slice(s.indexOf('const FF_TITLE'), s.indexOf('// a = the slice')) + ';return { ffNameChoices, ffCalled, ffLeads };')();
  const say = (x) => { bad++; console.log('FAIL', f, x); };
  T.filter(([p]) => goes || !p.goesBy).forEach(([p, want, call]) => { const got = N.ffNameChoices(p).join('|').replace(/\u00A0/g, ' '), c = N.ffCalled(p).replace(/\u00A0/g, ' ');
    if (want !== null && got !== want) say(`${p.name}: ${got}`); if (c !== call) say(`${p.name} is called ${c}`); });
  const m = s.match(/const ANCESTORS = (\{.*\});?\n/), all = m ? Object.values(JSON.parse(m[1])).filter((p) => !p.private) : [];
  all.forEach((p) => N.ffNameChoices(p).concat(N.ffCalled(p)).forEach((c) => { if (N.ffLeads(c) && p.name !== c) say(`${p.name} can shrink to ${c}`); }));
  console.log(f, all.length, 'people checked');
}
try { console.log(require('child_process').execFileSync('node', [require('path').join(__dirname, 'names_find_test.js')], { encoding: 'utf8' }).trim()); } catch (e) { bad++; console.log((e.stdout || String(e)).trim()); }   // finding a person by name
process.exit(bad ? 1 : 0);
