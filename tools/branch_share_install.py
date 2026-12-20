#!/usr/bin/env python3
"""Share just these branches: wire an archive's pages to the shared branch-share.js.

Usage: python3 -I tools/branch_share_install.py [--check]   (run from the repo root; same file in every archive)

Halley, 13 Dec 2026: "i meant bascially the whole site, with just two branches. there should be a way for people
to do that when they share with their cousins." A link such as  <archive>/?share=hiam,berg  shows the whole
archive cut down to those branches (Wheel, Map of moves, Timeline, Places, Calendar, Discoveries, Across the
ocean, Home). The cutting is done by /assets/engine/<v>/branch-share.js; this tool adds, once per page:
  * the script tag, first in <head>, with this archive's branch keys and names (from family-lines-data.js);
  * a short hook where a page keeps its own data inline (each one does nothing unless a share link is open).
Idempotent: a page that already has a hook is left as it is. Stops if a page has changed shape.
"""
import json, pathlib, re, sys

ENGINE = '/assets/engine/v1.5.1/branch-share.js'
ROOT = pathlib.Path('.')
CHECK = '--check' in sys.argv
SKIP = re.compile(r'(-trial|^wheel-.+-[a-z0-9]{8}\.html$)')   # trial pages, and the one-off share pages


def branches():
    t = (ROOT / 'family-lines-data.js').read_text(encoding='utf-8')
    d = json.loads(re.search(r'window\.FF_LINES_DATA = (\{.*\});?\s*$', t, re.S).group(1))
    # in the archive's usual order: the Wheel's four grandparent branches (BRANCH_ROOT), father's side first
    w = (ROOT / 'wheel.html').read_text(encoding='utf-8')
    order = re.findall(r"(\w+): \d", re.search(r'const BRANCH_ROOT = \{([^}]*)\}', w).group(1))
    rank = {k.lower(): i for i, k in enumerate(order)}
    bs = sorted(d['branches'], key=lambda b: rank.get(b['key'], 99))
    return ','.join(f"{b['key']}:{b['name']}" for b in bs)


def once(s, old, new, page, what):
    n = s.count(old)
    if n != 1:
        sys.exit(f'{page}: {what}: expected 1 match, found {n}')
    return s.replace(old, new)


def resub(s, pat, rep, page, what, flags=0):
    s2, n = re.subn(pat, rep, s, count=1, flags=flags)
    if n != 1:
        sys.exit(f'{page}: {what}: pattern not found')
    return s2


# ---- per-page hooks (each guarded: no share link open, no change) -------------------------------------------

def calendar(s, p):
    return resub(s, r"(\nconst BR = \{[^\n]*\};\n)",
                 r"\1if (window.FFShare && FFShare.on) { FFShare.only(EVENTS); FFShare.only(UNDATED); FFShare.drop(BR); }   // branch-share.js\n",
                 p, 'calendar BR')


def places(s, p):
    hook = ("if (window.FFShare && FFShare.on) {   // branch-share.js: only the shared branches' people, places and pictures\n"
            "  FFShare.only(PEOPLE, (x) => x.b); const _ids = new Set(PEOPLE.map((x) => x.id));\n"
            "  FFShare.drop(PLACES, (x) => { FFShare.only(x.br, (b) => b); FFShare.only(x.ev); FFShare.only(x.eras);\n"
            "    FFShare.only(x.docs, (d) => _ids.has(d.w)); return x.br.length > 0; });\n"
            "  Object.values(PLACES).forEach((x) => { FFShare.only(x.from, (id) => !!PLACES[id]); FFShare.only(x.to, (id) => !!PLACES[id]); });\n"
            "  FFShare.drop(BR); }\n")
    return resub(s, r"(\nconst BR = \{[^\n]*\};\n)", lambda m: m.group(1) + hook, p, 'places BR')


def across(s, p):
    return resub(s, r"(window\.ACROSS_CFG = \{.*?\};\n)", lambda m: m.group(1) + "if (window.FFShare) FFShare.drop(window.ACROSS_CFG.groups);   // branch-share.js\n",
                 p, 'across ACROSS_CFG', re.S)


def discoveries(s, p):
    s = resub(s, r"(\n  var BR = \[\[[^\n]*\]\];\n)",
              lambda m: m.group(1) + "  if (window.FFShare) FFShare.only(BR, function (b) { return b[0]; });   // branch-share.js\n", p, 'discoveries BR')
    # "all" on a share link is all the shared branches, not the whole family
    s = once(s, "function has(b) { return isAll() || SEL().indexOf(b) >= 0; }",
             "function has(b) { return (isAll() && !(window.FFShare && FFShare.on)) || SEL().indexOf(b) >= 0; }", p, 'discoveries has')
    s = once(s, "function selWhere() { return isAll() ? 'the whole family' :",
             "function selWhere() { return isAll() ? (window.FFShare ? FFShare.phrase : 'the whole family') :", p, 'discoveries selWhere')
    return s


def index(s, p):
    # the What's new counts and log are about the whole archive
    for old in ('<p class="wn-upd">', '<div class="wn-tally">'):   # not on every home page
        if old in s:
            s = once(s, old, old.replace('">', ' ffs-whole">'), p, 'index ' + old)
    s = once(s, '<div class="wn-log">', '<div class="wn-log ffs-whole">', p, 'index wn-log')
    # the keeper's link maker ("Share just some branches"), under the add-to-the-archive row
    s = once(s, '<div class="proof-foot"', '<div data-ffs-picker></div>\n  <div class="proof-foot"', p, 'index picker')
    return s


