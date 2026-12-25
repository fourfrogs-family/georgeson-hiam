#!/usr/bin/env python3
"""The family newspaper: Newspapers you read like a daily paper (Halley, 15 Dec 2026). Its masthead name is chosen per family (masthead()); "The Family Daily" was dropped because Dailey is a family surname.

Halley, 14 Dec 2026 5:44 pm PT, on the Newspapers carousel: picture sizes jump with the file, tall clippings
run out of the frame, the Highlighter, the transcript and the number of people tagged are missing, the
controls don't match the brand, and "most of all it doesn't look like a newspaper". Keep seeing each
clipping on its own, but add "a paper with sections that you literally read through, like the daily
paper, but each section is on your family".

What this does to discoveries.html (same file in georgeson-hiam, harris-ledford-archive, mustermann-vandersample):
  1. Newspapers opens on the family paper (masthead() below picks its name): a masthead, a Front page, then Family news, Weddings and
     Obituaries pages. Previous/Next turns the pages in order, a section button jumps to its first page,
     Years narrows what is printed. Every story has the same fixed slot (kicker, headline, picture frame,
     a few lines of text, paper and "N people tagged"), so nothing jumps (the "fixed" rule).
  2. A story opens in the shared picture viewer (the one Finds, the album and records use): same top
     bar, round arrows, Source / People N / Transcript / Zoom buttons, plus "Highlight names". In paper
     mode the viewer keeps one size; the clipping is shown whole inside it and never bigger than its own
     pixels (Design Bible 04 §7a F2/F4). The old one-clipping reader is no longer shown.
  3. Transcripts and name boxes come from tools/papers_text.json (written to papers-text.js). A clipping
     from 1964 on, or one listed under "incopyright", shows its story in brief and its citation, never
     the scan and never a transcript.
Run after tools/papers_front_14dec.py. Idempotent. --check exits 1 if anything would change.
"""
import hashlib, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'discoveries.html')
DATA = os.path.join(ROOT, 'tools', 'papers_text.json')
OUT = os.path.join(ROOT, 'papers-text.js')
CHECK = '--check' in sys.argv
M = 'PAPERS-DAILY-15DEC'

CSS = r'''<style id="papers-daily-15dec">
/* PAPERS-DAILY-15DEC: the family newspaper (Halley, 15 Dec 2026). Slots and the viewer keep one size (the "fixed" rule). */
#view-papers[data-mode="daily"] { max-width: 1240px; }
#view-papers[data-mode="daily"] .pp-bar, #view-papers[data-mode="daily"] .pp-front, #view-papers[data-mode="daily"] .pp-view { display: none !important; }
#view-papers:not([data-mode="daily"]) .pd { display: none; }
.pd-tb { display: inline-flex; align-items: center; justify-content: center; gap: 6px; flex: none; min-height: 44px; min-width: 44px; padding: 0 14px; border-radius: 999px;
  border: 1px solid #1d1b19; background: transparent; color: #1d1b19; font: 600 13px/1 Inter, system-ui, sans-serif; cursor: pointer; white-space: nowrap; }
.pd-tb:hover { background: rgba(29,27,25,.08); }
.pd-tb[disabled] { opacity: .35; cursor: default; background: transparent; }
.pd-tb:focus-visible, .pd-sel:focus-visible { outline: 3px solid #351f38; outline-offset: 2px; }
.pd-tb.rd { padding: 0; width: 44px; }
.pd-tb svg { width: 18px; height: 18px; }
.pd-s { display: none; }
/* Halley 15 Dec 11:56 am PT: the sections read like a newspaper's own index, under the masthead, each with its article count */
.pd-secs { grid-column: 1 / -1; display: flex; flex-wrap: wrap; justify-content: center; margin: 6px 0 0; border-top: 3px double #1d1b19; }
.pd-secs .pd-tb { flex: 0 1 auto; gap: 7px; border: 0; border-left: 1px solid #8f877a; border-radius: 0; padding: 0 14px; font: 700 13px/1.1 Georgia, 'Times New Roman', serif; letter-spacing: .08em; text-transform: uppercase; }
.pd-secs .pd-tb:first-child { border-left: 0; }
.pd-secs .pd-tb[aria-pressed="true"] { background: #1d1b19; color: #f4f1e9; }
.pd-secs .pd-tb:focus-visible { outline-offset: -3px; }
.pd-c { display: inline-block; min-width: 2ch; padding: 2px 5px; border: 1px solid currentColor; border-radius: 999px; font: 700 11px/1.2 Inter, system-ui, sans-serif; letter-spacing: 0; text-align: center; }
.sr-pd { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.pd-line { grid-column: 1 / -1; display: grid; grid-template-columns: 44px minmax(0, 1fr) auto 44px; align-items: center; gap: 10px; margin: 0; padding: 4px 0; border-top: 1px solid #1d1b19; border-bottom: 1px solid #1d1b19;
  font-size: 12px; line-height: 1.35; letter-spacing: .06em; text-transform: uppercase; }
.pd-line .pd-where { display: flex; flex-wrap: wrap; justify-content: center; column-gap: 14px; text-align: center; min-width: 0; }
.pd-line #pd-sec { font-weight: 700; }
#pd-date, #pd-pg { display: none; }
.pd-sel { flex: none; min-height: 44px; padding: 0 12px; border-radius: 999px; border: 1px solid #1d1b19; background: transparent; color: #1d1b19; font: 600 13px/1 Inter, system-ui, sans-serif; letter-spacing: 0; text-transform: none; cursor: pointer; }
.pd-page { --c: 4; --pic: 150px; --lpic: 330px; box-sizing: border-box; padding: 12px 18px 16px; color: #1d1b19; font-family: Georgia, 'Times New Roman', serif;
  background-color: #efebe1; background-image: linear-gradient(170deg, #f4f1e9, #e9e4d8 60%, #e2dbcc); box-shadow: 0 1px 2px rgba(0,0,0,.18), 0 6px 18px rgba(42,26,44,.14); }
.pd-mast { display: grid; grid-template-columns: 1fr auto 1fr; align-items: end; gap: 10px; }
.pd-ear { margin: 0 0 6px; padding: 4px 6px; border: 1px solid #1d1b19; font: 600 10px/1.25 Inter, system-ui, sans-serif; letter-spacing: .06em; text-transform: uppercase; justify-self: start; max-width: 11em; }
.pd-ear.r { justify-self: end; text-align: right; }
.pd-name { margin: 0; font: 700 44px/1 'Old English Text MT', 'UnifrakturCook', 'Playfair Display', Georgia, serif; letter-spacing: -.01em; text-align: center; white-space: nowrap; }
.pd-cols { display: grid; grid-template-columns: repeat(var(--c), minmax(0, 1fr)); grid-auto-flow: row dense; margin: 0 0 0 -1px; overflow: hidden; }
.pd-st { display: flex; flex-direction: column; gap: 6px; min-width: 0; margin: 0; padding: 10px 12px 12px; border: 0; border-left: 1px solid #8f877a; border-bottom: 1px solid #8f877a;
  border-radius: 0; background: transparent; color: inherit; text-align: left; font: inherit; cursor: pointer; }
.pd-st.empty { cursor: default; }
.pd-st:not(.empty):hover .pd-h { text-decoration: underline; text-underline-offset: .18em; }
.pd-st:focus-visible { outline: 3px solid #351f38; outline-offset: -3px; }
.pd-k { display: block; height: 1.3em; overflow: hidden; font: 700 10px/1.3 Inter, system-ui, sans-serif; letter-spacing: .08em; text-transform: uppercase; color: #6b5a3a; white-space: nowrap; text-overflow: ellipsis; }
.pd-h { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; height: 2.3em; font-weight: 700; font-size: 18px; line-height: 1.15; }
.pd-pic { position: relative; display: block; height: var(--pic); overflow: hidden; background: #efe8da; flex: none; }
.pd-pic > img { position: absolute; inset: 0; margin: auto; max-width: calc(100% - 12px); max-height: calc(100% - 12px); object-fit: contain; }
.pd-mini { position: absolute; inset: 6px; overflow: hidden; padding: 8px 10px; background: #f6f3ec; box-shadow: 0 1px 3px rgba(42,26,44,.28); text-align: center; }
.pd-mini small { display: block; padding-bottom: 3px; border-bottom: 1px solid #1d1b19; font: 600 10px/1.3 Inter, system-ui, sans-serif; letter-spacing: .05em; text-transform: uppercase; }
.pd-mini b { display: block; margin: 8px 0 6px; font-size: 17px; line-height: 1.1; text-transform: uppercase; }
.pd-mini i { display: block; font-style: normal; font-size: 13px; line-height: 1.3; }
.pd-mini .bd { display: block; margin-top: 8px; font-size: 12px; line-height: 1.4; text-align: justify; hyphens: auto; }
.pd-st:not(.lead) .pd-mini .bd { display: none; }
.pd-t { display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; height: 5.6em; font-size: 14px; line-height: 1.4; text-align: justify; hyphens: auto; }
.pd-t::first-letter { font-weight: 700; font-size: 1.15em; line-height: 0; }   /* FQC-029 (18 Dec): the bold first letter a little taller, on the same baseline; line spacing unchanged */
.pd-m { margin-top: auto; display: flex; justify-content: space-between; gap: 8px; height: 1.35em; overflow: hidden; font: 500 11px/1.35 Inter, system-ui, sans-serif; color: #4a4250; white-space: nowrap; }
.pd-m .pp { flex: none; display: inline-flex; align-items: center; gap: 4px; font-weight: 700; color: #2a1a2c; }
.pd-m .pp svg { width: 12px; height: 12px; }
.pd-m .pa { overflow: hidden; text-overflow: ellipsis; font-style: italic; }
.pd-st.lead { grid-column: span 2; grid-row: span 2; }
.pd-st.lead .pd-h { -webkit-line-clamp: 2; height: 2.2em; font-size: 30px; line-height: 1.1; }
.pd-st.lead .pd-pic { height: var(--lpic); }
.pd-st.lead .pd-t { -webkit-line-clamp: 7; height: 10.5em; font-size: 15px; line-height: 1.5; column-count: 2; column-gap: 18px; display: block; }
.pd-none { padding: 40px 10px; text-align: center; font-size: 16px; }
@media (max-width: 900px) {
  .pd-page { --c: 2; --lpic: 260px; padding: 10px 12px 12px; }
  .pd-st.lead { grid-row: span 1; }
  .pd-name { font-size: 34px; }
}
@media (max-width: 600px) {
  .pd-page { --c: 1; --pic: 170px; --lpic: 220px; }
  .pd-st.lead { grid-column: span 1; }
  .pd-st.lead .pd-h { font-size: 24px; }
  .pd-st.lead .pd-t { column-count: 1; -webkit-line-clamp: 5; height: 7.5em; display: -webkit-box; }
  .pd-mast { grid-template-columns: 1fr; }
  .pd-ear { display: none; }
  .pd-name { font-size: min(30px, 8.5vw); white-space: normal; }
  html.ff-big .pd-name { font-size: min(30px, 6.8vw); }
  .pd-secs .pd-tb { flex: 1 1 auto; padding: 0 8px; border-left: 0; }   /* wrapped rows: no stray rules */
  .pd-line { grid-template-columns: 44px minmax(0, 1fr) 44px; row-gap: 4px; }
  .pd-line .pd-sel { grid-column: 1 / -1; grid-row: 2; justify-self: center; }
}
html.ff-big .pd-page { --c: 3; }
@media (max-width: 430px) { .pd-secs .pd-l { display: none; } .pd-s { display: inline; } .pd-secs .pd-tb { padding: 0 6px; letter-spacing: .04em; }
  .pd-line .pd-where { flex-direction: column; align-items: center; min-height: 2.7em; letter-spacing: .02em; } }   /* section over count: two lines on every page, so the arrows never move */
@media (max-width: 600px) { html.ff-big .pd-secs .pd-l { display: none; } html.ff-big .pd-s { display: inline; } html.ff-big .pd-secs .pd-tb { padding: 0 5px; letter-spacing: .02em; } }   /* the index wraps, never pans (C7 F-gz-a) */
@media (max-width: 900px) { html.ff-big .pd-page { --c: 1; } html.ff-big .pd-st.lead { grid-column: span 1; } }
html.ff-big .pd-secs .pd-l { display: none; } html.ff-big .pd-s { display: inline; } html.ff-big .pd-secs .pd-tb { padding-left: 11px; padding-right: 11px; }   /* 06 L-np-a: Bigger text keeps the seven sections on one row on a desktop */
@media (max-width: 1180px) { .pd-secs .pd-l { display: none; } .pd-s { display: inline; } }   /* 06 L-np-b: short labels below 1180 px keep one row */
/* the shared viewer in paper mode: one size for every clipping */
#viewer .v-art, #viewer .v-marks[hidden] { display: none; }
#viewer.np .vbox { height: min(92vh, 860px); }
#viewer.np .zoom-box { flex: 1 1 0; min-height: 0; }
html.ff-big #viewer.np .zoom-box { zoom: .8; }   /* Bigger text zooms the page; the clipping stays at its own pixels (§7a F4) */
#viewer.np #v-img:not(.is-zoomed) { max-height: 100%; }
#viewer.np #v-img.is-zoomed { width: auto; max-width: none; max-height: none; height: auto; }
#viewer.np .v-art:not([hidden]) { display: block; box-sizing: border-box; width: 100%; max-width: 620px; max-height: 100%; margin: auto; overflow: auto; padding: 18px 22px; background: #f6f3ec; color: #1d1b19;
  font: 400 15px/1.6 Georgia, 'Times New Roman', serif; box-shadow: 0 6px 18px rgba(0,0,0,.4); border-radius: 3px; }
#viewer.np .v-art.big { font-size: 20px; }
#viewer .v-art .ms { margin: 0 0 6px; padding-bottom: 4px; border-bottom: 3px double #1d1b19; font: 600 11px/1.3 Inter, system-ui, sans-serif; letter-spacing: .06em; text-transform: uppercase; text-align: center; }
#viewer .v-art h4 { margin: 8px 0 4px; font-size: 1.6em; line-height: 1.1; text-align: center; text-transform: uppercase; }
#viewer .v-art .dk { margin: 0 0 10px; text-align: center; font-style: italic; }
#viewer .v-art p { margin: 0 0 .7em; text-align: justify; hyphens: auto; }
#viewer .v-art .ct { font: 500 12px/1.45 Inter, system-ui, sans-serif; color: #4a4250; text-align: left; }
#viewer .v-art .why { font: 600 12px/1.45 Inter, system-ui, sans-serif; color: #7A5A12; text-align: left; }
#viewer .v-marks:not([hidden]) { display: block; position: absolute; pointer-events: none; z-index: 2; }
#viewer .v-marks i { position: absolute; background: rgba(250, 214, 46, .45); mix-blend-mode: multiply; border-radius: 2px; box-shadow: 0 0 0 2px rgba(250, 214, 46, .45); }
#viewer mark, #viewer .v-art mark { background: #fbe36a; color: inherit; padding: 0 .08em; border-radius: 2px; }
#v-hl-btn[aria-pressed="true"] { background: #2a1a2c; color: #fff; }
#viewer.np .zoom-btn[disabled] { opacity: .4; cursor: default; }
#viewer .vbtns { display: contents; }
@media (max-width: 999px) { #viewer.np #v-caption { height: 7em; overflow: auto; } }
@media (max-width: 999px) and (max-height: 700px) { #viewer.np #v-caption { height: 4.65em; } }   /* 06 F-pc-b: short phones keep main's scan height */   /* the caption keeps one height, so the buttons under it never move */
@media (min-width: 1000px) {
  #viewer.np .vbox { display: grid; max-width: 1240px; grid-template-columns: minmax(0, 1fr) 380px; grid-template-rows: auto auto minmax(0, 1fr) auto; }
  #viewer.np .vtop { grid-column: 1 / -1; }
  #viewer.np .zoom-box { grid-column: 1; grid-row: 2 / 5; border-right: 1px solid var(--hair); }
  #viewer.np .vbar { display: contents; }   /* caption on top, the buttons pinned to the foot of the column (Halley 15 Dec) */
  #viewer.np #v-caption { grid-column: 2; grid-row: 2; margin: 0; padding: 14px 20px 10px; max-height: 40vh; overflow: auto; }
  #viewer.np #v-tx { grid-column: 2; grid-row: 3; max-height: none; min-height: 0; }
  #viewer.np .vbtns { grid-column: 2; grid-row: 4; display: flex; flex-wrap: wrap; gap: 8px; padding: 12px 20px 14px; border-top: 1px solid var(--hair); }
}
/* people and context under the caption (Halley 15 Dec 9:44 pm PT: articles and records need context and who the people are) */
#v-caption .pc-who, #v-caption .pc-back { display: block; margin: 10px 0 0; padding-top: 8px; border-top: 1px solid var(--hair, rgba(42,26,44,.14)); }
#v-caption .pc-h { display: block; margin: 0 0 3px; font: 600 11px/1.4 Inter, system-ui, sans-serif; letter-spacing: .08em; text-transform: uppercase; color: #4a4250; }
#v-caption .pc-who > span:not(.pc-h) { display: block; margin: 0; padding: 4px 0; font-size: 13.5px; line-height: 1.45; }   /* 06 F-pc-a: each row at least 24 px (WCAG 2.5.8) */
#v-caption .pc-who a { font-weight: 600; }
#v-caption .pc-who i { font-style: normal; color: #4a4250; }
#v-caption .pc-back .pc-t { display: block; font-size: 14px; line-height: 1.5; }
#v-caption .pc-back .pc-s { display: block; margin-top: 3px; font-size: 12.5px; color: #4a4250; }
#v-caption a.pc-n { color: inherit; text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 2px; }
#viewer:not(.np) #v-caption.pc { max-height: 10.5em; overflow: auto; }
@media (min-width: 1000px) { #viewer.np .vbox:has(> #v-tx[hidden]) #v-caption { grid-row: 2 / 4; max-height: none; } }
/* /PAPERS-DAILY-15DEC */
</style>
'''

