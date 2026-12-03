import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json')); import sys
cand=json.load(open(f'{C}/'+sys.argv[1])); PFX=sys.argv[2]
IMG={}
def img(s,y):
    if (s,y) not in IMG: IMG[(s,y)]=np.load(f'{C}/{s}/{y}.npy',mmap_mode='r')
    return IMG[(s,y)]
HALF=60;T=128;font=ImageFont.load_default(size=12);PER=22;COLS=2
for k in range(0,len(cand),PER):
    ch=cand[k:k+PER]; rows=(len(ch)+COLS-1)//COLS
    sh=Image.new('RGB',(COLS*(4*(T+2)+10),rows*(T+16)),'white'); d=ImageDraw.Draw(sh)
    for j,p in enumerate(ch):
        yrs=[m['year'] for m in meta[p['site']]['years']]
        BAD={('derna-libya',2024),('marrakesh-morocco',2026),('agadez-niger',2024)}
        good=[y for y in yrs if (p['site'],y) not in BAD]
        pre=[y for y in good if y<p['y1']]; post=[y for y in good if y>p['y2']]
        fr=[pre[-1] if pre else [y for y in good if p['y1']<y<p['y2']][:1][0] if [y for y in good if p['y1']<y<p['y2']] else p['y1'], p['y1'], p['y2'], post[0] if post else p['y2']]
        X=(j%COLS)*(4*(T+2)+10); Y=(j//COLS)*(T+16)
        d.text((X+2,Y+1),f"{p['cid']} {p['site'][:5]} {p['y1']}->{p['y2']}",fill='black',font=font)
        for t,y in enumerate(fr):
            a=img(p['site'],y); r0,c0=p['row']-HALF,p['col']-HALF
            cr=np.zeros((3,2*HALF,2*HALF),np.uint8); rs,cs=max(r0,0),max(c0,0); re,ce=min(r0+2*HALF,a.shape[1]),min(c0+2*HALF,a.shape[2])
            cr[:,rs-r0:re-r0,cs-c0:ce-c0]=a[:,rs:re,cs:ce]
            im=Image.fromarray(cr.transpose(1,2,0)).resize((T,T)); dd=ImageDraw.Draw(im); dd.ellipse([T/2-9,T/2-9,T/2+9,T/2+9],outline='red',width=2); dd.text((3,T-14),str(y),fill='yellow',font=font)
            sh.paste(im,(X+t*(T+2),Y+15))
    sh.save(f'{H}/pipeline/review_extra/{PFX}_{k//PER:02d}.jpg',quality=85)
print('sheets',(len(cand)+PER-1)//PER)
