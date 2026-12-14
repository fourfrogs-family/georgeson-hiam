#!/usr/bin/env python3
"""Wheel names read the same way at every Depth (Halley, 13 Dec 2026, 2:41 and 2:50 pm PT).

The names from the great-grandparents outward were every size from 3.6 to 9.2 (each ring had its own size and then
shrank to fit), and nearly all ran along the radius, even in wedges much wider than the ring is deep. Now, at every
Depth setting:
  - every name from the 4th ring out is one size and one weight (Inter 400); the size depends only on the Depth;
  - a name runs the way that shows the most of it: along its ring or out from the centre (Halley, 3:02 pm PT: "Rose
    Elizabeth Stockman" fits out from the centre, like "Leonard Burt 'Bud' Harris"); when both show it all, wide wedges
    read along the ring; the bottom half is turned so nothing reads upside down;
  - a name is never cut: the full proper name when it fits, else a whole part is left out (ffNameChoices: without the
    nickname; known-by name + birth surname, e.g. "Peggy Berg"; first + birth surname; known-by name; first name);
    where not even the first name fits, the wedge shows no name (the person is still in the list and search).
    The parents' and grandparents' rings use the same choices instead of "…".
The parents', grandparents' and phone names keep their own rules.

Same file in harris-ledford-archive, georgeson-hiam and mustermann-vandersample; change all three together.
Idempotent. Usage: python3 tools/wheel_deep_labels_13dec.py [--check]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'wheel.html')
MARK = 'DEEPLBL-13DEC'

OLD = """          const gText = labelG.append('g')
            .attr('class', 'wedge-label')
            .attr('data-ahn', d.ahn)
            .attr('transform', `translate(${rText * Math.sin(d.midAngle)}, ${-rText * Math.cos(d.midAngle)}) rotate(${rotDeg})`);

          gText.append('text')
            .attr('text-anchor', 'middle')
            .attr('dominant-baseline', 'central')
            .attr('fill', textColor)
            .attr('font-size', `${fontSize}px`)
            .attr('font-weight', d.gen <= 5 ? '500' : '400')
            .attr('font-family', 'Inter, sans-serif')
            .text(label);
"""

NEW = """          if (ffOneSizeNames) ffDeepName(labelG, d, p, rMid, textColor, hasDot);   // DEEPLBL-13DEC
          else {
          const gText = labelG.append('g')
            .attr('class', 'wedge-label')
            .attr('data-ahn', d.ahn)
            .attr('transform', `translate(${rText * Math.sin(d.midAngle)}, ${-rText * Math.cos(d.midAngle)}) rotate(${rotDeg})`);

          gText.append('text')
            .attr('text-anchor', 'middle')
            .attr('dominant-baseline', 'central')
            .attr('fill', textColor)
            .attr('font-size', `${fontSize}px`)
            .attr('font-weight', d.gen <= 5 ? '500' : '400')
            .attr('font-family', 'Inter, sans-serif')
            .text(label);
          }
"""

HELPER_ANCHOR = "    function getRingRadii(maxGen) {"

# the parents' and grandparents' rings (names along the ring) cut a long name with "…"; now they drop a whole part
TANG_OLD = """          let shown = fullName;
          while (measure() > room && shown.length > 4) {
            shown = shown.slice(0, -1);
            nameText.select('textPath').text(shown.trim() + '…');
          }
"""
TANG_NEW = """          // DEEPLBL-13DEC: never cut a name; leave out a whole part instead (ffNameChoices)
          if (measure() > room) {
            const ffCh = ffNameChoices(p); let ffOk = false;
            for (const c of ffCh) { nameText.select('textPath').text(c); if (measure() <= room) { ffOk = true; break; } }
            if (!ffOk) nameText.select('textPath').text('');
          }
