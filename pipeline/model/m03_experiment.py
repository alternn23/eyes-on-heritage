"""Experiment harness following the team spec.
PRIMARY (year-free): every usable date pair of a point is scored, top-2 pairs by P(change) are averaged, argmax -> point label.
  M_in  = macro-F1 under 5-fold cell-blocked CV (250 m cells),  M_out = macro-F1 pooled over leave-one-site-out folds,
  S = harmonic mean. Scored on the 776 organizer points with label_original.
Loss: logit-adjusted CE (train with log-prior offset from the class frequencies after sampling, predict without it).
Samplers: plain (all pairs, weight = sample_weight[_strict]) or two-stage (point ~ w/count(class,site), then 1-2 pairs ~ sample_weight).
SECONDARY (year-given): eval_year1->eval_year2 pair only, with a model trained WITHOUT gap features."""
import json, sys, numpy as np, pandas as pd, lightgbm as lgb, time
from sklearn.metrics import f1_score, confusion_matrix
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; O=f'{H}/hackathon-data/train_dataset_organized'; M=f'{H}/pipeline/model'
CL=['construction','destruction','soil_sealing','no_change']; CI={c:i for i,c in enumerate(CL)}; NC=CI['no_change']
FT=pd.read_parquet(f'{M}/pair_features.parquet')
PTS=pd.DataFrame([f['properties'] for f in json.load(open(f'{O}/train_points_organized.geojson'))['features']])
LAB=pd.read_csv(f'{O}/train_pairs.csv'); EV=pd.read_csv(f'{O}/eval_original_776.csv')
LAB=LAB.merge(FT,on=['point_id','year1','year2'],how='inner',suffixes=('','_f'))
for c in ('gap_years_f','season_offset_months_f'):
    if c in LAB: LAB.drop(columns=c,inplace=True)
FEATS=[c for c in FT.columns if c not in ('point_id','year1','year2')]
NOGAP=[c for c in FEATS if c not in ('gap_years','season_offset_months')]
cell_of=dict(zip(PTS.point_id,PTS.cell_id)); site_of=dict(zip(PTS.point_id,PTS.site)); cls_of=dict(zip(PTS.point_id,PTS['class']))
# fixed fold assignment (identical for every variant/seed)
cells=sorted(PTS.cell_id.unique()); rng=np.random.default_rng(12345); perm=rng.permutation(len(cells)); FOLD={c:int(perm[i]%5) for i,c in enumerate(cells)}
PARAMS=dict(objective='multiclass',num_class=4,learning_rate=0.04,num_leaves=15,min_data_in_leaf=30,feature_fraction=0.7,
            bagging_fraction=0.8,bagging_freq=1,lambda_l2=1.0,verbose=-1,num_threads=8)
ROUNDS=400
def two_stage(tr,wcol,pwcol,seed,n_draw=None):
    rng=np.random.default_rng(seed)
    tr=tr[tr[wcol]>0].reset_index(drop=True); idx=tr.groupby('point_id').indices
    pts=PTS[PTS.point_id.isin(idx.keys())]; pts=pts[pts[pwcol]>0]
    cnt=pts.groupby(['class','site']).point_id.transform('count').to_numpy(float)
    pr=pts[pwcol].to_numpy(float)/cnt; pr=pr/pr.sum()
    n_draw=n_draw or 12*len(pts); wv=tr[wcol].to_numpy(float); take=[]
    for pid in rng.choice(pts.point_id.to_numpy(),size=n_draw,p=pr):
        ii=idx[pid]; k=min(len(ii),int(rng.integers(1,3))); w=wv[ii]/wv[ii].sum()
        take.extend(rng.choice(ii,size=k,replace=False,p=w))
    out=tr.iloc[take].copy(); out['_w']=1.0; return out
def fit(tr,feats,wcol,pwcol,sampler,seed):
    D=two_stage(tr,wcol,pwcol,seed) if sampler=='two_stage' else tr[tr[wcol]>0].assign(_w=lambda d:d[wcol])
    y=D.label.map(CI).values; w=D._w.values
    prior=np.array([w[y==k].sum() for k in range(4)])/w.sum()
    init=np.tile(np.log(prior+1e-9),(len(D),1))
    ds=lgb.Dataset(D[feats].values,label=y,weight=w,init_score=init,free_raw_data=True)
    return lgb.train(dict(PARAMS,seed=seed,bagging_seed=seed,feature_fraction_seed=seed),ds,ROUNDS)
