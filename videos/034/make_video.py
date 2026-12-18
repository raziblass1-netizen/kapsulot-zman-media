"""Video 034 (short) – למה הדובי נקרא "טדי".
נובמבר 1902 (14.11), ליד אונוורד, מיסיסיפי: הנשיא תאודור רוזוולט לא מצא דוב בציד. העוזרים קשרו דוב שחור זקן (כ-235 פאונד) לעץ ערבה;
רוזוולט סירב לירות – "לא ספורטיבי" (NPS; Smithsonian 2025). קליפורד ברימן צייר את זה ב"וושינגטון פוסט" 16.11.1902.
מוריס ורוז מיכטום, מהגרים יהודים מרוסיה עם חנות ממתקים בברוקלין, תפרו דובון ("Teddy's Bear"), קיבלו רשות מרוזוולט להשתמש בשם
(JVL: הוא כתב שהוא בספק אם השם יעזור, אבל הם רשאים). מכאן נולדה חברת Ideal Toy. טדי = כינוי של תאודור.
בלי ציור של רובה או פגיעה בדוב."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "לדובי שלכם יש שם של נשיא",
    2: "1902: הנשיא יוצא לצוד דוב",
    3: "והוא מסרב: \"זה לא הוגן!\"",
    4: "\"הדוב של טדי\"",
    5: "טדי = תאודור רוזוולט",
}
COVER = ("1902", "הנשיא סירב לירות בדוב", "וככה נולד הדובי", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
KHAKI = (150, 128, 82); BROWN = (150, 95, 50); BROWN_L = (205, 160, 110); BLACKB = (40, 36, 38); TAN = (170, 130, 90)
RED2 = (215, 45, 45); PAPER = (240, 232, 210); PINK = (190, 80, 110)


def tag(d, text, y=330):
    f = F(60); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 48, W / 2 + w / 2, y + 48), radius=48, fill=GOLD)
    d.text((W / 2, y), text, font=f, fill=NAVY, anchor="mm", direction="rtl")


def lift(im, g=1.35):
    return im.point(lambda v: min(255, int(v * g + 8)))


def big(d, text, x, y, size=120, col=GOLD, rtl=True):
    kw = {"direction": "rtl"} if rtl else {}
    d.text((x, y), text, font=F(size), fill=col, anchor="mm", stroke_width=7, stroke_fill=NAVY, **kw)


def forest_bg(t=0.0):
    im = vgrad((14, 24, 30), (34, 46, 36)); d = ImageDraw.Draw(im)
    for i, x in enumerate(range(-60, W + 120, 150)):
        h = 520 + (i * 97) % 260; c = (22 + i % 3 * 4, 38 + i % 2 * 6, 30)
        d.rectangle((x + 50, 1380 - h + 200, x + 80, 1380), fill=(30, 26, 22))
        for k in range(4):
            yy = 1380 - h + k * 110
            d.polygon([(x + 65, yy), (x - 20 - k * 12, yy + 220), (x + 150 + k * 12, yy + 220)], fill=c)
    d.rectangle((0, 1380, W, H), fill=(36, 44, 30))
    return im


def teddy(d, x, y, s=1.0, col=BROWN, muzzle=BROWN_L, face="smile", t=0.0, wave=False):
    """sitting bear, x,y = bottom center"""
    bx, by = x, y - 120 * s
    for sx in (-1, 1):  # legs
        d.ellipse((bx + sx * 70 * s - 45 * s, y - 70 * s, bx + sx * 70 * s + 45 * s, y + 10 * s), fill=col)
        d.ellipse((bx + sx * 70 * s - 25 * s, y - 45 * s, bx + sx * 70 * s + 25 * s, y - 5 * s), fill=muzzle)
    d.ellipse((bx - 90 * s, by - 100 * s, bx + 90 * s, by + 110 * s), fill=col)  # body
    d.ellipse((bx - 55 * s, by - 50 * s, bx + 55 * s, by + 80 * s), fill=muzzle)
    a = math.sin(t * 6) * 25 if wave else 0
    for sx in (-1, 1):  # arms
        ay = by - 40 * s - (a * s if sx == 1 else 0)
        d.ellipse((bx + sx * 85 * s - 32 * s, ay - 20 * s, bx + sx * 85 * s + 32 * s, ay + 90 * s), fill=col)
    hx, hy = x, by - 150 * s
    for sx in (-1, 1):
        d.ellipse((hx + sx * 62 * s - 30 * s, hy - 92 * s, hx + sx * 62 * s + 30 * s, hy - 32 * s), fill=col)
        d.ellipse((hx + sx * 62 * s - 16 * s, hy - 78 * s, hx + sx * 62 * s + 16 * s, hy - 46 * s), fill=muzzle)
    d.ellipse((hx - 80 * s, hy - 75 * s, hx + 80 * s, hy + 75 * s), fill=col)
    d.ellipse((hx - 38 * s, hy + 5 * s, hx + 38 * s, hy + 60 * s), fill=muzzle)
    d.ellipse((hx - 14 * s, hy + 10 * s, hx + 14 * s, hy + 28 * s), fill=INK)
    for sx in (-1, 1):
        d.ellipse((hx + sx * 30 * s - 9 * s, hy - 28 * s, hx + sx * 30 * s + 9 * s, hy - 10 * s), fill=INK)
    if face == "sad":
        d.arc((hx - 16 * s, hy + 40 * s, hx + 16 * s, hy + 56 * s), 200, 340, fill=INK, width=max(2, int(4 * s)))
    else:
        d.arc((hx - 16 * s, hy + 28 * s, hx + 16 * s, hy + 50 * s), 20, 160, fill=INK, width=max(2, int(4 * s)))


def roosevelt(d, x, y, s, t, arms="down", face="smile"):
    person(d, x, y, s, t, body=KHAKI, hair="dark", arms=arms, face=face)
    hx, hy = x, y - 205 * s
    d.ellipse((hx - 24 * s, hy + 4 * s, hx + 24 * s, hy + 18 * s), fill=(60, 45, 35))  # big mustache
    for sx in (-1, 1):  # round glasses
        d.ellipse((hx + sx * 13 * s - 12 * s, hy - 11 * s, hx + sx * 13 * s + 12 * s, hy + 13 * s), outline=INK, width=max(2, int(3 * s)))
    d.ellipse((hx - 62 * s, hy - 40 * s, hx + 62 * s, hy - 24 * s), fill=(110, 90, 60))  # hat brim
    d.rounded_rectangle((hx - 36 * s, hy - 74 * s, hx + 36 * s, hy - 30 * s), radius=int(10 * s), fill=(110, 90, 60))
    d.rectangle((hx - 36 * s, hy - 44 * s, hx + 36 * s, hy - 34 * s), fill=(70, 55, 40))


def tree(d, x, y, s=1.0):
    d.rectangle((x - 40 * s, y - 640 * s, x + 40 * s, y), fill=(70, 52, 36))
    for dx, dy, r in ((0, -720, 200), (-150, -620, 140), (150, -620, 140), (-80, -840, 130), (90, -830, 130)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=(40, 70, 44))


def make_cover(t=0.0):
    im = forest_bg(t); d = ImageDraw.Draw(im)
    teddy(d, 540, 1400 - 6 * math.sin(t * 2), 1.15, face="smile", t=t)
    return cover(lift(cinematic(im, light=(540, 1080))), *COVER)


def shop_bg():
    im = vgrad((40, 30, 34), (60, 44, 40)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1380, W, H), fill=(80, 60, 48))
    d.rectangle((90, 430, 990, 1240), fill=(25, 40, 60), outline=(150, 110, 60), width=22)  # shop window
    d.rectangle((90, 430, 990, 520), fill=(150, 110, 60))
    d.text((540, 475), "CANDY · BROOKLYN", font=F(52), fill=PAPER, anchor="mm")
    for k in range(6):  # candy jars
        x = 160 + k * 140
        d.rounded_rectangle((x, 1100, x + 90, 1230), radius=20, fill=(200, 210, 220), outline=INK, width=3)
        d.ellipse((x + 15, 1150, x + 75, 1210), fill=[(220, 70, 70), (240, 200, 60), (90, 170, 90)][k % 3])
    return im


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:  # Roosevelt walks through the forest, searching - no bear
        im = forest_bg(t); d = ImageDraw.Draw(im)
        tag(d, "1902 · מיסיסיפי, ארה\"ב", 330)
        x = 160 + 600 * ease(min(1, p * 1.3))
        roosevelt(d, x, 1380 - abs(math.sin(t * 8)) * 10 * (p < 0.77), 1.35, t, arms="point" if p > 0.5 else "down", face="smile" if p < 0.5 else "sad")
        if p > 0.45:
            big(d, "?", 300 + 30 * math.sin(t * 3), 760, 200, WHITE, rtl=False)
            big(d, "אין דוב", 540, 560, 110, GOLD)
        im = lift(cinematic(im, light=(int(x), 1050)), 1.7)
        return im
    if k == 3:  # tied old bear, the president says NO
        im = forest_bg(t); d = ImageDraw.Draw(im)
        tag(d, "נשיא ארצות הברית: \"לא!\"" if p > 0.5 else "דוב זקן קשור לעץ", 330)
        tree(d, 300, 1380, 0.95)
        teddy(d, 300, 1380, 1.05, col=BLACKB, muzzle=TAN, face="sad", t=t)
        for i in range(3):  # rope around the tree and bear
            yy = 1150 - i * 70
            d.arc((170, yy - 40, 430, yy + 40), 0, 180, fill=(200, 170, 110), width=9)
        hit = 0.45
        roosevelt(d, 800, 1380, 1.35, t, arms="up" if p > hit else "down", face="wow" if p > hit else "smile")
        im = lift(cinematic(im, light=(560, 1050)), 1.7); d = ImageDraw.Draw(im)
        if p > hit:
            bubble(d, 720, 620, "זה לא הוגן!", 1.0, size=76)
            return punch(im, 1.0 + 0.12 * ease(min(1, (p - hit) * 4)), 600, 900, shake=16 * max(0, 1 - (p - hit) * 6), t=t)
        return im
    if k == 4:  # newspaper cartoon -> Brooklyn shop, a stuffed bear in the window
        if p < 0.3:
            im = vgrad((60, 52, 44), (90, 76, 60)); d = ImageDraw.Draw(im)
            u = ease(min(1, p * 5)); s = 0.6 + 0.4 * u
            d.rectangle((540 - 400 * s, 900 - 520 * s, 540 + 400 * s, 900 + 420 * s), fill=PAPER, outline=INK, width=6)
            d.text((540, 900 - 450 * s), "THE WASHINGTON POST", font=F(max(10, int(56 * s))), fill=INK, anchor="mm")
            d.line((540 - 360 * s, 900 - 400 * s, 540 + 360 * s, 900 - 400 * s), fill=INK, width=4)
            teddy(d, 420, 900 + 300 * s, 0.6 * s, col=(90, 80, 70), muzzle=(180, 170, 150), face="sad")
            roosevelt(d, 680, 900 + 330 * s, 0.9 * s, t, arms="up")
            tag(d, "16.11.1902 · עיתון", 330)
            return lift(cinematic(im, light=(540, 900)), 1.25)
        q = (p - 0.3) / 0.7
        im = shop_bg(); d = ImageDraw.Draw(im)
        tag(d, "ברוקלין · מוריס ורוז מיכטום", 330)
        person(d, 830, 1380, 1.2, t, body=PINK, hair="dark", arms="hold", face="smile")  # Rose sewing
        person(d, 220, 1380, 1.2, t, body=(60, 70, 100), hair="dark", arms="point" if q > 0.5 else "down", face="wow" if q > 0.5 else "smile", mustache=False)
        g = ease(min(1, q * 1.8))
        if g > 0:
            teddy(d, 540, 1080, 1.0 * g + 0.01, t=t, wave=q > 0.5)
        im = lift(cinematic(im, light=(540, 950)), 1.3); d = ImageDraw.Draw(im)
        hit = 0.5
        if q > hit:
            d.rounded_rectangle((300, 560, 780, 680), radius=20, fill=PAPER, outline=GOLD, width=8)
            d.text((540, 620), "Teddy's Bear", font=F(72), fill=RED2, anchor="mm")
            return punch(im, 1.0 + 0.12 * ease(min(1, (q - hit) * 4)), 540, 800, shake=14 * max(0, 1 - (q - hit) * 6), t=t)
        return im
    if k == 5:  # Teddy = Theodore; teddies everywhere
        im = shop_bg(); d = ImageDraw.Draw(im)
        tag(d, "מאז ועד היום", 330)
        n = int(1 + 9 * ease(min(1, p * 1.6)))
        spots = [(540, 1380, 1.1), (250, 1380, 0.8), (830, 1380, 0.8), (380, 1180, 0.6), (700, 1180, 0.6),
                 (150, 1150, 0.55), (930, 1150, 0.55), (540, 1060, 0.55), (300, 980, 0.45), (780, 980, 0.45)]
        cols = [BROWN, (190, 150, 100), (120, 80, 50), (220, 190, 150), BROWN]
        for i, (x, y, s) in enumerate(spots[:n][::-1]):
            teddy(d, x, y, s, col=cols[i % 5], muzzle=BROWN_L if cols[i % 5] != (220, 190, 150) else (245, 225, 195), t=t, wave=i % 2 == 0)
        im = lift(cinematic(im, light=(540, 1000)), 1.3); d = ImageDraw.Draw(im)
        big(d, "Teddy = Theodore", 540, 560, 100, GOLD, rtl=False)
        if p > 0.5:
            big(d, "שלחו למי שישן עם דובי", 540, 720, 74, WHITE)
        return punch(im, 1.0 + 0.08 * ease(min(1, max(0, (p - 0.5) * 4))), 540, 800, shake=10 * max(0, 1 - abs(p - 0.55) * 8) if p > 0.5 else 0, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 1), (2, 6), (3, 1), (3, 5), (4, 1), (4, 4), (4, 7), (5, 2), (5, 7)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 8.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f034.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "034.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
