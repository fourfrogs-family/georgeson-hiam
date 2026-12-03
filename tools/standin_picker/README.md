# Stand-in picture picker

A one-page artifact where the owner picks a stand-in picture for each StoryMap stop with no picture, by tapping thumbnails instead of opening links.

- `index.html`: the page. Use it as-is; only `data.json` and `img/` change per family.
- `data.json`: array of stops `{r, line, pic, start, mine, opts:[{k,t,u,img}], notes}` (see claude/harris-picker-how-to.md in the project).
- `commons_thumbs.js`: run in the browser on commons.wikimedia.org to fetch thumbnails (MAX=900) or full-size copies (MAX=3000, maps 3600).
- `decode_thumbs.py`: turns the downloaded JSON into JPG files.

Publish as an artifact with the db capability `{"db":{"rules":[{"path":"","read":"view","write":"owner"}]},"user":{}}`.
Picks save to collection `picks`, doc `picks/r{row}` = `{row, pick, at}`; pick is A/B/C, fine (Claude's pick), skip, ask (should we skip? if not, Claude's pick) or more (needs more options).
