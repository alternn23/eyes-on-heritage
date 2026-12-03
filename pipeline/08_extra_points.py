"""Turn the visually confirmed extra candidates into training points (same format as clean_points.json)."""
import json
from pyproj import Transformer
from rasterio.transform import Affine
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); cand={c['cid']:c for f in ('extra_candidates.json','extra_candidates2.json') for c in json.load(open(f'{C}/'+f))}
rows=[]
import itertools
for l in itertools.chain(open(f'{H}/pipeline/review_extra/labels.txt'),open(f'{H}/pipeline/review_extra/labels2.txt')):
    if l.startswith('#') or not l.strip(): continue
    cid,cls,y1,y2,conf,note=l.split(None,5); c=cand[cid]; m=meta[c['site']]
    x,y=Affine(*m['transform'])*(c['col']+0.5,c['row']+0.5)
    lon,lat=Transformer.from_crs(m['crs'],4326,always_xy=True).transform(x,y)
    rows.append(dict(id=(10000 if cid[0]=='X' else 20000)+int(cid[1:]),cid=cid,site=c['site'],row=c['row'],col=c['col'],x=x,y=y,lon=lon,lat=lat,cls=cls,class_orig=None,year=int(y2),
                     weight={'high':1.0,'medium':0.8}[conf],use=True,verdict='extra',note=note.strip(),primary=(int(y1),int(y2)),pairs=[(int(y1),int(y2))],conflict=0,verified_ok=0,confidence=conf))
json.dump(rows,open(f'{C}/extra_points.json','w'))
from collections import Counter
print(len(rows),Counter(r['cls'] for r in rows),Counter(r['site'] for r in rows))
