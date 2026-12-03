"""Round 3: targeted candidate search for the rare classes (soil_sealing, destruction) at all 5 sites, every consecutive usable year pair.
Soil sealing cue : after = grey, smooth (low texture, low saturation); before = greener / browner or more textured.
Destruction cue  : edges and cast shadows disappear (built structure -> flat ground)."""
import json, numpy as np
from scipy import ndimage as nd
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json'))
SCENE_BAD={('derna-libya',2024),('marrakesh-morocco',2026),('agadez-niger',2024),('agadez-niger',2018),('aleppo-syria',2021)}
fc=json.load(open(f'{H}/hackathon-data/train_dataset_organized/train_points_organized.geojson'))['features']
from pyproj import Transformer
from rasterio.transform import Affine
taken={s:[] for s in meta}
for f in fc:
    s=f['properties']['site']; m=meta[s]; x,y=Transformer.from_crs(4326,m['crs'],always_xy=True).transform(*f['geometry']['coordinates'][:2])
    c,r=~Affine(*m['transform'])*(x,y); taken[s].append((r/2,c/2))
for c in json.load(open(f'{C}/extra_candidates.json'))+json.load(open(f'{C}/extra_candidates2.json')): taken[c['site']].append((c['row']/2,c['col']/2))
def feats(s,y):
    a=np.load(f'{C}/{s}/{y}.npy').astype(np.float32)[:,::2,::2]; v=np.load(f'{C}/{s}/{y}_valid.npy')[::2,::2]
    for b in range(3): a[b]=(a[b]-a[b][v].mean())/(a[b][v].std()+1e-6)
    g=a.mean(0); R,G,B=a
    sat=np.std(a,0); tex=nd.uniform_filter(np.abs(g-nd.uniform_filter(g,3)),5)
    edge=nd.uniform_filter(np.hypot(nd.sobel(g,0),nd.sobel(g,1)),7)
    dark=nd.uniform_filter((g<np.percentile(g[v],12)).astype(np.float32),7)
    green=nd.uniform_filter(G-0.5*(R+B),5)
    return dict(g=nd.uniform_filter(g,5),sat=nd.uniform_filter(sat,5),tex=tex,edge=edge,dark=dark,green=green,v=v)
def sea(s,shape):
    if s!='derna-libya': return np.zeros(shape,bool)
    a=np.load(f'{C}/{s}/2021.npy').astype(np.float32)[:,::2,::2]; r,g,b=a
    w=nd.binary_opening((b>r+3)&(g>r)&(a.mean(0)<140),iterations=2); lab,n=nd.label(w)
    sz=nd.sum(w,lab,range(1,n+1)); return nd.binary_dilation(np.isin(lab,1+np.where(sz>50000)[0]),iterations=30)
PER=dict(soil_sealing=36,destruction=36)
out=[]
for s in meta:
    yrs=[m['year'] for m in meta[s]['years'] if (s,m['year']) not in SCENE_BAD]
    F={y:feats(s,y) for y in yrs}; shp=F[yrs[0]]['g'].shape; SEA=sea(s,shp)
    near=np.zeros(shp,bool)
    for r,c in taken[s]: near[max(int(r)-40,0):int(r)+40,max(int(c)-40,0):int(c)+40]=True
    cand={'soil_sealing':[],'destruction':[]}
    for y1,y2 in zip(yrs[:-1],yrs[1:]):
        A,B=F[y1],F[y2]; valid=nd.binary_erosion(A['v']&B['v'],iterations=20)&~SEA&~near
        dg=np.abs(B['g']-A['g'])
        ss=(dg>0.6)*(np.clip(A['tex']-B['tex'],0,None)/0.2+np.clip(A['sat']-B['sat'],0,None)/0.15+np.clip(A['green']-B['green'],0,None)/0.15)*(B['tex']<np.percentile(B['tex'][valid],45))*(B['sat']<np.percentile(B['sat'][valid],55))
        de=(np.clip(A['edge']-B['edge'],0,None)/0.4+np.clip(A['dark']-B['dark'],0,None)/0.15)*(B['edge']<np.percentile(B['edge'][valid],50))*(A['edge']>np.percentile(A['edge'][valid],50))
        for k,sc in (('soil_sealing',ss),('destruction',de)):
            sc=nd.gaussian_filter(sc*valid,2)
            pk=(sc==nd.maximum_filter(sc,40))&(sc>0)
            r,c=np.nonzero(pk); vals=sc[r,c]
            for j in np.argsort(-vals)[:60]: cand[k].append((float(vals[j]),int(r[j]),int(c[j]),y1,y2))
    for k,L in cand.items():
        L.sort(key=lambda t:-t[0]); chosen=[]
        # rank within pair to spread over years
        for v,r,c,y1,y2 in L:
            if any(abs(r-r2)<40 and abs(c-c2)<40 for _,r2,c2,_,_ in chosen): continue
            chosen.append((v,r,c,y1,y2))
            if len(chosen)>=PER[k]: break
        for v,r,c,y1,y2 in chosen: out.append(dict(site=s,kind=k,row=2*r,col=2*c,y1=y1,y2=y2,score=v))
        print(s,k,len(chosen),dict(zip(*np.unique([f'{x[3]}-{x[4]}' for x in chosen],return_counts=True))))
for i,o in enumerate(out): o['cid']=f'Z{i:03d}'
json.dump(out,open(f'{C}/extra_candidates3.json','w')); print('total',len(out))
