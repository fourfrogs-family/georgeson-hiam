#!/usr/bin/env python3
"""Founder QC item 22 (24 Dec 2026): Wheel search finds the whole family, not only direct ancestors.

Same file in all three archives. Edits wheel.html only (the share pages keep their own branch-limited search).
- Searches every brother, sister, half-sibling and child already named on a public Wheel card (FAMILY), and,
  where the archive has the whole family tree (whole-family-data.js, loaded on the first search), every other
  relative who is not living: aunts, uncles, cousins and in-laws.
- Each result says how the person is related and goes somewhere real: the card that lists them (the slice of the
  ancestor they belong to), or their row in "Everyone in the family tree". Never another ancestor's profile by
  name likeness, never an invented profile.
- Living people, and relatives of a private ancestor, are never searched. Namesakes stay separate (name + years).
Idempotent; --check exits 1 if anything would change.
"""
import sys, pathlib

MARK = '/* FAMILY-SEARCH-24DEC */'
HELPER = MARK + r'''
    // Founder QC item 22: relatives who are not direct ancestors. Built once; living people and the families of private
    // ancestors are never included. Each entry keeps the card (ahn) or family-tree row (wf) it opens.
    let ffRelCache = null, ffWfAsked = false;
    function ffRelatives(plainS) {
      if (ffRelCache && (ffRelCache.wf || !window.FF_WHOLE_FAMILY)) return ffRelCache.list;
      const out = [], byKey = new Map();
      const keyOf = (n, y) => plainS(n).replace(/\s+/g, ' ').trim() + '|' + String(y || '').trim();
      const anc = new Set(Object.values(ANCESTORS).map(p => keyOf(p.name, p.lifespan)));
      const fam = (typeof FAMILY !== 'undefined' && FAMILY) || {};
      const W = window.FF_WHOLE_FAMILY, wf = new Map();
      if (W && W.people) W.people.forEach(p => { if (!p.lv && !p.ahn) { const k = keyOf(p.n, p.y); if (!wf.has(k)) wf.set(k, []); wf.get(k).push(p); } });
      const LAB = { s: 'Sibling of', h: 'Half-sibling of', k: 'Child of' };
      Object.keys(fam).map(Number).sort((a, b) => a - b).forEach(n => {
        const A = ANCESTORS[n]; if (!A || A.private) return;
        ['s', 'h', 'k'].forEach(t => (fam[n][t] || []).forEach(x => {
          if (x.a || /&\s*siblings/i.test(x.n)) return;
          if (n <= 7 && !/\d{4}/.test(String(x.y || ''))) return;   // 06 H-fs-a: an undated close relative may be living; never searchable
          const k = keyOf(x.n, x.y); if (anc.has(k) || byKey.has(k)) return;
          const w = (wf.get(k) || []).length === 1 ? wf.get(k)[0] : null;
          const e = { n: x.n, y: x.y || '', rel: (w && w.r) || (LAB[t] + ' ' + A.name), via: A.name, ahn: n, wf: w ? w.id : null };
          byKey.set(k, e); out.push(e);
        }));
      });
      wf.forEach((ps, k) => { if (byKey.has(k)) return; ps.forEach(p => out.push({ n: p.n, y: p.y || '', rel: p.r || 'In the family tree', via: null, ahn: null, wf: p.id })); });
      out.forEach(e => { e.hay = ' ' + plainS(e.n + ' ' + e.y) + ' '; });
      ffRelCache = { list: out, wf: !!W };
      return out;
    }
    function ffWholeFamilyLoad() {
      if (ffWfAsked || window.FF_WHOLE_FAMILY || !document.querySelector('meta[name="ff-whole-family"]')) return;
      ffWfAsked = true;
      const s = document.createElement('script'); s.src = 'whole-family-data.js';
      s.onload = () => { ffRelCache = null; if (state.searchQuery) handleSearch(state.searchQuery); };
      document.head.appendChild(s);
    }
    function ffOpenRelative(i) {
      const e = (ffRelCache && ffRelCache.list || [])[i]; if (!e) return;
      document.getElementById('search-results').classList.add('hidden');
      if (e.ahn) { selectAncestor(e.ahn, true); setTimeout(() => ffShowRow(e.n), 60); } else if (e.wf) location.href = 'family.html#' + encodeURIComponent(e.wf);
    }
    // 06 F-fs-b: on a long card the relatives fold under "Family details"; open it and mark the person's row
    function ffShowRow(name) {
      const root = document.querySelector('.wc-card') || document.getElementById('dossier-content') || document.getElementById('dossier'); if (!root) return;
      const want = name.replace(/\s+/g, ' ').trim();
      const find = () => [...root.querySelectorAll('li, button, a, span, div, p')].filter(el => el.offsetParent !== null && el.textContent.replace(/\s+/g, ' ').includes(want))
        .sort((a, b) => a.textContent.length - b.textContent.length)[0];
      let row = find();
      if (!row) { const go = root.querySelector('[data-wc-go="family"]'); if (go) go.click(); root.querySelectorAll('.wc-more-k').forEach(b => { const r = b.previousElementSibling; if (r) r.hidden = false; b.remove(); }); row = find(); }
      if (!row) return;
      row.style.outline = '3px solid #351f38'; row.style.outlineOffset = '2px'; row.scrollIntoView({ block: 'center' });
      setTimeout(() => { row.style.outline = ''; row.style.outlineOffset = ''; }, 4000);
    }
'''