WHEEL_HOOK = r'''<script id="branch-share-wheel">
/* Share just these branches (branch-share.js): the Wheel keeps only the shared branches' people and is centred
   where they meet (Hiam + Berg: their daughter's family; one branch: that grandparent). Nothing runs without a share link. */
(function () {
  if (!window.FFShare || !FFShare.on) return;
  const keep = Object.keys(BRANCH_ROOT).filter((k) => FFShare.has(k.toLowerCase()));
  if (!keep.length) return;
  const slots = keep.map((k) => BRANCH_ROOT[k]);
  const under = (a, r) => { while (a > r) a = Math.floor(a / 2); return a === r; };
  let home = slots[0]; while (home > 1 && !slots.every((x) => under(x, home))) home = Math.floor(home / 2);
  const path = []; for (let a = home; a >= 1; a = Math.floor(a / 2)) path.push(a);
  Object.keys(ANCESTORS).forEach((k) => { const a = +k; if (!path.includes(a) && !slots.some((x) => under(a, x))) delete ANCESTORS[k]; });
  const ALLB = Object.keys(BRANCHES).map((k) => [k, BRANCHES[k].color]);   // the archive's colours, before the cut
  Object.keys(BRANCHES).forEach((k) => { if (!keep.includes(k)) delete BRANCHES[k]; });
  Object.keys(BRANCH_ROOT).forEach((k) => { if (!keep.includes(k)) delete BRANCH_ROOT[k]; });
  // living relatives below the meeting point stay private; their brothers and sisters are not listed
  Object.keys(FAMILY).forEach((k) => { const p = ANCESTORS[k]; if (!p || p.private) delete FAMILY[k]; });
  // a shared link carries only pictures that are on the site (Drive-only items need a family sign-in) and
  // no sharer's name ("shared by First Last" becomes "shared by a family member"; credit is opt-in, 12 Dec 2026)
  const CREDIT = /shared by (?!a family member|the )([A-Z][\p{L}\w.'-]*(?: \([\p{L}\w.'-]+\))?(?: [A-Z][\p{L}\w.'-]*)+)/gu;
  const clean = (o) => { if (typeof o === 'string') return o.replace(CREDIT, 'shared by a family member');
    if (o && typeof o === 'object') Object.keys(o).forEach((k) => { o[k] = clean(o[k]); }); return o; };
  Object.values(ANCESTORS).forEach((p) => { if (Array.isArray(p.src)) p.src = p.src.filter((k) => SRC[k] && SRC[k].f); clean(p); });
  Object.keys(SRC).forEach((k) => { if (!SRC[k].f) delete SRC[k]; else clean(SRC[k]); });
  // living relatives the keeper chose to name on share links (tools/branch_share_names.json): name only, never dates or places
  const NAMED = __NAMES__;
  Object.values(ANCESTORS).forEach((p) => { const n = p.private && NAMED[p.pid]; if (!n) return;
    const g = [2 * p.ahn, 2 * p.ahn + 1].map((a) => ANCESTORS[a]).filter((q) => q && !q.private).map((q) => q.given || q.name);
    Object.assign(p, { private: false, living: true, name: n.name, given: n.given, surname: n.surname || '', sex: n.sex || p.sex, images: [], src: [], notes: '', proofNote: '',
      rel: g.length ? g.join(' and ') + ((n.sex || p.sex) === 'F' ? "'s daughter" : (n.sex || p.sex) === 'M' ? "'s son" : "'s child") : p.rel }); });
  // brothers and sisters the keeper chose to name (first names only, as the keeper gave them)
  const KIDS = __KIDS__;
  const ahnOf = (pid) => { const q = Object.values(ANCESTORS).find((x) => x.pid === pid); return q ? q.ahn : 0; };
  KIDS.forEach((g) => {
    const list = g.children.map((c) => (c.pid ? { n: (NAMED[c.pid] || {}).name || '', a: ahnOf(c.pid) || undefined, pid: c.pid } : { n: c.n, y: '' })).filter((c) => c.n);
    g.parents.map(ahnOf).filter(Boolean).forEach((a) => { FAMILY[a] = Object.assign({}, FAMILY[a], { k: list.map((c) => ({ n: c.n, y: '', a: c.a })) }); });
    list.filter((c) => c.a).forEach((c) => { FAMILY[c.a] = Object.assign({}, FAMILY[c.a], { s: list.filter((o) => o !== c).map((o) => ({ n: o.n, y: '', a: o.a })) }); });
  });
  const h = ANCESTORS[home];
  if (h && h.private) {
    const g = [2 * home, 2 * home + 1].map((a) => ANCESTORS[a]).filter((p) => p && !p.private).map((p) => p.given || p.name);
    h.name = 'Family'; h.given = 'Family'; h.rel = g.length ? g.join(' and ') + "'s family" : 'Their family'; h.images = []; h.src = [];
  }
  /* A generation of its own (Halley, 19 Dec 2026: "a site for my mom's generation ... four colors instead of two"):
     when the shared branches are a couple's two sides, the centre is their children together (not one living child),
     and the Wheel colours by the children's four grandparents, one colour per grandparent line. Same people, ids and
     pictures as the whole archive; only what is drawn changes. */
  const sides = keep.map((k) => BRANCH_ROOT[k]).sort((a, b) => a - b);
  if (sides.length === 2 && sides[0] === 2 * home && sides[1] === 2 * home + 1) {
    const dad = ANCESTORS[2 * home], mum = ANCESTORS[2 * home + 1];
    const sideKey = (a) => keep.find((k) => BRANCH_ROOT[k] === a);
    const SIDE = window.FF_SIDE && window.FF_SIDE.home === home ? window.FF_SIDE.lines : {};   // set by branch-share-sides
    const LINE = {};   // grandparent slot -> {key, name, color}
    const spare = ALLB.filter((x) => !keep.includes(x[0])).map((x) => x[1]);
    [4 * home, 4 * home + 1, 4 * home + 2, 4 * home + 3].forEach((a, i) => {
      const p = ANCESTORS[a]; if (!p || p.private) return;
      if (SIDE[a]) { LINE[a] = SIDE[a]; return; }
      const side = BRANCHES[sideKey(i < 2 ? 2 * home : 2 * home + 1)];   // colours only (no family split on this page)
      LINE[a] = { name: p.surname || p.name, color: i % 2 === 0 ? side.color : (spare[i >> 1] || side.color) };
    });
    const lineOf = (ahn) => { let a = +ahn; while (a > 4 * home + 3) a = Math.floor(a / 2); return a; };
    window.FF_WHEEL_COLOUR = (ahn) => { const a = lineOf(ahn); return LINE[a] ? LINE[a].color : null; };
    // the Branch colouring (a Wheel lens): four bands, a grandparent's line each; their children go with the father's line
    const ORDER = [4 * home, 4 * home + 1, 4 * home + 2, 4 * home + 3].filter((a) => LINE[a]);
    if (ORDER.length === 4) {
      window.FF_WHEEL_BANDS = ORDER.map((a) => [LINE[a].name, LINE[a].color]);
      window.FF_WHEEL_BAND = (p) => { const a = lineOf(p.ahn); const i = ORDER.indexOf(a < 4 * home ? 2 * a : a); return i < 0 ? 0 : i; };
    }
    if (ORDER.length === 4 && ORDER.every((a) => LINE[a].key)) {
      const cap = (k) => k.charAt(0).toUpperCase() + k.slice(1);
      const old = Object.assign({}, BRANCHES);
      Object.keys(BRANCHES).forEach((k) => delete BRANCHES[k]); Object.keys(BRANCH_ROOT).forEach((k) => delete BRANCH_ROOT[k]);
      ORDER.forEach((a) => { const K = cap(LINE[a].key); BRANCHES[K] = Object.assign({}, old[K] || {}, { name: LINE[a].name, color: LINE[a].color, surnames: LINE[a].surnames || LINE[a].name }); BRANCH_ROOT[K] = a; });
      const was = getBranchForSlot;
      getBranchForSlot = function (ahn) { const a = lineOf(ahn); return a >= 4 * home && LINE[a] ? cap(LINE[a].key) : was(ahn); };
    }
    const fam = dad && !dad.private && dad.surname ? dad.surname + ' children' : 'Their children';
    window.FF_HUB_NAME = fam;
    const kids = ((FAMILY[2 * home] || FAMILY[2 * home + 1] || {}).k || []).map((c) => c.n.split(' ')[0]);
    const pair = [dad, mum].filter((p) => p && !p.private).map((p) => p.given || p.name);
    h.private = true; h.living = true;
    Object.assign(h, { name: fam, given: fam, surname: '', images: [], src: [], notes: '', proofNote: '',
      rel: (pair.length ? pair.join(' and ') + "'s children" : 'Their children') + (kids.length > 1 ? ': ' + kids.slice(0, -1).join(', ') + ' and ' + kids[kids.length - 1] : '') });
    delete FAMILY[home];
    [2 * home, 2 * home + 1].forEach((a) => { if (FAMILY[a] && FAMILY[a].k) FAMILY[a].k.forEach((c) => { if (c.a === home) delete c.a; }); });
  }
  WHEEL_HOME = home; state.rootAhn = home;
  document.addEventListener('DOMContentLoaded', () => setTimeout(() => { try { updateRootBanner(); } catch (e) {} }, 0));   // the badge names the shared branches
  // the list view starts at the meeting point too
  window.addEventListener('load', () => {
    const sec = document.getElementById('tree-list'); if (!sec) return;
    let li = sec.querySelector(':scope > ul > li');
    for (let i = 0; li && i < path.length - 1; i++) li = li.querySelector(':scope > ul > li');   // 1 -> ... -> home: one parent each step
    const top = sec.querySelector(':scope > ul > li'); if (li && top && li !== top) top.replaceWith(li);
    if (li && h && h.private) { const n = li.querySelector('.tl-n'), m = li.querySelector('.tl-m'); if (n) n.textContent = 'Their family'; if (m) m.textContent = h.rel + ' (living, kept private)'; }
    const sub = sec.querySelector('.tl-sub'); if (sub) sub.textContent = sub.textContent.replace(/^\d+ people, starting from the home generation/, Object.values(ANCESTORS).filter((p) => !p.private).length + ' people, starting from ' + (h && h.private ? h.rel : (h ? h.name : 'the centre')));
  });
})();
</script>
'''


