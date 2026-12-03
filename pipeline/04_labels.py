"""Clean the 776 training labels using the visual review and choose before/after image pairs per point.
Output: cache/clean_points.json  (one row per point, with class, weight, flags and allowed image pairs)."""
import json, re, numpy as np
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); pts=json.load(open(f'{C}/points.json'))
# ---- review verdicts ----
V={}
for l in open(f'{H}/pipeline/review/verdicts.txt'):
    if l.startswith('#') or not l.strip(): continue
    p=l.split(None,3); V[int(p[0])]=(p[1],p[2],p[3].strip() if len(p)>3 else '')
# ---- images unusable as a whole (cloud / haze), from the review ----
BAD={('derna-libya',2024),('marrakesh-morocco',2026),('agadez-niger',2024)}
STD={}
def pstd(site,y,p):
    k=(site,y,p['id'])
    if k not in STD:
        a=np.load(f'{C}/{site}/{y}.npy',mmap_mode='r'); r,c=p['row'],p['col']
        STD[k]=float(np.asarray(a[:,max(r-40,0):r+40,max(c-40,0):c+40]).astype(np.float32).mean(0).std())
    return STD[k]
def usable(site,y,p,allow_bad=False):
    if (site,y) in BAD and not allow_bad: return False
    v=np.load(f'{C}/{site}/{y}_valid.npy',mmap_mode='r'); r,c=p['row'],p['col']
    if np.asarray(v[max(r-20,0):r+20,max(c-20,0):c+20]).mean()<=0.7: return False
    yrs=[m['year'] for m in meta[site]['years']]
    med=np.median([pstd(site,z,p) for z in yrs])
    return pstd(site,y,p)>=0.5*med          # much flatter than usual for this spot = cloud/haze
CORR_CLASS={49:'construction',125:'construction',418:'destruction'}
CORR_YEAR={443:2023,387:2023,418:2023}
# stable windows for no_change points: (first,last) years over which nothing changed
def nc_window(p,yrs):
    s,y=p['site'],p['year']
    if p['id'] in WIN: return WIN[p['id']]
    if s=='derna-libya' and y: return (yrs[0],int(y))          # Derna: checked only up to its year (flood after)
    if s=='aleppo-syria' and y: return (yrs[0],int(y))
    return (yrs[0],yrs[-1])                                     # whole series
WIN={649:(2019,2021),668:(2021,2026),669:(2021,2026),744:(2019,2024)}
rows=[]; stats={}
for p in pts:
    yrs=[m['year'] for m in meta[p['site']]['years']]; i=p['id']
    verdict,vcls,note=V.get(i,('ok','-',''))
    cls=CORR_CLASS.get(i,p['class']); year=CORR_YEAR.get(i,p['year'])
    w=1.0; use=True
    if verdict=='doubt': w=0.25
    if verdict=='unverif': w=0.7
    if verdict=='laterchange' and i not in WIN and p['site']!='derna-libya': use=False
    if i==716: use=False
    if p['conflict'] and verdict not in ('wrongclass','yearfix'): w*=0.5
    if p['best_accuracy']<60: w*=0.5
    if p.get('verified_ok'): w=max(w,1.0) if verdict=='ok' else w
    good=[y for y in yrs if usable(p['site'],y,p)]
    pairs=[]
    if cls=='no_change':
        a,b=nc_window(p,yrs); win=[y for y in good if a<=y<=b]
        pairs=[(x,z) for k,x in enumerate(win) for z in win[k+1:]]
        primary=(win[0],win[-1]) if len(win)>=2 else None
    else:
        Y=int(year)
        after=[y for y in good if y>=Y]; before=[y for y in good if y<Y]
        if not after: after=[y for y in yrs if y>=Y and usable(p['site'],y,p,allow_bad=True)]
        if after and before:
            primary=(before[-1],after[0])
            pairs=[(x,z) for x in before[-2:] for z in after[:2]]   # nearest two on each side
        else: primary=None
    if primary is None: use=False
    rows.append(dict(id=i,site=p['site'],row=p['row'],col=p['col'],x=p['x'],y=p['y'],class_orig=p['class'],cls=cls,year=year,
                     weight=round(w,3),use=use,verdict=verdict,note=note,primary=primary,pairs=pairs,conflict=p['conflict'],verified_ok=p['verified_ok']))
json.dump(rows,open(f'{C}/clean_points.json','w'))
from collections import Counter
print('usable points',sum(r['use'] for r in rows),'of',len(rows))
print('class (used):',Counter(r['cls'] for r in rows if r['use']))
print('weight<1:',sum(1 for r in rows if r['use'] and r['weight']<1),'| relabelled:',sum(r['cls']!=r['class_orig'] for r in rows))
print('pairs per point: median',np.median([len(r['pairs']) for r in rows if r['use']]),'total',sum(len(r['pairs']) for r in rows if r['use']))
print('dropped:',[(r['id'],r['site'][:5],r['cls'],r['verdict']) for r in rows if not r['use']])
