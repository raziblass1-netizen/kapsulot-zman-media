"""Image generator for @kapsulot.zman.
Post (1080x1350):  python3 tools/make.py post  OUT.jpg "קפסולה מס' N" "כותרת" "פסקה 1" ["פסקה 2" ...]
Story (1080x1920): python3 tools/make.py story OUT.jpg "תווית עליונה" "טקסט ראשי" ["טקסט משני"]
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__))
FB=os.path.join(HERE,"fonts","LiberationSans-Bold.ttf"); FR=os.path.join(HERE,"fonts","LiberationSans-Regular.ttf")
BG="#14213d"; GLOW="#2b3d66"; GOLD="#e9b949"; SAND="#f4d58d"; WHITE="#ffffff"
def F(p,s): return ImageFont.truetype(p,s)
import re
EMOJI=re.compile('[\U0001F000-\U0001FFFF\u2600-\u27BF\u2300-\u23FF\uFE0F]')
def wrap(d,text,f,maxw):
    text=EMOJI.sub('',text).strip(); out=[]
    for para in text.split("\n"):
        cur=""
        for w in para.split():
            t=(cur+" "+w).strip()
            if d.textlength(t,font=f,direction="rtl")<=maxw: cur=t
            else: out.append(cur); cur=w
        out.append(cur)
    return out
def base(W,H):
    img=Image.new("RGB",(W,H),BG)
    g=Image.new("L",(W,H),0); ImageDraw.Draw(g).ellipse((W*0.08,H*0.15,W*0.92,H*0.8),fill=80)
    img.paste(Image.new("RGB",(W,H),GLOW),(0,0),g.filter(ImageFilter.GaussianBlur(170)))
    d=ImageDraw.Draw(img); d.rectangle((48,48,W-48,H-48),outline=GOLD,width=4); return img,d
def hourglass(d,cx,cy,s=1.0):
    a,b=40*s,55*s
    d.line((cx-a,cy-b,cx+a,cy-b),fill=GOLD,width=int(6*s)); d.line((cx-a,cy+b,cx+a,cy+b),fill=GOLD,width=int(6*s))
    d.polygon([(cx-32*s,cy-b),(cx+32*s,cy-b),(cx+4*s,cy),(cx+32*s,cy+b),(cx-32*s,cy+b),(cx-4*s,cy)],outline=GOLD,width=3)
    d.polygon([(cx-26*s,cy+b-3),(cx+26*s,cy+b-3),(cx,cy+25*s)],fill=SAND)
def block(d,lines,f,color,x,y,lh):
    for ln in lines: d.text((x,y),ln,font=f,fill=color,anchor="mm",direction="rtl"); y+=lh
    return y
def post(out,kicker,title,body):
    W,H=1080,1350; img,d=base(W,H); cx=W//2
    d.text((cx,150),kicker,font=F(FB,44),fill=GOLD,anchor="mm",direction="rtl"); d.line((cx-90,195,cx+90,195),fill=GOLD,width=3)
    y=block(d,wrap(d,title,F(FB,78),880),F(FB,78),WHITE,cx,300,96)+50
    fb=F(FR,48)
    for p in body: y=block(d,wrap(d,p,fb,860),fb,SAND,cx,y,66)+28
    if y>H-330: raise SystemExit(f"TEXT TOO LONG: ends at y={y}, max {H-330}. Shorten it.")
    hourglass(d,cx,H-230); d.text((cx,H-110),"@kapsulot.zman",font=F(FB,40),fill=GOLD,anchor="mm")
    img.save(out,quality=92)
def story(out,label,main,sub=None):
    W,H=1080,1920; img,d=base(W,H); cx=W//2
    hourglass(d,cx,300,1.3)
    d.text((cx,470),label,font=F(FB,56),fill=GOLD,anchor="mm",direction="rtl"); d.line((cx-110,525,cx+110,525),fill=GOLD,width=3)
    fm=F(FB,84); ml=wrap(d,main,fm,900); fs=F(FR,54); sl=wrap(d,sub,fs,880) if sub else []
    total=len(ml)*104+(40+len(sl)*72 if sl else 0)
    y=max(640,(H-total)//2)
    y=block(d,ml,fm,WHITE,cx,y,104)+40
    if sl: y=block(d,sl,fs,SAND,cx,y,72)
    if y>H-260: raise SystemExit(f"TEXT TOO LONG: ends at y={y}, max {H-260}. Shorten it.")
    d.text((cx,H-170),"@kapsulot.zman",font=F(FB,44),fill=GOLD,anchor="mm")
    img.save(out,quality=92)
if __name__=="__main__":
    kind,out,*a=sys.argv[1:]
    if kind=="post": post(out,a[0],a[1],a[2:])
    elif kind=="story": story(out,a[0],a[1],a[2] if len(a)>2 else None)
