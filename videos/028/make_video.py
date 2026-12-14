"""Video 028 (long, default voice, 019 look) – סטניסלב פטרוב 1983: חמישה טילים בדרך, והוא לא האמין.
Facts (Wikipedia "Stanislav Petrov"; Smithsonian 2017-09-18): 26 Sep 1983, just after midnight, Lt. Col. Petrov was duty
officer at Serpukhov-15, a secret bunker outside Moscow. The Oko early-warning system reported one US ICBM launch, then
four more (five in total). His job was to report up the chain of command. He reasoned a US first strike would be huge,
not five missiles, the new system wasn't trustworthy, and ground radar showed nothing -> reported a false alarm.
Cause: sunlight on high-altitude clouds (over North Dakota) seen by the satellites. He was reprimanded for not writing
everything in the logbook (war diary); not rewarded. Public in 1998 (Votintsev's memoir) = 15 years later.
"""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v019", os.path.join(ROOT, "videos", "019", "make_video.py"))
v019 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v019)
tag, sky_night = v019.tag, v019.sky_night

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "חמישה טילים בדרך...",
    2: "בונקר סודי ליד מוסקבה, 1983",
    3: "אזעקה! שיגור מארצות הברית",
    4: "עוד אחד... ועוד... חמישה",
    5: "התפקיד: לדווח למעלה. מיד",
    6: "אבל למה רק חמישה?",
    7: "הרדאר: אף טיל. \"תקלה!\"",
    8: "השמש נצצה על עננים",
    9: "התגמול? נזיפה על היומן",
}
COVER = ("5 טילים", "בדרך לברית המועצות", "ואיש אחד לא האמין", "האיש שהציל את העולם")
F = lambda n: ImageFont.truetype(FB, n)
UNI = (70, 84, 72)


def big(d, x, y, txt, size=180, col=GOLD):
    d.text((x, y), txt, font=F(size), fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 14, 30), direction="rtl")
RUS = (205, 60, 50)


def petrov(d, x, y, s=1.0, t=0.0, arms="down", face="smile", shake=0.0, phone=False):
    person(d, x, y, s, t, body=UNI, hair="dark", arms=arms, face=face, shake=shake)
    for sx in (-1, 1):  # shoulder boards
        d.rectangle((x + sx * 36 * s - 14 * s, y - 166 * s, x + sx * 36 * s + 14 * s, y - 156 * s), fill=GOLD)
    if phone:
        hx, hy = x + shake, y - 205 * s
        d.rounded_rectangle((hx + 26 * s, hy - 30 * s, hx + 48 * s, hy + 34 * s), radius=int(8 * s), fill=(20, 20, 25))
        d.line((hx + 40 * s, hy + 30 * s, hx + 30 * s, y - 120 * s), fill=UNI, width=int(14 * s))


def bunker(t, alarm=0.0):
    im = vgrad((18, 26, 24), (34, 40, 36)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1250, W, H), fill=(40, 42, 40))
    for i in range(7): d.line((0, 1250 + i * 60, W, 1250 + i * 60), fill=(32, 34, 32), width=3)
    d.rectangle((40, 1040, W - 40, 1250), fill=(60, 66, 60), outline=(25, 28, 25), width=6)  # console desk
    for i in range(16):
        on = (int(t * 3 + i * 7) % 5) != 0
        c = [(80, 220, 120), (240, 200, 80), (90, 160, 240)][i % 3] if on else (40, 50, 40)
        d.ellipse((80 + i * 60, 1080, 104 + i * 60, 1104), fill=c)
    if alarm > 0:
        a = (0.5 + 0.5 * math.sin(t * 12)) * alarm
        ov = Image.new("RGB", (W, H), (200, 20, 20))
        im = Image.blend(im, ov, 0.28 * a)
    return im


def screen(d, x0=90, y0=470, x1=990, y1=1000):
    d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), fill=(20, 22, 20))
    d.rectangle((x0, y0, x1, y1), fill=(8, 30, 22))
    for gx in range(x0, x1, 60): d.line((gx, y0, gx, y1), fill=(14, 48, 34), width=2)
    for gy in range(y0, y1, 60): d.line((x0, gy, x1, gy), fill=(14, 48, 34), width=2)
    # USA (left) and USSR (right) blobs
    d.ellipse((x0 + 30, y0 + 230, x0 + 290, y0 + 430), fill=(30, 110, 70))
    d.ellipse((x0 + 520, y0 + 120, x1 - 20, y0 + 320), fill=(30, 110, 70))
    d.text((x0 + 160, y0 + 330), "ארה\"ב", font=F(44), fill=(170, 240, 190), anchor="mm", direction="rtl")
    d.text((x0 + 690, y0 + 220), "ברה\"מ", font=F(44), fill=(170, 240, 190), anchor="mm", direction="rtl")


