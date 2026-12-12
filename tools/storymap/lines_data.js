// Builds family-lines-data.js for one archive from its own StoryMap (lines, colours) and Wheel (who is who).
// usage: node lines_data.js http://127.0.0.1:PORT /path/to/repo/family-lines-data.js
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{const [base,out]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage();await p.route(/arcgisonline|tile/,r=>r.abort());
await p.goto(base+'/wheel.html');await p.waitForTimeout(1500);
const anc=await p.evaluate(()=>{const o={};Object.values(ANCESTORS).forEach(a=>{o[a.ahn]={pid:a.pid,priv:!!a.private}});return o});
await p.goto(base+'/storymap.html');await p.waitForTimeout(2500);
const d=await p.evaluate((anc)=>{const order=Object.keys(BRANCH_META);return {branches:order.map(k=>{const m=BRANCH_META[k],t=lineTintsFor(k);return {key:k,name:m.name.split(' ')[0],color:m.color,lines:m.lineFilters.filter(f=>f.key!=='ALL').map(f=>{const lp=LINE_PEOPLE[k+'|'+f.key]||{a:[]};const c=t[f.key]||m.color;return {key:f.key,label:f.label,color:c,text:readableOn(c),pids:[...new Set(lp.a.map(x=>anc[x]).filter(x=>x&&x.pid&&!x.priv).map(x=>x.pid))]}})}})}},anc);
fs.writeFileSync(out,'/* Family lines for the shared row (family-lines.js). Built by tools/storymap/lines_data.js from this archive\'s StoryMap\n   (BRANCH_META lines, LINE_PEOPLE, line colours) and Wheel (ANCESTORS: ahnentafel number -> person id). Rebuild after either changes. */\nwindow.FF_LINES_DATA = '+JSON.stringify(d)+';\n');
console.log(out,d.branches.map(x=>x.key+':'+x.lines.map(l=>l.key+'('+l.pids.length+')').join(',')).join(' | '));await b.close()})();