OLD_HEAD = "    function handleSearch(query) {\n"
OLD_SORT = "      matches.sort((a, b) => a.gen - b.gen || a.ahn - b.ahn);\n\n      if (matches.length === 0) {\n        dropdown.innerHTML = `<div class=\"px-3 py-2.5 text-xs text-muted\">No matching ancestors found.</div>`;\n      } else {\n        dropdown.innerHTML = matches.slice(0, 20).map(p => {"
NEW_SORT = """      matches.sort((a, b) => a.gen - b.gen || a.ahn - b.ahn);
      ffWholeFamilyLoad();
      const relList = ffRelatives(plainS);
      const rels = [];
      relList.forEach((e, i) => { if (words.every((wd) => e.hay.includes(wd.length <= 1 ? ' ' + wd + ' ' : wd))) rels.push(i); });
      const relHtml = rels.slice(0, 20).map(i => { const e = relList[i];
        return `<button type="button" class="w-full text-left px-3 py-2 hover:bg-parchment transition-colors" onclick="ffOpenRelative(${i})">
              <div class="text-xs font-medium text-ink truncate">${escapeHtml(e.n)}${e.y ? ` <span class="text-muted font-normal">${escapeHtml(e.y)}</span>` : ''}</div>
              <div class="text-[10px] text-muted truncate">${escapeHtml(e.rel)}${e.ahn ? ` &bull; on ${escapeHtml(e.via)}’s card` : ' &bull; in Everyone in the family tree'}</div>
            </button>`; }).join('');
      const relHead = rels.length ? `<div class="px-3 pt-2 pb-1 text-[10px] uppercase tracking-wide text-muted" role="presentation">Other family${rels.length > 20 ? ` (first 20 of ${rels.length})` : ''}</div>` : '';

      if (matches.length === 0 && rels.length === 0) {
        dropdown.innerHTML = `<div class="px-3 py-2.5 text-xs text-muted">Nobody by that name in this family yet.</div>`;
      } else if (matches.length === 0) {
        dropdown.innerHTML = relHead + relHtml;
      } else {
        dropdown.innerHTML = matches.slice(0, 20).map(p => {"""
OLD_TAIL = "          `;\n        }).join('');\n      }\n      dropdown.classList.remove('hidden');\n      applyVisualStates();\n    }\n"
NEW_TAIL = "          `;\n        }).join('') + relHead + relHtml;\n      }\n      dropdown.classList.remove('hidden');\n      applyVisualStates();\n    }\n"


def patch(root):
    p = root / 'wheel.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        assert s.count(OLD_HEAD) == 1 and s.count(OLD_SORT) == 1 and s.count(OLD_TAIL) == 1, 'wheel.html search block changed'
        s = s.replace(OLD_HEAD, HELPER + OLD_HEAD).replace(OLD_SORT, NEW_SORT).replace(OLD_TAIL, NEW_TAIL)
    if (root / 'whole-family-data.js').exists() and '<meta name="ff-whole-family"' not in s:
        s = s.replace('</head>', '<meta name="ff-whole-family" content="1">\n</head>', 1)
    if s != o:
        if '--check' in sys.argv: print('would change wheel.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched wheel.html')
    else:
        print('wheel.html already up to date')


if __name__ == '__main__':
    patch(pathlib.Path(__file__).resolve().parent.parent)
