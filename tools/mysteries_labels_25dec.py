#!/usr/bin/env python3
"""Family Mysteries labels (Halley, 25 Dec 2026), the part that needs no new wording. Same file in every archive.
The repeated "What we need" label goes; the question to the family stays (FQC-034), on the Mysteries page and where
Discoveries shows a question. The heading "What that suggests (not proof)" becomes "What seems likely" or "What we
don't know" only with the Research Desk's wording per question (tools/mysteries_evidence_25dec.py on Clint's site).
    python3 tools/mysteries_labels_25dec.py [--check]"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
EDITS = {'mysteries.html': [('<span class="lab">What we need</span>', '')],
         'discoveries.html': [("if (m.need) { var lb = document.createElement('b'); lb.textContent = 'What we need'; n.append(lb, document.createTextNode(m.need)); }",
                               "if (m.need) n.textContent = m.need;   /* FQC-034 */")]}
changed = []
for f, E in EDITS.items():
    if not os.path.exists(f): continue
    s0 = s = open(f, encoding='utf-8').read()
    for a, b in E: s = s.replace(a, b)
    if s != s0:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(s)
print('up to date' if not changed else ('would change ' if CHECK else 'updated ') + ', '.join(changed))
sys.exit(bool(changed) and CHECK)
