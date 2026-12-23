#!/usr/bin/env python3
"""MYSTERIES-STABLE-23DEC (Founder QC 23 Dec item 17): on Family Mysteries, Previous and Skip/Next stay in the
same place as the questions change. The picture or records area keeps one height, the question keeps room
for three lines, the Back line keeps its room when a question has none, and Skip and Next are one width.
Also (Pair B, 23 Dec): an old mysteries.html#question link opens that question, not the first one.
Same change in all three archives (mysteries-page.css + mysteries-page.js). Idempotent; --check exits 1.
Usage: python3 tools/mysteries_stable_23dec.py [--check]"""
import sys, re

CSS = """/* MYSTERIES-STABLE-23DEC (Founder QC item 17): Previous and Skip keep one place from question to question */
.stg-card { --stg-media-h: clamp(200px, calc(100vh - 500px), 560px); }
@media (max-width: 640px) { .stg-card { --stg-media-h: clamp(130px, calc(100vh - 530px), 320px); } }
.stg-card > .stg-fig, .stg-card > .stg-recs { box-sizing: border-box; height: var(--stg-media-h); }
.stg-card > .stg-fig { align-items: center; }
.stg-card > .stg-fig .stg-ph { max-height: 100%; }
.stg-card > .stg-fig .stg-ph img { max-height: var(--stg-media-h); }
.stg-card > .stg-fig .stg-ph.wide img { height: min(var(--stg-media-h), clamp(160px, 30vh, 260px)); }
.stg-card > .stg-recs { overflow: auto; align-content: start; overscroll-behavior: contain; }
.stg-card > .stg-q { min-height: 2.5em; display: flex; align-items: center; justify-content: center; }
/* 06 F-fq-b: a photo question's tag row sits inside the same room (its height is taken from the picture area) */
.stg-card > .st-row { box-sizing: border-box; height: 24px; overflow: hidden; }
.stg-card > .stg-fig:has(+ .st-row) { height: calc(var(--stg-media-h) - 30px); }
@media (max-width: 640px) { .stg-card > .st-row { height: 44px; } .stg-card > .stg-fig:has(+ .st-row) { height: calc(var(--stg-media-h) - 50px); } .stg-card > .stg-q { min-height: 3.75em; } }
.stg-back.stg-back-none { min-height: 44px; visibility: hidden; }
.stg-b[data-stg="next"] { min-width: 6.6em; justify-content: center; }
/* the new question slides in, but the answer box and Previous / Skip under it do not move */
.stg.stg-in-r .stg-card, .stg.stg-in-l .stg-card { animation: none; }
.stg.stg-in-r .stg-card > :not(.stg-slot) { animation: stg-in-r .18s ease-out; }
.stg.stg-in-l .stg-card > :not(.stg-slot) { animation: stg-in-l .18s ease-out; }
@media (prefers-reduced-motion: reduce) { .stg.stg-in-r .stg-card > *, .stg.stg-in-l .stg-card > * { animation: none; } }
/* /MYSTERIES-STABLE-23DEC */
"""

def js(s):
    s = s.replace("if (!recs.length) return '';", "if (!recs.length) return '<div class=\"stg-fig stg-fig-none\" aria-hidden=\"true\"></div>';   // MYSTERIES-STABLE-23DEC: keep the room", 1)
    s = re.sub(r"(return a \? '<p class=\"stg-back\">.*?) : '';", r"\1 : '<p class=\"stg-back stg-back-none\" aria-hidden=\"true\"></p>';", s, count=1)
    # Previous and Skip stay under the pointer: the page no longer scrolls up to the card top when they are used
    s = s.replace("if (g) { if (g.getAttribute('data-stg') === 'next') deckGo(1, 'left'); else deckGo(-1, 'right'); return; }",
                  "if (g) { if (g.getAttribute('data-stg') === 'next') deckGo(1, 'left', true); else deckGo(-1, 'right', true); return; }   // MYSTERIES-STABLE-23DEC: stay put", 1)
    s = s.replace("function deckGo(by, how) {", "function deckGo(by, how, stay) {", 1)
    s = s.replace("if (top.getBoundingClientRect().top < headH()) bringIntoView(top, true);", "if (!stay && top.getBoundingClientRect().top < headH()) bringIntoView(top, true);", 1)
    # Pair B 23 Dec: an old #question link opens that question. The page tidies its address before the end of
    # start-up, so the hash is read once at the start (startId) instead of at the end.
    s = s.replace("  if (params.get('open')) openQuestion(params.get('open'), true); else openHash();",
                  "  if (params.get('open')) openQuestion(params.get('open'), true); else if (startId) { if (startId.indexOf('ask-') === 0) openAsk(startId); else openQuestion(startId, true); }   // MYSTERIES-STABLE-23DEC: old #links", 1)
    return s

def css(s):
    s = re.sub(r'/\* MYSTERIES-STABLE-23DEC.*?/\* /MYSTERIES-STABLE-23DEC \*/\n', '', s, flags=re.S)
    return s.rstrip('\n') + '\n' + CSS

def main():
    check = '--check' in sys.argv; changed = False
    for f, fn in (('mysteries-page.css', css), ('mysteries-page.js', js)):
        s = open(f, encoding='utf-8').read(); t = fn(s)
        if t != s:
            changed = True
            if not check: open(f, 'w', encoding='utf-8').write(t); print('updated', f)
    if check: sys.exit(1 if changed else 0)

if __name__ == '__main__': main()
