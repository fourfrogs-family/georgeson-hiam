#!/usr/bin/env python3
"""readableOn: white or #2a1a2c, whichever has the higher WCAG contrast on the chip colour (06 M-53a). Same in every archive."""
import re, sys
NEW = '''function readableOn(hex) {
      const h = String(hex || '').replace('#', '');
      if (h.length !== 6) return '#FFFFFF';
      // WCAG 2.2 contrast (06 M-53a, 12 Dec 2026): white or the brand dark, whichever reads better on this colour
      const lum = (x) => { const lin = (i) => { const v = parseInt(x.slice(i, i + 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * lin(0) + 0.7152 * lin(2) + 0.0722 * lin(4); };
      const L = lum(h), D = lum('2a1a2c');
      return 1.05 / (L + 0.05) >= (L + 0.05) / (D + 0.05) ? '#FFFFFF' : '#2a1a2c';
    }'''
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
s2, n = re.subn(r'function readableOn\(hex\) \{.*?\n    \}', lambda m: NEW, s, count=1, flags=re.S)
assert n == 1, 'readableOn not found'
OLD_T = "        map[f.key] = hslToHex((h + hueLean[i % hueLean.length] + 360) % 360, ns, nl);"
NEW_T = '''        // a picked chip is filled with this colour, so its name needs 4.5:1 in white or the brand dark: a mid-tone steps darker until it has it
        let tl = nl, hex = hslToHex((h + hueLean[i % hueLean.length] + 360) % 360, ns, tl);
        while (tl > 18 && chipContrast(hex) < 4.5) { tl -= 2; hex = hslToHex((h + hueLean[i % hueLean.length] + 360) % 360, ns, tl); }
        map[f.key] = hex;'''
HELPER = '''    function chipContrast(hex) {
      const x = String(hex || '').replace('#', ''); if (x.length !== 6) return 21;
      const lum = (y) => { const lin = (i) => { const v = parseInt(y.slice(i, i + 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * lin(0) + 0.7152 * lin(2) + 0.0722 * lin(4); };
      const L = lum(x), D = lum('2a1a2c');
      return Math.max(1.05 / (L + 0.05), (L + 0.05) / (D + 0.05));
    }
    function lineTintsFor(branchKey) {'''
if 'function chipContrast' not in s2:
    assert s2.count(OLD_T) == 1 and s2.count('    function lineTintsFor(branchKey) {') == 1
    s2 = s2.replace(OLD_T, NEW_T).replace('    function lineTintsFor(branchKey) {', HELPER, 1)
open(p, 'w', encoding='utf-8').write(s2); print('ok', p)
