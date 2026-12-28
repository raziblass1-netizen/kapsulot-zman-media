"""Bog sample: python clip.py SOURCE.mp4 OUT.mp4 [test]. The voice is copied untouched from the source."""
import sys,os,numpy as np,cv2,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); cv2.setNumThreads(1)
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
import bog
FPS=30; T0,D=13.70,10.4; N=int(D*FPS)
def cues():
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16)[int(T0*16000):int((T0+D)*16000)+800]/32768.; e=[];c=[]
    for i in range(N):
        s=x[int(i/FPS*16000):][:800]; s=np.pad(s,(0,800-len(s))); F=abs(np.fft.rfft(s*np.hanning(800)))**2; f=np.fft.rfftfreq(800,1/16000); e.append(np.sqrt(F[(f>250)&(f<3200)].sum())); hi=F[(f>1700)&(f<3200)].sum(); lo=F[(f>250)&(f<900)].sum()+1e-9; c.append(np.log10(hi/lo+1e-3))
    e=np.array(e); e=e/np.percentile(e,92); o=np.clip(e*1.05-.10,0,1)**.8; sm=lambda v,k:np.convolve(np.pad(v,(2,2),"edge"),k,"valid"); o=sm(o,np.array([.08,.24,.36,.24,.08])); o=np.clip(np.r_[o[1:],o[-1]],0,1)*.80; c=np.clip((np.array(c)+1.1)/.9,-1,1); c=sm(c,np.ones(5)/5)*np.clip(o*3,0,1); return o,c
O_,C_=cues(); BL=[1.75,4.25,5.95,8.5]; bl=np.zeros(N)
for b in BL:
    for i in range(N): d=(i/FPS-b)/.075; bl[i]=max(bl[i],np.exp(-d*d) if d<0 else np.exp(-(d*.62)**2))
env=lambda t,a,b,r=.22:float(np.clip((t-a)/r,0,1)*np.clip((b-t)/r,0,1))
CAP=[(0,1.80,[("ולדעתי",1),("זאת",1),("טעות",0)]),(1.80,3.30,[("שחקן",1),("רץ",1),("חצי",1),("מגרש",0)]),(3.30,4.35,[("מסיים",1),("יפה",0)]),(4.35,5.70,[("וכוס",1),("נייר",1),("מחליטה?",0)]),(6.30,7.60,[("טוב,",0),("שהם",1),("יחליטו",0)]),(7.60,9.05,[("לפסול",0),("או",1),("לאשר?",0)]),(9.05,10.40,[("תכתבו",1),("לנו",1),("בתגובות",0)])]
FT=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../fonts/Heebo.ttf"),92)
try: FT.set_variation_by_axes([900])
except Exception: pass
def cap(words):
    im=Image.new("RGBA",(1080,190)); d=ImageDraw.Draw(im); sp=26; ws=[d.textlength(w,font=FT,direction="rtl") if False else d.textlength(w,font=FT) for w,_ in words]; x=(1080+sum(ws)+sp*(len(ws)-1))/2
    for (w,y),l in zip(words,ws):
        x-=l; kw=dict(direction="rtl") if RAQM else {}; tx=w if RAQM else HEB(w); d.text((x,34),tx,font=FT,fill=(255,205,40) if y else (255,255,255),stroke_width=9,stroke_fill=(8,10,18),**kw); x-=sp
    return np.asarray(im)
from PIL import features; RAQM=features.check("raqm")
def HEB(w): p=w[-1] if w[-1] in "?,!" else ""; b=w[:-1] if p else w; return p+b[::-1]
CI=[cap(c[2]) for c in CAP]; vg=None
def one(i):
    global vg
    t=i/FPS; br=.9*env(t,-.3,1.0)-.5*env(t,1.9,3.2)+1.7*env(t,4.35,5.95,.12)+.9*env(t,7.6,8.9); nod=.7*env(t,1.0,1.5,.18)-.6*env(t,4.35,5.8)+.6*env(t,6.9,7.4,.18); gz=1.*env(t,5.35,6.2,.09); sm=1.1*env(t,5.7,7.2,.3)+.8*env(t,8.9,11,.4)
    f=bog.frame(t,o=float(O_[i]),wide=float(C_[i]),b=float(bl[i]),sm=sm,br=(br,br*.35),nod=nod,gaze=gz)
    p=t/D; p=p*p*(3-2*p); w=1270-170*p; h=w*16/9; cx=790-75*p; y0=4+70*p; x0=np.clip(cx-w/2,0,bog.W-w); M=np.float32([[1080/w,0,-x0*1080/w],[0,1080/w,-y0*1080/w]]); f=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_CUBIC)
    gl=cv2.GaussianBlur(cv2.resize(np.clip(f-.72,0,1),(135,240)),(0,0),7); f=f+cv2.resize(gl,(1080,1920))*.40; l=f.mean(-1,keepdims=True); f=(l+(f-l)*.90)*np.array([1.10,1.015,.945],np.float32)
    if vg is None: yy,xx=np.mgrid[0:1920,0:1080]; vg=(1-.30*np.clip(((xx-540)/760.)**2+((yy-860)/1250.)**2-.25,0,1)).astype(np.float32)[...,None]
    f=np.clip(f*vg,0,1); f=np.clip(f+(f-cv2.GaussianBlur(f,(0,0),1.6))*.12,0,1)
    for (a,b,_),im in zip(CAP,CI):
        if a<=t<b:
            q=1 if a==0 else min(1,(t-a)/.10); s=.86+.14*q; k=cv2.warpAffine(im,np.float32([[s,0,540*(1-s)],[0,s,95*(1-s)]]),(1080,190)).astype(np.float32)/255.; al=k[...,3:]*q; y=1330; f[y:y+190]=f[y:y+190]*(1-al)+k[...,2::-1]*al
    return (f*255+.5).astype(np.uint8).tobytes()
if __name__=="__main__":
    if sys.argv[-1]=="test":
        fr=[np.frombuffer(one(i),np.uint8).reshape(1920,1080,3) for i in (3,42,150,172)]; cv2.imwrite(sys.argv[2],np.hstack([cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA) for x in fr])); sys.exit()
    P=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-ss",str(T0),"-t",str(D),"-i",sys.argv[1],"-map","0:v","-map","1:a","-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p","-c:a","copy","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(one,range(N),chunksize=2): P.stdin.write(b)
    P.stdin.close(); P.wait(); print("ok")
