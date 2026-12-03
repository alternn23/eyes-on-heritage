"""Pair features for every point and every pair of its usable years (year-free scoring needs all pairs).
Images are normalised per site-year (removes sensor/radiometry offsets). Black squares / no-data are masked, never filled.
Output: model/pair_features.parquet  (point_id, year1, year2 + features)."""
import json, numpy as np, pandas as pd
from scipy import ndimage as nd
from datetime import date
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); DATE={(s,m['year']):m['date'] for s in meta for m in meta[s]['years']}
F=json.load(open(f'{H}/hackathon-data/train_dataset_organized/train_points_organized.geojson'))['features']
ST={}
for s in meta:
    for m in meta[s]['years']:
        a=np.load(f'{C}/{s}/{m["year"]}.npy',mmap_mode='r')[:,::8,::8].astype(np.float32); v=np.load(f'{C}/{s}/{m["year"]}_valid.npy',mmap_mode='r')[::8,::8]
        ST[(s,m['year'])]=np.array([[a[b][v].mean(),a[b][v].std()] for b in range(3)],np.float32)
def load_patches():
    PATCH={}
    for s in meta:
        for tag in ('','_extra','_extra3','_extra4','_missing'):
            try: z=np.load(f'{C}/patches{tag}_{s}.npz')
            except FileNotFoundError: continue
            for n,i in enumerate(z['ids']): PATCH[int(i)]=(z['img'][n],z['mask'][n],list(z['years']))
    return PATCH
def norm(img,s,y):
    st=ST[(s,y)]; return (img.astype(np.float32)-st[:,0,None,None])/(st[:,1,None,None]+1e-6)
ANG=None
def img_feats(a,m):
    g=a.mean(0); gy,gx=nd.sobel(g,0),nd.sobel(g,1); mag=np.hypot(gx,gy); ang=(np.arctan2(gy,gx)%np.pi)
    sat=a.max(0)-a.min(0); grn=a[1]-0.5*(a[0]+a[2])
    return dict(g=g,mag=mag,ang=ang,sat=sat,grn=grn,a=a,m=m)
REG={'c8':(40,56),'c16':(32,64),'c24':(24,72)}   # 8x8 m? patch px = 0.5 m: c8=8 m, c16=16 m, c24=24 m windows
def stats(A,B,r0,r1,tag,out):
    sl=(slice(r0,r1),slice(r0,r1)); m=A['m'][sl]&B['m'][sl]
    if m.mean()<0.5:
        return
    def mm(x): return float(x[sl][m].mean())
    for k in ('g','mag','sat','grn'):
        a,b=mm(A[k]),mm(B[k]); out[f'{tag}_{k}_a']=a; out[f'{tag}_{k}_b']=b; out[f'{tag}_{k}_d']=b-a
    for band,nm in enumerate('rgb'): out[f'{tag}_{nm}_d']=float((B['a'][band]-A['a'][band])[sl][m].mean())
    ga,gb=A['g'][sl],B['g'][sl]
    out[f'{tag}_std_a']=float(ga[m].std()); out[f'{tag}_std_b']=float(gb[m].std()); out[f'{tag}_std_d']=out[f'{tag}_std_b']-out[f'{tag}_std_a']
    out[f'{tag}_absd']=float(np.abs(gb-ga)[m].mean())
    best=1e9
    for dy in (-2,0,2):
        for dx in (-2,0,2):
            sh=np.roll(B['g'],(dy,dx),axis=(0,1))[sl]; best=min(best,float(np.abs(sh-ga)[m].mean()))
    out[f'{tag}_tolabsd']=best
    c=np.corrcoef(ga[m],gb[m])[0,1] if ga[m].std()>1e-6 and gb[m].std()>1e-6 else 0.0; out[f'{tag}_corr']=float(c)
    for nm,X in (('dark',A['g']),):
        pass
    out[f'{tag}_dark_a']=float((ga<-1.0)[m].mean()); out[f'{tag}_dark_b']=float((gb<-1.0)[m].mean()); out[f'{tag}_dark_d']=out[f'{tag}_dark_b']-out[f'{tag}_dark_a']
    out[f'{tag}_bright_d']=float((gb>1.0)[m].mean()-(ga>1.0)[m].mean())
    ha=np.histogram(A['ang'][sl][m],8,(0,np.pi),weights=A['mag'][sl][m])[0]; hb=np.histogram(B['ang'][sl][m],8,(0,np.pi),weights=B['mag'][sl][m])[0]
    ha=ha/(ha.sum()+1e-6); hb=hb/(hb.sum()+1e-6); out[f'{tag}_hog_l1']=float(np.abs(ha-hb).sum())
    hA=np.histogram(ga[m],16,(-3,3))[0]; hB=np.histogram(gb[m],16,(-3,3))[0]; out[f'{tag}_hist_int']=float(np.minimum(hA/hA.sum(),hB/hB.sum()).sum())
def pair_feats(s,img,msk,yrs,y1,y2):
    k1,k2=yrs.index(y1),yrs.index(y2)
    A=img_feats(norm(img[k1],s,y1),msk[k1]); B=img_feats(norm(img[k2],s,y2),msk[k2])
    out={}
    for tag,(r0,r1) in REG.items(): stats(A,B,r0,r1,tag,out)
    # change at the point relative to the surrounding ring (local event vs scene-wide illumination change)
    m=A['m']&B['m']; ring=np.ones((96,96),bool); ring[24:72,24:72]=False; ring&=m
    if ring.mean()>0.2 and 'c16_absd' in out:
        rd=float(np.abs(B['g']-A['g'])[ring].mean()); out['ring_absd']=rd; out['c16_absd_rel']=out['c16_absd']/(rd+1e-3)
        out['c16_mag_d_rel']=out['c16_mag_d']-float((B['mag']-A['mag'])[ring].mean())
        out['c16_g_d_rel']=out['c16_g_d']-float((B['g']-A['g'])[ring].mean())
    d1,d2=date.fromisoformat(DATE[(s,y1)]),date.fromisoformat(DATE[(s,y2)])
    out['gap_years']=(d2-d1).days/365.25; mo=abs(d2.month-d1.month); out['season_offset_months']=min(mo,12-mo)
    return out
if __name__=='__main__':
    PATCH=load_patches()
    rows=[]
    for f in F:
        p=f['properties']; i=p['point_id']
        if i not in PATCH: continue
        img,msk,yrs=PATCH[i]; U=[int(y) for y in p['usable_years'].split(',') if y]
        for a in range(len(U)):
            for b in range(a+1,len(U)):
                r=pair_feats(p['site'],img,msk,yrs,U[a],U[b]); r.update(point_id=i,year1=U[a],year2=U[b]); rows.append(r)
    df=pd.DataFrame(rows); df.to_parquet(f'{H}/pipeline/model/pair_features.parquet')
    print(df.shape, 'points',df.point_id.nunique(),'| NaN share',float(df.isna().mean().mean()).__round__(3))
