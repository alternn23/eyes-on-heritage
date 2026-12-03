"""Cache every site's yearly images as numpy arrays and find the deliberate black squares."""
import rasterio, glob, os, json, numpy as np
from scipy import ndimage as nd
H='/Users/Mitchell Joshua Hong/Downloads/heritage'
R=f'{H}/hackathon-data/train_dataset/train_imagery'; C=f'{H}/pipeline/cache'
meta={}
for site in sorted(d for d in os.listdir(R) if os.path.isdir(f'{R}/{d}')):
    os.makedirs(f'{C}/{site}',exist_ok=True); years=[]
    for f in sorted(glob.glob(f'{R}/{site}/*.tif')):
        y=int(os.path.basename(f)[:4]); date=os.path.basename(f)[5:13]
        with rasterio.open(f) as s:
            a=s.read(); tr=list(s.transform)[:6]; crs=str(s.crs)
        rgb=a[:3]; alpha=a[3]
        black=(rgb.max(0)==0)
        # black squares: compact all-black blocks inside the image footprint
        lab,n=nd.label(black); objs=nd.find_objects(lab); sq=np.zeros_like(black)
        for i,o in enumerate(objs):
            h,w=o[0].stop-o[0].start,o[1].stop-o[1].start; area=(lab[o]==i+1).sum()
            if area>=0.9*h*w and 10<=h<=2000 and 10<=w<=2000 and o[0].start>0 and o[1].start>0 and o[0].stop<a.shape[1] and o[1].stop<a.shape[2]:
                sq[o]|=(lab[o]==i+1)
        valid=(alpha>0)&~black
        np.save(f'{C}/{site}/{y}.npy',rgb); np.save(f'{C}/{site}/{y}_valid.npy',valid)
        years.append(dict(year=y,date=f'{date[:4]}-{date[4:6]}-{date[6:]}',valid_frac=round(float(valid.mean()),3),alpha_frac=round(float((alpha>0).mean()),3),black_square_px=int(sq.sum()),n_black_squares=int(len([1 for i,o in enumerate(objs) if sq[o].any()]))))
        print(site,years[-1])
    meta[site]=dict(transform=tr,crs=crs,shape=list(a.shape[1:]),years=years)
json.dump(meta,open(f'{C}/meta.json','w'),indent=1)
