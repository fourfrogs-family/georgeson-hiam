import json,re
tabs=json.load(open('sheet_tabs.json')); ev=tabs['Events']; h=ev[0]
rows=[dict(zip(h,r+['']*(len(h)-len(r)))) for r in ev[1:] if any(r)]
w=open('site/wheel.html',encoding='utf-8').read()
A=json.loads(re.search(r'const ANCESTORS = (\{.*?\});\n',w,flags=re.S).group(1))
onwheel={v['pid'] for v in A.values() if not v.get('private')}
ph=tabs['Places'][0]; PL={r[0]:dict(zip(ph,r+['']*(len(ph)-len(r)))) for r in tabs['Places'][1:] if r}
pp=tabs['People'][0]; PEO={r[0]:dict(zip(pp,r+['']*(len(pp)-len(r)))) for r in tabs['People'][1:] if r}

def pids(row):
    return [pid.strip() for pid in row['Person ID(s)'].split(',') if pid.strip()]


def is_public(row):
    if row.get('Publication', '').strip() != 'Public':
        return False
    if row.get('Includes a living person?', '').strip() == 'Yes':
        return False
    participants = pids(row)
    return bool(participants) and all(
        PEO.get(pid, {}).get('Share publicly?', '').strip() == 'Yes'
        and PEO.get(pid, {}).get('Living?', '').strip() == 'No'
        for pid in participants
    )


if 'Publication' not in h:
    raise SystemExit('Events has no Publication column: nothing built.')
if not {'Share publicly?', 'Living?'} <= set(pp):
    raise SystemExit('People is missing publication eligibility columns: nothing built.')

BR={'Hiam':'hiam','Georgeson':'georgeson','Berg':'berg','Rosenow':'rosenow'}
MN=['','January','February','March','April','May','June','July','August','September','October','November','December']
MA={m[:3].lower():i for i,m in enumerate(MN) if m}
pub=[r for r in rows if is_public(r) and r['Month'].isdigit() and r['Day'].isdigit()]
def dstr(r,ref=None): return f"{int(r['Day'])} {MN[int(r['Month'])]}"+(f" {r['Year']}" if (ref is None or r['Year']!=ref['Year']) and r['Year'] else '')
# pair births with baptisms, deaths with burials: each card names the other date
PAIR={'Birth':('Baptism','Baptized','Born'),'Death':('Burial','Buried','Died')}
idx={}
for r in pub: idx.setdefault((r['Event'],tuple(pids(r))),r)
for a,(b,vb,va) in PAIR.items():
    for r in pub:
        if r['Event']!=a: continue
        o=idx.get((b,tuple(pids(r))))
        if o and o is not r:
            r.setdefault('_n',[]).append(f"{vb} {dstr(o,r)}"); o.setdefault('_n',[]).append(f"{va} {dstr(r,o)}")
# engagements written into a marriage's description become their own card and a line on the wedding
extra=[]
for r in pub:
    if r['Event']!='Marriage': continue
    m=re.search(r'\(engaged (\d{1,2}) ([A-Z][a-z]{2})[a-z]*\.?( \d{4})?\)',r['Description'])
    if not m: continue
    d,mo=int(m.group(1)),MA[m.group(2).lower()]; y=(m.group(3) or ' '+r['Year']).strip()
    r.setdefault('_n',[]).append(f"Engaged {d} {MN[mo]}"+(f" {y}" if y!=r['Year'] else ''))
    r['Description']=re.sub(r'\s*\(engaged[^)]*\)','',r['Description'])
    e=dict(r); e.update({'Event':'Engagement','Day':str(d),'Month':str(mo),'Year':y,'Description':'','_n':[f"Married {dstr(r,{'Year':y})}"],'Date precision':'exact'}); extra.append(e)
pub+=extra
# born and died on the same calendar day
bd={}
for r in pub:
    if r['Event'] in('Birth','Death') and len(pids(r))==1: bd.setdefault(pids(r)[0],{})[r['Event']]=r
for p,x in bd.items():
    if len(x)==2 and (x['Birth']['Month'],x['Birth']['Day'])==(x['Death']['Month'],x['Death']['Day']) and x['Birth']['Year'].isdigit() and x['Death']['Year'].isdigit():
        age=int(x['Death']['Year'])-int(x['Birth']['Year']); sx=PEO.get(p,{}).get('Sex','')[:1].upper(); pr={'F':('her','She'),'M':('his','He')}.get(sx,('their','They'))
        if age>0:
            n=str(age)+('th' if 10<=age%100<=20 else {1:'st',2:'nd',3:'rd'}.get(age%10,'th'))
            x['Death'].setdefault('_n',[]).insert(0,f"Died on {pr[0]} {n} birthday"); x['Birth'].setdefault('_n',[]).append(f"{pr[1]} died on this same date in {x['Death']['Year']}")
ABBR={'ste','st','no','nos','mr','mrs','ms','dr','jr','sr','co','rev','capt','col','lt','sgt','pvt','twp','ca','c','b','d','m','bp','bur','a.m','p.m','vol','p','pp','ed','wis','minn','mich','ill','ia','n','s','e','w','gen','maj','gov','prof','ft','mt','wm','geo','chas','jos','thos'}
def first_sentence(t):
    t=t.strip()
    for m in re.finditer(r'[.!?](?=\s|$)',t):
        i=m.start()
        if i<20: continue
        word=re.split(r'[\s(]',t[:i])[-1].lower().strip('"\'')
        nxt=t[m.end():].lstrip()[:1]
        if t[i]=='.' and (word in ABBR or len(word)==1 or (nxt and not (nxt.isupper() or nxt in '"\'(['))): continue
        if i>240: break
        return t[:i+1]
    return t if len(t)<=240 else t[:240].rsplit(' ',1)[0]+'…'
STATES="Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota Ohio Oklahoma Oregon Pennsylvania|Rhode Island|South Carolina|South Dakota Tennessee Texas Utah Vermont Virginia Washington|West Virginia Wisconsin Wyoming|Dakota Territory".replace('|',' ').split(' ')
STATES=[x for x in ["New Hampshire","New Jersey","New Mexico","New York","North Carolina","North Dakota","Rhode Island","South Carolina","South Dakota","West Virginia","Dakota Territory"]]+[x for x in STATES if x not in('New','Hampshire','Jersey','Mexico','York','North','Carolina','Dakota','Rhode','Island','South','West','Territory')]
def place(r):
    """returns (place line, extra note): short place, then state for the US or country elsewhere"""
    raw=r['Place'].strip(); info=PL.get(r['Place ID'],{}); c=info.get('Country today','').strip(); note=''
    m=re.search(r'\((farm [^)]*)\)',raw)
    if m: note='The farm was '+re.sub(r'^farm ','',m.group(1)).replace(' mi ',' miles ')+'.'
    p=re.sub(r'\s*\([^)]*\)','',raw).strip(' ,')
    p=re.split(r'\s+/\s+',p)[0].strip()
    p=p.replace('Twp.','Township').replace('Co.','County').strip(' ,')
    if not p: return '',note
    if c in('United States','USA','United States of America'):
        blob=info.get('Modern name / area','')+' '+raw
        st=next((x for x in STATES if re.search(r'\b'+x+r'\b',blob)),'')
        if st and st.lower() not in p.lower(): p+=', '+st
    elif c and c.lower() not in p.lower(): p+=', '+c
    return p,note
