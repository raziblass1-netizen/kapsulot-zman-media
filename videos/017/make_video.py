"""Video 017 (long, dramatic, Herzl) – חנוכה: אלעזר המכבי והפיל (בית זכריה, 162 לפנה"ס; ספר מקבים א' ו')."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "162 לפנה\"ס: צבא יווני ו-32 פילי מלחמה",
    3: "מיץ ענבים ותותים – כדי לעורר את הפילים",
    4: "אלעזר בטוח: המלך יושב על הפיל הגדול",
    5: "רץ לבד דרך שורות האויב...",
    6: "הפיל נופל עליו – והמלך בכלל לא היה שם",
    7: "הסיפור נכתב בספר מקבים לפני 2,000 שנה",
}
COVER = ("פיל מלחמה", "הגיבור של חנוכה", "שאף אחד לא מכיר", "חנוכה שלא סיפרו לכם")
F = lambda n: ImageFont.truetype(FB, n)
GREY = (120, 118, 125)
ARMOR = (200, 160, 60)

def battle_bg(t, red=False):
    im = vgrad((60, 40, 60), (210, 130, 80)) if not red else vgrad((50, 20, 25), (170, 70, 50))
    d = ImageDraw.Draw(im)
    d.ellipse((830, 640, 970, 780), fill=(255, 200, 120))
    d.polygon([(0, 1000), (300, 880), (620, 960), (900, 860), (W, 940), (W, H), (0, H)], fill=(120, 90, 60))
    d.rectangle((0, 1280, W, H), fill=(100, 75, 50))
    return im

def elephant(d, x, y, s=1.0, t=0.0, royal=False, step=True, tilt=0.0):
    """Side view facing left; x,y = feet baseline center."""
    k = math.sin(t * 5) * 8 * s if step else 0
    oy = tilt * 120 * s
    col = GREY
    for i, lx in enumerate((-120, -60, 60, 120)):
        sw = k if i % 2 else -k
        d.rounded_rectangle((x + lx * s - 26 * s + sw, y - 170 * s + oy, x + lx * s + 26 * s + sw, y + oy * (0.3 if i < 2 else 1)), radius=int(14 * s), fill=col)
    d.ellipse((x - 190 * s, y - 330 * s + oy, x + 170 * s, y - 110 * s + oy), fill=col)
    hx, hy = x - 190 * s, y - 280 * s + oy
    d.ellipse((hx - 80 * s, hy - 70 * s, hx + 60 * s, hy + 70 * s), fill=col)
    d.ellipse((hx - 10 * s, hy - 75 * s, hx + 90 * s, hy + 55 * s), fill=(105, 103, 110))  # ear
    d.line([(hx - 70 * s, hy + 10 * s), (hx - 110 * s, hy + 90 * s), (hx - 100 * s, hy + 170 * s + math.sin(t * 3) * 10 * s)], fill=col, width=int(34 * s))
    d.polygon([(hx - 60 * s, hy + 35 * s), (hx - 120 * s, hy + 70 * s), (hx - 55 * s, hy + 50 * s)], fill=(245, 240, 225))  # tusk
    d.ellipse((hx - 45 * s, hy - 25 * s, hx - 30 * s, hy - 10 * s), fill=INK)
    # armour + tower (howdah)
    d.chord((x - 150 * s, y - 330 * s + oy, x + 140 * s, y - 180 * s + oy), 180, 360, fill=(170, 40, 45) if royal else (110, 60, 40))
    d.rectangle((x - 90 * s, y - 430 * s + oy, x + 90 * s, y - 310 * s + oy), fill=ARMOR if royal else (140, 100, 60), outline=(90, 60, 20), width=int(5 * s))
    for i in range(4):
        d.rectangle((x - 90 * s + i * 52 * s, y - 455 * s + oy, x - 62 * s + i * 52 * s, y - 430 * s + oy), fill=ARMOR if royal else (140, 100, 60))
    if royal:
        d.polygon([(x - 30 * s, y - 470 * s + oy), (x, y - 520 * s + oy), (x + 30 * s, y - 470 * s + oy)], fill=GOLD)

def soldier(d, x, y, s=1.0, t=0.0, i=0):
    person(d, x, y, s, t, body=(150, 40, 45), hair="none", arms="hold", face="smile")
    hx, hy = x, y - 205 * s
    d.chord((hx - 42 * s, hy - 50 * s, hx + 42 * s, hy + 20 * s), 180, 360, fill=(200, 170, 80))
    d.ellipse((hx - 8 * s, hy - 80 * s, hx + 30 * s, hy - 40 * s), fill=(180, 30, 40))
    d.line((x + 40 * s, y - 60 * s, x + 40 * s, y - 330 * s), fill=(110, 80, 40), width=int(7 * s))
    d.polygon([(x + 32 * s, y - 330 * s), (x + 40 * s, y - 370 * s), (x + 48 * s, y - 330 * s)], fill=(200, 200, 205))
    d.ellipse((x - 60 * s, y - 150 * s, x + 10 * s, y - 50 * s), fill=(190, 150, 60), outline=(120, 90, 30), width=int(4 * s))

def eleazar(d, x, y, s=1.0, t=0.0, arms="down", run=False):
    yy = y - (abs(math.sin(t * 12)) * 18 * s if run else 0)
    person(d, x, yy, s, t, body=(230, 225, 210), hair="dark", arms=arms, face="wow" if run else "smile", mustache=True)
    d.rectangle((x - 50 * s, yy - 120 * s, x + 50 * s, yy - 100 * s), fill=(40, 70, 150))
    if arms in ("up", "point"):
        d.line((x + 40 * s, yy - 170 * s, x + 110 * s, yy - 300 * s), fill=(200, 200, 205), width=int(10 * s))

def tag(d, x, y, txt, size=70, fill=GOLD, tcol=NAVY):
    w = d.textlength(txt, font=F(size))
    d.rounded_rectangle((x - w / 2 - 34, y - size * 0.75, x + w / 2 + 34, y + size * 0.75), radius=int(size * 0.7), fill=fill)
    d.text((x, y), txt, font=F(size), fill=tcol, anchor="mm", direction="rtl")

def hanukkiah(d, x, y, s=1.0, n=8, t=0.0):
    d.rectangle((x - 20 * s, y - 220 * s, x + 20 * s, y), fill=GOLD)
    d.rounded_rectangle((x - 110 * s, y - 20 * s, x + 110 * s, y + 10 * s), radius=int(10 * s), fill=GOLD)
    for i in range(9):
        cx = x + (i - 4) * 50 * s
        top = y - (300 if i == 4 else 240) * s
        d.rectangle((cx - 9 * s, top, cx + 9 * s, y - 210 * s), fill=GOLD)
        d.rectangle((cx - 8 * s, top - 55 * s, cx + 8 * s, top), fill=(230, 230, 245))
        if True:
            fl = 1 + 0.12 * math.sin(t * 9 + i)
            d.ellipse((cx - 11 * s, top - 95 * s * fl, cx + 11 * s, top - 55 * s), fill=(255, 190, 70))
            d.ellipse((cx - 5 * s, top - 80 * s * fl, cx + 5 * s, top - 60 * s), fill=(255, 245, 200))
    d.arc((x - 230 * s, y - 220 * s, x + 230 * s, y + 130 * s), 180, 360, fill=GOLD, width=int(12 * s))

def make_cover(t=0.0):
    im = battle_bg(t, red=True); d = ImageDraw.Draw(im)
    elephant(d, 640, 1300, 1.25, t, royal=True, step=False)
    eleazar(d, 330, 1300, 1.1, t, arms="up", run=True)
    return cover(cinematic(im, light=(500, 1100)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:
        im = battle_bg(t); d = ImageDraw.Draw(im)
        tag(d, 540, 340, "162 לפני הספירה", 70)
        n = min(4, 1 + int(p * 5))
        for i in range(n):
            elephant(d, 1150 - i * 230 - p * 120, 1080 + (i % 2) * 40, 0.55, t + i)
        for i in range(7):
            soldier(d, 120 + i * 140 - p * 60, 1300, 0.6, t, i)
        if p > 0.55: tag(d, 540, 500, "32 פילי מלחמה!", 76, fill=RED, tcol=WHITE)
        return im
    if k == 3:
        im = battle_bg(t); d = ImageDraw.Draw(im)
        elephant(d, 700, 1290, 1.1, t, step=False)
        bx, by = 250, 1050  # bucket of red juice
        d.polygon([(bx - 110, by), (bx + 110, by), (bx + 85, by + 220), (bx - 85, by + 220)], fill=(120, 80, 40))
        d.ellipse((bx - 110, by - 25, bx + 110, by + 25), fill=(170, 20, 50))
        for i in range(5):  # grapes / berries
            d.ellipse((140 + i * 45, 900 + (i % 2) * 30, 180 + i * 45, 940 + (i % 2) * 30), fill=(110, 40, 120) if i % 2 else (200, 30, 50))
        if p > 0.4:
            for i in range(3):
                yy = 560 - i * 70 - (t * 60 % 70)
                d.line((440 + i * 30, yy, 470 + i * 30, yy - 40), fill=RED, width=10)
            tag(d, 540, 330, "פילים כועסים", 76, fill=RED, tcol=WHITE)
        return im
    if k == 4:
        im = battle_bg(t); d = ImageDraw.Draw(im)
        for i, xx in enumerate((1000, 220)):
            elephant(d, xx, 1080, 0.5, t + i)
        elephant(d, 640, 1200, 0.95, t, royal=True)
        eleazar(d, 160, 1300, 0.9, t, arms="point")
        if p > 0.35:
            d.ellipse((520, 690, 760, 930), outline=GOLD, width=10)
            bubble(d, 300, 640, "המלך!", 0.9, col=(255, 240, 170))
        tag(d, 540, 330, "אלעזר, אחיו של יהודה המכבי", 54)
        return im
    if k == 5:
        im = battle_bg(t, red=True); d = ImageDraw.Draw(im)
        ex = 120 + ease(p) * 430
        for i in range(6):
            soldier(d, 250 + i * 150, 1300 - (i % 2) * 30, 0.6, t, i)
        elephant(d, 760, 1200, 1.0, t, royal=True)
        eleazar(d, ex, 1300, 1.0, t, arms="up", run=True)
        im = cinematic(im, light=(int(ex), 1100), warm=(255, 170, 110))
        return punch(im, 1 + 0.12 * ease(p), ex + 100, 1050, shake=5, t=t)
    if k == 6:
        im = battle_bg(t, red=True); d = ImageDraw.Draw(im)
        if p < 0.4:
            q = p / 0.4
            elephant(d, 640, 1200, 1.0, t, royal=True, step=False, tilt=ease(q) * 0.6)
            if q > 0.3: tag(d, 540, 330, "הפיל קורס...", 80, fill=RED, tcol=WHITE)
            return punch(im, 1.05, 640, 1000, shake=14 * q, t=t)
        q = (p - 0.4) / 0.6
        for i in range(5):  # dust
            d.ellipse((380 + i * 110 - q * 30, 1140 - q * 40, 520 + i * 110 + q * 30, 1260), fill=(160, 130, 100))
        d.rectangle((560, 520, 760, 640), fill=ARMOR, outline=(90, 60, 20), width=6)
        d.text((660, 580), "ריק", font=F(70), fill=NAVY, anchor="mm", direction="rtl")
        d.line((540, 490, 780, 670), fill=RED, width=14)
        tag(d, 540, 330, "המלך לא היה שם", 80, fill=RED, tcol=WHITE)
        return im
    if k == 7:
        im = vgrad((40, 30, 25), (80, 60, 40)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((210, 520, 870, 1240), radius=30, fill=(225, 205, 160), outline=(120, 90, 50), width=10)
        d.text((540, 620), "ספר מקבים א'", font=F(76), fill=(90, 50, 20), anchor="mm", direction="rtl")
        d.text((540, 720), "פרק ו'", font=F(58), fill=(90, 50, 20), anchor="mm", direction="rtl")
        for i in range(9):
            w = 480 - (i % 3) * 60
            d.line((540 - w / 2, 820 + i * 40, 540 + w / 2, 820 + i * 40), fill=(150, 120, 80), width=8)
        elephant(d, 760, 1230, 0.3, t, royal=True, step=False)
        tag(d, 540, 340, "לפני יותר מ-2,000 שנה", 62)
        return im
    if k == 8:
        if p < 0.6:
            im = vgrad((10, 15, 40), (35, 30, 70)); d = ImageDraw.Draw(im)
            d.rectangle((0, 1180, W, H), fill=(60, 45, 40))
            hanukkiah(d, 540, 1150, 1.6, n=6, t=t)
            tag(d, 540, 360, "חג חנוכה שמח!", 90)
            return cinematic(im, light=(540, 800), warm=(255, 200, 120))
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        hanukkiah(d, 330, 1500, 0.4, n=6, t=t)
        bubble(d, 450, 1280, "?", 0.8, col=(255, 240, 170))
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 2), (2, 1), (2, 4.5), (3, 4), (4, 4), (5, 3), (6, 1.5), (6, 4.5), (7, 3), (8, 2), (8, 4.5)]
        o = Image.new("RGB", (270 * 6, 480 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 5.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=70)
            o.paste(im.resize((270, 480)), ((i % 6) * 270, (i // 6) * 480))
        o.save("/tmp/f017.jpg")
    else:
        total = render_video(D, 8, scene, SUBS, os.path.join(D, "..", "017.mp4"), ROOT, SUB_SIZE=62)
        print(f"{total:.1f}s")
