"""Map the 776 training points onto each site's image grid."""
import json, numpy as np
from pyproj import Transformer
from rasterio.transform import Affine
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json'))
pts=json.load(open(f'{H}/hackathon-data/train_dataset/train_annotations.geojson'))['features']
SITE={s.split('-')[0]:s for s in meta}
rows=[]
for i,f in enumerate(pts):
    p=f['properties']; site=SITE[p['site']]; m=meta[site]
    x,y=Transformer.from_crs(4326,m['crs'],always_xy=True).transform(*f['geometry']['coordinates'][:2])
    c,r=~Affine(*m['transform'])*(x,y); r,c=int(r),int(c)
    valid=np.load(f"{C}/{site}/{m['years'][0]['year']}_valid.npy",mmap_mode='r')
    inside=0<=r<m['shape'][0] and 0<=c<m['shape'][1]
    rows.append({**p,'id':i,'site':site,'row':r,'col':c,'inside':inside,'valid':bool(inside and valid[r,c]),'x':x,'y':y})
json.dump(rows,open(f'{C}/points.json','w'))
from collections import Counter
print('outside image',sum(not r['inside'] for r in rows),'| on no-data/black',sum(r['inside'] and not r['valid'] for r in rows))
print('year by class and site:')
for s in meta:
    yrs=[m['year'] for m in meta[s]['years']]
    c=Counter((r['class'],r['year']) for r in rows if r['site']==s)
    print(' ',s,'images',yrs); print('   ',dict(sorted(c.items(),key=lambda k:(k[0][0],str(k[0][1])))))
