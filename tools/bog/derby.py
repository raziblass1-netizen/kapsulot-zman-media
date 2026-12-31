"""Bog tells a match, with a live scoreboard: python derby.py VOICE.mp3 OUT.mp4 [frames 3,60,... | A-B OLD.mp4]. Picture only is driven by the voice; the voice file is not changed."""
import sys,os,numpy as np,cv2,subprocess; os.environ.setdefault("BOG_TOP","96"); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); cv2.setNumThreads(1)
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont,features
import bog
FPS=30; D=33.5; N=int(D*FPS); RAQM=features.check("raqm")
W_="שתיים .0 .28|אפס .32 .56|בדרבי .64 1.2|גמור 1.36 1.92|נכון 2.187 2.48|טעות 2.64 3.24|הפועל 3.36 3.6|תל 3.68 3.8|אביב 3.84 4.08|מובילה 4.2 4.48|על 4.52 4.56|מכבי 4.64 4.96|תל 5.04 5.227|אביב 5.333 5.52|מחזיקת 5.6 6|הגביע 6.04 6.6|טוריאל 6.72 7.04|אחד 7.24 7.6|דאפה 7.72 7.92|שתיים 8 8.52|ואז 8.64 9.12|רגע 9.28 9.52|לפני 9.56 9.76|ההפסקה 9.8 10.48|סיסוקו 10.56 11|מצמק 11.04 11.6|שש 11.84 12|דקות 12.08 12.32|אחרי 12.44 12.64|ההפסקה 12.693 13.28|לאיוס 13.36 13.68|משווה 13.76 14.28|שתיים 14.4 14.72|שתיים 14.76 15.2|עכשיו 15.44 15.76|זה 15.84 15.92|של 16 16.16|מכבי 16.36 16.6|נכון 16.64 17.16|שוב 17.36 17.6|טעות 17.68 18.2|עשר 18.32 18.56|דקות 18.6 18.8|לסוף 18.88 19.44|ליידנר 19.52 19.92|מחזיר 20.04 20.32|את 20.36 20.4|היתרון 20.44 20.8|להפועל 20.92 21.52|ובתוספת 21.64 22.08|הזמן 22.12 22.64|אלטמן 22.76 23.04|סוגר 23.12 23.64|ארבע 23.76 24|שתיים 24.08 24.56|המחזיקה 24.64 25.2|בחוץ 25.32 25.8|וביום 25.92 26.24|שני 26.36 26.48|הקרוב 26.52 27.08|עוד 27.2 27.36|דרבי 27.48 27.88|אז 28 28.16|תגידו 28.2 28.533|לי 28.587 28.88|שתיים 28.92 29.2|אפס 29.28 29.52|זה 29.6 29.76|יתרון 29.84 30.08|בטוח 30.16 30.8|או 30.84 30.88|המלכודת 31.04 31.52|הכי 31.6 31.84|גדולה 31.92 32.16|בכדורגל 32.2 33.12"
WORDS=[(a,float(b),float(c)) for a,b,c in (w.split() for w in W_.split("|"))]
def cues():
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768.; x=np.pad(x,(0,int(D*16000)+800-len(x))); e=[];c=[]
    for i in range(N):
        F=abs(np.fft.rfft(x[int(i/FPS*16000):][:800]*np.hanning(800)))**2; f=np.fft.rfftfreq(800,1/16000); e.append(np.sqrt(F[(f>250)&(f<3200)].sum())); c.append(np.log10(F[(f>1700)&(f<3200)].sum()/(F[(f>250)&(f<900)].sum()+1e-9)+1e-3))
    e=np.array(e); e=e/np.percentile(e,92); o=np.clip(e*1.05-.10,0,1)**.8; sm=lambda v,k:np.convolve(np.pad(v,(2,2),"edge"),k,"valid"); o=sm(o,np.array([.08,.24,.36,.24,.08])); o=np.clip(np.r_[o[1:],o[-1]],0,1)*.80
    for w,a,b in WORDS:                                                 # lips meet on m, b, p: find the quietest frame near where the letter should be
        for k,ch in enumerate(w):
            s={"מ":1.,"ם":1.,"ב":1. if k==0 else .75,"פ":.8,"ף":.5}.get(ch,0)
            if s:
                j=int((a+(b-a)*(k+.3)/len(w))*FPS); r=range(max(0,j-2),min(N,j+3)); m=min(r,key=lambda q:e[q]+.03*abs(q-j)); o[m]*=1-s
                for q in (m-1,m+1):
                    if 0<=q<N: o[q]*=1-.45*s
    c=np.clip((np.array(c)+1.1)/.9,-1,1); return o,sm(c,np.ones(5)/5)*np.clip(o*3,0,1)