HTML = '''  <!-- PAPERS-DAILY-15DEC page -->
  <div class="pd" id="pd">
    <style id="gazette-mast-22dec">/* GAZETTE-MAST-22DEC (Founder QC 21 Dec item 4, FQC-029): no boxed blurbs or slogan, a plain period masthead with the years it covers,
   the section named once (in its tab), a count only when the section runs to more than one page, Years with its own chevron space, no empty sections */
#pd-page .pd-ear { display: none; }
#pd-page .pd-mast { grid-template-columns: minmax(0, 1fr); justify-items: stretch; row-gap: 0; }
#pd-page .pd-name { font-family: 'Playfair Display', Georgia, 'Times New Roman', serif; font-weight: 800; letter-spacing: .005em; }
#pd-page .pd-dl { margin: 7px 0 8px; min-height: 1.35em; text-align: center; font: 600 12px/1.35 Georgia, 'Times New Roman', serif; letter-spacing: .16em; text-transform: uppercase; font-variant-numeric: lining-nums; color: #4a4250; }
#pd-page #pd-sec { display: none; }
#pd-page #pd-n:empty { min-width: 0; }
#pd-page .pd-sel { -webkit-appearance: none; appearance: none; padding: 0 44px 0 16px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14' viewBox='0 0 24 24' fill='none' stroke='%231d1b19' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E") no-repeat right 13px center,
    linear-gradient(#8f877a, #8f877a) no-repeat right 36px center / 1px 55%; }
#pd-page .pd-sel option { background: #f4f1e9; color: #1d1b19; }
#pd-page .pd-secs .pd-tb[hidden] { display: none; }
@media (max-width: 600px) { #pd-page .pd-line .pd-sel { grid-column: 2; grid-row: 1; justify-self: center; } #pd-page .pd-line .pd-where { grid-column: 1 / -1; grid-row: 2; } }
#pd-page .pd-where:has(#pd-n:empty) { display: none; }
/* GAZETTE-SEARCH-22DEC */
#pd-page .pd-qw { display: flex; align-items: center; gap: 6px; min-height: 44px; min-width: 0; padding: 0 4px 0 12px; border: 1px solid #1d1b19; border-radius: 999px; background: #f6f3ec; font: 600 13px/1 Inter, system-ui, sans-serif; letter-spacing: 0; text-transform: none; }
#pd-page .pd-qw:focus-within { outline: 3px solid #351f38; outline-offset: 2px; }
#pd-page .pd-qw > svg { flex: none; width: 16px; height: 16px; }
#pd-page .pd-ql { flex: none; color: #1d1b19; }
#pd-page .pd-qw input { flex: 1 1 auto; min-width: 0; width: 100%; height: 40px; border: 0; background: transparent; font: 500 15px/1 Inter, system-ui, sans-serif; color: #1d1b19; outline: none; -webkit-appearance: none; appearance: none; }
#pd-page .pd-qw input::-webkit-search-cancel-button { display: none; }
#pd-page .pd-qw input, #pd-page .pd-qw input:focus, #pd-page .pd-qw input:focus-visible { border: 0 !important; box-shadow: none !important; outline: none !important; padding: 0 !important; margin: 0 !important; border-radius: 0 !important; }
#pd-page .pd-qx { flex: none; width: 36px; height: 36px; border: 0; border-radius: 999px; background: transparent; color: #1d1b19; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; }
#pd-page .pd-qx:hover { background: rgba(29,27,25,.08); } #pd-page .pd-qx:focus-visible { outline: 3px solid #351f38; outline-offset: 0; } #pd-page .pd-qx svg { width: 16px; height: 16px; } #pd-page .pd-qx[hidden] { display: none; }
@media (min-width: 601px) { #pd-page .pd-line.pd-line { grid-template-columns: 44px minmax(0, 1fr) minmax(0, 320px) auto 44px; } #pd-page .pd-line > .pd-qw { grid-column: 3; grid-row: 1; } #pd-page .pd-line > .pd-sel.pd-sel { grid-column: 4; grid-row: 1; } #pd-page .pd-line > #pd-next#pd-next { grid-column: 5; grid-row: 1; } }
@media (max-width: 600px) { #pd-page .pd-line > .pd-qw { grid-column: 1 / -1; grid-row: 2; } #pd-page .pd-line > .pd-where.pd-where { grid-row: 3; } }
#pd-page .pd-qs { grid-column: 1 / -1; margin: 6px 0 0; font: 500 14px/1.45 Inter, system-ui, sans-serif; letter-spacing: 0; text-transform: none; text-align: center; }
#pd-page .pd-qs[hidden] { display: none; }
#pd-page .pd-qs button { min-height: 32px; margin: 2px 4px; padding: 0 12px; border: 1px solid #1d1b19; border-radius: 999px; background: transparent; font: 600 13px Inter, system-ui, sans-serif; color: #1d1b19; cursor: pointer; }
#pd-page .pd-qs button:focus-visible { outline: 3px solid #351f38; outline-offset: 2px; }
#pd-page .pd-qs .nt { display: block; margin-top: 2px; font-size: 12px; color: #4a4250; }
#pd-page mark.pd-qm { background: #f6d98f; color: inherit; padding: 0 1px; border-radius: 2px; }
#pd-page .pd-st.qhit .pd-t { -webkit-line-clamp: 4; }
#pd-page .pd-st.qhit .pd-t::first-letter { font-weight: inherit; font-size: inherit; }   /* 06 L-qs-b: a search passage starts mid-text, so no raised first letter */
@media (min-width: 601px) { #pd-page .pd-line #pd-prev { grid-column: 1; } #pd-page .pd-line .pd-where { grid-column: 2; } #pd-page .pd-line .pd-sel { grid-column: 3; } #pd-page .pd-line #pd-next { grid-column: 4; } }
</style>
<article class="pd-page" id="pd-page" aria-labelledby="pd-name">
      <header class="pd-mast">
        <p class="pd-ear l" id="pd-earl"></p><h2 class="pd-name" id="pd-name">@@MASTHEAD@@</h2><p class="pd-ear r" id="pd-earr">Every story is about your family</p><p class="pd-dl" id="pd-dl"></p>
        <nav class="pd-secs" aria-label="Sections of the paper"><button type="button" class="pd-tb" data-sec="front" aria-pressed="false"><span class="pd-l">Front page</span><span class="pd-s">Front</span> <span class="pd-c" data-n="front">0</span><span class="sr-pd" data-w="1"> articles</span></button><button type="button" class="pd-tb" data-sec="news" aria-pressed="false"><span class="pd-l">Family news</span><span class="pd-s">News</span> <span class="pd-c" data-n="news">0</span><span class="sr-pd" data-w="1"> articles</span></button><button type="button" class="pd-tb" data-sec="wed" aria-pressed="false">Weddings <span class="pd-c" data-n="wed">0</span><span class="sr-pd" data-w="1"> articles</span></button><button type="button" class="pd-tb" data-sec="obit" aria-pressed="false"><span class="pd-l">Obituaries</span><span class="pd-s">Obits</span> <span class="pd-c" data-n="obit">0</span><span class="sr-pd" data-w="1"> articles</span></button><button type="button" class="pd-tb" data-sec="cook" aria-pressed="false">Cooking <span class="pd-c" data-n="cook">0</span><span class="sr-pd" data-w="1"> articles</span></button><button type="button" class="pd-tb" data-sec="travel" aria-pressed="false">Travel <span class="pd-c" data-n="travel">0</span><span class="sr-pd" data-w="1"> articles</span></button><button type="button" class="pd-tb" data-sec="all" aria-pressed="false"><span class="pd-l">All articles</span><span class="pd-s">All</span> <span class="pd-c" data-n="all">0</span><span class="sr-pd" data-w="1"> articles</span></button></nav>
        <div class="pd-line" role="group" aria-label="Turn the paper"><button type="button" class="pd-tb rd" id="pd-prev" aria-label="Previous page"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg></button><p class="pd-where" style="margin:0"><span id="pd-sec"></span><span id="pd-n" aria-live="polite"></span><span id="pd-date"></span><span id="pd-pg"></span></p><div class="pd-qw" role="search"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/></svg><label for="pd-q" class="pd-ql">Search<span class="sr-pd"> the Gazette</span></label><input type="search" id="pd-q" autocomplete="off" spellcheck="false" enterkeyhint="search"><button type="button" class="pd-qx" id="pd-qx" aria-label="Clear the search" hidden><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div><select class="pd-sel" id="pd-yrs" aria-label="Years"><option value="">All years</option></select><button type="button" class="pd-tb rd" id="pd-next" aria-label="Next page"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg></button></div><p class="pd-qs" id="pd-qs" role="status" hidden></p>
      </header>
      <div class="pd-cols" id="pd-cols" role="list"></div>
    </article>
  </div>
  <!-- /PAPERS-DAILY-15DEC page -->
'''

