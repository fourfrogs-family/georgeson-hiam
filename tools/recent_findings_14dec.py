#!/usr/bin/env python3
"""Recent findings on the Family Wheel (Halley, 14 Dec 2026: "a wheel branch for all wheels should be
'recent findings' and maybe highlight all slices with recent updates").

Adds "Recent findings" to the Wheel's Colour by menu (first under "What we know"). Ancestors with something
new in the last 7 days are coloured dark and get a filled star; 8 to 30 days, a lighter colour and an
outline star; everyone else stays pale. The star means the highlight never relies on colour alone.
The key pills carry the same stars. wheel.html?colour=recent opens the Wheel with it on.

What counts as a finding, worked out from this repository's own history (git log --first-parent of
wheel.html on the current branch, dated by when each change landed):
- a new record (the person's src list grew), a new picture (images grew), a new family story
  (STORY_PEOPLE grew), a fact filled in that was blank (birth/death date or place), or a new person.
- Counts, not file names, so renamed or re-cut pictures and re-worded sources are not news.
- The first version of the file, and the first version that has a field at all, are the starting point:
  what was already there then is not a finding.
Living and private people are never listed (the data only holds people who are public on that page).
The page works out "7 days" and "30 days" from the visitor's own date, so a highlight fades on its own.

Run from the repo root after data changes (and after tools/mom_side_tree.py in georgeson-hiam):
    python3 -I tools/recent_findings_14dec.py            # refresh data + install (idempotent)
    python3 -I tools/recent_findings_14dec.py --check    # exit 1 if a page is missing it or out of date
    python3 -I tools/recent_findings_14dec.py --remove   # take it out again
The same file is used in georgeson-hiam, harris-ledford-archive and mustermann-vandersample.
"""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = 'wheel.html'
KEEP_DAYS = 45          # history older than this is not written into the page
FACTS = ('birthDate', 'deathDate', 'birthPlace', 'deathPlace')
ANCHOR = "      { key: 'stories', sparse: true, group: 'know',"
LENS_START, LENS_END = '      /*RECENT-LENS-START*/\n', '      /*RECENT-LENS-END*/\n'
JS_ID = 'recent-findings-14dec'


def js_value(text, name):
    m = re.search(r'(?:const|let|var) ' + name + r'\s*=\s*(?:/\*[A-Z-]+\*/)?', text)
    if not m:
        return None
    try:
        return json.JSONDecoder().raw_decode(text[m.end():])[0]
    except ValueError:
        return None


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT)] + list(args), check=True, capture_output=True, text=True).stdout


def snapshot(text):
    anc = js_value(text, 'ANCESTORS') or {}
    stories = js_value(text, 'STORY_PEOPLE')
    people = {}
    for a in anc.values():
        pid = a.get('pid')
        if not pid or a.get('private'):
            continue
        people[pid] = {
            'r': len(a['src']) if isinstance(a.get('src'), list) else None,
            'f': len(a['images']) if isinstance(a.get('images'), list) else None,
            's': len(stories.get(pid, [])) if isinstance(stories, dict) else None,
            'x': {k: bool(str(a.get(k) or '').strip()) for k in FACTS if k in a},
        }
    return people


def history():
    """[(date 'YYYY-MM-DD', snapshot)] oldest first, one per change to wheel.html that landed on this branch."""
    out = []
    for line in git('log', '--first-parent', '--reverse', '--format=%H %cI', 'HEAD', '--', SRC).splitlines():
        sha, when = line.split()
        day = datetime.datetime.fromisoformat(when).astimezone(datetime.timezone(datetime.timedelta(hours=-8))).date()
        out.append((day.isoformat(), snapshot(git('show', '%s:%s' % (sha, SRC)))))
    work = (ROOT / SRC).read_text(encoding='utf-8')
    if out and snapshot(work) != out[-1][1]:   # uncommitted data changes count as today
        out.append((datetime.date.today().isoformat(), snapshot(work)))
    return out


