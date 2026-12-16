"""Video 031 (long, default voice, 019 look) – הירו אונודה: המלחמה נגמרה, והוא נשאר בג'ונגל 29 שנה.
Facts (HistoryHit "Hiroo Onoda: The Japanese Soldier Who Refused to Surrender"; NPR/KCUR 2014-01-17; HistoryNet 2020;
nippon.com "March 12, 1974"): Second Lt. Hiroo Onoda, Imperial Japanese Army, sent to Lubang Island (Philippines) in
December 1944 with orders to hold out and never surrender. Leaflets in Oct 1945 said the war was over - he judged them
a fake / American plot. Stayed hidden in the jungle until 1974 (over 29 years). In Feb 1974 the young Japanese adventurer
Norio Suzuki found him within 4 days. Onoda: would not quit unless he got an order relieving him of duty. His former
commander Maj. Yoshimi Taniguchi, by then a bookseller, came to Lubang with Suzuki and on 9 March 1974 rescinded the
orders. Onoda returned to Japan on 12 March 1974. (Moon landing 1969; Japan rebuilt after the war.)
No violence shown - the jungle years are shown as waiting/hiding only.
"""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v019", os.path.join(ROOT, "videos", "019", "make_video.py"))
v019 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v019)
tag, sky_night, jumbo = v019.tag, v019.sky_night, v019.jumbo

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "המלחמה נגמרה. הוא לא ידע",
    2: "1944: אי קטן בפיליפינים",
    3: "הפקודה: לעולם לא להיכנע",
    4: "1945: \"המלחמה נגמרה!\"",
    5: "\"זה תרגיל של האמריקאים\"",
    6: "שנים עוברות... הוא עדיין שם",
    7: "1974: צעיר יפני מוצא אותו",
    8: "\"רק המפקד שלי ישחרר אותי\"",
    9: "המפקד – מוכר ספרים – מגיע",
    10: "29 שנה. הוא חוזר הביתה",
}
COVER = ("29 שנה", "בג'ונגל אחרי המלחמה", "כי אף אחד לא שחרר אותו", "הלוחם שלא ידע")
F = lambda n: ImageFont.truetype(FB, n)
JRED = (200, 30, 45)


def big(d, x, y, txt, size=180, col=GOLD):
    d.text((x, y), txt, font=F(size), fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 14, 30), direction="rtl")


def jungle(t, night=True, seed=5):
    im = vgrad((8, 22, 18), (20, 48, 30)) if night else vgrad((70, 120, 80), (40, 90, 50)); d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(seed)
    if night:
        d.ellipse((780, 150, 900, 270), fill=(235, 232, 205))
    for layer, (col, y0) in enumerate((((18, 52, 34) if night else (50, 105, 60), 700), ((14, 40, 26) if night else (38, 85, 48), 900))):
        for i in range(9):
            x = rnd.randint(-60, W + 60); h = rnd.randint(380, 640)
            sw = math.sin(t * 1.2 + i + layer) * 6
            d.line((x, 1300, x + sw, 1300 - h), fill=(40, 30, 22) if night else (90, 65, 40), width=18)
            for j in range(7):
                a = -math.pi / 2 + (j - 3) * 0.45
                ex, ey = x + sw + math.cos(a) * 190, 1300 - h + math.sin(a) * 120 + 60
                d.polygon([(x + sw, 1300 - h), (ex, ey), (ex + 30, ey + 30)], fill=col)
    d.rectangle((0, 1250, W, H), fill=(12, 30, 20) if night else (40, 80, 45))
    for i in range(14):  # ferns on the ground
        x = (i * 83 + 30) % W
        for j in range(5):
            a = -math.pi / 2 + (j - 2) * 0.5
            d.line((x, 1260, x + math.cos(a) * 110, 1260 + math.sin(a) * 110), fill=(30, 80, 45) if night else (60, 130, 70), width=10)
    if night:
        for i in range(18):  # fireflies
            fx = (i * 131 + math.sin(t + i) * 40) % W; fy = 500 + (i * 97) % 700 + math.cos(t * 1.3 + i) * 30
            r = 4 + 3 * (0.5 + 0.5 * math.sin(t * 4 + i))
            d.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(230, 255, 150))
    return im


