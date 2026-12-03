"""For every point (organizers + extra) and every consecutive pair of usable years, compute a local change score
at the point (12 m window), and a per-point list of usable years. Output: cache/timeline.json"""
import json, numpy as np
from scipy import ndimage as nd
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json'))
BAD={('derna-libya',2024),('marrakesh-morocco',2026),('agadez-niger',2024)}
# per site-year normalisation stats
ST={}
for s in meta:
    for m in meta[s]['years']:
        a=np.load(f'{C}/{s}/{m["year"]}.npy',mmap_mode='r')[:,::8,::8].astype(np.float32); v=np.load(f'{C}/{s}/{m["year"]}_valid.npy',mmap_mode='r')[::8,::8]
        ST[(s,m['year'])]=[(float(a[b][v].mean()),float(a[b][v].std())) for b in range(3)]
pts={}
for p in json.load(open(f'{C}/clean_points.json')): pts[p['id']]=dict(p,source='organizers')
for p in json.load(open(f'{C}/extra_points.json')): pts[p['id']]=dict(p,source='extra')
out={}
for s in meta:
    for tag in ('','_extra'):
        try: z=np.load(f'{C}/patches{tag}_{s}.npz')
        except FileNotFoundError: continue
        img,msk,ids,yrs=z['img'],z['mask'],z['ids'],list(z['years'])
        for n,i in enumerate(ids):
            P=img[n].astype(np.float32)          # Y x 3 x 96 x 96
            for k,y in enumerate(yrs):
                for b in range(3): P[k,b]=(P[k,b]-ST[(s,y)][b][0])/(ST[(s,y)][b][1]+1e-6)
            c=P[:,:,36:60,36:60]; M=msk[n][:,36:60,36:60]
            usable=[]
            for k,y in enumerate(yrs):
                ok=(s,y) not in BAD and M[k].mean()>0.8 and float(img[n][k,:,24:72,24:72].astype(np.float32).mean(0).std())>=0.5*np.median([img[n][j,:,24:72,24:72].astype(np.float32).mean(0).std() for j in range(len(yrs))])
                usable.append(ok)
            uy=[y for y,u in zip(yrs,usable) if u]
            sc=[]
            for a_,b_ in zip(uy[:-1],uy[1:]):
                ka,kb=yrs.index(a_),yrs.index(b_)
                A=nd.gaussian_filter(c[ka],(0,1,1)); B=nd.gaussian_filter(c[kb],(0,1,1))
                best=min(float(np.abs(np.roll(A,(dy,dx),axis=(1,2))-B)[:,3:-3,3:-3].mean()) for dy in (-2,0,2) for dx in (-2,0,2))
                sc.append(round(best,3))
            out[int(i)]=dict(years=[int(y) for y in yrs],usable=[int(y) for y in uy],intervals=[[int(a_),int(b_)] for a_,b_ in zip(uy[:-1],uy[1:])],scores=sc)
json.dump(out,open(f'{C}/timeline.json','w'))
print(len(out),'points with timelines; missing:',[i for i in pts if i not in out and pts[i]['use']][:10])