O_,C_=cues(); bl=np.zeros(N)
for b in [1.28,3.3,6.63,9.18,11.7,14.33,18.26,21.58,24.6,27.13,28.9,30.86]:
    for i in range(N): d=(i/FPS-b)/.075; bl[i]=max(bl[i],np.exp(-d*d) if d<0 else np.exp(-(d*.62)**2))
env=lambda t,a,b,r=.2:float(np.clip((t-a)/r,0,1)*np.clip((b-t)/r,0,1))
#          start  end   words, * = yellow; / = new line
CAP=[(0,1.28,"*2:0 / בדרבי"),(1.28,2.6,"*גמור, / נכון?"),(2.6,3.33,"*טעות!"),(3.33,4.56,"הפועל *מובילה / על מכבי"),(5.56,6.66,"*מחזיקת / הגביע"),(4.56,5.56,"הפועל *מובילה / על מכבי"),(6.66,7.66,"*טוריאל / 1:0"),(7.66,8.58,"*דאפה / 2:0"),(8.58,10.5,"רגע *לפני / ההפסקה"),(10.5,11.75,"סיסוקו / *מצמק"),(11.75,13.3,"*6 דקות / אחרי ההפסקה"),(13.3,14.34,"לאיוס / *משווה!"),(14.34,15.35,"*2:2"),(15.35,17.26,"עכשיו זה / *של מכבי, / נכון?"),(17.26,18.26,"שוב / *טעות!"),(18.26,19.48,"*10 דקות / לסוף"),(19.48,21.58,"ליידנר מחזיר / *את היתרון"),(21.58,22.7,"*בתוספת / הזמן"),(22.7,23.7,"אלטמן / *סוגר!"),(23.7,24.6,"*4:2"),(24.6,25.86,"המחזיקה / *בחוץ"),(25.86,27.14,"וביום שני / הקרוב?"),(27.14,27.95,"*עוד דרבי"),(27.95,28.9,"אז *תגידו לי"),(28.9,30.82,"2:0 זה / *יתרון בטוח"),(30.82,33.5,"או *המלכודת / הכי גדולה?")]
def font(z):
    f=ImageFont.truetype(HERE+"/../fonts/Heebo.ttf",z)
    try: f.set_variation_by_axes([900])
    except Exception: pass
    return f
def put(d,x,y,w,f,**k):                                                 # x = right edge
    l=d.textlength(w,font=f); dig=not any("א"<=c<="ת" for c in w); p=w[-1] if w[-1] in "?,!" else ""; b=w[:-1] if p else w
    if dig: d.text((x-l,y),w,font=f,**k)
    elif RAQM: d.text((x-l,y),w,font=f,direction="rtl",**k)
    else: d.text((x-l,y),p+b[::-1],font=f,**k)
    return x-l
