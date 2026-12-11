"""Video 019 (long, dramatic) – מבצע שלמה 1991: המטוס שנחת עם יותר אנשים ממה שהמריא.
Facts: 24-25 May 1991, ~36 hours, 14,325 Ethiopian Jews, ~35 aircraft (seats removed), one El Al 747 carried
1,088 per Guinness incl. two babies born on board; captain Arieh Oz counted 1,122 (mothers hid small children)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "איך מכניסים יותר מ-1,000 אנשים למטוס אחד?",
    2: "מאי 1991: מלחמה באתיופיה, המורדים מתקרבים",
    3: "יותר מ-14,000 יהודים מחכים לעלות לישראל",
    4: "ישראל מחליטה: מוציאים את כולם ב-36 שעות",
    5: "בלי כיסאות – 35 מטוסים בלי הפסקה",
    6: "ג'מבו אחד של אל על: יותר מ-1,000 אנשים",
    7: "ובאוויר... נולדו שני תינוקות",
    8: "נחת עם יותר אנשים ממה שהמריא: 1,088 – שיא עולם",
    9: "הטייס ספר 1,122: אמהות החביאו ילדים מתחת לבגדים",
}
COVER = ("1,088", "אנשים במטוס אחד", "והוא נחת עם יותר ממה שהמריא", "סיפורים שלא סיפרו לכם")
F = lambda n: ImageFont.truetype(FB, n)
BLUE = (30, 80, 170)
CLOTH = [(245, 245, 240), (235, 225, 200), (250, 250, 250), (220, 210, 190)]


def tag(d, x, y, txt, size=70, fill=GOLD, tcol=NAVY):
    w = d.textlength(txt, font=F(size))
    d.rounded_rectangle((x - w / 2 - 34, y - size * 0.75, x + w / 2 + 34, y + size * 0.75), radius=int(size * 0.7), fill=fill)
    d.text((x, y), txt, font=F(size), fill=tcol, anchor="mm", direction="rtl")


def big(d, x, y, txt, size=180, col=GOLD):
    d.text((x, y), txt, font=F(size), fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 14, 30))


def sky_night(t, seed=3):
    im = vgrad((6, 10, 30), (28, 36, 80)); d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(seed)
    for i in range(90):
        x, y = rnd.randint(0, W), rnd.randint(0, 1300); tw = 0.5 + 0.5 * math.sin(t * 2.5 + i)
        r = 1.2 + 1.8 * tw; d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 238, 255))
    return im


def israel_flag(d, x, y, s=1.0, t=0.0):
    d.line((x, y, x, y + 300 * s), fill=(150, 150, 155), width=int(9 * s))
    fw, fh = 220 * s, 150 * s
    wav = lambda u: math.sin(t * 4 + u * 4) * 7 * s * u
    d.polygon([(x, y), (x + fw, y + wav(1)), (x + fw, y + fh + wav(1)), (x, y + fh)], fill=WHITE)
    for yy in (0.12, 0.78):
        d.polygon([(x, y + fh * yy), (x + fw, y + fh * yy + wav(1)), (x + fw, y + fh * (yy + 0.1) + wav(1)), (x, y + fh * (yy + 0.1))], fill=BLUE)
    cx, cy, r = x + fw / 2, y + fh / 2 + wav(0.5), 30 * s
    for a0 in (math.pi / 2, -math.pi / 2):
        pts = [(cx + r * math.cos(a0 + i * 2 * math.pi / 3), cy - r * math.sin(a0 + i * 2 * math.pi / 3)) for i in range(3)]
        d.polygon(pts, outline=BLUE, width=max(2, int(5 * s)))


def jumbo(d, x, y, s=1.0, t=0.0, stripe=True, gear=False):
    """Side view of a jumbo jet pointing right. x,y = fuselage center."""
    L, R = 380 * s, 58 * s
    d.polygon([(x - 120 * s, y + 10 * s), (x + 60 * s, y + 10 * s), (x - 120 * s, y + 170 * s), (x - 210 * s, y + 170 * s)], fill=(160, 165, 178))
    d.rounded_rectangle((x - L, y - R, x + L, y + R), radius=int(R), fill=(240, 242, 246))
    d.chord((x + 40 * s, y - R - 42 * s, x + 300 * s, y - R + 40 * s), 180, 360, fill=(240, 242, 246))  # 747 hump
    d.polygon([(x - L + 10 * s, y - 20 * s), (x - L + 90 * s, y - 20 * s), (x - L + 20 * s, y - 210 * s), (x - L - 40 * s, y - 210 * s)], fill=(235, 238, 244))
    if stripe:
        d.rectangle((x - L + 40 * s, y + 6 * s, x + L - 40 * s, y + 20 * s), fill=BLUE)
        d.polygon([(x - L + 15 * s, y - 50 * s), (x - L + 60 * s, y - 50 * s), (x - L, y - 190 * s), (x - L - 30 * s, y - 190 * s)], fill=BLUE)
    for i in range(22):
        wx = x - L + 90 * s + i * 28 * s
        d.ellipse((wx - 6 * s, y - 24 * s, wx + 6 * s, y - 12 * s), fill=(60, 90, 130))
    d.ellipse((x + L - 70 * s, y - 34 * s, x + L - 20 * s, y - 12 * s), fill=(60, 90, 130))
    for ex in (-30, 70):
        d.rounded_rectangle((x + ex * s - 40 * s, y + 60 * s, x + ex * s + 30 * s, y + 92 * s), radius=int(14 * s), fill=(150, 155, 168))
    if gear:
        for gx in (-60, 230):
            d.line((x + gx * s, y + R, x + gx * s, y + R + 40 * s), fill=(80, 80, 90), width=int(8 * s))
            d.ellipse((x + gx * s - 18 * s, y + R + 30 * s, x + gx * s + 18 * s, y + R + 66 * s), fill=(30, 30, 35))


def cabin(d, x0, y0, x1, y1, n, t=0.0, seed=1, seats=False):
    """Cross-section of a cabin packed with n heads (filled row by row)."""
    d.rounded_rectangle((x0 - 18, y0 - 18, x1 + 18, y1 + 18), radius=90, fill=(225, 228, 235))
    d.rounded_rectangle((x0, y0, x1, y1), radius=70, fill=(60, 64, 78))
    rnd = np.random.RandomState(seed)
    cols, rows, k = 15, 9, 0
    cw, rh = (x1 - x0 - 60) / cols, (y1 - y0 - 60) / rows
    for r in range(rows):
        for c in range(cols):
            if seats:
                sx, sy = x0 + 30 + c * cw + cw / 2, y0 + 30 + r * rh + rh / 2
                d.rounded_rectangle((sx - cw * 0.35, sy - rh * 0.3, sx + cw * 0.35, sy + rh * 0.4), radius=8, fill=(40, 80, 150))
                continue
            if k >= n: return
            sx = x0 + 30 + c * cw + cw / 2 + (rnd.rand() - 0.5) * 10
            sy = y0 + 30 + r * rh + rh / 2 + math.sin(t * 3 + k) * 2
            col = CLOTH[k % 4]
            d.ellipse((sx - cw * 0.45, sy, sx + cw * 0.45, sy + rh * 0.55), fill=col)
            d.ellipse((sx - cw * 0.26, sy - rh * 0.35, sx + cw * 0.26, sy + rh * 0.12), fill=(95, 62, 42))
            k += 1


def baby(d, x, y, s=1.0):
    d.ellipse((x - 70 * s, y - 40 * s, x + 70 * s, y + 60 * s), fill=(250, 245, 235))
    d.ellipse((x - 38 * s, y - 70 * s, x + 38 * s, y + 6 * s), fill=(120, 80, 55))
    for sx in (-1, 1): d.arc((x + sx * 14 * s - 8 * s, y - 40 * s, x + sx * 14 * s + 8 * s, y - 28 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))
    d.ellipse((x - 5 * s, y - 20 * s, x + 5 * s, y - 12 * s), fill=(200, 90, 90))


def make_cover(t=0.0):
    im = sky_night(t); d = ImageDraw.Draw(im)
    jumbo(d, 540, 1300, 1.25, t)
    return cover(cinematic(im, light=(540, 1300), warm=(200, 215, 255)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # packed cabin filling up, counter racing
        im = vgrad((14, 18, 36), (34, 40, 70)); d = ImageDraw.Draw(im)
        n = int(135 * ease(min(1, lt / 2.2)))
        cabin(d, 80, 560, 1000, 1180, n, t)
        cnt = int(1088 * ease(min(1, lt / 2.4)))
        big(d, 540, 330, f"{cnt:,}", 190)
        if lt > 1.6: tag(d, 540, 470, "מטוס אחד?!", 60, fill=RED, tcol=WHITE)
        return cinematic(im, light=(540, 850), warm=(255, 210, 160))
    if k == 2:  # war closing in on Addis Ababa
        im = sky_night(t, 4); d = ImageDraw.Draw(im)
        for i, (bx, bw, bh) in enumerate(((60, 140, 260), (210, 120, 380), (340, 170, 300), (520, 130, 440), (660, 160, 320), (830, 190, 280))):
            d.rectangle((bx, 1250 - bh, bx + bw, 1250), fill=(58, 62, 88), outline=(90, 95, 125), width=3)
            for j in range(6):
                if (i + j) % 3: d.rectangle((bx + 20, 1250 - bh + 30 + j * 40, bx + 40, 1250 - bh + 50 + j * 40), fill=(240, 200, 110))
        for i in range(4):
            fx = 150 + i * 260; fl = abs(math.sin(t * 3 + i * 1.7))
            if fl > 0.6: d.ellipse((fx - 60 * fl, 1180 - 40 * fl, fx + 60 * fl, 1180 + 20 * fl), fill=(255, 140, 50))
        for i in range(5):
            ax = -80 + p * 340 if i % 2 else W + 80 - p * 340
            ay = 1050 + i * 40
            sgn = 1 if i % 2 else -1
            d.polygon([(ax, ay - 22), (ax + sgn * 70, ay), (ax, ay + 22)], fill=RED)
        tag(d, 540, 330, "מאי 1991 · אתיופיה", 70)
        if p > 0.45: tag(d, 540, 480, "המורדים מתקרבים", 64, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(540, 1100), warm=(255, 160, 90))
        return punch(im, 1 + 0.06 * p, 540, 1000, t=t)
    if k == 3:  # thousands waiting
        im = vgrad((70, 90, 130), (190, 160, 120)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, H), fill=(150, 120, 85))
        rnd = np.random.RandomState(9)
        for row in range(4):
            for c in range(9):
                x = 70 + c * 118 + (row % 2) * 55 + rnd.randint(-10, 10)
                y = 860 + row * 95
                person(d, x, y, 0.55 + row * 0.08, t, body=CLOTH[(row + c) % 4], face="sad" if (row + c) % 3 == 0 else "smile")
        cnt = int(14000 * ease(p * 1.6))
        big(d, 540, 360, f"{cnt:,}+", 160)
        tag(d, 540, 520, "יהודים מחכים לעלות", 62, fill=WHITE)
        return cinematic(im, light=(540, 900), warm=(255, 210, 150))
    if k == 4:  # the decision: 36 hours
        im = vgrad((10, 20, 50), (30, 50, 100)); d = ImageDraw.Draw(im)
        israel_flag(d, 160, 380, 1.4, t)
        d.ellipse((520, 620, 960, 1060), fill=(240, 240, 245), outline=GOLD, width=14)
        a = -math.pi / 2 + t * 2.2
        d.line((740, 840, 740 + math.cos(a) * 180, 840 + math.sin(a) * 180), fill=RED, width=12)
        d.line((740, 840, 740 + math.cos(a / 12) * 110, 840 + math.sin(a / 12) * 110), fill=INK, width=16)
        d.ellipse((722, 822, 758, 858), fill=INK)
        hrs = max(0, 36 - int(36 * p * 0.4))
        big(d, 540, 1220, f"{hrs}:00:00", 130, col=WHITE)
        if p > 0.25: tag(d, 540, 290, "מוציאים את כולם", 72)
        im = cinematic(im, light=(700, 840), warm=(220, 220, 255))
        return punch(im, 1 + 0.08 * ease(p), 700, 840, t=t)
    if k == 5:  # seats out, then a stream of planes
        im = vgrad((12, 16, 34), (40, 46, 80)); d = ImageDraw.Draw(im)
        if p < 0.45:
            q = p / 0.45
            cabin(d, 80, 560, 1000, 1180, 0, t, seats=True)
            d.rounded_rectangle((80, 560, 1000, 1180), radius=70, fill=(60, 64, 78))
            for i in range(10):
                fly = ease(max(0, q * 1.6 - i * 0.07))
                sx = 160 + (i % 5) * 180 + fly * (300 if i % 2 else -300)
                sy = 700 + (i // 5) * 260 - fly * 520
                d.rounded_rectangle((sx - 50, sy - 40, sx + 50, sy + 50), radius=12, fill=(40, 80, 150))
            tag(d, 540, 330, "מוציאים את הכיסאות", 70, fill=RED, tcol=WHITE)
            return cinematic(im, light=(540, 850), warm=(255, 210, 160))
        q = (p - 0.45) / 0.55
        im = sky_night(t, 5); d = ImageDraw.Draw(im)
        for i in range(7):
            u = (q * 1.8 + i / 7) % 1.0
            x = -300 + u * (W + 600); y = 560 + (i % 4) * 170
            jumbo(d, x, y, 0.32, t)
        cnt = min(35, int(35 * ease(q * 1.4)))
        big(d, 540, 340, f"{cnt}", 200)
        tag(d, 540, 1300, "מטוסים · בלי הפסקה", 62)
        return im
    if k == 6:  # one El Al jumbo, >1,000 people
        im = sky_night(t, 6); d = ImageDraw.Draw(im)
        if p < 0.4:
            jumbo(d, 540 + math.sin(t) * 10, 900, 1.25, t)
            tag(d, 540, 330, "ג'מבו אחד של אל על", 70)
            return cinematic(im, light=(540, 900), warm=(200, 215, 255))
        q = (p - 0.4) / 0.6
        im = vgrad((14, 18, 36), (34, 40, 70)); d = ImageDraw.Draw(im)
        cabin(d, 80, 560, 1000, 1180, 135, t, seed=2)
        cnt = int(1000 * ease(q * 1.3))
        big(d, 540, 330, f"{cnt:,}+", 190)
        im = cinematic(im, light=(540, 850), warm=(255, 210, 160))
        return punch(im, 1 + 0.07 * ease(q), 540, 870, t=t)
    if k == 7:  # babies born mid-air
        im = sky_night(t, 7); d = ImageDraw.Draw(im)
        jumbo(d, 540 + math.sin(t * 0.8) * 20, 1050, 1.0, t)
        if p < 0.45:
            tag(d, 540, 330, "ובאוויר...", 80)
            return cinematic(im, light=(540, 1050), warm=(200, 215, 255))
        q = (p - 0.45) / 0.55
        for i, bx in enumerate((340, 740)):
            if q > i * 0.25:
                s = 1.2 * ease(min(1, (q - i * 0.25) * 4))
                d.ellipse((bx - 120 * s, 640 - 120 * s, bx + 120 * s, 640 + 120 * s), fill=(255, 235, 180))
                baby(d, bx, 650, s)
        big(d, 540, 340, "+2", 200)
        tag(d, 540, 860, "נולדו שני תינוקות!", 66, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(540, 700), warm=(255, 220, 170))
        return punch(im, 1 + 0.12 * ease(q * 2), 540, 650, shake=8 * max(0, 1 - q * 3), t=t)
    if k == 8:  # landing, world record
        im = vgrad((40, 50, 90), (230, 150, 90)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1180, W, H), fill=(50, 50, 55))
        for i in range(8): d.rectangle((40 + i * 140, 1210, 120 + i * 140, 1225), fill=(240, 240, 240))
        if p < 0.4:
            q = p / 0.4
            jumbo(d, 300 + q * 300, 760 + ease(q) * 330, 0.85, t, gear=True)
            tag(d, 540, 330, "נחיתה בישראל", 72)
            return cinematic(im, light=(540, 1000), warm=(255, 190, 130))
        q = (p - 0.4) / 0.6
        jumbo(d, 600 + q * 80, 1090, 0.85, t, gear=True)
        a, b = 1086, 1088
        cnt = a if q < 0.35 else b
        big(d, 540, 420, f"{cnt:,}", 200, col=GOLD if cnt == b else WHITE)
        if q > 0.35:
            crown(d, 540, 230, 1.6)
            tag(d, 540, 640, "שיא עולם", 90, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(540, 700), warm=(255, 200, 140))
        return punch(im, 1 + (0.15 * ease((q - 0.35) * 4) if q > 0.35 else 0), 540, 500, shake=12 * max(0, 1 - abs(q - 0.4) * 8), t=t)
    if k == 9:  # the pilot's count, hidden children
        im = night_room_bg() if p > 2 else vgrad((14, 18, 36), (34, 40, 70)); d = ImageDraw.Draw(im)
        if p < 0.5:
            q = p / 0.5
            person(d, 540, 1180, 2.2, t, body=(30, 40, 70), hair="dark", arms="hold", face="wow", tie=GOLD)
            d.rectangle((540 - 85, 1180 - 2.2 * 205 - 95, 540 + 85, 1180 - 2.2 * 205 - 55), fill=(30, 40, 70))
            d.rectangle((540 - 110, 1180 - 2.2 * 205 - 60, 540 + 110, 1180 - 2.2 * 205 - 45), fill=INK)
            cnt = 1088 + int(34 * ease(q * 1.5))
            big(d, 540, 330, f"{cnt:,}", 200)
            tag(d, 540, 500, "הטייס ספר עוד", 62, fill=WHITE)
            return cinematic(im, light=(540, 800), warm=(255, 210, 160))
        q = (p - 0.5) / 0.5
        for i, x in enumerate((300, 780)):
            person(d, x, 1200, 1.9, t, body=CLOTH[i], face="smile")
            peek = ease(min(1, q * 3 - i * 0.4))
            hx, hy = x + (40 if i else -40), 1200 - 1.9 * 110 - peek * 60
            d.ellipse((hx - 34, hy - 34, hx + 34, hy + 34), fill=(110, 75, 50))
            for sx in (-1, 1): d.ellipse((hx + sx * 11 - 4, hy - 6, hx + sx * 11 + 4, hy + 2), fill=INK)
            d.chord((x - 80, 1200 - 1.9 * 160, x + 80, 1200 - 1.9 * 40), 0, 180, fill=CLOTH[i])
        big(d, 540, 330, "1,122", 200)
        if q > 0.45:
            tag(d, 540, 560, "שלחו לחבר שמתלונן שצפוף לו", 54)
        return cinematic(im, light=(540, 900), warm=(255, 210, 160))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 0.4), (1, 2.6), (2, 4.5), (3, 3), (4, 3), (5, 1.5), (5, 4.5), (6, 1), (6, 4.5), (7, 1), (7, 4.5), (8, 1), (8, 5), (9, 2), (9, 7.5)]
        o = Image.new("RGB", (216 * 8, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 5.0 if k < 8 else 8.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
        o.paste(make_cover().resize((216, 384)), (7 * 216, 384))
        o.save("/tmp/f019.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "019.mp4"), ROOT, SUB_SIZE=60)
        print(f"{total:.1f}s")