"""

HELPER = r"""    // DEEPLBL-13DEC (Halley, 13 Dec 2026): at every Depth, every name from the 4th ring out is one size and weight.
    // It runs along its ring when the wedge is wider than the ring is deep, else along the radius; never upside down;
    // shortened with "…", and left out where not even three letters fit (the person stays in the list and search).
    // One size for every name from the 4th ring out, at every Depth: the size follows the Depth setting only.
    const ffOneSizeNames = true;
    function ffDeepPx() { const n = shownGen(); return n <= 5 ? 8.4 : n === 6 ? 7.6 : n === 7 ? 6.8 : n === 8 ? 6.2 : n === 9 ? 5.8 : 5.4; }
    // A name is never cut. If the whole proper name doesn't fit, a whole part is left out, in this order (Halley,
    // 13 Dec 3:04 / 3:06 pm PT): the full name as recorded; without the nickname; the name they were known by + the
    // birth surname (a woman's maiden name before her middle name: "Peggy Berg"); first + birth surname; the known-by
    // name alone; the first name alone. A known-by name comes only from the record: a nickname in quotes in the name,
    // or a one-word other name listed first (e.g. otherNames "Peggy; ...").
    const FF_TITLE = /^(?:Col|Capt|Lt|Gen|Maj|Dr|Rev|Sgt|Pvt|Prvt|Cpl|Mr|Mrs|Ms|Hon|Sen|Sr|Jr)\.?$/;
    const FF_NICK = { Margaret: ['Peggy', 'Peg', 'Maggie', 'Meg', 'Madge', 'Daisy'], Elizabeth: ['Betsy', 'Betty', 'Beth', 'Bess', 'Bessie', 'Liz', 'Lizzie', 'Eliza', 'Libby'],
      Mary: ['Polly', 'Molly', 'Mamie', 'Mae'], Catherine: ['Kate', 'Kitty', 'Katie', 'Cathy'], Katherine: ['Kate', 'Kitty', 'Katie', 'Kathy'],
      Mehitabel: ['Mabel', 'Hitty'], William: ['Bill', 'Billy', 'Will', 'Willie'], Robert: ['Bob', 'Bobby', 'Rob', 'Bert'], Richard: ['Dick', 'Rick'],
      Henry: ['Hank', 'Harry'], John: ['Jack', 'Johnny'], James: ['Jim', 'Jimmy', 'Jamie'], Charles: ['Charlie', 'Chuck'], Edward: ['Ed', 'Ted', 'Ned', 'Eddie'],
      Leonard: ['Len', 'Lenny'], Walter: ['Walt'], Thomas: ['Tom', 'Tommy'], Joseph: ['Joe', 'Joey'], Dorothy: ['Dot', 'Dolly', 'Dottie'],
      Sarah: ['Sally', 'Sadie'], Susan: ['Sue', 'Susie'], Frances: ['Fanny', 'Fran'], Martha: ['Patsy', 'Mattie'], Abigail: ['Abby', 'Nabby'],
      Wilhelmina: ['Minnie', 'Mina'], Johanna: ['Jenny', 'Hanna'], Kirsten: ['Kate'], Benjamin: ['Ben'], Samuel: ['Sam'], Theodore: ['Ted', 'Teddy'],
      Frederick: ['Fred', 'Freddie'], Albert: ['Al', 'Bert'], Alfred: ['Alf', 'Fred'], Rebecca: ['Becky'], Patricia: ['Pat', 'Patty'], Barbara: ['Barb'],
      Helen: ['Nell', 'Nellie'], Eleanor: ['Nell', 'Nellie', 'Ellie'], Ellen: ['Nell', 'Nellie'], Isabella: ['Bella'], Virginia: ['Ginny'], Lucinda: ['Lucy', 'Cindy'] };
    function ffNameChoices(p) {
      if (!p) return [];
      if (p.private) return ['Private'];
      const raw = String(p.name || '').replace(/\s+/g, ' ').trim(), q = raw.match(/["\u201C]([^"\u201D]+)["\u201D]/);
      let known = q ? q[1].trim() : '';
      // an other name counts as "known as" only when it is a usual short form of the first name (Margaret: Peggy), never
      // a spelling, a translation or a surname (06 F-bp-b, 14 Dec)
      if (!known && p.otherNames) {
        const first0 = String(p.given || '').split(' ')[0], nicks = FF_NICK[first0] || [];
        String(p.otherNames).split(/[;,]/).map((x) => x.trim()).some((o) => (nicks.includes(o) ? (known = o, true) : false));
      }
      const words = raw.replace(/["\u201C][^"\u201D]+["\u201D]/, ' ').replace(/\([^)]*\)/g, ' ').split(' ').filter((w) => w && !FF_TITLE.test(w));
      const first = words[0] || '', sur = String(p.surname || '').trim();
      const si = sur ? words.lastIndexOf(sur.split(' ')[0]) : -1;
      const last = si > 0 ? words.slice(si).join(' ') : (sur || (words.length > 1 ? words[words.length - 1] : ''));
      const out = [raw.split(' ').filter((w) => !FF_TITLE.test(w)).join(' '), words.join(' ')];
      if (known && last) out.push(known + ' ' + last);
      if (first && last) out.push(first + ' ' + last);
      if (known) out.push(known);
      out.push(first);
      return [...new Set(out.map((x) => x.trim()).filter(Boolean))];
    }
    // Every name reads left to right, or bottom to top where it stands nearly upright: a name never tips more than
    // 10 degrees past upright (Halley, 14 Dec 12:12 pm PT: "some names are still flipping upside down"; the old 30-degree
    // allowance turned names in the upper-left of the fan upside down). a = the wedge's middle, in radians clockwise
    // from the top of the screen. The text's own turn is a (along the ring) or a - 90 (across it, outwards); each rule
    // keeps that turn between -100 and +80 degrees, flipping the name round when it would fall outside.
    function ffDeg(a) { let x = ((a * 180 / Math.PI) % 360 + 360) % 360; return x > 180 ? x - 360 : x; }
    function ffArcFlip(a) { const x = ffDeg(a); return !(x > -100 && x <= 80); }     // text along the ring: run it the other way
    function ffRadialIn(a) { const x = ffDeg(a); return !(x > -10 && x <= 170); }    // text across the ring: run it inwards
    function ffDeepName(labelG, d, p, rMid, textColor, hasDot) {
      const choices = ffNameChoices(p), px = ffDeepPx();
      if (!choices.length) return;
      const depth = d.outerR - d.innerR, span = d.endAngle - d.startAngle, wide = span * rMid > depth * 1.15;
      const norm = (((d.midAngle * 180 / Math.PI) % 360) + 360) % 360;
      const pad = Math.min(0.04, span * 0.08), a0 = d.startAngle + pad, a1 = d.endAngle - pad;
      // room each way: along the ring (needs the ring deep enough for one line) or out from the centre (needs the wedge
      // wide enough for one line). The name goes the way that shows the most of it (Halley, 3:02 pm PT).
      const along = px * 1.1 <= depth ? (a1 - a0) * rMid : 0;
      const radial = px * 1.1 <= span * rMid ? depth - 6 - (hasDot ? 9 : 0) : 0;
      if (!along && !radial) return;
      const g = labelG.append('g').attr('class', 'wedge-label').attr('data-ahn', d.ahn);
      const t = (sel) => sel.attr('dominant-baseline', 'central').attr('fill', textColor).attr('font-size', px + 'px')
        .attr('font-weight', '400').attr('font-family', 'Inter, sans-serif');
      const probe = t(g.append('text')), width = (c) => { probe.text(c); try { return probe.node().getComputedTextLength(); } catch (e) { return 0; } };
      let pick = null, useAlong = false;
      for (const c of choices) {
        const w = width(c), fa = w <= along, fr = w <= radial;
        if (fa || fr) { pick = c; useAlong = fa && fr ? wide : fa; break; }
      }
      probe.remove();
      if (!pick) { g.remove(); return; }
      if (useAlong) {
        const upright = !ffArcFlip(d.midAngle);
        const r = rMid, from = upright ? a0 : a1, to = upright ? a1 : a0, id = 'ffdeep-' + d.ahn;
        g.append('path').attr('id', id).attr('fill', 'none').attr('stroke', 'none')
          .attr('d', `M ${r * Math.sin(from)} ${-r * Math.cos(from)} A ${r} ${r} 0 ${(a1 - a0) > Math.PI ? 1 : 0} ${upright ? 1 : 0} ${r * Math.sin(to)} ${-r * Math.cos(to)}`);
        t(g.append('text')).append('textPath').attr('href', '#' + id).attr('startOffset', '50%').attr('text-anchor', 'middle').text(pick);
      } else {
        const rText = rMid - (hasDot ? 4.5 : 0), left = ffRadialIn(d.midAngle);
        const rot = (d.midAngle * 180 / Math.PI) - 90 + (left ? 180 : 0);
        g.attr('transform', `translate(${rText * Math.sin(d.midAngle)}, ${-rText * Math.cos(d.midAngle)}) rotate(${rot})`);
        t(g.append('text')).attr('text-anchor', 'middle').text(pick);
      }
    }

"""


def main():
    check = '--check' in sys.argv
    s = open(PAGE, encoding='utf-8').read()
    t = s
    start = t.find('    // ' + MARK + ' (Halley')
    if start >= 0:
        end = t.index(HELPER_ANCHOR, start)
        t = t[:start] + HELPER + t[end:]
    else:
        if t.count(HELPER_ANCHOR) != 1:
            sys.exit('wheel_deep_labels_13dec: getRingRadii not found once in wheel.html')
        t = t.replace(HELPER_ANCHOR, HELPER + HELPER_ANCHOR, 1)
    if 'ffDeepName(labelG, d, p, rMid, textColor, hasDot);   // ' + MARK not in t:
        if t.count(OLD) != 1:
            sys.exit('wheel_deep_labels_13dec: the outer-ring label block was not found once in wheel.html')
        t = t.replace(OLD, NEW, 1)
    if TANG_NEW not in t:
        if t.count(TANG_OLD) != 1:
            sys.exit('wheel_deep_labels_13dec: the inner-ring name fit was not found once in wheel.html')
        t = t.replace(TANG_OLD, TANG_NEW, 1)
    for old, new in ((
            "      const upright = !(norm > 90 && norm < 270);\n      const lines = [];",
            "      const upright = !ffArcFlip(d.midAngle);   // DEEPLBL-13DEC: never downhill\n      const lines = [];"),
            ("        while (m() > room && s.length > 2) { s = s.slice(0, -1); tp.text(s.trim() + '\\u2026'); }",
             "        if (m() > room) tp.text('');   // DEEPLBL-13DEC: never half a name"),
            (
            "          const upright = !(norm > 90 && norm < 270);       // bottom half reads the other way round",
            "          const upright = !ffArcFlip(d.midAngle);       // DEEPLBL-13DEC: never downhill"),
            ("          const hasDot = getImages(p).length > 0;",
             "          const hasDot = false;   // DEEPLBL-13DEC: no records dot on the wedge (Halley, 14 Dec)"),
            ("          if (getImages(p).length > 0) {\n            const dotR = d.outerR - 4.5;",
             "          if (false && getImages(p).length > 0) {   // DEEPLBL-13DEC: the dot sat on names; colour by Records shows it\n            const dotR = d.outerR - 4.5;"),
            ('const useTangential = d.gen <= 3 || (d.gen === 4 && shownGen() === 5);', 'const useTangential = d.gen <= 3 || (!ffOneSizeNames && d.gen === 4 && shownGen() === 5);   // DEEPLBL-13DEC: ring 4 like every outer ring'), ("          while (measure() > room && fitPx > 7.8) {\n            fitPx -= 0.3;\n            nameText.attr('font-size', `${fitPx}px`);\n          }", "          while (!ffOneSizeNames && measure() > room && fitPx > 7.8) {   // DEEPLBL-13DEC: one size per ring\n            fitPx -= 0.3;\n            nameText.attr('font-size', `${fitPx}px`);\n          }")):
        if new not in t:
            if t.count(old) != 1:
                sys.exit('wheel_deep_labels_13dec: a ring-4 or inner-ring line was not found once in wheel.html')
            t = t.replace(old, new, 1)
    if t == s:
        print('wheel_deep_labels_13dec: all applied')
        return 0
    if check:
        print('wheel_deep_labels_13dec: NOT applied (run without --check)')
        return 1
    open(PAGE, 'w', encoding='utf-8').write(t)
    print('wheel_deep_labels_13dec: applied')
    return 0


if __name__ == '__main__':
    sys.exit(main())
