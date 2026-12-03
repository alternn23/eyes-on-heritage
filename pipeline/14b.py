"""Full-timeline review sheets for round-3 candidates (suggested interval framed)."""
import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); cand=json.load(open(f'{C}/extra_candidates3b.json'))
IMG={}
def img(s,y):
    if (s,y) not in IMG: IMG[(s,y)]=np.load(f'{C}/{s}/{y}.npy',mmap_mode='r')
    return IMG[(s,y)]
S=100; HALF=48; font=ImageFont.load_default(size=11); per=12
cand=sorted(cand,key=lambda c:(c['kind'],c['site'],c['cid']))
for k in range(0,len(cand),per):
    ch=cand[k:k+per]; sh=Image.new('RGB',(10*(S+2)+4,len(ch)*(S+15)),'white'); d=ImageDraw.Draw(sh)
    for j,c in enumerate(ch):
        yrs=[m['year'] for m in meta[c['site']]['years']]; Y=j*(S+15)
        d.text((2,Y+1),f"{c['cid']} {c['site'][:5]} search:{c['kind']} {c['y1']}->{c['y2']}",fill='black',font=font)
        for q,y in enumerate(yrs):
            a=img(c['site'],y); r0,c0=c['row']-HALF,c['col']-HALF; cr=np.zeros((3,2*HALF,2*HALF),np.uint8)
            rs,cs=max(r0,0),max(c0,0); re,ce=min(r0+2*HALF,a.shape[1]),min(c0+2*HALF,a.shape[2]); cr[:,rs-r0:re-r0,cs-c0:ce-c0]=a[:,rs:re,cs:ce]
            im=Image.fromarray(cr.transpose(1,2,0)).resize((S,S)); dd=ImageDraw.Draw(im); dd.ellipse([S/2-8,S/2-8,S/2+8,S/2+8],outline='red',width=1)
            dd.text((2,S-12),str(y),fill='yellow',font=font)
            if y==c['y1']: dd.rectangle([0,0,S-1,S-1],outline=(255,140,0),width=4)
            if y==c['y2']: dd.rectangle([0,0,S-1,S-1],outline=(0,230,0),width=4)
            sh.paste(im,(2+q*(S+2),Y+13))
    sh.save(f'{H}/pipeline/review_extra/q_{k//per:02d}.jpg',quality=86)
print((len(cand)+per-1)//per,'sheets')
