"""Full-timeline review sheets: one row per point, every year; label interval framed (orange=before, green=after); unusable years dimmed."""
import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
T={int(k):v for k,v in json.load(open(f'{C}/timeline.json')).items()}
pts={p['id']:dict(p,src='org' if p['id']<10000 else 'ext') for f in ('clean_points.json','extra_points.json') for p in json.load(open(f'{C}/{f}'))}
PATCH={}
for s in sorted({p['site'] for p in pts.values()}):
    for tag in ('','_extra'):
        try: z=np.load(f'{C}/patches{tag}_{s}.npz')
        except FileNotFoundError: continue
        for n,i in enumerate(z['ids']): PATCH[int(i)]=(z['img'][n],list(z['years']))
def label_interval(p,t):
    if p['cls']=='no_change': return None
    if p['src']=='ext': return tuple(p['primary'])
    Y=int(p['year']); u=t['usable']
    after=[y for y in u if y>=Y]; before=[y for y in u if y<Y]
    return (before[-1] if before else None, after[0] if after else None)
group=sys.argv[1]; per=12; S=100; font=ImageFont.load_default(size=11)
if group=='nc':
    ids=sorted([i for i,p in pts.items() if p['use'] and p['cls']=='no_change' and T[i]['scores'] and max(T[i]['scores'])>1.0],key=lambda i:(pts[i]['site'],i))
else:
    ids=sorted([i for i,p in pts.items() if p['use'] and p['cls']==group],key=lambda i:(pts[i]['site'],i))
json.dump(ids,open(f'{H}/pipeline/review_tl/{group}_ids.json','w'))
for k in range(0,len(ids),per):
    ch=ids[k:k+per]; sh=Image.new('RGB',(10*(S+2)+4,len(ch)*(S+15)),'white'); d=ImageDraw.Draw(sh)
    for j,i in enumerate(ch):
        p=pts[i]; t=T[i]; img,yrs=PATCH[i]; li=label_interval(p,t)
        Y=j*(S+15)
        d.text((2,Y+1),f"#{i} {p['site'][:5]} {p['cls']} y={p['year']} {p['src']} [{p.get('verdict','')}] {(p.get('note') or '')[:60]}",fill='black',font=font)
        for q,y in enumerate(yrs):
            im=Image.fromarray(img[q].transpose(1,2,0)).resize((S,S)); dd=ImageDraw.Draw(im)
            dd.ellipse([S/2-8,S/2-8,S/2+8,S/2+8],outline='red',width=1)
            if y not in t['usable']: dd.line([0,0,S,S],fill='black',width=2)
            dd.text((2,S-12),str(y),fill='yellow',font=font)
            if li and y==li[0]: dd.rectangle([0,0,S-1,S-1],outline=(255,140,0),width=4)
            if li and y==li[1]: dd.rectangle([0,0,S-1,S-1],outline=(0,230,0),width=4)
            sh.paste(im,(2+q*(S+2),Y+13))
    sh.save(f'{H}/pipeline/review_tl/{group}_{k//per:02d}.jpg',quality=86)
print(group,len(ids),'points,',(len(ids)+per-1)//per,'sheets')
