# Phone test: see a page at phone width before publishing

The rule: test at phone width before publishing (see the project doc `claude/site-build-rules.md`, section 4).

These three small scripts make an offline copy of a page and take a screenshot of it as an iPhone would show it (393 px wide, touch, no hover).

1. `python3 mk_mobile.py ../../wheel.html m_wheel.html` builds the offline copy. It inlines Tailwind, d3 and Leaflet so the page draws without the internet. Run it from this folder (it calls `tw_build.js` beside it).
2. `python3 shot.py "file://$PWD/m_wheel.html" out.png` takes the screenshot.
   - A third argument is JavaScript to run first, for example to open a person or the viewer: `"(async()=>{selectAncestor(13,true); await new Promise(r=>setTimeout(r,600)); return 1})()"`.
   - A fourth argument (anything) takes the full page instead of one screen.

Things to know:

- The paths inside the scripts (`/opt/npm-tools/...`, `/home/claude/vendor/...`, `/usr/bin/google-chrome`, and the image folder `/home/claude/familyimages/`) are from the cloud workspace they were written in. Change them to wherever Tailwind, d3, Leaflet, Chrome and the repo live.
- `tw_build.js` only knows the colour names listed in its `@theme` line. A colour class it does not know (for example `bg-paper`) draws as transparent in the test copy, though it is fine on the real site. Add the colour there if a background looks missing.
- Map tiles do not load offline, so maps are blank in the screenshot.
- This shows layout, not feel. Looks still need the owner's eye on a real phone.
