"""python3 tools/build_studio_loop.py <dir holding cup.mp4>  (cup.mp4 = cup-short.mp4 from the private meeting-room artifact)
Builds the quiet studio loop. The repo is public, so the clip itself is git-ignored."""
import subprocess,numpy as np
from PIL import Image,ImageFilter
import sys,os; S=sys.argv[1]+"/"; W,H=1080,1920; os.makedirs("tools/assets/studio",exist_ok=True)
def rd(ss,n,fps=30):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-i",S+"cup.mp4","-vf",f"fps={fps}","-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
med=np.median(np.concatenate([rd(t,1)[:,1130:1500] for t in (6.0,10.5,11.5,13.5,19.5,24.5,26.5,29.0,30.5,31.5,31.9)]),axis=0).astype(np.float32)
N=180
A=rd(5.2,N); B=rd(15.0,N)
# left/right split mask (x seam between the two chairs), soft
m=Image.new("L",(W,H),0); m.paste(255,(632,0,W,H)); m=np.asarray(m.filter(ImageFilter.GaussianBlur(14)),np.float32)[...,None]/255
c=Image.new("L",(W,370),0); c.paste(255,(40,40,770,330)); c=np.asarray(c.filter(ImageFilter.GaussianBlur(12)),np.float32)[...,None]/255
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","15","-preset","medium","-pix_fmt","yuv420p","tools/assets/studio/listening_loop.mp4"],stdin=subprocess.PIPE)
for i in list(range(N))+list(range(N-2,0,-1)):
    f=A[i]*(1-m)+B[i]*m
    f[1130:1500]=f[1130:1500]*(1-c)+med*c
    p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
