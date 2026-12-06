"""Video 008 (short) – פיצת הביטקוין 2010."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "2010: 10,000 ביטקוין תמורת 2 פיצות",
    3: "אז זה היה שווה כמעט כלום",
    4: "היום: מאות מיליוני דולרים!",
}
COVER = ("2 פיצות", "שולמו ב-10,000 ביטקוין", "היום: מאות מיליונים!", "קפסולה מהירה")

def pizza(d, x, y, s=1.0, bites=0):
    d.ellipse((x - 150 * s, y - 150 * s, x + 150 * s, y + 150 * s), fill=(215, 150, 60))
    d.ellipse((x - 128 * s, y - 128 * s, x + 128 * s, y + 128 * s), fill=(240, 200, 80))
    for i in range(8):
        a = i * math.pi / 4 + 0.3
        px, py = x + math.cos(a) * 80 * s, y + math.sin(a) * 80 * s
        d.ellipse((px - 20 * s, py - 20 * s, px + 20 * s, py + 20 * s), fill=(190, 50, 40))
    for i in range(4):
        a = i * math.pi / 4
        d.line((x - math.cos(a) * 128 * s, y - math.sin(a) * 128 * s, x + math.cos(a) * 128 * s, y + math.sin(a) * 128 * s), fill=(200, 140, 60), width=max(2, int(4 * s)))

def coin(d, x, y, s=1.0):
    d.ellipse((x - 60 * s, y - 60 * s, x + 60 * s, y + 60 * s), fill=(247, 147, 26), outline=(200, 110, 10), width=max(2, int(6 * s)))
    f = ImageFont.truetype(FB, int(80 * s)); d.text((x, y + 2 * s), "B", font=f, fill=WHITE, anchor="mm")
    for dx in (-10, 8):
        d.line((x + dx * s, y - 52 * s, x + dx * s, y - 38 * s), fill=WHITE, width=max(2, int(7 * s)))
        d.line((x + dx * s, y + 38 * s, x + dx * s, y + 52 * s), fill=WHITE, width=max(2, int(7 * s)))

def laptop(d, x, y, s=1.0, lines=()):
    d.rounded_rectangle((x - 260 * s, y - 330 * s, x + 260 * s, y), radius=int(20 * s), fill=(40, 44, 55))
    d.rectangle((x - 235 * s, y - 305 * s, x + 235 * s, y - 25 * s), fill=(235, 240, 248))
    d.polygon([(x - 320 * s, y + 40 * s), (x + 320 * s, y + 40 * s), (x + 260 * s, y), (x - 260 * s, y)], fill=(80, 85, 100))
    f = ImageFont.truetype(FB, int(44 * s))
    for i, ln in enumerate(lines):
        d.text((x, y - 250 * s + i * 70 * s), ln, font=f, fill=(30, 40, 90), anchor="mm", direction="rtl")

def make_cover(t=0.0):
    im = night_room_bg(); d = ImageDraw.Draw(im)
    d.rectangle((0, 1380, W, 1460), fill=(110, 75, 45))
    pizza(d, 380, 1300, 1.1); pizza(d, 720, 1320, 0.95)
    for i in range(7):
        a = t * 1.5 + i * 0.9
        coin(d, 540 + math.cos(a) * 420, 1080 + math.sin(a) * 120, 0.7)
    return cover(cinematic(im, light=(540, 1250)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 5:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        pizza(d, 300, 1580, 0.5); coin(d, 470, 1560, 0.6)
        bubble(d, 360, 1380, "?", 0.8, col=(255, 240, 170))
        return im
    if k == 2:
        im = night_room_bg(); d = ImageDraw.Draw(im)
        lines = ("פורום ביטקוין, 2010", "אשלם 10,000 ביטקוין", "על 2 פיצות!")
        n = min(3, int(p * 4) + 1)
        laptop(d, 600, 1180, 1.15, lines[:n])
        person(d, 190, 1290, 1.0, t, body=(70, 120, 90), hair="dark", arms="point")
        if p > 0.6:
            pizza(d, 840, 470, 0.55); bubble(d, 560, 470, "רעב!", 0.75, col=(255, 240, 170))
        return im
    if k == 3:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 200, 380, 0.7)
        q = ease(p)
        person(d, 220, 1290, 1.0, t, body=(70, 120, 90), hair="dark", arms="up" if p > 0.6 else "down")
        dx = 900 - 520 * q
        person(d, dx, 1290, 1.0, t, body=(200, 50, 50), hair="dark", arms="hold")
        d.rectangle((dx - 70, 1070, dx + 70, 1110), fill=(240, 225, 190), outline=(150, 110, 60), width=3)
        d.rectangle((dx - 70, 1030, dx + 70, 1070), fill=(240, 225, 190), outline=(150, 110, 60), width=3)
        for i in range(int(5 * p)):
            coin(d, 520 + i * 40, 760 - i * 30, 0.5)
        d.rounded_rectangle((560, 380, 960, 520), radius=30, fill=WHITE, outline=INK, width=4)
        d.text((760, 450), "שווה: 41$", font=ImageFont.truetype(FB, 64), fill=(40, 130, 60), anchor="mm", direction="rtl")
        return im
    if k == 4:
        im = night_bg(t); d = ImageDraw.Draw(im)
        h = 120 + 760 * ease(p)
        for i in range(int(14 * ease(p)) + 1):
            coin(d, 540 + ((i * 37) % 5 - 2) * 30, 1260 - i * 55, 0.9)
        val = "$" + "{:,}".format(int(41 + (500_000_000 - 41) * ease(p) ** 3)) if p < 0.85 else "מאות מיליונים!"
        d.rounded_rectangle((140, 320, 940, 480), radius=40, fill=GOLD)
        d.text((540, 400), val, font=ImageFont.truetype(FB, 80), fill=NAVY, anchor="mm", direction="rtl" if p >= 0.85 else None)
        if p > 0.85:
            return punch(im, 1 + 0.2 * ease((p - 0.85) * 6), 540, 700, shake=10, t=t)
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 6):
            im = scene(k, 3.5, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
            im.resize((360, 640)).save(f"/tmp/f008_{k}.jpg")
        scene(4, 4.6, 5.0, 3.0).resize((360, 640)).save("/tmp/f008_4b.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "008.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