V_BOX = ('<div id="v-art" class="v-art" hidden tabindex="0"></div><div id="v-marks" class="v-marks" hidden aria-hidden="true"></div><!-- /PAPERS-DAILY-15DEC viewer -->')
V_BTN = ('<button type="button" class="zoom-btn" id="v-hl-btn" aria-pressed="false" hidden><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h7M14.5 4.5l5 5L10 19H5v-5z"/></svg> Highlight names</button><!-- /PAPERS-DAILY-15DEC button -->')

JS = r'''
  /* <!-- PAPERS-DAILY-15DEC --> the family newspaper (Halley, 15 Dec 2026): a paper with sections you read through, every
     story about this family, and each story opened in the shared picture viewer at one fixed size. Built by
     tools/papers_daily_15dec.py; do not edit by hand. */
  var PD_TX = window.FF_PAPER_TEXT || { texts: {}, boxes: {}, held: [] };
  var PD_SEC = [['front', 'Front page'], ['news', 'Family news'], ['wed', 'Weddings'], ['obit', 'Obituaries'], ['cook', 'Cooking'], ['travel', 'Travel'], ['all', 'All articles']];
  var PD_KIND = { news: 'Family news', wed: 'Wedding', obit: 'Obituary', cook: 'Cooking', travel: 'Travel' };
  var pdSecBase = ppSec; ppSec = function (x) {   // sections follow the clipping's own headline, unless the keeper put the story in one ("secs")
    var S = (window.FF_PAPER_TEXT || {}).secs || {}, f = x && x.img ? String(x.img).split('?')[0].slice(String(x.img).split('?')[0].lastIndexOf('/') + 1) : '', k = x && (S[f] || S['head:' + (x.head0 || x.head)]);
    return PD_KIND[k] ? k : pdSecBase(x && x.head0 ? { head: x.head0, deck: x.deck } : x); };
  var PD_BLANK = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEAAAAALAAAAAABAAEAAAIBRAA7';
  var pd = { pg: 0, dec: '', pages: [], keep: null, hl: false, at: null, all: false, has: {} };
  function pdBase(f) { f = String(f || ''); return f.slice(f.lastIndexOf('/') + 1); }
  function pdHeld(x) { return !!x.held || (!!x.img && ((x.y || 0) >= 1964 || (PD_TX.held || []).indexOf(pdBase(x.img)) >= 0)); }   // in copyright: the story in brief, never the scan
  function pdScan(x) { return !!x.img && !pdHeld(x); }
  function pdPaper(x) {
    if (x.mast) return 'The ' + x.mast;
    var m = /^Source:\s*([^,(;]+)/.exec(x.cite || ''); var p = m ? m[1].trim() : '';
    return /newspaper clippings|newspapers\.com|^obituar|^clipping/i.test(p) ? '' : p;   // a citation that names no paper gives none
  }
  function pdWho(x) {   // [[name, id]] whichever way the archive keeps them
    return (x.who || []).map(function (w) {
      if (Array.isArray(w)) return [w[0], w[1] && PEOPLE.some(function (q) { return q.id === w[1]; }) ? w[1] : ''];
      var q = PEOPLE.find(function (z) { return z.id === w; }); return q ? [q.n, w] : null;
    }).filter(Boolean);
  }
  function pdText(x) {   // the story's own words for the paper
    if (pdHeld(x) || x.img) return x.cap || '';
    return [x.deck ? x.deck + '.' : ''].concat(x.body || []).join(' ').trim();
  }
  function pdTx(x) {
    if (pdHeld(x)) return null;
    if (!x.img) return x.body ? { k: 'Transcript', p: [x.head + (x.deck ? '. ' + x.deck : '') + '.'].concat(x.body) } : null;
    var t = PD_TX.texts[pdBase(x.img)];
    if (t) return { k: 'Transcript', p: t, n: 'Typed from the clipping by computer and tidied by hand. [?] marks a word we could not read for sure.' };
    if (x.tx) return { k: 'Transcript', p: String(x.tx).split(/\n\s*\n/) };
    return null;
  }
  function pdNames(x) {   // the words the Highlight button marks: the tagged people's names and the family names
    var seen = {}, out = [];
    pdWho(x).forEach(function (w) { String(w[0]).split(/[^A-Za-zÀ-ɏ']+/).forEach(function (t) { t = t.replace(/^'+|'+$/g, ''); if (t.length >= 3 && !/^(mrs|miss|the|and|nee)$/i.test(t) && !seen[t.toLowerCase()]) { seen[t.toLowerCase()] = 1; out.push(t); } }); });
    Object.keys(BRNAME).forEach(function (k) { var t = BRNAME[k]; if (!seen[t.toLowerCase()]) { seen[t.toLowerCase()] = 1; out.push(t); } });
    return out;
  }
  function pdMark(root, names) {   // wrap the names in <mark>, text only, never inside links
    if (!names.length) return;
    var re = new RegExp('\\b(' + names.map(function (n) { return n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')\\b', 'gi');
    var one = new RegExp(re.source, 'i'), w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), list = [], n;
    while ((n = w.nextNode())) if (one.test(n.nodeValue) && !n.parentNode.closest('mark')) list.push(n);
    list.forEach(function (t) { re.lastIndex = 0; var s = document.createElement('span'); s.innerHTML = esc(t.nodeValue).replace(re, '<mark>$1</mark>'); t.parentNode.replaceChild(s, t); });
  }
  /* the paper: Front page, then each section in order; Years narrows what is printed, never the size of a slot */
  function pdPer() { return window.matchMedia('(max-width: 600px)').matches ? 4 : window.matchMedia('(max-width: 900px)').matches || document.documentElement.classList.contains('ff-big') ? 6 : 8; }
  function pdFrontN() { return window.matchMedia('(max-width: 600px)').matches ? 2 : 4; }
  function pdList() { return ppListAll().filter(function (x) { return (!pd.dec || ppDec(x) === pd.dec) && pdQOk(x); }); }
  /* GAZETTE-SEARCH-22DEC (Founder QC 21 Dec item 11): search every article this view may show, by any remembered word, in the headline,
     caption, story, typed transcript, people, tags (places), paper and date; case and accents don't matter, every word must match.
     Held (in-copyright) clippings are searched only by what the page shows of them (headline, caption, paper, date, people). */
  pd.q = ''; pd.qTerms = [];
  var PD_MON = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  function pdFold(s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[\u2018\u2019]/g, "'").replace(/\u00f8/g, 'o').replace(/\u00e6/g, 'ae').replace(/\u0153/g, 'oe').replace(/\u00df/g, 'ss').replace(/\u0142/g, 'l').replace(/\u0111/g, 'd'); }   // ø, æ, œ, ß, ł, đ have no accent to drop
  function pdQFields(x) {   // [label, text] pairs a visitor may see for this article, best snippet sources first
    var f = [], tx = pdTx(x), d = /^(\d{4})-(\d{2})-(\d{2})$/.exec(x.date || '');
    if (x.cap) f.push(['cap', x.cap]);
    if (tx && tx.p) f.push(['tx', [].concat(tx.p).join(' ')]);
    if (!pdHeld(x) && x.body) f.push(['body', [].concat(x.deck || [], x.body).join(' ')]);
    f.push(['head', x.head || '']);
    var who = pdWho(x).map(function (w) { return w[0]; }).join(', '); if (who) f.push(['who', who]);
    if ((x.tags || []).length) f.push(['tags', x.tags.join(', ')]);
    f.push(['paper', [pdPaper(x), x.cite || ''].join(' ')]);
    if (d) f.push(['date', [x.date, +d[3] + ' ' + PD_MON[+d[2] - 1] + ' ' + d[1], PD_MON[+d[2] - 1] + ' ' + +d[3] + ', ' + d[1]].join(' ')]); else if (x.y) f.push(['date', String(x.y)]);
    return f;
  }
  function pdQHay(x) { if (!x.__pdq) x.__pdq = pdFold(pdQFields(x).map(function (f) { return f[1]; }).join(' \u2022 ')); return x.__pdq; }
  function pdQOk(x) { return !pd.qTerms.length || pd.qTerms.every(function (t) { return pdQHay(x).indexOf(t) >= 0; }); }
  function pdQSet(q) { pd.q = String(q || '').trim(); pd.qTerms = pdFold(pd.q).split(/\s+/).filter(function (t) { return t.length > 0; }); }
  function pdQMark(s) {   // escape, then wrap each query word (accent and case blind) in <mark>
    s = String(s || ''); if (!pd.qTerms.length) return esc(s);
    var map = [], t = '';
    for (var i = 0; i < s.length; i++) { var c = pdFold(s[i]); for (var k = 0; k < c.length; k++) { t += c[k]; map.push(i); } }
    var on = new Array(s.length + 1).join('0').split('');
    pd.qTerms.forEach(function (q) { var at = t.indexOf(q); while (at >= 0) { for (var j = map[at]; j <= map[at + q.length - 1]; j++) on[j] = '1'; at = t.indexOf(q, at + q.length); } });
    var out = '', open = false;
    for (var n = 0; n < s.length; n++) { if (on[n] === '1' && !open) { out += '<mark class="pd-qm">'; open = true; } if (on[n] !== '1' && open) { out += '</mark>'; open = false; } out += esc(s[n]); }
    return out + (open ? '</mark>' : '');
  }
  function pdQSnip(x) {   // a short passage around the first match, from the first field that has one
    var f = pdQFields(x).filter(function (p) { return p[0] !== 'head' && pd.qTerms.some(function (q) { return pdFold(p[1]).indexOf(q) >= 0; }); })[0];
    if (!f) return null;
    var s = f[1], at = -1, fs = pdFold(s); pd.qTerms.forEach(function (q) { var i = fs.indexOf(q); if (i >= 0 && (at < 0 || i < at)) at = i; });
    var a = Math.max(0, at - 70), b = Math.min(s.length, at + 150); if (a > 0) { var sp = s.lastIndexOf(' ', at - 50); a = sp > a ? sp + 1 : a; }
    var lab = { tx: 'Transcript: ', who: 'People: ', tags: 'Tagged: ', paper: '', date: '' }[f[0]] || '';
    return (lab ? '<b>' + lab + '</b>' : '') + (a > 0 ? '\u2026' : '') + pdQMark(s.slice(a, b)) + (b < s.length ? '\u2026' : '');
  }
  function pdBuild() {
    var L = pdList(), per = pdPer(), pages = [], by = { news: [], wed: [], obit: [], cook: [], travel: [] };
    L.forEach(function (x) { by[ppSec(x)].push(x); });
    var order = by.news.concat(by.wed, by.obit, by.cook, by.travel);
    if (L.length) {   // the front page: the story with the most family in it leads, then the best of each section
      var score = function (x) { return pdWho(x).length * 10 + (pdScan(x) || !x.img ? 3 : 0) + (x.y ? 1 : 0); };
      var best = function (a) { return a.slice().sort(function (p, q) { return score(q) - score(p) || (p.y || 9999) - (q.y || 9999); }); };
      var lead = best(order)[0], front = [lead], want = pdFrontN();
      ['obit', 'wed', 'news', 'cook', 'travel'].forEach(function (s) { var c = best(by[s]).filter(function (x) { return front.indexOf(x) < 0; })[0]; if (c && front.length <= want) front.push(c); });
      best(order).forEach(function (x) { if (front.length <= want && front.indexOf(x) < 0) front.push(x); });
      pages.push({ sec: 'front', items: front, from: 1 });
    }
    ['news', 'wed', 'obit', 'cook', 'travel'].forEach(function (s) { for (var i = 0; i < by[s].length; i += per) pages.push({ sec: s, items: by[s].slice(i, i + per), n: i / per + 1, of: Math.ceil(by[s].length / per), from: i + 1, tot: by[s].length }); });
    if (pd.all) {   // Halley 15 Dec: an "All" filter, every article in date order
      var A = L.slice().sort(function (p, q) { return (p.y || 9999) - (q.y || 9999); }); pages = [];
      for (var j = 0; j < A.length; j += per) pages.push({ sec: 'all', items: A.slice(j, j + per), from: j + 1, tot: A.length });
    }
    pd.pages = pages; pd.order = order; pd.cnt = { front: pages.length && !pd.all ? pages[0].items.length : Math.min(L.length, pdFrontN() + 1), news: by.news.length, wed: by.wed.length, obit: by.obit.length, cook: by.cook.length, travel: by.travel.length, all: L.length };
    pd.has = { front: !!L.length, news: !!by.news.length, wed: !!by.wed.length, obit: !!by.obit.length, cook: !!by.cook.length, travel: !!by.travel.length, all: !!L.length };
  }
  function pdPic(x) {
    if (pdScan(x)) { var th = (typeof frThumb === 'function' && frThumb(x.img)) || x.img; return '<img data-ffpic src="' + esc(th) + '" alt="" loading="lazy" decoding="async">'; }
    return '<span class="pd-mini"><small>' + esc(pdPaper(x) || 'Newspaper') + '</small><b>' + esc(x.head) + '</b>' + (x.deck ? '<i>' + esc(x.deck) + '</i>' : '') + (!x.img && x.body ? '<span class="bd">' + esc(x.body.join(' ')) + '</span>' : '') + '</span>';
  }
  var PD_PERSON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>';
  function pdSlot(x, lead) {
    var w = pdWho(x), ids = w.map(function (q) { return q[1]; }).filter(function (id, k, a) { return id && a.indexOf(id) === k; }), n = ids.length,
      m = w.filter(function (q) { return !q[1]; }).map(function (q) { return q[0]; }).filter(function (s, k, a) { return a.indexOf(s) === k; }).length, when = x.y ? String(x.y) : 'Undated', paper = pdPaper(x),
      tag = (n ? n + (n === 1 ? ' person' : ' people') + ' linked' : '') + (m ? (n ? ', ' + m + ' more named' : m + (m === 1 ? ' person' : ' people') + ' named') : ''),
      chip = n + m ? (n + m) + (n + m === 1 ? ' person' : ' people') : '';   // PAIR-A-COUNT-22DEC: the card shows everyone the clipping names, as its People list does (short, so the paper's name keeps its room); the label and tooltip say how many are linked
    return '<button type="button" class="pd-st' + (lead ? ' lead' : '') + '" role="listitem" data-pp="' + ppGlobal(x) + '" aria-label="' + esc(x.head + ', ' + when + (tag ? ', ' + tag : '')) + '">' +
      '<span class="pd-k">' + esc((pd.curSec === 'front' || pd.curSec === 'all' || !pd.curSec ? PD_KIND[ppSec(x)] + ' · ' : '') + when) + '</span><span class="pd-h">' + esc(x.head) + '</span><span class="pd-pic">' + pdPic(x) + '</span>' +
      '<span class="pd-t">' + esc(pdText(x)) + '</span><span class="pd-m"><span class="pa">' + esc(paper) + '</span>' + (chip ? '<span class="pp" title="' + esc(tag) + '">' + PD_PERSON + esc(chip) + '</span>' : '') + '</span></button>';
  }
  function pdRender() {
    pdBuild();
    var P = pd.pages, cols = document.getElementById('pd-cols');
    pd.pg = Math.min(Math.max(0, pd.pg), Math.max(0, P.length - 1));
    var pg = P[pd.pg], all = ppListAll(), ys = all.map(function (z) { return z.y; }).filter(Boolean).sort(function (a, b) { return a - b; });
    var dy = pd.dec ? ys.filter(function (y) { return String(Math.floor(y / 10) * 10) === String(pd.dec); }) : ys; document.getElementById('pd-dl').textContent = dy.length ? dy[0] + (dy[dy.length - 1] !== dy[0] ? ' \u2013 ' + dy[dy.length - 1] : '') : '\u00a0';   // GAZETTE-MAST-22DEC: the years this view covers
    document.getElementById('pd-earl').textContent = all.length ? all.length + (all.length === 1 ? ' article' : ' articles') + (ys.length ? ', ' + ys[0] + (ys[ys.length - 1] !== ys[0] ? ' to ' + ys[ys.length - 1] : '') : '') : '\u00a0';
    document.getElementById('pd-date').textContent = ys.length ? ys[0] + (ys[ys.length - 1] !== ys[0] ? ' to ' + ys[ys.length - 1] : '') : '\u00a0';
    var c = pd.cnt || {}, an = function (n) { return n + (n === 1 ? ' article' : ' articles'); };
    document.getElementById('pd-n').textContent = !pg || pg.sec === 'front' || pg.tot <= pg.items.length ? '' : 'Articles ' + pg.from + (pg.items.length > 1 ? '\u2013' + (pg.from + pg.items.length - 1) : '') + ' of ' + pg.tot;   // GAZETTE-MAST-22DEC: a range only when the section has more than one page
    document.querySelectorAll('#pd .pd-c[data-n]').forEach(function (e) { var k = c[e.getAttribute('data-n')] || 0; e.textContent = String(k); e.nextElementSibling.textContent = k === 1 ? ' article' : ' articles'; });
    document.getElementById('pd-prev').disabled = pd.pg <= 0; document.getElementById('pd-next').disabled = pd.pg >= P.length - 1;
    if (!pd.any) { pd.any = { front: 1, all: 1 }; (window.DISCOVERY_PAPERS || []).forEach(function (z) { try { pd.any[ppSec(z)] = 1; } catch (e) {} }); }   // GAZETTE-MAST-22DEC: a section with no articles anywhere in the archive is not offered
    document.querySelectorAll('#pd .pd-tb[data-sec]').forEach(function (b) { var s = b.getAttribute('data-sec'); b.hidden = !pd.any[s]; b.disabled = !pd.has[s]; b.setAttribute('aria-pressed', String(!!pg && pg.sec === s)); });
    var secName = pg ? PD_SEC.filter(function (s) { return s[0] === pg.sec; })[0][1] : '';
    document.getElementById('pd-sec').textContent = secName || '\u00a0';
    document.getElementById('pd-pg').textContent = pg ? 'Page ' + (pd.pg + 1) : '\u00a0';
    if (!pg) { cols.innerHTML = '<p class="pd-none">' + (all.length ? 'No stories from these years. Try All years.' : ppNarrow() && ppBranchList().length ? 'No articles name anyone on this line yet.' : 'No clippings for this family yet.') + '</p>'; return; }
    pd.curSec = pg.sec; var cells = pg.items.map(function (x, i) { return pdSlot(x, pg.sec === 'front' && i === 0); }), want = pg.sec === 'front' ? pdFrontN() + 1 : pdPer();
    for (var k = cells.length; k < want; k++) cells.push('<span class="pd-st empty" role="presentation"></span>');   // an empty slot keeps its place
    cols.innerHTML = cells.join('');
    cols.querySelectorAll('.pd-st.empty').forEach(function (e) { e.style.minHeight = (cols.querySelector('.pd-st:not(.lead):not(.empty)') || { offsetHeight: 0 }).offsetHeight + 'px'; });
  }
  function pdYears() {
    var sel = document.getElementById('pd-yrs'), seen = {};
    ppListAll().forEach(function (x) { var d = ppDec(x); if (d) seen[d] = 1; });
    sel.innerHTML = '<option value="">All years</option>' + Object.keys(seen).sort().map(function (d) { return '<option value="' + d + '">' + d + 's</option>'; }).join('');
    sel.value = pd.dec;
  }
  /* a story in the shared viewer */
  function pdItem(x) {
    var sec = ppSec(x), paper = pdPaper(x), held = pdHeld(x), d = {
      np: true, x: x, k: PD_KIND[sec], kd: [x.y ? String(x.y) : 'Undated', paper].filter(Boolean).join(' • '), t: x.head,
      f: pdScan(x) ? x.img : PD_BLANK, c: pdScan(x) ? (x.cap || '') : '', tx: pdTx(x), sx: x.cite || (x.mast ? 'The ' + x.mast + ', ' + x.date : ''), pp: pdWho(x),
      bx: pdScan(x) ? (PD_TX.boxes[pdBase(x.img)] || []) : [], names: pdNames(x), art: ''
    };
    if (!pdScan(x)) {
      d.art = '<p class="ms">' + esc(paper || 'Newspaper') + (x.date ? ' · ' + esc(x.date) : x.y ? ' · ' + x.y : '') + '</p><h4 class="lb">' + esc(x.head) + '</h4>' + (x.deck ? '<p class="dk">' + esc(x.deck) + '</p>' : '') +
        (held ? '<p>' + esc(x.cap || '') + '</p><p class="why">This clipping is still under copyright, so its story is told in brief here.</p><p class="ct">' + esc(x.cite || '') + '</p>'
              : (x.body || []).map(function (t) { return '<p>' + esc(t) + '</p>'; }).join('') + (x.note ? '<p class="ct">' + esc(x.note) + '</p>' : ''));
    }
    return d;
  }
  function pdOpen(i, from) {
    var x = (window.DISCOVERY_PAPERS || [])[i]; if (!x) return;
    var L = pd.order.indexOf(x) >= 0 ? pd.order : pdList(), list = L.map(pdItem), at = L.indexOf(x);
    if (at < 0) return;   // KEEP-ARTICLE-21DEC: an article that is not in the list never opens as the first one in it (G3 20 Dec)
    pdGone(false);
    pd.at = i; try { history.replaceState(null, '', url() + (url().indexOf('?') < 0 ? '?' : '&') + 'paper=' + i); } catch (e) {}
    openViewer(list, Math.max(0, at), '', from || null);
  }
  /* the viewer learns paper mode: a fixed size, a typed story where there is no scan, Highlight, panels that stay open */
  var V = document.getElementById('viewer'), VIMG = document.getElementById('v-img'), VART = document.getElementById('v-art'), VMK = document.getElementById('v-marks'), VHL = document.getElementById('v-hl-btn');
  function pdPlace() {
    var d = viewer.list[viewer.pos], on = !!(d && (d.np || d.hlx) && pd.hl && d.bx && d.bx.length && !VIMG.hidden);
    VMK.hidden = !on; if (!on) return;
    VMK.style.left = VIMG.offsetLeft + 'px'; VMK.style.top = VIMG.offsetTop + 'px'; VMK.style.width = VIMG.offsetWidth + 'px'; VMK.style.height = VIMG.offsetHeight + 'px';
    if (VMK.getAttribute('data-for') !== d.f) { VMK.setAttribute('data-for', d.f); VMK.innerHTML = d.bx.map(function (b) { return '<i style="left:' + (b[0] * 100) + '%;top:' + (b[1] * 100) + '%;width:' + (b[2] * 100) + '%;height:' + (b[3] * 100) + '%"></i>'; }).join(''); }
  }
  function pdArt(d) { VART.innerHTML = d.art; if (pd.hl) pdMark(VART, d.names); }
  var pdShowBase = showInViewer;
  showInViewer = function () {
    pdShowBase();
    var d = viewer.list[viewer.pos], np = !!(d && d.np), cap = document.getElementById('v-caption');
    V.classList.toggle('np', np);
    if (np) { cap.setAttribute('tabindex', '0'); cap.setAttribute('role', 'region'); cap.setAttribute('aria-label', 'Caption'); }   // 06 F-pd-b: a scroll area the keyboard can reach
    else { cap.removeAttribute('tabindex'); cap.removeAttribute('role'); cap.removeAttribute('aria-label'); }
    VHL.hidden = !np; VIMG.hidden = np && !!d.art; VART.hidden = !(np && d.art); VART.classList.remove('big');
    VMK.removeAttribute('data-for');
    if (!np) {
      ['read', 'src', 'ppl', 'zoom'].forEach(function (j) { document.getElementById('v-' + j + '-btn').disabled = false; });
      /* Halley 15 Dec: a picture with writing on it, opened from a story (or the album or records), can be highlighted too */
      if (d && d.f && d.bx === undefined) { d.bx = PD_TX.boxes[pdBase(d.f)] || []; d.names = pdNames({ who: d.pp || [] }); d.hlx = !!(d.bx.length || d.tx); }
      VHL.hidden = !(d && d.hlx); VHL.disabled = false; VHL.setAttribute('aria-pressed', String(!!(d && d.hlx && pd.hl)));
      VMK.hidden = true; if (d && d.hlx) { pdPlace(); if (!VIMG.complete) VIMG.addEventListener('load', pdPlace, { once: true }); }
      return;
    }
    if (d.art) pdArt(d);
    /* the "fixed" rule: in paper mode every button keeps its place; one that has nothing to show is dimmed, not removed */
    ['read', 'src', 'ppl'].forEach(function (j) { var b = document.getElementById('v-' + j + '-btn'); b.hidden = false; b.disabled = j === 'read' ? !d.tx : j === 'src' ? !d.sx : !d.pp.length; });
    VHL.disabled = !(d.bx.length || d.tx || d.art); VHL.setAttribute('aria-pressed', String(pd.hl && !VHL.disabled));
    var zb = document.getElementById('v-zoom-btn'); zb.hidden = false; zb.disabled = false;
    if (pd.keep && !document.getElementById('v-' + pd.keep + '-btn').disabled) showPanel(pd.keep);
    pdPlace(); if (!VIMG.complete) VIMG.addEventListener('load', pdPlace, { once: true });
  };
  var pdPanelBase = showPanel;
  showPanel = function (k) {
    pdPanelBase(k);
    var d = viewer.list[viewer.pos]; if (!d || !(d.np || d.hlx)) return;
    if (d.np) pd.keep = viewer.open;
    if (viewer.open === 'read' && pd.hl) pdMark(document.getElementById('v-tx'), d.names);
  };
  var pdZoomBase = setZoom;
  setZoom = function (on) {
    var d = viewer.list[viewer.pos];
    if (d && d.np && d.art) { VART.classList.toggle('big', on); document.getElementById('v-zoom-btn').lastChild.textContent = on ? ' Smaller text' : ' Bigger text'; return; }
    pdZoomBase(on); requestAnimationFrame(pdPlace);
  };
  var pdToggleBase = toggleZoom;
  toggleZoom = function (ev) {
    var d = viewer.list[viewer.pos];
    if (d && d.np && d.art) { setZoom(!VART.classList.contains('big')); return; }
    pdToggleBase(ev);
  };
  VHL.addEventListener('click', function () {
    pd.hl = !pd.hl; VHL.setAttribute('aria-pressed', String(pd.hl));
    var d = viewer.list[viewer.pos]; if (!d || !(d.np || d.hlx)) return;
    VMK.removeAttribute('data-for'); pdPlace();
    if (d.art) pdArt(d);
    if (viewer.open === 'read') { var o = viewer.open; viewer.open = null; showPanel(o); }
  });
  window.addEventListener('resize', function () { if (!V.hidden) pdPlace(); });
  /* closing the viewer goes back to the same page of the paper, on the story you opened */
  new MutationObserver(function () {
    if (!V.hidden || pd.at === null) return;
    var d = viewer.list[viewer.pos], x = d && d.x; pd.at = null; V.classList.remove('np');
    try { history.replaceState(null, '', url()); } catch (e) {}
    if (x && state.view === 'papers') {
      var w = -1; pd.pages.forEach(function (p, i) { if (w < 0 && p.sec !== 'front' && p.items.indexOf(x) >= 0) w = i; });
      var onPage = pd.pages[pd.pg] && pd.pages[pd.pg].items.indexOf(x) >= 0;
      if (!onPage && w >= 0) { pd.pg = w; pdRender(); }
      var s = document.querySelector('#pd-cols [data-pp="' + ppGlobal(x) + '"]'); if (s) s.focus({ preventScroll: false });
    }
  }).observe(V, { attributes: true, attributeFilter: ['hidden'] });
  /* LINE-PAPERS-22DEC: when a line or a person narrows the paper, one line says so and offers the whole branch */
  function pdLineNote() {
    var n = document.getElementById('pd-line'), narrow = ppNarrow(), more = narrow ? ppBranchList().filter(function (x) { return !ppOnLine(x); }).length : 0;
    if (!narrow || !more) { if (n) n.remove(); return; }
    if (!n) { n = document.createElement('p'); n.id = 'pd-line'; n.setAttribute('role', 'status'); n.style.cssText = 'margin:8px 0;font:400 15px/1.4 Inter,system-ui,sans-serif'; var p = document.getElementById('pd'); p.parentNode.insertBefore(n, p); }
    var label = window.FFExplore && FFExplore.label ? FFExplore.label() : 'these people', bs = window.FFExplore && FFExplore.branches ? FFExplore.branches() : [];
    var whole = bs.length === 1 ? 'the ' + (BRNAME[bs[0]] || bs[0]) + ' branch' : 'their branches';
    n.textContent = ppListAll().length ? 'Showing articles that name people in ' + label + '. ' + more + ' more ' + (more === 1 ? 'article' : 'articles') + ' in ' + whole + ' ' + (more === 1 ? 'is' : 'are') + ' not linked to them. '
      : 'No articles name people in ' + label + ' yet. ' + more + ' ' + (more === 1 ? 'article' : 'articles') + ' in ' + whole + ' ' + (more === 1 ? 'is' : 'are') + ' not linked to them. ';   // 06 L-gl-a: one message, not two that disagree
    if (bs.length && window.FFExplore && FFExplore.set) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'pd-line-all'; b.textContent = bs.length === 1 ? 'Show all ' + (BRNAME[bs[0]] || bs[0]) + ' articles' : 'Show all their articles';
      b.style.cssText = 'min-height:44px;padding:0 6px;border:0;background:none;color:inherit;font:600 15px/1.2 Inter,system-ui,sans-serif;text-decoration:underline;text-underline-offset:.25em;cursor:pointer';
      b.addEventListener('click', function () { FFExplore.set(bs.length === 1 ? { b: bs[0] } : { cmp: bs.slice() }); setTimeout(function () { var h = document.getElementById('pd'); if (h) { if (!h.hasAttribute('tabindex')) h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); } }, 0); });
      n.appendChild(b);
    }
  }
  var pdRenderLine = pdRender;
  pdRender = function () { var r = pdRenderLine.apply(this, arguments); pdLineNote(); return r; };
  /* KEEP-ARTICLE-21DEC (G3 20 Dec): a saved article keeps its identity. Outside the remembered branches it widens the
     view to every branch; outside what this visitor may see at all it says so and opens nothing. An open article
     follows a branch change: the same article in the new list, or the viewer closes. */
  function pdGone(on) {
    var n = document.getElementById('pd-gone'); if (!on) { if (n) n.remove(); return; }
    if (!n) { n = document.createElement('p'); n.id = 'pd-gone'; n.setAttribute('role', 'status'); n.style.cssText = 'margin:8px 0;font-weight:600'; var p = document.getElementById('pd'); p.parentNode.insertBefore(n, p); }
    n.textContent = 'That newspaper article is not part of what is shared here.';
  }
  function pdKeepOpen() {
    if (V.hidden || !viewer.list) return; var d = viewer.list[viewer.pos]; if (!d || !d.np) return;
    if (ppListAll().indexOf(d.x) < 0) {   // 06 F-ka-b: the article's slot is gone, so focus lands on the paper, not the page body
      closeViewer();
      setTimeout(function () { var a = document.activeElement; if (a && a !== document.body && a.isConnected && !V.contains(a)) return; var s = document.getElementById('pd');   /* the paper itself: its slots are redrawn on a branch change */ if (s) { if (!s.hasAttribute('tabindex') && s.tagName !== 'BUTTON') s.setAttribute('tabindex', '-1'); s.focus({ preventScroll: true }); } }, 0);
      return;
    }
    pdOpen(ppGlobal(d.x), viewer.back);
  }
  /* the Newspapers view now always shows the paper; ?paper=N opens that story over it */
  renderPapers = function () {
    var v = document.getElementById('view-papers'); v.setAttribute('data-mode', 'daily'); papers.mode = 'daily';
    var want = state.paper; state.paper = null;
    pdBuild();
    if (want !== null && want !== undefined) {
      var x = (window.DISCOVERY_PAPERS || [])[want];
      if (x && ppListAll().indexOf(x) < 0 && !isAll()) { state.branch = 'all'; renderPills(); try { if (window.FFExplore && FFExplore.everyone && FFExplore.branches && FFExplore.branches().length) FFExplore.everyone(); } catch (e) {} pdBuild(); }   // KEEP-ARTICLE-21DEC: the header choice too, so the page, the address and the header agree
      if (x && ppListAll().indexOf(x) < 0) { x = null; pdGone(true); try { history.replaceState(null, '', url()); } catch (e) {} } else pdGone(false);
      if (x && pd.dec && ppDec(x) !== pd.dec) { pd.dec = ''; document.getElementById('pd-yrs').value = ''; pdBuild(); }
      var w = -1; pd.pages.forEach(function (p, i) { if (w < 0 && p.sec !== 'front' && p.items.indexOf(x) >= 0) w = i; }); if (w >= 0) pd.pg = w;
      pdRender(); if (x) setTimeout(function () { pdOpen(+want, document.querySelector('#pd-cols [data-pp="' + want + '"]')); }, 0);
      return;
    }
    pdRender(); pdKeepOpen();   // KEEP-ARTICLE-21DEC
  };
  turnPaper = function (d) {
    var a = document.activeElement; if (a && a.tagName === 'SELECT') return;
    pd.pg += d; pdRender(); pdTop();
  };
  function pdTop() { var p = document.getElementById('pd'); if (p && p.getBoundingClientRect().top < 0) ppLand(); }
  var pdLandBase = ppLand;
  ppLand = function () {
    if (state.view !== 'papers') return;
    var b = document.getElementById('pd-page'); if (!b) { pdLandBase(); return; }
    var h = document.querySelector('header.top'), cover = 0; if (h) { var cs = getComputedStyle(h); if (cs.position === 'sticky' || cs.position === 'fixed') cover = Math.max(0, h.offsetHeight + (parseFloat(cs.top) || 0)); }
    var y = b.getBoundingClientRect().top + window.scrollY - cover - 6; if (y > window.scrollY || y < window.scrollY) window.scrollTo(0, Math.max(0, y));
  };
  document.getElementById('pd-cols').addEventListener('click', function (e) { var s = e.target.closest('button[data-pp]'); if (s) pdOpen(+s.getAttribute('data-pp'), s); });
  document.getElementById('pd-prev').addEventListener('click', function () { turnPaper(-1); });
  document.getElementById('pd-next').addEventListener('click', function () { turnPaper(1); });
  document.querySelectorAll('#pd .pd-tb[data-sec]').forEach(function (b) { b.addEventListener('click', function () {
    var s = b.getAttribute('data-sec'), w = -1; pd.want = s; pd.fell = false; if (pd.all !== (s === 'all')) { pd.all = s === 'all'; pdBuild(); }
    pd.pages.forEach(function (p, i) { if (w < 0 && p.sec === s) w = i; }); if (w >= 0) { pd.pg = w; pdRender(); pdTop(); } }); });
  document.getElementById('pd-yrs').addEventListener('change', function (e) {   // FQC-062: changing Years keeps the section you were reading
    var cur = pd.pages && pd.pages[pd.pg]; if (cur && !(pd.fell && pd.pg === 0)) pd.want = cur.sec;   // still on the stand-in page: keep wanting the old section
    pd.dec = e.target.value; pdBuild(); var w = -1; pd.pages.forEach(function (p, i) { if (w < 0 && p.sec === pd.want) w = i; }); pd.pg = w >= 0 ? w : 0; pd.fell = w < 0; pdRender(); });
  (function () { var per = pdPer(); window.addEventListener('resize', function () { var n = pdPer(); if (n !== per) { per = n; if (state.view === 'papers' && document.getElementById('viewer').hidden) pdRender(); } }); })();
  pdYears();
  /* GAZETTE-SEARCH-22DEC: the field, the line that says what is searched and how to widen it, and Back */
  (function () {
    var inp = document.getElementById('pd-q'), clr = document.getElementById('pd-qx'), stat = document.getElementById('pd-qs'), t = 0, before = null, KEY = 'ff-pdq:' + location.pathname;
    function save() { try { sessionStorage.setItem(KEY, JSON.stringify({ q: pd.q, all: pd.all, want: pd.want || '', pg: pd.pg, dec: pd.dec, before: before })); } catch (e) {} }
    function status() {
      if (!pd.q) { stat.hidden = true; stat.innerHTML = ''; return; }
      var lim = [], wide = [];
      var sec = !pd.all && pd.pages[pd.pg] && pd.pages[pd.pg].sec !== 'front' ? pd.pages[pd.pg].sec : '', n = sec ? (pd.cnt && pd.cnt[sec]) || 0 : pdList().length;   // the count for what is on screen
      if (pd.dec) { lim.push('the ' + pd.dec + 's'); wide.push('<button type="button" data-pdq="years">Search all years</button>'); }
      if (sec) { lim.push(PD_SEC.filter(function (s) { return s[0] === sec; })[0][1]); wide.push('<button type="button" data-pdq="secs">Search every section</button>'); }
      var narrow = typeof ppNarrow === 'function' ? ppNarrow() : false, fam = !isAll() || narrow;
      if (fam) { lim.push(document.querySelector('#pd-line') ? 'the chosen line' : 'the chosen family'); wide.push('<button type="button" data-pdq="all">Search everyone</button>'); }
      var scans = pdList().filter(function (x) { return pdScan(x); }), typed = scans.filter(function (x) { return !!PD_TX.texts[pdBase(x.img)] || !!x.tx; }).length;
      var all = ppListAll().filter(pdScan), allTyped = all.filter(function (x) { return !!PD_TX.texts[pdBase(x.img)] || !!x.tx; }).length;
      stat.innerHTML = (n ? n + (n === 1 ? ' article matches' : ' articles match') : 'No articles match') + ' \u201c' + esc(pd.q) + '\u201d' + (lim.length ? ' in ' + lim.join(', ') : '') + '.' + (wide.length ? ' ' + wide.join('') : '') +
        (all.length && allTyped < all.length ? '<span class="nt">' + allTyped + ' of ' + all.length + ' clippings have a typed transcript so far. Words that appear only in a scan can\u2019t be found yet.</span>' : '');
      stat.hidden = false;
    }
    function apply(keepPage) {
      var had = !!pd.q; pdQSet(inp.value); clr.hidden = !pd.q;
      if (pd.q && !had) { before = { all: pd.all, pg: pd.pg }; var cur = pd.pages[pd.pg]; if (cur && cur.sec === 'front') pd.all = true; }   // a search reads the whole paper, not the front-page picks
      if (!pd.q && had && before) { pd.all = before.all; pd.pg = before.pg; before = null; }
      pdBuild(); if (!keepPage) { var w = -1; if (pd.q && !pd.all) pd.pages.forEach(function (p, i) { if (w < 0 && p.sec === (pd.want || '')) w = i; }); pd.pg = w >= 0 ? w : pd.all || !pd.q ? (pd.q ? 0 : pd.pg) : 0; }
      pdRender(); save();
    }
    inp.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { apply(false); }, 220); });
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); clearTimeout(t); apply(false); } if (e.key === 'Escape' && inp.value) { e.preventDefault(); inp.value = ''; apply(false); } });
    clr.addEventListener('click', function () { inp.value = ''; apply(false); inp.focus(); });
    stat.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-pdq]'); if (!b) return; var k = b.getAttribute('data-pdq');
      var cur = pd.pages && pd.pages[pd.pg], keep = k !== 'secs' && cur ? cur.sec : '';   // 06 F-qs-a: widening the years or the family keeps the chosen section
      if (k === 'years') { pd.dec = ''; document.getElementById('pd-yrs').value = ''; }
      if (k === 'secs') pd.all = true;
      if (k === 'all') { try { if (window.FFExplore && FFExplore.everyone) FFExplore.everyone(); } catch (x) {} }
      pdBuild(); var w = -1; if (keep) pd.pages.forEach(function (p, i) { if (w < 0 && p.sec === keep) w = i; }); pd.pg = w >= 0 ? w : 0; if (keep) pd.want = keep; pdRender(); save(); inp.focus();
    });
    var base = pdRender;
    pdRender = function () {
      base.apply(this, arguments);
      status();
      if (!pd.q) return;
      var none = document.querySelector('#pd-cols .pd-none'); if (none) none.textContent = 'Nothing in these articles matches those words. Try fewer or different words.';
      document.querySelectorAll('#pd-cols .pd-st[data-pp]').forEach(function (c) {
        var x = (window.DISCOVERY_PAPERS || [])[+c.getAttribute('data-pp')]; if (!x) return;
        var h = c.querySelector('.pd-h'); if (h) h.innerHTML = pdQMark(x.head || '');
        var s = pdQSnip(x), tEl = c.querySelector('.pd-t'); if (s && tEl) { tEl.innerHTML = s; c.classList.add('qhit'); }
      });
    };
    var prev = pdNav(); if (prev) {   // Back or a reload: the same words, results and page
      try { var o = JSON.parse(sessionStorage.getItem(KEY) || 'null'); if (o && o.q) { inp.value = o.q; pdQSet(o.q); clr.hidden = false; pd.all = !!o.all; pd.want = o.want || pd.want; before = o.before || null; pd.pg = o.pg || 0; if (typeof o.dec === 'string') { pd.dec = o.dec; document.getElementById('pd-yrs').value = pd.dec; } } } catch (e) {}
    } else { try { sessionStorage.removeItem(KEY); } catch (e) {} }
    function pdNav() { try { var n = performance.getEntriesByType('navigation')[0]; return n && (n.type === 'back_forward' || n.type === 'reload'); } catch (e) { return false; } }
    addEventListener('pagehide', save);
  })();
  /* People and "Back then" under the caption of a newspaper article or a family record (Halley 15 Dec 2026, 9:44 pm PT):
     the names in the caption link to the Wheel, then each person's years and one neutral tie (never relative to the viewer),
     then a Research Desk-checked history note when there is one (tools/papers_text.json "context"). */
  var PC_P = {}, PC_PAR = {}, PC_REC = {};
  (window.DISCOVERY_PEOPLE || []).forEach(function (p) { PC_P[p.id] = p; });
  (window.DISCOVERY_PEOPLE || []).forEach(function (p) { (p.ev || []).forEach(function (e) { if (e[1] === 'child' && PC_P[e[4]]) (PC_PAR[e[4]] = PC_PAR[e[4]] || []).push(p.id); }); });
  (window.FF_RECORDS || []).forEach(function (r) { if (r.f) PC_REC[pdBase(r.f)] = 1; });
  function pcOf(p, kind) { var o = []; (p.ev || []).forEach(function (e) { if (e[1] === kind && PC_P[e[4]] && o.indexOf(e[4]) < 0) o.push(e[4]); }); return o; }
  function pcLink(id, cls) { return '<a' + (cls ? ' class="' + cls + '"' : '') + ' href="wheel.html?person=' + esc(id) + '">' + esc(PC_P[id].n) + '</a>'; }
  function pcYears(p) {
    var b = p.b && p.b.y, dd = p.d && p.d.y, ab = function (q) { return q && q.q === 'c' ? 'about ' : ''; };
    return b && dd ? ab(p.b) + b + '–' + ab(p.d) + dd : b ? 'born ' + ab(p.b) + b : dd ? 'died ' + ab(p.d) + dd : '';
  }
  function pcWord(p, f, m, n) { return p.s === 'F' ? f : p.s === 'M' ? m : n; }
  function pcTie(p, ids) {   // one neutral tie: to someone else here if possible, else parents, else spouse, else a child
    var wed = pcOf(p, 'wed'), kids = pcOf(p, 'child'), par = PC_PAR[p.id] || [], others = ids.filter(function (q) { return q !== p.id; });
    var inPar = par.filter(function (q) { return others.indexOf(q) >= 0; }), and = function (a) { return a.map(function (q) { return pcLink(q); }).join(' and '); };
    if (inPar.length) return pcWord(p, 'daughter', 'son', 'child') + ' of ' + and(inPar);
    for (var k = 0; k < others.length; k++) {
      if (wed.indexOf(others[k]) >= 0) return pcWord(p, 'wife', 'husband', 'spouse') + ' of ' + pcLink(others[k]);
      if (kids.indexOf(others[k]) >= 0) return pcWord(p, 'mother', 'father', 'parent') + ' of ' + pcLink(others[k]);
    }
    if (par.length) return pcWord(p, 'daughter', 'son', 'child') + ' of ' + and(par.slice(0, 2));
    if (wed.length) return pcWord(p, 'wife', 'husband', 'spouse') + ' of ' + pcLink(wed[0]);
    if (kids.length) return pcWord(p, 'mother', 'father', 'parent') + ' of ' + pcLink(kids[0]);
    return '';
  }
  function pcForms(p) {   // ways a caption may write the name, longest first; a lone first name only if nobody else here shares it
    var n = String(p.n), nick = n.match(/["(]([^")]+)[")]/), plain = n.replace(/\s*["(][^")]+[")]\s*/g, ' ').replace(/\s+/g, ' ').trim(), w = plain.split(' '), last = w[w.length - 1], out = [n, plain];
    if (nick) out.push(nick[1] + ' ' + last);
    if (w.length > 2) { out.push(w[0] + ' ' + last); out.push(w.slice(0, -1).join(' ')); }
    if (nick) out.push(nick[1]);
    if (w.length > 1 && /^[A-ZÀ-ɏ][a-zÀ-ɏ]{2,}$/.test(w[0])) out.push(w[0]);
    return out.filter(function (f, k) { return f && out.indexOf(f) === k; });
  }
  function pcText(t, ids, yr) {   // the caption, linked by the archive's one name linker (spText: married names, variants, places; sitewide QC 19 Dec)
    return spText({ d: String(t || ''), who: ids || [], yr: yr }).replace(/<a class="who( ff-ln)?"( data-ln="person")? href="wheel\.html/g, '<a class="pc-n$1"$2 href="wheel.html');
  }
  function pcKey(d) { return d.np ? (d.x && d.x.img ? pdBase(d.x.img) : 'head:' + (d.x && (d.x.head0 || d.x.head) || '')) : pdBase(d.f); }
  var PC_US = /^(United States|USA|Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|Dakota Territory)$/;
  function pcRecKey(d) {   // one checked note can serve every record of a kind, year and country: "rec:Census:1900:US"
    var kd = String(d.kd || ''), y = (kd.match(/\b(1[5-9]\d\d|20\d\d)\b/) || [])[1] || '', pl = kd.split(' \u00b7 ').slice(1).join(', '), last = pl.split(/,\s*/).pop().trim();
    var nat = PC_US.test(last) ? 'US' : last || PD_TX.nation || '';
    return 'rec:' + (d.k || '') + ':' + y + ':' + nat;
  }
  function pcCaption(d) {
    var ids = (d.pp || []).map(function (q) { return q[1]; }).filter(function (id, k, a) { return id && PC_P[id] && a.indexOf(id) === k; });
    var rest = (d.pp || []).filter(function (q) { return q[0] && !(q[1] && PC_P[q[1]]); }).map(function (q) { return q[0]; }).filter(function (n, k, a) { return a.indexOf(n) === k; });
    var who = ids.length || rest.length ? '<span class="pc-who"><span class="pc-h">' + (d.np ? 'People in this article' : 'People in this record') + '</span>' + ids.map(function (id) {
      var p = PC_P[id], bits = [pcYears(p), pcTie(p, ids)].filter(Boolean).join(', ');
      return '<span>' + pcLink(id) + (bits ? ' <i>(' + bits + ')</i>' : '') + '</span>';
    }).join('') + rest.map(function (n) { return '<span>' + esc(n) + '</span>'; }).join('') + '</span>' : '';
    var C = PD_TX.ctx || {}, c = C[pcKey(d)] || (!d.np && C[pcRecKey(d)]), back = c ? '<span class="pc-back"><span class="pc-h">Back then</span><span class="pc-t">' + esc(c.ctx) + '</span>' +
      ((c.src || []).length ? '<span class="pc-s">Source: ' + c.src.map(function (q) { return q[1] ? '<a href="' + esc(q[1]) + '" target="_blank" rel="noopener">' + esc(q[0]) + '</a>' : esc(q[0]); }).join('; ') + '</span>' : '') + '</span>' : '';
    return (d.c ? pcText(d.c, ids, d.y || (d.x && d.x.y)) : '') + who + back;
  }
  var pcShowBase = showInViewer;
  showInViewer = function () {
    pcShowBase();
    var d = viewer.list[viewer.pos], cap = document.getElementById('v-caption'), on = !!(d && (d.np || (d.f && PC_REC[pdBase(d.f)])));
    cap.classList.toggle('pc', on);
    if (!on) return;
    cap.innerHTML = pcCaption(d);
    if (!d.np) { cap.setAttribute('tabindex', '0'); cap.setAttribute('role', 'region'); cap.setAttribute('aria-label', 'Caption'); }
  };
  /* <!-- /PAPERS-DAILY-15DEC --> */
'''


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def strip(t):
    t = re.sub(r'<style id="papers-daily-15dec">.*?</style>\n', '', t, flags=re.S)
    t = re.sub(r'  <!-- PAPERS-DAILY-15DEC page -->.*?<!-- /PAPERS-DAILY-15DEC page -->\n', '', t, flags=re.S)
    t = re.sub(r'<div id="v-art".*?<!-- /PAPERS-DAILY-15DEC viewer -->', '', t, flags=re.S)
    t = re.sub(r'<button type="button" class="zoom-btn" id="v-hl-btn".*?<!-- /PAPERS-DAILY-15DEC button -->', '', t, flags=re.S)
    t = t.replace('<div class="vbtns">', '').replace('</div><!-- /PAPERS-DAILY-15DEC vbtns -->', '')
    t = re.sub(r'\n  /\* <!-- PAPERS-DAILY-15DEC -->.*?/\* <!-- /PAPERS-DAILY-15DEC --> \*/\n', '', t, flags=re.S)
    t = re.sub(r'<script src="papers-text\.js\?v=[0-9a-f]+"></script>\n', '', t)
    return t


