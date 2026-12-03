"""Export reviewed + extra training points as one GeoJSON for QGIS review."""
import json
from pyproj import Transformer
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json'))
orig={i:f for i,f in enumerate(json.load(open(f'{H}/hackathon-data/train_dataset/train_annotations.geojson'))['features'])}
feats=[]
for src,fn in (('organizers','clean_points.json'),('extra','extra_points.json')):
    for p in json.load(open(f'{C}/{fn}')):
        if src=='organizers': geom=orig[p['id']]['geometry']
        else: geom={'type':'Point','coordinates':[round(p['lon'],7),round(p['lat'],7)]}
        b,a=(p['primary'] or (None,None))
        feats.append({'type':'Feature','geometry':geom,'properties':{
            'point_id':p['id'],'source':src,'site':p['site'],'class':p['cls'],'class_original':p['class_orig'],
            'year_before':b,'year_after':a,'review':p['verdict'],'review_note':p['note'],'train_weight':p['weight'],'used_for_training':p['use']}})
json.dump({'type':'FeatureCollection','name':'training_points_reviewed','features':feats},open(f'{H}/hackathon-data/training_points_reviewed.geojson','w'))
from collections import Counter
print(len(feats),Counter((f['properties']['source'],f['properties']['review']) for f in feats))