def softmax(z): z=z-z.max(1,keepdims=True); e=np.exp(z); return e/e.sum(1,keepdims=True)
def predict_points(bst,feats,pids,topk=2):
    X=FT[FT.point_id.isin(pids)]; pr=softmax(bst.predict(X[feats].values,raw_score=True)) if len(X) else np.zeros((0,4))
    out={}
    for pid,idx in X.groupby('point_id').indices.items():
        p=pr[idx]; order=np.argsort(-(1-p[:,NC]))[:topk]; out[pid]=int(np.argmax(p[order].mean(0)))
    return np.array([out.get(pid,NC) for pid in pids])
def predict_yeargiven(bst,feats,ev):
    X=ev.merge(FT,left_on=['point_id','eval_year1','eval_year2'],right_on=['point_id','year1','year2'],how='left')
    pr=np.full(len(X),NC); ok=X[feats[0]].notna().values
    if ok.any(): pr[ok]=np.argmax(bst.predict(X.loc[ok,feats].values,raw_score=True),1)
    return pr
def run(wcol,sampler,seed,feats=FEATS,yeargiven=False):
    pwcol='weight_strict' if wcol.endswith('strict') else 'weight'
    res={}
    for scheme in ('in','out'):
        y_true=[]; y_pred=[]; per_site={}
        groups=range(5) if scheme=='in' else sorted(PTS.site.unique())
        for g in groups:
            if scheme=='in': test=EV[EV.cell_id.map(FOLD)==g]; tr=LAB[LAB.point_id.map(cell_of).map(FOLD)!=g]
            else: test=EV[EV.site==g]; tr=LAB[LAB.point_id.map(site_of)!=g]
            bst=fit(tr,feats,wcol,pwcol,sampler,seed)
            yp=predict_yeargiven(bst,feats,test) if yeargiven else predict_points(bst,feats,test.point_id.values)
            yt=test.label_original.map(CI).values; y_true+=list(yt); y_pred+=list(yp)
            if scheme=='out': per_site[g]=f1_score(yt,yp,average='macro',labels=range(4),zero_division=0)
        y_true=np.array(y_true); y_pred=np.array(y_pred)
        res[scheme]=dict(macro=f1_score(y_true,y_pred,average='macro',labels=range(4),zero_division=0),
                         per_class=f1_score(y_true,y_pred,average=None,labels=range(4),zero_division=0).round(3).tolist(),
                         cm=confusion_matrix(y_true,y_pred,labels=range(4)).tolist(),per_site=per_site)
    mi,mo=res['in']['macro'],res['out']['macro']; res['S']=2*mi*mo/(mi+mo) if mi+mo>0 else 0.0
    return res
if __name__=='__main__':
    variants=[('sample_weight','plain'),('sample_weight','two_stage'),('sample_weight_strict','plain'),('sample_weight_strict','two_stage')]
    seeds=[0,1,2]; out=[]
    for wcol,samp in variants:
        for s in seeds:
            t=time.time(); r=run(wcol,samp,s)
            out.append(dict(weights=wcol,sampler=samp,seed=s,S=r['S'],M_in=r['in']['macro'],M_out=r['out']['macro'],
                            f1_in=r['in']['per_class'],f1_out=r['out']['per_class'],out_per_site=r['out']['per_site'],cm_in=r['in']['cm'],cm_out=r['out']['cm']))
            print(f"{wcol:22s} {samp:9s} seed{s}  S={r['S']:.3f}  M_in={r['in']['macro']:.3f}  M_out={r['out']['macro']:.3f}  ({time.time()-t:.0f}s)",flush=True)
    # secondary year-given number for the baseline only, model without gap features
    for s in seeds:
        r=run('sample_weight','plain',s,feats=NOGAP,yeargiven=True)
        out.append(dict(weights='sample_weight',sampler='plain',seed=s,metric='year_given_nogap',S=r['S'],M_in=r['in']['macro'],M_out=r['out']['macro'],f1_in=r['in']['per_class'],f1_out=r['out']['per_class']))
        print(f"[secondary year-given, no gap feats] seed{s}  S={r['S']:.3f}  M_in={r['in']['macro']:.3f}  M_out={r['out']['macro']:.3f}",flush=True)
    json.dump(out,open(f'{M}/results_v2.json','w'),indent=1,default=float)
