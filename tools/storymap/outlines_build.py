"""Build tools/storymap/outlines.json, the county, state and country outlines check_moves.py uses (E4). Same file in all three archives.

    python3 tools/storymap/outlines_build.py <folder with the Natural Earth files> <archive root> [<archive root> ...]

Needs shapely and three public-domain Natural Earth 10m files (github.com/nvkelso/natural-earth-vector, geojson/):
ne_10m_admin_0_countries, ne_10m_admin_1_states_provinces, ne_10m_admin_2_counties. Counties: only the ones an archive names.
Run it again when check_moves.py warns that a county or country has no outline.
"""
import json, pathlib, sys
from shapely.geometry import shape
from shapely.ops import unary_union
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import check_moves as C

src, roots = pathlib.Path(sys.argv[1]), [pathlib.Path(r) for r in sys.argv[2:]]
load = lambda n: json.load(open(src / (n + '.geojson')))['features']


def rings(g, tol):
    g = g.simplify(tol)
    ps = [p for p in getattr(g, 'geoms', [g]) if p.area > 0.005] or list(getattr(g, 'geoms', [g]))
    return [[[round(x, 2), round(y, 2)] for x, y in p.exterior.coords] for p in ps]


out, a1 = {}, load('ne_10m_admin_1_states_provinces')
for f in a1:
    if f['properties']['iso_a2'] in ('US', 'CA'):
        out[f['properties']['name'].replace('Québec', 'Quebec')] = rings(shape(f['geometry']), 0.03)
wanted_c = set()
countries = {f['properties']['NAME']: shape(f['geometry']) for f in load('ne_10m_admin_0_countries')}
for n in ('England', 'Scotland', 'Wales', 'Northern Ireland'):
    countries[n] = unary_union([shape(f['geometry']) for f in a1 if f['properties']['iso_a2'] == 'GB' and f['properties'].get('geonunit') == n])
countries['Ireland'] = unary_union([countries['Ireland'], countries['Northern Ireland']])   # the island, as families name it
countries['Czech Republic'] = countries.get('Czechia')
counties = set()
for r in roots:
    for _, name, la, lo in C.named_places((r / 'storymap.html').read_text(encoding='utf-8')):
        for k in C.regions(name):
            if ' County, ' in k:
                counties.add(k)
            elif countries.get(k) is not None:
                wanted_c.add(k)
for k in wanted_c:
    out.setdefault(k, rings(countries[k], 0.04))
for f in load('ne_10m_admin_2_counties'):
    p = f['properties']
    k = f"{p['NAME']} County, {C.STATES.get(p['REGION'])}"
    if k in counties:
        out[k] = rings(shape(f['geometry']), 0.005)
(pathlib.Path(__file__).parent / 'outlines.json').write_text(json.dumps(out, separators=(',', ':'), ensure_ascii=False, sort_keys=True) + '\n', encoding='utf-8')
print(len(out), 'outlines,', len(counties), 'counties named; no outline for', sorted(counties - set(out)))
