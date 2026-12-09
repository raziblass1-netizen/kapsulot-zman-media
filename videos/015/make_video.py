"""Video 015 (long, dramatic, Herzl voice) – אפולו 13: יוסטון, יש לנו בעיה (1970)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "1970: מיכל חמצן מתפוצץ בדרך לירח",
    3: "הנחיתה בוטלה – רק לחזור בחיים",
    4: "רכב הנחיתה: 2 אנשים ליומיים... עכשיו 3 לארבעה ימים",
    5: "הפחמן הדו-חמצני מצטבר – האוויר נגמר",
    6: "שקיות, קרטון וסלוטייפ – וזה עובד!",
    7: "סביב הירח – הכי רחוק שבני אדם הגיעו",
    8: "אש סביב הקפסולה... ושקט ברדיו",
}
COVER = ("יוסטון,", "יש לנו בעיה", "400,000 ק\"מ מהבית", "סיפורי חלל")
F = lambda n: ImageFont.truetype(FB, n)

def space_bg(t, seed=5):
    im = vgrad((3, 5, 15), (12, 18, 40)); d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(seed)
    for i in range(140):
        x, y = rnd.randint(0, W), rnd.randint(0, H); tw = 0.5 + 0.5 * math.sin(t * 2 + i)
        r = rnd.rand() * 2.2 + 0.6 * tw; d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 235, 255))
    return im

def earth(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 100, 190))
    for ox, oy, rr in ((-0.3, -0.2, 0.35), (0.25, 0.15, 0.3), (-0.1, 0.45, 0.22), (0.4, -0.4, 0.18)):
        d.ellipse((x + ox * r - rr * r, y + oy * r - rr * r * 0.7, x + ox * r + rr * r, y + oy * r + rr * r * 0.7), fill=(70, 150, 80))
    d.arc((x - r, y - r, x + r, y + r), 200, 340, fill=(160, 210, 255), width=max(2, int(r * 0.06)))

def moon(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 200, 195))
    for ox, oy, rr in ((-0.3, -0.2, 0.18), (0.3, 0.3, 0.14), (0.1, -0.45, 0.1), (-0.35, 0.4, 0.12)):
        d.ellipse((x + ox * r - rr * r, y + oy * r - rr * r, x + ox * r + rr * r, y + oy * r + rr * r), fill=(165, 165, 160))

def ship(d, x, y, s=1.0, damaged=False, t=0.0):
    """Apollo CSM + LM docked, pointing right."""
    d.rectangle((x - 160 * s, y - 55 * s, x + 60 * s, y + 55 * s), fill=(205, 210, 215))
    d.polygon([(x + 60 * s, y - 55 * s), (x + 150 * s, y - 12 * s), (x + 150 * s, y + 12 * s), (x + 60 * s, y + 55 * s)], fill=(225, 228, 232))
    d.polygon([(x - 160 * s, y - 35 * s), (x - 230 * s, y - 60 * s), (x - 230 * s, y + 60 * s), (x - 160 * s, y + 35 * s)], fill=(90, 90, 95))
    for i in range(4): d.line((x - 150 * s + i * 50 * s, y - 55 * s, x - 150 * s + i * 50 * s, y + 55 * s), fill=(160, 165, 170), width=max(1, int(3 * s)))
    # LM on the nose
    d.rectangle((x + 150 * s, y - 45 * s, x + 230 * s, y + 45 * s), fill=GOLD)
    d.polygon([(x + 230 * s, y - 45 * s), (x + 280 * s, y - 70 * s), (x + 280 * s, y + 70 * s), (x + 230 * s, y + 45 * s)], fill=(190, 190, 195))
    if damaged:
        d.polygon([(x - 120 * s, y - 55 * s), (x - 60 * s, y - 55 * s), (x - 80 * s, y - 10 * s), (x - 105 * s, y - 25 * s)], fill=(30, 30, 35))
        rnd = np.random.RandomState(int(t * 10))
        for i in range(14):  # venting oxygen cloud
            a = -math.pi / 2 + (rnd.rand() - 0.5) * 1.6; dist = (20 + (t * 90 + i * 37) % 220) * s
            px, py = x - 90 * s + math.cos(a) * dist, y - 55 * s + math.sin(a) * dist
            r = (10 + dist * 0.12)
            d.ellipse((px - r, py - r, px + r, py + r), fill=(200, 215, 235))

def boom(d, x, y, q, s=1.0):
    for r, col in ((260, (255, 120, 40)), (190, (255, 180, 60)), (110, (255, 240, 170))):
        rr = r * s * ease(q * 1.5) * (1 - 0.3 * max(0, q - 0.6))
        pts = []
        for i in range(18):
            a = i * math.pi / 9; k = 1 if i % 2 else 0.62
            pts.append((x + math.cos(a) * rr * k, y + math.sin(a) * rr * k))
        d.polygon(pts, fill=col)

def astronaut(d, x, y, s=1.0, t=0.0, i=0, tired=False):
    bob = math.sin(t * 1.5 + i * 2) * 10 * s
    y = y + bob
    d.rounded_rectangle((x - 45 * s, y - 60 * s, x + 45 * s, y + 70 * s), radius=int(24 * s), fill=(235, 235, 238))
    d.ellipse((x - 48 * s, y - 150 * s, x + 48 * s, y - 54 * s), fill=(235, 235, 238))
    d.ellipse((x - 34 * s, y - 132 * s, x + 34 * s, y - 72 * s), fill=SKIN)
    for sx in (-1, 1): d.ellipse((x + sx * 12 * s - 5 * s, y - 112 * s, x + sx * 12 * s + 5 * s, y - 102 * s), fill=INK)
    if tired:
        d.arc((x - 12 * s, y - 92 * s, x + 12 * s, y - 78 * s), 200, 340, fill=INK, width=max(2, int(3 * s)))
    else:
        d.arc((x - 12 * s, y - 98 * s, x + 12 * s, y - 80 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))
    d.rectangle((x - 20 * s, y - 30 * s, x + 20 * s, y + 5 * s), fill=(40, 80, 160))
    for sx in (-1, 1):
        d.line((x + sx * 42 * s, y - 40 * s, x + sx * 70 * s, y + 20 * s), fill=(235, 235, 238), width=int(22 * s))

def tag(d, x, y, txt, size=70, fill=GOLD, tcol=NAVY):
    w = d.textlength(txt, font=F(size))
    d.rounded_rectangle((x - w / 2 - 34, y - size * 0.75, x + w / 2 + 34, y + size * 0.75), radius=int(size * 0.7), fill=fill)
    d.text((x, y), txt, font=F(size), fill=tcol, anchor="mm", direction="rtl")

def gauge(d, x, y, val, label):
    d.rounded_rectangle((x - 240, y - 70, x + 240, y + 70), radius=20, fill=(20, 25, 35), outline=(120, 130, 150), width=4)
    col = (90, 200, 90) if val < 0.5 else ((240, 190, 60) if val < 0.8 else RED)
    d.rectangle((x - 210, y + 5, x - 210 + 420 * val, y + 45), fill=col)
    d.rectangle((x - 210, y + 5, x + 210, y + 45), outline=(150, 150, 160), width=3)
    d.text((x, y - 32), label, font=F(44), fill=WHITE, anchor="mm", direction="rtl")

def control_room(t, tense=True):
    im = vgrad((25, 30, 40), (45, 50, 62)); d = ImageDraw.Draw(im)
    d.rectangle((60, 380, 1020, 860), fill=(15, 20, 30), outline=(90, 100, 120), width=8)
    d.arc((140, 440, 940, 820), 200, 340, fill=(80, 200, 120), width=4)
    px = 540 + math.cos(t * 0.6) * 360
    d.ellipse((px - 14, 560 - 14, px + 14, 560 + 14), fill=(255, 230, 120))
    for i in range(4):
        x = 170 + i * 250
        d.rounded_rectangle((x - 100, 1050, x + 100, 1160), radius=12, fill=(70, 75, 85))
        d.rectangle((x - 70, 990, x + 70, 1060), fill=(30, 60, 50))
        for j in range(3): d.line((x - 55, 1005 + j * 18, x - 55 + (60 + (i * 37 + j * 23) % 50), 1005 + j * 18), fill=(110, 230, 150), width=5)
        person(d, x, 1290, 0.8, t, body=WHITE, hair="dark", arms="hold" if tense else "up", face="sad" if tense else "wow", tie=(30, 40, 70))
    return im

def capsule(d, x, y, s=1.0, t=0.0, fire=0.0):
    if fire > 0:
        for i in range(10):
            fl = 1 + 0.15 * math.sin(t * 20 + i)
            w = (120 + i * 18) * s * fire * fl; h = (90 + i * 45) * s * fire * fl
            c = (255, max(60, 230 - i * 18), 40)
            d.ellipse((x - w, y + 40 * s - h * 0.25, x + w, y + 40 * s + h), fill=c)
    d.polygon([(x - 120 * s, y + 60 * s), (x + 120 * s, y + 60 * s), (x + 30 * s, y - 120 * s), (x - 30 * s, y - 120 * s)], fill=(190, 195, 200))
    d.chord((x - 125 * s, y + 20 * s, x + 125 * s, y + 100 * s), 0, 180, fill=(120, 80, 50))

def make_cover(t=0.0):
    im = space_bg(t); d = ImageDraw.Draw(im)
    earth(d, 900, 1620, 280)
    ship(d, 470, 1320, 1.25, damaged=True, t=2.0)
    return cover(cinematic(im, light=(500, 1300), warm=(200, 220, 255)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:
        im = space_bg(t); d = ImageDraw.Draw(im)
        moon(d, 860, 420, 120); earth(d, 160, 1250, 200)
        tag(d, 540, 340, "אפריל 1970", 70)
        sx = 300 + p * 180
        if p < 0.45:
            ship(d, sx, 860, 1.0)
            return im
        q = (p - 0.45) / 0.55
        ship(d, sx, 860, 1.0, damaged=True, t=t)
        boom(d, sx - 90, 805, q, 1.0)
        if q > 0.3: tag(d, 540, 500, "פיצוץ!", 110, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(int(sx), 860), warm=(255, 170, 90))
        return punch(im, 1 + 0.15 * ease(q * 2), sx, 860, shake=14 * (1 - q), t=t)
    if k == 3:
        im = space_bg(t, 6); d = ImageDraw.Draw(im)
        moon(d, 820, 760, 230)
        ship(d, 330, 1080, 0.8, damaged=True, t=t)
        d.line((640, 560, 1000, 960), fill=RED, width=22); d.line((1000, 560, 640, 960), fill=RED, width=22)
        tag(d, 540, 340, "הנחיתה בוטלה", 76, fill=RED, tcol=WHITE)
        if p > 0.45:
            earth(d, 200, 520, 90 + 20 * math.sin(t * 2))
            tag(d, 540, 1300, "המטרה: הביתה בחיים", 58)
        return im
    if k == 4:
        im = vgrad((40, 40, 48), (20, 20, 26)); d = ImageDraw.Draw(im)
        d.polygon([(140, 520), (940, 520), (1000, 1300), (80, 1300)], fill=(70, 68, 60), outline=GOLD)
        d.rectangle((420, 600, 660, 760), fill=(10, 15, 35))
        d.ellipse((470, 640, 520, 690), fill=(40, 100, 190))
        n = 2 if p < 0.4 else 3
        xs = [380, 700] if n == 2 else [290, 540, 790]
        for i, x in enumerate(xs): astronaut(d, x, 1130, 1.25, t, i)
        if p < 0.4:
            tag(d, 540, 360, "תוכנן ל-2 אנשים, יומיים", 60)
        else:
            tag(d, 540, 360, "עכשיו: 3 אנשים, 4 ימים!", 62, fill=RED, tcol=WHITE)
            im = punch(im, 1 + 0.06 * ease((p - 0.4) * 4), 540, 900, t=t)
        return im
    if k == 5:
        im = vgrad((40, 40, 48), (20, 20, 26)); d = ImageDraw.Draw(im)
        for i, x in enumerate((290, 540, 790)): astronaut(d, x, 1210, 1.15, t, i, tired=p > 0.4)
        gauge(d, 540, 520, 0.35 + 0.6 * ease(p), "פחמן דו-חמצני")
        if p > 0.55:
            a = int(110 * ease((p - 0.55) * 3))
            ov = Image.new("RGB", (W, H), (120, 20, 20)); im = Image.blend(im, ov, a / 400)
            d = ImageDraw.Draw(im); tag(d, 540, 330, "האוויר נגמר", 80, fill=RED, tcol=WHITE)
        return im
    if k == 6:
        if p < 0.45:
            im = control_room(t, tense=True); d = ImageDraw.Draw(im)
            tag(d, 540, 300, "יוסטון: מאלתרים פתרון", 60)
            items = [("שקיות", 260), ("קרטון", 540), ("סלוטייפ", 820)]
            for i, (txt, x) in enumerate(items):
                if p > 0.08 + i * 0.12: tag(d, x, 640, txt, 56, fill=WHITE)
            return im
        q = (p - 0.45) / 0.55
        im = vgrad((40, 40, 48), (20, 20, 26)); d = ImageDraw.Draw(im)
        # square filter + round hole + taped bag
        d.rectangle((260, 640, 560, 940), fill=(110, 110, 120), outline=WHITE, width=6)
        d.ellipse((620, 690, 820, 890), fill=(30, 30, 35), outline=WHITE, width=6)
        d.polygon([(560, 700), (640, 740), (640, 840), (560, 880)], fill=(220, 230, 240))
        for yy in (720, 790, 860): d.line((540, yy, 660, yy), fill=(170, 170, 175), width=16)
        astronaut(d, 540, 1270, 1.0, t, 0, tired=q < 0.5)
        gauge(d, 540, 420, 0.95 - 0.7 * ease(q), "פחמן דו-חמצני")
        if q > 0.55: tag(d, 540, 1050, "זה עובד!", 90, fill=(60, 170, 90), tcol=WHITE)
        return im
    if k == 7:
        im = space_bg(t, 7); d = ImageDraw.Draw(im)
        moon(d, 540, 820, 260)
        a = math.pi * (0.95 + 1.3 * p)
        sx, sy = 540 + math.cos(a) * 400, 820 + math.sin(a) * 330
        ship(d, sx, sy, 0.45, damaged=True, t=t)
        earth(d, 160, 330, 55)
        tag(d, 540, 1270, "400,171 ק\"מ מכדור הארץ", 58)
        if p > 0.5: tag(d, 540, 1150, "שיא של כל הזמנים", 56, fill=WHITE)
        return im
    if k == 8:
        im = vgrad((30, 20, 40), (90, 50, 40)); d = ImageDraw.Draw(im)
        if p < 0.45:
            capsule(d, 540 + math.sin(t * 25) * 6, 780 + p * 300, 1.4, t, fire=1.0)
            im = cinematic(im, light=(540, 900), warm=(255, 160, 80))
            return punch(im, 1.05, 540, 900, shake=10, t=t)
        q = (p - 0.45) / 0.55
        im = control_room(t, tense=True); d = ImageDraw.Draw(im)
        d.rectangle((60, 380, 1020, 860), fill=(15, 20, 30), outline=(90, 100, 120), width=8)
        d.text((540, 560), "NO SIGNAL", font=F(84), fill=(200, 60, 60), anchor="mm")
        secs = int(q * 6 * 60 / 1.0) % 600
        d.text((540, 700), f"{secs // 60}:{secs % 60:02d}", font=F(100), fill=WHITE, anchor="mm")
        tag(d, 540, 300, "שקט ברדיו...", 70)
        return im
    if k == 9:
        if p < 0.55:
            im = vgrad((120, 180, 230), (40, 100, 170)); d = ImageDraw.Draw(im)
            d.rectangle((0, 1150, W, H), fill=(30, 80, 140))
            for i in range(3):
                cx = 340 + i * 200; cy = 520 + p * 260
                d.chord((cx - 120, cy - 120, cx + 120, cy + 80), 180, 360, fill=(240, 120, 50) if i % 2 else WHITE)
                d.line((cx, cy - 20, 540, 960 + p * 150), fill=(80, 80, 80), width=3)
            capsule(d, 540, 960 + p * 150, 0.9, t)
            tag(d, 540, 300, "הם חיים!", 110, fill=(60, 170, 90), tcol=WHITE)
            return im
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        earth(d, 330, 1450, 60)
        bubble(d, 440, 1280, "?", 0.8, col=(255, 240, 170))
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 4), (2, 1.5), (2, 4.5), (3, 4.5), (4, 1), (4, 4.5), (5, 4.5), (6, 1.5), (6, 4.5), (7, 4.5), (8, 1.5), (8, 4.5), (9, 1.5), (9, 4.5)]
        o = Image.new("RGB", (270 * 7, 480 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 5.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=70)
            o.paste(im.resize((270, 480)), ((i % 7) * 270, (i // 7) * 480))
        o.save("/tmp/f015.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "015.mp4"), ROOT, SUB_SIZE=62)
        print(f"{total:.1f}s")