def wheel(s, p):
    s = once(s, "    const state = {\n",
             "    let WHEEL_HOME = 1;   // where the wheel comes back to: 1, or where a share link's branches meet (branch-share.js)\n"
             "    function underHome(a) { while (a > WHEEL_HOME) a = Math.floor(a / 2); return a === WHEEL_HOME; }\n"
             "    const state = {\n", p, 'wheel state')
    s = once(s, "state.rootAhn = ahn && ahn >= 1 ? ahn : 1;", "state.rootAhn = ahn && ahn >= 1 && underHome(ahn) ? ahn : WHEEL_HOME;", p, 'wheel centre')
    s = once(s, "if (ahn && ahn !== 1 && openCard) selectAncestor(ahn, false);",
             "if (ahn && state.rootAhn !== WHEEL_HOME && openCard) selectAncestor(state.rootAhn, false);", p, 'wheel centre card')
    s = once(s, "      if (state.rootAhn !== 1 && relOf(ahn) === null) {\n        state.rootAhn = 1;",
             "      if (state.rootAhn !== WHEEL_HOME && relOf(ahn) === null) {\n        state.rootAhn = WHEEL_HOME;", p, 'wheel select')
    s = once(s, "let label = 'All branches', col = '#2a1a2c', letter = 'A';",
             "let label = window.FFShare && FFShare.on ? FFShare.names().replace(/,? and /, ' + ') : 'All branches', col = '#2a1a2c', letter = 'A';", p, 'wheel badge')
    s = once(s, "if (state.rootAhn === 1) { el.classList.add('hidden'); return; }",
             "if (state.rootAhn === WHEEL_HOME) { el.classList.add('hidden'); return; }", p, 'wheel banner')
    s = once(s, "        if (!targetAhn) return '';", "        if (!targetAhn || !underHome(+targetAhn)) return '';", p, 'wheel nav')
    # a private centre on a share link is the family there, not "Private"
    s = once(s, "const displayName = targetP.private ? 'Private' : targetP.name;",
             "const displayName = targetP.private ? (+targetAhn === WHEEL_HOME && WHEEL_HOME > 1 ? 'Their family' : 'Private') : targetP.name;", p, 'wheel nav name')
    s = once(s, ".text(p.private ? 'Private' : '');", ".text(p.private ? (+p.ahn === WHEEL_HOME && WHEEL_HOME > 1 ? 'Family' : 'Private') : '');", p, 'wheel hub')
    n = s.count("&& state.rootAhn === 1")
    if n < 1:
        sys.exit(f'{p}: wheel whole-family test not found')
    s = s.replace("&& state.rootAhn === 1", "&& state.rootAhn === WHEEL_HOME")
    # the hook runs after the main script (its consts are set) and before the lens script reads ANCESTORS
    s = resub(s, r"(\n    const BRANCH_ROOT = .*?\n  </script>\n)", lambda m: m.group(1) + wheel_hook(), p, 'wheel hook place', re.S)
    return wheel_generation(s, p)


