"""Wheel: names in the outer rings never run into the small "has records" dot.
The name gets only the room the ring really has, sits a little toward the centre when there is a dot,
and shrinks slightly if it still would not fit.  python3 -I tools/wheel/fit_labels.py IN OUT"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
if 'const hasDot = getImages(p).length > 0;' in s:
    sys.exit('Already fitted.')
def swap(old, new):
    global s
    if s.count(old) != 1:
        sys.exit('Wheel page has changed; could not find: ' + old.strip()[:60])
    s = s.replace(old, new)
swap("""          const fontSize = Math.max(3.6, Math.min(baseFont, wedgeW * 0.82));
          const maxChars = Math.max(8, Math.floor((ringDepth - 10) / (fontSize * 0.54)));
          const label = truncateLabel(shortDisplayName(p, d.gen), maxChars);
""", """          let fontSize = Math.max(3.6, Math.min(baseFont, wedgeW * 0.82));
          // room along the ring for the name: less when the "has records" dot sits at the outer end
          const hasDot = getImages(p).length > 0;
          const room = ringDepth - 8 - (hasDot ? 9 : 0);
          const maxChars = Math.max(6, Math.floor(room / (fontSize * 0.54)));
          const label = truncateLabel(shortDisplayName(p, d.gen), maxChars);
          const estW = label.length * fontSize * 0.56;
          if (estW > room) fontSize = Math.max(3.6, fontSize * room / estW);
          const rText = rMid - (hasDot ? 4.5 : 0);
""")
swap("""            .attr('transform', `translate(${x}, ${y}) rotate(${rotDeg})`);

          gText.append('text')
            .attr('text-anchor', 'middle')
            .attr('dominant-baseline', 'central')
            .attr('fill', textColor)
            .attr('font-size', `${fontSize}px`)
            .attr('font-weight', d.gen <= 5 ? '500' : '400')""", """            .attr('transform', `translate(${rText * Math.sin(d.midAngle)}, ${-rText * Math.cos(d.midAngle)}) rotate(${rotDeg})`);

          gText.append('text')
            .attr('text-anchor', 'middle')
            .attr('dominant-baseline', 'central')
            .attr('fill', textColor)
            .attr('font-size', `${fontSize}px`)
            .attr('font-weight', d.gen <= 5 ? '500' : '400')""")
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('Wrote ' + sys.argv[2])
