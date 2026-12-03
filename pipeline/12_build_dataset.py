"""Build the organised training set from all reviews:
 - one record per point with the verified change interval (year_before -> year_after) or stable window,
 - one row per (point, year1, year2) for every pair of usable years at that point, labelled where the timeline determines it.
Outputs (in hackathon-data/train_dataset_organized/): train_points_organized.geojson, train_pairs.csv, README.md"""
import json, csv, os, re, numpy as np
from collections import Counter, defaultdict
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'; OUT=f'{H}/hackathon-data/train_dataset_organized'
os.makedirs(OUT,exist_ok=True)
meta=json.load(open(f'{C}/meta.json')); DATE={(s,m['year']):m['date'] for s in meta for m in meta[s]['years']}
SCENE_BAD={('derna-libya',2024),('marrakesh-morocco',2026),('agadez-niger',2024),('agadez-niger',2018)}
LOCAL_CLOUD={('aleppo-syria',2021)}
orig=json.load(open(f'{H}/hackathon-data/train_dataset/train_annotations.geojson'))['features']
P={}
for p in json.load(open(f'{C}/clean_points.json')): P[p['id']]=dict(p,source='organizers')
for p in json.load(open(f'{C}/extra_points.json')): P[p['id']]=dict(p,source='team_added')
for fn in ('extra_points3.json','extra_points4.json'):
    for p in json.load(open(f'{C}/{fn}')) if os.path.exists(f'{C}/{fn}') else []: P[p['id']]=dict(p,source='team_added')
# ---------- decisions ----------
D={}
for l in open(f'{H}/pipeline/review_tl/decisions.txt'):
    l=l.strip()
    if not l or l.startswith('#'): continue
    head,*rest=[x.strip() for x in l.split('|')]
    t=head.split(); i=int(t[0]); st=t[1]; d=dict(status=st,events2=[],stop=False,prior=[],note='')
    if st=='fix': d['fix']=(int(t[2]),int(t[3]),t[4])
    if st=='ncwin': d['win']=(int(t[2]),int(t[3]))
    for r in rest:
        m=re.match(r'^(\d{4}) (\d{4}) (\w+)$',r); pm=re.match(r'^prior (\d{4}) (\d{4}) (\w+)$',r)
        if r=='stop': d['stop']=True
        elif pm: d['prior'].append((int(pm[1]),int(pm[2]),pm[3]))
        elif m: d['events2'].append((int(m[1]),int(m[2]),m[3]))
        else: d['note']=r
    D[i]=d
# patches for local cloud test
PATCH={}
for s in meta:
    for tag in ('','_extra','_extra3','_extra4','_missing'):
        try: z=np.load(f'{C}/patches{tag}_{s}.npz')
        except FileNotFoundError: continue
        for n,i in enumerate(z['ids']): PATCH[int(i)]=(z['img'][n],list(z['years']))
def usable_years(p):
    if p['id'] not in PATCH: return []
    img,yrs=PATCH[p['id']]; out=[]
    stds=[float(img[k,:,24:72,24:72].astype(np.float32).mean(0).std()) for k in range(len(yrs))]; med=np.median(stds)
    for k,y in enumerate(yrs):
        if (p['site'],y) in SCENE_BAD: continue
        if (p['site'],y) in LOCAL_CLOUD and stds[k]<0.5*med: continue
        out.append(int(y))
    return out
