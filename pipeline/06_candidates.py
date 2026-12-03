"""Find new change candidates (for extra annotation) between chosen image pairs, away from existing training points."""
import json, numpy as np
from scipy import ndimage as nd
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); pts=json.load(open(f'{C}/clean_points.json'))
PAIRS={'agadez-niger':[(2019,2022),(2022,2025)],'derna-libya':[(2022,2023),(2023,2025)],
       'marrakesh-morocco':[(2023,2024),(2019,2022),(2024,2025)],'timbuktu-mali':[(2019,2022),(2022,2025)]}
PER=22
def prep(a,valid):
    a=a.astype(np.float32)
    for b in range(3):
        v=a[b][valid]; a[b]=(a[b]-v.mean())/(v.std()+1e-6)
    return np.stack([nd.gaussian_filter(a[b],1.5) for b in range(3)])
def tol(A,B,r=2):
    best=None
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            d=np.abs(np.roll(A,(dy,dx),axis=(1,2))-B).mean(0); best=d if best is None else np.minimum(best,d)
    return best
out=[]
for site,pairs in PAIRS.items():
    near=np.zeros(tuple(meta[site]['shape']),bool)
    for p in pts:
        if p['site']==site: near[max(p['row']-50,0):p['row']+50,max(p['col']-50,0):p['col']+50]=True
    for y1,y2 in pairs:
        A=np.load(f'{C}/{site}/{y1}.npy'); B=np.load(f'{C}/{site}/{y2}.npy')
        valid=np.load(f'{C}/{site}/{y1}_valid.npy')&np.load(f'{C}/{site}/{y2}_valid.npy'); valid=nd.binary_erosion(valid,iterations=30)
        a=prep(A,valid); b=prep(B,valid)
        s=0.5*(tol(a,b)+tol(b,a))
        ga,gb=a.mean(0),b.mean(0); dark=(ga<np.percentile(ga[valid],10))|(gb<np.percentile(gb[valid],10))
        s[~valid|nd.binary_dilation(dark,iterations=2)|near]=0
        s=nd.gaussian_filter(s,3)
        m=s>np.percentile(s[valid],98.5); m=nd.binary_opening(m,iterations=2)
        lab,n=nd.label(m); idx=np.arange(1,n+1)
        if n==0: continue
        area=nd.sum(m,lab,idx)*0.25; mean=nd.mean(s,lab,idx); com=nd.center_of_mass(s,lab,idx)
        order=np.argsort(-(mean*np.sqrt(area))); chosen=[]
        for k in order:
            if area[k]<40: continue
            r,c=map(int,com[k])
            if any(abs(r-r2)<100 and abs(c-c2)<100 for r2,c2 in chosen): continue
            chosen.append((r,c)); out.append(dict(site=site,y1=y1,y2=y2,row=r,col=c,area=float(area[k]),score=float(mean[k])))
            if len(chosen)>=PER: break
        print(site,y1,y2,'candidates',len(chosen))
for i,o in enumerate(out): o['cid']=f'X{i:03d}'
json.dump(out,open(f'{C}/extra_candidates.json','w')); print('total',len(out))
