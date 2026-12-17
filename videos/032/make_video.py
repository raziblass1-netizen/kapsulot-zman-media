"""Video 032 (short) – ילדה בת 8 הצילה את הארי פוטר.
1996: ג'יי קיי רולינג נדחתה ע"י הוצאות רבות. נייג'ל ניוטון, מנהל הוצאת בלומסברי בלונדון, לקח את הפרקים הראשונים הביתה
ונתן לבת שלו אליס (8). אחרי שעה היא ירדה ואמרה "Dad, this is so much better than anything else" (NZ Herald/Independent; Reuters 2022).
בלומסברי קנתה את הספר במקדמה של 2,500 פאונד. 1997: 500 עותקים בכריכה קשה (Sotheby's). ניוטון ב-2022: מעל 500 מיליון עותקים (Reuters).
לא מציירים את הדמות מהספרים – רק ספרים כלליים."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "ילדה הצילה את הארי פוטר",
    2: "1996: לא, לא, ועוד לא",
    3: "המנהל נתן את הפרקים לאליס",
    4: "\"אבא, זה הכי טוב!\"",
    5: "500 מיליון ספרים!",
}
COVER = ("גיל 8", "ילדה אחת קראה כמה דפים", "והצילה את הארי פוטר", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
RED2 = (215, 45, 45); PAPER = (246, 238, 215); PINK = (200, 70, 120); SUIT = (45, 52, 75); MOM = (70, 110, 150)
BOOKC = [(150, 40, 50), (40, 80, 140), (40, 110, 70), (120, 60, 130), (180, 120, 40)]


def tag(d, text, y=330):
    f = F(60); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 48, W / 2 + w / 2, y + 48), radius=48, fill=GOLD)
    d.text((W / 2, y), text, font=f, fill=NAVY, anchor="mm", direction="rtl")


def lift(im, g=1.35):
    return im.point(lambda v: min(255, int(v * g + 8)))


def big(d, text, x, y, size=120, col=GOLD, rtl=True):
    kw = {"direction": "rtl"} if rtl else {}
    d.text((x, y), text, font=F(size), fill=col, anchor="mm", stroke_width=7, stroke_fill=NAVY, **kw)


def girl(d, x, y, s, t, arms="down", face="smile"):
    hx, hy = x, y - 205 * s
    d.ellipse((hx - 46 * s, hy - 40 * s, hx + 46 * s, hy + 60 * s), fill=(110, 70, 40))  # long hair behind
    person(d, x, y, s, t, body=PINK, hair="dark", arms=arms, face=face)
    d.chord((hx - 40 * s, hy - 44 * s, hx + 40 * s, hy + 6 * s), 180, 360, fill=(110, 70, 40))


def book(d, x, y, s=1.0, col=BOOKC[0], open_=False):
    if open_:
        d.polygon([(x, y), (x - 110 * s, y - 20 * s), (x - 110 * s, y + 70 * s), (x, y + 90 * s)], fill=PAPER, outline=INK)
        d.polygon([(x, y), (x + 110 * s, y - 20 * s), (x + 110 * s, y + 70 * s), (x, y + 90 * s)], fill=PAPER, outline=INK)
        for k in range(4):
            d.line((x - 95 * s, y + (5 + k * 16) * s, x - 15 * s, y + (18 + k * 16) * s), fill=(150, 140, 120), width=max(1, int(3 * s)))
            d.line((x + 15 * s, y + (18 + k * 16) * s, x + 95 * s, y + (5 + k * 16) * s), fill=(150, 140, 120), width=max(1, int(3 * s)))
        return
    d.rectangle((x - 110 * s, y - 22 * s, x + 110 * s, y + 22 * s), fill=col, outline=INK, width=max(1, int(3 * s)))
    d.rectangle((x - 100 * s, y - 14 * s, x + 100 * s, y + 14 * s), fill=PAPER)
    d.rectangle((x - 110 * s, y - 22 * s, x + 110 * s, y - 10 * s), fill=col)
    d.line((x - 60 * s, y - 16 * s, x - 60 * s, y - 12 * s), fill=GOLD, width=2)


def stamp(d, x, y, s=1.0, rot=0):
    lay = Image.new("RGBA", (int(260 * s), int(150 * s)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((6, 6, lay.width - 6, lay.height - 6), radius=int(18 * s), outline=RED2, width=int(10 * s))
    ld.text((lay.width / 2, lay.height / 2), "לא", font=F(int(96 * s)), fill=RED2, anchor="mm", direction="rtl")
    return lay.rotate(rot, expand=True, resample=Image.BICUBIC), (int(x), int(y))


def lamp(d, x, y, t):
    d.line((x, y, x, y - 200), fill=(60, 50, 40), width=10)
    d.polygon([(x - 70, y - 200), (x + 70, y - 200), (x + 40, y - 280), (x - 40, y - 280)], fill=(220, 170, 80))
    d.ellipse((x - 50, y - 10, x + 50, y + 14), fill=(60, 50, 40))


def make_cover(t=0.0):
    im = night_room_bg(); d = ImageDraw.Draw(im)
    d.rectangle((560, 1180, 1000, 1240), fill=(120, 80, 50))  # bed edge
    lamp(d, 930, 1180, t)
    girl(d, 620, 1380, 1.35, t, arms="hold", face="wow")
    book(d, 620, 1180 - 4 * math.sin(t * 2), 1.0, open_=True)
    for i in range(5):  # sparkles of wonder from the pages
        q = (t * 0.6 + i / 5) % 1
        r = 10 + 6 * math.sin(t * 5 + i)
        cx, cy = 780 + i * 25 + 30 * math.sin(i + t), 1120 - q * 260
        d.polygon([(cx, cy - r), (cx + r * 0.3, cy), (cx, cy + r), (cx - r * 0.3, cy)], fill=GOLD)
        d.polygon([(cx - r, cy), (cx, cy + r * 0.3), (cx + r, cy), (cx, cy - r * 0.3)], fill=GOLD)
    return cover(lift(cinematic(im, light=(640, 1080))), *COVER)


def office_bg():
    im = vgrad((30, 30, 44), (52, 44, 40)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1300, W, H), fill=(80, 60, 48))
    for x in (90, 300, 510):  # bookshelf
        d.rectangle((x, 420, x + 190, 1000), fill=(70, 48, 32))
        for r in range(4):
            yy = 470 + r * 135
            d.rectangle((x, yy + 100, x + 190, yy + 112), fill=(50, 34, 22))
            for k in range(7):
                d.rectangle((x + 8 + k * 26, yy + 20 + (k % 3) * 8, x + 28 + k * 26, yy + 100), fill=BOOKC[(k + r + x // 100) % 5])
    return im


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:  # 1996: a young mum sends the book, the answers come back: NO, NO, NO
        im = office_bg(); d = ImageDraw.Draw(im)
        tag(d, "1996 · ספר על ילד קוסם", 330)
        d.rectangle((120, 1120, 520, 1150), fill=(120, 80, 50))
        person(d, 260, 1380, 1.25, t, body=MOM, hair="dark", arms="point" if p < 0.35 else "down", face="smile" if p < 0.35 else "sad")
        for i in range(3):  # envelopes flying out
            q = (p * 2.2 - i * 0.25)
            if 0 < q < 1:
                envelope(d, 380 + q * 600, 1000 - math.sin(q * math.pi) * 260, 0.7)
        n = int(min(6, max(0, (p - 0.3) * 10)))
        stamps = []
        for i in range(n):
            stamps.append(stamp(d, 560 + (i % 2) * 210, 560 + (i // 2) * 190, 1.0, (-14, 10, -6, 16, -10, 8)[i]))
        im = lift(cinematic(im, light=(560, 1000)), 1.3)
        for lay, xy in stamps: im.paste(lay, xy, lay)
        if n >= 6:
            im = punch(im, 1.0 + 0.08 * ease(min(1, (p - 0.9) * 8)), 700, 800, shake=10 * max(0, 1 - (p - 0.9) * 8), t=t)
        return im
    if k == 3:  # the publisher takes the chapters home, hands them to his daughter Alice
        im = night_room_bg(); d = ImageDraw.Draw(im)
        tag(d, "הוצאת בלומסברי · לונדון", 330)
        u = ease(min(1, p * 1.6))
        fx = 880 - 180 * u
        person(d, fx, 1380, 1.3, t, body=SUIT, hair="dark", arms="hold", face="smile", tie=RED2)
        girl(d, 300, 1380, 1.0, t, arms="up" if p > 0.75 else "down", face="wow" if p > 0.6 else "smile")
        px = fx - 120 * u - 220 * ease(min(1, max(0, (p - 0.55) * 3)))
        py = 1180 - 60 * ease(min(1, max(0, (p - 0.55) * 3)))
        for i in range(3):  # bundle of pages
            d.rectangle((px - 70 + i * 6, py - 90 - i * 6, px + 70 + i * 6, py + 90 - i * 6), fill=PAPER, outline=INK, width=3)
        for r in range(6):
            d.line((px - 50 + 12, py - 60 + r * 22 - 12, px + 50 + 12, py - 60 + r * 22 - 12), fill=(150, 140, 120), width=3)
        if p > 0.6:
            big(d, "אליס, בת 8", 540, 620, 120, GOLD)
        return lift(cinematic(im, light=(560, 1050)), 1.3)
    if k == 4:  # an hour later she runs downstairs: "Dad, this is better than anything!" -> £2,500
        im = night_room_bg(); d = ImageDraw.Draw(im)
        tag(d, "שעה אחר כך...", 330)
        for i in range(7):  # stairs from top-left down to the right
            x0 = 60 + i * 95; y0 = 880 + i * 72
            d.rectangle((x0, y0, x0 + 110, 1380), fill=(96, 66, 46)); d.line((x0, y0, x0 + 110, y0), fill=(130, 92, 64), width=8)
        person(d, 900, 1380, 1.3, t, body=SUIT, hair="dark", arms="down", face="wow" if p > 0.3 else "smile", tie=RED2)
        u = ease(min(1, p * 2.2))
        gx = 120 + u * 560; gy = 880 + u * 500 - abs(math.sin(t * 12)) * 18 * (1 - u)
        girl(d, gx, min(1380, gy), 0.95, t, arms="up", face="smile")
        if 0.3 < p < 0.62:
            bubble(d, 560, 640, "אבא, זה הכי טוב!", 1.0, size=70)
        hit = 0.62
        if p > hit:
            big(d, "2,500", 540, 600, 190, GOLD, rtl=False)
            big(d, "פאונד בלבד", 540, 760, 90, WHITE)
            im = lift(cinematic(im, light=(620, 1050)), 1.3)
            return punch(im, 1.0 + 0.13 * ease(min(1, (p - hit) * 4)), 540, 800, shake=16 * max(0, 1 - (p - hit) * 6), t=t)
        return lift(cinematic(im, light=(620, 1050)), 1.3)
    if k == 5:  # today: more than 500 million copies
        im = office_bg(); d = ImageDraw.Draw(im)
        tag(d, "היום", 330)
        n = int(4 + 22 * ease(min(1, p * 1.5)))
        for col, cx in enumerate((300, 540, 780)):
            for i in range(n):
                yy = 1360 - i * 44 - col * 10
                if yy < 780: break
                book(d, cx + 6 * math.sin(i * 1.7 + col), yy, 0.9, BOOKC[(i + col) % 5])
        girl(d, 140, 1380, 0.9, t, arms="up", face="wow")
        val = int(500 * ease(min(1, p * 1.7)))
        im = lift(cinematic(im, light=(540, 1000)), 1.3); d = ImageDraw.Draw(im)
        big(d, f"{val},000,000+", 540, 520, 120, GOLD, rtl=False)
        if p > 0.45:
            big(d, "שלחו לחבר שלא מוותר", 540, 680, 78, WHITE)
        return punch(im, 1.0 + 0.1 * ease(min(1, max(0, (p - 0.45) * 4))), 540, 800, shake=12 * max(0, 1 - abs(p - 0.5) * 8) if p > 0.45 else 0, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 1), (2, 4), (2, 8), (3, 2), (3, 5), (4, 2), (4, 4), (4, 8), (5, 2), (5, 6)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 9.0 if k in (2, 4) else 6.5, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f032.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "032.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
