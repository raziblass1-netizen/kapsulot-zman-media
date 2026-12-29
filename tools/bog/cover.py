"""python cover.py VOICE.mp3 OUT.jpg "line 1" "line 2" : big face, strong look, huge words, blue = story series."""
import sys,numpy as np,cv2,derby as d,bog
from PIL import Image,ImageDraw
f=bog.frame(1.,o=.10,wide=0,sm=-.35,br=(2.1,.2),nod=-.5,gaze=0); w=1090; s=1080/w; cx=735; x0=cx-w/2; y0=562-330/s; f=cv2.warpAffine(f,np.float32([[s,0,-x0*s],[0,s,-y0*s]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
l=f.mean(-1,keepdims=True); f=(l+(f-l)*.95)*np.array([1.10,1.015,.945],np.float32); yy=np.mgrid[0:1920,0:1080][0].astype(np.float32); k=np.clip((yy-1080)/420,0,1)[...,None]*.88; f=f*(1-k)+np.array([.42,.17,.04],np.float32)*k; k=np.clip((260-yy)/260,0,1)[...,None]*.6; f=f*(1-k)+np.array([.30,.12,.03],np.float32)*k
im=Image.fromarray((np.clip(f,0,1)*255).astype(np.uint8)[...,::-1]); g=ImageDraw.Draw(im)
for t,z,y,c in ((sys.argv[3],340,1150,(255,205,40)),(sys.argv[4],210,1465,(255,255,255))):
    while g.textlength(t,font=d.font(z))>940: z-=6
    F=d.font(z); W=g.textlength(t,font=F); d.put(g,540+W/2,y-z*.2,t,F,fill=c,stroke_width=16,stroke_fill=(8,12,28))
im.save(sys.argv[2],quality=93)
