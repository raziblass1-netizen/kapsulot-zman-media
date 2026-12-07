"""Video 009 (short) – 30 בפברואר 1712 בשבדיה."""
import os, sys, random
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "1700: שבדיה משנה לוח שנה",
    3: "מלחמה – והתוכנית נשכחה",
    4: "30 בפברואר, שנת 1712",
}
COVER = ("30 בפברואר", "קרה באמת: שבדיה, 1712", "יום שלא אמור להתקיים!", "קפסולה מהירה")
RED = (200, 45, 45)

def calpage(d, x, y, s=1.0, num="30", month="פברואר", numcol=INK, rot_off=0):
    """Tear-off calendar page centered at x,y."""
    w, h = 220 * s, 280 * s
    d.rounded_rectangle((x - w, y - h, x + w, y + h), radius=int(24 * s), fill=(250, 248, 240), outline=(120, 110, 100), width=max(2, int(5 * s)))
    d.rounded_rectangle((x - w, y - h, x + w, y - h + 130 * s), radius=int(24 * s), fill=RED)
    d.rectangle((x - w, y - h + 90 * s, x + w, y - h + 130 * s), fill=RED)
    for rx in (-120, 0, 120):
        d.ellipse((x + (rx - 14) * s, y - h - 20 * s, x + (rx + 14) * s, y - h + 8 * s), fill=(70, 70, 80))
    d.text((x, y - h + 65 * s), month, font=ImageFont.truetype(FB, int(70 * s)), fill=WHITE, anchor="mm", direction="rtl")
    d.text((x, y + 70 * s), num, font=ImageFont.truetype(FB, int(260 * s)), fill=numcol, anchor="mm")

def sweden_flag(d, x, y, s=1.0):
    d.line((x, y, x, y + 300 * s), fill=(90, 70, 50), width=max(3, int(10 * s)))
    d.rectangle((x, y, x + 220 * s, y + 140 * s), fill=(0, 90, 170))
    d.rectangle((x + 60 * s, y, x + 95 * s, y + 140 * s), fill=(250, 205, 0))
    d.rectangle((x, y + 52 * s, x + 220 * s, y + 88 * s), fill=(250, 205, 0))

def russia_flag(d, x, y, s=1.0):
    d.line((x, y, x, y + 300 * s), fill=(90, 70, 50), width=max(3, int(10 * s)))
    for i, c in enumerate([(255, 255, 255), (0, 60, 170), (210, 30, 40)]):
        d.rectangle((x - 220 * s, y + i * 47 * s, x, y + (i + 1) * 47 * s), fill=c, outline=(120, 120, 120) if i == 0 else None)

def king(d, x, y, s=1.0, t=0.0, arms="point", face="smile"):
    person(d, x, y, s, t, body=(40, 70, 150), hair="dark", arms=arms, face=face)
    crown(d, x, y - 268 * s, 0.45 * s)

def make_cover(t=0.0):
    im = night_room_bg(); d = ImageDraw.Draw(im)
    d.rectangle((0, 1400, W, 1470), fill=(110, 75, 45))
    calpage(d, 540 + math.sin(t * 2) * 6, 1290, 0.68, num="30", numcol=RED)
    return cover(cinematic(im, light=(540, 1290)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 5:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        calpage(d, 330, 1560, 0.4, numcol=RED)
        bubble(d, 360, 1340, "?", 0.8, col=(255, 240, 170))
        return im
    if k == 2:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 220, 360, 0.7)
        sweden_flag(d, 90, 560, 1.0)
        # wall calendar whose day counter ticks forward slowly
        day = 1 + int(p * 27)
        calpage(d, 620, 820, 0.8, num=str(day))
        king(d, 300, 1290, 1.1, t, arms="point")
        d.rounded_rectangle((420, 1080, 880, 1200), radius=30, fill=WHITE, outline=INK, width=4)
        d.text((650, 1140), "לאט לאט...", font=ImageFont.truetype(FB, 60), fill=NAVY, anchor="mm", direction="rtl")
        return im
    if k == 3:
        im = night_bg(t); d = ImageDraw.Draw(im)
        sweden_flag(d, 80, 520, 0.8); russia_flag(d, 1000, 520, 0.8)
        d.text((540, 420), "שבדיה מול רוסיה", font=ImageFont.truetype(FB, 64), fill=GOLD, anchor="mm", direction="rtl")
        rnd = random.Random(3)
        for i in range(9):
            a = t * (1.2 + rnd.random()) + i * 0.7
            cx = 420 + math.cos(a) * (180 + 120 * rnd.random()) * (0.4 + p)
            cy = 900 + math.sin(a * 1.3) * 220
            calpage(d, cx, cy, 0.28, num=str(rnd.choice([3, 9, 14, 21, 28, 29, 17])))
        king(d, 420, 1290, 1.0, t, arms="up", face="wow")
        bubble(d, 760, 820, "?!", 0.9, col=(255, 240, 170))
        return im
    if k == 4:
        im = night_room_bg(); d = ImageDraw.Draw(im)
        d.rectangle((0, 1400, W, 1470), fill=(110, 75, 45))
        if p < 0.45:
            num = str(min(29, 27 + int(p / 0.45 * 3))); col = INK
        else:
            num = "30"; col = RED
        calpage(d, 470, 920, 1.0, num=num, numcol=col)
        if p >= 0.45:
            d.rounded_rectangle((180, 330, 760, 470), radius=40, fill=GOLD)
            d.text((470, 400), "יום חדש בלוח!", font=ImageFont.truetype(FB, 70), fill=NAVY, anchor="mm", direction="rtl")
            im = cinematic(im, light=(470, 920))
            return punch(im, 1 + 0.18 * ease((p - 0.45) * 4), 470, 900, shake=8 if p < 0.7 else 0, t=t)
        return cinematic(im, light=(470, 920))

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 6):
            im = scene(k, 3.5, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
            im.resize((360, 640)).save(f"/tmp/f009_{k}.jpg")
        scene(4, 1.0, 5.0, 1.0).resize((360, 640)).save("/tmp/f009_4a.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "009.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
