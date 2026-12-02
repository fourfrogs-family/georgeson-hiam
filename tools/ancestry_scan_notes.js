// ancestry_scan_notes.js
// Finds any person in an Ancestry tree whose page mentions a given word
// (default "Claude"), so notes or fact descriptions that name the AI helper
// can be cleaned before a tree is handed back.
//
// How to use:
// 1. Open the tree's "List of all people" page in Chrome, signed in as the owner.
// 2. Open the browser console and paste this whole file.
// 3. Run:  await scanTree('20298029')            // the tree's number
//    or    await scanTree('20298029', 'Claude')  // any word
// It pages through the list, opens every person's facts page in the
// background, and prints the people whose page contains the word, with
// a short piece of the text around it. It changes nothing.
//
// To fix a hit: open that person, Tools > View notes (or the fact's Edit
// box), remove the wording, click outside the box so it saves, then run the
// scan again until it reports nothing.

async function scanTree(treeId, word = 'Claude') {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const grab = () => [...document.querySelectorAll('a[href*="/person/"]')]
    .map(a => (a.href.match(/person\/(\d+)/) || [])[1]).filter(Boolean);

  // 1. Collect every person id by typing each page number into the pager.
  const ids = new Set(grab());
  const setVal = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  for (let p = 1; p <= 500; p++) {
    const box = [...document.querySelectorAll('input')]
      .find(x => /page number/i.test(x.getAttribute('aria-label') || x.title || ''));
    if (!box) break;
    const first = grab()[0];
    box.focus();
    setVal.call(box, String(p));
    box.dispatchEvent(new Event('input', { bubbles: true }));
    box.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
    for (let k = 0; k < 16 && grab()[0] === first; k++) await sleep(500);
    const before = ids.size;
    grab().forEach(x => ids.add(x));
    if (p > 1 && ids.size === before) break;
  }
  console.log(`Found ${ids.size} people. Scanning for "${word}"...`);

  // 2. Fetch each facts page and look for the word.
  const re = new RegExp(`.{0,80}${word}.{0,40}`, 'gi');
  const list = [...ids];
  const hits = [];
  let i = 0;
  const worker = async () => {
    while (i < list.length) {
      const id = list[i++];
      try {
        const html = await (await fetch(`/family-tree/person/tree/${treeId}/person/${id}/facts`, { cache: 'no-store' })).text();
        const found = (html.match(re) || []).filter(s => !/claude-in-chrome|anthropic/i.test(s));
        if (found.length) hits.push({ id, sample: found[0] });
      } catch (e) {
        hits.push({ id, sample: 'could not load' });
      }
    }
  };
  await Promise.all([1, 2, 3, 4, 5, 6].map(worker));

  console.log(hits.length ? `${hits.length} people mention "${word}":` : `No mentions of "${word}".`);
  hits.forEach(h => console.log(`https://www.ancestry.com/family-tree/person/tree/${treeId}/person/${h.id}/facts  ::  ${h.sample}`));
  return hits;
}
