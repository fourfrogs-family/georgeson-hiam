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
    return out
def fill_stories(text):
    a, b = '/*STORY-PEOPLE-START*/', '/*STORY-PEOPLE-END*/'
    sp = story_people(os.path.dirname(os.path.abspath(src)) or '.', text)
    return text[:text.index(a) + len(a)] + json.dumps(sp, ensure_ascii=False) + text[text.index(b):], len(sp)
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
    const lensYear = (p) => { const m = /(\d{4})/.exec(p.birthDate || '') || /(\d{4})/.exec(p.lifespan || ''); return m ? +m[1] : null; };
    // Which Wheel people have a family story, worked out from the stories on the StoryMap. Refreshed by this tool.
    const STORY_PEOPLE = /*STORY-PEOPLE-START*/{}/*STORY-PEOPLE-END*/;
    // The menu: Branch first, then three sections. Country (built into the page) leads 'origin'.
    const LENS_GROUPS = [['origin', 'Where they came from'], ['lives', 'Their lives'], ['research', 'Our research']];
    const WHEEL_LENSES = [
      { key: 'crossed', group: 'origin', label: 'Who crossed the ocean', note: 'The ancestors who made the crossing themselves.',
        bands: [['Crossed the ocean', '#2F5D8A'], ['Born in America, or stayed in Europe', '#E3DED2']],
        band: (p) => p.emigrationYear ? 0 : 1 },
      { key: 'century', group: 'lives', label: 'Century born', note: 'When each ancestor was born.',
        bands: [['1500s', '#3A2E5E'], ['1600s', '#5E4E90'], ['1700s', '#8D7DB9'], ['1800s', '#BFB4DA'], ['1900s', '#E4DFF0'], ['Not known', LENS_BLANK]],
        band: (p) => { const y = lensYear(p); return y === null ? 5 : Math.max(0, Math.min(4, Math.floor(y / 100) - 15)); } },
      { key: 'age', group: 'lives', label: 'Age at death', note: 'How long each ancestor lived.',
        bands: [['Under 40', '#F3E2BE'], ['40 to 59', '#E7C47E'], ['60 to 74', '#D6A040'], ['75 to 89', '#B0742A'], ['90 or more', '#754716'], ['Not known', LENS_BLANK]],
        band: (p) => { const a = p.ageAtDeath; return a === null || a === undefined || a === '' ? 5 : a < 40 ? 0 : a < 60 ? 1 : a < 75 ? 2 : a < 90 ? 3 : 4; } },
      { key: 'alive', group: 'lives', label: 'Alive in a year', note: 'Slide the year, or press play, to see who was living then.', year: true,
        bands: [['Alive that year', '#2E5E4E'], ['Not yet born', '#F6F2EA'], ['Had died', '#CFC8B8'], ['Dates not known', LENS_BLANK]],
        band: (p) => { const [b, d] = lensSpan(p); if (b === null) return 3; const y = state.lensYear; return y < b ? 1 : (d !== null ? y > d : y > b + 100) ? 2 : 0; } },
      { key: 'names', group: 'lives', label: 'Shared first names', note: 'First names as the records spell them.', names: true, bands: [], band: () => 0 },
      { key: 'military', group: 'lives', label: 'Served in the military', note: 'Ancestors with service on record.',
        bands: [['Served', '#8A3B3B'], ['No service on record', '#E9E4DA']],
        band: (p) => (p.military || []).length ? 0 : 1 },
      // Switched off here: only 41 of 209 have an occupation and most say Farmer. Remove "hidden" for a family with richer data.
      { key: 'work', group: 'lives', hidden: true, label: 'Occupation', note: 'What each ancestor did for a living, where a record says.',
        bands: [['Farming', '#6E8B3D'], ['Trade or craft', '#B0742A'], ['Other work', '#5E7A9A'], ['Not recorded', LENS_BLANK]],
        band: (p) => { const o = p.occupation || ''; return !o ? 3 : /farm|bonde|husmand|cottager|gaard|indsidder|inderste/i.test(o) ? 0 : /smith|maker|carpenter|mason|tailor|weaver|miller|mechanic|machinist|cooper|joiner/i.test(o) ? 1 : 2; } },
      { key: 'stories', group: 'lives', label: 'Family stories', note: 'Ancestors who appear in a family story.',
        bands: [['In a family story', '#B8860B'], ['No story yet', '#E9E4DA']],
        band: (p) => STORY_PEOPLE[p.pid] ? 0 : 1 },
      { key: 'proof', group: 'research', label: 'Proof', note: 'How sure the link to today\'s family is.',
        bands: [['Proven by records', '#3F6B57'], ['Probable', '#DDBB5C'], ['Working theory', '#D58A5A'], ['Educated guess', '#B5544A']],
        band: (p) => ({ 'Probable': 1, 'Working Theory': 2, 'Educated Guess': 3 })[p.uncertainty] || 0 },
      { key: 'twice', group: 'research', label: 'Twice in the tree', note: 'The family descends from these ancestors by two different lines, so they fill two places on the wheel.',
        bands: [['In the tree twice', '#7A3E5C'], ['Once', '#E9E4DA']],
        band: (p) => LENS_TWICE.has(p.pid) ? 0 : 1 },
      { key: 'records', group: 'research', label: 'How much we have', note: 'Records and pictures on each person\'s page. Pale wedges are where to dig next.',
        bands: [['Nothing yet', '#F4F0E7'], ['1 or 2', '#CFE1D8'], ['3 to 5', '#9DC4B2'], ['6 to 10', '#5F9A84'], ['11 or more', '#2A6652']],
        band: (p) => { const n = (p.src || []).length + (p.images || []).length; return n === 0 ? 0 : n <= 2 ? 1 : n <= 5 ? 2 : n <= 10 ? 3 : 4; } },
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
    const lensOf = () => WHEEL_LENSES.find((l) => l.key === state.lens);
    function lensFill(p) { const l = lensOf(); if (!l || !p || p.private) return LENS_BLANK; return l.bands[l.band(p)][1]; }
    function lensText(p) {
      const h = lensFill(p).replace('#', ''), r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
      return (0.299 * r + 0.587 * g + 0.114 * b) > 150 ? '#1E2421' : '#FFFFFF';
    }
    // the key: what each colour means, with how many ancestors are in it
    function lensCounts() {
      const l = lensOf(); if (!l) return;
      const counts = l.bands.map(() => 0);
      LENS_PEOPLE().forEach((p) => { counts[l.band(p)]++; });
      document.querySelectorAll('#wh-lens-row [data-band]').forEach((el) => { const n = counts[+el.dataset.band]; el.querySelector('b').textContent = n; el.style.display = n || l.year ? 'inline-flex' : 'none'; });
    }
    let lensTimer = null, lensRaf = 0;
    function lensStop() { if (lensTimer) { clearInterval(lensTimer); lensTimer = null; } const b = document.getElementById('lens-play'); if (b) b.textContent = '▶'; }
    function lensSetYear(y) {
      state.lensYear = y;
      const o = document.getElementById('lens-year-out'), sl = document.getElementById('lens-year'); if (o) o.textContent = y; if (sl && +sl.value !== y) sl.value = y;
      cancelAnimationFrame(lensRaf); lensRaf = requestAnimationFrame(() => { renderChart(); lensCounts(); });
    }
    function lensKey() {
      let row = document.getElementById('wh-lens-row');
      if (!row) { row = document.createElement('div'); row.id = 'wh-lens-row'; row.className = 'tlb-row'; row.style.cssText = 'margin-top:10px;padding-top:10px;border-top:1px solid rgba(221,214,200,.7);gap:6px 14px'; document.getElementById('wh-bar').appendChild(row); }
      lensStop();
      const l = lensOf();
      row.style.display = l ? '' : 'none';
      if (!l) return;
      let ctl = '';
      if (l.year) {
        const ys = []; LENS_PEOPLE().forEach((p) => { const [b, d] = lensSpan(p); if (b !== null) ys.push(b); if (d !== null) ys.push(d); });
        const lo = Math.min(...ys), hi = Math.max(...ys);
        if (!(state.lensYear >= lo && state.lensYear <= hi)) state.lensYear = Math.round((lo + hi) / 2 / 10) * 10;
        ctl = `<span style="display:inline-flex;align-items:center;gap:8px;flex:1 1 260px;min-width:220px"><button type="button" id="lens-play" aria-label="Play" style="width:30px;height:30px;flex:none;border:0;border-radius:999px;background:#1E2421;color:#fff;font-size:11px;cursor:pointer">▶</button><b id="lens-year-out" style="font:700 16px 'Playfair Display',Georgia,serif;min-width:42px">${state.lensYear}</b><input id="lens-year" type="range" min="${lo}" max="${hi}" step="1" value="${state.lensYear}" aria-label="Year" style="flex:1;min-width:120px;accent-color:#1E2421;cursor:pointer"></span>`;
      }
      row.innerHTML = `<span class="tlb-label">${l.label}</span>` + ctl + l.bands.map((b, i) => `<span data-band="${i}" style="display:inline-flex;align-items:center;gap:6px;font:500 12px/1.3 Inter,system-ui,sans-serif;color:#1E2421;white-space:nowrap"><span style="width:14px;height:14px;border-radius:4px;background:${b[1]};border:1px solid rgba(30,36,33,.18)"></span>${b[0]} <b style="font-weight:500;color:#6B736E"></b></span>`).join('')
        + `<span style="font:400 12px/1.3 Inter,system-ui,sans-serif;color:#6B736E">${l.note}</span>`;
      lensCounts();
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
    (function () {
      const sel = document.getElementById('color-by');
      if (!sel) return;
      const opt = (l) => `<option value="${l.key}">${l.label}</option>`;
      sel.innerHTML = '<option value="branch">Branch</option>' + LENS_GROUPS.map(([g, name]) => {
        const items = (g === 'origin' ? '<option value="country">Country</option>' : '') + WHEEL_LENSES.filter((l) => l.group === g && !l.hidden).map(opt).join('');
        return items ? `<optgroup label="${name}">${items}</optgroup>` : '';
      }).join('');
      sel.addEventListener('change', () => {
        const v = sel.value, lens = WHEEL_LENSES.some((l) => l.key === v) ? v : null;
        state.lens = lens;
        const base = lens ? 'branch' : v;          // under a lens the branch pills keep working as usual
        if (state.colorMode !== base) document.getElementById('color-' + base).click();   // redraws the wheel
        else { renderLegend(); renderChart(); }
        lensKey();
      });
    })();
  </script>
'''
swap('</body>', BLOCK + '</body>')
s, _n = fill_stories(s)
print('People with a story:', _n)
if '--trial' in sys.argv:
    s = s.replace('<head>', '<head>\n  <meta name="robots" content="noindex">\n  <!-- TRIAL COPY of wheel.html. Not linked from the site. Delete once the change is live. -->', 1)
open(dst, 'w', encoding='utf-8').write(s)
print('Wrote ' + dst)