CX,CW=478,815
def cap(s):
    im=Image.new("RGBA",(1080,470)); d=ImageDraw.Draw(im); hi=False; L=[]
    for ln in s.split("/"):
        r=[]; hi="*" in ln and False
        for w in ln.split():
            if w[0]=="*": hi=True; w=w[1:]
            r.append((w,hi))
        L.append(r)
    z=176 if len(L)==1 and len(L[0])==1 else 140
    while True:
        f=font(z); ws=[sum(d.textlength(w,font=f) for w,_ in r)+z*.26*(len(r)-1) for r in L]
        if max(ws)<=CW and z*1.0*len(L)<=400: break
        z-=4
    y=(400-z*1.0*len(L))/2
    for r,l in zip(L,ws):
        x=CX+l/2
        for w,h in r: x=put(d,x,y-z*.2,w,f,fill=(255,205,40) if h else (255,255,255),stroke_width=max(8,z//13),stroke_fill=(8,10,18))-z*.26
        y+=z*1.0
    return np.asarray(im)
CI=[cap(c[2]) for c in CAP]
# scoreboard: time, side (0 red, 1 yellow), scorer
G=[(6.72,0,"טוריאל"),(7.72,0,"דאפה"),(10.56,1,"סיסוקו"),(13.70,1,"לאיוס"),(19.95,0,"ליידנר"),(23.10,0,"אלטמן")]
RED,YEL=(214,40,46),(250,206,40)
def board(sc,name,side,flash,fin):
    im=Image.new("RGBA",(1720,440)); d=ImageDraw.Draw(im); f=font(84); g=font(150); s=font(66)                     # drawn at 2x
    d.rounded_rectangle((20,20,1700,220),34,fill=(9,14,30,238)); d.rounded_rectangle((1662,20,1700,220),18,fill=RED+(255,)); d.rounded_rectangle((20,20,58,220),18,fill=YEL+(255,))
    x=1630; put(d,x,62,"הפועל ת״א",f,fill="white"); w=d.textlength("מכבי ת״א",font=f); put(d,90+w,62,"מכבי ת״א",f,fill="white")
    d.rounded_rectangle((640,20,1080,220),0,fill=(28,38,74,255))
    for k,cx in ((0,975),(1,745)):
        if side==k and flash>0: d.rectangle((860 if k==0 else 640,20,1080 if k==0 else 860,220),fill=(RED if k==0 else YEL)+(int(255*flash),))
        t=str(sc[k]); d.text((cx-d.textlength(t,font=g)/2,12),t,font=g,fill="white",stroke_width=3 if flash else 0,stroke_fill=(9,14,30))
    d.text((860-d.textlength(":",font=g)/2,2),":",font=g,fill=(150,165,205))
    lab="סיום" if fin else name
    if lab:
        w=d.textlength(lab,font=s)+110; c=(1345 if side==0 else 375) if not fin else 860; col=(RED if side==0 else YEL) if not fin else (240,240,245); d.rounded_rectangle((c-w/2,236,c+w/2,346),26,fill=col+(255,)); put(d,c+(w-110)/2,240,lab,s,fill="white" if side==0 and not fin else (12,14,24))
    return np.asarray(im.resize((860,220),Image.LANCZOS))
def bd(t):
    if not (6.5<=t<15.35 or 18.26<=t<27.95): return None
    n=[g for g in G if g[0]<=t]; sc=(sum(g[1]==0 for g in n),sum(g[1]==1 for g in n)); last=n[-1] if n else None; age=t-last[0] if last else 9; fin=t>=24.6
    return board(sc,last[2] if last and age<2.6 else "",last[1] if last else 0,round(max(0,1-age/.9),2) if last else 0,fin),min(1,(t-6.5)/.15 if t<18 else (t-18.26)/.12),age
SH=[(0,3.33,1150,1085,1),(3.33,8.58,1440,1400,0),(8.58,15.35,1400,1440,0),(15.35,18.26,1120,1050,1),(18.26,24.6,1440,1375,0),(24.6,27.95,1375,1360,0),(27.95,33.6,1160,1040,1)]
# 3D goal shot (goal3d.py), folder of frames in GOAL3D: (goal time, mirrored, zoom). An illustration, not the real goal.
SHOT=[(6.72,0,1.0),(13.70,1,1.10),(23.10,0,1.22)] if os.environ.get("GOAL3D") else []
def shot(t):
    for g,mir,z in SHOT:
        if g-.50<=t<g+.85:
            f=cv2.imread(os.path.join(os.environ["GOAL3D"],"%04d.png"%(30+round((t-g)*FPS)))).astype(np.float32)/255.; f=f[:,::-1] if mir else f
            z*=1+.05*(t-g)+(.05*np.exp(-(t-g)*9) if t>=g else 0); s=2*z; bx=540*(.27 if mir else .73); x0=np.clip(bx-270/z,0,540-540/z); y0=0
            f=cv2.warpAffine(f,np.float32([[s,0,-x0*s],[0,s,-y0*s]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            f=np.clip(f,0,1)**.86; gl=cv2.GaussianBlur(cv2.resize(np.clip(f-.72,0,1),(135,240)),(0,0),8); f=f+cv2.resize(gl,(1080,1920))*.9; l=f.mean(-1,keepdims=True); return (l+(f-l)*1.22)*np.array([.97,1.0,1.05],np.float32)
vg=None
def one(i):
    global vg
    t=i/FPS
    br=1.5*env(t,-.3,2.1)-.6*env(t,2.55,3.3,.1)+.7*env(t,6.7,8.5)-.6*env(t,8.6,10.4)+1.*env(t,13.3,15.3)+1.8*env(t,16.3,17.5,.12)-.7*env(t,17.55,18.3,.1)+.8*env(t,19.5,21.4)+1.2*env(t,22.7,24.5)+.9*env(t,26,27.1)+1.4*env(t,30.8,33.6)
    nod=.8*env(t,2.62,3.0,.12)+.6*env(t,7.2,7.6,.15)+.6*env(t,8,8.4,.15)-.5*env(t,10.5,11.6)+.6*env(t,13.75,14.2,.15)-.7*env(t,16.3,17.4)+.8*env(t,17.65,18.1,.12)+.7*env(t,23.1,23.6,.13)+.5*env(t,25.3,25.8,.15)-.5*env(t,30.9,33.6)
    gz=1.*env(t,16.62,17.45,.09)+.8*env(t,26.4,27.15,.1); sm=.9*env(t,16.7,17.5)+.9*env(t,27.1,28.1)+1.1*env(t,31.9,34,.4)-.35*env(t,24.6,25.9)
    f=shot(t); hit=f is not None
    if not hit: f=bog.frame(t,o=float(O_[i]),wide=float(C_[i]),b=float(bl[i]),sm=sm,br=(br,br*.4),nod=nod,gaze=gz)
    a,b,w0,w1,tight=[s for s in SH if s[0]<=t][-1]; p=np.clip((t-a)/(b-a),0,1); w=w0+(w1-w0)*p; s=1080/w
    for g in G:
        if 0<=t-g[0]<.25: s*=1+.035*np.sin(np.pi*(t-g[0])/.25)                      # small kick on a goal
    if not hit:
        w=1080/s; h=w*16/9; cx=(735 if tight else 760); x0=np.clip(cx-w/2,0,bog.W-w); y0=np.clip((562-150/s) if tight else (562-425/s),0,bog.H-h); M=np.float32([[s,0,-x0*s],[0,s,-y0*s]]); f=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        gl=cv2.GaussianBlur(cv2.resize(np.clip(f-.72,0,1),(135,240)),(0,0),7); f=f+cv2.resize(gl,(1080,1920))*.40; l=f.mean(-1,keepdims=True); f=(l+(f-l)*.90)*np.array([1.10,1.015,.945],np.float32)
    if vg is None: yy,xx=np.mgrid[0:1920,0:1080]; vg=((1-.30*np.clip(((xx-540)/760.)**2+((yy-860)/1250.)**2-.25,0,1))*(1-.35*np.exp(-((yy-1370)/230.)**2))).astype(np.float32)[...,None]
    f=np.clip(f*vg,0,1); f=np.clip(f+(f-cv2.GaussianBlur(f,(0,0),1.6))*.12,0,1)
    def lay(k,y,x=0):
        nonlocal f; k=k.astype(np.float32)/255.; h,w=k.shape[:2]; f[y:y+h,x:x+w]=f[y:y+h,x:x+w]*(1-k[...,3:])+k[...,2::-1]*k[...,3:]
    B=bd(t)
    if B: k,q,age=B; k=k.copy(); k[...,3]=(k[...,3]*np.clip(q,0,1)).astype(np.uint8); lay(k,205-int(30*(1-q)),110)
    for (a,b,_),im in zip(CAP,CI):
        if a<=t<b:
            q=1 if a in (0,4.56) else min(1,(t-a)/.10); z=.84+.16*q; k=cv2.warpAffine(im,np.float32([[z,0,CX*(1-z)],[0,z,200*(1-z)]]),(1080,470)); lay(k,1120 if tight else 1140)
    return (f*255+.5).astype(np.uint8).tobytes()
if __name__=="__main__":
    a=sys.argv[3] if len(sys.argv)>3 else ""
    if "," in a:
        with Pool(4) as p: fr=[np.frombuffer(x,np.uint8).reshape(1920,1080,3) for x in p.map(one,[int(float(v)*FPS) for v in a.split(",")])]
        cv2.imwrite(sys.argv[2].replace(".jpg","_first.jpg"),fr[0],[1,93]); cv2.imwrite(sys.argv[2],np.hstack([cv2.resize(x,(480,853),interpolation=cv2.INTER_AREA) for x in fr])); sys.exit()
    A,B=(int(float(v)*FPS) for v in a.split("-")) if "-" in a else (0,N); old=cv2.VideoCapture(sys.argv[4]) if "-" in a else None      # A-B OLD.mp4: redraw only these seconds
    P=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p",sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(4) as p:
        new=p.imap(one,range(A,B),chunksize=2)
        for i in range(N):
            if old: _,fr=old.read()
            P.stdin.write(next(new) if A<=i<B else fr.tobytes())
    P.stdin.close(); P.wait(); print("ok")
