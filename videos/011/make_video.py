"""Video 011 – הצונאמי של 2004: קו פי פי וטילי סמית'. Respectful tone, no people harmed on screen."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "26.12.2004: רעידת אדמה מתחת לים",
    3: "צונאמי חוצה את האוקיינוס ההודי",
    4: "קו פי פי: הים נסוג משני הצדדים",
    5: "10:37 – הגלים נפגשים באמצע",
    6: "טילי, בת 10, זיהתה את הסימנים",
    7: "החוף פונה – כ-100 איש ניצלו",
    8: "הים נסוג? רצים למקום גבוה!",
}
COVER = ("10:37", "הים נעלם, ואז חזר", "וילדה הצילה 100 איש", "אסונות שלא שכחנו")
SEA = (40, 110, 170); DEEP = (25, 70, 130); SAND = (235, 215, 160); LAND = (90, 150, 80)

def wave_front(d, x, y0, y1, dirn=1, t=0.0, h=120):
    pts = []
    for i in range(30):
        y = y0 + (y1 - y0) * i / 29
        pts.append((x + math.sin(i * 0.8 + t * 5) * 18, y))
    back = [(x - dirn * h, y1), (x - dirn * h, y0)]
    d.polygon(pts + back, fill=(60, 140, 200))
    for (px, py) in pts[::2]:
        d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(235, 245, 255))

def palm(d, x, y, s=1.0):
    d.line((x, y, x + 10 * s, y - 120 * s), fill=(120, 85, 50), width=int(12 * s))
    for a in (-2.6, -2.0, -1.2, -0.6, -1.6):
        d.line((x + 10 * s, y - 120 * s, x + 10 * s + math.cos(a) * 70 * s, y - 120 * s + math.sin(a) * 40 * s + 20 * s), fill=(60, 140, 60), width=int(10 * s))

def hut(d, x, y, s=1.0):
    d.rectangle((x - 40 * s, y - 50 * s, x + 40 * s, y), fill=(200, 160, 110))
    d.polygon([(x - 55 * s, y - 50 * s), (x, y - 95 * s), (x + 55 * s, y - 50 * s)], fill=(160, 70, 50))

def island_top(d, recede=0.0, t=0.0, waves=0.0):
    """Top view of Ko Phi Phi Don: two hills (top/bottom), low sandy isthmus in the middle, bays left and right."""
    d.rectangle((0, 0, W, H), fill=SEA)
    # sea receding = sand appears along both bays
    gap = 200 * recede
    d.rectangle((180 - gap, 640, 900 + gap, 1020), fill=SAND)
    d.ellipse((220, 250, 860, 720), fill=LAND); d.ellipse((260, 950, 820, 1380), fill=LAND)
    for (x, y) in ((420, 420), (620, 380), (520, 560), (400, 1150), (640, 1120)):
        d.polygon([(x - 60, y + 40), (x, y - 50), (x + 60, y + 40)], fill=(70, 120, 65))
    d.rectangle((180, 690, 900, 970), fill=SAND)
    for i, x in enumerate(range(260, 860, 110)):
        hut(d, x, 860 + (i % 2) * 60, 0.8)
    d.text((540, 1460), "קו פי פי, תאילנד", font=ImageFont.truetype(FB, 54), fill=WHITE, anchor="mm", direction="rtl")
    if waves > 0:
        q = ease(waves)
        wave_front(d, -60 + 470 * q, 650, 1010, 1, t)
        wave_front(d, W + 60 - 470 * q, 650, 1010, -1, t)

def girl(d, x, y, s=1.0, t=0.0, arms="down", face="smile"):
    person(d, x, y, s, t, body=(230, 110, 150), hair="none", arms=arms, face=face)
    hx, hy = x, y - 205 * s
    d.chord((hx - 40 * s, hy - 44 * s, hx + 40 * s, hy + 14 * s), 180, 360, fill=(245, 215, 110))
    for sx in (-1, 1): d.rectangle((hx + sx * 38 * s - 8 * s, hy - 10 * s, hx + sx * 38 * s + 8 * s, hy + 50 * s), fill=(245, 215, 110))

def make_cover(t=0.0):
    im = vgrad((30, 50, 90), (20, 60, 110)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1250, W, H), fill=DEEP)
    for i in range(6): palm(d, 120 + i * 170, 1260, 0.9)
    # giant curling wave on the right
    d.pieslice((420, 700, 1320, 1600), 180, 300, fill=(60, 140, 200))
    d.arc((420, 700, 1320, 1600), 180, 300, fill=(235, 245, 255), width=40)
    for i in range(8):
        a = math.radians(185 + i * 14); d.ellipse((870 + math.cos(a) * 450 - 26, 1150 + math.sin(a) * 450 - 26, 870 + math.cos(a) * 450 + 26, 1150 + math.sin(a) * 450 + 26), fill=WHITE)
    return cover(cinematic(im, light=(540, 1200), warm=(200, 220, 255)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2 or k == 3:
        im = Image.new("RGB", (W, H), DEEP); d = ImageDraw.Draw(im)
        d.polygon([(0, 1100), (260, 980), (420, 1150), (380, 1350), (0, 1450)], fill=LAND)          # Sumatra
        d.polygon([(620, 250), (900, 220), (1000, 600), (860, 900), (760, 700), (700, 450)], fill=LAND)  # Thailand
        d.text((180, 1250), "אינדונזיה", font=ImageFont.truetype(FB, 48), fill=WHITE, anchor="mm", direction="rtl")
        d.text((840, 480), "תאילנד", font=ImageFont.truetype(FB, 48), fill=WHITE, anchor="mm", direction="rtl")
        ex, ey = 230, 920
        if k == 2:
            for i in range(4):
                r = ((t * 120 + i * 60) % 240) + 20
                d.ellipse((ex - r, ey - r, ex + r, ey + r), outline=(255, 90, 70), width=8)
            d.regular_polygon((ex, ey, 34), 5, fill=(255, 220, 80))
            return punch(im, 1.03, W / 2, H / 2, shake=12 * (1 - p) + 3, t=t)
        R = 150 + 1100 * ease(p)
        for i in range(3):
            r = R - i * 90
            if r > 0: d.arc((ex - r, ey - r, ex + r, ey + r), 250, 360, fill=(220, 240, 255), width=14)
        d.regular_polygon((ex, ey, 30), 5, fill=(255, 220, 80))
        return im
    if k == 4:
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        island_top(d, recede=ease(p), t=t)
        if p > 0.5: bubble(d, 540, 180, "הים... נעלם?!", 0.85, col=(255, 240, 170))
        return im
    if k == 5:
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        island_top(d, recede=1 - ease(p), t=t, waves=min(1, p * 1.3))
        return punch(im, 1 + 0.12 * ease(min(1, p * 1.5)), 540, 830, shake=14 * ease(p), t=t)
    if k == 6 or k == 7:
        im = vgrad((140, 200, 240), (200, 230, 250)); d = ImageDraw.Draw(im)
        recede = 1.0 if k == 7 else ease(p)
        sea_x = 640 + 220 * recede
        d.rectangle((0, 1000, W, 1300), fill=SAND)
        d.rectangle((sea_x, 900, W, 1300), fill=SEA)
        for i in range(10):
            bx = sea_x - 20 + (i * 53) % 200; by = 960 + (i * 37) % 300 - (t * 60 % 40)
            d.ellipse((bx - 10, by - 10, bx + 10, by + 10), outline=WHITE, width=4)
        d.rectangle((40, 520, 300, 1000), fill=(235, 230, 215), outline=(150, 140, 120), width=5)  # hotel
        for r in range(3):
            for c in range(2): d.rectangle((80 + c * 120, 560 + r * 140, 160 + c * 120, 640 + r * 140), fill=(120, 170, 220))
        if k == 6:
            girl(d, 500, 1230, 0.9, t, arms="point", face="wow")
            if p > 0.45:
                d.rounded_rectangle((560, 430, 1010, 720), radius=30, fill=WHITE, outline=INK, width=4)
                d.rectangle((600, 470, 970, 640), fill=(40, 70, 55))
                d.text((785, 520), "שיעור גאוגרפיה", font=ImageFont.truetype(FB, 40), fill=WHITE, anchor="mm", direction="rtl")
                d.text((785, 595), "צונאמי", font=ImageFont.truetype(FB, 64), fill=(255, 230, 120), anchor="mm", direction="rtl")
                for j, (cx, cy) in enumerate(((560, 760), (530, 820))): d.ellipse((cx - 14 + j * 6, cy - 14, cx + 14, cy + 14), fill=WHITE, outline=INK, width=3)
        else:
            girl(d, 520, 1230, 0.9, t, arms="up", face="wow")
            bubble(d, 560, 820, "צונאמי!", 1.1, col=(255, 210, 200))
            for i in range(6):
                q = ease(min(1, p * 1.4 + i * 0.05))
                x = max(110 + i * 30, 760 - i * 60 - 600 * q)
                y = 980 if x < 320 else 1240
                person(d, x, y, 0.55, t + i, body=[(60, 120, 200), (200, 120, 60), (90, 160, 90)][i % 3], hair="dark", arms="pump")
            if p > 0.6:
                return punch(im, 1.1, 400, 900, shake=4, t=t)
        return im
    if k == 8:
        if p > 0.62:
            im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
            girl(d, 330, 1640, 0.5, t, arms="up")
            return im
        im = vgrad((150, 200, 235), (210, 235, 250)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, H), fill=SAND)
        d.rectangle((520, 500, 560, 1150), fill=(120, 120, 130))
        for i in range(3):
            d.rectangle((470, 430 - i * 70, 610, 480 - i * 70), fill=(200, 200, 210), outline=(100, 100, 110), width=3)
        if int(t * 3) % 2 == 0: d.ellipse((520, 220, 560, 260), fill=(255, 60, 50))
        d.rounded_rectangle((640, 600, 1020, 900), radius=20, fill=(30, 90, 170))
        d.text((830, 680), "צונאמי", font=ImageFont.truetype(FB, 64), fill=WHITE, anchor="mm", direction="rtl")
        d.text((830, 770), "רצו למקום גבוה", font=ImageFont.truetype(FB, 46), fill=WHITE, anchor="mm", direction="rtl")
        d.polygon([(700, 840), (760, 820), (760, 860)], fill=WHITE)
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 9):
            im = scene(k, 3.0, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
            im.resize((360, 640)).save(f"/tmp/f011_{k}.jpg")
    else:
        total = render_video(D, 8, scene, SUBS, os.path.join(D, "..", "011.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
