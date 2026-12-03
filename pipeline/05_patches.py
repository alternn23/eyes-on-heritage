"""Cut a 96x96 px (48 m) patch around every point for every year, aligned to the point's 'after' year
with sub-pixel phase correlation. Pixels in black squares / no-data are flagged in a mask, never filled.
Output: cache/patches_<site>.npz  (img: N x Y x 3 x 96 x 96 uint8, mask: N x Y x 96 x 96 bool, ids, years)."""
import json, numpy as np, sys
from scipy import ndimage as nd
H='/Users/Mitchell Joshua Hong/Downloads/heritage'; C=f'{H}/pipeline/cache'
meta=json.load(open(f'{C}/meta.json'))
src=sys.argv[1] if len(sys.argv)>1 else 'clean_points.json'; tag=sys.argv[2] if len(sys.argv)>2 else ''
pts=[p for p in json.load(open(f'{C}/{src}')) if p.get('use',True)]
P=48; W=80   # half patch, half alignment window
def pc(a,b):
    a=a-a.mean(); b=b-b.mean(); w=np.outer(np.hanning(a.shape[0]),np.hanning(a.shape[1])); a=a*w; b=b*w
    F=np.fft.fft2(a)*np.conj(np.fft.fft2(b)); F/=np.abs(F)+1e-9; r=np.fft.ifft2(F).real
    i=np.unravel_index(r.argmax(),r.shape); pk=r.max()/(r.std()+1e-9)
    d=[(v if v<n//2 else v-n) for v,n in zip(i,r.shape)]
    return d[0],d[1],pk
for site in meta:
    S=[p for p in pts if p['site']==site]
    if not S: continue
    yrs=[m['year'] for m in meta[site]['years']]
    A={y:np.load(f'{C}/{site}/{y}.npy',mmap_mode='r') for y in yrs}; V={y:np.load(f'{C}/{site}/{y}_valid.npy',mmap_mode='r') for y in yrs}
    Hh,Ww=A[yrs[0]].shape[1:]
    img=np.zeros((len(S),len(yrs),3,2*P,2*P),np.uint8); msk=np.zeros((len(S),len(yrs),2*P,2*P),bool); shifts=np.zeros((len(S),len(yrs),2),np.int16)
    def crop(arr,r,c,h,ch=True):
        out=np.zeros(((3,) if ch else ())+(2*h,2*h),arr.dtype)
        r0,c0=r-h,c-h; rs,cs=max(r0,0),max(c0,0); re,ce=min(r0+2*h,Hh),min(c0+2*h,Ww)
        if ch: out[:,rs-r0:re-r0,cs-c0:ce-c0]=arr[:,rs:re,cs:ce]
        else: out[rs-r0:re-r0,cs-c0:ce-c0]=arr[rs:re,cs:ce]
        return out
    for n,p in enumerate(S):
        r,c=p['row'],p['col']; ref_y=p['primary'][1] if p.get('primary') else yrs[-1]
        ref=crop(A[ref_y],r,c,W).astype(np.float32).mean(0)
        for k,y in enumerate(yrs):
            g=crop(A[y],r,c,W).astype(np.float32).mean(0)
            dy,dx,pk=pc(ref,g) if y!=ref_y else (0,0,99)
            if pk<6 or abs(dy)>12 or abs(dx)>12: dy,dx=0,0
            rr,cc=r-dy,c-dx; shifts[n,k]=(dy,dx)
            img[n,k]=crop(A[y],rr,cc,P); msk[n,k]=crop(V[y],rr,cc,P,ch=False)
    np.savez_compressed(f'{C}/patches{tag}_{site}.npz',img=img,mask=msk,ids=np.array([p['id'] for p in S]),years=np.array(yrs),shifts=shifts)
    print(site,len(S),'points; median |shift| px',float(np.median(np.abs(shifts))),'; pixels masked (black/no-data)',round(float(1-msk.mean()),3))
