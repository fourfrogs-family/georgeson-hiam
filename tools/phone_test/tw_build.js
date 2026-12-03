// usage: node tw_build.js page.html out.css   (Tailwind v4 engine, for test screenshots only)
const fs=require('fs'), path=require('path');
const tw=require('/opt/npm-tools/node_modules/tailwindcss/dist/lib.js');
const root='/opt/npm-tools/node_modules/tailwindcss';
const html=fs.readFileSync(process.argv[2],'utf8');
const css=`@import "tailwindcss";
@theme { --color-parchment:#FAF8F4; --color-parchmentDark:#F2EEE6; --color-ink:#1E2421; --color-inkMuted:#545E58; --color-hairline:#E2DDD3; --color-hiam:#2E5E4E; --color-berg:#8C5A2B; --color-georgeson:#3B5B8C; --color-rosenow:#7A3E5C; --color-gold:#C59B43; --font-serif:"Playfair Display",Georgia,serif; --font-sans:Inter,system-ui,sans-serif; }`;
(async()=>{
  const c=await tw.compile(css,{base:root,loadStylesheet:async(id,base)=>{ const p=id==='tailwindcss'?path.join(root,'index.css'):path.resolve(base,id); return {path:p,base:path.dirname(p),content:fs.readFileSync(p,'utf8')}; }});
  const cands=new Set(html.split(/[\s"'`<>={}()$,;]+/).filter(x=>x&&x.length<60));
  fs.writeFileSync(process.argv[3],c.build([...cands]));
  console.log('css bytes',fs.statSync(process.argv[3]).size);
})().catch(e=>{console.error(e);process.exit(1)});