SIDES_HOOK = r'''<script id="branch-share-sides">
/* A couple's two sides shared together (Halley, 19 Dec 2026: "when i'm in the hiam-berg view only, wunder and hiam
   would appear under different lines instead of grouped under hiam"): on this page each side splits into its two
   grandparent lines, so the children's four grandparents are four families of their own (Hiam, Wunder, Berg, Zbytovsky).
   Runs before explore.js reads the families. Nothing runs without such a share link. Same people and ids. */
(function () {
  // runs the moment explore-people-data.js sets FF_PEOPLE (this script sits before the EXPLORE-NAV blocks, which
  // explore_nav_14dec.py owns and rewrites), so the split is done before explore.js reads the families
  // (on pages without the Family lines comment it sits before branch-share.js, so the share is read only then)
  if (!window.FF_PEOPLE) { let v; Object.defineProperty(window, 'FF_PEOPLE', { configurable: true, enumerable: true, get: () => v,
    set: (x) => { Object.defineProperty(window, 'FF_PEOPLE', { configurable: true, enumerable: true, writable: true, value: x }); try { split(); } catch (e) {} } }); return; }
  split();
  function split() {
  if (!window.FFShare || !FFShare.on || FFShare.keys.length !== 2) return;
  if (!window.FF_LINES_DATA || !Array.isArray(FF_LINES_DATA.branches)) return;
  const COLOURS = __COLOURS__;   // the archive's branch colours, in its order
  const P = window.FF_PEOPLE || [], A = {}; P.forEach((p) => { if (p && p.id && p.a) A[p.id] = +p.a; });
  const B = FF_LINES_DATA.branches, root = {};
  B.forEach((b) => P.forEach((p) => { if (p.b === b.key && p.a && (!root[b.key] || p.a < root[b.key])) root[b.key] = +p.a; }));
  const r = FFShare.keys.map((k) => root[k]).sort((x, y) => x - y);
  if (r.length !== 2 || !r[0] || r[1] !== r[0] + 1 || r[0] % 2) return;
  const home = r[0] / 2, top = (a) => { while (a > 4 * home + 3) a = Math.floor(a / 2); return a; };
  const spare = Object.keys(COLOURS).filter((k) => FFShare.keys.indexOf(k) < 0).map((k) => COLOURS[k]);
  const lines = {}, out = [], moved = {}, sub = {};
  P.forEach((p) => { if (p.a && +p.a >= 4 * home) { const g = top(+p.a); if (g <= 4 * home + 3) (sub[g] = sub[g] || []).push(p); } });
  const last = (n) => String(n || '').replace(/\s*\(.*?\)|,.*$/g, '').trim().split(/\s+/).filter((w) => !/^(jr|sr|ii|iii|iv)\.?$/i.test(w)).pop() || '';
  [2 * home, 2 * home + 1].forEach((sideA, j) => {
    const b = B.find((x) => root[x.key] === sideA); if (!b) return;
    const by = {};   // grandparent slot -> its lines, each cut to that grandparent's people
    (b.lines || []).forEach((l) => {
      const as = (l.pids || []).map((i) => A[i]).filter((a) => a && a >= 4 * home); if (!as.length) return;
      const g = top(Math.min.apply(null, as));
      const pids = (l.pids || []).filter((i) => !A[i] || A[i] < 4 * home || top(A[i]) === g);
      (by[g] = by[g] || []).push(Object.assign({}, l, { pids: pids }));
    });
    [2 * sideA, 2 * sideA + 1].forEach((g, i) => {
      const who = (sub[g] || []).find((p) => +p.a === g);
      let ls = by[g] || [];
      const name = i === 0 ? b.name : (ls[0] ? (ls[0].label || ls[0].key) : last(who && who.n));
      if (!name) return;
      const key = i === 0 ? b.key : name.toLowerCase().normalize('NFD').replace(/[^a-z]/g, '');
      const color = i === 0 ? b.color : (spare[j] || b.color);
      if (!ls.length) ls = [{ key: name.replace(/[^A-Za-z]/g, '') || 'Line', label: name, color: color, text: '#FFFFFF', pids: (sub[g] || []).map((p) => p.id) }];
      lines[g] = { key: key, name: name, color: color, surnames: ls.map((l) => l.label).join(' • ') };
      out.push({ key: key, name: name, color: color, lines: ls });
      if (i) (sub[g] || []).forEach((p) => { moved[p.id] = key; });
    });
  });
  if (out.length !== 4) return;
  B.length = 0; out.forEach((x) => B.push(x));
  P.forEach((p) => { if (moved[p.id]) p.b = moved[p.id]; });
  const extra = out.map((x) => x.key), has = FFShare.has;
  FFShare.has = (b) => (typeof b === 'string' && extra.indexOf(b.toLowerCase()) >= 0) || has(b);
  const known = []; FFShare.known.forEach((k) => { known.push(k); const x = out.find((o, n) => n % 2 && out[n - 1].key === k); if (x) known.push(x.key); });
  FFShare.known = known;   // the Branch key lists each side's two lines together, in the archive's order
  // explore v1.1.12 drives a page's own tabs with this: each family is its side's tab plus (for a page with a Family lines
  // row, the StoryMap) that family's lines, by the side's line keys
  const native = {}; out.forEach((o, n) => { const side = out[n - (n % 2)].key; native[o.key] = { tab: side, lines: o.lines.map((l) => side + '|' + l.key) }; });
  window.FF_SIDE = { home: home, lines: lines, native: native };
  // Every page (Halley, 19 Dec 2026: "make sure it is carried onto the other pages, too"): a page's records still carry the
  // side's key (a Wunder birth says hiam), so the keep() that pages ask goes by the people in the record: a record counts for
  // each of the four families its people belong to.
  const fam = {}, inLines = {};   // a relative off the Wheel (a sibling, a child) goes by the one family whose lines name them
  out.forEach((o) => o.lines.forEach((l) => (l.pids || []).forEach((id) => { (inLines[id] = inLines[id] || {})[o.key] = 1; })));
  Object.keys(inLines).forEach((id) => { const k = Object.keys(inLines[id]); if (k.length === 1) fam[id] = k[0]; });
  P.forEach((p) => { if (p && p.id && p.b && (moved[p.id] || !fam[p.id])) fam[p.id] = p.b; });
  const sides = FFShare.keys.slice();
  const fkeys = out.map((o) => o.key);
  const fams = (list, b) => { const f = []; (list || []).forEach((id) => { const k = fam[id]; if (k && fkeys.indexOf(k) >= 0 && f.indexOf(k) < 0) f.push(k); }); return f.length ? f : [b]; };
  const wrap = (keep) => function (list, b) {
    if (!b || sides.indexOf(b) < 0) return keep.apply(this, arguments);
    const f = fams(list, b); return f.some((k) => keep.call(this, list, k));
  };
  // A page that asks keep() only while lines are picked (the journey maps) is told the picked families' lines, so
  // picking Hiam, Wunder, Berg or Zbytovsky narrows it to that family's people too.
  const famLines = () => {
    const st = window.FFExplore && FFExplore.state ? FFExplore.state() : null; if (!st || st.p || st.l) return [];
    const ks = st.cmp ? st.cmp : (st.b ? [st.b] : []);
    if (!ks.length || !ks.every((k) => fkeys.indexOf(k) >= 0)) return [];
    const r = []; ks.forEach((k) => (out.find((o) => o.key === k).lines || []).forEach((l) => r.push(k + '|' + l.key))); return r;
  };
  ['FFLines', 'FFExplore'].forEach((name) => {
    let v = window[name];
    const fix = (x) => {
      if (x && typeof x.keep === 'function' && !x.keep.ffSides) { x.keep = wrap(x.keep); x.keep.ffSides = 1; }
      if (x && name === 'FFLines' && typeof x.active === 'function' && !x.active.ffSides) { const a = x.active; x.active = function () { const r = a.apply(this, arguments); return r && r.length ? r : famLines(); }; x.active.ffSides = 1; }
      return x;
    };
    if (v) { fix(v); return; }
    Object.defineProperty(window, name, { configurable: true, enumerable: true, get: () => v, set: (x) => { v = fix(x); } });
  });
  window.FF_SIDE.fams = fams;
  // The journey maps (Map of moves layers: JM_DATA) colour and filter by family: each journey takes the family of its
  // people, or, with no people listed, the one family its surnames belong to; the map key gets all four families.
  const sur = {}, note = (w, k) => { w = String(w || '').toLowerCase().normalize('NFD').replace(/[^a-z]/g, ''); if (w.length > 2) (sur[w] = sur[w] || {})[k] = 1; };
  P.forEach((p) => { if (p && p.n && fkeys.indexOf(fam[p.id]) >= 0) note(last(p.n), fam[p.id]); });
  out.forEach((o) => o.lines.forEach((l) => String(l.label || '').split(/[^A-Za-zÀ-ž]+/).forEach((w) => note(w, o.key))));
  const byName = (t) => { const f = []; String(t || '').split(/[^A-Za-zÀ-ž]+/).forEach((w) => { const m = sur[w.toLowerCase().normalize('NFD').replace(/[^a-z]/g, '')]; const k = m && Object.keys(m); if (k && k.length === 1 && f.indexOf(k[0]) < 0) f.push(k[0]); }); return f; };
  const maps = (d) => {
    if (!d || !Array.isArray(d.journeys) || !d.groups || Array.isArray(d.groups) || d.ffSides) return d;
    const set = (j, k) => { if (k === j.group) return; const o = j.group; j.group = k; if (typeof j.groups === 'string') j.groups = k; else if (Array.isArray(j.groups)) j.groups = j.groups.map((x) => (x === o ? k : x)); };
    const open = [], tally = {};
    d.journeys.forEach((j) => {
      if (!j || sides.indexOf(j.group) < 0) return;
      let f = (j.pids || []).length ? fams(j.pids, j.group).filter((k) => fkeys.indexOf(k) >= 0) : [];
      if (!(j.pids || []).length) f = byName(j.title + ' ' + (Array.isArray(j.people) ? j.people.map((x) => (x && (x.n || x.name)) || x).join(' ') : (j.people || '')));
      if (f.length === 1) { (tally[j.group] = tally[j.group] || {})[f[0]] = (tally[j.group][f[0]] || 0) + 1; set(j, f[0]); }
      else if (!f.length && !(j.pids || []).length) open.push([j, j.group]);
    });
    // a journey that names nobody in the tree (early settlers on a Volga map) goes with the family that most of this map's
    // journeys from the same side went to
    open.forEach(([j, g]) => { const t = tally[g] || {}, k = Object.keys(t).sort((a, b) => t[b] - t[a])[0]; if (k) set(j, k); });
    const g = {}; out.forEach((o) => { if (d.groups[o.key] || d.journeys.some((j) => j && j.group === o.key)) g[o.key] = [o.name, o.color]; });
    Object.keys(d.groups).forEach((k) => { if (!g[k] && fkeys.indexOf(k) < 0) g[k] = d.groups[k]; });
    d.groups = g; d.ffSides = 1; return d;
  };
  // run fn on window[name] once its data file sets it (after branch-share.js has cut it)
  const after = (name, fn) => {
    const dsc = Object.getOwnPropertyDescriptor(window, name);
    if (dsc && 'value' in dsc) { fn(dsc.value); return; }
    if (dsc && !dsc.configurable) return;
    let v;
    Object.defineProperty(window, name, { configurable: true, enumerable: true,
      get: () => (dsc && dsc.get ? dsc.get() : v),
      set: (x) => { if (dsc && dsc.set) { dsc.set(x); fn(dsc.get()); } else { v = x; fn(v); } } });
    if (dsc && dsc.get && dsc.get()) fn(dsc.get());
  };
  after('JM_DATA', maps);
  // Discoveries (Halley 19 Dec: "carried onto the other pages"): its records name a side; each takes the family of its
  // people (or, with none, of its surnames), and the page's own family list gains the two new families.
  const one = (f, b) => (f.length && fkeys.indexOf(f[0]) >= 0 ? f[0] : b);
  const reKey = (x, b, ids, text) => { if (sides.indexOf(b) < 0) return b; const f = ids && ids.length ? fams(ids, b).filter((k) => fkeys.indexOf(k) >= 0) : []; return one(f.length ? f : byName(text), b); };
  after('DISCOVERY_PEOPLE', (d) => (d || []).forEach((p) => { if (p && p.br) p.br = reKey(p, p.br, [p.id], p.n); }));
  // (DISCOVERY_CROSSINGS stay keyed by side: Across the ocean builds its map from them and the map step above re-keys it)
  after('DISCOVERY_STORIES', (d) => (d || []).forEach((x) => { if (x && x.b) { const n = reKey(x, x.b, x.who, x.t + ' ' + x.d); if (Array.isArray(x.branches)) x.branches = x.branches.map((k) => (k === x.b ? n : k)); x.b = n; } }));
  after('DISCOVERY_MOVES', (d) => (d || []).forEach((m) => { if (Array.isArray(m) && sides.indexOf(m[0]) >= 0) m[0] = reKey(m, m[0], null, m[5]); }));
  after('FAMILY_FUN_FACTS', (d) => (d || []).forEach((x) => { if (x && x.b) x.b = reKey(x, x.b, null, x.t + ' ' + (x.pre || '')); }));
  const only = FFShare.only;   // a page's own family table ([key, name] pairs, as Discoveries has) gains Wunder after Hiam etc.
  FFShare.only = function (list, key) {
    const r = only.apply(this, arguments);
    if (Array.isArray(list) && list.length && Array.isArray(list[0]) && typeof list[0][0] === 'string' && typeof list[0][1] === 'string' && !list.ffSides) {
      const o = list.slice(); list.length = 0;
      o.forEach((x) => { list.push(x); const n = out.findIndex((y) => y.key === x[0]); if (n >= 0 && n % 2 === 0 && out[n + 1]) list.push([out[n + 1].key, out[n + 1].name].concat(x.slice(2))); });
      list.ffSides = 1;
    }
    return r;
  };
  try {   // their colours, for pages that colour by var(--family)
    const st = document.createElement('style'); st.id = 'branch-share-sides-colours';
    st.textContent = ':root{' + out.map((o) => '--' + o.key + ':' + o.color).join(';') + '}';
    (document.head || document.documentElement).appendChild(st);
  } catch (e) {}
  // Halley, 19 Dec 2026 (postcard scan showed only Hiam and Berg coloured): a side view opens on all four families. A family
  // choice saved on the full archive (localStorage) must not narrow it, so this tab gets its own starting choice, Everyone,
  // unless the visitor already picked something in this side view. A choice of exactly the two sides also means Everyone here.
  try {
    const base = location.pathname.replace(/[^/]*$/, ''), vk = 'ff-visit:ff-explore:' + base;
    let v = null; try { v = JSON.parse(sessionStorage.getItem(vk) || 'null'); } catch (e) { v = null; }
    const both = v && Array.isArray(v.cmp) && v.cmp.length === 2 && FFShare.keys.every((k) => v.cmp.indexOf(k) >= 0);
    if (!v || both) {
      sessionStorage.setItem(vk, '{}');
      sessionStorage.setItem('ff-visit:ff-family-lines:' + base, JSON.stringify({ branches: known.slice(), lines: [] }));
    }
  } catch (e) { /* storage off: nothing saved to narrow it either */ }
  }
})();
</script>
'''


