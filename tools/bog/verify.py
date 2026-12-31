"""Lip check in motion: reads the finished video only, not the animation's own cues."""
import sys,os,subprocess,numpy as np,cv2,mediapipe as mp
from mediapipe.tasks import python as P; from mediapipe.tasks.python import vision as V
f=sys.argv[1]; m=os.environ.get("BOG_DATA",os.path.join(os.path.dirname(os.path.abspath(__file__)),"data"))+"/face.task"
d=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=m),running_mode=V.RunningMode.VIDEO,num_faces=1))
c=cv2.VideoCapture(f); fps=c.get(5); g=[]; i=0
while 1:
    ok,im=c.read()
    if not ok: break
    r=d.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(cv2.resize(im,(540,960)),cv2.COLOR_BGR2RGB).copy()),int(i*1000/fps)); i+=1
    if not r.face_landmarks: g.append(np.nan); continue
    L=np.array([[p.x*540,p.y*960] for p in r.face_landmarks[0]]); g.append(np.linalg.norm(L[13]-L[14])/np.linalg.norm(L[61]-L[291]))
g=np.array(g); a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768.
n=len(g); e=np.array([np.sqrt((a[int(k/fps*16000):][:533]**2).mean()+1e-12) if len(a)>k/fps*16000 else 1e-6 for k in range(n)]); db=20*np.log10(e+1e-6)
print("frames",n,"no face",int(np.isnan(g).sum())); lost=np.isnan(g).mean(); g=np.nan_to_num(g)
sil=db<-45; sil=np.array([sil[max(0,k-3):k+4].all() for k in range(n)]); print("silent frames",sil.sum(),"mouth gap in silence max",g[sil].max().round(3) if sil.any() else None,"| speech median",np.median(g[db>-30]).round(3),"p90",np.percentile(g[db>-30],90).round(3))
x=np.convolve(e,np.ones(3)/3,"same"); C={k:np.corrcoef(x[max(0,-k):n-max(0,k)],g[max(0,k):n-max(0,-k)])[0,1] for k in range(-8,9)}; b=max(C,key=C.get); print("best lag frames (+ = mouth late)",b,"corr",round(C[b],2),"at 0:",round(C[0],2))
bad=[]
if not n or lost>.02: bad.append("face lost")
if (g[sil]>.05).any(): bad.append("mouth moves in silence")
if abs(b)>2 or C[b]<.6: bad.append("mouth and voice out of sync")
print("PASS" if not bad else "FAIL: "+", ".join(bad)); sys.stdout.flush(); os._exit(bool(bad))