def missile_arc(d, q, k=0, x0=90, y0=470):
    sx, sy = x0 + 170 + k * 14, y0 + 300 + k * 10
    ex, ey = x0 + 640 + k * 20, y0 + 200 + k * 8
    cx, cy = (sx + ex) / 2, y0 + 20 + k * 15
    pts = []
    for i in range(int(40 * q) + 1):
        u = i / 40
        pts.append(((1 - u) ** 2 * sx + 2 * (1 - u) * u * cx + u * u * ex, (1 - u) ** 2 * sy + 2 * (1 - u) * u * cy + u * u * ey))
    for i in range(0, len(pts) - 1, 2): d.line((pts[i], pts[i + 1]), fill=(255, 90, 80), width=5)
    if pts:
        px, py = pts[-1]; d.ellipse((px - 13, py - 13, px + 13, py + 13), fill=(255, 60, 50), outline=WHITE, width=3)


def rocket(d, x, y, s=1.0, t=0.0):
    d.polygon([(x, y - 120 * s), (x - 24 * s, y - 70 * s), (x + 24 * s, y - 70 * s)], fill=RED)
    d.rectangle((x - 24 * s, y - 70 * s, x + 24 * s, y + 40 * s), fill=(235, 235, 240))
    d.polygon([(x - 24 * s, y + 10 * s), (x - 48 * s, y + 50 * s), (x - 24 * s, y + 40 * s)], fill=RED)
    d.polygon([(x + 24 * s, y + 10 * s), (x + 48 * s, y + 50 * s), (x + 24 * s, y + 40 * s)], fill=RED)
    fl = 40 + 20 * math.sin(t * 30)
    d.polygon([(x - 16 * s, y + 42 * s), (x + 16 * s, y + 42 * s), (x, y + (42 + fl) * s)], fill=(255, 190, 60))


def snow_outside(t):
    im = sky_night(t, 28); d = ImageDraw.Draw(im)
    d.rectangle((0, 1100, W, H), fill=(120, 130, 155))
    for i in range(9):
        x = 80 + i * 120; d.polygon([(x, 1100), (x + 45, 920 - (i % 3) * 30), (x + 90, 1100)], fill=(30, 50, 45))
    d.chord((300, 900, 780, 1300), 180, 360, fill=(80, 88, 82))
    d.rectangle((470, 1000, 610, 1100), fill=(30, 30, 30))
    d.ellipse((520, 960, 560, 1000), fill=(255, 220, 120))
    for i in range(50):
        fx = (i * 97 + t * 40) % W; fy = (i * 173 + t * 120) % 1250
        d.ellipse((fx - 4, fy - 4, fx + 4, fy + 4), fill=WHITE)
    return im


