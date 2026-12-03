"""Round 2: wider candidate search (more pairs, more candidates, sea masked), away from all points already labelled or reviewed."""
import json, numpy as np
from scipy import ndimage as nd
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json'))
done=[(p['site'],p['row'],p['col']) for p in json.load(open(f'{C}/clean_points.json'))]
done+=[(c['site'],c['row'],c['col']) for c in json.load(open(f'{C}/extra_candidates.json'))]
PAIRS={'derna-libya':[(2022,2025),(2021,2022),(2023,2025)],
       'agadez-niger':[(2018,2020),(2020,2023),(2023,2025),(2021,2022)],
       'timbuktu-mali':[(2019,2021),(2021,2023),(2023,2025)],
       'marrakesh-morocco':[(2019,2021),(2021,2023),(2023,2025)]}
PER={'derna-libya':40,'agadez-niger':30,'timbuktu-mali':30,'marrakesh-morocco':20}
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
def sea_mask(site):
    a=np.load(f'{C}/{site}/{meta[site]["years"][0]["year"]}.npy').astype(np.float32)
    r,g,b=a; tex=nd.uniform_filter(np.abs(nd.sobel(a.mean(0),0))+np.abs(nd.sobel(a.mean(0),1)),15)
    w=(b>r+3)&(g>r)&(a.mean(0)<140)
    w=nd.binary_opening(w,iterations=3); lab,n=nd.label(w)
    if n==0: return np.zeros(w.shape,bool)
    sz=nd.sum(w,lab,range(1,n+1)); keep=np.isin(lab,1+np.where(sz>200000)[0])
    return nd.binary_dilation(keep,iterations=60)
out=[]
for site,pairs in PAIRS.items():
    shp=tuple(meta[site]['shape']); near=np.zeros(shp,bool)
    for s,r,c in done:
        if s==site: near[max(r-50,0):r+50,max(c-50,0):c+50]=True
    sea=sea_mask(site) if site=='derna-libya' else np.zeros(shp,bool)
    if sea.any(): print(site,'sea masked',round(float(sea.mean()),3))
    chosen_all=[]
    for y1,y2 in pairs:
        A=np.load(f'{C}/{site}/{y1}.npy'); B=np.load(f'{C}/{site}/{y2}.npy')
        valid=np.load(f'{C}/{site}/{y1}_valid.npy')&np.load(f'{C}/{site}/{y2}_valid.npy'); valid=nd.binary_erosion(valid,iterations=30)&~sea
        a=prep(A,valid); b=prep(B,valid); s=0.5*(tol(a,b)+tol(b,a))
        ga,gb=a.mean(0),b.mean(0); dark=(ga<np.percentile(ga[valid],10))|(gb<np.percentile(gb[valid],10))
        s[~valid|nd.binary_dilation(dark,iterations=2)|near]=0; s=nd.gaussian_filter(s,3)
        m=nd.binary_opening(s>np.percentile(s[valid],97.5),iterations=2)
        lab,n=nd.label(m); idx=np.arange(1,n+1)
        if n==0: continue
        area=nd.sum(m,lab,idx)*0.25; mean=nd.mean(s,lab,idx); com=nd.center_of_mass(s,lab,idx)
        k_ok=0
        for k in np.argsort(-(mean*np.sqrt(area))):
            if area[k]<30: continue
            r,c=map(int,com[k])
            if any(abs(r-r2)<80 and abs(c-c2)<80 for r2,c2 in chosen_all): continue
            chosen_all.append((r,c)); out.append(dict(site=site,y1=y1,y2=y2,row=r,col=c,area=float(area[k]),score=float(mean[k]))); k_ok+=1
            if k_ok>=PER[site]: break
        print(site,y1,y2,k_ok)
for i,o in enumerate(out): o['cid']=f'Y{i:03d}'
json.dump(out,open(f'{C}/extra_candidates2.json','w')); print('total',len(out))
