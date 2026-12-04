"""Timeline cards say each thing once, and the frog note sits at the foot of the home page (Halley, 3 Dec 2026, 10:24 pm).

From her QC of Clint's site, applied to every family site (her pick, "both sites"):
  T1 storymap  - the small line under a timeline headline is "kind first, then new years":
                 "Lived here · to 1850", "Moved · arrived 1735", "Featured document · [names]", "Family lore · [place]".
                 No surname (the colour and the branch pills say it), no branch name, and no year the badge already shows.
                 The line is left out when it would say nothing new. Same words on the Waterfall layout (top right) .
  T2 storymap  - no status words ("Unproven (tree only)", "Probable Route"...) on timeline cards. A move the map draws
                 dashed gets a dashed card edge in its branch colour instead, and one quiet key line above the list
                 says what the dashed edge means (shown only when such a card is on screen).
  T3 index     - the frog note ("Links between generations...") moves from under the cards to the very foot of the
                 page, right above the "Made by" band.
Run from the repo root; safe to run again ("already" when done). Every step asserts it found its target.
    python3 -I tools/timeline_tidy.py
On Halley's site, rebuild the map-first trial afterwards: tools/storymap/map_first.py storymap.html storymap-trial-mapfirst.html
"""
import os, re

def load(p): return open(p, encoding='utf-8').read()
def save(p, s): open(p, 'w', encoding='utf-8').write(s)
def swap(s, old, new, label, marker=None):
    if (marker or new) in s: print('  already:', label); return s
    n = s.count(old); assert n == 1, f'{label}: target found {n} times'
    print('  done:', label); return s.replace(old, new)

KEY = ("${filtered.some((i) => i.dashed) ? `<p class=\"text-sm text-inkMuted mb-3\"><span style=\"display:inline-block;width:22px;height:12px;"
       "border:2px dashed #545E58;border-radius:4px;vertical-align:-1px;margin-right:6px\"></span>A dashed edge: the move rests on a family tree "
       "or a best guess, not on a record.</p>` : ''}")
META = "${[it.kl, it.rest].filter(Boolean).join(' &bull; ')}"

for p in ['storymap.html']:
    s = load(p); print(p)
    s = swap(s, "      const tag = (b, text) => (many ? `${short(b)} • ${text}` : text);\n",
                "      const tag = (b, text) => (many ? `${short(b)} • ${text}` : text);\n"
                "      // T1 (Halley, 3 Dec 2026): the line under a headline says what kind of entry it is, then only years the badge doesn't show.\n"
                "      const tlRest = (era, y) => { era = String(era || '').trim(); if (!era || era === String(y)) return '';\n"
                "        const m = era.match(/^(?:by |about |c\\.\\s*)?(\\d{4})\\s*[–-]\\s*(.+)$/); return m && +m[1] === +y ? 'to ' + m[2] : era; };\n",
             'T1 helper')
    s = swap(s, "category: tag(e.branch, e.lines), desc: e.hook,",
                "category: tag(e.branch, e.lines), kl: 'Lived here', rest: tlRest(e.era, e.s), desc: e.hook,", 'T1 eras')
    s = swap(s, "            desc: d.c, lat: era ? era.lat : NaN,",
                "            kl: d.k === 'Homestead/Place' || d.k === 'Portrait' ? 'Featured photo' : 'Featured document', rest: d.n.join('; '),\n"
                "            desc: d.c, lat: era ? era.lat : NaN,", 'T1 featured documents')
    s = swap(s, "          desc: m.storyNote || (isUncertain\n            ? `${statusText}: move from ${m.from} to ${m.to}.`\n            : `Moved from ${m.from} to ${m.to}.`),\n",
                "          kl: 'Moved', rest: m.yA && m.yA !== m.yL ? 'arrived ' + m.yA : '', dashed: isUncertain,   // T1, T2\n"
                "          desc: m.storyNote || `Moved from ${m.from} to ${m.to}.`,\n", 'T1/T2 moves')
    s = swap(s, "category: 'Historical Context', desc: h.desc,", "category: 'Historical Context', kl: 'Historical context', rest: h.place, desc: h.desc,", 'T1 history')
    s = swap(s, "category: 'Family lore', desc: L.desc,", "category: 'Family lore', kl: 'Family lore', rest: L.place, desc: L.desc,", 'T1 family lore')
    # compact layout
    s = swap(s, "        container.innerHTML = `<div class=\"space-y-2.5\">${filtered.map((it) => `",
                "        container.innerHTML = `" + KEY + "<div class=\"space-y-2.5\">${filtered.map((it) => `", 'T2 key line (compact)')
    s = swap(s, "it.isDoc ? 'bg-white border-ink/50 border-l-4' : 'bg-white border-hairline'}\">\n            <div class=\"flex items-start gap-3\">",
                "it.isDoc ? 'bg-white border-ink/50 border-l-4' : 'bg-white border-hairline'}\" style=\"${it.dashed ? `border:2px dashed ${it.col}` : ''}\">\n            <div class=\"flex items-start gap-3\">",
             'T2 dashed edge (compact)')
    s = swap(s, "<div class=\"text-[11px] text-inkMuted mb-1\">${it.place} &bull; ${it.category}</div>",
                "${(it.kl || it.rest) ? `<div class=\"text-[11px] text-inkMuted mb-1\">" + META + "</div>` : ''}", 'T1 line under the headline (compact)')
    # waterfall layout
    s = swap(s, "      container.innerHTML = `\n        <div class=\"timeline-spine\"></div>",
                "      container.innerHTML = `" + KEY + "\n        <div class=\"timeline-spine\"></div>", 'T2 key line (waterfall)')
    s = swap(s, "style=\"${it.isLore ? 'background:#EEF5F3;border-color:#9CC1BA' : ''}\">",
                "style=\"${it.isLore ? 'background:#EEF5F3;border-color:#9CC1BA' : ''}${it.dashed ? `border:2px dashed ${it.col}` : ''}\">", 'T2 dashed edge (waterfall)')
    s = swap(s, "'text-inkMuted'}\">${it.category}</span>", "'text-inkMuted'}\">${it.kl || it.category}</span>", 'T1 kind top right (waterfall)')
    s = swap(s, "<div class=\"text-[11px] font-medium text-inkMuted mb-2\">${it.place}</div>",
                "${it.rest ? `<div class=\"text-[11px] font-medium text-inkMuted mb-2\">${it.rest}</div>` : ''}", 'T1 years or place under the title (waterfall)')
    save(p, s)

p = 'index.html'; s = load(p); print(p)
m = re.search(r'\n    <p class="proof-note">.*?</p>\n', s, re.S)
if m and s.index(m.group(0)) < s.index('</main>'):
    note = m.group(0); s = s.replace(note, '\n', 1)
    assert s.count('\n<footer>') == 1, 'T3: footer not found once'
    s = s.replace('\n<footer>', '\n  <div class="proof-foot" style="max-width:720px;margin:28px auto 0;padding:0 16px">' + note.strip('\n').strip() + '</div>\n<footer>', 1)
    print('  done: T3 frog note at the foot of the page')
else:
    assert 'class="proof-foot"' in s, 'T3: note not found'
    print('  already: T3 frog note at the foot of the page')
save(p, s)
print('Timeline tidy done.')
