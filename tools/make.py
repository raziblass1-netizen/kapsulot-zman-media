"""Image generator for @kapsulot.zman.
Post (1080x1350):  python3 tools/make.py post  OUT.jpg "קפסולה מס' N" "כותרת" "פסקה 1" ["פסקה 2" ...] [--art NAME]
  --art NAME adds a cartoon illustration at the bottom (see draw_art for names). Use it on every post.
Story (1080x1920): python3 tools/make.py story OUT.jpg "תווית עליונה" "טקסט ראשי" ["טקסט משני"] [--art NAME]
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
def draw_art(img, name, cx, cy, s=1.0):
    """Cartoon illustration for posts/stories. name = a prop from build_video_mascot.prop
    (monalisa, question, storm, tree, stones, sheep, pencil, crown, castle, ship, elephant, bird, pig, bucket, tank, rabbit,
    clock, scroll, globe, lightbulb) or an anim_lib figure: soldier, farmer, admiral, warship, plane, truck, cyclist, painter, pig2."""
    import sys as _s; _s.path.insert(0, HERE)
    from PIL import ImageDraw as _D
    d=_D.Draw(img)
    if name=="monalisa":
        # gold museum frame with a simple cartoon portrait (public-domain painting, 1503)
        s=s*0.6
        w,h=170*s,215*s
        d.rectangle((cx-w-22*s,cy-h-22*s,cx+w+22*s,cy+h+22*s),fill=(201,150,50),outline=(120,80,20),width=int(6*s))
        d.rectangle((cx-w,cy-h,cx+w,cy+h),fill=(120,140,95))
        d.rectangle((cx-w,cy-h*0.1,cx+w,cy+h),fill=(95,110,70))
        d.ellipse((cx-w*0.95,cy-h*0.35,cx-w*0.35,cy+h*0.05),fill=(140,160,140))
        d.ellipse((cx+w*0.35,cy-h*0.45,cx+w*0.95,cy-h*0.05),fill=(140,160,140))
        d.ellipse((cx-118*s,cy-140*s,cx+118*s,cy+90*s),fill=(55,35,22))  # hair
        d.polygon([(cx-150*s,cy+h),(cx+150*s,cy+h),(cx+100*s,cy+60*s),(cx-100*s,cy+60*s)],fill=(45,40,30))  # dress
        d.ellipse((cx-72*s,cy-120*s,cx+72*s,cy+50*s),fill=(225,190,140))  # face
        d.ellipse((cx-40*s,cy-60*s,cx-22*s,cy-46*s),fill=(50,35,25)); d.ellipse((cx+22*s,cy-60*s,cx+40*s,cy-46*s),fill=(50,35,25))
        d.arc((cx-30*s,cy-15*s,cx+30*s,cy+15*s),20,160,fill=(150,80,60),width=int(5*s))  # smile
        d.ellipse((cx-60*s,cy+140*s,cx+60*s,cy+185*s),fill=(225,190,140))  # hands
        return
    if name in ("soldier","farmer","admiral","warship","plane","truck","cyclist","painter","pig2"):
        import anim_lib as A
        if name=="soldier": A.soldier(d,cx,cy+120*s,s)
        elif name=="farmer": A.farmer(d,cx,cy+120*s,s)
        elif name=="admiral": A.admiral(d,cx,cy+120*s,s)
        elif name=="warship": A.warship(d,cx,cy+60*s,0.7*s)
        elif name=="plane": A.plane(d,cx,cy,s)
        elif name=="truck": A.truck_speaker(d,cx,cy+80*s,0.8*s,waves=False)
        elif name=="cyclist": A.cyclist(d,cx,cy+120*s,0.7*s)
        elif name=="painter": A.painter(d,cx-120*s,cy+150*s,0.7*s)
        elif name=="pig2": A.pig(d,cx,cy+80*s,0.8*s)
    else:
        from build_video_mascot import prop
        prop(d,name,cx,cy,s,1.0)

ART=None
def post(out,kicker,title,body):
    W,H=1080,1350; img,d=base(W,H); cx=W//2
    d.text((cx,150),kicker,font=F(FB,44),fill=GOLD,anchor="mm",direction="rtl"); d.line((cx-90,195,cx+90,195),fill=GOLD,width=3)
    y=block(d,wrap(d,title,F(FB,78),880),F(FB,78),WHITE,cx,300,96)+50
    fb=F(FR,48)
    for p in body: y=block(d,wrap(d,p,fb,860),fb,SAND,cx,y,66)+28
    if y>H-330: raise SystemExit(f"TEXT TOO LONG: ends at y={y}, max {H-330}. Shorten it.")
    if ART:
        if y>H-420: raise SystemExit(f"TEXT TOO LONG for art: ends at y={y}, max {H-420}. Shorten it.")
        top,bot=y+10,H-170; avail=bot-top
        sc=max(0.9,min(1.9,avail/300)); acy=(top+bot)//2
        r=int(min(avail*0.48,330))
        disk=Image.new("L",(W,H),0); ImageDraw.Draw(disk).ellipse((cx-r,acy-r,cx+r,acy+r),fill=70)
        img.paste(Image.new("RGB",(W,H),(52,74,122)),(0,0),disk.filter(ImageFilter.GaussianBlur(25)))
        d=ImageDraw.Draw(img)
        draw_art(img,ART,cx,acy,sc)
    else:
        hourglass(d,cx,H-230)
    d.text((cx,H-110),"@kapsulot.zman",font=F(FB,40),fill=GOLD,anchor="mm")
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
    if ART and y<H-560:
        top,bot=y+20,H-240; acy=(top+bot)//2; sc=max(1.0,min(1.9,(bot-top)/300)); r=int(min((bot-top)*0.48,380))
        disk=Image.new("L",(W,H),0); ImageDraw.Draw(disk).ellipse((cx-r,acy-r,cx+r,acy+r),fill=70)
        img.paste(Image.new("RGB",(W,H),(52,74,122)),(0,0),disk.filter(ImageFilter.GaussianBlur(25)))
        draw_art(img,ART,cx,acy,sc); d=ImageDraw.Draw(img)
    d.text((cx,H-170),"@kapsulot.zman",font=F(FB,44),fill=GOLD,anchor="mm")
    img.save(out,quality=92)
if __name__=="__main__":
    args=sys.argv[1:]
    if "--art" in args:
        i=args.index("--art"); ART=args[i+1]; del args[i:i+2]
    kind,out,*a=args
    if kind=="post": post(out,a[0],a[1],a[2:])
    elif kind=="story": story(out,a[0],a[1],a[2] if len(a)>2 else None)
