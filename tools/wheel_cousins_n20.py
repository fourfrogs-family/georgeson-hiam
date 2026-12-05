"""QC N20 (Halley, 4 Dec 2026), every Wheel page on every site.
When cousins married, one ancestor fills two wedges. Both wedges get the same small mark (a diamond near the inner
edge, named for screen readers and on hover); tapping the mark lights up both wedges, tapping again clears them.
The person's card says it in one plain line, worked out from the wheel itself: the couple whose two lines meet
("George Hiam and Thea Lee were distant cousins." on Halley's site). Nothing else about the marriage.
    python3 -I tools/wheel_cousins_n20.py     # from the repo root; safe to run again
"""
import glob
EDITS = [
 ("""          // Subtle '+' indicator on Gen 7 outer rim if deeper documented lineage (Gen 8+) exists""",
  """          // N20: an ancestor who fills two wedges (cousins married) gets a matching mark on both
          const ffTw = ffTwinsOf(d.ahn);
          if (ffTw.length > 1 && !p.private) {
            const tr = d.innerR + 7, tx = tr * Math.sin(d.midAngle), ty = -tr * Math.cos(d.midAngle);
            const ffSay = `${p.name} is on the wheel twice. ${ffCousinLine(d.ahn)} Tap to light up both.`;
            const tg = labelG.append('g').attr('class', 'wedge-label ff-twin-mark').attr('data-ahn', d.ahn)
              .attr('role', 'button').attr('tabindex', 0).attr('aria-label', ffSay).style('cursor', 'pointer')
              .on('click', (event) => { event.stopPropagation(); ffLightTwins(d.ahn); })
              .on('keydown', (event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); ffLightTwins(d.ahn); } });
            tg.append('title').text(ffSay);
            tg.append('circle').attr('cx', tx).attr('cy', ty).attr('r', 11).attr('fill', 'transparent');
            tg.append('path').attr('d', `M ${tx} ${ty - 5} L ${tx + 5} ${ty} L ${tx} ${ty + 5} L ${tx - 5} ${ty} Z`)
              .attr('fill', '#351f38').attr('stroke', '#fff').attr('stroke-width', 1.5);
          }

          // Subtle '+' indicator on Gen 7 outer rim if deeper documented lineage (Gen 8+) exists"""),
 ("""    function isOnWheel(ahn) {""",
  """    // N20: cousins who married put one ancestor on the wheel twice.
    function ffTwinsOf(ahn) {
      const p = ANCESTORS[ahn]; if (!p || !p.pid) return [ahn];
      return Object.keys(ANCESTORS).map(Number).filter((k) => ANCESTORS[k].pid === p.pid).sort((a, b) => a - b);
    }
    function ffCousinLine(ahn) {
      const tw = ffTwinsOf(ahn); if (tw.length < 2) return '';
      let a = tw[0], b = tw[1], pa = a, pb = b;
      while (a !== b) { if (a > b) { pa = a; a = Math.floor(a / 2); } else { pb = b; b = Math.floor(b / 2); } }
      const nm = (k) => { const q = ANCESTORS[k]; return q ? ((q.given && q.surname) ? `${q.given} ${q.surname}` : q.name) : ''; };
      const x = Math.min(pa, pb), y = Math.max(pa, pb);
      return (ANCESTORS[x] && ANCESTORS[y] && !ANCESTORS[x].private && !ANCESTORS[y].private) ? `${nm(x)} and ${nm(y)} were distant cousins.` : '';
    }
    let ffLit = null;
    function ffLightTwins(ahn) {
      const tw = ffTwinsOf(ahn), key = tw.join(',');
      ffLit = ffLit === key ? null : key;
      d3.selectAll('path.wedge-path').classed('ff-twin-lit', (w) => !!ffLit && tw.includes(w.ahn));
    }
    function isOnWheel(ahn) {"""),
 ("""            <h2 class="font-serif text-2xl font-semibold text-ink leading-snug">${escapeHtml(p.name)}</h2>""",
  """            <h2 class="font-serif text-2xl font-semibold text-ink leading-snug">${escapeHtml(p.name)}</h2>
            ${ffCousinLine(ahn) ? `<p class="ff-cousin-line mt-1 text-[14px] text-ink"><span aria-hidden="true" style="color:#351f38">&#9670;</span> ${escapeHtml(ffCousinLine(ahn))}</p>` : ''}"""),
]
CSS = """
/* N20-TWINS (Halley, 4 Dec 2026; tools/wheel_cousins_n20.py): both wedges of an ancestor who is on the wheel twice light up together. */
path.wedge-path.ff-twin-lit { stroke: #351f38 !important; stroke-width: 4px !important; }
.ff-twin-mark:focus { outline: none; }
.ff-twin-mark:focus-visible circle { stroke: #351f38; stroke-width: 3px; }
/* /N20-TWINS */
"""
for f in ['wheel.html'] + sorted(glob.glob('wheel-trial-*.html')):
    try: t = open(f, encoding='utf-8').read()
    except FileNotFoundError: continue
    n = 0
    for a, b in EDITS:
        if b in t: continue
        if a in t: t = t.replace(a, b, 1); n += 1
        else: print(f, 'MISSING:', a.strip()[:60])
    if n: open(f, 'w', encoding='utf-8').write(t)
    print(f, n, 'edits')
c = open('brand.css', encoding='utf-8').read()
if 'N20-TWINS' not in c: open('brand.css', 'a', encoding='utf-8').write(CSS); print('brand.css: N20 block added')
