#!/usr/bin/env python3
"""The Collection viewer and Solve a mystery after Halley's notes of 2 Jan 2027. Same tool in all three archives.

  1. Highlight marks the part of the record it is shown for, on the picture and in Read the text, never people's names
     ("instead of the people for this story, it should be the part of the story that is relevant to the carousel").
     The passages are in tools/record_passages.json (tools/highlight_boxes_25dec.py builds them).
  2. People in this record: left to right, wrapping on a phone, each with who they are in the record instead of a
     birth or death year ("should these be listed left to right instead of up to down? why are we listing death date?").
     Ties come from the dated family events the page already has, plus record-kin-data.js: parent and child pairs from
     the Wheel where neither person is marked probable or a theory. Nobody private is in it; nothing is guessed.
     A part named in record_passages.json ("who") wins. With no tie known, the name stands alone.

Re-run after papers_daily_15dec.py, viewer_fix_19dec.py, viewer_footer_25dec.py or a Wheel data change, then
version_tags.py last.   [--check]"""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
changed = []


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def put(p, t):
    if os.path.isfile(p) and rd(p) == t:
        return
    changed.append(p)
    if not CHECK:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(t)


# parents the Wheel shows without a doubt mark, for the people the Collection knows
w, d = rd('wheel.html'), rd('discoveries-data.js')
dec = json.JSONDecoder()
A = dec.raw_decode(w, w.index('{', w.index('const ANCESTORS')))[0]
known = {p['id'] for p in dec.raw_decode(d, d.index('[', d.index('DISCOVERY_PEOPLE')))[0]}
sure = {n: a for n, a in A.items() if not a.get('private') and a.get('pid') in known and a.get('uncertainty') in (None, '', 'Proven')}
kin = {}
for n, a in sure.items():
    up = [sure[k]['pid'] for k in (str(int(n) * 2), str(int(n) * 2 + 1)) if k in sure]
    if up:
        kin[a['pid']] = up
put('record-kin-data.js', '/* Parents by person, for "People in this record". Built by tools/record_passages_2jan.py. Do not edit by hand. */\n'
    'window.FF_KIN = ' + json.dumps(kin, separators=(',', ':'), sort_keys=True) + ';\n')

FUNC = {   # whole functions, by their first words: (start, end before, new)
 'discoveries.html': [
  ("  function pdNames(x) {", "  function pdMark(root, names) {", ""),
  ("  function pdMark(root, names) {", "  /* the paper: Front page,",
   "  function pdKey(x) { return x.img ? x.img : 'head:' + (x.head0 || x.head || ''); }   // RECORD-PASSAGES-2JAN\n"
   "  function pdMark(root, key) { if (window.FFPassages) FFPassages.mark(root, pd.hl ? FFPassages.quotes(key) : []); }   // the passage this record is shown for, never people's names\n"
   "  function pdWords(key) { return !!(window.FFPassages && FFPassages.quotes(key).length); }\n"),
  ("  function pcYears(p) {", "  function pcWord(p, f, m, n) {", ""),
  ("  function pcTie(p, ids) {", "  function pcForms(p) {",
   "  var PC_KIN = window.FF_KIN || {}, PC_KIDS = {};   // RECORD-PASSAGES-2JAN\n"
   "  Object.keys(PC_KIN).forEach(function (c) { PC_KIN[c].forEach(function (q) { if (PC_P[c] && PC_P[q]) { var L = PC_PAR[c] = PC_PAR[c] || []; if (L.indexOf(q) < 0) L.push(q); } }); });\n"
   "  Object.keys(PC_PAR).forEach(function (c) { PC_PAR[c].forEach(function (q) { (PC_KIDS[q] = PC_KIDS[q] || []).push(c); }); });\n"
   "  function pcFirst(id) { return String(PC_P[id].f || PC_P[id].n).replace(/[\"(].*$/, '').trim().split(' ')[0]; }\n"
   "  function pcTie(p, ids, part) {   // who this person is in the record: their part in it, else a tie to someone else here, else their parents, spouse or child\n"
   "    if (part) return esc(part);\n"
   "    var wed = pcOf(p, 'wed'), kids = PC_KIDS[p.id] || [], par = PC_PAR[p.id] || [], here = function (L) { return L.filter(function (q) { return q !== p.id && ids.indexOf(q) >= 0; }); };\n"
   "    var and = function (a) { return a.map(function (q) { return pcLink(q); }).join(' and '); }, of = function (a, word) {   // \"Robert\u2019s daughter\"; the full name when two people here share the first one\n"
   "      var two = a.some(function (q) { return ids.some(function (z) { return z !== q && pcFirst(z) === pcFirst(q); }); });\n"
   "      return two ? word + ' of ' + a.map(function (q) { return esc(PC_P[q].n); }).join(' and ') : esc(a.map(pcFirst).join(' and ')) + '\\u2019s ' + word;\n"
   "    };\n"
   "    var P = here(par), W = here(wed), K = here(kids);\n"
   "    if (P.length) return of(P.slice(0, 2), pcWord(p, 'daughter', 'son', 'child'));\n"
   "    if (W.length) return of(W.slice(0, 1), pcWord(p, 'wife', 'husband', 'spouse'));\n"
   "    if (K.length) return of(K.slice(0, 1), pcWord(p, 'mother', 'father', 'parent'));\n"
   "    if (par.length) return pcWord(p, 'daughter', 'son', 'child') + ' of ' + and(par.slice(0, 2));\n"
   "    if (wed.length) return pcWord(p, 'wife', 'husband', 'spouse') + ' of ' + pcLink(wed[0]);\n"
   "    if (kids.length) return pcWord(p, 'mother', 'father', 'parent') + ' of ' + pcLink(kids[0]);\n"
   "    return '';\n"
   "  }\n"),
  ("  function vfMark(root, names) {", "  var vfShowBase = showInViewer;", ""),
 ]}