def one(t, old, new, what):
    if t.count(old) != 1:
        sys.exit('papers_daily_15dec: cannot place %s (found %d times)' % (what, t.count(old)))
    return t.replace(old, new)


# Masthead (Halley 15 Dec 2026: "a rule that chooses a different title for the newspaper depending on the family").
# Per-archive data, not a design fork: "masthead" in tools/papers_text.json wins; otherwise the first of NAMES whose
# word does not sound like a surname in this archive (Dailey ~ Daily). Cultural review of the paper is still to come.
NAMES = ['Gazette', 'Herald', 'Times', 'Chronicle', 'Courier', 'Daily']


def norm(w):
    w = re.sub(r'[^a-z]', '', w.lower())
    return re.sub(r'(ey|ie|i)$', 'y', w)


def surnames():
    out = set()
    for f in ('wheel.html', 'whole-family-data.js', 'papers-data.js'):
        f = os.path.join(ROOT, f)
        if os.path.exists(f):
            for v in re.findall(r'"(?:name|n|full|nm|who)"\s*:\s*"([^"]+)"', rd(f)):
                out.update(norm(w) for w in re.findall(r"[A-Za-z][A-Za-z'-]+", v))
    return out


def masthead():
    d = json.load(open(DATA, encoding='utf-8')) if os.path.exists(DATA) else {}
    if d.get('masthead'):
        return d['masthead']
    taken = surnames()
    for w in NAMES:
        if norm(w) not in taken:
            return 'The Family ' + w
    return 'The Family Paper'