def make_cover(t=0.0):
    im = bunker(t, 0.6); d = ImageDraw.Draw(im)
    screen(d)
    for k in range(5): missile_arc(d, 1.0, k)
    petrov(d, 540, 1300, 1.6, t, face="wow")
    return cover(cinematic(im, light=(540, 900), warm=(255, 150, 130)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: five missiles on the screen, Petrov doubts
        im = bunker(t, 1.0); d = ImageDraw.Draw(im)
        screen(d)
        n = min(5, 1 + int(lt / 0.45))
        for i in range(n): missile_arc(d, min(1.0, (lt - i * 0.45) / 0.6 + 0.2), i)
        big(d, 540, 320, str(n), 220)
        petrov(d, 540, 1240, 1.5, t, face="wow" if lt < 1.4 else "smile")
        if lt > 1.4: tag(d, 800, 760, "?", 120, fill=WHITE)
        return cinematic(im, light=(540, 900), warm=(255, 160, 140))
    if k == 2:  # 1983, secret bunker near Moscow; Petrov on night shift
        if p < 0.45:
            im = snow_outside(t); d = ImageDraw.Draw(im)
            x = 150 + ease(p / 0.45) * 330
            petrov(d, x, 1240, 1.2, t)
            big(d, 540, 320, "1983", 200)
            tag(d, 540, 520, "בונקר סודי ליד מוסקבה", 62, fill=WHITE)
            return cinematic(im, light=(540, 1000), warm=(255, 220, 170), strength=0.7)
        im = bunker(t); d = ImageDraw.Draw(im)
        screen(d)
        petrov(d, 540, 1240, 1.5, t)
        tag(d, 540, 320, "סטניסלב פטרוב", 84)
        if p > 0.65: tag(d, 540, 440, "משמרת לילה", 60, fill=WHITE)
        return cinematic(im, light=(540, 900), warm=(255, 210, 160))
    if k == 3:  # alarm: LAUNCH
        im = bunker(t, 1.0 if p > 0.15 else 0.0); d = ImageDraw.Draw(im)
        screen(d)
        if p > 0.15:
            if int(t * 4) % 2 == 0: d.rectangle((300, 520, 780, 640), fill=RED)
            d.text((540, 580), "שיגור", font=F(90), fill=WHITE, anchor="mm", direction="rtl")
        if p > 0.45: missile_arc(d, ease((p - 0.45) / 0.5))
        big(d, 540, 320, "1", 220)
        petrov(d, 540, 1240, 1.5, t, face="wow", arms="up" if p > 0.15 else "down")
        im = cinematic(im, light=(540, 900), warm=(255, 140, 120))
        return punch(im, 1 + 0.06 * ease(p * 3), 540, 700, shake=10 * max(0, 1 - abs(p - 0.2) * 8), t=t)
    if k == 4:  # one more, one more... five
        im = bunker(t, 1.0); d = ImageDraw.Draw(im)
        screen(d)
        n = 1 + min(4, int(p / 0.16))
        for i in range(n): missile_arc(d, 1.0 if i < n - 1 else ease((p - (n - 1) * 0.16) / 0.16 + 0.3), i)
        big(d, 540, 320, str(n), 240)
        petrov(d, 540, 1240, 1.5, t, face="wow")
        im = cinematic(im, light=(540, 900), warm=(255, 140, 120))
        return punch(im, 1 + 0.03 * n, 540, 700, shake=8 if (p % 0.16) < 0.03 else 0, t=t)
    if k == 5:  # job: phone & report up
        im = bunker(t, 0.6); d = ImageDraw.Draw(im)
        petrov(d, 300, 1240, 1.5, t, phone=True)
        steps = ["מפקדים", "מוסקבה", "שיגור בחזרה?"]
        for i, s in enumerate(steps):
            q = ease((p - 0.15 - i * 0.22) * 5)
            if q <= 0: continue
            y = 1000 - i * 210
            tag(d, 720, y, s, 58, fill=RED if i == 2 else WHITE, tcol=WHITE if i == 2 else NAVY)
            if i < 2: d.polygon([(700, y - 70), (740, y - 70), (720, y - 120)], fill=GOLD)
        tag(d, 540, 320, "תפקיד: לדווח", 80)
        return cinematic(im, light=(400, 950), warm=(255, 190, 150))
    if k == 6:  # why only five?
        im = bunker(t, 0.4); d = ImageDraw.Draw(im)
        if p < 0.5:
            for i in range(5): rocket(d, 200 + i * 170, 760, 0.9, t)
            big(d, 540, 320, "רק 5?", 180)
        else:
            q = ease((p - 0.5) * 3)
            for i in range(int(q * 60)):
                rocket(d, 70 + (i % 12) * 86, 560 + (i // 12) * 120, 0.42, t)
            big(d, 540, 320, "מאות", 190)
        petrov(d, 540, 1240, 1.4, t, arms="point")
        bubble(d, 760, 900, "לא הגיוני", 0.9, size=56)
        return cinematic(im, light=(540, 900), warm=(255, 200, 150))
    if k == 7:  # ground radar: nothing -> "computer error"
        im = bunker(t, 0.2); d = ImageDraw.Draw(im)
        cx, cy, r = 540, 720, 300
        d.ellipse((cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16), fill=(20, 22, 20))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(6, 40, 20))
        for rr in (100, 200, 300): d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(30, 120, 60), width=3)
        a = t * 3
        d.line((cx, cy, cx + math.cos(a) * r, cy + math.sin(a) * r), fill=(120, 255, 150), width=8)
        tag(d, 540, 320, "רדאר: אף טיל", 80, fill=GOLD)
        if p > 0.55:
            q = ease((p - 0.55) * 5)
            petrov(d, 300, 1240, 1.5, t, phone=True)
            bubble(d, 690, 1090, "תקלה במחשב!", 0.6 + 0.4 * q, size=62)
            im = cinematic(im, light=(540, 900), warm=(255, 210, 160))
            return punch(im, 1 + 0.08 * q, 400, 1000, shake=8 * max(0, 1 - (p - 0.55) * 10), t=t)
        return cinematic(im, light=(540, 800), warm=(200, 255, 200), strength=0.7)
    if k == 8:  # no missile came; sunlight on clouds fooled the satellite
        im = vgrad((40, 70, 140), (240, 170, 110)); d = ImageDraw.Draw(im)
        if p < 0.35:
            im = bunker(t); d = ImageDraw.Draw(im); screen(d)
            big(d, 540, 320, "0", 240)
            tag(d, 540, 540, "שום טיל לא הגיע", 70, fill=WHITE)
            petrov(d, 540, 1240, 1.5, t, arms="up")
            im = cinematic(im, light=(540, 900), warm=(255, 220, 170))
            return punch(im, 1 + 0.1 * ease(p * 6), 540, 900, shake=10 * max(0, 1 - p * 10), t=t)
        q = ease((p - 0.35) * 2)
        d.ellipse((60, 900, 260, 1100), fill=(255, 220, 120))
        for i in range(4):
            x = 260 + i * 200; y = 1050 - (i % 2) * 70
            cloud(d, x, y, 1.3)
            if (int(t * 6) + i) % 2 == 0:
                d.line((x - 30, y - 70, x + 30, y - 70), fill=WHITE, width=6); d.line((x, y - 100, x, y - 40), fill=WHITE, width=6)
        sx = 760 - q * 60
        d.rectangle((sx - 70, 600, sx + 70, 720), fill=(200, 200, 210), outline=INK, width=4)
        d.rectangle((sx - 300, 625, sx - 80, 695), fill=(60, 90, 180), outline=INK, width=3); d.rectangle((sx + 80, 625, sx + 300, 695), fill=(60, 90, 180), outline=INK, width=3)
        d.ellipse((sx - 25, 720, sx + 25, 770), fill=(120, 120, 130))
        bubble(d, sx - 200, 500, "טילים!!", 1.0, size=66)
        tag(d, 540, 320, "שמש על עננים", 80)
        return cinematic(im, light=(300, 900), warm=(255, 220, 170), strength=0.6)
    if k == 9:  # reprimand for the logbook; world learns 15 years later
        im = bunker(t); d = ImageDraw.Draw(im)
        if p < 0.5:
            d.rectangle((260, 560, 820, 1010), fill=(235, 225, 195), outline=INK, width=6)
            for i in range(7): d.line((310, 620 + i * 55, 770, 620 + i * 55), fill=(150, 140, 120), width=3)
            d.text((540, 600), "יומן", font=F(54), fill=INK, anchor="mm", direction="rtl")
            q = ease((p - 0.12) * 6)
            if q > 0:
                sz = int(120 - 30 * q)
                d.text((540, 820), "נזיפה", font=F(sz), fill=RED, anchor="mm", direction="rtl", stroke_width=6, stroke_fill=WHITE)
            tag(d, 540, 320, "התגמול?", 90, fill=RED, tcol=WHITE)
            petrov(d, 900, 1240, 1.2, t, face="sad")
            im = cinematic(im, light=(540, 850), warm=(255, 210, 160))
            return punch(im, 1 + 0.05 * q, 540, 820, shake=10 * max(0, 1 - abs(p - 0.15) * 12), t=t)
        im = sky_night(t, 31); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, H), fill=(40, 40, 50))
        big(d, 540, 330, "1998", 190)
        tag(d, 540, 520, "העולם שומע עליו", 68, fill=WHITE)
        petrov(d, 540, 1240, 1.5, t, arms="up")
        for i in range(6):
            a = t * 1.2 + i
            d.text((540 + math.cos(a) * 320, 900 + math.sin(a) * 160), "★", font=F(60), fill=GOLD, anchor="mm")
        return cinematic(im, light=(540, 950), warm=(255, 215, 160))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        DD = {1: 2.7, 2: 8.5, 3: 7.6, 4: 4.5, 5: 6.6, 6: 6.6, 7: 7.8, 8: 8.2, 9: 11}
        shots = [(1, 0.3), (1, 2.2), (2, 2), (2, 6), (3, 1), (3, 6), (4, 3.5), (5, 5), (6, 2), (6, 5.5), (7, 2), (7, 7), (8, 1), (8, 6), (9, 2), (9, 9), (9, 4)]
        o = Image.new("RGB", (216 * 9, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, DD[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 9) * 216, (i // 9) * 384))
        o.save(f"{D}/../../../frames028.jpg")
        make_cover().resize((432, 768)).save(f"{D}/../../../cover028.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "028.mp4"), ROOT, SUB_SIZE=58)
        print(f"{total:.1f}s")