def sides_hook(s):
    cols = {}
    m = re.search(r"const BRANCHES = \{(.*?)\n    \};", s, re.S)
    if m:
        for k, c in re.findall(r"(\w+): \{\s*name: ['\"][^'\"]*['\"],\s*color: ['\"](#[0-9A-Fa-f]{6})['\"]", m.group(1)):
            cols[k.lower()] = c
    return SIDES_HOOK.replace('__COLOURS__', json.dumps(cols))


def wheel_generation(s, p):
    """Hooks the generation view needs in the Wheel page: a colour per grandparent line and the centre's name.
    With no share link (or no generation view) nothing is set and the page draws exactly as before."""
    s = re.sub(r'<script id="branch-share-sides">.*?</script>\n', '', s, count=1, flags=re.S)
    # before the blocks explore_nav_14dec.py owns (it puts its EXPLORE-NAV-14DEC block right after the EXPLORE-NAV-FL
    # comment), never inside or between them, so that tool's --check stays clean
    i = min([x for x in (s.find('<!-- EXPLORE-NAV-FL '), s.find('<!-- EXPLORE-NAV-14DEC -->')) if x >= 0] or [-1])
    if i < 0:
        i = s.find('<script src="/assets/engine/explore/')
    if i < 0:
        sys.exit(f'{p}: explore.js tag not found')
    s = s[:i] + sides_hook(s) + s[i:]
    if 'FF_WHEEL_BANDS' in s.split('<script id="branch-share-wheel">')[-1].split('</script>', 1)[-1]:
        return s
    s = once(s, "        const base = (BRANCHES[bKey] && BRANCHES[bKey].color) || '#6B7280';",
             "        const base = (window.FF_WHEEL_COLOUR && FF_WHEEL_COLOUR(slot.ahn)) || (BRANCHES[bKey] && BRANCHES[bKey].color) || '#6B7280';", p, 'wheel line colour')
    s = once(s, ".text(p.private ? (+p.ahn === WHEEL_HOME && WHEEL_HOME > 1 ? 'Family' : 'Private') : '');",
             ".text(p.private ? (+p.ahn === WHEEL_HOME && WHEEL_HOME > 1 ? (window.FF_HUB_NAME || 'Family') : 'Private') : '');", p, 'wheel hub name')
    s = once(s, "(+targetAhn === WHEEL_HOME && WHEEL_HOME > 1 ? 'Their family' : 'Private')",
             "(+targetAhn === WHEEL_HOME && WHEEL_HOME > 1 ? (window.FF_HUB_NAME || 'Their family') : 'Private')", p, 'wheel nav hub name')
    s = once(s, "        bands: Object.keys(BRANCHES).map((k) => [BRANCHES[k].name, BRANCHES[k].color]),\n        band: (p) => Math.max(0, Object.keys(BRANCHES).indexOf(getBranchForSlot(p.ahn))) },",
             "        bands: window.FF_WHEEL_BANDS || Object.keys(BRANCHES).map((k) => [BRANCHES[k].name, BRANCHES[k].color]),\n"
             "        band: (p) => window.FF_WHEEL_BAND ? FF_WHEEL_BAND(p) : Math.max(0, Object.keys(BRANCHES).indexOf(getBranchForSlot(p.ahn))) },", p, 'wheel branch lens')
    s = once(s, '<h2 class="font-serif text-2xl font-semibold text-ink mt-1.5">Private</h2>',
             '<h2 class="font-serif text-2xl font-semibold text-ink mt-1.5">${+ahn === WHEEL_HOME && window.FF_HUB_NAME ? escapeHtml(FF_HUB_NAME) : \'Private\'}</h2>'
             '${+ahn === WHEEL_HOME && window.FF_HUB_NAME && p.rel ? `<p class="text-sm text-ink mt-1">${escapeHtml(p.rel)}</p>` : \'\'}', p, 'wheel centre card name')
    # a two-word centre name ("Hiam children") goes on two lines so it fits the small centre on a phone
    s = once(s, "            .text(p.private ? (+p.ahn === WHEEL_HOME && WHEEL_HOME > 1 ? (window.FF_HUB_NAME || 'Family') : 'Private') : '');\n",
             "            .text(p.private ? (+p.ahn === WHEEL_HOME && WHEEL_HOME > 1 ? (window.FF_HUB_NAME || 'Family') : 'Private') : '');\n"
             "          if (p.private && +p.ahn === WHEEL_HOME && WHEEL_HOME > 1 && / /.test(window.FF_HUB_NAME || '')) {\n"
             "            const hubT = labelG.select('text.wedge-label[data-ahn=\"' + d.ahn + '\"]').text('');\n"
             "            FF_HUB_NAME.split(' ').forEach((w, i, a) => hubT.append('tspan').attr('x', 0).attr('dy', i ? '1.15em' : (-(a.length - 1) * 0.575) + 'em').text(w));\n"
             "          }\n", p, 'wheel hub two lines')
    return s


