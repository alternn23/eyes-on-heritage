"""Round-3 labels -> training points (with optional '| prior a b' flood interval and stable windows for no_change)."""
import json, re
from pyproj import Transformer
from rasterio.transform import Affine
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); cand={c['cid']:c for f in ('extra_candidates4.json','extra_candidates4b.json') for c in json.load(open(f'{C}/'+f))}
rows=[]; seen=set()
import itertools
for l in itertools.chain(open(f'{H}/pipeline/review_extra/labels4.txt'),open(f'{H}/pipeline/review_extra/labels4b.txt')):
    if l.startswith('#') or not l.strip(): continue
    main,*rest=[x.strip() for x in l.split('|')]
    cid,cls,y1,y2,conf,note=main.split(None,5); assert cid not in seen,cid; seen.add(cid)
    c=cand[cid]; m=meta[c['site']]
    x,y=Affine(*m['transform'])*(c['col']+0.5,c['row']+0.5); lon,lat=Transformer.from_crs(m['crs'],4326,always_xy=True).transform(x,y)
    prior=[tuple(map(int,re.findall(r'\d{4}',r))) for r in rest if r.startswith('prior')]
    rows.append(dict(id=(40000 if cid[0]=='G' else 41000)+int(cid[1:]),cid=cid,site=c['site'],row=c['row'],col=c['col'],x=x,y=y,lon=lon,lat=lat,cls=cls,class_orig=None,year=int(y2),
        weight={'high':1.0,'medium':0.8}[conf],use=True,verdict='extra',note=note.strip(),primary=(int(y1),int(y2)),pairs=[(int(y1),int(y2))],conflict=0,verified_ok=0,
        confidence=conf,prior=prior,stable_window=(int(y1),int(y2)) if cls=='no_change' else None))
json.dump(rows,open(f'{C}/extra_points4.json','w'))
from collections import Counter
print(len(rows),Counter(r['cls'] for r in rows)); print(Counter((r['site'],r['cls']) for r in rows))