def onoda(d, x, y, s=1.0, t=0.0, walk=False, arms="down", face="smile"):
    soldier(d, x, y, s, t, walk=walk, arms=arms, face=face, helmet=(110, 100, 60))
    hy = y - 200 * s  # Japanese field cap neck flaps
    d.polygon([(x - 40 * s, hy - 14 * s), (x - 52 * s, hy + 26 * s), (x - 30 * s, hy + 20 * s)], fill=(110, 100, 60))
    d.polygon([(x + 40 * s, hy - 14 * s), (x + 52 * s, hy + 26 * s), (x + 30 * s, hy + 20 * s)], fill=(110, 100, 60))
    d.ellipse((x - 7 * s, hy - 40 * s, x + 7 * s, hy - 26 * s), fill=GOLD)


def japan_flag(d, x, y, s=1.0, t=0.0):
    d.line((x, y, x, y + 300 * s), fill=(150, 150, 155), width=int(9 * s))
    fw, fh = 220 * s, 150 * s
    wav = lambda u: math.sin(t * 4 + u * 4) * 7 * s * u
    d.polygon([(x, y), (x + fw, y + wav(1)), (x + fw, y + fh + wav(1)), (x, y + fh)], fill=WHITE, outline=(180, 180, 185))
    cx, cy, r = x + fw / 2, y + fh / 2 + wav(0.5), 42 * s
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=JRED)


def leaflet(d, x, y, s=1.0, rot=0.0, txt="המלחמה נגמרה!"):
    w, h = 300 * s, 190 * s
    c, sn = math.cos(rot), math.sin(rot)
    pts = [(x + dx * c - dy * sn, y + dx * sn + dy * c) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    d.polygon(pts, fill=(245, 240, 225), outline=INK)
    if abs(rot) < 0.35 and s > 0.5:
        d.text((x, y), txt, font=F(int(40 * s)), fill=INK, anchor="mm", direction="rtl")


def commander(d, x, y, s=1.0, t=0.0, arms="down", face="smile", paper=False):
    person(d, x, y, s, t, body=(95, 80, 70), hair="dark", arms="hold" if paper else arms, face=face, tie=(120, 40, 40))
    hy = y - 205 * s
    for sx in (-1, 1):
        d.ellipse((x + sx * 13 * s - 12 * s, hy - 10 * s, x + sx * 13 * s + 12 * s, hy + 12 * s), outline=INK, width=max(2, int(4 * s)))
    if paper:
        d.rectangle((x - 50 * s, y - 175 * s, x + 50 * s, y - 100 * s), fill=(245, 240, 225), outline=INK, width=3)
        for i in range(3): d.line((x - 38 * s, y - 160 * s + i * 20 * s, x + 38 * s, y - 160 * s + i * 20 * s), fill=(120, 110, 100), width=3)


def books(d, x, y, n=5, s=1.0):
    cols = [(170, 60, 50), (50, 90, 150), (200, 160, 60), (70, 120, 80), (120, 70, 130)]
    for i in range(n):
        d.rectangle((x - 70 * s, y - (i + 1) * 30 * s, x + 70 * s + (i % 2) * 14 * s, y - i * 30 * s), fill=cols[i % 5], outline=INK, width=2)


def suzuki(d, x, y, s=1.0, t=0.0, walk=False, arms="down", face="smile"):
    person(d, x, y, s, t, body=(200, 120, 50), hair="dark", arms=arms, face=face)
    d.rounded_rectangle((x - 70 * s, y - 165 * s, x - 30 * s, y - 80 * s), radius=int(10 * s), fill=(90, 110, 70))  # backpack


def map_scene(d, p, t):
    d.rectangle((60, 420, 1020, 1240), fill=(30, 70, 120), outline=(10, 20, 40), width=8)
    for gx in range(60, 1020, 80): d.line((gx, 420, gx, 1240), fill=(40, 85, 140), width=2)
    # Japan (top right arc of islands)
    for (cx, cy, rx, ry) in ((860, 520, 50, 70), (810, 610, 40, 90), (760, 700, 50, 40)):
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(120, 160, 90))
    d.text((880, 470), "יפן", font=F(46), fill=WHITE, anchor="mm", direction="rtl")
    # Philippines (bottom left)
    for (cx, cy, rx, ry) in ((380, 980, 50, 90), (420, 1100, 40, 50), (330, 1120, 22, 30)):
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(120, 160, 90))
    d.text((520, 1010), "פיליפינים", font=F(42), fill=WHITE, anchor="lm", direction="rtl")
    q = ease(p)
    sx, sy, ex, ey = 780, 700, 330, 1120
    for i in range(int(30 * q)):
        u = i / 30; d.ellipse((sx + (ex - sx) * u - 5, sy + (ey - sy) * u - 5, sx + (ex - sx) * u + 5, sy + (ey - sy) * u + 5), fill=GOLD)
    if q > 0.95:
        r = 30 + 10 * math.sin(t * 6); d.ellipse((ex - r, ey - r, ex + r, ey + r), outline=RED, width=7)


