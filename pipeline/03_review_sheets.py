"""Render each training point across years (first / year-before / labelled year / last) for visual label checking."""
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); pts=json.load(open(f'{C}/points.json'))
IMG={}
def img(site,y):
    if (site,y) not in IMG: IMG[(site,y)]=np.load(f'{C}/{site}/{y}.npy',mmap_mode='r')
    return IMG[(site,y)]
def frames(p):
    yrs=[m['year'] for m in meta[p['site']]['years']]
    if p['class']!='no_change' and p['year'] and int(p['year']) in yrs:
        y=int(p['year']); i=yrs.index(y)
        sel=[yrs[0],yrs[max(i-1,0)],y,yrs[-1]]
    else: sel=[yrs[0],yrs[len(yrs)//3],yrs[2*len(yrs)//3],yrs[-1]]
    return sel
HALF=60; T=128; font=ImageFont.load_default(size=12); PER=20; COLS=2
order=sorted(pts,key=lambda p:(p['site'],p['class'],p['id']))
json.dump([p['id'] for p in order],open(f'{H}/pipeline/review/order.json','w'))
for k in range(0,len(order),PER):
    chunk=order[k:k+PER]; rows=(len(chunk)+COLS-1)//COLS
    sh=Image.new('RGB',(COLS*(4*(T+2)+10),rows*(T+16)),'white'); d=ImageDraw.Draw(sh)
    for j,p in enumerate(chunk):
        X=(j%COLS)*(4*(T+2)+10); Y=(j//COLS)*(T+16)
        d.text((X+2,Y+1),f"#{p['id']} {p['site'][:4]} {p['class']} {int(p['year']) if p['year'] else '-'}"+(" CONFLICT" if p['conflict'] else ""),fill='black',font=font)
        for t,y in enumerate(frames(p)):
            a=img(p['site'],y); r0,c0=p['row']-HALF,p['col']-HALF
            crop=np.zeros((3,2*HALF,2*HALF),np.uint8)
            rs,cs=max(r0,0),max(c0,0); re,ce=min(r0+2*HALF,a.shape[1]),min(c0+2*HALF,a.shape[2])
            crop[:,rs-r0:re-r0,cs-c0:ce-c0]=a[:,rs:re,cs:ce]
            im=Image.fromarray(crop.transpose(1,2,0)).resize((T,T)); dd=ImageDraw.Draw(im)
            dd.ellipse([T/2-9,T/2-9,T/2+9,T/2+9],outline='red',width=2)
            dd.text((3,T-14),str(y),fill='yellow',font=font)
            sh.paste(im,(X+t*(T+2),Y+15))
    sh.save(f'{H}/pipeline/review/sheet_{k//PER:02d}.jpg',quality=85)
print('sheets',(len(order)+PER-1)//PER)
