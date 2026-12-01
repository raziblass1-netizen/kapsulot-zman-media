from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
W,H=1080,1350
BG="#14213d"; GOLD="#e9b949"; SAND="#f4d58d"; WHITE="#f5f1e6"
FB="/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"; FR="/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
def font(p,s): return ImageFont.truetype(p,s)
def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f,direction="rtl")<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def make(out, kicker, title, body, footer="@kapsulot.zman"):
    img=Image.new("RGB",(W,H),BG)
    g=Image.new("L",(W,H),0); ImageDraw.Draw(g).ellipse((90,200,990,1100),fill=80)
    img.paste(Image.new("RGB",(W,H),"#2b3d66"),(0,0),g.filter(ImageFilter.GaussianBlur(160)))
    d=ImageDraw.Draw(img)
    d.rectangle((50,50,W-50,H-50),outline=GOLD,width=4)
    fk=font(FB,46); d.text((W//2,150),kicker,font=fk,fill=GOLD,anchor="mm",direction="rtl")
    d.line((W//2-90,195,W//2+90,195),fill=GOLD,width=3)
    ft=font(FB,84); y=300
    for ln in wrap(d,title,ft,880):
        d.text((W//2,y),ln,font=ft,fill=WHITE,anchor="mm",direction="rtl"); y+=100
    y+=40; fb=font(FR,52)
    for para in body:
        for ln in wrap(d,para,fb,860):
            d.text((W//2,y),ln,font=fb,fill=SAND,anchor="mm",direction="rtl"); y+=70
        y+=30
    cx,cy=W//2,H-230
    d.line((cx-40,cy-55,cx+40,cy-55),fill=GOLD,width=6); d.line((cx-40,cy+55,cx+40,cy+55),fill=GOLD,width=6)
    d.polygon([(cx-32,cy-55),(cx+32,cy-55),(cx+4,cy),(cx+32,cy+55),(cx-32,cy+55),(cx-4,cy)],outline=GOLD,width=3)
    d.polygon([(cx-26,cy+52),(cx+26,cy+52),(cx,cy+25)],fill=SAND)
    d.text((W//2,H-110),"⏳ "+footer if False else footer,font=font(FB,40),fill=GOLD,anchor="mm")
    img.save(out,quality=92)
if __name__=="__main__":
    make(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4:])
