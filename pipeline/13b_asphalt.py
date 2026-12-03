"""Round 3b: strict soil-sealing search = new asphalt/concrete. After: grey (low saturation), smooth, and darker+greyer than before;
before: bright bare earth, rubble texture or vegetation. Elongated (road-like) or slab-like blobs."""
import json, numpy as np
from scipy import ndimage as nd
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json'))
exec(open(f'{H}/pipeline/13_targeted.py').read().split('PER=dict')[0].split('def feats')[0])   # taken, SCENE_BAD
for c in json.load(open(f'{C}/extra_candidates3.json')): taken[c['site']].append((c['row']/2,c['col']/2))
def F(s,y):
    a=np.load(f'{C}/{s}/{y}.npy').astype(np.float32)[:,::2,::2]; v=np.load(f'{C}/{s}/{y}_valid.npy')[::2,::2]
    g=a.mean(0); sat=a.max(0)-a.min(0); tex=nd.uniform_filter(np.abs(g-nd.uniform_filter(g,3)),5)
    gn=(g-np.median(g[v]))/(g[v].std()+1e-6); return dict(g=nd.uniform_filter(gn,5),sat=nd.uniform_filter(sat,5),tex=tex/(np.median(tex[v])+1e-6),gr=nd.uniform_filter(a[1]-0.5*(a[0]+a[2]),5),v=v)
PAIRS={'aleppo-syria':[(2017,2019),(2019,2022),(2022,2024)],'derna-libya':[(2022,2025),(2023,2025)],'agadez-niger':[(2019,2022),(2022,2025)],
       'timbuktu-mali':[(2019,2022),(2022,2025)],'marrakesh-morocco':[(2019,2023)]}
out=[]
for s,pairs in PAIRS.items():
    shp=tuple(np.array(meta[s]['shape'])//2+1); near=np.zeros(shp,bool)
    for r,c in taken[s]: near[max(int(r)-35,0):int(r)+35,max(int(c)-35,0):int(c)+35]=True
    chosen=[]
    for y1,y2 in pairs:
        A,B=F(s,y1),F(s,y2); h,w=A['g'].shape; nr=near[:h,:w]
        valid=nd.binary_erosion(A['v']&B['v'],iterations=20)&~nr
        satB=B['sat']<np.percentile(B['sat'][valid],35)
        smoothB=B['tex']<0.9
        darker=(A['g']-B['g'])>0.5
        lessgreen=(A['gr']-B['gr'])>-1
        roughA=A['tex']>1.1
        score=valid*satB*smoothB*(darker|(roughA&(A['g']-B['g']>0)))*lessgreen*((A['g']-B['g'])+0.5*(A['tex']-B['tex']))
        m=nd.binary_opening(score>0.6,iterations=2); lab,n=nd.label(m)
        if n==0: continue
        idx=np.arange(1,n+1); area=nd.sum(m,lab,idx); mean=nd.mean(score,lab,idx); com=nd.center_of_mass(score,lab,idx)
        k=0
        for j in np.argsort(-(mean*np.sqrt(area))):
            if area[j]<40: continue
            r,c=map(int,com[j])
            if any(abs(r-r2)<40 and abs(c-c2)<40 for r2,c2,_,_ in chosen): continue
            chosen.append((r,c,y1,y2)); out.append(dict(site=s,kind='soil_sealing',row=2*r,col=2*c,y1=y1,y2=y2,score=float(mean[j]))); k+=1
            if k>=14: break
        print(s,y1,y2,k)
for i,o in enumerate(out): o['cid']=f'Q{i:03d}'
json.dump(out,open(f'{C}/extra_candidates3b.json','w')); print('total',len(out))