STOP={'born','died','baptized','baptised','buried','married','and','was','were','the','at','in','on','of','née','nee','mrs','mr'}
def tidy(r,pl):
    """returns (place, text): drops a description that only repeats the name and the event"""
    t=first_sentence(re.sub(r'\s*\((?:per|from|source|household roll|note added)[^)]*\)','',r['Description']))
    t=re.sub(r'\s*\([A-Z]+-E\d+\)','',t)
    t=re.sub(r"\s+per (?:the )?researchers' table",'',t)
    # the card already shows the date, and a linked name leads to the parents
    if r['Day'].isdigit() and r['Month'].isdigit():
        mo=MN[int(r['Month'])]; t=re.sub(r',?\s*(?:on )?(?:(?:Sun|Mon|Tues|Wednes|Thurs|Fri|Satur)day )?%d %s[a-z]*\.?(?: %s)?'%(int(r['Day']),mo[:3],r['Year']),'',t)
    if pids(r) and all(p in onwheel for p in pids(r)):
        t=re.sub(r',?\s*\b(?:son|daughter|child) of [^.;()]*?(?=,? (?:was )?(?:born|baptized|buried|died)\b|[.;(]|$)','',t)
    t=re.sub(r'\s+([,.;])',r'\1',t).strip(' ,;')
    m=re.match(r'^(.*?)\b(born|died|baptized|buried|married)\b[,.]?\s*(?:in |at )?(.*)$',t)
    names=set(re.findall(r'\w+',r['Person(s)'].lower())); stems={x[:3] for x in names if len(x)>2}
    if m and len(m.group(1))<70:
        rest=m.group(3).strip(' .()')
        if not rest and not [x for x in re.findall(r'\w+',m.group(1).lower()) if x not in names and x not in STOP and x[:3] not in stems]: return pl,''
        if not pl and re.fullmatch(r"[A-Z][\w'’. -]+(, [A-Z][\w'’. -]+)*",rest) and len(rest)<40: return rest,''
        if pl and rest and rest.lower().replace(',','') in pl.lower().replace(',',''): return pl,''
    left=[x for x in re.findall(r'\w+',t.lower()) if x not in names and x not in STOP and x[:3] not in stems]
    return pl,('' if not left else t)
QL={'baptism':'baptism date','burial':'burial date','baptism (not seen)':'baptism date, record not yet seen','tree-only':'from a family tree, unsourced','about':'approximate date',
    "exact (day from researchers' table)":"day from the genealogists' table",'exact (22 or 24)':'the 22nd or the 24th','after':'this date or later','burial year':'burial year'}
E=[]
for r in pub:
    ids=pids(r)
    names=[n.strip() for n in re.split(r'\s*&\s*',r['Person(s)'])]
    ppl=[[names[i] if i<len(names) else '', ids[i] if i<len(ids) and ids[i] in onwheel else ''] for i in range(max(len(names),1))] if len(names)==len(ids) else [[r['Person(s)'], ids[0] if len(ids)==1 and ids[0] in onwheel else '']]
    pl0,note=place(r); pl,t=tidy(r,pl0)
    if note and t: t=t.rstrip('.')+'. '+note
    e={'m':int(r['Month']),'d':int(r['Day']),'y':int(r['Year']) if r['Year'].isdigit() else None,'e':r['Event'],'p':ppl,'pl':pl,'b':BR.get(r['Grandparent branch'].split(' ')[0],''),'t':t}
    q=QL.get(r['Date precision'].strip().lower(),'')
    if q and not (q.startswith(r['Event'].lower())): e['q']=q
    if r.get('_n'): e['n']=r['_n']
    E.append(e)
U=[]
for r in rows:
    if not is_public(r) or not r['Year'].isdigit() or (r['Month'].isdigit() and r['Day'].isdigit()): continue
    ids=pids(r); names=[n.strip() for n in re.split(r'\s*&\s*',r['Person(s)'])]
    ppl=[[names[i] if i<len(names) else '', ids[i] if i<len(ids) and ids[i] in onwheel else ''] for i in range(max(len(names),1))] if len(names)==len(ids) else [[r['Person(s)'], ids[0] if len(ids)==1 and ids[0] in onwheel else '']]
    pl0,note=place(r); pl,t=tidy(r,pl0)
    U.append({'m':int(r['Month']) if r['Month'].isdigit() else 0,'d':0,'y':int(r['Year']),'e':r['Event'],'p':ppl,'pl':pl,'b':BR.get(r['Grandparent branch'].split(' ')[0],''),'t':t})
