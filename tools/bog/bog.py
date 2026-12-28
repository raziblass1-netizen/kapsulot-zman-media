"""Bog, the original artwork at 4x: talks, blinks, raises brows and moves his head, with a live stadium behind the glass."""
import os,numpy as np,cv2
D=os.environ.get("BOG_DATA",os.path.join(os.path.dirname(os.path.abspath(__file__)),"data"))+"/"      # made by prep.py; holds the private artwork, never committed
I=cv2.imread(D+"hero4.png")
def _flag(I):                                                     # the box on the microphone, redrawn clean (the picture has a smear there)
    x0,y0,w,h=1500,2000,900,800; c=I[y0:y0+h,x0:x0+w].astype(np.float32); u=np.linspace(0,1,w)[None,:,None]; v=np.linspace(0,1,h)[:,None,None]
    for P,a,b in (([(120,292),(236,172),(340,96),(424,270),(300,372),(204,480)],(74,34,36),(52,24,24)),([(340,96),(482,104),(598,284),(520,272),(424,270)],(112,62,66),(76,38,40))):
        m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.array(P)*16],255,cv2.LINE_AA,4); m=cv2.GaussianBlur(m,(0,0),1.2).astype(np.float32)[...,None]/255.; g=np.clip(v*1.5+u*.3-.1,0,1); c=c*(1-m)+(np.array(a,np.float32)*(1-g)+np.array(b,np.float32)*g)*m
    e=np.zeros((h,w),np.uint8); cv2.polylines(e,[np.array([(236,172),(340,96),(482,104)])*16],False,150,3,cv2.LINE_AA,4); cv2.polylines(e,[np.array([(340,96),(424,270)])*16],False,120,3,cv2.LINE_AA,4); e=cv2.GaussianBlur(e,(0,0),1.5).astype(np.float32)[...,None]/255.
    I[y0:y0+h,x0:x0+w]=np.clip(c+e*np.array([70,48,46]),0,255); return I
_o=cv2.imread(D+"hero.jpg"); _o=cv2.resize(_o,(I.shape[1],I.shape[0]),interpolation=cv2.INTER_CUBIC); _g=(I.max(-1).astype(int)-I.min(-1)>38)&(np.arange(I.shape[0])[:,None]>2000); _q=cv2.GaussianBlur(_g.astype(np.float32),(0,0),9)[...,None]*.62
I=(I*(1-_q)+cv2.GaussianBlur(_o,(0,0),1.6)*_q).astype(np.uint8)                       # coat: sharpening had turned the fleece into worms, so mix the original back
_x=2012; _b=cv2.GaussianBlur(I[:,_x-80:],(0,0),7).astype(np.float32); _r=np.clip((np.arange(_b.shape[1])-80)/14.,0,1)[None,:,None]*np.clip((2010-np.arange(I.shape[0]))/60.,0,1)[:,None,None]; I[:,_x-80:]=(I[:,_x-80:]*(1-_r)+_b*_r).astype(np.uint8)      # stadium out of focus
I=_flag(I); L=np.load(D+"lm.npy")*2+np.array([180,150])*4          # landmarks in 4x picture coordinates
TOP=int(os.environ.get("BOG_TOP","480")); OX,OY,OW,OH=560,TOP,1960,3320-TOP                                                             # working window (9:16 capable), 4x pixels
F0=I[OY:OY+OH,OX:OX+OW].astype(np.float32)/255.; L=L-np.array([OX,OY]); K=.5; F0=cv2.resize(F0,None,fx=K*1.6,fy=K*1.6,interpolation=cv2.INTER_AREA); L=L*K*1.6; H,W=F0.shape[:2]; R=K*1.6*2      # R = px per unit of the 2x map used for tuning
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
a,b=L[61],L[291]; mc=(a+b)/2; ux=(b-a)/np.linalg.norm(b-a); vy=np.array([-ux[1],ux[0]]); wm=np.linalg.norm(b-a)/2; U=((X-mc[0])*ux[0]+(Y-mc[1])*ux[1]).astype(np.float32); V=((X-mc[0])*vy[0]+(Y-mc[1])*vy[1]).astype(np.float32)
loc=lambda p:((np.asarray(p)-mc)@ux,(np.asarray(p)-mc)@vy)
q=np.array([loc((L[i]+L[j])/2) for i,j in zip([78,191,80,81,82,13,312,311,310,415,308],[78,95,88,178,87,14,317,402,318,324,308])]); ML=np.interp(U,np.r_[-wm,q[:,0],wm],np.r_[loc(a)[1],q[:,1],loc(b)[1]]).astype(np.float32); chin=loc(L[152])[1]
def lids(up,lo):
    p,r=L[up],L[lo]; p=p[np.argsort(p[:,0])]; r=r[np.argsort(r[:,0])]; x0,x1=p[0,0],p[-1,0]; e=9*R; cu=np.polyfit(p[:,0]-x0,p[:,1],4); cl=np.polyfit(r[:,0]-x0,r[:,1],4); xx=np.clip(X,x0,x1)-x0
    return np.polyval(cu,xx).astype(np.float32),np.polyval(cl,xx).astype(np.float32),(np.clip((X-x0+2*R)/e,0,1)*np.clip((x1+2*R-X)/e,0,1)).astype(np.float32),float((r[:,1]-p[:,1]).max())
