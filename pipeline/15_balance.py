"""Post-process the organized dataset to remove shortcut signals and match the annotators' convention.
 a) gap_years, season_offset_months, gap_bucket on every pair; sample_weight balances class mix inside each gap bucket
 b) every point gets the same total mass, however many pairs it has (event pairs 60%, its no_change pairs 40%)
 c) site balance inside each class (sqrt-dampened), spatial cell + site columns for blocked / leave-one-site-out CV
 d) 'convention' weights: flood-mud soil_sealing back to 1.0; the 44 dropped organizer points restored at 0.3 with their original label.
    weight_strict keeps the strict-definition variant. eval_original_776.csv = the organizers' points with original labels for scoring."""
import csv, json, math, numpy as np
from collections import Counter, defaultdict
from datetime import date
from pyproj import Transformer
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; O=f'{H}/hackathon-data/train_dataset_organized'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); DATE={(s,m['year']):m['date'] for s in meta for m in meta[s]['years']}
FC=json.load(open(f'{O}/train_points_organized.geojson')); P={f['properties']['point_id']:f for f in FC['features']}
rows=list(csv.DictReader(open(f'{O}/train_pairs.csv')))
for r in rows:
    for k in ('point_id','year1','year2','adjacent'): r[k]=int(r[k])
    r['weight']=float(r['weight'])
CELL=250
def cell(f):
    s=f['properties']['site']; x,y=Transformer.from_crs(4326,meta[s]['crs'],always_xy=True).transform(*f['geometry']['coordinates'][:2])
    return f"{s.split('-')[0]}_{int(x//CELL)}_{int(y//CELL)}"
for f in FC['features']: f['properties']['cell_id']=cell(f)
# ---- d) convention weights ----
for f in FC['features']:
    p=f['properties']; p['weight_strict']=p['weight'] if p['use_for_training'] else 0.0
    if p['review_status']=='conv': p['weight']=round(p['weight']*2,3)          # undo the x0.5
    if p['review_status']=='x' and p['source']=='organizers':
        p['class']=p['class_original']; p['use_for_training']=True; p['weight']=0.3; p['weight_strict']=0.0
        U=[int(y) for y in p['usable_years'].split(',') if y]; Y=int(p['year_original'])
        b=[y for y in U if y<Y]; a=[y for y in U if y>=Y]
        if b and a:
            p['year_before'],p['year_after']=b[-1],a[0]; p['date_before'],p['date_after']=DATE[(p['site'],b[-1])],DATE[(p['site'],a[0])]
            for y1 in b:
                for y2 in a: rows.append(dict(point_id=p['point_id'],site=p['site'],year1=y1,year2=y2,adjacent=int(U.index(y2)==U.index(y1)+1),
                    date1=DATE[(p['site'],y1)],date2=DATE[(p['site'],y2)],label=p['class'],derivation='organizer_label_unverified',weight=0.3,point_class=p['class'],source='organizers'))
        else: p['use_for_training']=False
for r in rows:
    p=P[r['point_id']]['properties']
    if p['review_status']=='conv': r['weight']=round(r['weight']*2,3)
    r['weight_strict']=0.0 if r['derivation']=='organizer_label_unverified' else (r['weight']/2 if p['review_status']=='conv' else r['weight'])
# ---- a) time-gap features ----
for r in rows:
    d1,d2=date.fromisoformat(r['date1']),date.fromisoformat(r['date2'])
    r['gap_years']=round((d2-d1).days/365.25,2)
    m=abs(d2.month-d1.month); r['season_offset_months']=min(m,12-m)
    g=r['gap_years']; r['gap_bucket']='1' if g<1.5 else '2' if g<2.5 else '3' if g<3.5 else '4+'
    r['cell_id']=P[r['point_id']]['properties']['cell_id']
