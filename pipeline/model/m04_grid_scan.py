"""Model-guided search for unlabelled changes: train on all labelled pairs, then score a 20 m grid over every site for every
pair of consecutive usable years. Output: model/grid_preds.parquet (site,row,col,y1,y2,p_construction..p_no_change)."""
import sys, json, numpy as np, pandas as pd, multiprocessing as mp, time
sys.path.insert(0,'/Users/Mitchell Joshua Hong/Downloads/heritage/pipeline/model')
import m02_features as F
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'; M=f'{H}/pipeline/model'
BAD={('derna-libya',2024),('marrakesh-morocco',2026),('agadez-niger',2024),('agadez-niger',2018),('aleppo-syria',2021)}
STEP=40; HALF=48
G={}
def work(args):
    s,y1,y2,cells=args; A1,A2,V1,V2=G['A'][y1],G['A'][y2],G['V'][y1],G['V'][y2]; out=[]
    for r,c in cells:
        sl=(slice(r-HALF,r+HALF),slice(c-HALF,c+HALF))
        if V1[r-8:r+8,c-8:c+8].mean()<0.9 or V2[r-8:r+8,c-8:c+8].mean()<0.9: continue
        img=np.stack([A1[:,sl[0],sl[1]],A2[:,sl[0],sl[1]]]); msk=np.stack([V1[sl],V2[sl]])
        f=F.pair_feats(s,img,msk,[y1,y2],y1,y2); f.update(site=s,row=r,col=c,y1=y1,y2=y2); out.append(f)
    return out
if __name__=='__main__':
    rows=[]; t=time.time()
    for s in F.meta:
        yrs=[m['year'] for m in F.meta[s]['years'] if (s,m['year']) not in BAD]
        G['A']={y:np.load(f'{C}/{s}/{y}.npy') for y in yrs}; G['V']={y:np.load(f'{C}/{s}/{y}_valid.npy') for y in yrs}
        Hh,Ww=G['V'][yrs[0]].shape
        cells=[(r,c) for r in range(HALF,Hh-HALF,STEP) for c in range(HALF,Ww-HALF,STEP) if all(G['V'][y][r,c] for y in yrs)]
        chunks=[cells[i::16] for i in range(16)]
        jobs=[(s,a,b,ch) for a,b in zip(yrs[:-1],yrs[1:]) for ch in chunks]
        with mp.get_context('fork').Pool(8) as pool:
            for o in pool.imap_unordered(work,jobs): rows+=o
        print(s,'cells',len(cells),'pairs',len(yrs)-1,'rows so far',len(rows),f'{time.time()-t:.0f}s',flush=True)
    df=pd.DataFrame(rows); df.to_parquet(f'{M}/grid_features.parquet'); print('features',df.shape)
