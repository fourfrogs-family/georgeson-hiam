// Halley 31 Dec: the Wheel's size and place must not change while you step through the patterns, on a computer or a phone.
// Usage: serve the archives' parent folder at BASE (default http://localhost:8765/) and run: node tools/wheel_steady_31dec.js
// Env: A=<repo,...> SIZES=1440,1100,390,320 BIGS=0,1. Exit 1 (FAIL line) if the Wheel's box differs between any two patterns.
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const base=process.env.BASE||'http://localhost:8765/';let bad=0;
const A0={'georgeson-hiam':'rosenow','harris-ledford-archive':'lunsford','mustermann-vandersample':'lefaux'};
const A=A0;for(const a of (process.env.A||Object.keys(A).join(',')).split(','))for(const W of (process.env.SIZES||'1440,1100,390').split(',').map(Number))for(const sc of ['all',A[a]])for(const g of ['210','360'])for(const big of (process.env.BIGS||'0,1').split(',')){
const p=await b.newPage({viewport:{width:W,height:W>640?900:844}});const e=[];p.on('pageerror',x=>e.push(x.message));
await p.addInitScript(([a,sc,big])=>{if(big==='1')localStorage.setItem('ff-bigger-text','1');if(sc!=='all')localStorage.setItem('ff-family-lines:/'+a+'/',JSON.stringify({branches:[sc],lines:[]}));},[a,sc,big]);
await p.goto(base+a+'/wheel.html');await p.waitForTimeout(2200);
if(W<=640){const t=await p.$('text=Search and filters');if(t&&await t.isVisible())await t.click();await p.waitForTimeout(300);}
if(g==='360'){await p.click('#geom-360').catch(()=>{});await p.waitForTimeout(500);}
const ks=(await p.evaluate(()=>lensOptions().map(o=>o.v))).concat(['month','signs','zodiac']);const seen={};
for(const k of ks){await p.evaluate(k=>setColour(k),k);await p.waitForTimeout(450);
 const m=await p.evaluate(()=>{const s=[...document.querySelectorAll('svg')].filter(x=>x.getBoundingClientRect().width>200).sort((a,b)=>b.getBoundingClientRect().width-a.getBoundingClientRect().width)[0];const r=s.getBoundingClientRect();const g=s.querySelector('g');const gr=g&&g.getBoundingClientRect();return [r.x,r.y+scrollY,r.width,r.height,gr&&gr.width].map(v=>Math.round(v))+(document.querySelector('.a11y-more')?' +older':'')});
 const key=m.replace(' +older','');(seen[key]=seen[key]||[]).push(k+(m.includes('older')?'*':''));}
const n=Object.keys(seen).length;if(n>1)bad++;console.log(n>1?'FAIL':'ok  ',a,W,sc,g,big==='1'?'big':'',JSON.stringify(seen),e.length?e:'');await p.close();}
await b.close();process.exit(bad?1:0)})()
