"""QC N17 (Halley, 4 Dec 2026), every Wheel page on every site.
The fan's "+" marks past the outer ring become a count ("+3"), with the name "3 more generations, further back than
the wheel shows" on hover and for screen readers. Tapping one opens the person's card already at "Further back than
the wheel shows", with no slow glide (instant; never animated).
    python3 -I tools/wheel_plus_count.py     # from the repo root; safe to run again
"""
import glob
EDITS = [
 ("""                setTimeout(() => {
                  const blk = document.getElementById('deeper-block');
                  if (!blk) return;
                  blk.scrollIntoView({ behavior: 'smooth', block: 'start' });""",
  """                setTimeout(() => {   // N17: the jump is instant
                  const blk = document.getElementById('deeper-block');
                  if (!blk) return;
                  blk.scrollIntoView({ behavior: 'auto', block: 'start' });"""),
 ("""                }, 250);
              });
            plusG.append('title').text(`More ancestors behind ${p.private ? 'this person' : p.name}: open the card to see them listed`);""",
  """                }, 0);
              });
            const ffMore = ffDeeperGens(d.ahn), ffSay = `${ffMore} more generation${ffMore === 1 ? '' : 's'}, further back than the wheel shows`;
            plusG.attr('role', 'button').attr('aria-label', ffSay);
            plusG.append('title').text(ffSay);"""),
 ("""              .attr('font-weight', '700')
              .text('+');""",
  """              .attr('font-weight', '700')
              .text('+' + (ffMore || ''));   // N17: a count, not a bare +"""),
 ("""    function isOnWheel(ahn) {""",
  """    // N17: how many generations are on file behind this person (0 when neither parent is).
    const ffDeeperMemo = {};
    function ffDeeperGens(ahn) {
      if (ahn in ffDeeperMemo) return ffDeeperMemo[ahn];
      const f = ANCESTORS[2 * ahn], m = ANCESTORS[2 * ahn + 1];
      return (ffDeeperMemo[ahn] = (f || m) ? 1 + Math.max(f ? ffDeeperGens(2 * ahn) : 0, m ? ffDeeperGens(2 * ahn + 1) : 0) : 0);
    }
    function isOnWheel(ahn) {"""),
]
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