def make_cover(t=0.0):
    im = jungle(t); d = ImageDraw.Draw(im)
    for i in range(4): leaflet(d, 150 + i * 260, 1280 - (i % 2) * 140, 0.55, 0.5 * (i - 1.5))
    onoda(d, 540, 1480, 1.8, t, face="wow")
    return cover(cinematic(im, light=(540, 1150), warm=(200, 255, 190)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: year counter runs 1945 -> 1974 while he waits in the jungle
        im = jungle(t); d = ImageDraw.Draw(im)
        yr = 1945 + int(29 * ease(p * 1.1))
        big(d, 540, 330, str(yr), 220)
        onoda(d, 540, 1250, 1.6, t, face="wow" if p > 0.5 else "smile")
        for i, lx in enumerate((170, 910, 250, 830)): leaflet(d, lx, 560 + ((t * 220 + i * 230) % 560), 0.45, math.sin(t * 3 + i))
        return cinematic(im, light=(540, 950), warm=(200, 255, 190))
    if k == 2:  # 1944, map Japan -> Philippines, then the officer on the island
        if p < 0.55:
            im = vgrad((10, 16, 36), (20, 30, 60)); d = ImageDraw.Draw(im)
            map_scene(d, p / 0.5, t)
            big(d, 540, 300, "1944", 200)
            return cinematic(im, light=(540, 850), warm=(210, 220, 255), strength=0.6)
        im = jungle(t, night=False); d = ImageDraw.Draw(im)
        q = ease((p - 0.55) * 4)
        onoda(d, 120 + q * 420, 1250, 1.5, t, walk=q < 1)
        tag(d, 540, 320, "הירו אונודה", 90)
        tag(d, 540, 460, "קצין בצבא יפן", 60, fill=WHITE)
        japan_flag(d, 780, 720, 1.0, t)
        return cinematic(im, light=(540, 950), warm=(255, 230, 180), strength=0.7)
    if k == 3:  # the order: never surrender
        im = night_room_bg(); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, H), fill=(60, 44, 32))
        commander(d, 300, 1250, 1.5, t, arms="point")
        onoda(d, 760, 1250, 1.5, t, arms="up" if p > 0.6 else "down")
        q = ease((p - 0.2) * 4)
        if q > 0:
            bubble(d, 360, 820, "לעולם לא להיכנע!", 0.6 + 0.4 * q, size=62)
        tag(d, 540, 320, "הפקודה", 90, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(540, 950), warm=(255, 200, 150))
        return punch(im, 1 + 0.07 * q, 400, 850, shake=9 * max(0, 1 - abs(p - 0.25) * 8), t=t)
    if k == 4:  # 1945: planes drop leaflets
        im = jungle(t, night=False); d = ImageDraw.Draw(im)
        px = -300 + p * 1700
        plane(d, px, 560, 0.9, t)
        for i in range(10):
            st = i * 0.08
            if p < st: continue
            u = (p - st) / (1 - st)
            leaflet(d, 980 - i * 95 + math.sin(t * 2 + i) * 30, 600 + u * 650, 0.6, math.sin(t * 4 + i) * 0.8)
        big(d, 540, 300, "1945", 200)
        if p > 0.45:
            leaflet(d, 540, 900, 1.7 * ease((p - 0.45) * 4), 0.0)
        return cinematic(im, light=(540, 900), warm=(255, 235, 190), strength=0.7)
    if k == 5:  # he thinks it's a trick
        im = jungle(t); d = ImageDraw.Draw(im)
        onoda(d, 380, 1250, 1.6, t, arms="point", face="smile")
        if p < 0.5:
            leaflet(d, 780, 900, 1.2, 0.0)
        else:  # leaflet torn in two
            q = ease((p - 0.5) * 3)
            leaflet(d, 700 - q * 60, 900 + q * 200, 0.6, -0.8 * q, txt="")
            leaflet(d, 860 + q * 60, 900 + q * 220, 0.6, 0.9 * q, txt="")
        bubble(d, 600, 600, "זה תרגיל!", 1.0, size=72)
        tag(d, 540, 320, "לא מאמין", 90, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(540, 950), warm=(200, 255, 190))
        return punch(im, 1 + 0.06 * ease((p - 0.5) * 4), 700, 900, shake=10 * max(0, 1 - abs(p - 0.52) * 10), t=t)
    if k == 6:  # years pass: Japan rebuilds, man on the moon - he's still in the jungle
        yr = 1946 + int(28 * ease(p))
        if p < 0.4:  # city rising
            im = vgrad((120, 170, 220), (220, 230, 240)); d = ImageDraw.Draw(im)
            q = ease(p / 0.35)
            for i in range(8):
                h = (220 + (i * 97) % 380) * q
                x = 70 + i * 125
                d.rectangle((x, 1250 - h, x + 105, 1250), fill=(90 + i * 8, 100 + i * 6, 120), outline=INK, width=3)
                for wy in range(int(1250 - h) + 25, 1230, 45):
                    d.rectangle((x + 18, wy, x + 42, wy + 22), fill=(255, 230, 140)); d.rectangle((x + 62, wy, x + 86, wy + 22), fill=(255, 230, 140))
            d.rectangle((0, 1250, W, H), fill=(70, 70, 80))
            tag(d, 540, 500, "יפן נבנית מחדש", 66, fill=WHITE)
            im = cinematic(im, light=(540, 900), warm=(255, 230, 190), strength=0.5)
        elif p < 0.72:  # moon landing
            im = sky_night(t, 9); d = ImageDraw.Draw(im)
            d.ellipse((140, 700, 940, 1500), fill=(200, 200, 195))
            for (cx, cy, r) in ((380, 900, 50), (650, 1000, 70), (500, 1150, 40)): d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(170, 170, 165))
            q = ease((p - 0.4) / 0.25)
            lx, ly = 560, 560 + q * 180
            d.polygon([(lx - 60, ly), (lx + 60, ly), (lx + 40, ly - 80), (lx - 40, ly - 80)], fill=(220, 190, 90))
            d.line((lx - 50, ly, lx - 80, ly + 60), fill=(200, 200, 200), width=6); d.line((lx + 50, ly, lx + 80, ly + 60), fill=(200, 200, 200), width=6)
            tag(d, 540, 500, "אדם על הירח", 66, fill=WHITE)
            im = cinematic(im, light=(540, 900), warm=(220, 230, 255), strength=0.6)
        else:  # still in the jungle
            im = jungle(t); d = ImageDraw.Draw(im)
            onoda(d, 540, 1250, 1.6, t)
            tag(d, 540, 500, "והוא? עדיין בג'ונגל", 66, fill=WHITE)
            im = cinematic(im, light=(540, 950), warm=(200, 255, 190))
        d = ImageDraw.Draw(im)
        big(d, 540, 300, str(yr), 200)
        return im
    if k == 7:  # 1974: young adventurer Norio Suzuki finds him in 4 days
        im = jungle(t, night=False, seed=8); d = ImageDraw.Draw(im)
        q = ease(p / 0.6)
        suzuki(d, 80 + q * 300, 1250, 1.4, t, walk=q < 1, arms="up" if p > 0.65 else "down", face="wow" if p > 0.65 else "smile")
        onoda(d, 830, 1250, 1.4, t, face="wow" if p > 0.65 else "smile")
        big(d, 540, 300, "1974", 200)
        tag(d, 540, 470, "נוריו סוזוקי", 62, fill=WHITE)
        days = min(4, 1 + int(p / 0.15))
        tag(d, 540, 620, f"יום {days}", 70, fill=GOLD if days < 4 else RED, tcol=NAVY if days < 4 else WHITE)
        im = cinematic(im, light=(540, 950), warm=(255, 235, 190), strength=0.7)
        if p > 0.65:
            return punch(im, 1 + 0.06 * ease((p - 0.65) * 4), 540, 1000, shake=8 * max(0, 1 - (p - 0.65) * 10), t=t)
        return im
    if k == 8:  # he refuses: only my commander
        im = jungle(t); d = ImageDraw.Draw(im)
        suzuki(d, 230, 1250, 1.3, t, face="sad")
        onoda(d, 720, 1250, 1.5, t, arms="point")
        bubble(d, 640, 820, "רק המפקד שלי!", 1.0, size=66)
        tag(d, 540, 320, "מסרב לחזור", 86, fill=RED, tcol=WHITE)
        if p > 0.6:
            tag(d, 540, 470, "אבל...", 70, fill=GOLD)
        return cinematic(im, light=(600, 950), warm=(200, 255, 190))
    if k == 9:  # the commander, now a bookseller, arrives and frees him
        if p < 0.4:
            im = night_room_bg(); d = ImageDraw.Draw(im)
            d.rectangle((0, 1250, W, H), fill=(70, 48, 34))
            d.rectangle((520, 500, 1000, 1250), fill=(90, 60, 40))
            for sh in range(4):
                d.rectangle((520, 600 + sh * 160, 1000, 615 + sh * 160), fill=(60, 40, 28))
                books(d, 650, 595 + sh * 160, 4, 0.8); books(d, 860, 595 + sh * 160, 3, 0.8)
            commander(d, 300, 1250, 1.5, t)
            tag(d, 540, 320, "המפקד הישן", 86)
            tag(d, 300, 470, "מוכר ספרים", 62, fill=WHITE)
            return cinematic(im, light=(400, 950), warm=(255, 210, 160))
        im = jungle(t, night=False, seed=8); d = ImageDraw.Draw(im)
        q = ease((p - 0.4) * 5)
        commander(d, 300, 1250, 1.5, t, paper=True)
        onoda(d, 760, 1250, 1.5, t, face="wow" if p > 0.7 else "smile", arms="up" if p > 0.8 else "down")
        if p > 0.6:
            q2 = ease((p - 0.6) * 5)
            bubble(d, 380, 820, "אתה משוחרר", 0.6 + 0.4 * q2, size=70)
            im = cinematic(im, light=(540, 950), warm=(255, 235, 190), strength=0.7)
            return punch(im, 1 + 0.09 * q2, 540, 900, shake=10 * max(0, 1 - (p - 0.6) * 8), t=t)
        tag(d, 540, 320, "מגיע לאי", 86)
        return cinematic(im, light=(540, 950), warm=(255, 235, 190), strength=0.7)
    if k == 10:  # 29 years - home to Japan
        im = sky_night(t, 31); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, H), fill=(40, 40, 50))
        jumbo(d, -200 + p * 1100, 760 - p * 180, 0.55, t, stripe=False)
        japan_flag(d, 140, 880, 1.0, t)
        onoda(d, 640, 1250, 1.5, t, arms="up")
        big(d, 540, 320, "29 שנה", 200)
        for i in range(6):
            a = t * 1.2 + i
            d.text((640 + math.cos(a) * 280, 1000 + math.sin(a) * 120), "★", font=F(56), fill=GOLD, anchor="mm")
        return cinematic(im, light=(540, 950), warm=(255, 215, 160))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        DD = {1: 4, 2: 7.6, 3: 6.6, 4: 7.4, 5: 5.4, 6: 8.6, 7: 9.1, 8: 9.3, 9: 6.7, 10: 7}
        shots = [(1, 0.3), (1, 3), (2, 2), (2, 6), (3, 4), (4, 2), (4, 6), (5, 1.5), (5, 4.5), (6, 1.5), (6, 4.5), (6, 7.5), (7, 3), (7, 8), (8, 4), (9, 1.5), (9, 5.5), (10, 4)]
        o = Image.new("RGB", (216 * 9, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, DD[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 9) * 216, (i // 9) * 384))
        o.save(f"{D}/../../../frames031.jpg")
        make_cover().resize((432, 768)).save(f"{D}/../../../cover031.jpg")
    else:
        total = render_video(D, 10, scene, SUBS, os.path.join(D, "..", "031.mp4"), ROOT, SUB_SIZE=58)
        print(f"{total:.1f}s")
