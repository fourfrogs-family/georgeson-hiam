#!/usr/bin/env python3
"""land-shapes.js: finer land, lakes and state lines for land-page.js, from Natural Earth 1:50m (public domain; 2 Jan 2027).

    python3 -I tools/land_shapes_2jan.py FOLDER

FOLDER holds ne_50m_land.json, ne_50m_lakes.json and ne_50m_admin_1_states_provinces_lines.json, from
github.com/nvkelso/natural-earth-vector (geojson). The same file in every archive; run the version tags after it.
"""
import json
import sys
from pathlib import Path

X0,X1,Y0,Y1=-138,62,6,83; N=sys.argv[1].rstrip('/')+'/'
def simp(p,t):
    if len(p)<4: return p
    keep=[0,len(p)-1]; st=[(0,len(p)-1)]
    while st:
        a,b=st.pop(); (x0,y0),(x1,y1)=p[a],p[b]; L=((x1-x0)**2+(y1-y0)**2)**.5; m=0;k=None
        for i in range(a+1,b):
            x,y=p[i]; d=abs((x1-x0)*(y0-y)-(x0-x)*(y1-y0))/L if L>1e-9 else ((x-x0)**2+(y-y0)**2)**.5
            if d>m: m,k=d,i
        if m>t: keep.append(k); st+=[(a,k),(k,b)]
    return [p[i] for i in sorted(keep)]
def clip(r):   # Sutherland-Hodgman, closed ring
    for ax,lim,sg in ((0,X0,1),(0,X1,-1),(1,Y0,1),(1,Y1,-1)):
        out=[]
        for i in range(len(r)):
            a,b=r[i-1],r[i]; ia,ib=(a[ax]-lim)*sg>=0,(b[ax]-lim)*sg>=0
            if ia!=ib:
                t=(lim-a[ax])/(b[ax]-a[ax]); q=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]; q[ax]=lim; out.append(q)
            if ib: out.append(b)
        r=out
        if not r: return []
    return r
def rd(p): return [[round(y,2),round(x,2)] for x,y in p]
def area(r): return abs(sum(r[i-1][0]*r[i][1]-r[i][0]*r[i-1][1] for i in range(len(r))))/2
def polys(f,amin,ok=lambda p:True):
    o=[]
    for ft in json.load(open(N+f))['features']:
        if not ok(ft['properties']): continue
        g=ft['geometry']; ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
        for p in ps:
            rs=[]
            for r in p:
                r=[q[:2] for q in r[:-1]]; r=clip(r)
                if len(r)<3 or area(r)<(amin if 27<r[0][1]<73 else .6): 
                    if not rs: break
                    continue
                r=simp(r+[r[0]],.015 if min(q[1] for q in r)<66 and max(q[1] for q in r)>26 else .06); 
                if len(r)>3: rs.append(rd(r))
            if rs: o.append(rs)
    return o
land=polys('ne_50m_land.json',.004); lakes=[r for p in polys('ne_50m_lakes.json',.12) for r in p[:1]]
st=[]
for ft in json.load(open(N+'ne_50m_admin_1_states_provinces_lines.json'))['features']:
    if ft['properties'].get('ADM0_A3',ft['properties'].get('adm0_a3')) not in('USA','CAN'): continue
    g=ft['geometry']
    for l in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
        if any(X0<x<X1 and Y0<y<Y1 for x,y,*_ in l): st.append(rd(simp([q[:2] for q in l],.01)))
s='/* Finer land, lakes and state lines for the journeys over land and Family graveyards (2 Jan 2027). Natural Earth 1:50m, public\n   domain, cut to this part of the world. [latitude, longitude]. The same file in every family archive. */\nwindow.JM_LAND = '+json.dumps({'box':[X0,X1,Y0,Y1],'land':land,'lakes':lakes,'states':st},separators=(',',':'))+';\n'
(Path(__file__).resolve().parent.parent/'land-shapes.js').write_text(s,'utf-8'); print(len(s),len(land),len(lakes),len(st))
