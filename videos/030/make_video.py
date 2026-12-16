"""Video 030 (short) – מוצרט בן 14 שמע בקפלה הסיסטינית (אפריל 1770) את ה"מיזרה" של אלגרי, שאסור היה להעתיק,
וכתב את כולו מהזיכרון (לפי המכתב של אביו לאופולד). ב-4 ביולי 1770 האפיפיור קלמנס ה-14 העניק לו את מסדר הדורבן המוזהב (אביר)."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "נער גנב שיר סודי מהוותיקן!",
    2: "1770: שיר שאסור להעתיק",
    3: "שמע פעם אחת – וכתב הכול",
    4: "האפיפיור הפך אותו לאביר!",
    5: "שלחו לחבר ששוכח הכול",
}
COVER = ("גיל 14", "שמע שיר סודי פעם אחת", "והוותיקן לא האמין", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
RED2 = (215, 45, 45); PAPER = (246, 238, 215); COAT = (170, 40, 50); STONE = (70, 62, 66)


def tag(d, text, y=330):
    f = F(60); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 48, W / 2 + w / 2, y + 48), radius=48, fill=GOLD)
    d.text((W / 2, y), text, font=f, fill=NAVY, anchor="mm", direction="rtl")


def lift(im, g=1.35):
    return im.point(lambda v: min(255, int(v * g + 8)))


def big(d, text, x, y, size=120, col=GOLD, rtl=True):
    kw = {"direction": "rtl"} if rtl else {}
    d.text((x, y), text, font=F(size), fill=col, anchor="mm", stroke_width=7, stroke_fill=NAVY, **kw)


def note(d, x, y, s=1.0, col=GOLD):
    d.ellipse((x - 22 * s, y - 15 * s, x + 22 * s, y + 15 * s), fill=col)
    d.line((x + 19 * s, y, x + 19 * s, y - 90 * s), fill=col, width=max(2, int(7 * s)))
    d.line((x + 19 * s, y - 90 * s, x + 50 * s, y - 60 * s), fill=col, width=max(2, int(7 * s)))


def chapel_bg():
    im = vgrad((26, 22, 34), (48, 38, 36)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1300, W, H), fill=(92, 78, 70))
    for i in range(10):  # floor tiles
        d.line((0, 1300 + i * 60, W, 1300 + i * 60), fill=(76, 64, 58), width=4)
    for x in (110, 400, 690):  # tall arched windows
        d.rectangle((x, 420, x + 200, 900), fill=(52, 66, 110))
        d.ellipse((x, 320, x + 200, 520), fill=(52, 66, 110))
        d.line((x + 100, 330, x + 100, 900), fill=STONE, width=10)
    for x in (60, 1020):  # columns
        d.rectangle((x - 30, 260, x + 30, 1300), fill=STONE)
    d.rectangle((0, 900, W, 960), fill=(110, 90, 60))  # stone ledge / choir balcony
    return im


def candle(d, x, y, t, s=1.0):
    d.rectangle((x - 12 * s, y - 80 * s, x + 12 * s, y), fill=(240, 232, 210))
    fl = 1 + 0.15 * math.sin(t * 13 + x)
    d.ellipse((x - 11 * s, y - 118 * s * fl, x + 11 * s, y - 80 * s), fill=(255, 200, 90))
    d.ellipse((x - 5 * s, y - 104 * s * fl, x + 5 * s, y - 84 * s), fill=(255, 245, 200))


def mozart(d, x, y, s, t, arms="down", face="smile"):
    person(d, x, y, s, t, body=COAT, hair="wild", arms=arms, face=face)


def sheet(d, x, y, s=1.0, lines=5, p=1.0, rot_notes=0.0):
    w, h = 300 * s, 400 * s
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=PAPER, outline=INK, width=max(2, int(4 * s)))
    for r in range(lines):
        by = y - h / 2 + (60 + r * 70) * s
        for k in range(5):
            d.line((x - w / 2 + 20 * s, by + k * 9 * s, x + w / 2 - 20 * s, by + k * 9 * s), fill=(150, 140, 120), width=max(1, int(2 * s)))
        n = int(6 * max(0, min(1, p * lines - r)))
        for k in range(n):
            nx = x - w / 2 + (45 + k * 42) * s; ny = by + ((k * 7 + r * 3) % 5) * 8 * s
            d.ellipse((nx - 9 * s, ny - 6 * s, nx + 9 * s, ny + 6 * s), fill=INK)
            d.line((nx + 8 * s, ny, nx + 8 * s, ny - 32 * s), fill=INK, width=max(1, int(3 * s)))


def lock(d, x, y, s=1.0):
    d.arc((x - 40 * s, y - 90 * s, x + 40 * s, y - 10 * s), 180, 360, fill=(200, 200, 210), width=int(16 * s))
    d.line((x - 40 * s, y - 50 * s, x - 40 * s, y - 20 * s), fill=(200, 200, 210), width=int(16 * s))
    d.line((x + 40 * s, y - 50 * s, x + 40 * s, y - 20 * s), fill=(200, 200, 210), width=int(16 * s))
    d.rounded_rectangle((x - 62 * s, y - 30 * s, x + 62 * s, y + 70 * s), radius=int(12 * s), fill=GOLD, outline=INK, width=max(2, int(4 * s)))
    d.ellipse((x - 12 * s, y + 5 * s, x + 12 * s, y + 29 * s), fill=INK)


def medal(d, x, y, s=1.0):
    d.polygon([(x - 40 * s, y - 170 * s), (x + 40 * s, y - 170 * s), (x + 20 * s, y - 60 * s), (x - 20 * s, y - 60 * s)], fill=RED2)
    pts = []
    for k in range(16):
        r = (95 if k % 2 == 0 else 55) * s; a = k * math.pi / 8 - math.pi / 2
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    d.polygon(pts, fill=GOLD, outline=INK)
    d.ellipse((x - 38 * s, y - 38 * s, x + 38 * s, y + 38 * s), fill=(255, 225, 120), outline=INK, width=max(2, int(3 * s)))


def make_cover(t=0.0):
    im = chapel_bg(); d = ImageDraw.Draw(im)
    for x in (240, 840): candle(d, x, 1330, t, 1.3)
    for i, (nx, ny) in enumerate(((300, 1180), (780, 1150), (690, 1270))):
        note(d, nx, ny - 20 * math.sin(t * 2 + i), 1.1)
    mozart(d, 540, 1380, 1.3, t, face="wow")
    return cover(lift(cinematic(im, light=(540, 1080))), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:  # Sistine Chapel 1770: choir sings, the sheet is locked
        im = chapel_bg(); d = ImageDraw.Draw(im)
        tag(d, "הוותיקן · רומא · 1770", 330)
        for i, x in enumerate((180, 330, 480, 630, 780, 930)):  # choir on the balcony
            person(d, x, 900, 0.75, t, body=(40, 40, 48), hair="dark", face="wow" if (int(t * 3) + i) % 2 else "smile")
        for i in range(6):  # notes drifting down to the boy
            q = (p * 1.4 + i / 6) % 1
            note(d, 250 + i * 110 + 40 * math.sin(t * 2 + i), 760 + q * 380, 0.8)
        mozart(d, 320, 1270, 1.1, t, face="wow")
        u = ease(min(1, max(0, (p - 0.3) * 3)))
        if u > 0:
            sheet(d, 760, 1100, 0.6 * u + 0.01, 3)
            lock(d, 760, 1120, 0.9 * u + 0.01)
            if u > 0.9:
                big(d, "אסור להעתיק!", 720, 1300, 76, RED2)
        return lift(cinematic(im, light=(560, 1000)), 1.3)
    if k == 3:  # night, by candle: writes it all from memory, pages pile up
        im = night_room_bg(); d = ImageDraw.Draw(im)
        tag(d, "בלילה · מהזיכרון", 330)
        d.rectangle((80, 1190, W - 80, 1230), fill=(120, 80, 50))
        d.rectangle((120, 1230, 150, 1380), fill=(90, 60, 38)); d.rectangle((W - 150, 1230, W - 120, 1380), fill=(90, 60, 38))
        candle(d, 880, 1190, t, 1.2)
        mozart(d, 300, 1380, 1.2, t, arms="point", face="smile")
        pages = 1 + int(5 * ease(p))
        for i in range(pages):
            sheet(d, 620 + i * 10, 1060 - i * 12, 0.55, 3, 1.0 if i < pages - 1 else (p * 5) % 1)
        for i in range(4):  # notes flying from his head to the paper
            q = (t * 0.9 + i / 4) % 1
            note(d, 320 + q * 300, 860 - math.sin(q * math.pi) * 180, 0.7)
        hit = 0.6
        if p > hit:
            big(d, "12 דקות!", 540, 580, 140, GOLD)
            big(d, "מהזיכרון", 540, 730, 90, WHITE)
            im = lift(cinematic(im, light=(560, 1000)), 1.3)
            return punch(im, 1.0 + 0.12 * ease(min(1, (p - hit) * 4)), 560, 900, shake=14 * max(0, 1 - (p - hit) * 6), t=t)
        return lift(cinematic(im, light=(560, 1000)), 1.3)
    if k in (4, 5):  # the Pope: not a punishment - a knighthood
        im = chapel_bg(); d = ImageDraw.Draw(im)
        tag(d, "האפיפיור · קיץ 1770" if k == 4 else "מסדר הדורבן המוזהב", 330)
        d.rectangle((700, 1000, 960, 1300), fill=(120, 30, 40)); d.rectangle((690, 980, 970, 1010), fill=GOLD)  # throne
        person(d, 830, 1290, 1.25, t, body=(245, 245, 240), hair="none", arms="point" if k == 4 and p > 0.35 else "down", face="smile")
        d.chord((830 - 30, 1290 - 205 * 1.25 - 46, 830 + 30, 1290 - 205 * 1.25 - 6), 180, 360, fill=WHITE)  # skullcap
        mozart(d, 330, 1290, 1.2, t, face="wow" if (k == 4 and p < 0.45) else "smile")
        if k == 4:
            if p < 0.4:
                big(d, "עונש?", 540, 640, 130, WHITE)
            else:
                u = ease(min(1, (p - 0.4) * 3))
                medal(d, 330 - 500 * (1 - u), 960, 0.9)
                big(d, "אביר!", 540, 640, 160, GOLD)
                im = lift(cinematic(im, light=(540, 1000)), 1.3)
                return punch(im, 1.0 + 0.14 * ease(min(1, (p - 0.4) * 4)), 420, 950, shake=16 * max(0, 1 - (p - 0.4) * 6), t=t)
            return lift(cinematic(im, light=(540, 1000)), 1.3)
        medal(d, 330, 960, 0.9)
        big(d, "אביר בגיל 14", 540, 620, 110, GOLD)
        if p > 0.3:
            big(d, "שלחו לחבר", 540, 770, 90, WHITE)
        im = lift(cinematic(im, light=(540, 1000)), 1.3)
        return punch(im, 1.0 + 0.05 * ease(p), 540, 900, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 1), (2, 6), (3, 2), (3, 6), (4, 1), (4, 3), (4, 5), (5, 1), (5, 3)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 6.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f030.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "030.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
