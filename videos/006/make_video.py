"""Video 006 – הבריחה מאלקטרז (1962): cover -> animated story -> closing card."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "אלקטרז: כלא על אי באמצע מים קפואים",
    3: "חפרו בקיר... עם כפיות!",
    4: "ראשי בובה במיטה",
    5: "סירה מ-50 מעילי גשם",
    6: "בורחים לים החשוך",
    7: "הראש נפל!",
    8: "2013: מכתב למשטרה",
    9: "עד היום: מבוקשים",
}
PRIS = (85, 110, 150); GUARD = (30, 38, 60)
COVER = ("3 אסירים", "ברחו מהכלא הכי שמור באמריקה", "ואחרי 51 שנה: מכתב!", "הבריחות הכי מטורפות")

def prison(d, cx, cy, s=1.0, lit=None):
    """Prison island at (cx, cy) = island center."""
    d.ellipse((cx - 380 * s, cy - 60 * s, cx + 380 * s, cy + 70 * s), fill=(70, 70, 75))
    d.polygon([(cx - 330 * s, cy - 10 * s), (cx - 250 * s, cy - 140 * s), (cx + 260 * s, cy - 140 * s), (cx + 340 * s, cy - 10 * s)], fill=(95, 92, 90))
    d.rectangle((cx - 230 * s, cy - 330 * s, cx + 200 * s, cy - 130 * s), fill=(150, 145, 135))
    for r in range(3):
        for c in range(9):
            x = cx - 205 * s + c * 45 * s; y = cy - 305 * s + r * 60 * s
            on = lit is not None and (c * 3 + r) % 5 == lit
            d.rectangle((x, y, x + 22 * s, y + 34 * s), fill=(255, 220, 120) if on else (45, 48, 60))
    d.rectangle((cx + 220 * s, cy - 470 * s, cx + 270 * s, cy - 130 * s), fill=(160, 155, 145))  # tower
    d.rectangle((cx + 205 * s, cy - 500 * s, cx + 285 * s, cy - 460 * s), fill=(120, 115, 110))
    return (cx + 245 * s, cy - 480 * s)

def searchlight(im, src, ang, length=1100, width=0.16):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    x, y = src
    p1 = (x + math.cos(ang - width) * length, y + math.sin(ang - width) * length)
    p2 = (x + math.cos(ang + width) * length, y + math.sin(ang + width) * length)
    od.polygon([(x, y), p1, p2], fill=(255, 245, 190, 70))
    im.paste(ov, (0, 0), ov)

def bars(d, x0, x1, y0, y1, n=7):
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        d.rectangle((x - 9, y0, x + 9, y1), fill=(70, 72, 80))
    d.rectangle((x0 - 10, y0, x1 + 10, y0 + 24), fill=(70, 72, 80))

def cell_bg():
    im = vgrad((70, 72, 78), (55, 57, 62)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1380, W, H), fill=(60, 60, 64))
    for i in range(0, W, 120):
        d.line((i, 0, i, 1380), fill=(64, 66, 72), width=3)
    return im

def bed(d, x, y, s=1.0):
    d.rectangle((x - 250 * s, y - 70 * s, x + 250 * s, y), fill=(140, 140, 150))
    d.rectangle((x - 250 * s, y - 110 * s, x + 250 * s, y - 70 * s), fill=(220, 220, 225))
    for lx in (x - 230 * s, x + 220 * s): d.rectangle((lx, y, lx + 14 * s, y + 70 * s), fill=(80, 80, 90))

def dummy_head(d, x, y, s=1.0):
    d.ellipse((x - 48 * s, y - 48 * s, x + 48 * s, y + 48 * s), fill=SKIN)
    d.chord((x - 52 * s, y - 60 * s, x + 52 * s, y + 18 * s), 180, 360, fill=(110, 80, 50))
    for sx in (-1, 1): d.line((x + sx * 22 * s, y + 4 * s, x + sx * 8 * s, y + 4 * s), fill=INK, width=max(2, int(4 * s)))

def vent(d, x, y, s=1.0, hole=0.0):
    d.rectangle((x - 70 * s, y - 50 * s, x + 70 * s, y + 50 * s), fill=(45, 45, 50) if hole > 0.5 else (110, 112, 120), outline=(40, 40, 45), width=4)
    if hole <= 0.5:
        for i in range(5): d.line((x - 55 * s, y - 35 * s + i * 18 * s, x + 55 * s, y - 35 * s + i * 18 * s), fill=(60, 60, 66), width=5)

def raft(d, x, y, s=1.0, done=1.0, t=0.0):
    w = 340 * s * (0.3 + 0.7 * done)
    d.rounded_rectangle((x - w / 2, y - 55 * s, x + w / 2, y + 40 * s), radius=int(45 * s), fill=(235, 190, 40), outline=(150, 110, 20), width=5)
    for i in range(int(6 * done)):
        xx = x - w / 2 + 30 * s + i * (w - 60 * s) / 5
        d.line((xx, y - 45 * s, xx, y + 30 * s), fill=(170, 130, 20), width=3)

def coat(d, x, y, s=1.0):
    d.polygon([(x - 45 * s, y - 60 * s), (x + 45 * s, y - 60 * s), (x + 60 * s, y + 70 * s), (x - 60 * s, y + 70 * s)], fill=(235, 190, 40), outline=(150, 110, 20))

def accordion(d, x, y, s=1.0, t=0.0):
    sq = 0.6 + 0.4 * abs(math.sin(t * 4)); w = 150 * s * sq
    d.rectangle((x - w / 2 - 34 * s, y - 60 * s, x - w / 2, y + 60 * s), fill=(150, 40, 40))
    d.rectangle((x + w / 2, y - 60 * s, x + w / 2 + 34 * s, y + 60 * s), fill=(150, 40, 40))
    n = 7
    for i in range(n):
        x0 = x - w / 2 + i * w / n
        d.polygon([(x0, y - 55 * s), (x0 + w / n / 2, y - 45 * s), (x0 + w / n, y - 55 * s), (x0 + w / n, y + 55 * s), (x0 + w / n / 2, y + 45 * s), (x0, y + 55 * s)], fill=(235, 225, 200), outline=(120, 100, 80))

def steam_pipe(d, y, t=0.0):
    d.rectangle((0, y - 22, W, y + 22), fill=(150, 120, 90)); d.line((0, y - 22, W, y - 22), fill=(110, 85, 60), width=4)
    for i in range(6):
        ph = (t * 0.8 + i * 0.37) % 1
        cx = 120 + i * 170 + math.sin(t + i) * 20; cy = y - 40 - ph * 160; r = 18 + ph * 30
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(235, 235, 240), width=4)

def make_cover(t=0.0):
    im = night_bg(t); d = ImageDraw.Draw(im)
    d.rectangle((0, 1250, W, H), fill=(20, 40, 70))
    for i in range(10):
        y = 1280 + i * 60; off = (t * 40 + i * 37) % 160
        for x in range(-160, W + 160, 160): d.arc((x + off - 40, y - 12, x + off + 40, y + 12), 200, 340, fill=(60, 100, 140), width=4)
    src = prison(d, 600, 1300, 1.1, lit=int(t) % 5)
    searchlight(im, src, math.pi * 0.75 + math.sin(t * 0.8) * 0.35)
    d = ImageDraw.Draw(im)
    raft(d, 230, 1600, 0.6, 1.0, t)
    for i in range(3): person(d, 160 + i * 70, 1580, 0.35, t, body=PRIS, hair="dark")
    return cover(cinematic(im, light=(540, 1250), warm=(200, 220, 255)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:
        im = sea_bg(t, night=True); d = ImageDraw.Draw(im)
        src = prison(d, 540, 1120, 1.2, lit=int(t * 2) % 5)
        searchlight(im, src, math.pi * 0.6 + math.sin(t * 1.2) * 0.6)
        d = ImageDraw.Draw(im)
        if p > 0.5: bubble(d, 360, 420, "אי אפשר לברוח!", 0.95, col=(255, 230, 200))
        return im
    if k == 3:
        im = cell_bg(); d = ImageDraw.Draw(im)
        vent(d, 700, 1150, 1.3, hole=p if p < 0.75 else 1.0)
        if p >= 0.75:  # fake cover slides over the hole
            q = ease((p - 0.75) * 4); x = 1000 - 300 * q
            d.rectangle((x - 90, 1085, x + 90, 1215), fill=(115, 117, 125), outline=(60, 60, 66), width=4)
            for i in range(5): d.line((x - 70, 1100 + i * 22, x + 70, 1100 + i * 22), fill=(70, 70, 78), width=5)
        person(d, 470, 1400, 1.25, t, body=PRIS, hair="dark", arms="point")
        if p < 0.75:
            sx = 620 + math.sin(t * 12) * 18
            d.line((sx - 40, 1150, sx + 10, 1185), fill=(200, 200, 210), width=10)
            d.ellipse((sx - 55, 1138, sx - 30, 1160), fill=(200, 200, 210))
            for i in range(6):
                a = t * 7 + i
                d.ellipse((700 + math.cos(a) * 90 - 6, 1230 + abs(math.sin(a)) * 60 - 6, 700 + math.cos(a) * 90 + 6, 1230 + abs(math.sin(a)) * 60 + 6), fill=(150, 145, 140))
        else:
            bubble(d, 400, 820, "שששש...", 0.8, col=(220, 235, 255))
        bars(d, 60, 260, 380, 1380, 3)
        return im
    if k == 4:
        im = cell_bg(); d = ImageDraw.Draw(im)
        if p < 0.55:
            d.rectangle((140, 1180, 940, 1220), fill=(120, 85, 55))  # table
            d.rounded_rectangle((200, 1110, 330, 1180), radius=16, fill=(245, 245, 235))  # soap
            d.text((265, 1145), "סבון", font=ImageFont.truetype(FB, 34), fill=INK, anchor="mm", direction="rtl")
            d.rounded_rectangle((380, 1130, 560, 1180), radius=14, fill=(90, 160, 220)); d.polygon([(560, 1140), (600, 1150), (600, 1160), (560, 1170)], fill=(230, 230, 230))
            d.ellipse((650, 1070, 770, 1180), fill=(250, 250, 250)); d.ellipse((690, 1105, 730, 1145), fill=(200, 200, 200))  # toilet roll
            q = ease(p / 0.55)
            dummy_head(d, 540, 900, 1.2 * (0.4 + 0.6 * q))
            if q > 0.8: bubble(d, 540, 620, "נראה אמיתי!", 0.85, col=(255, 240, 170))
        else:
            bed(d, 540, 1300, 1.3)
            d.rounded_rectangle((330, 1080, 820, 1170), radius=40, fill=(120, 140, 170))
            dummy_head(d, 280, 1080, 1.1)
            f = ImageFont.truetype(FB, 70)
            for i in range(3): d.text((330 + i * 60, 900 - i * 60 - (t * 30 % 40)), "z", font=f, fill=(230, 230, 240))
        bars(d, 860, 1060, 380, 1380, 3)
        return im
    if k == 5:
        im = cell_bg(); d = ImageDraw.Draw(im)
        steam_pipe(d, 560, t)
        for i in range(int(6 * min(1, p * 2.5))):
            coat(d, 150 + i * 155, 760 + (i % 2) * 40, 0.85)
        q = ease(max(0, (p - 0.4) / 0.6))
        raft(d, 620, 1080, 1.4, 0.35 + 0.65 * q, t)
        if p > 0.45:
            person(d, 220, 1260, 1.0, t, body=PRIS, hair="dark", arms="hold")
            d.line((320, 1140, 440, 1090), fill=(60, 60, 60), width=8)
            accordion(d, 220, 1140, 0.9, t)
            bubble(d, 300, 900, "מנפחים!", 0.75, col=(255, 240, 170))
        return im
    if k == 6:
        im = sea_bg(t, night=True); d = ImageDraw.Draw(im)
        src = prison(d, 820, 1120, 0.8)
        searchlight(im, src, math.pi * 0.95 + math.sin(t) * 0.3, length=900)
        d = ImageDraw.Draw(im)
        rx = 620 - 480 * ease(p)
        raft(d, rx, 1300, 0.9, 1.0, t)
        for i in range(3): person(d, rx - 90 + i * 80, 1280, 0.5, t, body=PRIS, hair="dark", arms="pump")
        if p > 0.5:
            person(d, 700, 1100, 0.45, t, body=PRIS, hair="dark", arms="up", face="wow")
            bubble(d, 700, 900, "חכו לי!", 0.75, col=(255, 225, 225))
        return im
    if k == 7:
        im = cell_bg(); d = ImageDraw.Draw(im)
        bed(d, 640, 1150, 1.1)
        person(d, 180, 1270, 1.2, t, body=GUARD, hair="dark", face="wow", arms="point")
        d.chord((120, 1005, 240, 1065), 180, 360, fill=(20, 25, 40))
        if p < 0.3:
            dummy_head(d, 440, 1030, 1.0)
        else:
            q = min(1, (p - 0.3) * 4)
            hx = 440 - 20 * q; hy = 1030 + 200 * (q ** 2) if q < 1 else 1230
            dummy_head(d, hx + (t * 60 % 40 if q >= 1 else 0), hy, 1.0)
            bubble(d, 300, 700, "!!!", 1.1, col=(255, 210, 200))
            z = 1 + 0.25 * ease(min(1, (p - 0.3) * 5))
            return punch(im, z, 420, 1050, shake=18 * max(0, 1 - (p - 0.3) * 4), t=t)
        return im
    if k == 8:
        im = night_room_bg(); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, 1330), fill=(110, 75, 45))  # desk
        d.rounded_rectangle((640, 300, 980, 420), radius=20, fill=(30, 60, 140)); d.text((810, 360), "משטרה", font=ImageFont.truetype(FB, 64), fill=WHITE, anchor="mm", direction="rtl")
        d.rounded_rectangle((90, 300, 330, 400), radius=20, fill=GOLD); d.text((210, 350), "2013", font=ImageFont.truetype(FB, 64), fill=NAVY, anchor="mm")
        if p < 0.2:
            envelope(d, 540, 1150 - 500 * (1 - ease(p * 5)), 1.3)
        else:
            d.rectangle((210, 520, 870, 1240), fill=(250, 245, 228), outline=(150, 130, 100), width=4)
            f = ImageFont.truetype(FB, 58)
            for i, ln in enumerate(("שמי ג'ון אנגלין.", "ברחתי מאלקטרז.", "כולנו הצלחנו!")):
                if p > 0.3 + i * 0.15:
                    d.text((540, 680 + i * 150), ln, font=ImageFont.truetype(FB, 66), fill=(40, 50, 120), anchor="mm", direction="rtl")
            return punch(im, 1 + 0.18 * ease(min(1, (p - 0.2) * 2)), 540, 860)
        return im
    if k == 9:
        if p > 0.72:
            im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
            raft(d, 330, 1600, 0.8, 1.0, t)
            for i in range(3): person(d, 240 + i * 90, 1570, 0.45, t, body=PRIS, hair="dark", arms="up")
            return im
        im = night_room_bg(); d = ImageDraw.Draw(im)
        if p < 0.25:
            d.rectangle((210, 520, 870, 1240), fill=(250, 245, 228), outline=(150, 130, 100), width=4)
            for i in range(6): d.line((280, 640 + i * 100, 800 - (i % 2) * 120, 640 + i * 100), fill=(60, 70, 140), width=6)
            gx = 540 + math.sin(t * 2) * 150; gy = 850 + math.cos(t * 1.5) * 120
            d.ellipse((gx - 120, gy - 120, gx + 120, gy + 120), outline=(90, 70, 40), width=22)
            d.line((gx + 85, gy + 85, gx + 220, gy + 220), fill=(90, 70, 40), width=30)
            d.text((540, 420), "?", font=ImageFont.truetype(FB, 200), fill=GOLD, anchor="mm")
        else:
            d.rectangle((170, 420, 910, 1250), fill=(235, 220, 180), outline=(120, 90, 50), width=8)
            f = ImageFont.truetype(FB, 96); d.text((540, 520), "מבוקשים", font=f, fill=(150, 30, 30), anchor="mm", direction="rtl")
            for i in range(3):
                cx = 300 + i * 240
                d.ellipse((cx - 60, 660, cx + 60, 780), fill=(60, 60, 70)); d.rounded_rectangle((cx - 85, 790, cx + 85, 960), radius=40, fill=(60, 60, 70))
                d.text((cx, 720), "?", font=ImageFont.truetype(FB, 90), fill=(235, 220, 180), anchor="mm")
            d.text((540, 1100), "1962 - ?", font=ImageFont.truetype(FB, 70), fill=INK, anchor="mm")
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 10):
            im = scene(k, 3.5, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
            im.resize((360, 640)).save(f"/tmp/f006_{k}.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "006.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
