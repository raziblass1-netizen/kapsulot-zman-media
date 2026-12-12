"""Video 022 (short) – הרב טוביה גפן והמתכון הסודי של קוקה-קולה (אטלנטה, 1935)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "רב יהודי קיבל את הסוד",
    2: "אטלנטה 1935 – נשבע לשתוק",
    3: "גליצרין משומן של פרות",
    4: "שינו את המתכון בשבילו!",
    5: "הייתם שומרים? כן או לא",
}
COVER = ("1935", "רב יהודי קיבל את הסוד", "של קוקה-קולה", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
COLA = (70, 25, 15); BLACK = (25, 25, 30); BEARD = (70, 60, 55); PAPER = (250, 244, 222)


def rabbi(d, x, y, s=1.0, t=0.0, arms="down", face="smile", shh=False):
    """Rabbi: black coat, beard, black hat. x,y = feet."""
    person(d, x, y, s, t, body=BLACK, hair="dark", arms=arms, face=face, tie=(235, 235, 235))
    hx, hy = x, y - 205 * s
    d.chord((hx - 34 * s, hy - 4 * s, hx + 34 * s, hy + 70 * s), 0, 180, fill=BEARD)  # beard
    d.ellipse((hx - 30 * s, hy + 10 * s, hx + 30 * s, hy + 62 * s), fill=BEARD)
    d.arc((hx - 12 * s, hy + 12 * s, hx + 12 * s, hy + 26 * s), 20, 160, fill=SKIN, width=max(2, int(4 * s)))
    d.rounded_rectangle((hx - 58 * s, hy - 36 * s, hx + 58 * s, hy - 24 * s), radius=int(6 * s), fill=BLACK)  # brim
    d.rounded_rectangle((hx - 36 * s, hy - 82 * s, hx + 36 * s, hy - 30 * s), radius=int(10 * s), fill=BLACK)
    for sx in (-1, 1):  # glasses
        d.ellipse((hx + sx * 13 * s - 12 * s, hy - 11 * s, hx + sx * 13 * s + 12 * s, hy + 11 * s), outline=(200, 170, 90), width=max(2, int(3 * s)))
    if shh:  # finger on the lips
        d.line((hx + 32 * s, y - 150 * s, hx + 6 * s, hy + 18 * s), fill=BLACK, width=int(16 * s))
        d.rounded_rectangle((hx - 2 * s, hy - 4 * s, hx + 10 * s, hy + 30 * s), radius=int(5 * s), fill=SKIN)


def bottle(d, x, y, s=1.0, cap=(200, 30, 40), glow=False):
    """Generic glass soda bottle (no logo), x,y = bottom center."""
    if glow:
        for r, a in ((190, (60, 30, 20)), (140, (95, 45, 25))):
            d.ellipse((x - r * s, y - 260 * s - r * s, x + r * s, y - 260 * s + r * s), fill=a)
    d.rounded_rectangle((x - 50 * s, y - 300 * s, x + 50 * s, y), radius=int(30 * s), fill=COLA, outline=(140, 80, 50), width=max(2, int(4 * s)))
    d.polygon([(x - 50 * s, y - 280 * s), (x + 50 * s, y - 280 * s), (x + 18 * s, y - 400 * s), (x - 18 * s, y - 400 * s)], fill=COLA)
    d.rectangle((x - 18 * s, y - 440 * s, x + 18 * s, y - 398 * s), fill=COLA)
    d.rounded_rectangle((x - 24 * s, y - 462 * s, x + 24 * s, y - 438 * s), radius=int(6 * s), fill=cap)
    d.rectangle((x - 50 * s, y - 200 * s, x + 50 * s, y - 120 * s), fill=(200, 30, 40))
    d.line((x - 40 * s, y - 160 * s, x + 40 * s, y - 160 * s), fill=WHITE, width=max(2, int(6 * s)))
    d.line((x - 30 * s, y - 270 * s, x - 30 * s, y - 40 * s), fill=(150, 90, 60), width=max(2, int(8 * s)))  # shine


def office_bg():
    im = night_room_bg(); d = ImageDraw.Draw(im)
    d.rectangle((520, 1050, 1000, 1110), fill=(95, 62, 40))  # desk
    for lx in (550, 960): d.rectangle((lx, 1110, lx + 24, 1380), fill=(80, 52, 34))
    d.line((640, 1050, 640, 930), fill=(60, 60, 60), width=8)  # lamp
    d.polygon([(590, 930), (690, 930), (665, 880), (615, 880)], fill=(40, 90, 60))
    return im


def lift(im, g=1.35):
    return im.point(lambda v: min(255, int(v * g + 8)))


def tag(d, text, y=330):
    f = F(60); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 48, W / 2 + w / 2, y + 48), radius=48, fill=GOLD)
    d.text((W / 2, y), text, font=f, fill=NAVY, anchor="mm", direction="rtl")


def make_cover(t=0.0):
    im = office_bg(); d = ImageDraw.Draw(im)
    bottle(d, 790, 1420, 1.05, glow=True)
    rabbi(d, 330, 1420, 1.7, 0.3, arms="point", face="wow")
    return cover(lift(cinematic(im, light=(540, 1200))), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:
        im = office_bg(); d = ImageDraw.Draw(im)
        tag(d, "אטלנטה, ארה\"ב · 1935")
        q = ease(min(1, p * 2.2))  # secret envelope slides onto the desk
        ex = 1150 - q * 400
        envelope(d, ex, 990, 1.4, opened=p > 0.5)
        if p > 0.5:
            pq = ease((p - 0.5) / 0.25)
            d.rectangle((ex - 85, 990 - 100 - 120 * pq, ex + 85, 990 - 40), fill=PAPER, outline=INK, width=3)
            d.text((ex, 990 - 120 * pq - 60), "סודי!", font=F(46), fill=RED, anchor="mm", direction="rtl")
        rabbi(d, 330, 1240, 2.2, t, shh=p > 0.62, face="smile")
        if p > 0.62:
            d.text((330, 560), "שששש...", font=F(90), fill=WHITE, anchor="mm", direction="rtl", stroke_width=6, stroke_fill=NAVY)
        return lift(cinematic(im, light=(420, 900)))
    if k == 3:
        im = vgrad((40, 34, 30), (70, 55, 40)); d = ImageDraw.Draw(im)
        tag(d, "הרשימה הסודית", 260)
        d.rectangle((150, 400, 930, 1230), fill=PAPER, outline=INK, width=6)
        rows = ["מים", "סוכר", "גליצרין", "צבע", "תמציות"]
        hit = 2
        for i, r in enumerate(rows):
            y = 500 + i * 140
            if i == hit:
                d.text((620, y), r, font=F(78), fill=RED if p > 0.5 else INK, anchor="mm", direction="rtl")
            else:
                d.rectangle((330, y - 22, 800, y + 22), fill=(60, 60, 70))  # blacked-out secret line
        # magnifier glides down to the glycerin row
        q = ease(min(1, p * 1.8))
        my = 480 + q * (500 + hit * 140 - 480)
        d.ellipse((440, my - 120, 800, my + 120), outline=(120, 90, 40), width=18)
        d.line((460, my + 90, 360, my + 200), fill=(120, 90, 40), width=26)
        if p > 0.5:  # cow + red X = not kosher
            cx, cy = 300, 1060
            d.ellipse((cx - 110, cy - 60, cx + 110, cy + 70), fill=WHITE, outline=INK, width=5)
            d.ellipse((cx - 60, cy - 30, cx - 10, cy + 20), fill=INK); d.ellipse((cx + 30, cy, cx + 80, cy + 50), fill=INK)
            d.ellipse((cx + 90, cy - 70, cx + 170, cy + 10), fill=WHITE, outline=INK, width=5)
            d.ellipse((cx + 120, cy - 40, cx + 132, cy - 28), fill=INK)
            for lx in (cx - 80, cx - 40, cx + 40, cx + 80): d.line((lx, cy + 60, lx, cy + 140), fill=INK, width=12)
            sc = ease((p - 0.5) / 0.15)
            d.line((cx - 150 * sc, cy - 110 * sc, cx + 150 * sc, cy + 130 * sc), fill=RED, width=22)
            d.line((cx - 150 * sc, cy + 130 * sc, cx + 150 * sc, cy - 110 * sc), fill=RED, width=22)
        if p > 0.7:
            d.text((720, 1100), "לא כשר!", font=F(96), fill=RED, anchor="mm", direction="rtl", stroke_width=6, stroke_fill=WHITE)
            return punch(lift(cinematic(im, light=(540, 800))), 1.0 + 0.06 * ease((p - 0.7) / 0.3), 540, 900, t=t)
        return lift(cinematic(im, light=(540, 800)))
    if k == 4:
        im = vgrad((25, 30, 45), (55, 50, 60)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, 1200), fill=(90, 90, 100))  # conveyor belt
        off = (lt * 160) % 170
        for i in range(-1, 6):
            bottle(d, 60 + i * 220 + off * 220 / 170, 1150, 0.85, cap=(235, 200, 40) if p > 0.55 else (200, 30, 40))
        # barrel swap: cow barrel slides out, plant barrel slides in
        q = ease(min(1, p * 2.0))
        for bx, lab, col in ((540 - q * 900, "פרה", (150, 70, 50)), (540 + (1 - q) * 900, "צמחים", (60, 140, 70))):
            d.rounded_rectangle((bx - 130, 400, bx + 130, 650), radius=30, fill=col, outline=INK, width=6)
            d.text((bx, 525), lab, font=F(64), fill=WHITE, anchor="mm", direction="rtl")
        if p > 0.55:
            tag(d, "קולה מיוחדת לפסח", 760)
        if p > 0.3:
            d.text((540, 300), "שינו את המתכון!", font=F(100), fill=GOLD, anchor="mm", direction="rtl", stroke_width=7, stroke_fill=NAVY)
        im = lift(cinematic(im, light=(540, 800)))
        z = 1.0 + 0.12 * ease(min(1, max(0, p - 0.3) * 3)); sh = 10 * max(0, 1 - max(0, p - 0.3) * 5) if p > 0.3 else 0
        return punch(im, z, 540, 600, shake=sh, t=t)
    if k == 5:
        im = office_bg(); d = ImageDraw.Draw(im)
        rabbi(d, 330, 1240, 2.2, t, shh=True)
        # locked box with the secret
        bx, by = 760, 990
        d.rounded_rectangle((bx - 120, by - 120, bx + 120, by + 60), radius=18, fill=(120, 90, 40), outline=INK, width=6)
        d.arc((bx - 55, by - 210, bx + 55, by - 90), 180, 360, fill=(190, 190, 200), width=22)
        d.rounded_rectangle((bx - 70, by - 130, bx + 70, by - 20), radius=12, fill=GOLD, outline=INK, width=4)
        d.ellipse((bx - 14, by - 95, bx + 14, by - 67), fill=INK)
        tag(d, "הסוד נשמר", 330)
        if p > 0.4:
            s = ease((p - 0.4) / 0.2)
            for txt, x, col in (("כן", 760, (60, 160, 80)), ("לא", 320, RED)):
                r = 95 * s
                d.ellipse((x - r, 560 - r, x + r, 560 + r), fill=col, outline=WHITE, width=6)
                if s > 0.5: d.text((x, 560), txt, font=F(80), fill=WHITE, anchor="mm", direction="rtl")
            d.text((540, 560), "?", font=F(110), fill=WHITE, anchor="mm")
        im = lift(cinematic(im, light=(480, 900)))
        return punch(im, 1.0 + 0.05 * ease(p), 540, 800, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 1), (2, 6), (3, 3), (3, 6.5), (4, 2), (4, 7), (5, 2), (5, 6)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 7.5, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=74)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f022.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "022.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
