import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'/Users/Mitchell Joshua Hong/Downloads/heritage/pipeline/model')
import m03_experiment as E
from pyproj import Transformer
from rasterio.transform import Affine
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'; M=f'{H}/pipeline/model'
GF=pd.read_parquet(f'{M}/grid_features.parquet')
P=np.zeros((len(GF),4))
for seed in (0,1,2):
    bst=E.fit(E.LAB,E.FEATS,'sample_weight','weight','plain',seed); P+=E.softmax(bst.predict(GF[E.FEATS].values,raw_score=True))
P/=3
for k,c in enumerate(E.CL): GF['p_'+c]=P[:,k]
GF[['site','row','col','y1','y2']+['p_'+c for c in E.CL]].to_parquet(f'{M}/grid_preds.parquet')
meta=json.load(open(f'{C}/meta.json'))
taken={s:[] for s in meta}
for f in json.load(open(f'{H}/hackathon-data/train_dataset_organized/train_points_organized.geojson'))['features']:
    s=f['properties']['site']; x,y=Transformer.from_crs(4326,meta[s]['crs'],always_xy=True).transform(*f['geometry']['coordinates'][:2])
    c,r=~Affine(*meta[s]['transform'])*(x,y); taken[s].append((r,c))
for fn in ('extra_candidates.json','extra_candidates2.json','extra_candidates3.json','extra_candidates3b.json'):
    for c in json.load(open(f'{C}/{fn}')): taken[c['site']].append((c['row'],c['col']))
QUOTA={'construction':30,'destruction':25,'soil_sealing':25}
out=[]
for s in meta:
    T=np.array(taken[s]); D=GF[GF.site==s].copy()
    d=np.min(np.hypot(D.row.values[:,None]-T[None,:,0],D.col.values[:,None]-T[None,:,1]),1); D=D[d>40]
    chosen=[]
    for c,q in QUOTA.items():
        Dc=D[(D['p_'+c]>0.5)].sort_values('p_'+c,ascending=False); k=0
        for _,r in Dc.iterrows():
            if any(abs(r.row-r2)<60 and abs(r.col-c2)<60 for r2,c2 in chosen): continue
            chosen.append((r.row,r.col)); out.append(dict(site=s,kind=c,row=int(r.row),col=int(r.col),y1=int(r.y1),y2=int(r.y2),score=float(r['p_'+c]))); k+=1
            if k>=q: break
        print(s,c,k,'(candidates above 0.5:',len(Dc),')')
for i,o in enumerate(out): o['cid']=f'G{i:03d}'
json.dump(out,open(f'{C}/extra_candidates4.json','w')); print('total',len(out))
