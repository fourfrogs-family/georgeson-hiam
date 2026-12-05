"""QC N23 (approved, Halley: "love the fix"), every Wheel page on every site.
One "Centre the wheel on [first name]" button, same look and place on every person's card, only when that person
has at least one parent on file. Someone beyond the drawn rings gets "Show more generations" (raises Depth so they
appear in place) instead of "Centre the wheel here", so no button ever draws an empty wheel.
    python3 -I tools/wheel_centre_button.py     # from the repo root; safe to run again
"""
import glob
BTN = "mt-2 inline-flex items-center justify-center px-4 rounded-full border border-hairline bg-white text-[13px] font-semibold text-ink hover:border-ink"
EDITS = [
 ("""<button onclick="centreWheelOn(1)" class="mt-1.5 text-[11px] text-muted underline hover:text-ink">Show the whole family wheel again</button>""",
  """<button type="button" onclick="centreWheelOn(1)" class="ff-centre-btn %s" style="min-height:44px">Show the whole family wheel again</button>""" % BTN),
 ("""<button onclick="centreWheelOn(${ahn})" title="Redraw the wheel with this person in the middle, so their own ancestors fan out" class="mt-1.5 text-[11px] text-muted underline hover:text-ink">""",
  """<button type="button" onclick="centreWheelOn(${ahn})" title="Redraw the wheel with this person in the middle, so their own ancestors fan out" class="ff-centre-btn %s" style="min-height:44px">""" % BTN),
 ("""              <span>Generation ${gen}: further back than the wheel is drawn right now.</span>
              <button onclick="centreWheelOn(${ahn})" class="font-medium text-ink underline shrink-0">Centre the wheel here</button>""",
  """              <span>Generation ${gen}: further back than the wheel is drawn right now.</span>
              ${wheelMoreRings(ahn) ? `<button type="button" onclick="wheelShowMore(${ahn})" class="font-semibold text-ink underline shrink-0" style="min-height:44px">Show more generations</button>` : ''}"""),
 ("""    function isOnWheel(ahn) {""",
  """    // N23: how many rings the wheel needs to show this person (null when they are not behind the person in the centre,
    // or when even the deepest Depth can't reach them).
    function wheelMoreRings(ahn) {
      const r = relOf(ahn); if (r === null) return null;
      const need = Math.floor(Math.log2(r)) + 1, g = document.getElementById('gen-select');
      const top = g ? Math.max(...[...g.options].map((o) => +o.value)) : 9;
      return need <= top ? need : null;
    }
    function wheelShowMore(ahn) {
      const need = wheelMoreRings(ahn), g = document.getElementById('gen-select'); if (!need || !g) return;
      g.value = String(need); g.dispatchEvent(new Event('change', { bubbles: true }));
      selectAncestor(ahn, true);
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
        else: print(f, 'MISSING:', a[:70])
    if n: open(f, 'w', encoding='utf-8').write(t)
    print(f, n, 'edits')