def site_years(s): return [m['year'] for m in meta[s]['years']]
recs=[]; pairs=[]
for i,p in sorted(P.items()):
    s=p['site']; d=D.get(i,dict(status='ok',events2=[],stop=False,prior=[],note=''))
    U=usable_years(p); cls=p['cls']; status=d['status']
    if p.get('prior'): d=dict(d,prior=d['prior']+[tuple(x)+('unlabeled',) for x in p['prior']])
    if s=='derna-libya' and cls!='no_change' and p['source']=='team_added' and tuple(p['primary'])==(2022,2023): d=dict(d,stop=True)
    rec=dict(point_id=i,source=p['source'],site=s,class_original=p.get('class_orig'),year_original=p.get('year'),
             conflict=p.get('conflict',0),verified_ok=p.get('verified_ok',0))
    w=1.0
    if p['source']=='organizers':
        if p.get('conflict'): w*=0.5
    if status=='u': w*=0.5
    if status=='conv': w*=0.5
    if p.get('verdict')=='unverif': w*=0.7
    use=p['use'] and status!='x'
    events=[]; win=None
    if cls=='no_change':
        if p.get('stable_window'): win=tuple(p['stable_window'])
        elif 'win' in d: win=d['win']
        elif i in (649,668,669,744): win={649:(2019,2021),668:(2021,2026),669:(2021,2026),744:(2019,2024)}[i]
        elif s=='derna-libya': win=(2021,2025) if status=='ok' and i in D else (2021,2022)
        elif s=='aleppo-syria' and p.get('year') and p['source']=='organizers': win=(min(U),int(p['year']))
        elif U: win=(min(U),max(U))
        if p['source']=='team_added' and s!='derna-libya' and 'win' not in d and not p.get('stable_window') and U: win=(min(U),max(U))
        if not U: use=False
    else:
        if 'fix' in d: b,a,c2=d['fix']; cls=c2
        elif p['source']=='team_added': b,a=p['primary']
        else:
            Y=int(p['year']); bef=[y for y in U if y<Y]; aft=[y for y in U if y>=Y]
            if not bef or not aft: use=False; b=a=None
            else: b,a=bef[-1],aft[0]
        if b is not None: events=[(b,a,cls)]+d['events2']
        # Derna team-added changes reviewed 2022->2025 contain the flood in between -> keep as reviewed intervals
    rec.update(**{'class':cls,'review_status':status if status in ('ok','fix','u','x','conv','ncwin') else 'ok','use_for_training':bool(use),'weight':round(w,3),
                  'year_before':events[0][0] if events else None,'year_after':events[0][1] if events else None,
                  'date_before':DATE.get((s,events[0][0])) if events else None,'date_after':DATE.get((s,events[0][1])) if events else None,
                  'stable_from':win[0] if win else None,'stable_to':win[1] if win else None,
                  'second_event':(f"{events[1][2]} {events[1][0]}->{events[1][1]}" if len(events)>1 else None),
                  'flag_definition':'flood mud labelled soil_sealing (organizer convention)' if status=='conv' else None,
                  'usable_years':','.join(map(str,U)),'review_note':d.get('note') or p.get('note') or ''})
    recs.append(rec)
    if not use: continue
    # ---------- all pairs ----------
    for k,y1 in enumerate(U):
        for y2 in U[k+1:]:
            lab=None; how=None; pw=w
            if cls=='no_change':
                if win[0]<=y1 and y2<=win[1]: lab,how='no_change','stable_window'
            else:
                ev=[e for e in events]
                spanned=[e for e in ev if y1<=e[0] and y2>=e[1]]
                partial=[e for e in ev if (y1<e[1] and y2>e[0]) and e not in spanned]
                pri=[q for q in d['prior'] if y1<q[1] and y2>q[0]]
                if partial or pri: continue
                if len(spanned)==1: lab,how=spanned[0][2],'event'
                elif len(spanned)>1: lab,how=spanned[-1][2],'multi_event:'+'+'.join(e[2] for e in spanned); pw*=0.5
                else:
                    first=min([e[0] for e in ev]+[q[0] for q in d['prior']]); last=max(e[1] for e in ev)
                    if y2<=first: lab,how='no_change','before_event'; pw*=0.5
                    elif y1>=last and status in ('ok','fix') and not d['stop'] and not (s=='derna-libya' and last<=2023) and cls in ('destruction','soil_sealing') and len(ev)==1: lab,how='no_change','after_event'; pw*=0.4
            if lab: pairs.append(dict(point_id=i,site=s,year1=y1,year2=y2,adjacent=int(U.index(y2)==U.index(y1)+1),date1=DATE[(s,y1)],date2=DATE[(s,y2)],label=lab,derivation=how,weight=round(pw,3),point_class=cls,source=p['source']))
# ---------- write ----------
geom={}
for k,f in enumerate(orig): geom[k]=f['geometry']
for i,p in P.items():
    if i not in geom: geom[i]={'type':'Point','coordinates':[round(p['lon'],7),round(p['lat'],7)]}
fc={'type':'FeatureCollection','name':'train_points_organized','crs':{'type':'name','properties':{'name':'urn:ogc:def:crs:OGC:1.3:CRS84'}},
    'features':[{'type':'Feature','properties':r,'geometry':geom[r['point_id']]} for r in recs]}
json.dump(fc,open(f'{OUT}/train_points_organized.geojson','w'),ensure_ascii=False)
with open(f'{OUT}/train_pairs.csv','w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(pairs[0].keys())); wr.writeheader(); wr.writerows(pairs)
used=[r for r in recs if r['use_for_training']]
print('points',len(recs),'used',len(used),'rejected',sum(r['review_status']=='x' for r in recs))
print('points by class (used):',Counter(r['class'] for r in used))
print('points by site x class:'); 
for s in meta: print('  ',s,dict(Counter(r['class'] for r in used if r['site']==s)))
print('pairs',len(pairs),Counter(p['label'] for p in pairs)); print('pairs by derivation',Counter(p['derivation'].split(':')[0] for p in pairs))
json.dump(dict(points=len(recs),used=len(used)),open(f'{C}/build_stats.json','w'))