EDITS = {
 'discoveries.html': [
  (", names: pdNames(x), art: ''", ", key: pdKey(x), art: ''"),
  ("if (pd.hl && !pdHeld(d.x)) pdMark(VART, d.names);", "if (!pdHeld(d.x)) pdMark(VART, d.key);"),
  ("  function pdCanMark() {   // names can be marked on a scan on show, in typed text, or in the article's own words; never on a summary or on a scan that needs a sign-in",
   "  function pdCanMark() {   // a passage can be marked on a scan on show, in typed text, or in the article's own words; never on a summary or on a scan that needs a sign-in"),
  ("words = (d.tx && !d.tx.none) || (d.art && !pdHeld(d.x));", "words = pdWords(d.key) && ((d.tx && !d.tx.none) || (d.art && !pdHeld(d.x)));"),
  ("d.names = pdNames({ who: d.pp || [] }); d.hlx = !!(d.bx.length || d.tx); }", "d.key = d.f; d.hlx = !!(d.bx.length || (d.tx && pdWords(d.key))); }"),
  ("if (viewer.open === 'read' && pd.hl) pdMark(document.getElementById('v-tx'), d.names);", "if (viewer.open === 'read') pdMark(document.getElementById('v-tx'), d.key);"),
  ("d.hlx = !!d.bx.length;   // VIEWER-FOOTER-25DEC (Halley: highlight the names in the image, not the caption): only scans with marked names",
   "d.hlx = !!(d.bx.length || (d.tx && pdWords(d.f)));   // RECORD-PASSAGES-2JAN: only records with a passage to mark"),
  ("the caption is never marked; names are marked on the scan itself", "the caption is never marked; the passage is marked on the scan and in its text"),
  ("background: rgba(250, 214, 46, .45); mix-blend-mode: multiply; border-radius: 2px; box-shadow: 0 0 0 2px rgba(250, 214, 46, .45); }", "background: rgba(250, 214, 46, .5); mix-blend-mode: multiply; }   /* no edge: lines of one passage meet */"),
  ("var p = PC_P[id], bits = [pcYears(p), pcTie(p, ids)].filter(Boolean).join(', ');", "var p = PC_P[id], bits = pcTie(p, ids, part[id]);"),
  ("  function pcCaption(d) {\n", "  function pcCaption(d) {\n    var ps = window.FFPassages && FFPassages.passage(d.np ? d.key : d.f), part = ps && ps.who || {};\n"),
  ("#v-caption .pc-who > span:not(.pc-h) { display: block; margin: 0; padding: 4px 0;", "#v-caption .pc-who { display: flex; flex-wrap: wrap; column-gap: 26px; }   /* RECORD-PASSAGES-2JAN: left to right */\n#v-caption .pc-who > .pc-h { flex: 0 0 100%; }\n#v-caption .pc-who > span:not(.pc-h) { display: block; margin: 0; padding: 4px 0;"),
  ("position: absolute; pointer-events: none; z-index: 2; }", "position: absolute; pointer-events: none; z-index: 2; mix-blend-mode: multiply; }"),
  ("  function arView(x) { ", "  var arTexts = null;   // RECORD-PASSAGES-2JAN: a record opened from Family records has the same typed text as in its story\n"
   "  function arTx(f) { if (!arTexts) { arTexts = {}; (window.DISCOVERY_STORIES || []).forEach(function (s) { (Array.isArray(s.f) ? s.f : []).forEach(function (q) { if (q.tx && !s.off) arTexts[pdBase(q.f)] = q.tx; }); }); } return arTexts[pdBase(f)]; }\n"
   "  function arView(x) { "),
  ("sx: x.sx, tx: x.tx, maybe: x.maybe", "sx: x.sx, tx: x.tx || arTx(x.f), maybe: x.maybe"),
 ],
 'mysteries-page.js': [
  ("    panel.hidden = !V.open; panel.innerHTML = h; panel.scrollTop = 0;", "    panel.hidden = !V.open; panel.innerHTML = h; panel.scrollTop = 0; markText();"),
  ("  function placeMarks() {\n", "  function markText() { var d = V.list[V.pos]; if (window.FFPassages && d) FFPassages.mark($('#v-tx'), HL && V.open === 'read' ? FFPassages.quotes(d.f) : []); }   // RECORD-PASSAGES-2JAN: the same passage in the typed text\n  function placeMarks() {\n"),
  ("HL = !HL; this.setAttribute('aria-pressed', String(HL)); placeMarks(); });", "HL = !HL; this.setAttribute('aria-pressed', String(HL)); placeMarks(); markText(); });"),
 ],
 'mysteries-page.css': [
  ("position: absolute; pointer-events: none; z-index: 2; }", "position: absolute; pointer-events: none; z-index: 2; mix-blend-mode: multiply; }"),
  ("rgba(250, 214, 46, .45); mix-blend-mode: multiply; border-radius: 2px; box-shadow: 0 0 0 2px rgba(250, 214, 46, .45); }", "rgba(250, 214, 46, .5); mix-blend-mode: multiply; }   /* no edge: lines of one passage meet */"),
 ]}
TAG = '<script src="record-kin-data.js"></script>'
for p in ('discoveries.html', 'mysteries-page.js', 'mysteries-page.css'):
    if not os.path.isfile(p):
        continue
    t = rd(p)
    for a, z, new in FUNC.get(p, []):
        if new and new in t:
            continue
        if a not in t:
            if new:
                sys.exit('%s: cannot find %r' % (p, a))
            continue
        i = t.index(a)
        t = t[:i] + new + t[t.index(z, i):]
    for a, b in EDITS[p]:
        if b in t:
            continue
        if t.count(a) != 1:
            sys.exit('%s: %d of %r' % (p, t.count(a), a[:90]))
        t = t.replace(a, b)
    if p == 'discoveries.html':
        if 'src="record-kin-data.js' not in t:
            m = re.search(r'<script src="ff-highlight-boxes\.js[^"]*"></script>', t)
            t = t[:m.end()] + TAG + t[m.end():]
    put(p, t)
print('%d people with parents; %s' % (len(kin), ('would change: ' if CHECK else 'changed: ') + ', '.join(changed) if changed else 'already up to date'))
sys.exit(bool(changed) and CHECK)