print(len(U),'events with a year but no exact day')
ORD={'Birth':0,'Baptism':1,'Engagement':2,'Marriage':3}
E.sort(key=lambda e:(e['m'],e['d'],e['y'] or 0,ORD.get(e['e'],5)))
print(len(E),'events;','with notes',sum(1 for e in E if e.get('n')),'; no text',sum(1 for e in E if not e['t']))
json.dump(E,open('calendar_events.json','w'),ensure_ascii=False)
HTML=r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Family Calendar</title>
<meta name="robots" content="noindex" />
<link rel="icon" href="favicon.ico" sizes="48x48" />
<link rel="icon" href="favicon.svg" type="image/svg+xml" />
<link rel="apple-touch-icon" href="apple-touch-icon.png" />
<meta property="og:type" content="website" />
<meta property="og:title" content="Family Calendar" />
<meta property="og:description" content="An interactive family wheel and migration StoryMap for the Georgeson, Rosenow, Hiam and Berg families." />
<meta property="og:url" content="https://fourfrogs.family/georgeson-hiam/calendar.html" />
<meta property="og:image" content="https://fourfrogs.family/georgeson-hiam/site-preview.png" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="627" />
<meta property="og:image:alt" content="A family fan chart on a sheet of paper, on a purple background scattered with leaves and plus signs" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet" />
<style>
  :root { --ink:#1E2421; --muted:#545E58; --hair:#E2DDD3; --parch:#FAF8F4; --parch2:#F2EEE6; --georgeson:#3B5B8C; --rosenow:#7A3E5C; --hiam:#2E5E4E; --berg:#8C5A2B; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--parch); color:var(--ink); font-family:Inter,system-ui,sans-serif; }
  a { color:inherit; }
  header.top { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; padding:10px 24px; border-bottom:1px solid var(--hair); background:var(--parch); }
  .home { display:inline-flex; align-items:center; gap:4px; padding:6px 10px; border:1px solid var(--hair); border-radius:8px; background:#fff; font:600 12px Inter,sans-serif; text-decoration:none; }
  .badge { font:600 10px/1 Inter,sans-serif; letter-spacing:.14em; text-transform:uppercase; color:#fff; background:var(--ink); padding:5px 8px; border-radius:4px; }
  nav.site-nav { display:inline-flex; align-items:center; gap:4px; padding:4px; height:38px; border:1px solid var(--hair); border-radius:999px; background:var(--parch2); }
  nav.site-nav .site-tab { width:86px; height:28px; display:inline-flex; align-items:center; justify-content:center; border-radius:999px; font:500 12px Inter,sans-serif; color:var(--muted); text-decoration:none; }
  nav.site-nav .site-tab:hover { color:var(--ink); }
  nav.site-nav .site-tab.is-current { color:#fff; background:var(--ink); }
  .bar { display:flex; flex-wrap:wrap; align-items:center; gap:8px 10px; padding:10px 24px 12px; border-bottom:1px solid var(--hair); background:var(--parch); }
  .lab { font:600 10px/1 Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:#6B736E; margin-right:2px; }
  /* Same start as every other page: Home, the branch pills, the section switch in the top right corner. */
  header.top { padding-top:9px; padding-bottom:9px; }
  header.top .lead { display:flex; flex-wrap:wrap; align-items:center; gap:8px 18px; min-width:0; }
  #pills { display:inline-flex; flex-wrap:wrap; align-items:center; gap:6px; }
  .pill { display:inline-flex; align-items:center; gap:6px; padding:6px 12px; border-radius:999px; border:1px solid var(--hair); background:#fff; font:600 12px/16px Inter,sans-serif; color:var(--ink); cursor:pointer; }
  .pill .dot { width:8px; height:8px; border-radius:999px; background:var(--c); }
  .pill.on { background:color-mix(in srgb, var(--c) 12%, white); border-color:var(--c); box-shadow:inset 0 0 0 1px var(--c); }
  .pill.all.on { background:var(--ink); border-color:var(--ink); color:#fff; box-shadow:none; }
  main { display:grid; grid-template-columns:minmax(0,1.25fr) minmax(320px,1fr); gap:24px; padding:22px 24px 40px; max-width:1320px; margin:0 auto; }
  @media (max-width:900px){ main { grid-template-columns:1fr; padding:16px 16px 40px; } }
  @media (max-width:640px){ .pl-long { display:none; } .pill { padding:5px 8px; font-size:11px; gap:4px; flex:1 0 auto; justify-content:center; white-space:nowrap; } .bar { gap:8px; } #pills { display:flex; flex-wrap:nowrap; gap:6px; overflow-x:auto; scrollbar-width:none; max-width:100%; margin-left:0 !important; } #pills::-webkit-scrollbar { display:none; } nav.site-nav { max-width:100%; } nav.site-nav a { padding-left:12px !important; padding-right:12px !important; width:auto !important; flex:1; } }
  .monthhead { display:flex; align-items:center; justify-content:space-between; gap:10px; margin-bottom:12px; }
  .monthhead h1 { margin:0; font:700 30px 'Playfair Display',Georgia,serif; }
  @media (max-width:640px){ header.top, .bar { padding-left:16px; padding-right:16px; } .monthhead { flex-wrap:wrap; } .monthhead h1 { flex:0 0 100%; } .monthhead > div { flex:0 0 100%; justify-content:space-between; } .monthhead .navbtn { min-width:64px; } }
  .navbtn { min-width:44px; height:44px; padding:0 14px; border:1px solid var(--hair); border-radius:10px; background:#fff; font:600 14px Inter,sans-serif; color:var(--ink); cursor:pointer; }
  .navbtn:hover { border-color:var(--ink); }
  .grid { display:grid; grid-template-columns:repeat(7,minmax(0,1fr)); gap:6px; }
  .dow { font:600 11px Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:#6B736E; text-align:center; padding:4px 0; }
  .day { min-height:78px; padding:8px; border:1px solid var(--hair); border-radius:12px; background:#fff; text-align:left; cursor:pointer; font:inherit; color:inherit; display:flex; flex-direction:column; justify-content:space-between; }
  .day:hover { border-color:var(--ink); }
  .day .n { font:700 17px 'Playfair Display',Georgia,serif; }
  .day.empty { background:transparent; border-color:transparent; cursor:default; }
  .day.none .n { color:#6B736E; font-weight:600; }  /* a11y A7.6: 4.9:1, was 2.6:1 */
  .day.today { border-color:var(--ink); }
  .day.today .n::after { content:' today'; font:600 10px Inter,sans-serif; letter-spacing:.06em; text-transform:uppercase; color:var(--muted); }
  .day.sel { border:2px solid var(--ink); box-shadow:0 0 0 5px #E9E5DC; padding:7px; }
  .dots { display:flex; flex-wrap:wrap; align-items:center; gap:3px; }
  .dots i { width:9px; height:9px; border-radius:999px; background:var(--c); display:inline-block; }
  .dots b { font:600 11px Inter,sans-serif; color:var(--muted); margin-left:2px; }
  aside h2 { margin:0 0 14px; font:700 26px 'Playfair Display',Georgia,serif; }
  @media (max-width:640px){ .day { min-height:46px; padding:4px 5px; border-radius:9px; } .day.sel { padding:3px 4px; box-shadow:0 0 0 3px #E9E5DC; } .day .n { font-size:14px; } .day.today .n::after { content:''; } .dots { gap:2px; } .dots i { width:6px; height:6px; } .dots b { font-size:9px; } .grid { gap:4px; } aside h2 { font:600 12px/1 Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:#6B736E; margin:6px 0 10px; } }
  aside .sub { font:400 13px Inter,sans-serif; color:var(--muted); margin-bottom:14px; }
  .ev { border:1px solid var(--hair); border-left:6px solid var(--c); border-radius:14px; background:#fff; padding:14px 16px; margin-bottom:12px; }
  .ev .k { font:600 11px Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:var(--c); }
  .ev .who { margin:6px 0 0; font:700 19px/1.25 'Playfair Display',Georgia,serif; }
  .ev .who a { text-decoration:underline; text-decoration-color:#C9C1B2; text-underline-offset:3px; }
  .ev .who a:hover { text-decoration-color:var(--ink); }
  .ev .where { display:flex; align-items:center; gap:6px; margin-top:8px; font:500 14px/1.3 Inter,sans-serif; color:#3C4540; }
  .ev .where svg { flex:none; color:var(--muted); }
  .ev p { margin:10px 0 0; font:400 14px/1.55 Inter,sans-serif; }
  .ev .bap { margin-top:8px; font:600 12px Inter,sans-serif; color:var(--muted); }
  .ev .bap + .bap { margin-top:3px; }
  .ev .k { display:flex; align-items:center; gap:7px; }
  .ev .k svg { flex:none; }
  .seg { display:inline-flex; padding:3px; border:1px solid var(--hair); border-radius:999px; background:var(--parch2); }
  .segb { border:0; background:none; padding:7px 14px; border-radius:999px; font:600 12px Inter,sans-serif; color:var(--muted); cursor:pointer; }
  .segb.on { background:var(--ink); color:#fff; }
  #years { max-width:860px; margin:0 auto; padding:22px 24px 60px; }
  #years h1 { margin:0 0 4px; font:700 30px 'Playfair Display',Georgia,serif; }
  #years .sub { font:400 13px Inter,sans-serif; color:var(--muted); margin-bottom:12px; }
  /* Year by year: decade bars on top (they stay in view), a compact ledger underneath */
  .ystrip { position:sticky; top:0; z-index:6; display:flex; align-items:flex-end; gap:2px; height:92px; margin:0 -8px 6px; padding:10px 8px 20px; background:var(--parch); border-bottom:1px solid var(--hair); }
  .ystrip .yb { position:relative; flex:1 1 0; min-width:0; height:100%; padding:0; border:0; background:transparent; cursor:pointer; display:flex; align-items:flex-end; }
  .ystrip .yb[disabled] { cursor:default; }
  .ystrip .yb .col { display:flex; flex-direction:column-reverse; width:100%; border-radius:3px 3px 0 0; overflow:hidden; opacity:.8; }
  .ystrip .yb:hover .col, .ystrip .yb.now .col { opacity:1; }
  .ystrip .yb.now::after { content:''; position:absolute; left:0; right:0; bottom:-5px; height:3px; border-radius:2px; background:var(--ink); }
  .ystrip .yb em { position:absolute; left:0; bottom:-18px; font:600 10px/1 Inter,sans-serif; font-style:normal; color:var(--muted); }
  #yrs-list h2.decade { scroll-margin-top:104px; display:flex; align-items:baseline; gap:10px; }
  #yrs-list h2.decade span { font:500 12px Inter,sans-serif; color:var(--muted); letter-spacing:0; }
  .ledger { border:1px solid var(--hair); border-radius:12px; background:#fff; overflow:hidden; }
  .yr + .yr { border-top:1px solid #F0ECE3; }
  .yr > summary { list-style:none; display:grid; grid-template-columns:50px 104px minmax(0,1fr); align-items:baseline; gap:0 10px; padding:4px 14px 4px 10px; border-left:5px solid var(--c); cursor:pointer; }
  .yr > summary::-webkit-details-marker { display:none; }
  .yr > summary:hover, .yr[open] > summary { background:#FAF8F4; }
  .yr .y { font:700 15px/1.3 'Playfair Display',Georgia,serif; font-variant-numeric:tabular-nums; }
  .yr .t { display:inline-flex; align-items:center; gap:6px; font:600 10.5px/1.3 Inter,sans-serif; letter-spacing:.07em; text-transform:uppercase; color:var(--c); }
  .yr .t svg { flex:none; width:14px; height:14px; }
  .yr .w b { font:600 14px/1.3 Inter,sans-serif; }
  .yr .w b a { text-decoration:none; }
  .yr .w b a:hover { text-decoration:underline; text-underline-offset:3px; }
  .yr .w i { font:400 13px/1.4 Inter,sans-serif; font-style:normal; color:var(--muted); margin-left:8px; }
  .yr > .ev { margin:0 12px 12px 15px; }
  .ystrip .yb.merged { flex:4 1 0; }
  .ystrip .yb em { white-space:nowrap; }
  .ylay { display:none; margin-left:14px; vertical-align:middle; }
  @media (min-width:1000px){ .ylay { display:inline-flex; } }
  /* Side by side: one column for each branch */
  #years.lanes-on { max-width:1320px; }
  .lanehead, .lanes { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:10px; }
  .lanehead { position:sticky; top:92px; z-index:5; padding:10px 0 8px; background:var(--parch); }
  .lanehead button, .ystarts button { display:flex; align-items:center; gap:7px; padding:0; border:0; background:transparent; font:600 13px Inter,sans-serif; color:var(--ink); cursor:pointer; text-align:left; }
  /* each column heading is one large button: the branch and the year its events begin */
  .lanehead button, .ystarts button { display:inline-flex; align-items:center; gap:9px; justify-self:start; padding:9px 18px; border:2px solid var(--c); border-radius:999px; background:#fff; font:700 16px Inter,sans-serif; color:var(--ink); }
  .lanehead small { font:600 14px Inter,sans-serif; color:var(--ink); }
  .lanehead button:hover, .ystarts button:hover { background:color-mix(in srgb, var(--c) 10%, white); text-decoration:none; }
  .lanehead + h2.decade { margin-top:8px; padding-top:0; border-top:0; }
  .lanehead button:hover small, .ystarts button:hover { text-decoration:underline; text-underline-offset:3px; }
  .ystarts { display:flex; flex-wrap:wrap; align-items:center; gap:6px 16px; padding:10px 2px 0; font:500 12px Inter,sans-serif; color:var(--muted); }
  .ystarts > span { font:600 11px Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; }
  .ystarts i { width:9px; height:9px; border-radius:999px; background:var(--c); }
  .lanehead i { width:9px; height:9px; border-radius:999px; background:var(--c); }
  #years.lanes-on #yrs-list h2.decade { scroll-margin-top:160px; }
  .lanes { align-items:start; }
  .lanes .ledger.none { border-style:dashed; background:transparent; min-height:38px; }
  .lanes .yr > summary { grid-template-columns:40px minmax(0,1fr); padding:4px 10px 4px 8px; grid-template-columns:40px auto minmax(0,1fr); gap:0 8px; }
  .lanes .yr .t span { display:none; }
  .lanes .yr .w i { display:inline; margin-left:6px; font-size:12px; }
  .lanes .yr > .ev { margin:0 8px 8px 10px; padding:10px 12px; }
  .lanes .yr > .ev .who { font-size:16px; }
  @media (max-width:640px){
    .ystrip .yb.am em { display:none; }
    .yr > summary { grid-template-columns:44px minmax(0,1fr); padding:8px 10px 8px 8px; }
    .yr .t { grid-column:2; }
    .yr .w { grid-column:2; }
    .yr .w i { display:block; margin-left:0; }
    .ystrip { height:78px; gap:1px; }
  }
  .yjump { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:8px; }
  .yjump button { border:1px solid var(--hair); background:#fff; border-radius:999px; padding:6px 12px; font:600 12px Inter,sans-serif; color:var(--ink); cursor:pointer; }
  .yjump button:hover { border-color:var(--ink); }
  .decade { margin:26px 0 10px; padding-top:14px; border-top:1px solid var(--hair); font:700 22px 'Playfair Display',Georgia,serif; scroll-margin-top:12px; }
  .none-msg { border:1px dashed #C9C1B2; border-radius:14px; padding:16px; font:400 14px/1.5 Inter,sans-serif; color:var(--muted); }
  .adddate { max-width:1320px; margin:0 auto; padding:0 24px 44px; font:400 15px/1.5 Inter,sans-serif; color:var(--muted); text-align:center; }
  .adddate a { color:var(--ink); font-weight:600; text-underline-offset:3px; }
  .linkbtn { border:0; background:none; padding:0; font:600 14px Inter,sans-serif; color:var(--ink); text-decoration:underline; cursor:pointer; }
</style>
<style id="site-home-css">
/* One round button at the far right of every header: Home on every page, Discoveries on the home page.
   Same size and same spot everywhere, so the section switch never moves from page to page. Branch pills start at the left edge.
   On a phone: the switch and this button are the first row, the pills the second. (Owner's decision, 2 Dec 2026.) */
.site-home { box-sizing:border-box; flex:none; width:38px; height:38px; display:inline-flex; align-items:center; justify-content:center; border-radius:999px; border:1px solid #DDD6C8; background:#fff; color:#1E2421; text-decoration:none; }
.site-home:hover, .site-home:focus-visible { border-color:#1E2421; outline:none; }
.site-home svg { width:18px; height:18px; display:block; }
@media (max-width: 899px) { nav.site-nav { flex:1 1 auto; min-width:0; max-width:none !important; } nav.site-nav > .site-tab { flex:1 1 auto; width:auto !important; min-width:0; padding:0 !important; font-size:12.5px; } nav.site-nav { gap:2px; } }
header.top { padding-top:9px !important; padding-bottom:9px !important; min-height:57px; } header.top nav.site-nav { margin-left:auto; } header.top .site-home { margin-left:-4px; }
@media (max-width: 899px) { header.top { padding-left:16px !important; padding-right:16px !important; } header.top nav.site-nav { order:-2; margin-left:0; } header.top .site-home { order:-1; } header.top > div:first-child { flex:0 0 100%; } header.top .lead > #pills { flex:1 1 auto; } }
</style>
<style id="site-home-left-css">
/* Home sits at the top left, as a word, on every page; Discoveries is a tab in the switch. (Owner's decision, 2 Dec 2026, late.) */
.site-home { width:auto !important; padding:0 14px 0 11px; gap:7px; font:600 13px/1 Inter,system-ui,sans-serif; }
.site-home::after { content:'Home'; }
.site-home.is-here { background:#1E2421; border-color:#1E2421; color:#fff; cursor:default; }
@media (min-width: 900px) {
  nav.site-nav { right:24px !important; }
  .site-home { position:absolute !important; top:9px; left:24px; right:auto !important; margin-left:0 !important; z-index:45; }
  body > header, .sitebar { padding-left:128px !important; }
  body > header:has(> .site-nav-spacer) { padding-right:494px !important; }
  header > div:has(> #branch-pills) { padding-right:470px !important; }
}
@media (max-width: 899px) {
  /* On a phone Home comes first on every page, with the switch after it, so neither moves from page to page. */
  .site-home { order:-3 !important; margin-left:0 !important; }
  nav.site-nav { order:-2 !important; margin-left:0 !important; }
  :is(header, header div, .sitebar):has(> .site-home) { column-gap:8px !important; }
  nav.site-nav > .site-tab { font-size:11.5px !important; letter-spacing:-.01em; }
}
@media (max-width: 520px) { .site-home { padding:0 !important; width:38px !important; } .site-home::after { content:none; } }
/* The Wheel's and the StoryMap's headers are the same height, so everything under them (the search box) starts at the same spot. */
@media (min-width: 1200px) { body > header.shrink-0 { min-height:58px; } }
@media (max-width: 1199px) { body > header.shrink-0 { min-height:98px; } }
/* Narrow computer windows (900 to 1199 px): on the Calendar and Discoveries the switch keeps the top row, at the same spot as on
   the Wheel and StoryMap, and the branch pills take the row under it, instead of the switch dropping to a second row. */
@media (min-width: 900px) and (max-width: 1199px) { header.top > .lead { order:3; flex:0 0 100%; } header.top > nav.site-nav { order:2; margin-left:auto; } }
/* The home page's bar is one row: there, at the same widths, the pills move to the row under the bar and the switch sits at the right. */
@media (min-width: 900px) and (max-width: 1199px) { .sitebar > .fam { display:none !important; } .sitebar > nav.site-nav { margin-left:auto; flex:none; } .fam-phone { display:flex !important; justify-content:flex-start; flex-wrap:wrap; gap:6px; padding:10px 24px 0 128px; } }
</style>
<script src="pictures-web.js"></script><script src="pictures.js"></script>
<script>try{if(localStorage.getItem("ff-bigger-text")==="1")document.documentElement.classList.add("ff-big")}catch(e){}</script>
<style>.ff-sr-only{position:absolute!important;width:1px!important;height:1px!important;padding:0!important;margin:-1px!important;overflow:hidden!important;clip:rect(0 0 0 0)!important;white-space:nowrap!important;border:0!important}</style>
<link rel="stylesheet" href="brand.css" />
<script src="brand.js" defer></script>
</head>
<body>
<header class="top">
  <div class="lead">
    <span id="pills" role="group" aria-label="Branches"></span>
  </div>
  <nav class="site-nav" aria-label="Sections">
    <a href="wheel.html" class="site-tab">Wheel</a>
    <a href="storymap.html" class="site-tab">StoryMap</a>
    <a href="storymap.html?view=timeline" class="site-tab">Timeline</a>
    <span class="site-tab is-current" aria-current="page">Calendar</span>
    <a href="discoveries.html" class="site-tab">Discoveries</a>
  </nav>
  <a class="site-home" href="index.html" title="Home" aria-label="Home"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/><path d="M10 19.5v-5h4v5"/></svg></a>
</header>
<div class="bar"><span class="seg" role="group" aria-label="View"><button class="segb on" id="v-cal">Day by day</button><button class="segb" id="v-yrs">Year by year</button></span></div>
<section id="years" aria-label="Every dated event, oldest first" hidden>
  <div class="yhead"><h1>Year by year</h1><div class="sub" id="yrs-sub"></div><div id="yrs-jump" class="yjump"></div></div>
  <div id="yrs-list"></div>
</section>
<main id="calmain">
  <section aria-label="Month">
    <div class="monthhead">
      <h1 id="month-title"></h1>
      <div style="display:flex;gap:8px">
        <button class="navbtn" id="prev" aria-label="Previous month">&lsaquo;</button>
        <button class="navbtn" id="today">Today</button>
        <button class="navbtn" id="next" aria-label="Next month">&rsaquo;</button>
      </div>
    </div>
    <div class="grid" id="grid"></div>
  </section>
  <aside aria-live="polite">
    <h2 id="day-title"></h2>
    <div class="sub" id="day-sub"></div>
    <div id="day-list"></div>
  </aside>
</main>
<p class="adddate">Know a family date that is missing? <a href="add-date.html">Add a date</a></p>
<script>
const EVENTS = __EVENTS__;
const UNDATED = __UNDATED__;
const BR = { georgeson:['Georgeson','#3B5B8C'], rosenow:['Rosenow','#7A3E5C'], hiam:['Hiam','#2E5E4E'], berg:['Berg','#8C5A2B'] };
const IC = (d) => `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const ICON = {
  Birth: IC('<path d="M12 21c4 0 7-3 7-7 0-5-4-6-7-11-3 5-7 6-7 11 0 4 3 7 7 7z" transform="rotate(180 12 12)"/><path d="M12 3v3"/>'),
  Baptism: IC('<path d="M12 3c3 4.500 6 7.500 6 11a6 6 0 0 1-12 0c0-3.500 3-6.500 6-11z"/>'),
  Engagement: IC('<circle cx="12" cy="14" r="6"/><path d="M9.500 4h5l1.500 2.500-4 3-4-3z"/>'),
  Marriage: IC('<circle cx="9" cy="13" r="5.500"/><circle cx="15" cy="13" r="5.500"/>'),
  Death: IC('<path d="M12 4v16M7 9h10"/>'),
  Burial: IC('<path d="M7 21V9a5 5 0 0 1 10 0v12M4 21h16"/>'),
  Military: IC('<path d="M12 3l2.600 5.600 6 .700-4.500 4.100 1.300 6L12 16.300 6.600 19.400l1.300-6L3.400 9.300l6-.700z"/>'),
  Voyage: IC('<path d="M3 17l2 3h14l2-3zM12 4v10M12 5l6 7H12M12 7l-4 5h4"/>'),
  Paper: IC('<path d="M7 3h7l4 4v14H7zM14 3v4h4M10 12h5M10 16h5"/>'),
  Land: IC('<path d="M4 20h16M6 20V10l6-5 6 5v10M10 20v-5h4v5"/>'),
  Star: IC('<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>')
};
const ICON_FOR = { Cremation: 'Burial', Emigration: 'Voyage', Immigration: 'Voyage', Naturalization: 'Paper', 'Declaration of intention': 'Paper', Census: 'Paper', Milestone: 'Star', 'Birth and death': 'Birth' };
const iconFor = (t) => ICON[t] || ICON[ICON_FOR[t]] || '';
const MN = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const now = new Date();
const state = { y: now.getFullYear(), m: now.getMonth() + 1, d: now.getDate(), sel: new Set() };
{ const q = /[?&]d=(\d{1,2})-(\d{1,2})/.exec(location.search); if (q && +q[1] >= 1 && +q[1] <= 12 && +q[2] >= 1 && +q[2] <= 31) { state.m = +q[1]; state.d = +q[2]; } }
const esc = (t) => String(t == null ? '' : t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const shown = (e) => !state.sel.size || state.sel.has(e.b) || !e.b;
const onDay = (m, d) => EVENTS.filter((e) => e.m === m && e.d === d && shown(e));
function renderPills() {
  const all = !state.sel.size;
  let h = `<button class="pill all ${all ? 'on' : ''}" aria-pressed="${all}" data-b=""><span>All<span class="pl-long">&nbsp;branches</span></span></button> `;
  Object.keys(BR).forEach((k) => { const on = state.sel.has(k); h += `<button class="pill ${on ? 'on' : ''}" aria-pressed="${on}" style="--c:${BR[k][1]}" data-b="${k}"><span class="dot"></span>${BR[k][0]}</button> `; });
  const box = document.getElementById('pills'); box.innerHTML = h;
  box.querySelectorAll('.pill').forEach((b) => b.addEventListener('click', () => {
    const k = b.dataset.b;
    if (!k) state.sel = new Set();
    else if (!state.sel.size) state.sel = new Set([k]);          // from All: that branch alone
    else { if (state.sel.has(k)) state.sel.delete(k); else state.sel.add(k); if (state.sel.size === Object.keys(BR).length) state.sel = new Set(); }
    render();
  }));
}
function renderGrid() {
  document.getElementById('month-title').textContent = MN[state.m - 1];
  const first = new Date(state.y, state.m - 1, 1).getDay();
  const days = new Date(2024, state.m, 0).getDate();   // a leap year, so 29 February has a square
  let h = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].map((d) => `<div class="dow">${d}</div>`).join('');
  for (let i = 0; i < first; i++) h += '<div class="day empty" aria-hidden="true"></div>';
  for (let d = 1; d <= days; d++) {
    const ev = onDay(state.m, d);
    const isToday = state.m === now.getMonth() + 1 && d === now.getDate();
    const dots = ev.slice(0, 5).map((e) => `<i style="--c:${(BR[e.b] || ['', '#545E58'])[1]}"></i>`).join('') + (ev.length > 5 ? `<b>+${ev.length - 5}</b>` : '');
    h += `<button class="day ${ev.length ? '' : 'none'} ${isToday ? 'today' : ''} ${d === state.d ? 'sel' : ''}" data-d="${d}" aria-label="${d} ${MN[state.m - 1]}, ${ev.length} ${ev.length === 1 ? 'event' : 'events'}"><span class="n">${d}</span><span class="dots">${dots}</span></button>`;
  }
  const g = document.getElementById('grid'); g.innerHTML = h;
  g.querySelectorAll('.day[data-d]').forEach((b) => b.addEventListener('click', () => { state.d = +b.dataset.d; render(); if (window.matchMedia('(max-width:900px)').matches) document.getElementById('day-title').scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }));
}
function relDay(m, d) { var t = new Date(); t.setHours(0, 0, 0, 0); var x = new Date(t.getFullYear(), m - 1, d); if (x < t) x.setFullYear(x.getFullYear() + 1); var n = Math.round((x - t) / 864e5); return n === 1 ? 'tomorrow, ' : (n > 1 && n < 7 ? ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][x.getDay()] + ', ' : ''); }
function nearest(m, d) {
  const key = (e) => ((e.m - m + 12) % 12) * 40 + (e.d - d) + (e.m === m && e.d < d ? 480 : 0);
  return EVENTS.filter(shown).slice().sort((a, b) => key(a) - key(b))[0];
}
function renderDay() {
  const ev = onDay(state.m, state.d);
  document.getElementById('day-title').textContent = `${state.d} ${MN[state.m - 1]}`;
  document.getElementById('day-sub').style.display = 'none';
  const box = document.getElementById('day-list');
  if (!ev.length) {
    const n = nearest(state.m, state.d);
    box.innerHTML = `<div class="none-msg">Nothing is recorded for this day yet.${n ? ` The next date with something on it is ${relDay(n.m, n.d)}<button class="linkbtn" id="jump">${n.d} ${MN[n.m - 1]}</button>.` : ''}</div>`;
    const j = document.getElementById('jump'); if (j) j.addEventListener('click', () => { state.m = n.m; state.d = n.d; render(); });
    return;
  }
  box.innerHTML = ev.map((e) => card(e, false)).join('');
}
function card(e, full) {
    const c = (BR[e.b] || ['', '#545E58'])[1];
    const ago = e.y && !full ? now.getFullYear() - e.y : null;
    const when = full ? [e.d ? e.d : '', e.m ? MN[e.m - 1] : '', e.y].filter(Boolean).join(' ') : e.y;
    const who = e.p.map((p) => p[1] ? `<a href="wheel.html?person=${esc(p[1])}" title="Open on the Wheel">${esc(p[0])}</a>` : esc(p[0])).join(' &amp; ');
    return `<article class="ev" style="--c:${c}"${BR[e.b] ? ` aria-label="${BR[e.b][0]} branch"` : ''}><div class="k">${iconFor(e.e)}<span>${esc(e.e)}${when ? ' &middot; ' + when : ''}${ago !== null ? ' &middot; ' + ago + ' years ago' : ''}${e.q ? ' &middot; ' + esc(e.q) : ''}</span></div><div class="who">${who}</div>${e.pl ? `<div class="where"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s6-5.500 6-10a6 6 0 0 0-12 0c0 4.500 6 10 6 10z"/><circle cx="12" cy="11" r="2"/></svg>${esc(e.pl)}</div>` : ''}${e.t ? `<p>${esc(e.t)}</p>` : ''}${(e.n || []).map((x) => `<div class="bap">${esc(x)}</div>`).join('')}</article>`;
}
// Year by year. A century with fewer than this many events is not split into decades: it is shown as one group,
// and small centuries next to each other are joined ("Before 1700"). Set per family.
const SMALL_CENTURY = 20;
function yearGroups(all) {
  const perC = new Map(); all.forEach((e) => { const c = Math.floor(e.y / 100) * 100; perC.set(c, (perC.get(c) || 0) + 1); });
  const cs = [...perC.keys()].sort((a, b) => a - b), first = cs[0], last = cs[cs.length - 1], groups = [];
  let run = null;
  const close = () => { if (!run) return; const lo = run[0], hi = run[run.length - 1];
    groups.push({ id: 'g' + lo, merged: true, from: lo, to: hi + 100, label: lo === first ? 'Before ' + (hi + 100) : hi === last ? lo + ' and after' : lo === hi ? lo + 's' : lo + ' to ' + (hi + 99), short: lo === first ? 'Before ' + (hi + 100) : String(lo) }); run = null; };
  cs.forEach((c) => {
    if (perC.get(c) < SMALL_CENTURY) { if (run && run[run.length - 1] !== c - 100) close(); (run = run || []).push(c); return; }
    close();
    for (let d = c; d < c + 100; d += 10) groups.push({ id: 'd' + d, from: d, to: d + 10, label: d + 's', short: d % 100 === 0 ? String(d) : '' });
  });
  close();
  groups.forEach((g) => { g.list = all.filter((e) => e.y >= g.from && e.y < g.to); });
  // empty decades at the two ends are dropped; empty ones in the middle stay so the strip keeps its time scale
  while (groups.length && !groups[0].list.length) groups.shift();
  while (groups.length && !groups[groups.length - 1].list.length) groups.pop();
  return groups;
}
function yearRow(e, prev) {
  const c = (BR[e.b] || ['', '#545E58'])[1];
  const who = e.p.map((p) => p[1] ? `<a href="wheel.html?person=${esc(p[1])}" title="Open on the Wheel">${esc(p[0])}</a>` : esc(p[0])).join(' &amp; ');
  return `<details class="yr" style="--c:${c}"><summary><span class="y">${e.y !== prev ? e.y : ''}</span><span class="t">${iconFor(e.e)}<span>${esc(e.e)}</span></span><span class="w"><b>${who}</b>${e.pl ? `<i>${esc(e.pl)}</i>` : ''}</span></summary>${card(e, true)}</details>`;
}
function renderYears() {
  const all = EVENTS.concat(UNDATED).filter((e) => e.y && shown(e)).sort((a, b) => a.y - b.y || a.m - b.m || a.d - b.d);
  const wide = window.matchMedia('(min-width:1000px)').matches, lanes = wide && state.lanes;
  const sub = document.getElementById('yrs-sub');
  sub.innerHTML = (all.length ? `${all.length} dated events, from ${all[0].y} to ${all[all.length - 1].y}, oldest first. Tap a line for the details.` : 'Nothing to show for this choice of branches')
    + `<span class="seg ylay" role="group" aria-label="Layout"><button class="segb ${lanes ? '' : 'on'}" data-lay="list">One list</button><button class="segb ${lanes ? 'on' : ''}" data-lay="lanes">Side by side</button></span>`;
  sub.querySelectorAll('[data-lay]').forEach((b) => b.addEventListener('click', () => { state.lanes = b.dataset.lay === 'lanes'; renderYears(); }));
  document.getElementById('years').classList.toggle('lanes-on', lanes);
  const groups = yearGroups(all), allKeys = Object.keys(BR), keys = allKeys.filter((k) => !state.sel.size || state.sel.has(k));
  // where each branch's own events begin, so a late-starting branch is one tap away and not a long scroll
  const starts = keys.map((k) => { const e = all.find((x) => x.b === k); const g = e && groups.find((gr) => e.y >= gr.from && e.y < gr.to); return e ? [k, e.y, g.id] : null; }).filter(Boolean);
  let h = lanes ? `<div class="lanehead" style="grid-template-columns:repeat(${keys.length}, minmax(0,1fr))">${keys.map((k) => { const st = starts.find((x) => x[0] === k); return `<button type="button" style="--c:${BR[k][1]}" ${st ? `data-go="${st[2]}"` : 'disabled'} title="Go to where the ${BR[k][0]} events begin"><i></i>${BR[k][0]}${st ? `<small>from ${st[1]} &darr;</small>` : ''}</button>`; }).join('')}</div>`
    : (starts.length > 1 ? `<div class="ystarts"><span>Go to the first</span>${starts.map((st) => `<button type="button" style="--c:${BR[st[0]][1]}" data-go="${st[2]}"><i></i>${BR[st[0]][0]} ${st[1]}</button>`).join('')}</div>` : '');
  groups.forEach((g) => {
    if (!g.list.length) return;
    h += `<h2 class="decade" id="${g.id}">${g.label}<span>${g.list.length} ${g.list.length === 1 ? 'event' : 'events'}</span></h2>`;
    if (lanes) {
      // one column for each branch, so the same years can be read across the family
      h += `<div class="lanes" style="grid-template-columns:repeat(${keys.length}, minmax(0,1fr))">` + keys.map((k) => { let prev = null; const mine = g.list.filter((e) => e.b === k);
        return `<div class="ledger${mine.length ? '' : ' none'}">${mine.map((e) => { const r = yearRow(e, prev); prev = e.y; return r; }).join('')}</div>`; }).join('') + '</div>';
      const rest = g.list.filter((e) => !BR[e.b]);
      if (rest.length) { let prev = null; h += '<div class="ledger" style="margin-top:8px">' + rest.map((e) => { const r = yearRow(e, prev); prev = e.y; return r; }).join('') + '</div>'; }
    } else {
      let prev = null;
      h += '<div class="ledger">' + g.list.map((e) => { const r = yearRow(e, prev); prev = e.y; return r; }).join('') + '</div>';
    }
  });
  document.getElementById('yrs-list').innerHTML = h;
  document.querySelectorAll('#yrs-list [data-go]').forEach((b) => b.addEventListener('click', () => document.getElementById(b.dataset.go).scrollIntoView({ behavior: 'smooth', block: 'start' })));
  // the strip: one bar per decade (or per joined group), coloured by branch; tap a bar to go there
  const j = document.getElementById('yrs-jump');
  j.className = 'ystrip';
  if (j.parentElement.id !== 'years') document.getElementById('years').insertBefore(j, document.getElementById('yrs-list'));
  if (!all.length) { j.innerHTML = ''; return; }
  let max = 1; groups.forEach((g) => { if (!g.merged && g.list.length > max) max = g.list.length; });
  j.innerHTML = groups.map((g, n) => {
    const list = g.list;
    const segs = allKeys.map((k) => { const c = list.filter((e) => e.b === k).length; return c ? `<span style="flex:${c};background:${BR[k][1]}"></span>` : ''; }).join('')
      + (list.some((e) => !BR[e.b]) ? `<span style="flex:${list.filter((e) => !BR[e.b]).length};background:#8A918C"></span>` : '');
    const lastOne = n === groups.length - 1;
    return `<button type="button" class="yb${g.merged ? ' merged' : ''}${n && groups[n - 1].merged ? ' am' : ''}" data-g="${g.id}" ${list.length ? '' : 'disabled'} title="${g.label}: ${list.length} ${list.length === 1 ? 'event' : 'events'}" aria-label="${g.label}, ${list.length} events"><span class="col" style="height:${list.length ? Math.max(6, Math.min(100, Math.round(list.length / max * 100))) : 0}%">${segs}</span>${g.short ? `<em${lastOne && g.merged ? ' style="left:auto;right:0"' : ''}>${g.short}</em>` : ''}</button>`;
  }).join('');
  j.querySelectorAll('.yb:not([disabled])').forEach((b) => b.addEventListener('click', () => document.getElementById(b.dataset.g).scrollIntoView({ behavior: 'smooth', block: 'start' })));
  // the bar for the group being read is marked as the page scrolls
  const heads = [...document.querySelectorAll('#yrs-list h2.decade')];
  const spy = () => {
    if (document.getElementById('years').hidden) return;
    const line = j.getBoundingClientRect().bottom + 60; let cur = heads[0];
    heads.forEach((hd) => { if (hd.getBoundingClientRect().top <= line) cur = hd; });
    j.querySelectorAll('.yb').forEach((b) => b.classList.toggle('now', !!cur && b.dataset.g === cur.id));
  };
  if (!window.__yrsSpy) { window.__yrsSpy = true; window.addEventListener('scroll', () => window.__yrsSpyFn && window.__yrsSpyFn(), { passive: true }); window.addEventListener('resize', () => { if (!document.getElementById('years').hidden) renderYears(); }); }
  window.__yrsSpyFn = spy; spy();
}
state.view = /[?&]view=years/.test(location.search) ? 'years' : 'cal';
function render() {
  renderPills();
  const yrs = state.view === 'years';
  document.getElementById('years').hidden = !yrs; document.getElementById('calmain').style.display = yrs ? 'none' : '';
  document.getElementById('v-cal').classList.toggle('on', !yrs); document.getElementById('v-yrs').classList.toggle('on', yrs);
  if (yrs) renderYears(); else { renderGrid(); renderDay(); }
}
document.getElementById('v-cal').addEventListener('click', () => { state.view = 'cal'; render(); });
document.getElementById('v-yrs').addEventListener('click', () => { state.view = 'years'; render(); });
document.getElementById('prev').addEventListener('click', () => { if (state.m === 1) { state.m = 12; state.y--; } else state.m--; state.d = 1; render(); });
document.getElementById('next').addEventListener('click', () => { if (state.m === 12) { state.m = 1; state.y++; } else state.m++; state.d = 1; render(); });
document.getElementById('today').addEventListener('click', () => { state.y = now.getFullYear(); state.m = now.getMonth() + 1; state.d = now.getDate(); render(); });
render();
</script>
</body>
</html>
'''
# Dates the way people say them (date rules, D1 = A, 5 Dec 2026): full month names in every caption.
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from full_month_names import fix as _fm
E = json.loads(_fm(json.dumps(E, ensure_ascii=False))[0]); U = json.loads(_fm(json.dumps(U, ensure_ascii=False))[0])
open('site/calendar.html','w',encoding='utf-8').write(HTML.replace('__EVENTS__',json.dumps(E,ensure_ascii=False,separators=(',',':'))).replace('__UNDATED__',json.dumps(U,ensure_ascii=False,separators=(',',':'))))
import subprocess
open('site/calendar-data.js','w',encoding='utf-8').write('window.FAMILY_EVENTS='+json.dumps(E,ensure_ascii=False,separators=(',',':'))+';\n')
open('/tmp/_c.js','w').write(re.findall(r'<script>(.*?)</script>',open('site/calendar.html').read(),flags=re.S)[-1]); print(subprocess.run(['node','--check','/tmp/_c.js']).returncode)