def findings():
    """{pid: [[date, records, pictures, stories, facts, new person], ...]} newest first, last KEEP_DAYS only."""
    hist = history()
    if not hist:
        sys.exit('No history for %s' % SRC)
    cut = (datetime.date.today() - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    found = {}
    prev = hist[0][1]
    for day, snap in hist[1:]:
        for pid, now in snap.items():
            was = prev.get(pid)
            row = [0, 0, 0, 0, 0]
            if was is None:
                # a new public person. Someone who was on the page before as private is not "found" now.
                row[4] = 1
            else:
                for i, k in enumerate('rfs'):
                    if now[k] is not None and was[k] is not None and now[k] > was[k]:
                        row[i] = now[k] - was[k]
                row[3] = sum(1 for k, v in now['x'].items() if v and k in was['x'] and not was['x'][k])
            if any(row) and day >= cut:
                found.setdefault(pid, {}).setdefault(day, [0, 0, 0, 0, 0])
                found[pid][day] = [a + b for a, b in zip(found[pid][day], row)]
        prev = snap
    return {pid: [[d] + v for d, v in sorted(days.items(), reverse=True)] for pid, days in sorted(found.items())}


LENS = LENS_START + r"""      // Recent findings (Halley, 14 Dec 2026; tools/recent_findings_14dec.py). Stars mark the same groups, so it never relies on colour alone.
      { key: 'recent', group: 'know', litBands: [0, 1], label: 'Recent findings', note: 'Ancestors with a new record, picture, family story or fact in the last 30 days. A star marks each one.',
        bands: [['New in the last 7 days', '#1F4E6B'], ['New 8 to 30 days ago', '#8DB4CB'], ['Nothing new lately', '#ECE7DD']],
        band: (p) => ffRecentBand(p) },
""" + LENS_END

JS = r"""<script id="__ID__">
/* Recent findings (Halley, 14 Dec 2026): tools/recent_findings_14dec.py writes RECENT_FINDINGS from this
   archive's own history. Only people who are public on this page are in it. */
const RECENT_FINDINGS = /*RECENT-START*/__DATA__/*RECENT-END*/;
function ffRecentAge(p) {
  const r = p && !p.private && RECENT_FINDINGS[p.pid]; if (!r || !r.length) return null;
  const t = new Date(), today = Date.UTC(t.getFullYear(), t.getMonth(), t.getDate());
  const d = r[0][0].split('-').map(Number), n = Math.round((today - Date.UTC(d[0], d[1] - 1, d[2])) / 864e5);
  return n < 0 ? 0 : n;
}
function ffRecentBand(p) { const n = ffRecentAge(p); return n === null || n > 30 ? 2 : n <= 7 ? 0 : 1; }
(function () {
  if (typeof renderChart !== 'function' || typeof WHEEL_LENSES === 'undefined') return;
  const STAR = 'M0,-6 L1.6,-1.6 L6,0 L1.6,1.6 L0,6 L-1.6,1.6 L-6,0 L-1.6,-1.6 Z';
  const css = document.createElement('style');
  css.textContent = '.ff-recent-mark{pointer-events:none}' +
    '#wh-lens-row .lens-chip.ff-rc > span{display:inline-flex;align-items:center;justify-content:center}' +
    '#wh-lens-row .lens-chip.ff-rc > span svg{width:14px;height:14px}';
  document.head.appendChild(css);
  const svgStar = (fill, stroke) => `<svg viewBox="-7 -7 14 14" aria-hidden="true"><path d="${STAR}" fill="${fill}" stroke="${stroke}" stroke-width="1.4" stroke-linejoin="round"/></svg>`;
  // The star on each wedge: filled for the last 7 days, an outline for 8 to 30 days. It must never cover a name
  // (06 F-rf-a): try the wedge's four corners, then just outside the rim on the outermost ring; if every spot
  // touches text, the wedge gets a dark outline instead (solid gold = 7 days, dotted dark = 8 to 30 days).
  function marks() {
    document.querySelectorAll('.ff-recent-mark').forEach((x) => x.remove());
    d3.selectAll('path.wedge-path.ff-recent-edge').classed('ff-recent-edge', false).attr('stroke', function () { return this.dataset.ffStroke || null; })
      .attr('stroke-width', function () { return this.dataset.ffStrokeW || null; }).attr('stroke-dasharray', function () { return this.dataset.ffDash || null; });
    if (state.lens !== 'recent' || !window.d3) return;
    const sel = state.lensSel && state.lensSel.size ? state.lensSel : null, deep = typeof shownGen === 'function' ? shownGen() : 99;
    const texts = [...document.querySelectorAll('#chart-container svg text')].map((t) => t.getBoundingClientRect()).filter((r) => r.width && r.height);
    const hits = (r) => texts.some((t) => r.left < t.right + 1 && r.right > t.left - 1 && r.top < t.bottom + 1 && r.bottom > t.top - 1);
    d3.selectAll('path.wedge-path').each(function (d) {
      const p = d && d.person; if (!p || p.private) return;
      const b = ffRecentBand(p); if (b > 1 || (sel && !sel.has(b))) return;
      const span = d.endAngle - d.startAngle, spots = [];
      [d.outerR - 8, d.innerR + 8].forEach((r) => { if (r <= d.innerR + 4 || r >= d.outerR - 4) return; const da = Math.min(span / 2, 8 / r);
        spots.push([r, d.startAngle + da], [r, d.endAngle - da]); });
      if (d.gen >= deep) spots.push([d.outerR + 8, d.startAngle + Math.min(span / 2, 8 / (d.outerR + 8))], [d.outerR + 8, d.midAngle]);
      const g = d3.select(this.parentNode).append('g').attr('class', 'ff-recent-mark');
      g.append('path').attr('d', STAR).attr('stroke-width', b === 0 ? 1 : 1.6).attr('stroke-linejoin', 'round');
      let ok = false;
      for (const [r, a] of spots) {
        const out = r > d.outerR;
        g.attr('transform', `translate(${r * Math.sin(a)},${-r * Math.cos(a)})`);
        g.select('path').attr('fill', b === 0 ? (out ? '#1F4E6B' : '#fff') : 'none').attr('stroke', b === 0 ? (out ? '#1F4E6B' : '#fff') : (out ? '#1F4E6B' : '#1F2A33'));
        if (!hits(g.node().getBoundingClientRect())) { ok = true; break; }
      }
      if (ok) return;
      g.remove();
      const w = this; if (!w.classList.contains('ff-recent-edge')) { w.dataset.ffStroke = w.getAttribute('stroke') || ''; w.dataset.ffStrokeW = w.getAttribute('stroke-width') || ''; w.dataset.ffDash = w.getAttribute('stroke-dasharray') || ''; }
      d3.select(w).classed('ff-recent-edge', true).raise().attr('stroke', b === 0 ? '#E0A93E' : '#1F2A33').attr('stroke-width', b === 0 ? 2.4 : 1.6).attr('stroke-dasharray', b === 0 ? null : '1.5,2.5');
    });
  }
  { const inner = renderChart; renderChart = function () { const out = inner.apply(this, arguments); marks(); return out; }; }
  { const inner = lensKey; lensKey = function () { const out = inner.apply(this, arguments);
      if (state.lens === 'recent') document.querySelectorAll('#wh-lens-row .lens-chip').forEach((c) => {
        const b = +c.dataset.band; if (b > 1) return; c.classList.add('ff-rc');
        c.firstElementChild.innerHTML = b === 0 ? svgStar('#fff', '#fff') : svgStar('none', '#1F2A33');
        c.title = (b === 0 ? 'Star, or a solid outline where a name fills the wedge. ' : 'Outline star, or a dotted dark outline where a name fills the wedge. ') + (c.title || ''); });
      return out; }; }
  // wheel.html?colour=recent opens with Recent findings on
  try { if (new URLSearchParams(location.search).get('colour') === 'recent' && typeof setColour === 'function') {
    const go = () => setColour('recent');
    if (document.readyState === 'complete') setTimeout(go, 0); else addEventListener('load', () => setTimeout(go, 0));
  } } catch (e) {}
})();
</script>
"""


def pages():
    out = [ROOT / SRC]
    for p in sorted(ROOT.glob('wheel-*.html')):
        if 'trial' in p.name:
            continue
        if ANCHOR in p.read_text(encoding='utf-8') or LENS_START in p.read_text(encoding='utf-8'):
            out.append(p)
    return out


def strip(text):
    text = re.sub(re.escape(LENS_START) + r'.*?' + re.escape(LENS_END), '', text, flags=re.S)
    text = re.sub(r'<script id="%s">.*?</script>\n' % JS_ID, '', text, flags=re.S)
    return text


def build(text, data):
    public = {a.get('pid') for a in (js_value(text, 'ANCESTORS') or {}).values() if a.get('pid') and not a.get('private')}
    mine = {pid: v for pid, v in data.items() if pid in public}
    text = strip(text)
    if text.count(ANCHOR) != 1:
        sys.exit('Could not find the Colour by list (%r)' % ANCHOR)
    text = text.replace(ANCHOR, LENS + ANCHOR, 1)
    js = JS.replace('__ID__', JS_ID).replace('__DATA__', json.dumps(mine, separators=(',', ':')))
    i = text.rfind('</body>')
    if i < 0:
        sys.exit('No </body>')
    return text[:i] + js + text[i:], mine


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode not in ('', '--check', '--remove'):
        sys.exit(__doc__)
    data = {} if mode == '--remove' else findings()
    bad = 0
    for page in pages():
        text = page.read_text(encoding='utf-8')
        if mode == '--remove':
            new = strip(text)
        else:
            new, mine = build(text, data)
        if mode == '--check':
            if new != text:
                print('OUT OF DATE: %s' % page.name)
                bad = 1
            else:
                print('ok: %s (%d people with findings in the last %d days)' % (page.name, len(mine), KEEP_DAYS))
            continue
        if new != text:
            page.write_text(new, encoding='utf-8')
        if mode == '--remove':
            print('removed: %s' % page.name)
        else:
            today = datetime.date.today()
            wk = sum(1 for v in mine.values() if (today - datetime.date.fromisoformat(v[0][0])).days <= 7)
            mo = sum(1 for v in mine.values() if 7 < (today - datetime.date.fromisoformat(v[0][0])).days <= 30)
            print('%s: %d people new in the last 7 days, %d in 8 to 30 days' % (page.name, wk, mo))
    sys.exit(bad)


if __name__ == '__main__':
    main()