def sides_page(s, cols_from):
    """Any other page of a side view (Halley 19 Dec 2026: "make sure it is carried onto the other pages, too"): the same
    split, so the family picker, the colour key and every page's filters show the four families. Placed like the Wheel's."""
    s = re.sub(r'<script id="branch-share-sides">.*?</script>\n', '', s, count=1, flags=re.S)
    m = re.search(r'<script src="[^"]*branch-share\.js"[^>]*></script>', s)   # before it: outside every block explore_nav owns
    if not m:
        return s
    return s[:m.start()] + sides_hook(cols_from) + s[m.start():]


SIDES_SKIP = re.compile(r'^(wheel|share|share-branches)\.html$|^wheel-[0-9a-f]{12}\.html$')


def refresh_sides():
    """--sides: refresh the Wheel hook and put the sides script on every page that has the family picker. Leaves the other
    hooks alone (a full run stops on index.html's wn-log, a pre-existing drift)."""
    w = ROOT / 'wheel.html'
    ws = w.read_text(encoding='utf-8')
    ws2 = re.sub(r'<script id="branch-share-wheel">.*?</script>\n', lambda m: wheel_hook(), ws, count=1, flags=re.S)
    ws2 = wheel_generation(ws2, 'wheel.html')
    changed = [(w, ws2)] if ws2 != ws else []
    for page in sorted(ROOT.glob('*.html')):
        if SIDES_SKIP.search(page.name):
            continue
        s = page.read_text(encoding='utf-8')
        if '<!-- EXPLORE-NAV-14DEC -->' not in s or 'branch-share.js' not in s:
            continue
        t = sides_page(s, ws2)
        if t != s:
            changed.append((page, t))
    if not CHECK:
        for page, t in changed:
            page.write_text(t, encoding='utf-8')
    print(('would change' if CHECK else 'changed'), len(changed), 'pages:', ', '.join(p.name for p, _ in changed) or '-')
    if CHECK and changed:
        sys.exit(1)


