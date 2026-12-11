import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R="/home/claude/kapsulot-zman-media/"
FB=R+"tools/fonts/LiberationSans-Bold.ttf"; FR=R+"tools/fonts/LiberationSans-Regular.ttf"
W,H=2560,1440; GOLD=(233,185,73); SAND=(242,212,142); WHITE=(255,255,255)
cx,cy=W//2,H//2
# background: navy radial glow + faint grid of "time" rings
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
d=np.sqrt(((xx-cx)/1300)**2+((yy-cy)/700)**2)
top=np.array((30,48,88),np.float32); bot=np.array((10,16,34),np.float32)
a=top*(1-np.clip(d,0,1))[...,None]+bot*np.clip(d,0,1)[...,None]
a+=np.random.RandomState(3).normal(0,2.2,(H,W,1))
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGBA")
lay=Image.new("RGBA",(W,H),(0,0,0,0)); L=ImageDraw.Draw(lay)
# faint concentric clock rings + tick marks behind the center
for r,al in ((520,40),(640,28),(780,18)):
    L.ellipse((cx-r,cy-r,cx+r,cy+r),outline=GOLD+(al,),width=3)
for i in range(60):
    t=i/60*2*math.pi; r1=640; r2=640+(34 if i%5==0 else 16)
    L.line((cx+r1*math.cos(t),cy+r1*math.sin(t),cx+r2*math.cos(t),cy+r2*math.sin(t)),fill=GOLD+(55 if i%5==0 else 30,),width=4 if i%5==0 else 2)
# side silhouettes (history through time), outline gold, low alpha
g=GOLD+(70,); w=5
def pyramid(x,y,s): L.polygon([(x-160*s,y),(x,y-170*s),(x+160*s,y)],outline=g,width=w); L.line((x,y-170*s,x+40*s,y),fill=g,width=3)
def column(x,y,s):
    L.rectangle((x-55*s,y-300*s,x+55*s,y-280*s),outline=g,width=w); L.rectangle((x-45*s,y-280*s,x+45*s,y-20*s),outline=g,width=w)
    for k in (-22,0,22): L.line((x+k*s,y-270*s,x+k*s,y-30*s),fill=g,width=3)
    L.rectangle((x-60*s,y-20*s,x+60*s,y),outline=g,width=w)
def eiffel(x,y,s):
    L.line((x-120*s,y,x-8*s,y-380*s),fill=g,width=w); L.line((x+120*s,y,x+8*s,y-380*s),fill=g,width=w)
    L.line((x-75*s,y-140*s,x+75*s,y-140*s),fill=g,width=w); L.line((x-40*s,y-260*s,x+40*s,y-260*s),fill=g,width=w)
    L.arc((x-70*s,y-80*s,x+70*s,y+60*s),180,360,fill=g,width=w); L.line((x,y-380*s,x,y-430*s),fill=g,width=w)
def rocket(x,y,s):
    L.polygon([(x,y-330*s),(x+45*s,y-230*s),(x+45*s,y-60*s),(x-45*s,y-60*s),(x-45*s,y-230*s)],outline=g,width=w)
    L.polygon([(x-45*s,y-140*s),(x-95*s,y-40*s),(x-45*s,y-60*s)],outline=g,width=w)
    L.polygon([(x+45*s,y-140*s),(x+95*s,y-40*s),(x+45*s,y-60*s)],outline=g,width=w)
    L.ellipse((x-20*s,y-220*s,x+20*s,y-180*s),outline=g,width=w)
    for k in (-20,0,20): L.line((x+k*s,y-55*s,x+k*s*1.4,y-5*s),fill=g,width=3)
def plane(x,y,s):
    L.rounded_rectangle((x-210*s,y-28*s,x+210*s,y+28*s),radius=int(28*s),outline=g,width=w)
    L.polygon([(x-30*s,y-20*s),(x+60*s,y-150*s),(x+100*s,y-150*s),(x+50*s,y-20*s)],outline=g,width=w)
    L.polygon([(x-30*s,y+20*s),(x+60*s,y+150*s),(x+100*s,y+150*s),(x+50*s,y+20*s)],outline=g,width=w)
    L.polygon([(x-200*s,y-20*s),(x-235*s,y-100*s),(x-205*s,y-100*s),(x-160*s,y-20*s)],outline=g,width=w)
def diamond(x,y,s):
    P=[(x-90*s,y-60*s),(x-50*s,y-110*s),(x+50*s,y-110*s),(x+90*s,y-60*s),(x,y+60*s)]
    L.polygon(P,outline=g,width=w); L.line((x-90*s,y-60*s,x+90*s,y-60*s),fill=g,width=3)
    L.line((x-50*s,y-110*s,x-25*s,y-60*s,x,y+60*s,x+25*s,y-60*s,x+50*s,y-110*s),fill=g,width=3)
gy=H-250
pyramid(190,gy,1.05); column(440,gy,0.95); diamond(820,430,0.9)
eiffel(2140,gy,0.95); rocket(2400,gy,0.95); plane(1830,420,0.75)
im=Image.alpha_composite(im,lay)
# hourglass from profile, round-cropped
pf=Image.open(R+"profile.jpg").convert("RGB").resize((290,290),Image.LANCZOS)
m=Image.new("L",(290*4,290*4),0); ImageDraw.Draw(m).ellipse((10,10,290*4-10,290*4-10),fill=255); m=m.resize((290,290),Image.LANCZOS)
glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((cx+455-200,cy-200,cx+455+200,cy+200),fill=GOLD+(70,))
glow=glow.filter(ImageFilter.GaussianBlur(60)); im=Image.alpha_composite(im,glow)
# layout inside safe area 1546x423 (y 508..932)
D=ImageDraw.Draw(im)
im.paste(pf,(cx+455-145,cy-145),m)
def txt(xy,s,f,fill,stroke=0,anchor="mm"):
    D.text(xy,s,font=f,fill=fill,anchor=anchor,direction="rtl",stroke_width=stroke,stroke_fill=(8,12,28))
tx=cx-150
txt((tx,cy-80),"קפסולות זמן",ImageFont.truetype(FB,150),GOLD,6)
txt((tx,cy+50),"הסיפורים הכי מטורפים בהיסטוריה",ImageFont.truetype(FB,58),WHITE,4)
f=ImageFont.truetype(FB,46); s="סיפור חדש כל יום – בדקה אחת"; bw=D.textlength(s,font=f)+80
D.rounded_rectangle((tx-bw/2,cy+120,tx+bw/2,cy+190),radius=35,fill=GOLD)
txt((tx,cy+155),s,f,(20,33,61))
im.convert("RGB").save(sys.argv[1],quality=95)
