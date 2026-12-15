"""Video 029 (short) – סיגל ושוסטר מכרו את הזכויות על סופרמן ב-130 דולר (1938); עותק של Action Comics #1 נמכר ב-6 מיליון (2024).
No drawing of the actual character (protected) - only kids, desk, generic comic pages, check, auction."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "מכרו את סופרמן ב-130 דולר",
    2: "שני חברים, בנים למהגרים יהודים",
    3: "כל הזכויות – ב-130 דולר",
    4: "החוברת: 6 מיליון דולר!",
    5: "הייתם מוכרים? כן או לא",
}
COVER = ("130 דולר", "זה כל מה שקיבלו על סופרמן", "חכו למה שקרה אחר כך", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
RED2 = (215, 45, 45); GREEN = (60, 160, 80); PAPER = (246, 238, 215)


def tag(d, text, y=330):
    f = F(60); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 48, W / 2 + w / 2, y + 48), radius=48, fill=GOLD)
    d.text((W / 2, y), text, font=f, fill=NAVY, anchor="mm", direction="rtl")


def lift(im, g=1.35):
    return im.point(lambda v: min(255, int(v * g + 8)))


def big(d, text, x, y, size=120, col=GOLD, rtl=True):
    kw = {"direction": "rtl"} if rtl else {}
    d.text((x, y), text, font=F(size), fill=col, anchor="mm", stroke_width=7, stroke_fill=NAVY, **kw)


def desk(d, y=1180):
    d.rectangle((60, y, W - 60, y + 40), fill=(120, 80, 50))
    d.rectangle((100, y + 40, 130, y + 260), fill=(90, 60, 38)); d.rectangle((W - 130, y + 40, W - 100, y + 260), fill=(90, 60, 38))


def lamp(d, x, y, on=True):
    d.line((x, y, x + 60, y - 200), fill=(60, 60, 66), width=12); d.line((x + 60, y - 200, x + 160, y - 240), fill=(60, 60, 66), width=12)
    d.polygon([(x + 120, y - 270), (x + 220, y - 250), (x + 190, y - 200), (x + 130, y - 210)], fill=(40, 90, 70))
    if on: d.ellipse((x + 150, y - 215, x + 185, y - 185), fill=(255, 240, 170))
    d.ellipse((x - 40, y - 10, x + 40, y + 10), fill=(50, 50, 56))


def comic_page(d, x, y, s=1.0, p=1.0, t=0.0):
    """Generic comic page (panels + starburst). x,y = center. p = how much is drawn."""
    w, h = 300 * s, 400 * s
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=PAPER, outline=INK, width=max(2, int(5 * s)))
    panels = [(-0.45, -0.45, -0.02, -0.05), (0.02, -0.45, 0.45, -0.05), (-0.45, 0.02, 0.45, 0.45)]
    cols = [(90, 140, 220), (235, 200, 60), (220, 70, 60)]
    for i, (a, b, c, e) in enumerate(panels):
        if p < i / 3: break
        d.rectangle((x + a * w, y + b * h, x + c * w, y + e * h), fill=cols[i], outline=INK, width=max(2, int(4 * s)))
    if p > 0.75:  # starburst in last panel
        cx, cy = x, y + 0.24 * h; pts = []
        for k in range(16):
            r = (70 if k % 2 == 0 else 38) * s * (1 + 0.06 * math.sin(t * 8))
            a = k * math.pi / 8
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.polygon(pts, fill=(255, 235, 90), outline=INK)
        d.text((cx, cy), "!", font=F(int(60 * s)), fill=RED2, anchor="mm")


def comic_book(d, x, y, s=1.0, t=0.0):
    """Generic 1938-style comic book: yellow masthead strip + city skyline + starburst (no character)."""
    w, h = 340 * s, 470 * s
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(70, 130, 200), outline=INK, width=max(2, int(6 * s)))
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 90 * s), fill=(240, 60, 50))
    d.text((x, y - h / 2 + 45 * s), "No.1", font=F(int(60 * s)), fill=(255, 235, 90), anchor="mm", stroke_width=max(1, int(3 * s)), stroke_fill=INK)
    for i, bh in enumerate((120, 200, 150, 240, 170)):
        bx = x - w / 2 + 20 * s + i * 62 * s
        d.rectangle((bx, y + h / 2 - bh * s, bx + 52 * s, y + h / 2 - 4 * s), fill=(40, 50, 80))
        for j in range(int(bh / 40)):
            d.rectangle((bx + 14 * s, y + h / 2 - bh * s + (16 + j * 40) * s, bx + 24 * s, y + h / 2 - bh * s + (30 + j * 40) * s), fill=(255, 225, 120))
    cx, cy = x, y - 20 * s; pts = []
    for k in range(18):
        r = (95 if k % 2 == 0 else 55) * s * (1 + 0.05 * math.sin(t * 6))
        a = k * math.pi / 9
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=(255, 235, 90), outline=INK)
    d.text((cx, cy), "1938", font=F(int(46 * s)), fill=RED2, anchor="mm")


def check(d, x, y, s=1.0, amount="$130.00", stamp=None):
    w, h = 620 * s, 270 * s
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=int(14 * s), fill=(214, 232, 214), outline=(60, 90, 60), width=max(2, int(5 * s)))
    for i in range(3):
        yy = y - h / 2 + (70 + i * 60) * s
        d.line((x - w / 2 + 30 * s, yy, x + w / 2 - 210 * s, yy), fill=(120, 150, 120), width=max(1, int(3 * s)))
    d.rectangle((x + w / 2 - 190 * s, y - 40 * s, x + w / 2 - 25 * s, y + 30 * s), fill=WHITE, outline=(60, 90, 60), width=max(1, int(3 * s)))
    d.text((x + w / 2 - 107 * s, y - 5 * s), amount, font=F(int(40 * s)), fill=INK, anchor="mm")
    d.text((x - w / 2 + 30 * s, y - h / 2 + 30 * s), "PAY TO: SIEGEL & SHUSTER", font=F(int(26 * s)), fill=(40, 70, 40), anchor="lm")
    if stamp:
        d.rounded_rectangle((x - 250 * s, y + 40 * s, x + 250 * s, y + 140 * s), radius=int(10 * s), outline=RED2, width=max(2, int(8 * s)))
        d.text((x, y + 90 * s), stamp, font=F(int(62 * s)), fill=RED2, anchor="mm")


def boys(d, t, p, face="smile"):
    person(d, 360, 1180, 1.25, t, body=(70, 90, 140), hair="dark", arms="hold", face=face)
    person(d, 720, 1180, 1.25, t, body=(140, 70, 60), hair="dark", arms="point" if p > 0.4 else "hold", face=face)
    for gx in (340, 700):  # glasses
        hx, hy = gx + 20, 1180 - 205 * 1.25
        for sx in (-1, 1):
            d.ellipse((hx + sx * 16 * 1.25 - 14, hy - 12, hx + sx * 16 * 1.25 + 14, hy + 14), outline=INK, width=4)


def make_cover(t=0.0):
    im = night_room_bg(); d = ImageDraw.Draw(im)
    desk(d, 1250)
    lamp(d, 820, 1250)
    comic_page(d, 470, 1110, 0.8, 1.0, t)
    person(d, 300, 1250, 1.2, t, body=(70, 90, 140), hair="dark", arms="hold", face="wow")
    person(d, 640, 1250, 1.2, t, body=(140, 70, 60), hair="dark", arms="hold", face="wow")
    return cover(lift(cinematic(im, light=(560, 1050))), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:  # Cleveland, two friends drawing
        im = night_room_bg(); d = ImageDraw.Draw(im)
        tag(d, "קליבלנד · ארצות הברית", 330)
        lamp(d, 860, 1180)
        boys(d, t, p, face="wow" if p > 0.55 else "smile")
        desk(d, 1180)
        comic_page(d, 540, 1050, 0.7, min(1.0, p * 1.6), t)
        if p > 0.55:  # idea bulb
            u = ease(min(1, (p - 0.55) * 4))
            bx, by = 540, 560 - 30 * u
            d.ellipse((bx - 70 * u, by - 70 * u, bx + 70 * u, by + 70 * u), fill=(255, 235, 120))
            d.rectangle((bx - 30 * u, by + 60 * u, bx + 30 * u, by + 100 * u), fill=(150, 150, 160))
            if u > 0.9: big(d, "גיבור על!", 540, 730, 110, GOLD)
        return lift(cinematic(im, light=(560, 950)), 1.3)
    if k == 3:  # 1938: the check slides in, stamp SOLD
        im = vgrad((24, 30, 50), (50, 40, 36)); d = ImageDraw.Draw(im)
        tag(d, "1938", 330)
        comic_page(d, 300, 830, 0.8, 1.0, t)
        d.text((300, 1010), "כל הזכויות", font=F(56), fill=WHITE, anchor="mm", direction="rtl")
        x = 1500 - 840 * ease(min(1, p * 2.2))
        check(d, x, 1190, 1.0)
        hit = 0.55
        if p > hit:
            big(d, "130 דולר", 560, 560, 150, GOLD)
            im = lift(cinematic(im, light=(600, 950)), 1.3)
            return punch(im, 1.0 + 0.12 * ease(min(1, (p - hit) * 4)), 600, 950, shake=14 * max(0, 1 - (p - hit) * 6), t=t)
        return lift(cinematic(im, light=(600, 950)), 1.3)
    if k == 4:  # 2024 auction: counter 130 -> 6,000,000
        im = vgrad((10, 12, 28), (30, 22, 40)); d = ImageDraw.Draw(im)
        tag(d, "2024 · מכירה פומבית", 330)
        for i in range(3):  # spotlight beams
            d.polygon([(540, 420), (420 - i * 40, 1250), (660 + i * 40, 1250)], fill=(40 + i * 6, 36 + i * 6, 50 + i * 6))
        d.rectangle((380, 1150, 700, 1250), fill=(120, 30, 40)); d.rectangle((360, 1130, 720, 1160), fill=(160, 120, 60))
        comic_book(d, 540, 880, 0.9, t)
        q = ease(min(1, p / 0.7))
        val = int(130 + (6_000_000 - 130) * q ** 3)
        big(d, f"${val:,}", 540, 560, 120 if val < 1_000_000 else 128, GOLD, rtl=False)
        if p > 0.7:
            im = lift(cinematic(im, light=(540, 850)), 1.35)
            return punch(im, 1.0 + 0.14 * ease(min(1, (p - 0.7) * 4)), 540, 760, shake=16 * max(0, 1 - (p - 0.7) * 6), t=t)
        return lift(cinematic(im, light=(540, 850)), 1.35)
    # k == 5: the old check also sold – $160,000; one-word question
    im = vgrad((14, 20, 44), (34, 40, 70)); d = ImageDraw.Draw(im)
    tag(d, "גם הצ'ק נמכר", 330)
    s = 1.3 + 0.15 * ease(min(1, p * 3))
    check(d, 540, 820, s, stamp="$160,000" if p > 0.25 else None)
    if p > 0.5:
        big(d, "כן או לא?", 540, 1150, 110, WHITE)
    im = lift(cinematic(im, light=(540, 850)), 1.3)
    return punch(im, 1.0 + 0.05 * ease(p), 540, 820, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 1), (2, 6), (3, 2), (3, 7), (4, 2), (4, 5), (4, 7.5), (5, 1), (5, 6)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 8.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=74)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f029.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "029.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