def wheel_hook():
    return (WHEEL_HOOK.replace('__NAMES__', json.dumps(share_names(), ensure_ascii=False, sort_keys=True))
            .replace('__KIDS__', json.dumps(share_kids(), ensure_ascii=False)))


def share_kids():
    """Brothers and sisters to name on share links: [{parents: [pid, pid], children: [{pid} or {n: first name}]}]."""
    f = ROOT / 'tools' / 'branch_share_names.json'
    if not f.exists():
        return []
    return [{'parents': g['parents'], 'children': [{'pid': c['pid']} if 'pid' in c else {'n': c['n']} for c in g['children']]}
            for g in json.loads(f.read_text(encoding='utf-8')).get('families', [])]


def share_names():
    """Living people the keeper chose to name on share links: {pid: {name, given, surname, sex}}. Name only; the keeper's
    sheet must say Share publicly = Yes for each. No file = nobody living is named."""
    f = ROOT / 'tools' / 'branch_share_names.json'
    if not f.exists():
        return {}
    d = json.loads(f.read_text(encoding='utf-8'))
    return {k: {x: v[x] for x in ('name', 'given', 'surname', 'sex') if x in v} for k, v in d.get('people', {}).items()}


STORYMAP_HOOK = r'''<script id="branch-share-storymap">
/* Share just these branches (branch-share.js): the overview's crossings and trunks keep only the shared branches.
   (BRANCH_META, ALL_MIGRATIONS and FAMILY_LORE are cut where they are defined: the page starts before this runs.) */
(function () {
  if (!window.FFShare || !FFShare.on) return;
  FFShare.only(OV_WAVES);
  FFShare.drop(OV_TRUNK);
})();
</script>
'''


