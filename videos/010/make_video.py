"""Video 010 – שוד היהלומים באנטוורפן 2003 והכריך."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "אנטוורפן, בלגיה: כספת מתחת לאדמה",
    3: "2003: גנבים מאיטליה בלילה",
    4: "יותר מ-100 מיליון דולר!",
    5: "בזבל: מעטפות... וכריך סלמי",
    6: "DNA על הכריך – נתפס!",
}
COVER = ("100 מיליון", "דולר ביהלומים – השוד הכי גדול", "נתפס בגלל כריך!", "השודים הכי מטורפים")
THIEF = (35, 38, 48); COP = (30, 60, 140)

def diamond(d, x, y, s=1.0, col=(170, 230, 255)):
    pts = [(x - 40 * s, y - 15 * s), (x - 20 * s, y - 35 * s), (x + 20 * s, y - 35 * s), (x + 40 * s, y - 15 * s), (x, y + 40 * s)]
    d.polygon(pts, fill=col, outline=(80, 150, 200))
    d.line((x - 40 * s, y - 15 * s, x + 40 * s, y - 15 * s), fill=(80, 150, 200), width=max(1, int(3 * s)))
    d.polygon([(x - 12 * s, y - 30 * s), (x + 2 * s, y - 30 * s), (x - 18 * s, y - 18 * s)], fill=WHITE)

def sandwich(d, x, y, s=1.0):
    d.chord((x - 110 * s, y - 70 * s, x + 110 * s, y + 10 * s), 180, 360, fill=(220, 170, 100))
    d.rectangle((x - 105 * s, y - 32 * s, x + 105 * s, y - 18 * s), fill=(110, 190, 80))
    d.rectangle((x - 108 * s, y - 20 * s, x + 108 * s, y), fill=(200, 70, 70))
    for i in range(5): d.ellipse((x - 90 * s + i * 40 * s, y - 18 * s, x - 70 * s + i * 40 * s, y - 2 * s), fill=(240, 200, 200))
    d.rounded_rectangle((x - 110 * s, y, x + 110 * s, y + 30 * s), radius=int(12 * s), fill=(210, 160, 90))
    d.ellipse((x + 50 * s, y - 80 * s, x + 140 * s, y + 40 * s), fill=BG_BITE)  # bite

BG_BITE = None
def sandwich_on(d, x, y, s, bg):
    global BG_BITE; BG_BITE = bg; sandwich(d, x, y, s)

def vault(d, x, y, s=1.0, open_=0.0):
    d.ellipse((x - 230 * s, y - 230 * s, x + 230 * s, y + 230 * s), fill=(60, 64, 72))
    if open_ > 0:
        d.ellipse((x - 200 * s, y - 200 * s, x + 200 * s, y + 200 * s), fill=(20, 20, 26))
        for i in range(3):
            for j in range(3):
                bx = x - 110 * s + j * 80 * s; by = y - 110 * s + i * 80 * s
                d.rectangle((bx, by, bx + 60 * s, by + 60 * s), fill=(150, 130, 70), outline=(90, 75, 40), width=3)
        dx = x + 200 * s + 120 * s * open_
        d.ellipse((dx - 200 * s * (1 - 0.6 * open_), y - 200 * s, dx + 200 * s * (1 - 0.6 * open_), y + 200 * s), fill=(150, 155, 165), outline=(90, 95, 105), width=8)
    else:
        d.ellipse((x - 200 * s, y - 200 * s, x + 200 * s, y + 200 * s), fill=(150, 155, 165), outline=(90, 95, 105), width=8)
        d.ellipse((x - 70 * s, y - 70 * s, x + 70 * s, y + 70 * s), outline=(80, 85, 95), width=int(14 * s))
        for a in range(0, 360, 60):
            r = math.radians(a)
            d.line((x, y, x + math.cos(r) * 110 * s, y + math.sin(r) * 110 * s), fill=(80, 85, 95), width=int(12 * s))

def camera(d, x, y, s=1.0, t=0.0):
    d.rectangle((x - 50 * s, y - 25 * s, x + 30 * s, y + 25 * s), fill=(220, 220, 225))
    d.polygon([(x + 30 * s, y - 15 * s), (x + 60 * s, y - 25 * s), (x + 60 * s, y + 25 * s), (x + 30 * s, y + 15 * s)], fill=(180, 180, 190))
    if int(t * 2) % 2 == 0: d.ellipse((x - 40 * s, y - 15 * s, x - 25 * s, y), fill=(255, 40, 40))

def make_cover(t=0.0):
    im = night_room_bg(); d = ImageDraw.Draw(im)
    vault(d, 540, 1150, 1.0, open_=1.0)
    for i in range(8):
        a = t * 1.2 + i * 0.8
        diamond(d, 540 + math.cos(a) * 380, 1100 + math.sin(a) * 140, 0.9)
    sandwich_on(d, 540, 1450, 1.0, (40, 34, 38))
    return cover(cinematic(im, light=(540, 1200)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 7:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        sandwich_on(d, 330, 1580, 0.7, (21, 34, 63)); diamond(d, 520, 1560, 0.8)
        return im
    if k == 2:
        im = vgrad((120, 170, 220), (180, 210, 235)); d = ImageDraw.Draw(im)
        d.rectangle((0, 560, W, H), fill=(110, 85, 60))
        for i in range(6): d.rectangle((60 + i * 170, 260 - (i % 3) * 60, 200 + i * 170, 560), fill=(170 + i * 8, 160, 150), outline=(120, 110, 100), width=4)
        d.rectangle((0, 560, W, 600), fill=(80, 80, 85))
        vault(d, 540, 1000, 1.0)
        camera(d, 200, 700, 1.0, t); camera(d, 880, 700, 1.0, t)
        for i in range(4):
            yy = 1260 + i * 30
            if p > 0.3: d.line((140, yy, 940, yy), fill=(255, 40, 40), width=3)
        d.text((540, 640), "↓ מתחת לאדמה ↓", font=ImageFont.truetype(FB, 52), fill=WHITE, anchor="mm", direction="rtl")
        return im
    if k == 3:
        im = night_room_bg(); d = ImageDraw.Draw(im)
        vault(d, 680, 1000, 1.0, open_=ease(max(0, (p - 0.4) / 0.6)))
        for i in range(3):
            x = 120 + i * 110 + 60 * ease(min(1, p * 2))
            person(d, x, 1290, 0.9, t + i, body=THIEF, hair="dark", arms="point" if i == 2 else "down")
            d.rectangle((x - 40, 1060 - 12, x + 40, 1060 + 6), fill=(20, 20, 20))  # eye mask band
        bubble(d, 260, 760, "שששש...", 0.8, col=(220, 235, 255))
        return im
    if k == 4:
        im = night_room_bg(); d = ImageDraw.Draw(im)
        vault(d, 760, 950, 0.8, open_=1.0)
        d.polygon([(160, 1290), (420, 1290), (380, 1050), (200, 1050)], fill=(60, 50, 40))  # sack
        for i in range(int(12 * ease(p))):
            q = ((t * 1.3 + i * 0.37) % 1)
            x = 760 - (760 - 290) * q; y = 950 - math.sin(q * math.pi) * 300 + (1050 - 950) * q
            diamond(d, x, y, 0.6)
        val = "$" + "{:,}".format(int(100_000_000 * ease(p) ** 2))
        d.rounded_rectangle((180, 330, 900, 470), radius=40, fill=GOLD)
        d.text((540, 400), val, font=ImageFont.truetype(FB, 84), fill=NAVY, anchor="mm")
        return im
    if k == 5:
        bgc = (120, 170, 110)
        im = day_bg(); d = ImageDraw.Draw(im)
        for i in range(10): d.rectangle((40 + i * 105, 980, 60 + i * 105, 1260), fill=(140, 100, 60))
        d.rectangle((0, 1040, W, 1060), fill=(140, 100, 60))
        person(d, 860, 1290, 1.1, t, body=(120, 90, 70), hair="none", face="sad", arms="point")
        bubble(d, 860, 740, "מי זרק פה זבל?!", 0.8, col=(255, 225, 225))
        d.ellipse((260, 1050, 520, 1290), fill=(40, 40, 45))  # trash bag
        if p > 0.35:
            for i in range(3):
                d.rectangle((150 + i * 70, 880 - i * 30, 260 + i * 70, 950 - i * 30), fill=(250, 245, 230), outline=(150, 130, 100), width=3)
        if p > 0.6:
            q = ease(min(1, (p - 0.6) * 4))
            sandwich_on(d, 420, 900 - 120 * q, 1.0, (150, 200, 235))
            return punch(im, 1 + 0.2 * q, 480, 860, shake=8 * (1 - q), t=t)
        return im
    if k == 6:
        im = cell_bg() if False else vgrad((40, 50, 80), (25, 30, 50)); d = ImageDraw.Draw(im)
        person(d, 220, 1290, 1.15, t, body=COP, hair="dark", arms="point")
        d.chord((165, 1015, 275, 1075), 180, 360, fill=(20, 30, 80))
        sandwich_on(d, 620, 950, 1.1, (32, 40, 65))
        gx = 620 + math.sin(t * 2) * 80
        d.ellipse((gx - 130, 830, gx + 130, 1090), outline=(200, 170, 90), width=20)
        d.line((gx + 95, 1055, gx + 210, 1170), fill=(200, 170, 90), width=28)
        if p > 0.3: d.text((620, 620), "DNA", font=ImageFont.truetype(FB, 150), fill=(120, 230, 140), anchor="mm")
        if p > 0.65:
            d.rounded_rectangle((300, 380, 780, 520), radius=20, outline=(220, 40, 40), width=12)
            d.text((540, 450), "נתפס!", font=ImageFont.truetype(FB, 100), fill=(220, 40, 40), anchor="mm", direction="rtl")
            return punch(im, 1 + 0.15 * ease(min(1, (p - 0.65) * 5)), 540, 600)
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 8):
            im = scene(k, 4.0, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
            im.resize((360, 640)).save(f"/tmp/f010_{k}.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "010.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
