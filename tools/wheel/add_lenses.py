"""Wheel: more ways to colour it. "Colour by" becomes one menu: Branch, Country, then the lenses in WHEEL_LENSES.
Each lens is one entry; delete an entry to drop that option for a family whose data makes it dull.
python3 -I tools/wheel/add_lenses.py wheel.html OUT.html [--trial]"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
import os, re, json
def story_people(page_dir, wheel_text):
    sm = open(os.path.join(page_dir, 'storymap.html'), encoding='utf-8').read()
    m = re.search(r'const FAMILY_LORE\s*=\s*', sm)
    lore, _ = json.JSONDecoder().raw_decode(sm[m.end():])
    known = set(re.findall(r'"pid": "(P\d{3})"', wheel_text))
    out = {}
    for x in lore:
        ids = list(x.get('who') or []) or re.findall(r'P\d{3}', (x.get('f') or '').split('_')[0])
        for i in ids:
            if i in known:
                out.setdefault(i, []).append(x['title'])
    global STORY_TEXT
    used = set(t for v in out.values() for t in v)
    STORY_TEXT = {x['title']: {'y': x.get('year'), 'p': x.get('place', ''), 'd': x.get('desc', '')} for x in lore if x['title'] in used}
    return out
def star_signs(page_dir):
    """Sun sign per person ID, worked out by tools/build_discoveries.py (z = [sun, moon]; a pair = one of two)."""
    d = open(os.path.join(page_dir, 'discoveries-data.js'), encoding='utf-8').read()
    m = re.search(r'window\.DISCOVERY_PEOPLE\s*=\s*', d)
    people, _ = json.JSONDecoder().raw_decode(d[m.end():])
    return {x['id']: x['z'][0] for x in people if x.get('z')}
def fill_signs(text):
    a, b = '/*STAR-SUN-START*/', '/*STAR-SUN-END*/'
    z = star_signs(os.path.dirname(os.path.abspath(src)) or '.')
    return text[:text.index(a) + len(a)] + json.dumps(z) + text[text.index(b):], len(z)
def fill_stories(text):
    a, b = '/*STORY-PEOPLE-START*/', '/*STORY-PEOPLE-END*/'
    sp = story_people(os.path.dirname(os.path.abspath(src)) or '.', text)
    text = text[:text.index(a) + len(a)] + json.dumps(sp, ensure_ascii=False) + text[text.index(b):]
    a2, b2 = '/*STORY-TEXT-START*/', '/*STORY-TEXT-END*/'
    text = text[:text.index(a2) + len(a2)] + json.dumps(STORY_TEXT, ensure_ascii=False).replace('</', '<\\/') + text[text.index(b2):]
    return text, len(sp)
HAS = 'WHEEL_LENSES' in s
def swap(old, new):
    global s
    if s.count(old) != 1:
        sys.exit('Wheel page has changed; could not find exactly one of: ' + old.strip()[:70])
    s = s.replace(old, new)

if HAS:
    a = s.index('\n  <!-- More ways to colour the wheel.')
    s = s[:a] + '</body>' + s[s.index('</body>') + 7:]
else:
  swap("      colorMode: 'branch',   // 'branch' or 'country'\n",
       "      colorMode: 'branch',   // 'branch' or 'country'\n      lens: null,            // a key from WHEEL_LENSES when the wheel is coloured by something else\n")
  swap("""      if (state.colorMode === 'branch') {
          const bKey = getBranchForSlot(slot.ahn);""",
       """      if (state.lens) return lensFill(p);
        if (state.colorMode === 'branch') {
          const bKey = getBranchForSlot(slot.ahn);""")
  swap("""      if (eg <= 2) return '#4A514D';
        if (eg === 3) return '#FFFFFF';""",
       """      if (eg <= 2) return '#4A514D';
        if (state.lens) return lensText(p);
        if (eg === 3) return '#FFFFFF';""")
  swap("""        <!-- Color Mode Toggle -->
          <div class="whb-seg">""",
       """        <!-- Colour by: one menu. The two original buttons stay in the page, hidden, and the menu presses them. -->
          <label class="whb-box" style="gap:6px;cursor:pointer"><span style="font:600 10px/1 Inter,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#6B736E;white-space:nowrap">Colour by</span>
            <select id="color-by" aria-label="Colour the wheel by" style="border:0;background:transparent;font:600 12px/1.6 Inter,system-ui,sans-serif;color:#1E2421;cursor:pointer;outline:none;max-width:170px"></select></label>
          <div class="whb-seg" style="display:none">""")
BLOCK = r'''
  <!-- More ways to colour the wheel. One entry per lens: remove an entry to drop that option. -->
  <script>
    const LENS_BLANK = '#EFEBE2';   // nothing known, or a living person
    // a birth year only when the date is not an estimate (c., about, before, after ...)
    const lensExactYear = (p) => { const b = String(p.birthDate || '').trim(); if (!b || /^(c\.|ca\.?|about|abt\.?|circa|before|after|bef\.?|aft\.?|~)/i.test(b)) return null; const m = /(\d{4})/.exec(b); return m ? +m[1] : null; };
    const lensYear = (p) => { const m = /(\d{4})/.exec(p.birthDate || '') || /(\d{4})/.exec(p.lifespan || ''); return m ? +m[1] : null; };
    // Which Wheel people have a family story, worked out from the stories on the StoryMap. Refreshed by this tool.
    const STORY_PEOPLE = /*STORY-PEOPLE-START*/{}/*STORY-PEOPLE-END*/;
    // The stories themselves (year, place, text), copied from the StoryMap by this tool so a person's page can show them.
    const STORY_TEXT = /*STORY-TEXT-START*/{}/*STORY-TEXT-END*/;
    // A person's page lists the family stories they appear in, oldest first, just above the "Share a photo" button.
    { const inner = renderDossier;
      renderDossier = function (ahn) {
        const out = inner.apply(this, arguments), p = ANCESTORS[ahn], box = document.getElementById('dossier-content');
        const titles = p && !p.private ? (STORY_PEOPLE[p.pid] || []).filter((t) => STORY_TEXT[t]) : [];
        const at = box && box.querySelector('.share-open-btn');
        if (!titles.length || !at) return out;
        const esc = (x) => String(x == null ? '' : x).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
        const sec = document.createElement('div');
        sec.id = 'dossier-stories'; sec.className = 'pt-4 border-t border-hairline';
        sec.innerHTML = `<h3 class="text-[10px] uppercase tracking-widest font-semibold text-muted" style="margin-bottom:8px">Family stories (${titles.length})</h3>` +
          titles.slice().sort((a, b) => (STORY_TEXT[a].y || 0) - (STORY_TEXT[b].y || 0)).map((t) => { const x = STORY_TEXT[t];
            return `<details style="border:1px solid #DDD6C8;border-radius:10px;background:#fff;margin-bottom:8px"><summary style="cursor:pointer;padding:10px 12px;font:600 13.5px/1.35 'Playfair Display',Georgia,serif;color:#1E2421"><span style="font:600 11px/1 Inter,system-ui,sans-serif;color:#B8860B;margin-right:8px">${esc(x.y)}</span>${esc(t)}</summary><div style="padding:0 12px 12px;font:400 13px/1.55 Inter,system-ui,sans-serif;color:#3A423E">${x.p ? `<div style="font-size:11px;color:#6B736E;margin-bottom:4px">${esc(x.p)}</div>` : ''}${esc(x.d)}</div></details>`; }).join('');
        (at.closest('div') || at).before(sec);
        return out;
      }; }
    // Sun signs by person ID (0 = Aries ... 11 = Pisces; a pair = the day could be either). Refreshed by this tool from discoveries-data.js.
    const STAR_SUN = /*STAR-SUN-START*/{}/*STAR-SUN-END*/;
    const STAR_NAMES = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'];
    const STAR_COLS = ['#C8553D', '#6E8B3D', '#E3C55A', '#3B6FA0', '#E07B39', '#4F7A4A', '#F0DC8C', '#274E78', '#A63A2A', '#8A9A5B', '#CDAE3C', '#6FA3C7'];   // fire reds, earth greens, air yellows, water blues
    // How long the family had been in North America when this person was born, counted along the line that had been there longest.
    // 0 = born overseas; 1 = born here to parents born overseas; 2 = a parent born here, grandparents overseas; and so on.
    // -1 = born here, but no parent on the wheel to count back through. null = birthplace not known.
    function lensUsGen(p, depth) {
      if (!p || !p.country || p.country === 'Unknown') return null;
      if (!/United States|Canada/.test(p.country)) return 0;
      if ((depth || 0) > 20) return -1;
      const ps = [ANCESTORS[p.ahn * 2], ANCESTORS[p.ahn * 2 + 1]].map((q) => lensUsGen(q, (depth || 0) + 1)).filter((g) => g !== null);
      if (!ps.length) return -1;
      return 1 + Math.max(...ps.map((g) => (g === -1 ? 1 : g)));   // a parent born here with no one behind them counts as at least one generation
    }
    // Could have met: everyone is judged against the person the visitor tapped (state.lensMeet = their place on the wheel).
    function lensMet(p) {
      const t = state.lensMeet ? ANCESTORS[state.lensMeet] : null;
      if (!t) return 6;
      if (p.pid === t.pid) return 0;
      const [b, d] = lensSpan(p), [tb, td] = lensSpan(t);
      if (b === null || tb === null) return 5;
      if ((d !== null ? d : b + 100) < tb) return 3;
      if (b > (td !== null ? td : tb + 100)) return 4;
      // sure when one was born during the other's known lifetime; only "perhaps" when it hangs on a death year we do not have
      if ((d !== null && tb >= b && tb <= d) || (td !== null && b >= tb && b <= td) || (d !== null && td !== null)) return 1;
      return 2;
    }
    // The menu: Branch first, then three sections. Country (built into the page) leads 'origin'.
    const LENS_GROUPS = [['origin', 'Where they came from'], ['when', 'When they lived'], ['who', 'Who they were'], ['know', 'What we know']];
    const WHEEL_LENSES = [
      // Branch, drawn as a colouring so its key pills work like every other key: tap one to see only that branch.
      // Hidden from the list: the menu's own "Branch" entry selects it.
      { key: 'branch', group: 'origin', hidden: true, quiet: -1, label: 'Branch', note: 'The four grandparent branches. Tap a colour to see only that branch.',
        bands: Object.keys(BRANCHES).map((k) => [BRANCHES[k].name, BRANCHES[k].color]),
        band: (p) => Math.max(0, Object.keys(BRANCHES).indexOf(getBranchForSlot(p.ahn))) },
      { key: 'crossed', group: 'origin', label: 'Who crossed the ocean', note: 'The ancestors who made the crossing themselves, those born in North America, and those who stayed in Europe.',
        bands: [['Crossed the ocean', '#2F5D8A'], ['Born in North America', '#C98B4A'], ['Stayed in Europe', '#7E9A6A'], ['Not known', LENS_BLANK]],
        band: (p) => p.emigrationYear ? 0 : /United States|Canada/.test(p.country || '') ? 1 : (p.country && p.country !== 'Unknown') ? 2 : 3 },
      { key: 'usgen', group: 'origin', label: 'Generation born in America', note: 'How long the family had been in North America when each ancestor was born, counted back along the line that had been here longest.',
        bands: [['Born overseas', '#B8C7D6'], ['Parents born overseas', '#F3E2BE'], ['Grandparents born overseas', '#E7C47E'], ['Great-grandparents born overseas', '#D6A040'], ['Family here 4 generations or more', '#8C5A22'], ['Born here, earlier family not traced', '#D9D3C7'], ['Birthplace not known', LENS_BLANK]],
        band: (p) => { const g = lensUsGen(p); return g === null ? 6 : g === -1 ? 5 : Math.min(4, g); } },
      { key: 'century', group: 'when', label: 'Century born', note: 'When each ancestor was born.',
        bands: [['1500s', '#3A2E5E'], ['1600s', '#5E4E90'], ['1700s', '#8D7DB9'], ['1800s', '#BFB4DA'], ['1900s', '#E4DFF0'], ['Not known', LENS_BLANK]],
        band: (p) => { const y = lensYear(p); return y === null ? 5 : Math.max(0, Math.min(4, Math.floor(y / 100) - 15)); } },
      { key: 'alive', group: 'when', litBands: [0], label: 'Alive in a year', note: 'Slide the year, or press play, to see who was living then.', year: true,
        bands: [['Alive', '#2E5E4E'], ['Not born yet', '#BCD2E8'], ['Had died', '#8F877B'], ['No dates', LENS_BLANK]],
        band: (p) => { const [b, d] = lensSpan(p); if (b === null) return 3; const y = state.lensYear; return y < b ? 1 : (d !== null ? y > d : y > b + 100) ? 2 : 0; } },
      { key: 'met', group: 'when', litBands: [0, 1, 2], label: 'Could have met', note: 'Tap anyone on the wheel to see who was alive at the same time as them.',
        dyn: () => { const t = state.lensMeet ? ANCESTORS[state.lensMeet] : null; return t ? t.name : ''; },
        bands: [['The person you tapped', '#1E2421'], ['Alive at the same time', '#2E7D6B'], ['Perhaps: no death year on record', '#A9D3C5'], ['Died before they were born', '#B9B2A6'], ['Born after they died', '#C9D3E6'], ['No dates', LENS_BLANK], ['Tap anyone on the wheel', '#DDE7E2']],
        band: (p) => lensMet(p) },
      // Age at becoming a parent: this person's age when their child on this line was born. Exact birth years only; when either
      // side is an estimate it gets its own pale band. A child whose details are private (living family) counts as not known,
      // so a living person's birth year can't be worked out from it.
      { key: 'parentage', group: 'when', label: 'Age at becoming a parent', note: 'How old each ancestor was when their child on this line was born. Only exact birth years are coloured by age; estimated dates have their own band.',
        bands: [['Under 25', '#DCEBEA'], ['25 to 29', '#A9D0CC'], ['30 to 34', '#6FAAA6'], ['35 to 39', '#3D7F7C'], ['40 or over', '#1F5552'], ['Estimated date', '#E2CB94'], ['Not known', LENS_BLANK]],
        band: (p) => { const c = ANCESTORS[Math.floor(p.ahn / 2)]; if (!c || c.private) return 6; const a = lensExactYear(c), b = lensExactYear(p); if (a === null || b === null) return (lensYear(c) !== null && lensYear(p) !== null) ? 5 : 6; const g = a - b; return g < 25 ? 0 : g < 30 ? 1 : g < 35 ? 2 : g < 40 ? 3 : 4; } },
      { key: 'age', group: 'when', label: 'Age at death', note: 'How long each ancestor lived.',
        bands: [['Under 40', '#F3E2BE'], ['40 to 59', '#E7C47E'], ['60 to 74', '#D6A040'], ['75 to 89', '#B0742A'], ['90 or more', '#754716'], ['Not known', LENS_BLANK]],
        band: (p) => { const a = p.ageAtDeath; return a === null || a === undefined || a === '' ? 5 : a < 40 ? 0 : a < 60 ? 1 : a < 75 ? 2 : a < 90 ? 3 : 4; } },
      { key: 'names', group: 'who', label: 'Shared first names', note: 'First names as the records spell them.', names: true, bands: [], band: () => 0 },
      { key: 'military', group: 'who', label: 'Served in the military', note: 'Ancestors with service on record, by the war or era of their first service.',
        bands: [['French & Indian War', '#5B3A29'], ['Revolution', '#8A3B3B'], ['War of 1812', '#B5544A'], ['Civil War', '#3B5B8C'], ['World War I', '#6E8B3D'], ['World War II era', '#2E5E4E'], ['Other', '#8C7BB5'], ['None', '#E9E4DA']],
        band: (p) => { const m = (p.military || [])[0]; if (!m) return 7; const c = String(m.conflict || ''); const i = ['French and Indian', 'American Revolution', '1812', 'Civil War', 'World War I', 'World War II'].findIndex((w) => c.includes(w)); return c.includes('World War II') ? 5 : i < 0 ? 6 : i; } },
      { key: 'signs', group: 'who', label: 'Star signs', note: 'Sun signs, for ancestors whose full birth date is on record. No birth times were recorded, so there are no rising signs.',
        sets: [
          { name: 'Signs', bands: STAR_NAMES.map((n, i) => [n, STAR_COLS[i]]).concat([['On the cusp', '#B9B2A6'], ['No full birth date', LENS_BLANK]]),
            band: (p) => { const z = STAR_SUN[p.pid]; return z === undefined ? 13 : Array.isArray(z) ? 12 : z; } },
          { name: 'Elements', bands: [['Fire', '#C8553D'], ['Earth', '#6E8B3D'], ['Air', '#E3C55A'], ['Water', '#3B6FA0'], ['On the cusp', '#B9B2A6'], ['No full birth date', LENS_BLANK]],
            band: (p) => { const z = STAR_SUN[p.pid]; return z === undefined ? 5 : Array.isArray(z) ? 4 : z % 4; } }],
        bands: [], band: () => 0 },
      // Switched off here: only 41 of 209 have an occupation and most say Farmer. Remove "hidden" for a family with richer data.
      { key: 'work', sparse: true, group: 'who', hidden: true, label: 'Occupation', note: 'What each ancestor did for a living, where a record says.',
        bands: [['Farming', '#6E8B3D'], ['Trade or craft', '#B0742A'], ['Other work', '#5E7A9A'], ['Not recorded', LENS_BLANK]],
        band: (p) => { const o = p.occupation || ''; return !o ? 3 : /farm|bonde|husmand|cottager|gaard|indsidder|inderste/i.test(o) ? 0 : /smith|maker|carpenter|mason|tailor|weaver|miller|mechanic|machinist|cooper|joiner/i.test(o) ? 1 : 2; } },
      { key: 'stories', sparse: true, group: 'know', label: 'Family stories', note: 'How many family stories each ancestor appears in.',
        bands: [['In 3 or more stories', '#7A5606'], ['In 2', '#B8860B'], ['In 1', '#E0C272'], ['No story yet', '#E9E4DA']],
        band: (p) => { const n = (STORY_PEOPLE[p.pid] || []).length; return n >= 3 ? 0 : n === 2 ? 1 : n === 1 ? 2 : 3; } },
      // Switched off 3 Dec 2026 (Halley): mostly repeated Proof and How much we have; keeps the menu near a dozen. Remove "hidden" to bring it back.
      { key: 'dates', group: 'know', hidden: true, label: 'Exact date, year only, or estimate', note: 'How exactly each ancestor\'s birth is known.',
        bands: [['Exact day', '#2A6652'], ['Month and year', '#5F9A84'], ['Year only', '#9DC4B2'], ['Estimate', '#E0C272'], ['No birth date', LENS_BLANK]],
        band: (p) => { const b = String(p.birthDate || '').trim(); return !b ? 4 : /^(c\.|ca\.?|about|abt\.?|circa|before|after|bef\.?|aft\.?|~)/i.test(b) ? 3 : /^\d{1,2} \S+ \d{4}$/.test(b) ? 0 : /^[A-Za-z]+ \d{4}$/.test(b) ? 1 : /^\d{4}$/.test(b) ? 2 : 3; } },
      { key: 'proof', group: 'know', quiet: -1, label: 'Proof', note: 'How sure the link to today\'s family is.',
        bands: [['Proven by records', '#3F6B57'], ['Probable', '#DDBB5C'], ['Working theory', '#D58A5A'], ['Educated guess', '#B5544A']],
        band: (p) => ({ 'Probable': 1, 'Working Theory': 2, 'Educated Guess': 3 })[p.uncertainty] || 0 },
      { key: 'twice', sparse: true, group: 'know', hidden: true, label: 'Twice in the tree', note: 'The family descends from these ancestors by two different lines, so they fill two places on the wheel.',
        bands: [['In the tree twice', '#7A3E5C'], ['Once', '#E9E4DA']],
        band: (p) => LENS_TWICE.has(p.pid) ? 0 : 1 },
      { key: 'records', group: 'know', label: 'How much we have', note: 'Records and pictures on each person\'s page. Pale wedges are where to dig next.',
        bands: [['11 or more', '#2A6652'], ['6 to 10', '#5F9A84'], ['3 to 5', '#9DC4B2'], ['1 or 2', '#CFE1D8'], ['Nothing yet', '#F4F0E7']],
        band: (p) => { const n = (p.src || []).length + (p.images || []).length; return n === 0 ? 4 : n <= 2 ? 3 : n <= 5 ? 2 : n <= 10 ? 1 : 0; } },
    ];
    const LENS_PEOPLE = () => Object.values(ANCESTORS).filter((p) => p && !p.private);
    const LENS_TWICE = new Set(); { const seen = new Set(); LENS_PEOPLE().forEach((p) => { if (seen.has(p.pid)) LENS_TWICE.add(p.pid); seen.add(p.pid); }); }
    // birth and death years, from the dates or the lifespan line
    function lensSpan(p) {
      const y = (x) => { const m = /(\d{4})/.exec(x || ''); return m ? +m[1] : null; }, ls = String(p.lifespan || '').match(/\d{4}/g) || [];
      const b = y(p.birthDate) ?? (ls[0] ? +ls[0] : null), d = y(p.deathDate) ?? (ls[1] ? +ls[1] : null);
      return [b, d];
    }
    // Shared first names: the names used most often get a colour each
    { const l = WHEEL_LENSES.find((x) => x.names); if (l) {
        const first = (p) => String(p.given || '').split(' ')[0], c = {}, done = new Set();
        LENS_PEOPLE().forEach((p) => { if (done.has(p.pid)) return; done.add(p.pid); const f = first(p); if (f) c[f] = (c[f] || 0) + 1; });
        const top = Object.keys(c).filter((n) => c[n] >= 3).sort((a, b) => c[b] - c[a] || a.localeCompare(b)).slice(0, 8);
        const pal = ['#3B5B8C', '#8C5A2B', '#2E5E4E', '#7A3E5C', '#B8860B', '#5E4E90', '#A6483C', '#4E8A8A'];
        l.bands = top.map((n, i) => [n, pal[i]]).concat([['Other names', '#EDE8DD']]);
        l.band = (p) => { const i = top.indexOf(first(p)); return i < 0 ? top.length : i; };
        if (!top.length) l.hidden = true;
    } }
    WHEEL_LENSES.forEach((l) => { if (l.key === 'twice' && !LENS_TWICE.size) l.hidden = true; });
    // A colouring with two ways of grouping (Star signs: signs or elements) carries both in "sets"; the switch in the key picks one.
    function lensUseSet(l, i) { l.setAt = i; l.bands = l.sets[i].bands; l.band = l.sets[i].band; }
    WHEEL_LENSES.forEach((l) => { if (l.sets) lensUseSet(l, 0); if (l.key === 'signs' && !Object.keys(STAR_SUN).length) l.hidden = true; });
    // Could have met: tapping a person on the wheel opens their card as usual and also makes them the one everyone is measured against.
    { const inner = selectAncestor;
      selectAncestor = function (ahn) {
        const out = inner.apply(this, arguments), p = ANCESTORS[ahn];
        if (state.lens === 'met' && p && !p.private) { state.lensMeet = ahn; state.lensSel = new Set(); renderChart(); lensKey(); lensDepthFix(); }
        return out;
      }; }
    const lensOf = () => WHEEL_LENSES.find((l) => l.key === state.lens);
    const LENS_DIM = '#F6F3EC';
    function lensFill(p) { const l = lensOf(); if (!l || !p || p.private) return LENS_BLANK; const i = l.band(p); return state.lensSel && state.lensSel.size && !state.lensSel.has(i) ? LENS_DIM : l.bands[i][1]; }
    function lensText(p) {
      const h = lensFill(p).replace('#', ''), r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
      return (0.299 * r + 0.587 * g + 0.114 * b) > 150 ? '#1E2421' : '#FFFFFF';
    }
    // the key: what each colour means, with how many ancestors are in it
    function lensCounts() {
      const l = lensOf(); if (!l) return;
      const counts = l.bands.map(() => 0);
      LENS_PEOPLE().forEach((p) => { counts[l.band(p)]++; });
      const sel = state.lensSel || new Set();
      document.querySelectorAll('#wh-lens-row [data-band]').forEach((el) => { const i = +el.dataset.band, n = counts[i]; el.querySelector('b').textContent = n; el.style.display = n || l.year ? 'inline-flex' : 'none';
        el.classList.toggle('on', sel.has(i)); el.classList.toggle('off', sel.size > 0 && !sel.has(i)); });
    }
    let lensTimer = null, lensRaf = 0;
    function lensStop() { if (lensTimer) { clearInterval(lensTimer); lensTimer = null; } const b = document.getElementById('lens-play'); if (b) b.textContent = '▶'; }
    function lensSetYear(y) {
      state.lensYear = y;
      const o = document.getElementById('lens-year-out'), sl = document.getElementById('lens-year'); if (o) o.textContent = y; if (sl && +sl.value !== y) sl.value = y;
      cancelAnimationFrame(lensRaf); lensRaf = requestAnimationFrame(() => { renderChart(); lensCounts(); lensDepthFix(); });
    }
    // the year "Alive in a year" opens on; worked out before the wheel is drawn
    function lensYearInit() {
      const ys = []; LENS_PEOPLE().forEach((p) => { const [b, d] = lensSpan(p); if (b !== null) ys.push(b); if (d !== null) ys.push(d); });
      const lo = Math.min(...ys), hi = Math.max(...ys);
        if (!(state.lensYear >= lo && state.lensYear <= hi)) {
          // open on the first year when at least 60% of the most ever alive at once are alive: never on an empty wheel
          const deep = typeof shownGen === 'function' ? shownGen() : 99;   // judged on the generations the wheel is showing
          const alive = (y) => LENS_PEOPLE().filter((p) => { const ring = lensRing(p); if (ring === null || ring > deep) return false; const [b, d] = lensSpan(p); return b !== null && y >= b && (d !== null ? y <= d : y <= b + 100); }).length;
          let peak = 0; for (let y = lo; y <= hi; y += 5) peak = Math.max(peak, alive(y));
          let pick = lo; for (let y = Math.ceil(lo / 10) * 10; y <= hi; y += 10) { if (alive(y) >= peak * 0.6) { pick = y; break; } }
          state.lensYear = pick;
        }
    }
    // Rule (owner, 2 Dec 2026): if nothing is lit at the depth showing, open the wheel out to the generation that shows everyone who is.
    // The last band of a colouring is its quiet one ("Once", "No story yet", "Not known"); a colouring with no quiet band sets quiet: -1.
    // Which ring a person is on, counted from the person the wheel is centred on (1 = centre); null if not on the wheel at all.
    function lensRing(p) {
      const root = state.rootAhn || 1; let a = p.ahn, up = 0;
      while (a > root) { a = Math.floor(a / 2); up++; }
      return a === root ? up + 1 : null;
    }
    let lensAuto = false;   // true while this code, not the visitor, is changing Depth
    function lensDepthFix(fresh) {
      const l = lensOf(); if (!l || typeof shownGen !== 'function') return;
      const quiet = l.quiet !== undefined ? l.quiet : l.bands.length - 1;
      const sel = state.lensSel && state.lensSel.size ? state.lensSel : null;
      const lit = LENS_PEOPLE().filter((p) => lensRing(p) !== null && (sel ? sel.has(l.band(p)) : l.litBands ? l.litBands.includes(l.band(p)) : l.band(p) !== quiet));
      if (!lit.length) return;
      const seen = lit.filter((p) => lensRing(p) <= shownGen()).length;
      // just picked, Depth never touched by the visitor, and only some people light up: show all of them
      const openAll = fresh && !state.depthTouched && l.sparse && !sel;
      if (!openAll && (l.litBands ? seen >= lit.length * 0.5 : seen > 0)) return;
      // a year colouring fans out a ring at a time: just far enough to show most of who is lit, not the whole tree
      const rings = lit.map(lensRing).sort((x, y) => x - y);
      const need = l.litBands ? rings[Math.min(rings.length - 1, Math.floor(rings.length * 0.6))] : rings[rings.length - 1], g = document.getElementById('gen-select'); if (!g) return;
      const vals = [...g.options].map((o) => +o.value), pick = vals.find((v) => v >= need) || Math.max(...vals);
      if (pick > +g.value) { lensAuto = true; g.value = String(pick); g.dispatchEvent(new Event('change', { bubbles: true })); lensAuto = false; }
    }
    function lensKey() {
      let row = document.getElementById('wh-lens-row');
      if (!row) { row = document.createElement('div'); row.id = 'wh-lens-row'; row.className = 'tlb-row'; (document.getElementById('wh-keys') || document.getElementById('wh-bar')).appendChild(row); }
      lensStop();
      const l = lensOf();
      row.style.display = state.colorMode === 'country' && !l ? 'none' : '';   // Country has its own row of pills, the same height
      const chip = (i, name, col, fixed) => `<button type="button" class="lens-chip${fixed ? ' nopick' : ''}" data-band="${i}" style="--c:${col}"${fixed ? ' tabindex="-1"' : ` title="Show only: ${name}"`}><span></span>${name} <b></b></button>`;
      if (!l) {
        const ks = Object.keys(BRANCHES), n = ks.map(() => 0);
        LENS_PEOPLE().forEach((p) => { const i = ks.findIndex((k) => BRANCHES[k].name === p.branch || k === p.branch); if (i >= 0) n[i]++; });
        row.title = 'The four grandparent branches. Tap a pill at the top to see one on its own.';
        row.innerHTML = ks.map((k, i) => chip(i, BRANCHES[k].name, BRANCHES[k].color, true)).join('');
        row.querySelectorAll('[data-band]').forEach((el) => { el.querySelector('b').textContent = n[+el.dataset.band]; });
        return;
      }
      let ctl = '';
      if (l.year) {
        const ys = []; LENS_PEOPLE().forEach((p) => { const [b, d] = lensSpan(p); if (b !== null) ys.push(b); if (d !== null) ys.push(d); });
        const lo = Math.min(...ys), hi = Math.max(...ys);
        lensYearInit();
        ctl = `<span style="display:inline-flex;align-items:center;gap:8px;flex:0 0 210px;margin-left:auto"><button type="button" id="lens-play" aria-label="Play" style="width:30px;height:30px;flex:none;border:0;border-radius:999px;background:#1E2421;color:#fff;font-size:11px;cursor:pointer">▶</button><b id="lens-year-out" style="font:700 16px 'Playfair Display',Georgia,serif;min-width:42px">${state.lensYear}</b><input id="lens-year" type="range" min="${lo}" max="${hi}" step="1" value="${state.lensYear}" aria-label="Year" style="flex:1;min-width:120px;accent-color:#1E2421;cursor:pointer"></span>`;
      }
      if (l.sets) ctl = `<span class="lens-sets" role="group" aria-label="Group by">${l.sets.map((x, i) => `<button type="button" data-set="${i}" class="${i === l.setAt ? 'on' : ''}">${x.name}</button>`).join('')}</span>`;
      row.title = l.note;
      row.innerHTML = (l.sets ? ctl : '') + l.bands.map((b, i) => chip(i, i === 0 && l.dyn && l.dyn() ? l.dyn() : b[0], b[1])).join('') + (l.year ? ctl : '');
      row.querySelectorAll('.lens-sets [data-set]').forEach((b) => b.addEventListener('click', () => { lensUseSet(l, +b.dataset.set); state.lensSel = new Set(); lensKey(); renderChart(); lensMenuPaint(); }));
      row.querySelectorAll('.lens-chip').forEach((b) => b.addEventListener('click', () => {
        // tap a colour to see only that group; tap more to add them; all on again shows everyone
        const i = +b.dataset.band, s = state.lensSel = state.lensSel || new Set();
        if (s.has(i)) s.delete(i); else s.add(i);
        if (s.size === [...row.querySelectorAll('.lens-chip')].filter((x) => x.style.display !== 'none').length) s.clear();
        renderChart(); lensCounts(); lensDepthFix();
      }));
      lensCounts();
      const fade = () => row.classList.toggle('more', row.scrollLeft + row.clientWidth < row.scrollWidth - 4);
      row.onscroll = fade; setTimeout(fade, 0);
      if (l.year) {
        const sl = document.getElementById('lens-year');
        sl.addEventListener('input', () => { lensStop(); lensSetYear(+sl.value); });
        document.getElementById('lens-play').addEventListener('click', () => {
          if (lensTimer) { lensStop(); return; }
          document.getElementById('lens-play').textContent = '❚❚';
          let y = state.lensYear >= +sl.max ? +sl.min : state.lensYear;
          lensTimer = setInterval(() => { y += 5; if (y >= +sl.max) { y = +sl.max; lensSetYear(y); lensStop(); return; } lensSetYear(y); }, 220);
        });
      }
    }
    function lensOptions() {
      const out = [];
      LENS_GROUPS.forEach(([g, name]) => {
        if (g === 'origin') {
          out.push({ v: 'branch', label: 'Branch', group: name, sw: Object.values(BRANCHES).map((b) => b.color) });
          out.push({ v: 'country', label: 'Country', group: name, sw: Object.values(COUNTRIES).map((c) => c.color) });
        }
        WHEEL_LENSES.filter((l) => l.group === g && !l.hidden).forEach((l) => out.push({ v: l.key, label: l.label, group: name, sw: l.bands.map((b) => b[1]) }));
      });
      return out;
    }
    function lensCurrent() { return state.lens || state.colorMode; }
    function setColour(v) {
      const lens = WHEEL_LENSES.some((l) => l.key === v) ? v : null;
      state.lens = lens; state.lensSel = new Set();
      if (lens && WHEEL_LENSES.find((l) => l.key === lens).year) lensYearInit();
      const base = lens ? 'branch' : v;          // under a lens the branch pills keep working as usual
      if (state.colorMode !== base) document.getElementById('color-' + base).click();   // redraws the wheel
      else { renderLegend(); renderChart(); }
      lensDepthFix(true);
      lensKey(); lensMenuPaint();
    }
    function lensMenuPaint() {
      const cur = lensCurrent(), o = lensOptions().find((x) => x.v === cur);
      const b = document.getElementById('lens-btn'); if (b && o) b.firstElementChild.textContent = o.label;
      document.querySelectorAll('#lens-panel [data-v]').forEach((x) => x.classList.toggle('on', x.dataset.v === cur));
    }
    (function () {
      const sel = document.getElementById('color-by');
      if (!sel) return;
      const css = document.createElement('style');
      css.textContent = `
        #wh-row2 { display:flex; align-items:center; gap:10px; margin-top:10px; padding-top:10px; border-top:1px solid rgba(221,214,200,.7); }
        #wh-keys { flex:1 1 0; min-width:0; }
        #wh-bar #wh-keys #wh-country-row.is-shown { overflow:hidden; gap:8px; }
        #wh-bar #wh-country-row #legend-items { overflow-x:auto; scrollbar-width:none; scroll-behavior:smooth; }
        #wh-bar #wh-country-row #legend-items::-webkit-scrollbar { display:none; }
        .cty-arr { flex:none; height:30px; padding:0 10px; border:1px solid #DDD6C8; border-radius:999px; background:#fff; font:600 12px/1 Inter,system-ui,sans-serif; color:#1E2421; cursor:pointer; white-space:nowrap; }
        .cty-arr[hidden] { display:none; }
        
        #wh-bar #wh-lens-row, #wh-bar #wh-keys #wh-country-row.is-shown { margin-top:0; padding-top:0; border-top:0; height:34px; box-sizing:content-box; display:flex; align-items:center; flex-wrap:nowrap; gap:14px; overflow-x:auto; overflow-y:hidden; scrollbar-width:none; }
        #wh-lens-row::-webkit-scrollbar, #wh-bar #wh-country-row::-webkit-scrollbar { display:none; }
        #wh-bar #wh-country-row.is-shown .tlb-label { padding-top:0; }
        #wh-bar #wh-country-row.is-shown #legend-items { flex-wrap:nowrap !important; }
        #wh-bar #wh-country-row.is-shown #legend-items > * { flex:none; white-space:nowrap; }
        #wh-lens-row > * { flex:none; }
        #wh-lens-row .lens-note { flex:1 1 0; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font:400 12px/1.3 Inter,system-ui,sans-serif; color:#6B736E; }
        .lens-pick { position:relative; display:inline-flex; align-items:center; gap:4px; }
        .lens-pick .arr { width:30px; height:32px; border:1px solid #DDD6C8; border-radius:8px; background:#fff; color:#1E2421; font:600 16px/1 Inter,system-ui,sans-serif; cursor:pointer; }
        .lens-pick .arr:hover, #lens-btn:hover { border-color:#1E2421; }
        #gen-select { width:122px; }
        #lens-btn > span { flex:1 1 0; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; text-align:left; }
        .lens-chip { display:inline-flex; align-items:center; gap:6px; height:28px; padding:0 10px 0 8px; border:1px solid #DDD6C8; border-radius:999px; background:#fff; font:500 12px/1 Inter,system-ui,sans-serif; color:#1E2421; white-space:nowrap; cursor:pointer; }
        .lens-chip > span { width:13px; height:13px; border-radius:4px; background:var(--c); border:1px solid rgba(30,36,33,.18); }
        .lens-chip b { font-weight:500; color:#6B736E; }
        .lens-chip.on { border-color:#1E2421; box-shadow:inset 0 0 0 1px #1E2421; font-weight:600; }
        .lens-chip.off { opacity:.5; }
        .lens-chip.nopick { cursor:default; }
        /* Colour by and Depth come first, search last (owner, 3 Dec 2026) */
        #wh-bar > .tlb-row:first-child > .tlb-right { order:-1; margin-left:0; }
        #wh-bar > .tlb-row:first-child > .relative { margin-left:auto; }
        #lens-panel { left:0; right:auto; }
        #wh-bar #lens-btn { width:340px; }   /* wide enough for the longest colouring's name, so it is never cut off */
        @media (max-width:700px) { #wh-bar #lens-btn { width:calc(100vw - 110px); max-width:340px; } }
        /* Each control is one joined piece: ‹ | name | ›. The name opens the list, so it needs no down arrow of its own. */
        #wh-bar .lens-pick { gap:0; }
        #wh-bar .lens-pick > .arr { height:34px; border-radius:0; position:relative; z-index:1; }
        #wh-bar .lens-pick > .arr:first-child { border-radius:9px 0 0 9px; }
        #wh-bar .lens-pick > .arr:last-child { border-radius:0 9px 9px 0; }
        #wh-bar .lens-pick > #lens-btn, #wh-bar .lens-pick > .whb-box { box-sizing:border-box; height:34px; border-radius:0; margin:0 -1px; border:1px solid #DDD6C8; background:#fff; }
        #wh-bar .lens-pick > .arr:hover, #wh-bar .lens-pick > #lens-btn:hover, #wh-bar .lens-pick > .whb-box:hover { border-color:#1E2421; z-index:2; }
        #wh-bar #lens-btn::after { content:none; }
        #wh-bar #gen-select { -webkit-appearance:none; appearance:none; background-image:none; padding-right:4px; }
        #wh-bar .lens-pick > .whb-box { cursor:pointer; }
        /* A small list icon at the left end of each name says "tap here for the whole list", well away from the › arrow. */
        #wh-bar .lens-pick > #lens-btn, #wh-bar .lens-pick > .whb-box { background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='none' stroke='%236B736E' stroke-width='1.6' stroke-linecap='round'%3E%3Cpath d='M6 4h7M6 8h7M6 12h7'/%3E%3Ccircle cx='3' cy='4' r='.6' fill='%236B736E'/%3E%3Ccircle cx='3' cy='8' r='.6' fill='%236B736E'/%3E%3Ccircle cx='3' cy='12' r='.6' fill='%236B736E'/%3E%3C/svg%3E"); background-repeat:no-repeat; background-size:14px 14px; background-position:10px 50%; padding-left:31px !important; }
        /* On a phone the search box comes first, full width, as on the Timeline, so it never moves between the two (owner, 3 Dec 2026) */
        @media (max-width:700px) { #wh-bar > .tlb-row:first-child > .relative { order:-2; margin-left:0; width:100%; } #wh-bar > .tlb-row:first-child > .relative > div { width:100% !important; } }
        .lens-sets { display:inline-flex; padding:2px; border:1px solid #DDD6C8; border-radius:999px; background:#EFECE4; }
        .lens-sets button { height:24px; padding:0 11px; border:0; border-radius:999px; background:transparent; font:600 11.5px/1 Inter,system-ui,sans-serif; color:#6B736E; cursor:pointer; }
        .lens-sets button.on { background:#1E2421; color:#fff; }
        #wh-bar #wh-lens-row { gap:8px; }
        #wh-bar #wh-lens-row.more { -webkit-mask-image:linear-gradient(to right, #000 calc(100% - 40px), transparent); mask-image:linear-gradient(to right, #000 calc(100% - 40px), transparent); }
        #wh-lens-row .tlb-label { margin-right:4px; }
        #wh-bar #wh-country-row > .tlb-label { display:none; }   /* Colour by already says Country */
        #wh-dock { position:absolute; left:60px; bottom:16px; z-index:10; display:flex; align-items:center; gap:8px; }
        #wh-dock .whb-seg { display:inline-flex; align-items:center; background:#EFECE4; border:1px solid #DDD6C8; border-radius:8px; padding:2px; font-size:12px; font-weight:500; box-shadow:0 1px 2px rgba(30,36,33,.06); }
        #wh-reset { height:32px; padding:0 12px; border:1px solid #DDD6C8; border-radius:8px; background:#fff; font:600 12px/1 Inter,system-ui,sans-serif; color:#1E2421; cursor:pointer; box-shadow:0 1px 2px rgba(30,36,33,.06); }
        #wh-reset:hover { border-color:#1E2421; }
        #wh-bar #wh-country-row #legend-items.more { -webkit-mask-image:linear-gradient(to right, #000 calc(100% - 36px), transparent); mask-image:linear-gradient(to right, #000 calc(100% - 36px), transparent); }
        #lens-btn { display:inline-flex; align-items:center; gap:8px; height:32px; padding:0 10px; width:252px; border:1px solid #DDD6C8; border-radius:8px; background:#fff; cursor:pointer; font:600 12px/1 Inter,system-ui,sans-serif; color:#1E2421; }
        #lens-btn::before { content:'Colour by'; font:600 10px/1 Inter,system-ui,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:#6B736E; }
        #lens-btn::after { content:''; margin-left:auto; width:7px; height:7px; border-right:1.6px solid #1E2421; border-bottom:1.6px solid #1E2421; transform:rotate(45deg) translateY(-2px); }
        #lens-panel { position:absolute; right:0; top:calc(100% + 6px); z-index:60; width:min(860px, calc(100vw - 28px)); padding:14px; border:1px solid #DDD6C8; border-radius:14px; background:#fff; box-shadow:0 12px 32px rgba(30,36,33,.16); display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:6px 14px; }
        @media (max-width:980px) { #lens-panel { grid-template-columns:repeat(2, minmax(0,1fr)); } }
        #lens-panel[hidden] { display:none; }
        #lens-panel h4 { margin:6px 0 4px; font:600 10px/1 Inter,system-ui,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:#6B736E; }
        #lens-panel .top { grid-column:1 / -1; }
        #lens-panel [data-v] { display:flex; align-items:center; gap:9px; width:100%; padding:7px 9px; border:1px solid transparent; border-radius:9px; background:transparent; cursor:pointer; text-align:left; font:500 13px/1.25 Inter,system-ui,sans-serif; color:#1E2421; }
        #lens-panel [data-v]:hover { background:#F6F3EC; }
        #lens-panel [data-v].on { background:#F3EFE6; border-color:#1E2421; font-weight:600; }
        #lens-panel .sw { display:inline-flex; flex:none; width:34px; height:14px; border-radius:4px; overflow:hidden; border:1px solid rgba(30,36,33,.15); }
        #lens-panel .sw i { flex:1; }
        @media (max-width:700px) { #lens-panel { grid-template-columns:1fr; right:auto; left:0; max-height:70vh; overflow-y:auto; } #lens-btn { min-width:0; } }`;
      document.head.appendChild(css);
      const opts = lensOptions(), box = document.createElement('div');
      box.className = 'lens-pick';
      const item = (o) => `<button type="button" data-v="${o.v}"><span class="sw">${o.sw.slice(0, 5).map((c) => `<i style="background:${c}"></i>`).join('')}</span>${o.label}</button>`;
      const groups = [...new Set(opts.filter((o) => o.group).map((o) => o.group))];
      box.innerHTML = `<button type="button" class="arr" id="lens-prev" aria-label="Previous colouring" title="Previous colouring">&lsaquo;</button><button type="button" id="lens-btn" aria-haspopup="true" aria-expanded="false"><span></span></button><button type="button" class="arr" id="lens-next" aria-label="Next colouring" title="Next colouring">&rsaquo;</button>
        <div id="lens-panel" hidden>${groups.map((g) => `<div><h4>${g}</h4>${opts.filter((o) => o.group === g).map(item).join('')}</div>`).join('')}</div>`;
      (sel.closest('label') || sel).remove();
      // Row 1 keeps the controls together: Depth, Colour by, then the fan / wheel switch. Row 2 is the key, full width.
      const row2 = document.createElement('div'), keys = document.createElement('div');
      row2.id = 'wh-row2'; keys.id = 'wh-keys'; row2.append(keys);
      const right = document.querySelector('#wh-bar .tlb-right'); right.insertBefore(box, right.firstChild);
      document.getElementById('wh-bar').appendChild(row2);
      const crow = document.getElementById('wh-country-row');
      if (crow) {
        keys.appendChild(crow);
        // Country pills: the countries with the most ancestors come first; arrows page through the rest
        const items = document.getElementById('legend-items');
        const mk = (id, txt) => { const b = document.createElement('button'); b.type = 'button'; b.id = id; b.className = 'cty-arr'; b.textContent = txt; return b; };
        const prev = mk('cty-prev', '\u2039'), next = mk('cty-next', 'More \u203A');
        crow.insertBefore(prev, items); crow.appendChild(next);
        const paint = () => { prev.hidden = items.scrollLeft < 4; next.hidden = items.scrollLeft + items.clientWidth >= items.scrollWidth - 4; items.classList.toggle('more', !next.hidden); };
        prev.addEventListener('click', () => items.scrollBy({ left: -items.clientWidth * 0.8 }));
        next.addEventListener('click', () => { const r = items.getBoundingClientRect(), cutOff = [...items.children].find((k) => k.getBoundingClientRect().right > r.right - 30); items.scrollBy({ left: cutOff ? cutOff.getBoundingClientRect().left - r.left : items.clientWidth * 0.8 }); });   // the pill that was cut off becomes the first one
        items.addEventListener('scroll', paint, { passive: true }); window.addEventListener('resize', paint);
        const count = {}; LENS_PEOPLE().forEach((p) => { const k = p.country || 'Unknown'; count[k] = (count[k] || 0) + 1; });
        const byLabel = {}; Object.keys(COUNTRIES).forEach((k) => { const n = k === 'Unknown' ? -1 : (count[k] || 0); byLabel[(COUNTRIES[k].label || k).trim()] = n; byLabel[k] = n; });
        const inner = renderLegend;
        renderLegend = function () {
          const at = items.scrollLeft;
          inner.apply(this, arguments);
          if (state.colorMode === 'country') {
            const kids = [...items.children], head = kids.shift();
            kids.sort((a, b) => (byLabel[b.textContent.trim()] ?? -1) - (byLabel[a.textContent.trim()] ?? -1)).forEach((k) => items.appendChild(k));
            if (head) items.insertBefore(head, items.firstChild);
            items.scrollLeft = at; setTimeout(paint, 0);
          }
        };
      }
      const zoomBox = document.getElementById('zoom-in') && document.getElementById('zoom-in').parentElement, geom = document.getElementById('geom-210');
      if (zoomBox && geom) {
        const dock = document.createElement('div'); dock.id = 'wh-dock';
        const reset = document.createElement('button'); reset.type = 'button'; reset.id = 'wh-reset'; reset.textContent = 'Reset wheel'; reset.title = 'Back to the full wheel at its normal size';
        reset.addEventListener('click', () => document.getElementById('zoom-reset').click());
        dock.append(geom.closest('.whb-seg'), reset);
        zoomBox.parentElement.appendChild(dock);
      }
      // Depth gets the same arrows as Colour by
      const gen = document.getElementById('gen-select'), gbox = gen && gen.closest('.whb-box');
      if (gbox) {
        gen.addEventListener('change', () => { if (!lensAuto) state.depthTouched = true; });
        const wrap = document.createElement('span'); wrap.className = 'lens-pick';
        right.insertBefore(wrap, box.nextSibling);
        const arrow = (d, label, ch) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'arr'; b.title = label; b.setAttribute('aria-label', label); b.innerHTML = ch;
          b.addEventListener('click', () => { const i = gen.selectedIndex + d; if (i < 0 || i >= gen.options.length) return; gen.selectedIndex = i; gen.dispatchEvent(new Event('change', { bubbles: true })); }); return b; };
        wrap.append(arrow(-1, 'Fewer generations', '&lsaquo;'), gbox, arrow(1, 'More generations', '&rsaquo;'));
      }
      const panel = document.getElementById('lens-panel'), btn = document.getElementById('lens-btn');
      const open = (on) => { panel.hidden = !on; btn.setAttribute('aria-expanded', String(on)); };
      btn.addEventListener('click', (e) => { e.stopPropagation(); open(panel.hidden); });
      panel.addEventListener('click', (e) => { const b = e.target.closest('[data-v]'); if (b) { setColour(b.dataset.v); open(false); } e.stopPropagation(); });
      document.addEventListener('click', () => open(false));
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') open(false); });
      const step = (d) => { const i = opts.findIndex((o) => o.v === lensCurrent()); setColour(opts[(i + d + opts.length) % opts.length].v); };
      document.getElementById('lens-prev').addEventListener('click', () => step(-1));
      document.getElementById('lens-next').addEventListener('click', () => step(1));
      if (!state.lens && state.colorMode === 'branch') setColour('branch'); else { lensKey(); lensMenuPaint(); }
    })();
  </script>
'''
swap('</body>', BLOCK + '</body>')
s, _n = fill_stories(s)
print('People with a story:', _n)
s, _n = fill_signs(s)
print('People with a Sun sign:', _n)
if '--trial' in sys.argv:
    s = s.replace('<head>', '<head>\n  <!-- TRIAL COPY of wheel.html. Not linked from the site. Delete once the change is live. -->', 1)
open(dst, 'w', encoding='utf-8').write(s)
print('Wrote ' + dst)
