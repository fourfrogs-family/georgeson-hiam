#!/usr/bin/env python3
"""Say it once, and show the evidence (Halley, 25 Dec 2026). Same tool in all three archives; a page without the text is skipped.
  - Family Mysteries: the button under a question says what it opens, "See the evidence" (or "More about this question" when the evidence is already in the picture's place). A question whose only picture is a
    typed title page shows its evidence in the picture's place instead.
  - Collection: a newspaper with no scan shows the paper's name in the picture's place, so its headline is there once.
    The line above the finds no longer repeats the family already named at the top of the page.
  - Photographs: names, places and full dates in a caption are links, as they already are in records and newspapers.
  - Across the ocean: a family with no crossing on record says so and offers every crossing, instead of "Showing 0 crossings".
    python3 tools/evidence_first_25dec.py [--check]"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E = {
 'mysteries-page.js': [
  ("$('#v-caption').textContent = d.c || '';", "if (window.FFLink && d.c) $('#v-caption').innerHTML = FFLink.html(d.c, (d.pp || []).map(function (q) { return q[1]; }).filter(Boolean)); else $('#v-caption').textContent = d.c || '';"),
  ("(more ? 'Hide the details' : 'More about this question')", "(/stg-det/.test(fig) ? (more ? 'Hide the details' : 'More about this question') : more ? 'Hide the evidence' : 'See the evidence')"),
  ("    stage.innerHTML = '<div class=\"stg-top\">'", "    var fig = figHtml(d, data);\n    stage.innerHTML = '<div class=\"stg-top\">'"),
  ("aria-labelledby=\"stg-q\">' + figHtml(d, data) +", "aria-labelledby=\"stg-q\">' + fig +"),
  ("ev.forEach(function (e, i) { if (e && e.f) imgs.push(i); });\n    var photo = !!(data.form && data.form.photo);",
   "var photo = !!(data.form && data.form.photo);\n    ev.forEach(function (e, i) { if (e && e.f && (photo || e.k !== 'Family Story')) imgs.push(i); });   // a typed title page is no picture: show the evidence instead"),
 ],
 'discoveries.html': [
  ("    cap.classList.toggle('pc', on);\n    if (!on) return;\n", "    cap.classList.toggle('pc', on);\n    if (!on) { if (d && d.c) cap.innerHTML = pcText(d.c, (d.pp || []).map(function (q) { return q[1]; }).filter(Boolean), d.y || (d.x && d.x.y)); return; }   // a photo's caption links its people, places and dates like every other caption\n"),
  ("'<span class=\"fr-th paper\" aria-hidden=\"true\"><small>' + esc(o.mast || 'Newspaper') + '</small>' + esc(o.t) + '</span>'",
   "'<span class=\"fr-th paper\" aria-hidden=\"true\">' + (pdPaper(o.x) ? '<small>Newspaper</small>' + esc(pdPaper(o.x)) : 'Newspaper') + '</span>'"),
  ("var h = isAll() ? (window.FFShare && FFShare.on ? 'Showing ' + esc(FFShare.phrase) : 'Showing every branch') : 'Showing ' + esc(selWhere());\n",
   "var h = [];   // the family itself is named once, at the top of the page\n    if (window.FFShare && FFShare.on) h.push('Showing ' + esc(isAll() ? FFShare.phrase : selWhere()));\n"),
  ("if (lines.length) h += ' · family lines picked: ' + esc(lines.join(', ')) + ' (the surprises follow them)';",
   "if (lines.length) h.push('Family lines picked: ' + esc(lines.join(', ')));"),
  ("if (!isAll() && !(window.FFShare && FFShare.on)) h += ' · <button type=\"button\" id=\"fr-all\">Show every branch</button>';",
   "if (!isAll() && !(window.FFShare && FFShare.on)) h.push('<button type=\"button\" id=\"fr-all\">Show every branch</button>');"),
  ("document.getElementById('fr-scope').innerHTML = h + '.';", "document.getElementById('fr-scope').innerHTML = h.join(' · ');"),
 ],
 'across.html': [
  ("none = !!(st && window.FFLines && FFLines.active().length && /^Showing 0 /.test(st.textContent));",
   "none = !!(st && /^Showing 0 /.test(st.textContent)), byLine = !!(window.FFLines && FFLines.active().length);"),
  ("if (none) st.textContent = 'No crossings on the lines picked';", "if (none) st.textContent = byLine ? 'No crossings on the lines picked' : 'No crossing on record yet';"),
  ("note.innerHTML = 'None of these crossings are on the family lines you picked. <button",
   "note.innerHTML = (byLine ? 'None of these crossings are on the family lines you picked.' : 'We haven’t found an ocean crossing for this family yet.') + ' <button"),
  ("cursor:pointer\">Show all lines</button>';", "cursor:pointer\">' + (byLine ? 'Show all lines' : 'Show every crossing') + '</button>';"),
  ("var c = document.querySelector('#ff-lines .fl-clear'); if (c) c.click(); });", "var c = document.querySelector(byLine ? '#ff-lines .fl-clear' : '#pills .pill.all'); if (c) c.click(); });"),
 ],
}
ch = []
for f, eds in E.items():
    if not os.path.exists(f): continue
    s0 = s = open(f, encoding='utf-8').read()
    for a, b in eds:
        if b in s: continue
        assert s.count(a) == 1, (f, s.count(a), a[:80])
        s = s.replace(a, b)
    if s != s0:
        ch.append(f)
        if '--check' not in sys.argv: open(f, 'w', encoding='utf-8').write(s)
print('up to date' if not ch else ('would change ' if '--check' in sys.argv else 'updated ') + ', '.join(ch))
sys.exit(bool(ch) and '--check' in sys.argv)