EY=[lids([33,246,161,160,159,158,157,173,133],[33,7,163,144,145,153,154,155,133]),lids([362,398,384,385,386,387,388,466,263],[362,382,381,380,374,373,390,249,263])]
BR=[L[[70,63,105,66,107]].mean(0),L[[336,296,334,293,300]].mean(0)]
# microphone stays put in front of everything
T=lambda p:((np.array(p,float)+np.array([180,150])*2)*2-np.array([OX,OY]))*K*1.6            # from 2x crop coordinates
mk=np.zeros((H,W),np.uint8); cv2.fillPoly(mk,[T([(412,740),(414,690),(425,660),(448,640),(478,630),(508,632),(535,648),(556,680),(590,760),(690,780),(690,950),(720,1100),(560,1100),(470,900)]).astype(int)],1); MIC=cv2.GaussianBlur(mk.astype(np.float32),(0,0),1.6*R)[...,None]
piv=T((330,760)); hc=T((340,380)); hd=np.clip(1.25-np.sqrt(((X-hc[0])/(250*R))**2+((Y-hc[1])/(330*R))**2),0,.45)/.45; hd=(hd*hd*(3-2*hd)).astype(np.float32); hd*=np.clip((piv[1]+30*R-Y)/(150*R),0,1)
_z=np.load(D+"head.npz"); _a=np.where(_z["mic"]>0,0,_z["al"]).astype(np.float32); _A=np.float32([[2*.8,0,(720-OX)*.8],[0,2*.8,(600-OY)*.8]]); HA=cv2.warpAffine(_a,_A,(W,H),flags=cv2.INTER_CUBIC); HA=np.clip(cv2.GaussianBlur(HA,(0,0),2.2)*1.5-.30,0,1)      # head matte; bg plate = same picture with the head rim filled in
_s=cv2.resize(F0,(W//3,H//3),interpolation=cv2.INTER_AREA); _m=(cv2.resize(cv2.dilate(HA,np.ones((45,45))),(W//3,H//3))>.02).astype(np.uint8); _f=cv2.inpaint((_s*255).astype(np.uint8),_m,9,cv2.INPAINT_TELEA).astype(np.float32)/255.
_f=cv2.resize(_f,(W,H),interpolation=cv2.INTER_CUBIC); _f=_f.copy(); _y0=int(T((0,40))[1]); _y1=int(T((0,72))[1]); _col=F0[max(0,_y0):_y1].mean(0)[None]; _lm=np.clip((T((300,0))[0]-X)/(40*R),0,1)[...,None]; _f=_f*(1-_lm)+_col*_lm        # left of the head everything is vertical (light strip, panels): continue it straight down
_w=cv2.GaussianBlur(cv2.dilate(HA,np.ones((33,33))),(0,0),4)[...,None]; _up=np.clip((T((0,560))[1]-Y)/(40*R),0,1)[...,None]; PLATE=F0*(1-_w*_up)+_f*_w*_up
body=np.clip((Y-T((0,560))[1])/(200*R),0,1).astype(np.float32)
# window glass: where the crowd is
hs=cv2.cvtColor((F0*255).astype(np.uint8),cv2.COLOR_BGR2HSV)
x0=T((640,0))[0]; y1=T((0,410))[1]; CR=((X>x0)&(Y<y1)&(Y>(480-TOP)*K*1.6+(60 if TOP<480 else -1))).astype(np.float32); CR=cv2.GaussianBlur(CR,(0,0),3)*1.; rs=np.random.default_rng(3); PH=cv2.resize(rs.uniform(0,6.28,(H//int(26*R)+1,W//int(26*R)+1)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def frame(t,o=0.,wide=0.,b=0.,sm=0.,br=(0.,0.),nod=0.,gaze=0.):
    sx,sy=X.copy(),Y.copy()
    an=np.radians(1.1*np.sin(t*1.15)+.7*np.sin(t*2.3+1)+nod*1.6); dx,dy=(2.2*np.sin(t*.8))*R,(1.5*np.sin(t*1.9)+nod*4)*R; px,py=X-piv[0],Y-piv[1]
    sx+=hd*((np.cos(an)-1)*px+np.sin(an)*py-dx); sy+=hd*(-np.sin(an)*px+(np.cos(an)-1)*py-dy); sy+=body*1.6*R*np.sin(t*1.7)
    u=(sx-mc[0])*ux[0]+(sy-mc[1])*ux[1]; v=(sx-mc[0])*vy[0]+(sy-mc[1])*vy[1]; ml=cv2.remap(ML,sx,sy,cv2.INTER_LINEAR); g=40.*o*R; w=wm*(.82+.09*wide); pr=np.sqrt(np.clip(1-(u/w)**2,0,1)); up=.16*g*pr; J=np.exp(-(u/(wm*2.3))**4)
    def dl(z): k=np.exp(-np.clip(z-ml,0,None)/(26*R)); tl=np.clip(1-(z-chin+8*R)/(60*R),0,1); return g*(.84*pr*k+.62*J*(1-k))*tl*tl*(3-2*tl)
    v0=v.copy()
    for _ in range(4): v0=v-dl(np.maximum(v0,ml))
    low=v0>ml; top=v<=ml-up; ins=(~low)&(~top)&(abs(u)<w); dv=np.where(low,v-v0,np.where(top,-up*np.exp(-np.clip(ml-up-v,0,None)/(22*R)),0)); z=np.exp(-((abs(u)-wm*1.02)/(wm*.55))**2-((v-ml)/(42*R))**2); dv=dv-sm*8*R*z; du=(wide*4+sm*5)*R*np.sign(u)*np.clip(abs(u)/wm,0,1)*z
    sx-=(dv*vy[0]+du*ux[0]).astype(np.float32); sy-=(dv*vy[1]+du*ux[1]).astype(np.float32)
    if gaze:                                                         # look aside: slide only what is between the lids
        for (cu,cl,m,h) in EY:
            mid=(cu+cl)/2; sx-=(gaze*7*R*np.clip(1.15-((Y-mid)/(np.maximum(cl-cu,1)*.62))**2,0,1)*np.clip(m*1.6-.3,0,1)*((Y>cu-2*R)&(Y<cl+2*R))).astype(np.float32)
    if b>0:
        for (cu,cl,m,h) in EY:
            U_=cv2.remap(cu,sx,sy,1); L_=cv2.remap(cl,sx,sy,1); M_=cv2.remap(m,sx,sy,1); hh=h*1.05; c=U_+(L_+R*.5-U_)*b; tp=U_-hh; zz=(sy>tp)&(sy<c); ny=tp+(sy-tp)*hh/np.maximum(hh+c-U_,1); sy=np.where(zz,ny*M_+sy*(1-M_),sy).astype(np.float32)
    for p,k in zip(BR,br): sy+=(k*9*R*np.exp(-((X-p[0])/(62*R))**2-((Y-p[1])/(30*R))**2)).astype(np.float32)
    ha=cv2.remap(HA,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR)[...,None]; im=cv2.remap(F0,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if g>1.5*R:
        r=v-(ml-up); gap=np.maximum(up+dl(ml),1e-3); f=np.clip(r/np.maximum(gap,6*R),0,1); m=cv2.GaussianBlur(ins.astype(np.float32),(0,0),.7*R); c=np.zeros((H,W,3),np.float32)+np.array([.016,.018,.060],np.float32)
        tg=np.clip((f-.60)/.18,0,1)*np.exp(-(u/(w*.62))**4); c=c*(1-tg[...,None])+np.array([.15,.16,.42],np.float32)*tg[...,None]*(.7+.3*f[...,None])
        th=np.clip((g/R-9)/8,0,1)*np.clip((12*R-r-(u/w)**2*5*R)/(1.6*R),0,1)*np.clip((w*.88-abs(u))/(6*R),0,1)*np.clip(g/(9*R),0,1); gp=1-.13*np.exp(-((np.mod(u/R+6,12)-6)/.8)**2); tc=np.array([.47,.66,.82],np.float32)*((1-.4*(u/w)**2)*(.60+.40*np.clip(r/(7*R),0,1))*gp)[...,None]; c=c*(1-th[...,None])+tc*th[...,None]; c*=(.5+.5*np.clip(1-abs(u/w)**3,0,1))[...,None]; im=im*(1-m[...,None])+c*m[...,None]
    bs=(Y+body*1.6*R*np.sin(t*1.7)).astype(np.float32); bk=cv2.remap(PLATE,X,bs,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); k_=np.clip((Y-T((0,560))[1])/(60*R),0,1)[...,None]; ha=np.maximum(ha,k_); im=bk*(1-ha)+im*ha
    fl=CR*np.clip(im.max(-1)*1.5-.15,0,1); im=im*(1+.22*(fl*np.sin(t*3.1+PH))[...,None]); return np.clip(im*(1-MIC)+F0*MIC,0,1)