def build(wkey,out):
    # b) equal mass per point
    byp=defaultdict(list)
    for r in rows:
        if r[wkey]>0: byp[r['point_id']].append(r)
    m={}
    for pid,rr in byp.items():
        pw=max(r[wkey] for r in rr); ch=[r for r in rr if r['label']!='no_change']; nc=[r for r in rr if r['label']=='no_change']
        share={'c':0.6,'n':0.4} if ch and nc else {'c':1.0,'n':1.0}
        for grp,key in ((ch,'c'),(nc,'n')):
            tot=sum(r[wkey] for r in grp)
            for r in grp: m[id(r)]=pw*share[key]*r[wkey]/tot
    R=[r for r in rows if id(r) in m]
    # c) site balance inside class (sqrt-dampened, clipped)
    cs=defaultdict(float)
    for r in R: cs[(r['label'],r['site'])]+=m[id(r)]
    for r in R:
        sites=[s for (c,s) in cs if c==r['label']]; mean=sum(cs[(r['label'],s)] for s in sites)/len(sites)
        f=min(3,max(1/3,math.sqrt(mean/cs[(r['label'],r['site'])])))
        if r['derivation']=='organizer_label_unverified': f=min(f,1.0)   # never amplify unverified labels
        m[id(r)]*=f
    # a) class mix identical in every gap bucket
    G=defaultdict(float); B=defaultdict(float); BC=defaultdict(float)
    for r in R: G[r['label']]+=m[id(r)]; B[r['gap_bucket']]+=m[id(r)]; BC[(r['gap_bucket'],r['label'])]+=m[id(r)]
    T=sum(G.values())
    for r in R:
        f=(G[r['label']]/T)*B[r['gap_bucket']]/BC[(r['gap_bucket'],r['label'])]; m[id(r)]*=min(5,max(0.2,f))
    mu=np.mean([m[id(r)] for r in R])
    for r in rows: r[out]=round(m[id(r)]/mu,4) if id(r) in m else 0.0
    return R
R=build('weight','sample_weight'); build('weight_strict','sample_weight_strict')
# ---- checks ----
def mix(key,R):
    M=defaultdict(float)
    for r in R: M[(r['gap_bucket'],r['label'])]+=r[key]
    out={}
    for b in ('1','2','3','4+'):
        t=sum(M[(b,c)] for c in ('construction','destruction','soil_sealing','no_change')) or 1
        out[b]={c[:4]:round(M[(b,c)]/t,2) for c in ('construction','destruction','soil_sealing','no_change')}
    return out
print('class share per gap bucket, raw weight :',mix('weight',rows))
print('class share per gap bucket, sample_weight:',mix('sample_weight',rows))
def gapmean(key):
    return {c:round(sum(r['gap_years']*r[key] for r in rows if r['label']==c)/max(1e-9,sum(r[key] for r in rows if r['label']==c)),2) for c in ('construction','destruction','soil_sealing','no_change')}
print('weighted mean gap per label, raw:',gapmean('weight'),'\n                      sample_weight:',gapmean('sample_weight'))
mass=defaultdict(float)
for r in rows: mass[r['point_id']]+=r['sample_weight']
print('point mass by site (median):',{s:round(float(np.median([v for k,v in mass.items() if P[k]['properties']['site']==s])),2) for s in meta})
cm=defaultdict(float)
for r in rows: cm[(r['label'],r['site'][:5])]+=r['sample_weight']
for c in ('destruction','soil_sealing'): print(c,'mass by site:',{s:round(v) for (cc,s),v in cm.items() if cc==c})
print('class mass:',{c:round(sum(r['sample_weight'] for r in rows if r['label']==c)) for c in ('construction','destruction','soil_sealing','no_change')})
# ---- write ----
cols=['point_id','site','cell_id','year1','year2','date1','date2','adjacent','gap_years','gap_bucket','season_offset_months','label','derivation','point_class','source','weight','weight_strict','sample_weight','sample_weight_strict']
with open(f'{O}/train_pairs.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=cols,extrasaction='ignore'); w.writeheader(); w.writerows(sorted(rows,key=lambda r:(r['site'],r['point_id'],r['year1'],r['year2'])))
json.dump(FC,open(f'{O}/train_points_organized.geojson','w'),ensure_ascii=False)
# ---- evaluation file: original 776 with original labels ----
orig=json.load(open(f'{H}/hackathon-data/train_dataset/train_annotations.geojson'))['features']
with open(f'{O}/eval_original_776.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['point_id','site','cell_id','lon','lat','label_original','year_original','eval_year1','eval_year2','reviewed_class','reviewed_year_before','reviewed_year_after','review_status'])
    for i,f in enumerate(orig):
        p=P[i]['properties']; U=[int(y) for y in p['usable_years'].split(',') if y]; Y=f['properties']['year']; lab=f['properties']['class']
        if lab!='no_change' and Y:
            b=[y for y in U if y<int(Y)]; a=[y for y in U if y>=int(Y)]; e=(b[-1] if b else None, a[0] if a else None)
        else: e=(p['stable_from'] or (U[0] if U else None), p['stable_to'] or (U[-1] if U else None))
        w.writerow([i,p['site'],p['cell_id'],*[round(v,7) for v in f['geometry']['coordinates'][:2]],lab,Y,*e,p['class'],p['year_before'],p['year_after'],p['review_status']])
print('pairs',len(rows),'| eval rows',len(orig),'| cells',len({f['properties']['cell_id'] for f in FC['features']}))
