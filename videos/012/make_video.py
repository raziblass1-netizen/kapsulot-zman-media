"""Video 012 (short) – מארק טוויין ושביט האלי (1835 / 1910)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "השביט עובר וטוויין נולד",
    3: "באתי עם השביט ואלך איתו",
    4: "השביט חוזר וטוויין נפרד",
}
COVER = ("75 שנה", "מארק טוויין ושביט האלי", "נולד איתו... ונפרד איתו!", "קפסולה מהירה")
SUIT = (232, 230, 222)

def comet(d, x, y, s=1.0, ang=2.6, t=0.0):
    """Comet head at x,y with tail pointing in direction ang (radians)."""
    for i in range(26, 0, -1):
        r = (6 + i * 3.2) * s
        cx = x + math.cos(ang) * i * 22 * s + math.sin(t * 6 + i) * 3
        cy = y + math.sin(ang) * i * 22 * s
        c = int(255 - i * 5)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(c, c, min(255, c + 30)))
    for r, col in ((46, (120, 180, 255)), (34, (200, 230, 255)), (22, (255, 255, 255))):
        d.ellipse((x - r * s, y - r * s, x + r * s, y + r * s), fill=col)

def sun(d, x, y, s=1.0, t=0.0):
    for i in range(12):
        a = i * math.pi / 6 + t * 0.6
        d.line((x + math.cos(a) * 95 * s, y + math.sin(a) * 95 * s, x + math.cos(a) * 140 * s, y + math.sin(a) * 140 * s), fill=(255, 200, 60), width=int(12 * s))
    d.ellipse((x - 85 * s, y - 85 * s, x + 85 * s, y + 85 * s), fill=(255, 215, 80))

def twain(d, x, y, s=1.0, t=0.0, arms="down", face="smile"):
    person(d, x, y, s, t, body=SUIT, hair="wild", arms=arms, face=face, mustache=True, tie=(40, 40, 50))

def cradle(d, x, y, s=1.0, t=0.0):
    sw = math.sin(t * 3) * 8 * s
    d.chord((x - 130 * s + sw, y - 110 * s, x + 130 * s + sw, y + 40 * s), 0, 180, fill=(150, 100, 60))
    d.ellipse((x - 120 * s + sw, y - 60 * s, x - 40 * s + sw, y + 10 * s), fill=SKIN)
    d.rounded_rectangle((x - 50 * s + sw, y - 50 * s, x + 110 * s + sw, y + 5 * s), radius=int(20 * s), fill=(170, 200, 240))

def year_tag(d, x, y, txt, size=110):
    f = ImageFont.truetype(FB, size)
    d.text((x, y), txt, font=f, fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(10, 14, 30))

def make_cover(t=0.0):
    im = night_bg(t); d = ImageDraw.Draw(im)
    comet(d, 800 + math.sin(t) * 10, 1120, 1.0, ang=-2.95, t=t)
    twain(d, 380, 1400, 1.25, t, arms="point")
    return cover(cinematic(im, light=(520, 1150)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 5:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        comet(d, 300, 1450, 0.5, ang=-2.7, t=t)
        bubble(d, 420, 1300, "?", 0.8, col=(255, 240, 170))
        return im
    if k == 2:
        im = night_bg(t); d = ImageDraw.Draw(im)
        sun(d, 170, 560, 0.9, t)
        a = -0.7 + p * 1.5  # comet swings around the sun
        cx, cy = 170 + math.cos(a) * 520, 560 + math.sin(a) * 300
        comet(d, cx, cy, 0.8, ang=math.atan2(cy - 560, cx - 170), t=t)
        year_tag(d, 720, 340, "1835")
        if p > 0.5:
            q = ease((p - 0.5) * 4)
            cradle(d, 620, 1230, 1.1 * q + 0.01, t)
            d.rounded_rectangle((450, 960, 790, 1060), radius=30, fill=WHITE, outline=INK, width=4)
            d.text((620, 1010), "מארק טוויין", font=ImageFont.truetype(FB, 56), fill=NAVY, anchor="mm", direction="rtl")
        return im
    if k == 3:
        im = night_bg(t); d = ImageDraw.Draw(im)
        # orbit loop "every 75 years"
        d.ellipse((120, 360, 960, 760), outline=(120, 150, 210), width=5)
        a = t * 1.4
        comet(d, 540 + math.cos(a) * 420, 560 + math.sin(a) * 200, 0.55, ang=a + math.pi / 2 + math.pi, t=t)
        d.rounded_rectangle((330, 520, 750, 610), radius=40, fill=GOLD)
        d.text((540, 565), "כל 75 שנה", font=ImageFont.truetype(FB, 60), fill=NAVY, anchor="mm", direction="rtl")
        twain(d, 300, 1290, 1.15, t, arms="point" if p > 0.3 else "down")
        if p > 0.3:
            d.rounded_rectangle((420, 860, 1030, 1060), radius=40, fill=WHITE, outline=INK, width=4)
            d.polygon([(470, 1055), (440, 1120), (530, 1058)], fill=WHITE)
            f = ImageFont.truetype(FB, 54)
            d.text((725, 915), "באתי עם השביט...", font=f, fill=NAVY, anchor="mm", direction="rtl")
            d.text((725, 1000), "ואלך איתו!", font=f, fill=(200, 45, 45), anchor="mm", direction="rtl")
        return im
    if k == 4:
        im = night_bg(t); d = ImageDraw.Draw(im)
        sun(d, 170, 560, 0.9, t)
        a = -1.6 + min(p, 0.55) * 3.0
        cx, cy = 170 + math.cos(a) * 480, 560 + math.sin(a) * 280
        comet(d, cx, cy, 0.8, ang=math.atan2(cy - 560, cx - 170), t=t)
        year_tag(d, 760, 330, "1910")
        # empty armchair with Twain's hat – gentle way to say goodbye
        d.rounded_rectangle((260, 960, 600, 1250), radius=40, fill=(130, 50, 50))
        d.rounded_rectangle((300, 1100, 560, 1200), radius=20, fill=(160, 70, 70))
        d.ellipse((350, 1050, 510, 1100), fill=SUIT); d.rectangle((385, 1010, 475, 1078), fill=SUIT)
        if p >= 0.55:
            d.rounded_rectangle((420, 760, 1020, 880), radius=40, fill=GOLD)
            d.text((720, 820), "יום אחד אחרי!", font=ImageFont.truetype(FB, 70), fill=NAVY, anchor="mm", direction="rtl")
            im = cinematic(im, light=(560, 900))
            return punch(im, 1 + 0.16 * ease((p - 0.55) * 4), 560, 860, shake=7 if p < 0.75 else 0, t=t)
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 6):
            im = scene(k, 4.0, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
            im.resize((360, 640)).save(f"/tmp/f012_{k}.jpg")
        scene(2, 1.0, 5.0, 1.0).resize((360, 640)).save("/tmp/f012_2a.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "012.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
