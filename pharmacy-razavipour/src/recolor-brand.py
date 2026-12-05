"""recolor-brand.py: mint backdrop -> Laboren warm cream, arc/pink accents -> Laboren gold (v6, 5 Dec 2026).
python -I recolor-brand.py <srcdir> <dstdir> [--arc]   (frames f0001.jpg ...)"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from multiprocessing import Pool
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rgb2hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; mx=a.max(-1); mn=a.min(-1); d=mx-mn+1e-6
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    return h,(mx-mn)/(mx+1e-6),mx
def hsv2rgb(h,s,v):
    c=v*s; x=c*(1-np.abs((h/60)%2-1)); m=v-c; i=(h//60).astype(int)%6
    z=np.zeros_like(h); R=np.choose(i,[c,x,z,z,x,c]); G=np.choose(i,[x,c,c,x,z,z]); B=np.choose(i,[z,z,x,c,c,x])
    return np.stack([R+m,G+m,B+m],-1)
def hd(h,c): return np.abs((h-c+180)%360-180)
ARC='--arc' in sys.argv
SET='--set' in sys.argv  # set has no spirulina green: take every teal pixel (shadows too) by hue only
def job(args):
    src,dst=args; a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255
    h,s,v=rgb2hsv(a)
    # mint wall: cyan-green hue, low saturation, bright (spirulina green is saturated/dark, so it stays)
    wm=(1-ss(18,40,hd(h,165)))*(1-ss(.30,.46,s))*ss(.48,.62,v)
    if SET: wm=(1-ss(28,55,hd(h,170)))*ss(.015,.05,s)
    cream=hsv2rgb(np.full_like(h,36.0),np.clip(s*1.15+.03,0,.55 if SET else 1),np.clip(v*(1.07 if v.mean()>0 else 1)+(.03 if SET else 0),0,1))
    out=a*(1-wm[...,None])+cream*wm[...,None]
    if ARC:  # brown/mauve arc + pink disc -> gold (hue 38)
        am=(1-ss(40,60,hd(h,345)))*ss(.06,.14,s)*(1-wm)
        gold=hsv2rgb(np.full_like(h,38.0),np.clip(s*.9+.25,0,.62),np.clip(v*1.05+.08,0,1))
        out=out*(1-am[...,None])+gold*am[...,None]
    Image.fromarray((np.clip(out,0,1)*255+.5).astype(np.uint8)).save(dst,quality=95)
if __name__=='__main__':
    S,D=Path(sys.argv[1]),Path(sys.argv[2]); D.mkdir(parents=True,exist_ok=True)
    fs=sorted(S.glob('f*.jpg'))
    with Pool(6) as p: p.map(job,[(str(f),str(D/f.name)) for f in fs])
    print(D,len(fs))
