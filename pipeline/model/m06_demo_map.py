import sys, json, glob, numpy as np, pandas as pd, rasterio
sys.path.insert(0,'/Users/Mitchell Joshua Hong/Downloads/heritage/pipeline/model'); import m03_experiment as E
from rasterio.transform import Affine
from PIL import Image, ImageDraw
site,y1,y2,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
GF=pd.read_parquet(f'{H}/pipeline/model/grid_features.parquet'); GF=GF[(GF.site==site)&(GF.y1==y1)&(GF.y2==y2)].reset_index(drop=True)
tr=E.LAB[E.LAB.point_id.map(E.site_of)!=site]; P=0
for s in (0,1,2): P=P+E.softmax(E.fit(tr,E.FEATS,'sample_weight','weight','plain',s).predict(GF[E.FEATS].values,raw_score=True))/3
GF['pc']=1-P[:,3]; GF['cls']=P[:,:3].argmax(1)
rc=GF[['row','col']].values; flag=GF.pc.values>=0.88
Wp,Hp=1000,700   # window in px (0.5 m) = 500 x 350 m
best=None
for r0 in range(0,int(rc[:,0].max())-Hp,100):
    for c0 in range(0,int(rc[:,1].max())-Wp,100):
        sel=(rc[:,0]>=r0)&(rc[:,0]<r0+Hp)&(rc[:,1]>=c0)&(rc[:,1]<c0+Wp)
        if sel.sum()<300: continue
        sc=(flag&sel&(GF.cls.values==0)).sum()-0.5*(flag&sel&(GF.cls.values!=0)).sum()
        if best is None or sc>best[0]: best=(sc,r0,c0)
_,r0,c0=best; sel=(rc[:,0]>=r0)&(rc[:,0]<r0+Hp)&(rc[:,1]>=c0)&(rc[:,1]<c0+Wp)
def img(y): return Image.fromarray(np.ascontiguousarray(np.load(f'{C}/{site}/{y}.npy',mmap_mode='r')[:,r0:r0+Hp,c0:c0+Wp].transpose(1,2,0)))
S=(840,int(840*Hp/Wp)); k=S[0]/Wp
A=img(y1).resize(S,Image.LANCZOS); B=img(y2).resize(S,Image.LANCZOS); d=ImageDraw.Draw(B)
COL=[(194,102,45),(122,46,92),(224,179,65)]
for (r,c),f_,cl in zip(rc[sel],flag[sel],GF.cls.values[sel]):
    if not f_: continue
    x,y=(c-c0)*k,(r-r0)*k; h=20*k; d.rectangle([x-h,y-h,x+h,y+h],outline=COL[cl],width=4)
A.save(f'{out}_before_{y1}.jpg',quality=90); B.save(f'{out}_after_{y2}.jpg',quality=90)
print(site,y1,y2,'window r0,c0',r0,c0,'cells',int(sel.sum()),'flagged',int((flag&sel).sum()),'by class',np.bincount(GF.cls.values[flag&sel],minlength=3))
sh=Image.new('RGB',(1690,S[1]),'white'); sh.paste(A,(0,0)); sh.paste(B,(850,0)); sh.resize((1200,int(S[1]*1200/1690))).save(f'/tmp/{site}.jpg')
