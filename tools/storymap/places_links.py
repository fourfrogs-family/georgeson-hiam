"""Places inside the StoryMap redesign (Halley, 3 Dec 2026: "worked into the storymap redesign"; no header tab).
On the map-first StoryMap:
  - the caption card gets a link under the stop text: "Everything that happened in Chicago ›" -> that town's Places page
  - the map row gets a "Places" button next to "Story" -> the list of every town
Run after tools/storymap/map_first.py, from the folder with sheet_tabs.json and site/:
    python3 -I site/tools/storymap/places_links.py site/storymap-trial-mapfirst.html site/places-trial.html
Stops are matched to towns by the Where & When row with the same Location (else the same latitude/longitude) (the StoryMap's stops come from those rows);
a stop with no matching row falls back to the nearest Places town within 10 km; a row whose town has no Places page
shows no link (never a neighbouring town's).
Safe to run again (it replaces its own block).
"""
import sys, re, json, math
page, places_page = sys.argv[1], sys.argv[2]
s = open(page, encoding='utf-8').read()
assert 'id="mapfirst-js"' in s, 'run tools/storymap/map_first.py first'
pp = open(places_page, encoding='utf-8').read()
PL = json.loads(re.search(r'const PLACES = (\{.*?\});\n', pp, flags=re.S).group(1))
target = places_page.split('/')[-1]

tabs = json.load(open('sheet_tabs.json'))['Where & When']; h = tabs[0]
WW, WWLOC = {}, {}
norm = lambda t: re.sub(r'\W+', ' ', t).strip().lower()
for r in tabs[1:]:
    r = dict(zip(h, r + [''] * (len(h) - len(r))))
    WWLOC[norm(r['Location'])] = r['Place ID'].strip()
    try: WW[(round(float(r['Latitude']), 3), round(float(r['Longitude']), 3))] = r['Place ID'].strip()
    except ValueError: pass

blk = s[s.index('const ALL_ERAS = ['):]; blk = blk[:blk.index('];')]
eras = re.findall(r"\{ branch: '\w+',.*?loc: '((?:[^'\\]|\\.)*)'.*?lat: (-?[\d.]+), lng: (-?[\d.]+)", blk, flags=re.S)
def near(lat, lng):
    best, bd = "", 10.0
    for k, p in PL.items():
        try: d = math.hypot((float(p['lat']) - lat) * 111, (float(p['lng']) - lng) * 111 * math.cos(math.radians(lat)))
        except (ValueError, TypeError): continue
        if d < bd: best, bd = k, d
    return best
ERA_PLACE = {}
for g, (loc, la, ln) in enumerate(eras):
    la, ln = float(la), float(ln)
    pid = WWLOC.get(norm(loc.replace("\\'", "'")))            # the Where & When row with the same Location
    if pid is None: pid = WW.get((round(la, 3), round(ln, 3)))  # else the row at the same spot
    if pid is None: pid = near(la, ln)      # no Where & When row at exactly that spot: nearest town within 10 km
    elif pid not in PL: pid = ''             # the row's town has no Places page yet: no link rather than a neighbour's
    if pid: ERA_PLACE[g] = [pid, PL[pid]['n'].split(',')[0]]
print(f'{len(ERA_PLACE)} of {len(eras)} stops link to a Places page')

BLOCK = '''<style id="places-links-css">
  #mf-card .mf-place{display:block;width:fit-content;margin:2px 0 12px;font:600 15px Inter,sans-serif;color:#1E2421;text-decoration:underline;text-decoration-color:#C9C2B4;text-underline-offset:3px}
  #mf-places{text-decoration:none;display:inline-flex;align-items:center}
  /* one more button in the map row: on a narrow computer screen the row may take two lines instead of running off the edge */
  @media (min-width:1024px){ #mf-bar{flex-wrap:wrap;row-gap:8px} #mf-tools{min-width:max-content} }
</style>
<script id="places-links-js">
(function () {
  const ERA_PLACE = __MAP__;
  const PAGE = '__PAGE__';
  function sync() {
    const card = document.getElementById('mf-card'); if (!card) return;
    let a = card.querySelector('.mf-place');
    if (!a) { a = document.createElement('a'); a.className = 'mf-place'; card.insertBefore(a, card.querySelector('.mf-read')); }
    const el = document.getElementById('era-card-' + state.activeEraIndex);
    const hit = el ? ERA_PLACE[el.dataset.gidx] : null;
    a.hidden = !hit;
    if (hit) { a.href = PAGE + '?p=' + encodeURIComponent(hit[0]); a.textContent = 'Everything that happened in ' + hit[1] + ' \\u203a'; }
  }
  function build() {
    const story = document.getElementById('mf-story');
    if (!story) return setTimeout(build, 50);
    if (!document.getElementById('mf-places')) {
      const b = document.createElement('a'); b.id = 'mf-places'; b.className = 'mf-btn'; b.href = PAGE; b.textContent = 'Places';
      story.insertAdjacentElement('afterend', b);
    }
    const orig = window.highlightEra;
    window.highlightEra = function () { const r = orig.apply(this, arguments); sync(); return r; };
    sync();
  }
  if (document.readyState === 'complete') setTimeout(build, 30); else window.addEventListener('load', () => setTimeout(build, 30));
})();
</script>
'''.replace('__MAP__', json.dumps(ERA_PLACE, ensure_ascii=False)).replace('__PAGE__', target)
s = re.sub(r'<style id="places-links-css">.*?</script>\n', '', s, flags=re.S)
assert s.count('</body>') == 1
s = s.replace('</body>', BLOCK + '</body>')
open(page, 'w', encoding='utf-8').write(s)
print('places links added:', page)
