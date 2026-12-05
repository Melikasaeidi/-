import subprocess, sys, os, numpy as np
from PIL import Image, ImageFilter
R=r"D:\claude\clients\pharmacy-razavipour"
# venue-mock.py [<video in renders/> <out name in renders/_checks/> [frame,frame,...]]
src=os.path.join(R,"renders",sys.argv[1] if len(sys.argv)>2 else "razavi-laboren-masterpiece-v5.mp4")
out=os.path.join(R,"renders","_checks",sys.argv[2] if len(sys.argv)>2 else "venue-mock-mp-v5.mp4")
bg=Image.open(R+r"\refs\_frames\venue-t18.png").convert("RGB")
W,H=1920,548; quad=[(369,202),(913,217),(913,366),(369,371)]  # TL TR BR BL in venue frame
def coeffs(dst,srcpts):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,srcpts):
        A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; B+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()
C=coeffs(quad,[(0,0),(W,0),(W,H),(0,H)])
mask=Image.new("L",bg.size,0); from PIL import ImageDraw; ImageDraw.Draw(mask).polygon(quad,fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(.6))
bars=[(472,1),(590,1),(702,1),(812,1)]
dec=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r","30","-i","-","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
stills={int(x) for x in (sys.argv[3].split(",") if len(sys.argv)>3 else ["45","150","250","440"])}; stills={k:None for k in stills}; n=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    fr=Image.frombytes("RGB",(W,H),buf)
    warped=fr.transform(bg.size,Image.PERSPECTIVE,C,Image.BICUBIC)
    comp=Image.composite(warped,bg,mask)
    for x,hw in bars:  # put the real glass bars back on top
        comp.paste(bg.crop((x-hw,200,x+hw+1,372)),(x-hw,200))
    if n in stills: stills[n]=comp.crop((250,40,1050,520))
    enc.stdin.write(comp.tobytes()); n+=1
enc.stdin.close(); enc.wait()
S=Image.new("RGB",(800,480*4))
for i,k in enumerate(sorted(stills)): S.paste(stills[k],(0,480*i))
S.save(out[:-4]+".jpg",quality=88); print(n,out)
