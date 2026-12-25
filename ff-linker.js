/* ff-linker.js 1.0.0: the archive's ONE linker (LINKER-25DEC). Same file in every archive.
   Rule: engineering-handbook standards/linking-in-text.md (Halley, 25 Dec 2026).
   Written by tools/linker_25dec.py from the story linker in discoveries.html; do not edit by hand.
   FFLink.html(text, whoIds, selfId) -> escaped HTML with links; FFLink.paras(list, whoIds, selfId) -> one
   text in paragraphs (first mention counts across the whole text). Data: ff-linker-data.js. */
(function () {
  var D = window.FF_LINK_DATA || {}, built = null;
  function build() {
    var PEOPLE = D.people || window.DISCOVERY_PEOPLE || [];
    var esc = function (t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
    var SP_BY = {}, SP_PAR = {};
    PEOPLE.forEach(function (p) { SP_BY[p.id] = p; });
    var SP_AKA = D.aka || {}, SP_LINKS = D.links || [], SP_PLACE_ALL = D.placeAll || {}, SP_PLACE_IDS = D.placeIds || {}, SP_PLAIN = D.plain || [];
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
      if (p.s !== 'F' && /Mrs\.?\s$/.test(before) && !/\bMr\.? and Mrs\.?\s$/.test(t.slice(Math.max(0, s - 14), s))) return true;
      if (/^(\s[A-Z][A-Za-zÀ-ɏ-]+)?,?\sJr\b/.test(t.slice(s + f.length, s + f.length + 30))) return true;   // "Thomas Sawyer Jr." is the son
      if (/\bthe name\s$/i.test(t.slice(Math.max(0, s - 9), s))) return true;   // "bore the name Isaac Hoisington" is the name, not one man
      return SP_MONTHS.test(f) && (/((\bof|\d)\s|['"\u2018\u201C])$/.test(before) || /^\s\d/.test(after));
    }
    var SP_SURS = null, SP_TITLE = /^(Mr|Mrs|Ms|Miss|Dr|Col|Rev|Capt|Gen|Sgt|Deacon|Uncle|Aunt|Grandma|Grandpa|The|When|Then|In|On|At|By|After|Before|And|But|While|As|Of|For|To|From|With|Both|Young|Old|Little|Widow|Sister|Brother|Father|Mother|January|February|March|April|May|June|July|August|September|October|November|December)$/;
    function spSurs() { if (!SP_SURS) { SP_SURS = {}; Object.keys(SP_BY).forEach(function (k) { var p = SP_BY[k]; [String(p.n || '')].concat(String(p.on || p.otherNames || '').split(/[,;]/)).forEach(function (nm) { var w = nm.replace(/["(][^")]*[")]/g, ' ').trim().split(/\s+/); w = w.length > 1 ? w[w.length - 1] : ''; if (/^[A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]{2,}$/.test(w)) SP_SURS[w] = 1; }); }); } return SP_SURS; }
    function spOne(a, b) { if (a.length < b.length) { var c = a; a = b; b = c; } for (var i = 0; i < b.length && a[i] === b[i]; i++); return a.slice(i + 1) === b.slice(i); }
    function spSur(w) { var s = spSurs(); return !!s[w] || (w.length >= 6 && Object.keys(s).some(function (k) { return k.length >= 6 && Math.abs(k.length - w.length) === 1 && spOne(k, w); })); }   // "Georgson" is a spelling of "Georgeson"
    function spMine(w, mine) { return mine.indexOf(w) >= 0 || new RegExp('(^|\\s)' + w.charAt(0) + '\\.(\\s|$)').test(mine); }   // "Josef" is the "J." in "Clitus J. Georgeson"
    var SP_WORD = /^(And|But|Or|Was|Were|Is|Had|Has|Lived|Died|Married|Born|With|Who|Whose|She|He|They|Their|His|Her|It|A|An|The|In|On|At|Of|To|From|For|By|As|Street|Road|Avenue|County|Township|Church|Cemetery|Creek|River|Mountain|Valley|Hill|School|Farm|Mill|Hospital|Company|Store|Ward|Precinct|District|City|Town|Village|Station|Lake|Island|Park|Grove|Springs|Branch|Fork|Ridge|Run|Hollow|Gap)$/;
    function spOther(t, s, e, f, p) {   // 06 F-sf-d: "Johann" inside "Johann Georg Mustermann" is someone else when "Georg" is not one of this person's names
      if (f.indexOf(' ') >= 0) return false;
      var mine = String(p.n || '') + ' ' + String(p.on || p.otherNames || '') + ' ' + spFull(p), pw = (t.slice(0, s).match(/([A-Z\u00C0-\u024F][A-Za-z\u00C0-\u024F'\u2019]*)\.? $/) || [])[1];
      if (pw && !SP_TITLE.test(pw) && !spMine(pw, mine)) return true;
      var n1 = t.slice(e).match(/^ ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F'\u2019-]+)/);   // LINKER-25DEC: "Margaret McGuire" is not Margaret Lunsford
      if (n1 && !SP_TITLE.test(n1[1]) && !SP_WORD.test(n1[1]) && !spMine(n1[1], mine) && !spSurnames(p).some(function (sn) { return sn.slice(0, 4).toLowerCase() === n1[1].slice(0, 4).toLowerCase(); })) return true;
      var nx = t.slice(e).match(/^ ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F]+) ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]+)/);
      return !!(nx && !spMine(nx[1], mine) && !spSur(nx[1]) && spSur(nx[2]));
    }
    function spText(x) {   // the story text, with the first mention of each person linked to their Wheel card
      var t = String(x.d || ''), ids = (x.who || []).filter(function (id) { return SP_BY[id]; }), forms = [], owner = {};
      var own = {};
      ids.forEach(function (id) { var p = SP_BY[id]; spForms(p).forEach(function (f) { spOwn(own, f, id, spRank(p, f)); forms.push(f); }); });
      Object.keys(own).forEach(function (f) { owner[f] = own[f].id; });
      forms = forms.filter(function (f, k) { return owner[f] !== '-' && forms.indexOf(f) === k; });
      // anyone else in the archive written with a full name that is theirs alone (sitewide QC 19 Dec: names outside "who" stayed plain)
      var all = spAll();
      var tyr = +x.yr || 9999;   // LINKER-25DEC (06 F-lr-a): the year of a paper or record (stories honour people of any age: a 1989 plaque names 1600s settlers)
      Object.keys(all).forEach(function (f) { var q = SP_BY[all[f]]; if (all[f] !== '-' && !owner[f] && t.toLowerCase().indexOf(f.toLowerCase()) >= 0 && ids.indexOf(all[f]) < 0 && !(q && q.dy && tyr < 9999 && tyr > q.dy + 100)) { owner[f] = all[f]; forms.push(f); } });   // a 1957 ad's "John Davidson" is not the man who died in 1850
      if (x.self) forms = forms.filter(function (f) { return owner[f] !== x.self; });   // LINKER-25DEC: no link to the card you are on
      var hits = [], done = {};
      var add = function (s, e, href, label) { if (hits.some(function (h) { return s < h[1] && e > h[0]; })) return false; hits.push([s, e, href, label]); return true; };
      var find = function (f, skip) {
        var re = new RegExp('(^|[^A-Za-zÀ-ɏ])(' + f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')(?![A-Za-zÀ-ɏ])', f.indexOf(' ') >= 0 ? 'gi' : 'g'), m;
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
        add(at[0], at[1], null, 'plain');   // LINKER-25DEC: not in the archive, so plain (and never part of another link)
      });
      // VIEWER-FOOTER-25DEC: a place chain ending in a state or country links to the most specific place on the family map (down to the state)
      var SPRG = 'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|England|Scotland|Wales|Ireland|United Kingdom|Germany|Norway|Sweden|Denmark|Belgium|Netherlands|France|Luxembourg|Canada|Czech Republic|Bohemia|Moravia';
      var spN = function (x) { return x.replace(/\b(Township|Twp\.?)(?![A-Za-z])/g, '').replace(/\s+/g, ' ').replace(/ ,/g, ',').trim().toLowerCase(); };
      var reC = new RegExp('((?:[A-Z][\\w\\u00c0-\\u024f.\'-]*(?: [A-Z][\\w\\u00c0-\\u024f.\'-]*){0,3}, ){0,3})(' + SPRG + ')(?![\\w\\u00c0-\\u024f]| [A-Z])', 'g'), mc;
      while ((mc = reC.exec(t))) {
        var parts = (mc[1] + mc[2]).split(', '), st = mc.index, en = mc.index + mc[0].length, off = 0;
        while (parts.length > 1 && parts[0].indexOf(' ') > 0 && SP_TITLE.test(parts[0].split(' ')[0])) { var w0 = parts[0].split(' ')[0]; st += w0.length + 1; parts[0] = parts[0].slice(w0.length + 1); }   // "In Clay County" starts at Clay
        var href = null, pp0 = parts.length > 2 && SP_PLACE_ALL[spN(parts[0] + ', ' + parts[parts.length - 1])];   // "Goose Rock, Clay County, Kentucky" is Goose Rock
        if (pp0) { href = 'storymap.html?place=' + encodeURIComponent(pp0[0]) + '&branch=' + encodeURIComponent(pp0[1]); off = 0; }
        else
        for (var pi = 0; pi < parts.length; pi++) { var pp2 = SP_PLACE_ALL[spN(parts.slice(pi).join(', '))];
          if (pp2) { href = 'storymap.html?place=' + encodeURIComponent(pp2[0]) + '&branch=' + encodeURIComponent(pp2[1]); break; }
          off += parts[pi].length + 2; }
        if (href) { hits = hits.filter(function (h) { return !(h[3] === 'place' && h[0] >= st && h[1] <= en); });   // LINKER-25DEC: one link for the whole phrase
          if (!add(st, en, href, 'place')) add(st + off, en, href, 'place'); }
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
      hits.forEach(function (h, k) {   // LINKER-25DEC
        if (!/^storymap\.html\?place=/.test(h[2])) return;
        var m = t.slice(0, h[0]).match(/([A-Z][\w\u00c0-\u024f.'-]*(?: [A-Z][\w\u00c0-\u024f.'-]*){0,3}), $/); if (!m) return;
        var seg = m[1], s0 = h[0] - m[0].length; while (seg.indexOf(' ') > 0 && SP_TITLE.test(seg.split(' ')[0])) { s0 += seg.split(' ')[0].length + 1; seg = seg.slice(seg.split(' ')[0].length + 1); }
        if (SP_TITLE.test(seg) || (k && hits[k - 1][1] > s0)) return;
        var pre = spN(seg + ', ' + t.slice(h[0], h[1])), key = SP_PLACE_ALL[pre] ? pre : Object.keys(SP_PLACE_ALL).filter(function (x) { return x.indexOf(pre + ', ') === 0; })[0];
        h[0] = s0; if (key) { var pp3 = SP_PLACE_ALL[key]; h[2] = 'storymap.html?place=' + encodeURIComponent(pp3[0]) + '&branch=' + encodeURIComponent(pp3[1]); }   // the town joins the link; it goes to the town if the map has it
      });
      hits.forEach(function (h) {
        var out = /^https:/.test(h[2]) ? ' target="_blank" rel="noopener noreferrer"' : '';
        html += esc(t.slice(at, h[0])) + '<a class="who ff-ln" data-ln="' + esc(h[3] === 'who' ? 'person' : h[3]) + '" href="' + esc(h[2]) + '"' + out + '>' + esc(t.slice(h[0], h[1])) + '</a>'; at = h[1];
      });
      return html + esc(t.slice(at));
    }
    return spText;
  }
  function html(t, who, self, yr) { built = built || build(); return built({ d: String(t == null ? '' : t), who: who || [], self: self || '', yr: yr || 0 }); }
  function paras(list, who, self, yr) { return html((list || []).join('\n\n'), who, self, yr).split('\n\n'); }
  function nodes(el, who, self) {   // the text pieces of an element already on the page (Mysteries, journey stops)
    if (!el) return;
    [].slice.call(el.childNodes).forEach(function (n) {
      if (n.nodeType !== 3 || !/[A-Za-z0-9]/.test(n.nodeValue)) return;
      var s = document.createElement('span'); s.innerHTML = html(n.nodeValue, who, self);
      while (s.firstChild) el.insertBefore(s.firstChild, n); el.removeChild(n);
    });
  }
  var css = 'a.ff-ln,a.ff-ln:visited{color:inherit!important;font-weight:inherit!important;background:none!important;text-decoration:underline!important;text-decoration-color:currentColor!important;text-decoration-thickness:1px!important;text-underline-offset:2px!important}' +
    'a.ff-ln:hover{text-decoration-thickness:2px!important}a.ff-ln:focus-visible{outline:2px solid currentColor;outline-offset:2px}';
  function style() { if (document.getElementById('ff-ln-css')) return; var s = document.createElement('style'); s.id = 'ff-ln-css'; s.textContent = css; (document.head || document.documentElement).appendChild(s); }
  if (typeof document !== 'undefined') style();
  window.FFLink = { version: '1.0.0', html: html, paras: paras, nodes: nodes };
})();
