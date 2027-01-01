#!/usr/bin/env python3
"""Finding a person whose name is not in Latin letters, when tagging a photo, answering a Family Mystery or adding a date (1 Jan 2027).
The name finders kept only a-z, so a Tamil or Japanese name was never found, and two such names typed one after the other counted as one.
  - letters and marks of every script stay; accents on Latin letters still never matter, and "Jorgen" now finds "Jørgen";
  - Chinese, Japanese and Korean names are often written with no space, so a given name is found inside the whole name, and one character is enough;
  - a click letter (ǃNaruseb) may be left out, as people type it; Enter that only confirms a word being composed on a keyboard picks nobody.
python3 -I tools/names_scripts_01jan.py [--check]
Same file in every archive. Edits tools/photo_tags/photo-tags.js (and its copy), mysteries-page.js and add-date.html. Stops if a line it needs
is missing. Idempotent. Run version_tags.py after it. Test: node tools/names_find_test.js (names_lead_test.js runs it too)."""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
MARK = 'NAMES-SCRIPTS-01JAN'
BASE = r"""  // NAMES-SCRIPTS-01JAN: every script keeps its letters and marks (the vowel signs in கமலா, the dots that turn か into が)
  var NM_ODD = { 'ø': 'o', 'æ': 'ae', 'œ': 'oe', 'ß': 'ss', 'ł': 'l', 'đ': 'd', 'ð': 'd', 'þ': 'th', 'ı': 'i' };
  var NM_CJK = /^[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}]/u;   // often written with no space between the names
  function nmIn(w, x) { var i = x.indexOf(w); return i === 0 || (i > 0 && NM_CJK.test(w)); }
"""
FOLD = r"""String(t == null ? '' : t).toLowerCase().replace(/[øæœßłđðþı]/g, function (c) { return NM_ODD[c]; }).normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').replace(/[\u200c\u200d]/g, '').replace(/[\u01c0-\u01c3\u02b0-\u02ff]/g, ' ').replace(/[^\p{L}\p{M}\p{N}]+/gu, ' ')"""
IME = "if (e.isComposing || e.keyCode === 229) { e.stopPropagation(); return; }   // still composing a word\n"
FINDER = [
    (r"""  function nmNorm(t) { return String(t == null ? '' : t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9'\s-]/g, ' ').replace(/[-']/g, ' '); }""" + "\n",
     BASE + "  function nmNorm(t) { return " + FOLD + "; }\n  function nmLong(w) { return w.replace(/\\p{M}/gu, '').length >= 5; }   // long enough to forgive one wrong letter\n"
     "  function nmWhole(a) { return a.length > 1 && a.every(function (w) { return NM_CJK.test(w); }) ? a.concat(a.join('')) : a; }   // 山田 花子 typed as 山田花子\n"),
    ("    return { own: own, other: other,", "    return { own: nmWhole(own), other: other,"),
    ("nmWords(a).forEach(function (w) { other.push(w);", "nmWhole(nmWords(a)).forEach(function (w) { other.push(w);"),
    ("pre = function (x) { return x.indexOf(w) === 0; };", "pre = function (x) { return nmIn(w, x); };"),
    ("if (w.length >= 5 && k.own", "if (nmLong(w) && k.own"),
    ("(qs[0].length >= 5 && nmNear", "(nmLong(qs[0]) && nmNear"),
]
TAGS = FINDER + [
    ("return ((w[0] || '')[0] + (w.length > 1 ? w[w.length - 1][0] : '')).toUpperCase();",
     "function one(x) { return (String(x || '').match(/^.\\p{M}*/u) || [''])[0]; }   // a letter keeps its vowel sign\n    return (one(w[0]) + (w.length > 1 ? one(w[w.length - 1]) : '')).toUpperCase();"),
    ("    pop.addEventListener('keydown', function (e) {\n", "    pop.addEventListener('keydown', function (e) {\n      " + IME),
]
MYST = FINDER + [
    ("map(function (w) { return w[0]; }).filter(function (c, i, a)", "map(function (w) { return w.match(/^.\\p{M}*/u)[0]; }).filter(function (c, i, a)"),
    ("var q = norm(inp.value.trim()); act = -1;\n", "var q = norm(inp.value.trim()), few = q.length < 2 && !NM_CJK.test(q); act = -1;   // 林 is a whole name\n"),
    ("hit = q.length < 2 ? [] :", "hit = few ? [] :"),
    ("(q.length >= 2 ? '<li role", "(!few ? '<li role"),
    ("list.hidden = q.length < 2; inp", "list.hidden = few; inp"),
    ("live.textContent = q.length < 2 ? '' :", "live.textContent = few ? '' :"),
    ("    inp.addEventListener('keydown', function (e) {\n      var n = $$('li', list)", "    inp.addEventListener('keydown', function (e) {\n      " + IME + "      var n = $$('li', list)"),
    ("      inp.addEventListener('keydown', function (e) {\n        var n = $$('li', ul)", "      inp.addEventListener('keydown', function (e) {\n        " + IME + "        var n = $$('li', ul)"),
]
DATE = [
    (r"""  function norm(t) { return String(t || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ø/g, 'o').replace(/æ/g, 'ae').replace(/ß/g, 'ss').replace(/[^a-z0-9]+/g, ' ').trim(); }""" + "\n",
     BASE + "  function norm(t) { return " + FOLD + ".trim(); }\n"),
    ("return tokens.some(function (t) { return t.indexOf(w) === 0; }); }); }",
     "return tokens.some(function (t) { return nmIn(w, t); }) || (NM_CJK.test(w) && tokens.join('').indexOf(w) >= 0); }); }"),
    ("if (norm(raw).length < 2) {", "if (norm(raw).length < 2 && !NM_CJK.test(norm(raw))) {"),
    ("if (norm(whereIn.value).length < 3 || placePick)", "if ((norm(whereIn.value).length < 3 && !NM_CJK.test(norm(whereIn.value))) || placePick)"),
    ("  who.addEventListener('keydown', function (e) {\n", "  who.addEventListener('keydown', function (e) {\n    " + IME),
]
out, bad = {}, []
for f, edits in (('tools/photo_tags/photo-tags.js', TAGS), ('mysteries-page.js', MYST), ('add-date.html', DATE)):
    s = open(f, encoding='utf-8').read()
    if MARK not in s:
        for a, b in edits:
            if s.count(a) != 1:
                bad.append(f'{f}: found {s.count(a)} of {a.strip()[:70]!r}')
            s = s.replace(a, b)
        out[f] = s
    if f.endswith('photo-tags.js') and open('photo-tags.js', encoding='utf-8').read() != s:
        out['photo-tags.js'] = s
if bad:
    sys.exit('not recognised, nothing written: ' + '; '.join(bad))
if not CHECK:
    for f, s in out.items():
        open(f, 'w', encoding='utf-8').write(s)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(out) or 'nothing'))
sys.exit(1 if CHECK and out else 0)
