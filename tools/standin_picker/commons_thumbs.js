// Run in the built-in browser's console (or javascript_tool) on a commons.wikimedia.org tab.
// Set JOBS to [["r02A","File_name_on_Commons.jpg"], ...] and MAX to 900 for picker thumbnails
// or 3000 (3600 for maps) for the full-size copies that get filed.
// Downloads one JSON of data URLs per batch; keep each batch under ~8 MB or the download may not arrive.
// Decode with: python3 -I decode_thumbs.py thumbs_0.json site/img/
const JOBS = window.JOBS || [];
const MAX = window.MAX || 900, BATCH = window.BATCH || 8, Q = MAX > 1000 ? 0.9 : 0.82;
async function one([k, n]) {
  const b = await (await fetch('/w/index.php?title=Special:Redirect/file/' + encodeURIComponent(n) + '&width=' + MAX)).blob();
  const bm = await createImageBitmap(b);
  const s = Math.min(1, MAX / Math.max(bm.width, bm.height));
  const c = new OffscreenCanvas(Math.round(bm.width * s), Math.round(bm.height * s));
  const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(bm, 0, 0, c.width, c.height);
  const ob = await c.convertToBlob({ type: 'image/jpeg', quality: Q });
  return [k, await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(ob); })];
}
window._batches = [];
for (let i = 0, bi = 0; i < JOBS.length; i += BATCH, bi++) {
  const out = Object.fromEntries(await Promise.all(JOBS.slice(i, i + BATCH).map(one)));
  const bl = new Blob([JSON.stringify(out)], { type: 'application/json' }); window._batches.push(bl);
  const a = document.createElement('a'); a.href = URL.createObjectURL(bl); a.download = 'thumbs_' + bi + '.json'; document.body.appendChild(a); a.click();
  await new Promise(r => setTimeout(r, 2500));
}
// Re-trigger a dropped batch N with: a.href=URL.createObjectURL(window._batches[N]); a.download='thumbs_N_retry.json'; a.click()
// Licence and artist for credits: /w/api.php?action=query&format=json&prop=imageinfo&iiprop=size|extmetadata&titles=File:NAME
window._batches.map(b => b.size);
