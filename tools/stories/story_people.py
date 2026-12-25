#!/usr/bin/env python3
"""Make every Bookshelf story stand on its own (Halley, 13 Dec 2026).

A story opened through "Surprise me" lands cold, so the open book now shows:
  * the names in the story text linked to each person's Wheel card (first mention only);
  * "People in this story": each person's name (linked), years, and one neutral tie: spouse or
    parents, picked to connect them to the others in the story where it can be. Never a tie to
    the viewer ("Clint's great-grandmother"), because we don't know who is reading;
  * "Back then": a short piece of history with its source, when the story has one
    (tools/stories/story_context.json, keyed by story title; Research Desk checks each one first).

The same file is used in all three archives (harris-ledford-archive, georgeson-hiam,
mustermann-vandersample): change all three together.

  python3 tools/stories/story_people.py           patch discoveries.html, the build script and discoveries-data.js
  python3 tools/stories/story_people.py --check   exit 1 if anything is out of date
  add --page to touch only discoveries.html (its name-linking script)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, 'discoveries.html')
DATA = os.path.join(ROOT, 'discoveries-data.js')
BUILD = os.path.join(ROOT, 'tools', 'build_discoveries.py')
CTX = os.path.join(ROOT, 'tools', 'stories', 'story_context.json')
# Other ways a person is written ("John Yorkson" for Johan Frederik Georgsen) and proper nouns with no Wheel card
# (people not on the Wheel, events, homes) that story text should still link. Sitewide QC, 19 Dec 2026.
NAMES = os.path.join(ROOT, 'tools', 'stories', 'name_links.json')

CSS_ANCHOR = '.openbook .pic .pfoot { text-align:center; }\n'
CSS = '''/*STORY-PEOPLE-CSS*/
.openbook .page p a.who { color:inherit; text-decoration:underline; text-decoration-color:var(--c, #4a4250); text-decoration-thickness:1.5px; text-underline-offset:2px; }
.openbook .whois, .openbook .backthen { margin:12px 0 0; padding-top:10px; border-top:1px solid rgba(42,26,44,.14); }
.openbook .whois h4, .openbook .backthen h4 { margin:0 0 4px; font:600 11px/1.4 Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:#4a4250; }
.openbook .whois ul { list-style:none; margin:0; padding:0; }
.openbook .whois li { margin:0 0 3px; font:400 14px/1.45 Inter,sans-serif; }
.openbook .whois li a { font-weight:600; }
.openbook .whois li span { color:#4a4250; }
.openbook .backthen p { margin:0 0 4px; font-size:15px; line-height:1.5; }
.openbook .backthen .src { font:400 13px/1.45 Inter,sans-serif; color:#4a4250; }
/*STORY-PEOPLE-CSS-END*/
'''

JS_ANCHOR = '  function openBook(i, quiet) {\n'
JS = r'''  /*STORY-PEOPLE-JS: names link to the Wheel, "People in this story", "Back then" (tools/stories/story_people.py) */
  var SP_BY = {}, SP_PAR = {};
  PEOPLE.forEach(function (p) { SP_BY[p.id] = p; });
  var SP_AKA = /*NAME-ALIASES*/{}/*NAME-ALIASES-END*/, SP_LINKS = /*NAME-LINKS*/[]/*NAME-LINKS-END*/, SP_PLACE_ALL = /*PLACE-ALL*/{}/*PLACE-ALL-END*/, SP_PLACE_IDS = /*PLACE-IDS*/{}/*PLACE-IDS-END*/, SP_PLAIN = /*NAME-PLAIN*/[]/*NAME-PLAIN-END*/;
  PEOPLE.forEach(function (p) { (p.ev || []).forEach(function (e) { if (e[1] === 'child' && SP_BY[e[4]]) (SP_PAR[e[4]] = SP_PAR[e[4]] || []).push(p.id); }); });
  function spOf(p, kind) { var o = []; (p.ev || []).forEach(function (e) { if (e[1] === kind && SP_BY[e[4]] && o.indexOf(e[4]) < 0) o.push(e[4]); }); return o; }
  function spYears(p) {
    var b = p.b && p.b.y, d = p.d && p.d.y, ab = function (q) { return q && q.q === 'c' ? 'about ' : ''; };
    if (b && d) return ab(p.b) + b + '–' + ab(p.d) + d;
    if (b) return 'born ' + ab(p.b) + b;
    if (d) return 'died ' + ab(p.d) + d;
    return '';
  }
  function spLink(id) { var p = SP_BY[id]; return '<a href="wheel.html?person=' + esc(id) + '">' + esc(p.n) + '</a>'; }
  function spWord(p, f, m, n) { return p.s === 'F' ? f : p.s === 'M' ? m : n; }
  function spAnd(ids) { return ids.map(spLink).join(' and '); }
  function spTie(p, ids) {   // one neutral tie: to someone else in the story if possible, else parents, else spouse
    var wed = spOf(p, 'wed'), kids = spOf(p, 'child'), par = SP_PAR[p.id] || [];
    var others = ids.filter(function (q) { return q !== p.id; });
    var inPar = par.filter(function (q) { return others.indexOf(q) >= 0; });
    if (inPar.length) return spWord(p, 'daughter', 'son', 'child') + ' of ' + spAnd(inPar);
    for (var k = 0; k < others.length; k++) {
      if (wed.indexOf(others[k]) >= 0) return spWord(p, 'wife', 'husband', 'spouse') + ' of ' + spLink(others[k]);
      if (kids.indexOf(others[k]) >= 0) return spWord(p, 'mother', 'father', 'parent') + ' of ' + spLink(others[k]);
    }
    if (par.length) return spWord(p, 'daughter', 'son', 'child') + ' of ' + spAnd(par.slice(0, 2));
    if (wed.length) return spWord(p, 'wife', 'husband', 'spouse') + ' of ' + spLink(wed[0]);
    if (kids.length) return spWord(p, 'mother', 'father', 'parent') + ' of ' + spLink(kids[0]);
    return '';
  }
  function spLast(p) { var w = String(p.n).replace(/\s*["(][^")]+[")]\s*/g, ' ').trim().split(/\s+/).filter(function (x) { return !/^(Jr\.?|Sr\.?|I{1,3})$/.test(x); }); return w[w.length - 1]; }
  function spSurnames(p) {   // every surname this person may be written with: their own, a bracketed variant, a husband's
    var n = String(p.n), out = [spLast(p)], alt = n.match(/\(([A-Z][^()\s?]+)\)\s*$/);   // "Tore Jørgensen Lie (Lee)" 
    if (alt) out.push(alt[1]);
    if (p.s === 'F') spMates(p).forEach(function (q) { out.push(spLast(SP_BY[q])); var a = String(SP_BY[q].n).match(/\(([A-Z][^()\s?]+)\)\s*$/); if (a) out.push(a[1]); });
    return out.filter(function (x, k) { return x && out.indexOf(x) === k; });
  }
  function spMates(p) {   // spouses, and the other parent of any child (some couples have no wedding entry)
    var o = spOf(p, 'wed');
    spOf(p, 'child').forEach(function (c) { (SP_PAR[c] || []).forEach(function (q) { if (q !== p.id && o.indexOf(q) < 0) o.push(q); }); });
    return o;
  }
  function spForms(p) {   // ways the story text may write this person's name, longest first
    var n = String(p.n), out = (SP_AKA[p.id] || []).slice(), nick = n.match(/["(]([^")]+)[")]/), plain = n.replace(/\s*["(][^")]+[")]\s*/g, ' ').replace(/\s+/g, ' ').trim();
    var w = plain.split(' ').filter(function (x, k, a) { return !(k === a.length - 1 && /^(Jr\.?|Sr\.?)$/.test(x)); }), last = w[w.length - 1];
    out.push(n, plain);
    if (nick) out.push(nick[1] + ' ' + last);
    if (w.length > 2) { out.push(w[0] + ' ' + last); out.push(w[w.length - 2] + ' ' + last); out.push(w.slice(0, -1).join(' ')); }
    // married names (sitewide QC 19 Dec: "Margaret Hoisington" linked only "Margaret"): a wife may be written with her husband's surname
    spSurnames(p).forEach(function (hl) {
      if (hl === last) return;
      if (w.length > 2) out.push(w.slice(0, -1).join(' ') + ' ' + hl);
      out.push(w[0] + ' ' + hl); if (nick) out.push(nick[1] + ' ' + hl);
    });
    // single names last ("Lucy", "Bud", "Lizzie"): used only when no one else in the story shares them
    if (nick) out.push(nick[1]);
    w.slice(0, -1).forEach(function (g) { if (/^[A-Z\u00C0-\u024F][a-z\u00C0-\u024F]{2,}$/.test(g)) out.push(g); });
    return out.filter(function (f, k) { return f && out.indexOf(f) === k; });
  }
  function spFull(p) { return String(p.n).replace(/\s*["(][^")]+[")]\s*/g, ' ').replace(/\s+/g, ' ').trim(); }
  function spOwn(map, f, id, full) {   // who a written form belongs to: an exact full name (2) beats a first or known-as name (1), which beats a middle name alone (0); a tie is no one's
    var r = full === true ? 2 : full === false ? 1 : full, o = map[f];
    if (!o) { map[f] = { id: id, full: r }; return; }
    if (o.id === id) { o.full = Math.max(o.full, r); return; }
    if (r > o.full) map[f] = { id: id, full: r };
    else if (r === o.full) map[f] = { id: '-', full: r };
  }
  function spRank(p, f) {   // 2 = the full name, 0 = a middle name written alone ("Addison" for James Addison Dain), 1 = anything else
    if (f === spFull(p) || f === String(p.n)) return 2;
    if (f.indexOf(' ') >= 0) return 1;
    var w = spFull(p).split(' '), nick = String(p.n).match(/["(]([^")]+)[")]/);
    return f === w[0] || (nick && f === nick[1]) || (SP_AKA[p.id] || []).indexOf(f) >= 0 ? 1 : 0;
  }
  var SP_ALL = null;   // every name with a surname in it (or a listed alias) that belongs to one person in this archive
  function spAll() {
    if (SP_ALL) return SP_ALL;
    var m = {};
    PEOPLE.forEach(function (p) {
      var sn = spSurnames(p), aka = SP_AKA[p.id] || [];
      spForms(p).forEach(function (f) {
        if (f.indexOf(' ') < 0) return;
        var lw = f.split(' ').pop();
        if (aka.indexOf(f) < 0 && !sn.some(function (x) { return x === lw; })) return;   // "John W." alone could be anyone
        if (aka.indexOf(f) < 0 && /^[A-Z]\.? /.test(f)) return;   // "B. Harris" could be Clinton B. Harris as well as Leonard B. Harris (06 L-b2-c)
        spOwn(m, f, p.id, f === spFull(p) || f === String(p.n) || aka.indexOf(f) >= 0);
      });
    });
    SP_ALL = {}; Object.keys(m).forEach(function (f) { SP_ALL[f] = m[f].id; });
    return SP_ALL;
  }
  var SP_MONTHS = /^(January|February|March|April|May|June|July|August|September|October|November|December)$/;
  function spSkip(t, s, f, p) {   // a match that is not this person: "Mrs. Clitus Georgeson" is his wife; "the third of June" is a month
    var before = t.slice(Math.max(0, s - 6), s), after = t.slice(s + f.length, s + f.length + 3);
    if (p.s !== 'F' && /Mrs\.?\s$/.test(before)) return true;
    if (/^(\s[A-Z][A-Za-zÀ-ɏ-]+)?,?\sJr\b/.test(t.slice(s + f.length, s + f.length + 30))) return true;   // "Thomas Sawyer Jr." is the son
    if (/\bthe name\s$/i.test(t.slice(Math.max(0, s - 9), s))) return true;   // "bore the name Isaac Hoisington" is the name, not one man
    return SP_MONTHS.test(f) && (/((\bof|\d)\s|['"\u2018\u201C])$/.test(before) || /^\s\d/.test(after));
  }
  var SP_SURS = null, SP_TITLE = /^(Mr|Mrs|Ms|Miss|Dr|Col|Rev|Capt|Gen|Sgt|Deacon|Uncle|Aunt|Grandma|Grandpa|The|When|Then|In|On|At|By|After|Before|And|But|While|As|Of|For|To|From|With|Both|Young|Old|Little|Widow|Sister|Brother|Father|Mother|January|February|March|April|May|June|July|August|September|October|November|December)$/;
  function spSurs() { if (!SP_SURS) { SP_SURS = {}; Object.keys(SP_BY).forEach(function (k) { var p = SP_BY[k]; [String(p.n || '')].concat(String(p.on || p.otherNames || '').split(/[,;]/)).forEach(function (nm) { var w = nm.replace(/["(][^")]*[")]/g, ' ').trim().split(/\s+/); w = w.length > 1 ? w[w.length - 1] : ''; if (/^[A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]{2,}$/.test(w)) SP_SURS[w] = 1; }); }); } return SP_SURS; }
  function spOne(a, b) { if (a.length < b.length) { var c = a; a = b; b = c; } for (var i = 0; i < b.length && a[i] === b[i]; i++); return a.slice(i + 1) === b.slice(i); }
  function spSur(w) { var s = spSurs(); return !!s[w] || (w.length >= 6 && Object.keys(s).some(function (k) { return k.length >= 6 && Math.abs(k.length - w.length) === 1 && spOne(k, w); })); }   // "Georgson" is a spelling of "Georgeson"
  function spMine(w, mine) { return mine.indexOf(w) >= 0 || new RegExp('(^|\\s)' + w.charAt(0) + '\\.(\\s|$)').test(mine); }   // "Josef" is the "J." in "Clitus J. Georgeson"
  function spOther(t, s, e, f, p) {   // 06 F-sf-d: "Johann" inside "Johann Georg Mustermann" is someone else when "Georg" is not one of this person's names
    if (f.indexOf(' ') >= 0) return false;
    var mine = String(p.n || '') + ' ' + String(p.on || p.otherNames || '') + ' ' + spFull(p), pw = (t.slice(0, s).match(/([A-Z\u00C0-\u024F][A-Za-z\u00C0-\u024F'\u2019]*)\.? $/) || [])[1];
    if (pw && !SP_TITLE.test(pw) && !spMine(pw, mine)) return true;
    var nx = t.slice(e).match(/^ ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F]+) ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]+)/);
    return !!(nx && !spMine(nx[1], mine) && !spSur(nx[1]) && spSur(nx[2]));
  }
  function spText(x) { return window.FFLink ? FFLink.html(x.d, x.who, x.self, x.yr) : spTextLocal(x); }   // LINKER-25DEC: the one linking rule (ff-linker.js)
  function spTextLocal(x) {   // the story text, with the first mention of each person linked to their Wheel card
    var t = String(x.d || ''), ids = (x.who || []).filter(function (id) { return SP_BY[id]; }), forms = [], owner = {};
    var own = {};
    ids.forEach(function (id) { var p = SP_BY[id]; spForms(p).forEach(function (f) { spOwn(own, f, id, spRank(p, f)); forms.push(f); }); });
    Object.keys(own).forEach(function (f) { owner[f] = own[f].id; });
    forms = forms.filter(function (f, k) { return owner[f] !== '-' && forms.indexOf(f) === k; });
    // anyone else in the archive written with a full name that is theirs alone (sitewide QC 19 Dec: names outside "who" stayed plain)
    var all = spAll();
    Object.keys(all).forEach(function (f) { if (all[f] !== '-' && !owner[f] && t.indexOf(f) >= 0 && ids.indexOf(all[f]) < 0) { owner[f] = all[f]; forms.push(f); } });
    var hits = [], done = {};
    var add = function (s, e, href, label) { if (hits.some(function (h) { return s < h[1] && e > h[0]; })) return false; hits.push([s, e, href, label]); return true; };
    var find = function (f, skip) {
      var re = new RegExp('(^|[^A-Za-zÀ-ɏ])(' + f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')(?![A-Za-zÀ-ɏ])', 'g'), m;
      while ((m = re.exec(t)) && skip && skip(m.index + m[1].length)) {}
      return m ? [m.index + m[1].length, m.index + m[1].length + m[2].length] : null;
    };
    // phrases the keeper list keeps plain (name_links.json "plain" with "block": true) block any link inside them (06 F-sf-g: "Mary Wunder Van De" linked P127)
    SP_PLAIN.forEach(function (w) { var at = find(w); if (at) add(at[0], at[1], null, 'plain'); });
    // each person's FIRST mention in the text, whichever of their forms it uses (06 F-b2-a: "Elizabeth" won over an earlier "Rose"); longer wins a tie
    var best = {};
    forms.forEach(function (f) {
      var id = owner[f], at = find(f, function (s) { return spSkip(t, s, f, SP_BY[id]) || spOther(t, s, s + f.length, f, SP_BY[id]) || (f.indexOf(' ') < 0 && /^ farms?\b/i.test(t.slice(s + f.length))); });   // "the Skaar farm" is a place, not Thor (Skaar) (06 L-b4-b)
      if (!at) return;
      // a first name followed by one of the person's surnames, even spelled another way ("Elmer Georgsen"): link both words
      var nx = t.slice(at[1]).match(/^ (?:[A-Z][A-Za-zÀ-ɏ-]*\.? ){0,2}([A-Z][A-Za-zÀ-ɏ-]+)/);   // "Clitus Josef Georgsen", "Clinton B. Harris" too
      if (nx && spSurnames(SP_BY[id]).some(function (sn) { return sn.slice(0, 4).toLowerCase() === nx[1].slice(0, 4).toLowerCase(); })) at[1] += nx[0].length;
      // ...and a given name or initial of theirs just before a shorter form ("L. B. Harris", "Niels Johannesen", "Anna Jonsdatter Rand"): link it too (06 L-b2-c)
      var pv = t.slice(0, at[0]).match(/([A-Z][A-Za-zÀ-ɏ-]*)(\.?) $/), gw = spFull(SP_BY[id]).split(' ').slice(0, -1);
      var near = function (x, y) {   // the same given name, or one letter off ("Niels"/"Nils", "Anna"/"Anne")
        if (x === y) return true; if (x.length < 4 || y.length < 4 || x.charAt(0) !== y.charAt(0) || Math.abs(x.length - y.length) > 1) return false;
        var i = 0; while (i < x.length && x.charAt(i) === y.charAt(i)) i++;
        return x.slice(i + 1) === y.slice(i + 1) || x.slice(i) === y.slice(i + 1) || x.slice(i + 1) === y.slice(i);
      };
      if (pv && gw.some(function (g) { return pv[2] ? g.charAt(0) === pv[1] && pv[1].length === 1 : near(g, pv[1]); })) at[0] -= pv[0].length;
      var b = best[id]; if (!b || at[0] < b[0] || (at[0] === b[0] && at[1] > b[1])) best[id] = at;
    });
    Object.keys(best).sort(function (a, b) { return (best[b][1] - best[b][0]) - (best[a][1] - best[a][0]); }).forEach(function (id) {
      if (add(best[id][0], best[id][1], 'wheel.html?person=' + id, 'who')) done[id] = 1;
    });
    // proper nouns with no Wheel card (keeper list, tools/stories/name_links.json): a person not on the Wheel or an event
    // goes to the Timeline search, a place or home to the map search; first mention only
    SP_LINKS.forEach(function (l) {
      var at = find(l[0]); if (!at) return;
      if (l[1] === 'place') {   // PLACE-LINKS-24DEC: the family map's own place, or plain text (no outside search)
        var pp = SP_PLACE_IDS[l[2] || l[0]]; if (pp) add(at[0], at[1], 'storymap.html?place=' + encodeURIComponent(pp[0]) + '&branch=' + encodeURIComponent(pp[1]), 'place'); return;
      }
      add(at[0], at[1], 'storymap.html?view=timeline&tlq=' + encodeURIComponent(l[2] || l[0]), l[1]);
    });
    // VIEWER-FOOTER-25DEC: a place chain ending in a state or country links to the most specific place on the family map (down to the state)
    var SPRG = 'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|England|Scotland|Wales|Ireland|United Kingdom|Germany|Norway|Sweden|Denmark|Belgium|Netherlands|France|Luxembourg|Canada|Czech Republic|Bohemia|Moravia';
    var spN = function (x) { return x.replace(/\b(Township|Twp\.?)(?![A-Za-z])/g, '').replace(/\s+/g, ' ').replace(/ ,/g, ',').trim().toLowerCase(); };
    var reC = new RegExp('((?:[A-Z][\\w\\u00c0-\\u024f.\'-]*(?: [A-Z][\\w\\u00c0-\\u024f.\'-]*){0,3}, ){0,3})(' + SPRG + ')(?![\\w\\u00c0-\\u024f]| [A-Z])', 'g'), mc;
    while ((mc = reC.exec(t))) {
      var parts = (mc[1] + mc[2]).split(', '), st = mc.index, en = mc.index + mc[0].length, off = 0;
      for (var pi = 0; pi < parts.length; pi++) { var pp2 = SP_PLACE_ALL[spN(parts.slice(pi).join(', '))];
        if (pp2 && add(st + off, en, 'storymap.html?place=' + encodeURIComponent(pp2[0]) + '&branch=' + encodeURIComponent(pp2[1]), 'place')) break;
        off += parts[pi].length + 2; }
    }
    // ...and a full date opens the Calendar on that day
    var SPM = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], md;
    var reD = /(?:\b(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December),? (\d{4})|\b(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}),? (\d{4}))\b/g;
    while ((md = reD.exec(t))) { var mo = SPM.indexOf(md[2] || md[4]) + 1, dy = +(md[1] || md[5]); if (dy >= 1 && dy <= 31) add(md.index, md.index + md[0].length, 'calendar.html?d=' + mo + '-' + dy, 'date'); }
    hits.sort(function (a, b) { return a[0] - b[0]; });
    var html = '', at = 0;
    hits = hits.filter(function (h) { return h[2]; });
    // VIEWER-FOOTER-25DEC (Halley: "need to be two different locations? no"): a place chain is one link, to its most specific place
    var REGION = /^(Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|USA|United States|England|Scotland|Wales|Ireland|United Kingdom|Germany|Norway|Sweden|Denmark|Belgium|Netherlands|France|Luxembourg|Canada|Czech Republic|Bohemia|Moravia)(?![A-Za-z\u00c0-\u024f])/;
    var isPl = function (h) { return /^storymap\.html\?place=/.test(h[2]); };
    for (var hi = 0; hi < hits.length; hi++) { var h0 = hits[hi]; if (!isPl(h0)) continue;
      for (;;) { var nx = hits[hi + 1], gap = t.slice(h0[1], nx ? nx[0] : t.length);
        if (nx && isPl(nx) && /^,\s+$/.test(gap)) { h0[1] = nx[1]; hits.splice(hi + 1, 1); continue; }
        var rg = t.slice(h0[1]).match(/^,\s+/), rw = rg && t.slice(h0[1] + rg[0].length).match(REGION);
        if (rw && (!nx || nx[0] >= h0[1] + rg[0].length + rw[0].length)) { h0[1] += rg[0].length + rw[0].length; continue; }
        break; } }
    hits.forEach(function (h) {
      var out = /^https:/.test(h[2]) ? ' target="_blank" rel="noopener noreferrer"' : '';
      html += esc(t.slice(at, h[0])) + '<a class="who" href="' + esc(h[2]) + '"' + out + '>' + esc(t.slice(h[0], h[1])) + '</a>'; at = h[1];
    });
    return html + esc(t.slice(at));
  }
  function spWho(x) {
    var ids = (x.who || []).filter(function (id) { return SP_BY[id]; });
    if (!ids.length) return '';
    return '<div class="whois"><h4>People in this story</h4><ul>' + ids.map(function (id) {
      var p = SP_BY[id], y = spYears(p), t = spTie(p, ids), bits = [y, t].filter(Boolean).join(', ');
      return '<li>' + spLink(id) + (bits ? ' <span>(' + bits + ')</span>' : '') + '</li>';
    }).join('') + '</ul></div>';
  }
  function storyReferences(x) {
    var comparison = x.comparison ? '<details><summary>Compare the records</summary><ol>' +
      x.comparison.map(function (pair) { return '<li><b>' + esc(pair[0]) + '</b> · ' + esc(pair[1]) + '</li>'; }).join('') + '</ol></details>' : '';
    var related = (x.related || []).map(function (item) {
      return '<a href="' + esc(item[1]) + '">' + esc(item[0]) + '</a>';
    }).join(' · ');
    return comparison + (x.credit ? '<p class="pfoot">' + esc(x.credit) + '</p>' : '') +
      (related ? '<p>' + related + '</p>' : '');
  }
  function spBack(x) {
    if (!x.ctx) return '';
    var src = (x.src || []).filter(function (s) { return s && s[0]; });
    return '<div class="backthen"><h4>Back then</h4><p>' + esc(x.ctx) + '</p>' + (src.length ? '<p class="src">Source: ' + src.map(function (s) {
      return s[1] ? '<a href="' + esc(s[1]) + '" target="_blank" rel="noopener">' + esc(s[0]) + '</a>' : esc(s[0]);
    }).join('; ') + '</p>' : '') + '</div>';
  }
  /*STORY-PEOPLE-JS-END*/
'''

OLD_BODY = "(x.pl ? '<div class=\"where\">' + PIN + '<span>' + esc(x.pl) + '</span></div>' : '') + '<p>' + esc(x.d) + '</p><div class=\"pfoot k\">'"
NEW_BODY = "(x.pl ? '<div class=\"where\">' + PIN + '<span>' + esc(x.pl) + '</span></div>' : '') + '<p>' + spText(x) + '</p>' + spWho(x) + spBack(x) + '<div class=\"pfoot k\">'"

BUILD_ANCHOR = "        f.write('window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\\n')\n"
BUILD_HOOK = '''        # "Back then" history notes for stories (tools/stories/story_context.json, Research Desk-checked; story_people.py)
        _ctx_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stories', 'story_context.json')
        if os.path.exists(_ctx_path):
            _ctx = json.load(open(_ctx_path, encoding='utf-8')).get('stories', {})
            for _s in stories:
                _c = _ctx.get(_s.get('t'))
                if _c and _c.get('ctx'):
                    _s['ctx'] = _c['ctx']
                    _s['src'] = _c.get('src', [])
'''


def names_js():
    d = json.load(open(NAMES, encoding='utf-8')) if os.path.exists(NAMES) else {}
    aka = {k: v for k, v in sorted((d.get('aliases') or {}).items())}
    links = [[x['text'], x['kind'], x.get('search', '')] for x in d.get('links') or []]
    for x in links:
        assert x[1] in ('person', 'event', 'place'), 'name_links.json: kind must be person, event or place: %r' % x
    links.sort(key=lambda x: -len(x[0]))   # longest first, so "U.S. Volunteer Cavalry" wins over "U.S. Cavalry"
    js = JS.replace('/*NAME-ALIASES*/{}/*NAME-ALIASES-END*/', '/*NAME-ALIASES*/' + json.dumps(aka, ensure_ascii=False, separators=(',', ':')) + '/*NAME-ALIASES-END*/')
    plain = sorted({x['text'] for x in d.get('plain') or [] if x.get('block')}, key=lambda t: -len(t))   # "block": true = no link may fall inside it
    js = js.replace('/*NAME-PLAIN*/[]/*NAME-PLAIN-END*/', '/*NAME-PLAIN*/' + json.dumps(plain, ensure_ascii=False, separators=(',', ':')) + '/*NAME-PLAIN-END*/')
    return js.replace('/*NAME-LINKS*/[]/*NAME-LINKS-END*/', '/*NAME-LINKS*/' + json.dumps(links, ensure_ascii=False, separators=(',', ':')) + '/*NAME-LINKS-END*/')


def patch_page(s):
    JS = names_js()
    if '/*STORY-PEOPLE-CSS*/' in s:
        s = re.sub(r'/\*STORY-PEOPLE-CSS\*/.*?/\*STORY-PEOPLE-CSS-END\*/\n', lambda m: CSS, s, flags=re.S)
    else:
        assert s.count(CSS_ANCHOR) == 1, 'CSS anchor not found once'
        s = s.replace(CSS_ANCHOR, CSS_ANCHOR + CSS)
    if '/*STORY-PEOPLE-JS' in s:
        s = re.sub(r'  /\*STORY-PEOPLE-JS:.*?/\*STORY-PEOPLE-JS-END\*/\n', lambda m: JS, s, flags=re.S)
    else:
        assert s.count(JS_ANCHOR) == 1, 'openBook not found once'
        s = s.replace(JS_ANCHOR, JS + JS_ANCHOR)
    if NEW_BODY not in s and "spText(x)" not in s.replace(JS, ''):   # story_sources.py may have changed the place line since
        assert s.count(OLD_BODY) == 1, 'story body line not found once'
        s = s.replace(OLD_BODY, NEW_BODY)
    return s


def patch_build(s):
    if '"Back then" history notes for stories' in s:
        return s
    assert s.count(BUILD_ANCHOR) == 1, 'build write line not found once'
    if not re.search(r'^import .*\bos\b', s, re.M):
        s = s.replace('import json', 'import json, os', 1)
    return s.replace(BUILD_ANCHOR, BUILD_HOOK + BUILD_ANCHOR)


def load_ctx():
    if not os.path.exists(CTX):
        return {}
    d = json.load(open(CTX, encoding='utf-8'))
    return d.get('stories', {})


def patch_data(s, ctx):
    m = re.search(r'window\.DISCOVERY_STORIES=(\[.*?\]);\n', s, re.S)
    assert m, 'DISCOVERY_STORIES not found'
    stories = json.loads(m.group(1))
    titles = {x['t'] for x in stories}
    unknown = [t for t in ctx if t not in titles]
    if unknown:
        sys.exit('story_context.json names stories that are not on the shelf: ' + '; '.join(unknown))
    for x in stories:
        x.pop('ctx', None); x.pop('src', None)
        c = ctx.get(x['t'])
        if c and c.get('ctx'):
            x['ctx'] = c['ctx']
            x['src'] = c.get('src', [])
    body = 'window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\n'
    return s[:m.start()] + body + s[m.end():]


def out_of_life(s):
    """Story people whose lifespan does not reach the story's year (06, 13 Dec 2026: a 1846 story named a
    Konrad who died in 1798). Listed for a person to look at; a story may rightly name someone long dead."""
    def get(name):
        m = re.search(r'window\.' + name + r'=(\[.*?\]);\n', s, re.S)
        return json.loads(m.group(1)) if m else []
    people = {p['id']: p for p in get('DISCOVERY_PEOPLE')}
    out = []
    for x in get('DISCOVERY_STORIES'):
        y = x.get('y')
        for pid in x.get('who') or []:
            p = people.get(pid)
            if not p or not isinstance(y, int):
                continue
            b = (p.get('b') or {}).get('y'); d = (p.get('d') or {}).get('y')
            if (b and b > y) or (d and d < y):
                out.append('%s (%s): %s %s, %s-%s' % (x.get('t'), y, pid, p.get('n'), b or '?', d or ''))
    return out


def main():
    check = '--check' in sys.argv
    for w in out_of_life(open(DATA, encoding='utf-8').read()):
        print('look at (story year outside this life): ' + w)
    ctx = load_ctx()
    jobs = [(PAGE, patch_page), (BUILD, patch_build), (DATA, lambda s: patch_data(s, ctx))]
    if '--page' in sys.argv:   # only the page's script (when the data file has drifted for other reasons)
        jobs = jobs[:1]
    stale = []
    for path, fn in jobs:
        old = open(path, encoding='utf-8').read()
        new = fn(old)
        if new != old:
            stale.append(os.path.relpath(path, ROOT))
            if not check:
                open(path, 'w', encoding='utf-8').write(new)
    if check:
        print('out of date: ' + ', '.join(stale) if stale else 'up to date')
        sys.exit(1 if stale else 0)
    print('updated: ' + ', '.join(stale) if stale else 'nothing to change')


if __name__ == '__main__':
    main()
