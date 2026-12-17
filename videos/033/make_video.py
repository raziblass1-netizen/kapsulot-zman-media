"""Video 033 (long, default voice, 019 look) – שוד מוזיאון גרדנר, בוסטון 1990: 81 דקות, 13 יצירות, המסגרות הריקות עדיין תלויות.
Facts (gardnermuseum.org/about/theft; History.com "History's Biggest Art Heist Remains Unsolved"; Mental Floss
"Isabella Stewart Gardner Museum art heist facts"; PBS NewsHour "What to know about the world's largest art heist"; CTV/CNN 2026-11-27
"The largest art heist in history happened in 81 minutes"):
- Early hours of 18 March 1990, at the end of Boston's St. Patrick's Day celebrations. Buzzer rang at 1:24 a.m.
- Two men in police uniforms said they were responding to a disturbance. The guard broke protocol and let them in.
- Both guards were led to the basement and restrained (handcuffed until police arrived at 8:15). No one was hurt - shown gently.
- 13 works stolen: Rembrandt (Christ in the Storm on the Sea of Galilee - his only known seascape), Vermeer (The Concert),
  five Degas works, Manet, a bronze eagle finial... Some canvases were cut from their frames. Left 2:45 a.m. = 81 minutes.
- Left untouched the museum's most valuable painting, Titian's "Europa".
- Value today: $500 million+. Reward $10 million (PBS: $5M doubled). Still unsolved.
- Isabella Stewart Gardner's will: nothing in the museum may be changed -> the empty frames still hang.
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
    1: "חצי מיליארד דולר. 81 דקות",
    2: "בוסטון, 1990: כל העיר חוגגת",
    3: "01:24 – \"משטרה! תפתחו!\"",
    4: "השומר פותח... הם לא שוטרים",
    5: "השומרים נקשרים במרתף",
    6: "13 יצירות: רמברנדט, ורמיר, דגה",
    7: "את הכי יקר – השאירו!",
    8: "עד היום – לא נמצאו",
    9: "המסגרות הריקות עדיין תלויות",
    10: "שלחו לחבר הבלש",
}
COVER = ("81 דקות", "השוד הכי גדול באמנות", "והמסגרות עדיין ריקות", "השודים הכי מטורפים")
F = lambda n: ImageFont.truetype(FB, n)
COP = (28, 40, 80)
WALL = (46, 66, 52)


def big(d, x, y, txt, size=180, col=GOLD):
    d.text((x, y), txt, font=F(size), fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 14, 30), direction="rtl")


def gallery(t, wall=WALL):
    im = vgrad(tuple(int(c * 0.7) for c in wall), wall); d = ImageDraw.Draw(im)
    for x in range(0, W, 90):  # damask stripes
        d.line((x, 380, x, 1250), fill=tuple(min(255, c + 8) for c in wall), width=3)
    d.rectangle((0, 1250, W, H), fill=(70, 46, 30))
    for i in range(10): d.line((0, 1250 + i * 50, W, 1250 + i * 50), fill=(58, 38, 26), width=4)
    d.rectangle((0, 1236, W, 1252), fill=(40, 28, 20))
    return im


def art(d, x0, y0, x1, y1, kind):
    w, h = x1 - x0, y1 - y0
    if kind == "storm":  # stormy sea with a small boat (generic)
        d.rectangle((x0, y0, x1, y1), fill=(40, 46, 52))
        d.polygon([(x0, y0 + h * 0.45), (x1, y0 + h * 0.2), (x1, y0), (x0, y0)], fill=(90, 85, 60))
        for i in range(4):
            yy = y0 + h * (0.6 + i * 0.1)
            d.arc((x0 - 20 + i * 30, yy - 30, x1 + 20, yy + 40), 180, 360, fill=(120, 140, 150), width=max(2, int(w / 60)))
        bx, by = x0 + w * 0.5, y0 + h * 0.62
        d.polygon([(bx - w * 0.25, by), (bx + w * 0.22, by - h * 0.1), (bx + w * 0.1, by + h * 0.08), (bx - w * 0.2, by + h * 0.1)], fill=(90, 60, 30))
        d.line((bx, by, bx - w * 0.05, by - h * 0.45), fill=(70, 50, 30), width=max(2, int(w / 50)))
        d.polygon([(bx - w * 0.05, by - h * 0.45), (bx + w * 0.2, by - h * 0.25), (bx, by - h * 0.05)], fill=(200, 190, 160))
    elif kind == "concert":  # three small figures at a keyboard (generic)
        d.rectangle((x0, y0, x1, y1), fill=(150, 130, 95))
        d.rectangle((x0, y0 + h * 0.75, x1, y1), fill=(110, 80, 60))
        d.rectangle((x0 + w * 0.1, y0 + h * 0.5, x0 + w * 0.5, y0 + h * 0.62), fill=(60, 45, 35))
        for i, (fx, col) in enumerate(((0.3, (220, 210, 180)), (0.55, (150, 40, 40)), (0.78, (60, 60, 70)))):
            cx = x0 + w * fx
            d.ellipse((cx - w * 0.05, y0 + h * 0.3, cx + w * 0.05, y0 + h * 0.42), fill=SKIN)
            d.rectangle((cx - w * 0.07, y0 + h * 0.42, cx + w * 0.07, y0 + h * 0.75), fill=col)
    elif kind == "dancer":  # pastel sketch
        d.rectangle((x0, y0, x1, y1), fill=(225, 215, 190))
        cx = x0 + w / 2
        d.ellipse((cx - w * 0.08, y0 + h * 0.2, cx + w * 0.08, y0 + h * 0.32), fill=SKIN)
        d.polygon([(cx - w * 0.3, y0 + h * 0.62), (cx + w * 0.3, y0 + h * 0.62), (cx, y0 + h * 0.36)], fill=(160, 200, 220))
        d.line((cx - w * 0.05, y0 + h * 0.62, cx - w * 0.1, y0 + h * 0.9), fill=SKIN, width=max(2, int(w / 30)))
        d.line((cx + w * 0.05, y0 + h * 0.62, cx + w * 0.1, y0 + h * 0.9), fill=SKIN, width=max(2, int(w / 30)))
    elif kind == "lady":  # dark portrait (the Titian stand-in, generic)
        d.rectangle((x0, y0, x1, y1), fill=(70, 50, 40))
        cx = x0 + w / 2
        d.ellipse((cx - w * 0.14, y0 + h * 0.2, cx + w * 0.14, y0 + h * 0.42), fill=SKIN)
        d.chord((cx - w * 0.3, y0 + h * 0.42, cx + w * 0.3, y1 + h * 0.3), 180, 360, fill=(150, 40, 50))
    elif kind == "land":
        d.rectangle((x0, y0, x1, y1), fill=(150, 180, 200))
        d.rectangle((x0, y0 + h * 0.6, x1, y1), fill=(90, 120, 70))
        d.polygon([(x0 + w * 0.6, y0 + h * 0.6), (x0 + w * 0.66, y0 + h * 0.15), (x0 + w * 0.72, y0 + h * 0.6)], fill=(110, 100, 90))


def frame(d, x, y, w, h, kind="storm", empty=False, slide=0.0, lit=False):
    """Gilded frame centered at x,y. slide 0..1 = canvas being pulled out downward."""
    b = max(10, int(w * 0.08))
    d.rectangle((x - w / 2 - b, y - h / 2 - b, x + w / 2 + b, y + h / 2 + b), fill=(190, 145, 55), outline=(110, 80, 30), width=4)
    d.rectangle((x - w / 2 - b * 0.45, y - h / 2 - b * 0.45, x + w / 2 + b * 0.45, y + h / 2 + b * 0.45), outline=(240, 200, 100), width=3)
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(22, 30, 26))
    if not empty:
        off = slide * (h + 200)
        if off < h + 150:
            art(d, x - w / 2, y - h / 2 + off, x + w / 2, y + h / 2 + off, kind)
    if lit:
        d.rectangle((x - w / 2 - b - 6, y - h / 2 - b - 6, x + w / 2 + b + 6, y + h / 2 + b + 6), outline=GOLD, width=6)


def cop(d, x, y, s=1.0, t=0.0, arms="down", face="smile", walk=False):
    xx = x + (math.sin(t * 8) * 4 * s if walk else 0)
    person(d, xx, y, s, t, body=COP, hair="dark", arms=arms, face=face)
    hy = y - 205 * s
    d.rectangle((xx - 40 * s, hy - 52 * s, xx + 40 * s, hy - 26 * s), fill=COP)
    d.rectangle((xx - 48 * s, hy - 28 * s, xx + 48 * s, hy - 18 * s), fill=(15, 20, 40))
    d.ellipse((xx - 8 * s, hy - 48 * s, xx + 8 * s, hy - 32 * s), fill=GOLD)
    d.polygon([(xx + 14 * s, y - 145 * s), (xx + 26 * s, y - 145 * s), (xx + 20 * s, y - 128 * s)], fill=GOLD)  # badge


def guard(d, x, y, s=1.0, t=0.0, arms="down", face="smile"):
    person(d, x, y, s, t, body=(120, 120, 128), hair="dark", arms=arms, face=face, tie=(40, 40, 60))


def clock_tag(d, x, y, txt, size=110):
    w = d.textlength(txt, font=F(size))
    d.rounded_rectangle((x - w / 2 - 30, y - size * 0.7, x + w / 2 + 30, y + size * 0.7), radius=20, fill=(12, 12, 16), outline=RED, width=5)
    d.text((x, y), txt, font=F(size), fill=(255, 80, 70), anchor="mm")


def museum_front(t):
    im = sky_night(t, 11); d = ImageDraw.Draw(im)
    d.rectangle((90, 560, 990, 1250), fill=(196, 170, 140))  # Venetian-style palazzo
    d.rectangle((90, 540, 990, 580), fill=(150, 125, 100))
    for r in range(3):
        for c in range(5):
            wx, wy = 160 + c * 170, 640 + r * 170
            lit = (r + c) % 3 == 0
            d.rounded_rectangle((wx, wy, wx + 80, wy + 110), radius=40, fill=(250, 210, 120) if lit else (40, 40, 60), outline=(120, 95, 70), width=5)
    d.rectangle((470, 1100, 610, 1250), fill=(70, 45, 30), outline=(40, 25, 15), width=6)
    d.ellipse((585, 1170, 597, 1182), fill=GOLD)
    d.rectangle((0, 1250, W, H), fill=(40, 40, 46))
    return im


def make_cover(t=0.0):
    im = gallery(t); d = ImageDraw.Draw(im)
    frame(d, 300, 1010, 300, 360, empty=True)
    frame(d, 780, 1010, 300, 360, empty=True)
    cop(d, 540, 1400, 1.6, t, face="wow")
    return cover(cinematic(im, light=(540, 1000), warm=(255, 215, 150)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: canvases slide out of frames while the minutes run to 81
        im = gallery(t); d = ImageDraw.Draw(im)
        for i, (fx, fy, kind) in enumerate(((270, 760, "storm"), (810, 760, "concert"), (270, 1080, "dancer"), (810, 1080, "land"))):
            frame(d, fx, fy, 300, 230, kind, slide=ease((p - i * 0.15) * 2.2))
        big(d, 540, 330, f"{int(81 * ease(p * 1.05))} דקות", 170)
        return cinematic(im, light=(540, 900), warm=(255, 215, 150))
    if k == 2:  # Boston 1990, St Patrick's night: green fireworks over the skyline
        im = sky_night(t, 4); d = ImageDraw.Draw(im)
        for i in range(5):
            ph = (t * 0.6 + i * 0.37) % 1.0
            cx, cy = 160 + i * 190, 520 + (i % 2) * 140
            r = 30 + ph * 160
            col = ((60, 220, 110), GOLD, WHITE)[i % 3]
            for a in range(12):
                ang = a * math.pi / 6
                d.ellipse((cx + math.cos(ang) * r - 7, cy + math.sin(ang) * r - 7, cx + math.cos(ang) * r + 7, cy + math.sin(ang) * r + 7), fill=col)
        for i in range(9):
            h = 260 + (i * 137) % 340; x = 20 + i * 118
            d.rectangle((x, 1250 - h, x + 100, 1250), fill=(30, 34, 52), outline=(15, 15, 25), width=3)
            for wy in range(1250 - h + 25, 1230, 50):
                if (wy + i) % 3: d.rectangle((x + 22, wy, x + 42, wy + 22), fill=(255, 225, 130)); d.rectangle((x + 60, wy, x + 80, wy + 22), fill=(255, 225, 130))
        d.rectangle((0, 1250, W, H), fill=(30, 30, 36))
        big(d, 540, 300, "1990", 200)
        tag(d, 540, 460, "בוסטון, ארצות הברית", 66, fill=WHITE)
        return cinematic(im, light=(540, 800), warm=(200, 255, 210), strength=0.7)
    if k == 3:  # 01:24 - two "police officers" walk to the museum door
        im = museum_front(t); d = ImageDraw.Draw(im)
        q = ease(p / 0.55)
        cop(d, 60 + q * 300, 1250, 1.1, t, walk=q < 1)
        cop(d, -60 + q * 300, 1250, 1.1, t, walk=q < 1)
        clock_tag(d, 540, 300, "01:24")
        tag(d, 540, 460, "מוזיאון גרדנר", 66, fill=GOLD)
        if p > 0.55:
            q2 = ease((p - 0.55) * 4)
            bubble(d, 560, 920, "משטרה! תפתחו!", 0.6 + 0.4 * q2, size=62)
        return cinematic(im, light=(540, 1000), warm=(255, 210, 150))
    if k == 4:  # the guard buzzes them in - they are not police
        im = night_room_bg(); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, H), fill=(60, 44, 32))
        d.rectangle((560, 980, 1020, 1100), fill=(90, 70, 50), outline=(50, 35, 25), width=5)  # desk
        d.rectangle((640, 900, 760, 980), fill=(30, 30, 36), outline=(80, 80, 90), width=4)  # monitor
        d.rectangle((652, 912, 748, 968), fill=(60, 90, 80))
        cop(d, 690, 966, 0.25, t); cop(d, 720, 966, 0.25, t)
        guard(d, 820, 1250, 1.4, t, arms="point" if p < 0.5 else "down", face="smile" if p < 0.55 else "wow")
        bx = 260
        d.rectangle((bx - 110, 760, bx + 110, 1250), fill=(70, 45, 30), outline=(40, 25, 15), width=6)
        op = ease((p - 0.15) * 4)
        if op > 0:
            d.polygon([(bx - 110, 760), (bx - 110 + 200 * op, 720), (bx - 110 + 200 * op, 1290), (bx - 110, 1250)], fill=(95, 62, 40), outline=(40, 25, 15))
        if p > 0.55:
            q = ease((p - 0.55) * 4)
            tag(d, 540, 330, "הם לא שוטרים!", 96, fill=RED, tcol=WHITE)
            im = cinematic(im, light=(540, 950), warm=(255, 200, 150))
            return punch(im, 1 + 0.08 * q, 540, 800, shake=10 * max(0, 1 - (p - 0.55) * 8), t=t)
        tag(d, 540, 330, "השומר פותח", 86)
        return cinematic(im, light=(540, 950), warm=(255, 200, 150))
    if k == 5:  # guards led to the basement and tied up (no harm)
        im = vgrad((24, 24, 30), (44, 40, 40)); d = ImageDraw.Draw(im)
        for i in range(3): d.line((0, 560 + i * 40, W, 560 + i * 40), fill=(80, 80, 85), width=14)  # pipes
        d.rectangle((160, 1130, 920, 1170), fill=(90, 70, 50)); d.rectangle((180, 1170, 200, 1250), fill=(70, 50, 35)); d.rectangle((880, 1170, 900, 1250), fill=(70, 50, 35))  # bench
        d.rectangle((0, 1250, W, H), fill=(50, 48, 46))
        for sx in (360, 720):
            guard(d, sx, 1250, 1.3, t, face="wow")
            for j in range(3):
                yy = 1250 - 110 * 1.3 - j * 18
                d.line((sx - 50, yy, sx + 50, yy), fill=(200, 170, 110), width=8)
        tag(d, 540, 330, "המרתף", 96)
        if p > 0.55:
            q = ease((p - 0.55) * 4)
            tag(d, 540, 470, "המוזיאון – שלהם", int(70 * (0.6 + 0.4 * q)), fill=RED, tcol=WHITE)
        return cinematic(im, light=(540, 950), warm=(255, 220, 170), strength=0.8)
    if k == 6:  # cutting canvases from frames: 1 -> 13 works, famous names
        im = gallery(t); d = ImageDraw.Draw(im)
        kinds = ("storm", "concert", "dancer", "land")
        for i, (fx, fy) in enumerate(((270, 720), (810, 720), (270, 1040), (810, 1040))):
            frame(d, fx, fy, 290, 220, kinds[i], slide=ease((p - 0.08 - i * 0.18) * 3.5))
        n = min(13, 1 + int(13 * ease(p * 1.1)))
        big(d, 540, 300, f"{n} יצירות", 150)
        names = ("רמברנדט", "ורמיר", "דגה")
        idx = min(2, int(p * 3.2))
        tag(d, 540, 450, names[idx], 70, fill=WHITE)
        if p < 0.4:  # Rembrandt's only seascape, highlighted
            frame(d, 270, 720, 290, 220, "storm", lit=True)
            tag(d, 270, 870, "הים היחיד שלו", 44, fill=GOLD)
        return cinematic(im, light=(540, 900), warm=(255, 215, 150))
    if k == 7:  # the most valuable painting - left on the wall
        im = gallery(t, wall=(70, 40, 44)); d = ImageDraw.Draw(im)
        frame(d, 540, 820, 440, 520, "lady", lit=p > 0.3)
        for i in range(2):
            cx = 1150 - p * 1500 + i * 150
            cop(d, cx, 1250, 1.2, t, walk=True)
        tag(d, 540, 330, "הכי יקר במוזיאון", 80)
        if p > 0.55:
            q = ease((p - 0.55) * 4)
            tag(d, 540, 1180, "השאירו אותו!", int(80 * (0.6 + 0.4 * q)), fill=RED, tcol=WHITE)
            im = cinematic(im, light=(540, 850), warm=(255, 220, 160))
            return punch(im, 1 + 0.08 * q, 540, 850, shake=9 * max(0, 1 - (p - 0.55) * 8), t=t)
        return cinematic(im, light=(540, 850), warm=(255, 220, 160))
    if k == 8:  # 02:45 they vanish. Still unsolved. $10 million reward
        im = museum_front(t); d = ImageDraw.Draw(im)
        vx = 300 + ease(p / 0.4) * 1000
        if vx < 1250:
            d.rounded_rectangle((vx - 180, 1100, vx + 120, 1230), radius=18, fill=(150, 30, 40))
            d.rectangle((vx + 40, 1115, vx + 110, 1160), fill=(140, 180, 210))
            for wx in (vx - 120, vx + 60): d.ellipse((wx - 30, 1200, wx + 30, 1260), fill=(20, 20, 20))
        clock_tag(d, 540, 300, "02:45")
        if p > 0.4:
            q = ease((p - 0.4) * 3)
            big(d, 540, 760, "?", int(260 * (0.5 + 0.5 * q)), col=WHITE)
        if p > 0.65:
            q = ease((p - 0.65) * 4)
            m = int(10 * q)
            tag(d, 540, 470, f"פרס: {m} מיליון דולר", 66, fill=GOLD)
        return cinematic(im, light=(540, 900), warm=(220, 225, 255), strength=0.8)
    if k == 9:  # Isabella's will: nothing may change -> the empty frames still hang
        if p < 0.4:
            im = night_room_bg(); d = ImageDraw.Draw(im)
            d.rectangle((0, 1250, W, H), fill=(60, 44, 32))
            q = ease(p / 0.25)
            d.rounded_rectangle((260, 1250 - 700 * q, 820, 1250 - 700 * q + 640), radius=20, fill=(245, 236, 210), outline=(150, 120, 80), width=6)
            d.text((540, 1250 - 700 * q + 90), "הצוואה", font=F(70), fill=INK, anchor="mm", direction="rtl")
            d.text((540, 1250 - 700 * q + 220), "אסור לשנות", font=F(66), fill=(170, 30, 30), anchor="mm", direction="rtl")
            d.text((540, 1250 - 700 * q + 310), "שום דבר", font=F(66), fill=(170, 30, 30), anchor="mm", direction="rtl")
            for i in range(3): d.line((340, 1250 - 700 * q + 410 + i * 50, 740, 1250 - 700 * q + 410 + i * 50), fill=(150, 140, 120), width=4)
            tag(d, 540, 330, "איזבלה גרדנר", 86)
            return cinematic(im, light=(540, 900), warm=(255, 215, 160))
        im = gallery(t); d = ImageDraw.Draw(im)
        frame(d, 300, 900, 320, 400, empty=True, lit=True)
        frame(d, 780, 900, 320, 400, empty=True, lit=True)
        q = ease((p - 0.4) * 4)
        tag(d, 540, 330, "עדיין ריקות", 96, fill=RED, tcol=WHITE)
        big(d, 540, 500, "היום", 110, col=WHITE)
        im = cinematic(im, light=(540, 900), warm=(255, 215, 150))
        return punch(im, 1 + 0.08 * q, 540, 900, shake=9 * max(0, 1 - (p - 0.4) * 8), t=t)
    if k == 10:  # CTA: empty frames + magnifying glass
        im = gallery(t); d = ImageDraw.Draw(im)
        frame(d, 300, 900, 320, 400, empty=True)
        frame(d, 780, 900, 320, 400, empty=True)
        mx, my = 540 + math.sin(t * 1.5) * 250, 880 + math.cos(t * 1.1) * 120
        d.ellipse((mx - 110, my - 110, mx + 110, my + 110), outline=GOLD, width=16)
        d.line((mx + 78, my + 78, mx + 190, my + 190), fill=(110, 80, 40), width=30)
        big(d, 540, 330, "13", 170)
        tag(d, 540, 500, "מי פותר את התעלומה?", 64, fill=WHITE)
        return cinematic(im, light=(540, 900), warm=(255, 215, 150))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        DD = {1: 3.8, 2: 3.4, 3: 8, 4: 7.4, 5: 6.7, 6: 11.6, 7: 4.6, 8: 8.4, 9: 10.6, 10: 4.2}
        shots = [(1, 0.3), (1, 3), (2, 2), (3, 2), (3, 7), (4, 2), (4, 6), (5, 2), (5, 6), (6, 2), (6, 6), (6, 10), (7, 1), (7, 4), (8, 2), (8, 7.5), (9, 2), (9, 8)]
        o = Image.new("RGB", (216 * 9, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, DD[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 9) * 216, (i // 9) * 384))
        o.save("/tmp/claude-0/-home-claude-kapsulot-zman-media/40bc0697-1d87-52f2-b81a-1b3d12239eab/scratchpad/frames033.jpg")
    else:
        total = render_video(D, 10, scene, SUBS, os.path.join(D, "..", "033.mp4"), ROOT, SUB_SIZE=58)
        print(f"{total:.1f}s")