HEADS_JS = r"""/* Halley 15 Dec 2026: headlines read like a paper's. No "Newspaper item:" or "Obituary of", no year the dateline already
   gives; a written headline from "heads" where there is one. head0 keeps the clipping's own words (sections, keys). */
(function () {
  var H = window.FF_PAPER_TEXT.heads || {}, MON = '(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\\.?';
  function tidy(h) {
    h = String(h || '').replace(/^(?:newspaper item|obituary|death notice|funeral notice)(?:\s+(?:of|for))?\s*[:,]?\s*/i, '')
      .replace(new RegExp('^(?:' + MON + '\\s+)?\\d{4}:\\s*', 'i'), '').replace(new RegExp(',\\s*(?:' + MON + '\\s+)?\\d{4}$', 'i'), '')
      .replace(/([A-Za-z])'([a-z])/g, '$1’$2').trim();
    return h ? h.charAt(0).toUpperCase() + h.slice(1) : h;
  }
  (window.DISCOVERY_PAPERS || []).forEach(function (x) {
    if (x.head0 !== undefined) return;
    var f = x.img ? String(x.img).slice(String(x.img).lastIndexOf('/') + 1) : '';
    x.head0 = x.head; x.head = (f && H[f]) || H['head:' + x.head] || tidy(x.head) || x.head;
  });
})();
"""