# Whichever of BRANCH_META and state is declared second fixes the start branch (the order differs by archive).
SM_STATE = "try { if (!BRANCH_META[state.branch]) state.branch = FFShare.keys.find((b) => BRANCH_META[b]) || state.branch; } catch (e) {}"


def sm_cut(s, p, decl, close, call):
    i = s.find(decl)
    if i < 0 or s.count(decl) != 1:
        sys.exit(f'{p}: {decl.strip()} not found once')
    j = s.find(close, i)
    if j < 0:
        sys.exit(f'{p}: end of {decl.strip()} not found')
    j += len(close)
    return s[:j] + f"    if (window.FFShare && FFShare.on) {call}   // branch-share.js: before the page starts\n" + s[j:]


def storymap(s, p):
    s = resub(s, r"(const SHAREABLE_BRANCHES = \[[^\]]*\])(;)", r"\1.filter((b) => !window.FFShare || FFShare.has(b))\2", p, 'storymap shareable')
    s = resub(s, r"const startBranch = urlBranch \|\| \(saved \? saved\.branch : '(\w+)'\);",
              r"const startBranch = urlBranch || (saved ? saved.branch : (window.FFShare && FFShare.on ? FFShare.keys[0] : '\1'));", p, 'storymap start')
    if "Switch all four branches on for the whole story.'" in s:   # not in every archive
      s = once(s, "'The ocean crossings in these branches, oldest first. Switch all four branches on for the whole story.'",
             "'The ocean crossings in these branches, oldest first.' + (" + "(window.FFShare && FFShare.on)" + " ? '' : ' Switch all four branches on for the whole story.')", p, 'storymap ov some')
    share = "(window.FFShare && FFShare.on)"
    s = once(s, "(branches.length === Object.keys(BRANCH_META).length ? 'All four branches' :",
             f"(branches.length === Object.keys(BRANCH_META).length && !{share} ? 'All four branches' :", p, 'storymap tl eyebrow')
    s = once(s, "${all ? 'All four branches' : (lk.length", "${all && !" + share + " ? 'All four branches' : (lk.length", p, 'storymap ov title')
    s = once(s, "${all ? OV_LINE : (lk.length", "${all && !" + share + " ? OV_LINE : (lk.length", p, 'storymap ov line')
    s = once(s, "${all ? `<span style=\"", "${all && !" + share + " ? `<span style=\"", p, 'storymap ov summary')
    s = once(s, "all.title = state.view === 'timeline' ? 'Show all four branches on the Timeline' : 'Show all four branches on one map';",
             "all.title = (state.view === 'timeline' ? 'Show all four branches on the Timeline' : 'Show all four branches on one map').replace('all four', " + share + " ? 'all the shared' : 'all four');",
             p, 'storymap all title')
    s = sm_cut(s, p, '\n    const BRANCH_META = {', '\n    };\n', '{ FFShare.drop(BRANCH_META); ' + SM_STATE + ' }')
    s = sm_cut(s, p, '\n    const ALL_MIGRATIONS = [', '\n    ];\n', 'FFShare.only(ALL_MIGRATIONS, (m) => m.branch);')
    s = sm_cut(s, p, '\n    const FAMILY_LORE = [', ';\n', 'FFShare.only(FAMILY_LORE);')
    s = sm_cut(s, p, '\n    const state = {', '\n    };\n', '{ ' + SM_STATE + ' }')
    return resub(s, r"(\n    const OV_WAVES = .*?\n  </script>\n)", lambda m: m.group(1) + STORYMAP_HOOK, p, 'storymap hook place', re.S)


def cards(s, p):
    # trading cards: the decks, cards and branch pills of the shared branches only
    return once(s, '/*CARDS-END*/', '/*CARDS-END*/\n  if (window.FFShare && FFShare.on) { FFShare.drop(BR); FFShare.drop(CARDS, (c) => c.b); '
                'FFShare.only(CARD_DECKS, (d) => d.k); }   // branch-share.js', p, 'cards cut')


HOOKS = {'calendar.html': calendar, 'cards.html': cards, 'places.html': places, 'across.html': across, 'discoveries.html': discoveries,
         'index.html': index, 'wheel.html': wheel, 'storymap.html': storymap}


def main():
    tag = f'<script src="{ENGINE}" data-branches="{branches()}"></script>'
    changed = []
    for page in sorted(ROOT.glob('*.html')):
        name = page.name
        if SKIP.search(name):
            continue
        s = page.read_text(encoding='utf-8')
        t = s
        if 'src="' + ENGINE + '"' not in s:
            i = s.find('<script')
            if i < 0 or i > s.find('</head>'):
                print(f'note: {name} has no script in <head> (a plain built page): left as it is')
                continue
            s = s[:i] + tag + '\n' + s[i:]
        if name in HOOKS and 'FFShare' not in t and 'data-ffs-picker' not in t:   # already hooked: leave it
            s = HOOKS[name](s, name)
        elif name == 'wheel.html' and '<script id="branch-share-wheel">' in s:   # refresh the Wheel hook (names file, hook changes)
            s = re.sub(r'<script id="branch-share-wheel">.*?</script>\n', lambda m: wheel_hook(), s, count=1, flags=re.S)
            s = wheel_generation(s, name)
        if s != t:
            changed.append((page, s))
    if not CHECK:   # nothing is written unless every page went through
        for page, s in changed:
            page.write_text(s, encoding='utf-8')
    changed = [p.name for p, _ in changed]
    print(('would change' if CHECK else 'changed'), len(changed), 'pages:', ', '.join(changed) or '-')


if __name__ == '__main__':
    refresh_sides() if '--sides' in sys.argv else main()
