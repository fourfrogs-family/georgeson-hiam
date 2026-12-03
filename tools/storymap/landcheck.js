const fs=require('fs'),vm=require('vm'),topo=require('topojson-client'),{geoContains}=require('d3-geo');
const page=process.argv[2];
const s=fs.readFileSync(page,'utf8');
const grab=(start,endMark)=>{const a=s.indexOf(start);const b=s.indexOf(endMark,a);return s.slice(a,b+endMark.length);};
let code='';
code+=grab('const ALL_ERAS = [','\n    ];')+'\n';
{const a=s.indexOf('const ROUTES = ');code+=s.slice(a,s.indexOf('\n',a))+'\n';}
code+='function isAmericasLng(lng){return Number(lng)<-30;}\n';
{const a=s.indexOf('    const PORTS = {');const b=s.indexOf('    function arcSeed');code+=s.slice(a,b);}
code+='\nout={ALL_ERAS,ROUTES,seaRouteFor,CROSSINGS};';
const ctx={out:null};vm.createContext(ctx);vm.runInContext(code,ctx);
const {ALL_ERAS,ROUTES,seaRouteFor}=ctx.out;
const w=require('world-atlas/land-10m.json');const land=topo.feature(w,w.objects.land);
const rings=[];(land.features||[land]).forEach(f=>{const g=f.geometry||f;const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;polys.forEach(po=>{const r=po[0];let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;r.forEach(p=>{x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0]);y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1]);});rings.push({po,x0,x1,y0,y1});});});
const inRing=(r,x,y)=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const xi=r[i][0],yi=r[i][1],xj=r[j][0],yj=r[j][1];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c;}return c;};
const onLand=(p)=>{const x=p[1],y=p[0];for(const R of rings){if(x<R.x0||x>R.x1||y<R.y0||y>R.y1)continue;if(inRing(R.po[0],x,y)&&!R.po.slice(1).some(h=>inRing(h,x,y)))return true;}return false;};
module.exports={onLand};
const verbose=process.argv[3];
if(require.main===module)for(const [k,r] of Object.entries(ROUTES)){const [b,l]=k.split('|');
  r.forEach(st=>{if(st.f==null)return;const A=ALL_ERAS[st.f],B=ALL_ERAS[st.g];if(isAm(A.lng)===isAm(B.lng))return;
    const g=isAm(B.lng)?st.g:st.f;const sea=seaRouteFor(b,l,A,B,g);
    // densify
    const c=sea.coords,d=[];for(let i=1;i<c.length;i++){const n=Math.max(1,Math.ceil(Math.hypot(c[i][0]-c[i-1][0],c[i][1]-c[i-1][1])/0.05));for(let j=0;j<n;j++)d.push([c[i-1][0]+(c[i][0]-c[i-1][0])*j/n,c[i-1][1]+(c[i][1]-c[i-1][1])*j/n]);}
    d.push(c[c.length-1]);
    const runs=[];let cur=null;d.forEach((p,i)=>{if(onLand(p)){if(!cur){cur={a:p,i0:i};runs.push(cur);}cur.z=p;cur.i1=i;}else cur=null;});
    console.log(`\n${k} ${st.y}: ${A.loc.slice(0,28)} -> ${B.loc.slice(0,28)}  dep=${sea.dep} arr=${sea.arr}`);
    runs.forEach(u=>console.log(`   land ${u.a.map(x=>x.toFixed(2))} -> ${u.z.map(x=>x.toFixed(2))}  (${((u.i1-u.i0)*0.05*90).toFixed(0)} km approx)`));
  });}
function isAm(x){return x<-30;}