def data_js():
    d = json.load(open(DATA, encoding='utf-8')) if os.path.exists(DATA) else {}
    out = {'texts': d.get('texts', {}), 'boxes': d.get('boxes', {}), 'held': sorted(d.get('incopyright', {}).keys()),
           'ctx': {k: v for k, v in d.get('context', {}).items() if isinstance(v, dict) and v.get('ctx') and v.get('desk')},
           'nation': d.get('nation', ''), 'heads': d.get('heads', {}), 'secs': d.get('secs', {})}   # "Back then": only notes the Research Desk checked
    return ('/* Newspapers transcripts and name boxes (Finds > Newspapers), from tools/papers_text.json by tools/papers_daily_15dec.py.\n'
            '   Do not edit by hand. A clipping from 1964 on, or listed in "held", is never shown as a scan or transcribed (copyright). */\n'
            'window.FF_PAPER_TEXT = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n' + HEADS_JS)


def main():
    js = data_js()
    t0 = rd(PAGE)
    t = strip(t0)
    if 'PAPERS-FRONT-14DEC' not in t:
        sys.exit('papers_daily_15dec: run tools/papers_front_14dec.py first')
    v = hashlib.sha1(js.encode('utf-8')).hexdigest()[:8]   # same as tools/version_tags.py
    t = re.sub(r'(<script src="papers-data\.js\?v=[0-9a-f]+"></script>\n)', lambda m: m.group(1) + '<script src="papers-text.js?v=' + v + '"></script>\n', t, count=1)
    if 'papers-text.js' not in t:
        sys.exit('papers_daily_15dec: cannot find the papers-data.js script tag')
    t = one(t, '</head>', CSS + '</head>', 'the style block')
    t = one(t, '  <!-- PAPERS-FRONT-14DEC page -->\n', HTML.replace('@@MASTHEAD@@', html.escape(masthead())) + '  <!-- PAPERS-FRONT-14DEC page -->\n', 'the paper')   # above the old front page, so papers_front_14dec.py can still re-run
    t = one(t, '<img id="v-img" alt="">', '<img id="v-img" alt="">' + V_BOX, 'the viewer layers')
    t = re.sub(r'(<button type="button" class="zoom-btn" id="v-zoom-btn")', V_BTN + r'\1', t, count=1)
    # Halley 15 Dec 9:18 pm PT: caption on top, the buttons at the bottom of the side column (one wrapper, display:contents elsewhere)
    t = re.sub(r'(<button type="button" class="zoom-btn" id="v-read-btn")', r'<div class="vbtns">\1', t, count=1)
    t = re.sub(r'(<button type="button" class="zoom-btn" id="v-zoom-btn".*?</button>)', r'\1</div><!-- /PAPERS-DAILY-15DEC vbtns -->', t, count=1, flags=re.S)
    if t.count('class="vbtns"') != 1 or t.count('/PAPERS-DAILY-15DEC vbtns') != 1:
        sys.exit('papers_daily_15dec: cannot wrap the viewer buttons')
    if 'id="v-hl-btn"' not in t:
        sys.exit('papers_daily_15dec: cannot place the Highlight button')
    t = one(t, '  /* <!-- /PAPERS-FRONT-14DEC --> */\n', '  /* <!-- /PAPERS-FRONT-14DEC --> */\n' + JS, 'the script')
    old_js = rd(OUT) if os.path.exists(OUT) else ''
    if CHECK:
        bad = (t != t0) or (js != old_js)
        print('papers_daily_15dec: ' + ('would change' if bad else 'up to date'))
        return 1 if bad else 0
    with open(PAGE, 'w', encoding='utf-8') as f:
        f.write(t)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(js)
    print('papers_daily_15dec: discoveries.html %s, papers-text.js %d transcripts' % ('updated' if t != t0 else 'unchanged', len(json.loads(js.split('= ', 1)[1].split(';\n', 1)[0])['texts'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
