#!/usr/bin/env python3
"""Graphs and charts, rethought (Council review 14 Dec 2026; Halley picked "All six").

Installs charts-14dec.js into discoveries.html (Finds > Graphs and charts). Identical in georgeson-hiam,
harris-ledford-archive and mustermann-vandersample; idempotent. charts-14dec.js itself is identical in all three.

  python3 tools/charts_14dec.py          # install or refresh
  python3 tools/charts_14dec.py --check  # exit 1 if not installed or the script tag's version is stale

What it changes in discoveries.html (markers CHARTS-14DEC):
  1. loads charts-14dec.js?v=<md5> right after discoveries-data.js
  2. adds chartsNew() before showChart(), and one line at the top of showChart() that hands the
     Graphs and charts view to window.FFCharts. The old CHARTS stay only as a fallback if the file fails to load.
     Old ?chart= links land on the nearest new view (miles -> year, river -> names, seasons -> cal; the example
     archive's Branch trading cards contest -> age). In the family archives ?chart=cards still opens the binder.
"""
import hashlib, os, re, sys

# Version tags: pages carry each local file's fingerprint (tools/version_tags.py), so this tool and that one agree.
import importlib.util as _ilu, os as _os
_vts = _ilu.spec_from_file_location('ff_version_tags', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'version_tags.py'))
_vtm = _ilu.module_from_spec(_vts); _vts.loader.exec_module(_vtm); stamp = _vtm.stamp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'discoveries.html')
JS = os.path.join(ROOT, 'charts-14dec.js')

FN = """  /* CHARTS-14DEC: the six new views live in charts-14dec.js (tools/charts_14dec.py). */
  function chartsNew() {
    var was = state.chart; toggleAlive(false); if (typeof toggleMiles === 'function') toggleMiles(false);
    document.getElementById('view-numbers').classList.add('ffc-on');
    state.chart = FFCharts.render(document.getElementById('num-body'), { view: state.chart, P: pick(), all: PEOPLE,
      E: (window.FAMILY_EVENTS || []).filter(function (e) { return has(e.b); }), col: col, link: link, where: selWhere(),
      cards: typeof CARDS_PAGE !== 'undefined' ? CARDS_PAGE : '',
      countries: function () { return countryBar(pick()); }, after: function (el) { runCounts(el); grow(el); },
      set: function (v) { state.chart = v; history.replaceState(null, '', url()); } });
    if (state.chart !== was) history.replaceState(null, '', url());   // an old ?chart= link shows the new view's address
  }
"""
HOOK = "    if (window.FFCharts && !(state.chart === 'cards' && typeof CARDS_PAGE !== 'undefined')) return chartsNew();   // CHARTS-14DEC\n"


def main():
    check = '--check' in sys.argv
    if not os.path.exists(JS):
        sys.exit('charts-14dec.js is missing beside discoveries.html')
    ver = hashlib.md5(open(JS, 'rb').read()).hexdigest()[:8]
    s = open(PAGE, encoding='utf-8').read()
    orig = s
    tag = '<script src="charts-14dec.js?v=%s"></script>' % ver
    if 'charts-14dec.js' in s:
        s = re.sub(r'<script src="charts-14dec\.js\?v=[0-9a-f]+"></script>', tag, s)
    else:
        s, n = re.subn(r'(<script src="discoveries-data\.js[^"]*"></script>)', r'\1' + tag, s, count=1)
        if n != 1:
            sys.exit('discoveries-data.js script tag not found')
    if '/* CHARTS-14DEC:' not in s:
        i = s.find('  function showChart(keepPlace) {\n')
        if i < 0:
            sys.exit('showChart not found')
        s = s[:i] + FN + s[i:]
    if '// CHARTS-14DEC\n' not in s:
        a = '  function showChart(keepPlace) {\n'
        if s.count(a) != 1:
            sys.exit('showChart not found once')
        s = s.replace(a, a + HOOK)
    s = stamp(s)
    if check:
        print('charts_14dec: ' + ('OK' if s == orig else 'NOT INSTALLED or stale'))
        sys.exit(0 if s == orig else 1)
    if s != orig:
        open(PAGE, 'w', encoding='utf-8').write(s)
        print('charts_14dec: installed (charts-14dec.js v=%s)' % ver)
    else:
        print('charts_14dec: already installed')


if __name__ == '__main__':
    main()
