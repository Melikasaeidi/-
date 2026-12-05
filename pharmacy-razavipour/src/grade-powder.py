"""grade-powder.py: olive Flow powder -> deeper spirulina green (v7). python -I grade-powder.py <dir>  (in place)"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from multiprocessing import Pool
src=open(Path(__file__).with_name('recolor-brand.py'),encoding='utf-8').read().split("ARC='--arc'")[0]
exec(src)
def job(f):
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255;h,s,v=rgb2hsv(a)
    m=(1-ss(16,30,hd(h,66)))*ss(.16,.28,s)*(1-ss(.80,.95,v))
    out=hsv2rgb((h+(112-66)*m)%360,np.clip(s*(1+.12*m),0,1),v*(1-.14*m))
    Image.fromarray((np.clip(out,0,1)*255+.5).astype(np.uint8)).save(f,quality=95)
if __name__=='__main__':
    fs=[str(p) for p in sorted(Path(sys.argv[1]).glob('f*.jpg'))]
    with Pool(6) as p: p.map(job,fs)
    print(len(fs))
