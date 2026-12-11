"""Video 018 (short) – הדי לאמאר: כוכבת הוליווד שעזרה להמציא את הבסיס לוויי-פיי (פטנט 1942)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "כוכבת הוליווד – והוויי-פיי",
    2: "הדי לאמאר – שחקנית מווינה",
    3: "אות רדיו שקופץ בין תדרים",
    4: "הצי האמריקאי גנז את הרעיון",
    5: "היום: וויי-פיי, בלוטות', GPS",
}
COVER = ("1942", "כוכבת הוליווד המציאה סוד", "שנמצא היום בטלפון שלכם", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
DRESS = (150, 25, 45); HAIR = (40, 25, 20)

def star(d, x, y, s=1.0, t=0.0):
    """Hollywood actress: long dark hair, red gown, x,y = feet."""
    d.polygon([(x - 30 * s, y - 165 * s), (x + 30 * s, y - 165 * s), (x + 75 * s, y), (x - 75 * s, y)], fill=DRESS)
    d.rounded_rectangle((x - 32 * s, y - 175 * s, x + 32 * s, y - 110 * s), radius=int(16 * s), fill=DRESS)
    sw = math.sin(t * 3) * 8
    d.line((x + 28 * s, y - 165 * s, x + 70 * s, y - 230 * s + sw * s), fill=SKIN, width=int(13 * s))  # waving arm
    d.line((x - 28 * s, y - 165 * s, x - 45 * s, y - 95 * s), fill=SKIN, width=int(13 * s))
    hx, hy = x, y - 215 * s
    d.ellipse((hx - 48 * s, hy - 46 * s, hx + 48 * s, hy + 34 * s), fill=HAIR)  # hair behind
    for sx in (-1, 1): d.rounded_rectangle((hx + sx * 41 * s - 13 * s, hy - 10 * s, hx + sx * 41 * s + 13 * s, hy + 80 * s), radius=int(12 * s), fill=HAIR)
    d.ellipse((hx - 34 * s, hy - 36 * s, hx + 34 * s, hy + 36 * s), fill=SKIN)
    d.chord((hx - 40 * s, hy - 44 * s, hx + 40 * s, hy + 6 * s), 180, 360, fill=HAIR)
    for sx in (-1, 1):
        d.ellipse((hx + sx * 13 * s - 5 * s, hy - 2 * s, hx + sx * 13 * s + 5 * s, hy + 8 * s), fill=INK)
    d.ellipse((hx - 9 * s, hy + 16 * s, hx + 9 * s, hy + 25 * s), fill=(200, 30, 50))  # red lips

def stage_bg(t):
    im = vgrad((15, 10, 30), (60, 20, 40)); d = ImageDraw.Draw(im)
    for i, cx in enumerate((150, 930)):  # sweeping spotlights
        a = math.sin(t * 1.2 + i * 2) * 0.35
        tx = 540 + math.sin(a) * 600
        d.polygon([(cx, 80), (tx - 160, 1250), (tx + 160, 1250)], fill=(70, 55, 70))
    d.rectangle((0, 1250, W, H), fill=(40, 15, 25))
    d.polygon([(380, 1250), (700, 1250), (900, H), (180, H)], fill=(170, 25, 40))  # red carpet
    return im

def flashes(d, t, n=6):
    for i in range(n):
        if (math.sin(t * 9 + i * 2.7) > 0.85):
            x, y = 120 + (i * 173) % 840, 380 + (i * 97) % 500
            for r, c in ((60, (255, 255, 220)), (25, WHITE)):
                d.ellipse((x - r, y - r, x + r, y + r), fill=c)

def make_cover(t=0.0):
    im = stage_bg(1.0); d = ImageDraw.Draw(im)
    star(d, 540, 1600, 2.2, 0.4)
    return cover(cinematic(im, light=(540, 900)), *COVER)

def hop_y(i):
    return 520 + (i * 7 % 5) * 120

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:
        im = stage_bg(t); d = ImageDraw.Draw(im)
        flashes(d, t)
        star(d, 540, 1230, 2.0 + 0.1 * ease(p), t)
        if p > 0.15:
            d.rounded_rectangle((240, 230, 840, 340), radius=40, fill=GOLD)
            d.text((540, 285), "הדי לאמאר", font=F(72), fill=NAVY, anchor="mm", direction="rtl")
        return im
    if k == 3:
        im = vgrad((12, 20, 45), (25, 40, 80)); d = ImageDraw.Draw(im)
        for i in range(8):  # frequency lanes
            y = 460 + i * 85
            d.line((80, y, W - 80, y), fill=(50, 70, 120), width=3)
        # hopping radio signal (left -> right)
        pts = []
        for j in range(12):
            x = 120 + j * 75
            if x > 120 + ((lt * 420) % 1000): break
            pts.append((x, 460 + ((j * 5 + 3) % 8) * 85))
        if len(pts) > 1: d.line(pts, fill=GOLD, width=10, joint="curve")
        for x, y in pts: d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=GOLD)
        # jammer misses
        jy = 460 + (int(t * 2) % 8) * 85
        d.rectangle((W - 220, jy - 40, W - 100, jy + 40), outline=RED, width=8)
        d.line((W - 210, jy - 30, W - 110, jy + 30), fill=RED, width=8); d.line((W - 210, jy + 30, W - 110, jy - 30), fill=RED, width=8)
        # player-piano keys
        for i in range(14):
            x0 = 80 + i * 66
            down = (int(t * 6) + i * 3) % 7 == 0
            d.rectangle((x0, 1080 + (12 if down else 0), x0 + 60, 1240), fill=(230, 230, 220) if not down else GOLD, outline=INK, width=3)
        d.text((540, 300), "קופץ... קופץ... קופץ!", font=F(76), fill=WHITE, anchor="mm", direction="rtl")
        return im
    if k == 4:
        im = vgrad((30, 34, 44), (55, 58, 70)); d = ImageDraw.Draw(im)
        # filing cabinet
        d.rectangle((560, 520, 940, 1240), fill=(110, 118, 128), outline=INK, width=6)
        for i in range(3):
            y = 560 + i * 225; d.rectangle((590, y, 910, y + 195), fill=(130, 138, 148), outline=INK, width=4)
            d.rectangle((710, y + 85, 790, y + 110), fill=(60, 60, 70))
        # paper flies into drawer
        q = ease(min(1, p * 1.6))
        px, py = 260 + q * 470, 700 + q * 120
        d.rectangle((px - 70, py - 90, px + 70, py + 90), fill=(250, 245, 225), outline=INK, width=4)
        d.text((px, py - 40), "פטנט", font=F(40), fill=INK, anchor="mm", direction="rtl")
        for i in range(3): d.line((px - 45, py + i * 28, px + 45, py + i * 28), fill=(120, 120, 130), width=4)
        if p > 0.45:
            d.rounded_rectangle((570, 400, 930, 500), radius=18, outline=RED, width=10)
            d.text((750, 450), "נגנז", font=F(70), fill=RED, anchor="mm", direction="rtl")
        star(d, 260, 1240, 1.3, 0)
        if p > 0.65:
            d.text((280, 380), "0", font=F(150), fill=GOLD, anchor="mm"); d.text((280, 480), "אגורות", font=F(56), fill=GOLD, anchor="mm", direction="rtl")
            im = punch(im, 1.0 + 0.08 * ease((p - 0.65) / 0.35), 400, 700, t=t)
        return im
    if k == 5:
        im = vgrad((10, 30, 60), (20, 70, 110)); d = ImageDraw.Draw(im)
        # phone
        d.rounded_rectangle((360, 460, 720, 1180), radius=50, fill=(20, 20, 28), outline=(200, 200, 210), width=8)
        d.rounded_rectangle((385, 510, 695, 1130), radius=26, fill=(30, 60, 100))
        cx, cy = 540, 760
        for i in range(3):  # wifi arcs pulsing
            r = 60 + i * 55; on = (t * 3 - i) % 3 < 2
            d.arc((cx - r, cy - r, cx + r, cy + r), 225, 315, fill=WHITE if on else (90, 120, 160), width=16)
        d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=WHITE)
        labels = (("Wi-Fi", 0.0, 180, 420), ("Bluetooth", 0.2, 860, 640), ("GPS", 0.4, 200, 1000))
        for txt, at, x, y in labels:
            if p > at:
                s = ease((p - at) / 0.15)
                f = F(int(60 * max(0.2, s)))
                w = d.textlength(txt, font=f) + 50
                d.rounded_rectangle((x - w / 2, y - 45 * s, x + w / 2, y + 45 * s), radius=30, fill=GOLD)
                d.text((x, y), txt, font=f, fill=NAVY, anchor="mm")
        d.text((540, 300), "הרעיון שלה – בכיס שלכם", font=F(70), fill=WHITE, anchor="mm", direction="rtl")
        z = 1.0 + 0.12 * ease(min(1, p * 3)); sh = 8 * max(0, 1 - p * 5)
        return punch(im, z, 540, 760, shake=sh, t=t)

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 3), (3, 3), (4, 1), (4, 6), (5, 1), (5, 6)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 7.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=74)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save("/tmp/claude-0/f018.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "018.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
