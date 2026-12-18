"""Video 035 (long, default voice, 019 look) – נפילת חומת ברלין 1989: טעות אחת במסיבת עיתונאים בשידור חי.
Facts (berlin.de "Opening and fall of the Berlin Wall"; Wilson Center Digital Archive transcript of the 9 Nov 1989 press
conference; Reuters/Yahoo 2014 "How the fall of the Berlin Wall was announced as an afterthought"):
- The Wall split Berlin for more than 28 years (Aug 1961 - Nov 1989).
- 9 Nov 1989, East German (GDR) Politburo spokesman Günter Schabowski held a live-broadcast press conference;
  just before it he was handed the new travel rules. They were not supposed to be released until 4 a.m. next day.
- Asked when it takes effect (6:53 p.m.), he shuffled his papers and answered "immediately, without delay".
- West German TV (ARD) led with "GDR opens border" at 8 p.m.; crowds rushed to the checkpoints.
- Bornholmer Straße: guards had no instructions; at ~11:30 p.m. the head of passport control (Harald Jäger) raised the
  barrier without official orders; about 20,000 people crossed the Bösebrücke in the following hour.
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
    1: "טעות אחת הפילה חומה",
    2: "28 שנה – עיר חתוכה לשתיים",
    3: "מזרח גרמניה, בשידור חי",
    4: "פתק: מותר לצאת מהמדינה",
    5: "אבל רק מחר...",
    6: "\"ממתי זה מתחיל?\"",
    7: "\"מיד! בלי לחכות!\"",
    8: "אלפים רצים לחומה",
    9: "בגבול: אין שום פקודה",
    10: "23:30 – המחסום עולה",
    11: "שלחו לחבר שלא קורא עד הסוף",
}
COVER = ("1989", "חומת ברלין נפלה", "בגלל טעות בשידור חי", "טעויות ששינו את העולם")
F = lambda n: ImageFont.truetype(FB, n)
SUIT = (70, 72, 80)
GUARD = (88, 96, 78)
CONC = (150, 148, 140)


def big(d, x, y, txt, size=180, col=GOLD):
    d.text((x, y), txt, font=F(size), fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 14, 30), direction="rtl")


def wall(d, y0=900, y1=1250, rise=1.0, cracks=0.0, graffiti=True, x0=0, x1=W):
    """Concrete slab wall. rise 0..1 grows it from the ground."""
    top = y1 - (y1 - y0) * rise
    for i, x in enumerate(range(x0, x1, 120)):
        d.rectangle((x, top, x + 116, y1), fill=CONC, outline=(105, 102, 96), width=4)
        d.ellipse((x - 4, top - 26, x + 124, top + 26), fill=(170, 168, 160), outline=(105, 102, 96), width=3)  # round pipe top
        if graffiti and rise > 0.9:
            col = ((220, 60, 60), (60, 160, 230), (240, 200, 60), (90, 200, 110))[i % 4]
            d.arc((x + 18, top + 60 + (i % 3) * 40, x + 98, top + 150 + (i % 3) * 40), 0, 300, fill=col, width=10)
    if cracks > 0:
        import random
        rnd = random.Random(5)
        for c in range(6):
            cx = 90 + c * 180; cy = top + 40; pts = [(cx, cy)]
            n = int(1 + 7 * cracks)
            for j in range(n):
                cx += rnd.randint(-40, 40); cy += (y1 - top) / 8; pts.append((cx, cy))
            d.line(pts, fill=(30, 30, 34), width=8)


def tv(d, x, y, w, h, on=True, t=0.0, content=None):
    d.rounded_rectangle((x - w / 2 - 24, y - h / 2 - 24, x + w / 2 + 24, y + h / 2 + 24), radius=30, fill=(60, 45, 35), outline=(25, 18, 12), width=6)
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(140, 180, 200) if on else (20, 24, 28))
    if on and content: content(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    for yy in range(int(y - h / 2), int(y + h / 2), 8):  # scanlines
        d.line((x - w / 2, yy, x + w / 2, yy), fill=(0, 0, 0), width=1)
    d.line((x - 60, y - h / 2 - 24, x - 140, y - h / 2 - 140), fill=(40, 40, 40), width=6)
    d.line((x + 60, y - h / 2 - 24, x + 140, y - h / 2 - 140), fill=(40, 40, 40), width=6)


def live(d, x, y, t):
    d.rounded_rectangle((x - 150, y - 45, x + 150, y + 45), radius=20, fill=(200, 30, 35))
    if int(t * 2) % 2 == 0: d.ellipse((x + 95, y - 15, x + 125, y + 15), fill=WHITE)
    d.text((x - 20, y), "שידור חי", font=F(52), fill=WHITE, anchor="mm", direction="rtl")


def schabo(d, x, y, s=1.0, t=0.0, arms="down", face="smile", shake=0.0):
    person(d, x, y, s, t, body=SUIT, hair="dark", arms=arms, face=face, tie=(120, 30, 30), shake=shake)
    hy = y - 205 * s
    for sx in (-1, 1):  # glasses
        hx = x + shake + sx * 13 * s - 12 * s
        d.ellipse((hx, hy - 10 * s, hx + 24 * s, hy + 12 * s), outline=INK, width=max(2, int(3 * s)))


def press_room(t, zoom_desk=False):
    im = vgrad((30, 36, 52), (52, 50, 58)); d = ImageDraw.Draw(im)
    d.rectangle((0, 380, W, 760), fill=(40, 70, 120))  # backdrop
    for x in range(0, W, 140): d.line((x, 380, x, 760), fill=(50, 82, 135), width=4)
    d.rectangle((0, 1250, W, H), fill=(45, 40, 38))
    return im


def desk(d, y=1080):
    d.rectangle((80, y, 1000, y + 170), fill=(110, 80, 55), outline=(60, 40, 28), width=6)
    for mx in (380, 470, 610, 700):
        d.line((mx, y, mx + (540 - mx) * 0.25, y - 110), fill=(30, 30, 30), width=8)
        d.ellipse((mx + (540 - mx) * 0.25 - 18, y - 140, mx + (540 - mx) * 0.25 + 18, y - 100), fill=(20, 20, 22))


def note(d, x, y, s=1.0, rot=0, small_tomorrow=True, circle=0.0):
    w, h = 420 * s, 300 * s
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(250, 246, 230), outline=(150, 130, 90), width=max(2, int(5 * s)))
    d.text((x, y - h * 0.25), "מותר לצאת", font=F(int(64 * s)), fill=INK, anchor="mm", direction="rtl")
    for i in range(2):
        d.line((x - w * 0.38, y + h * (0.0 + i * 0.12), x + w * 0.38, y + h * (0.0 + i * 0.12)), fill=(160, 155, 140), width=max(2, int(4 * s)))
    if small_tomorrow:
        d.text((x + w * 0.2, y + h * 0.36), "מחר", font=F(int(34 * s)), fill=(120, 110, 100), anchor="mm", direction="rtl")
    if circle > 0:
        cx, cy, r = x + w * 0.2, y + h * 0.36, 70 * s
        d.arc((cx - r, cy - r * 0.6, cx + r, cy + r * 0.6), 0, 360 * circle, fill=RED, width=max(3, int(9 * s)))


def journalist(d, x, y, s, t, hand=True, face="smile"):
    person(d, x, y, s, t, body=(110, 90, 60), hair="dark", arms="up" if hand else "down", face=face)


def gate_scene(t, lift=0.0):
    im = sky_night(t, 9); d = ImageDraw.Draw(im)
    d.rectangle((0, 1250, W, H), fill=(42, 42, 48))
    d.rectangle((0, 1150, W, 1250), fill=(60, 60, 66))  # road / bridge
    for x in range(0, W, 160): d.rectangle((x, 1190, x + 80, 1202), fill=(200, 200, 170))
    d.rectangle((700, 760, 960, 1150), fill=(110, 112, 104), outline=(60, 60, 58), width=6)  # guard booth
    d.rectangle((740, 820, 920, 940), fill=(250, 220, 140))
    for lx in (120, 960):  # lamps
        d.line((lx, 1150, lx, 600), fill=(70, 70, 76), width=10)
        d.ellipse((lx - 40, 570, lx + 40, 620), fill=(255, 230, 160))
    # barrier pole pivoting at (660,1060)
    ang = math.radians(80 * ease(lift))
    px, py, L = 660, 1060, 600
    ex, ey = px - L * math.cos(ang), py - L * math.sin(ang)
    for i in range(10):
        a0, a1 = i / 10, (i + 1) / 10
        d.line((px + (ex - px) * a0, py + (ey - py) * a0, px + (ex - px) * a1, py + (ey - py) * a1), fill=RED if i % 2 else WHITE, width=26)
    d.rectangle((640, 1040, 690, 1150), fill=(80, 80, 84))
    return im


def make_cover(t=0.0):
    im = sky_night(t, 5); d = ImageDraw.Draw(im)
    d.rectangle((0, 1450, W, H), fill=(40, 40, 46))
    wall(d, 1200, 1450, cracks=0.6)
    for i in range(7):
        person(d, 90 + i * 150, 1200, 0.8, t + i, body=((180, 60, 60), (60, 90, 160), (200, 170, 60))[i % 3], hair="dark", arms="up", face="wow")
    return cover(cinematic(im, light=(540, 1000), warm=(255, 215, 150)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: wall cracking while the years run 1961 -> 1989, a TV glows in front
        im = sky_night(t, 5); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, H), fill=(40, 40, 46))
        wall(d, 820, 1250, cracks=ease(p * 1.2))
        tv(d, 540, 1080, 300, 210, on=True, t=t, content=lambda dd, a, b, c, e: schabo(dd, (a + c) / 2, e + 20, 0.7, t))
        big(d, 540, 350, str(1961 + int(28 * ease(p * 1.15))), 190)
        return cinematic(im, light=(540, 1000), warm=(255, 215, 150))
    if k == 2:  # wall rises, families wave from both sides; 28 years
        im = sky_night(t, 3); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, H), fill=(40, 40, 46))
        wall(d, 820, 1250, rise=ease(p / 0.4), x0=420, x1=660, graffiti=False)
        for x in (200, 330):
            person(d, x, 1250, 1.0, t, body=(160, 70, 70), hair="dark", arms="up" if int(t * 2 + x) % 2 else "down", face="sad")
        for x in (760, 900):
            person(d, x, 1250, 1.0, t, body=(70, 100, 170), hair="dark", arms="up" if int(t * 2 + x) % 2 == 0 else "down", face="sad")
        big(d, 540, 330, f"{int(28 * ease(p * 1.1))} שנה", 170)
        tag(d, 270, 500, "מזרח", 60, fill=WHITE); tag(d, 810, 500, "מערב", 60, fill=WHITE)
        return cinematic(im, light=(540, 950), warm=(220, 225, 255), strength=0.8)
    if k == 3:  # press conference live on TV
        im = press_room(t); d = ImageDraw.Draw(im)
        schabo(d, 540, 1100, 1.5, t)
        desk(d)
        live(d, 540, 470, t)
        big(d, 540, 300, "9.11.1989", 130)
        for i in range(4):  # camera flashes
            if (int(t * 6) + i) % 5 == 0:
                fx = 120 + i * 280; d.ellipse((fx - 50, 640 - 50, fx + 50, 640 + 50), fill=(255, 255, 230))
        return cinematic(im, light=(540, 900), warm=(255, 225, 180))
    if k == 4:  # a note is handed to him: "allowed to leave"
        im = press_room(t); d = ImageDraw.Draw(im)
        schabo(d, 540, 1100, 1.5, t, arms="hold")
        desk(d)
        q = ease(p / 0.45)
        note(d, 1200 - q * 660, 700, 0.9 * (0.6 + 0.4 * q))
        tag(d, 540, 330, "גינטר שבובסקי", 80)
        return cinematic(im, light=(540, 850), warm=(255, 225, 180))
    if k == 5:  # close-up on the note: "tomorrow" in tiny letters - nobody told him
        im = vgrad((40, 34, 30), (70, 58, 46)); d = ImageDraw.Draw(im)
        note(d, 540, 860, 2.0, circle=ease((p - 0.35) * 2.5))
        tag(d, 540, 330, "אף אחד לא אמר לו", 76, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(640, 1000), warm=(255, 220, 170))
        return punch(im, 1 + 0.12 * ease((p - 0.35) * 2), 700, 1000)
    if k == 6:  # journalist asks; he shuffles the papers
        im = press_room(t); d = ImageDraw.Draw(im)
        schabo(d, 700, 1100, 1.3, t, arms="hold", face="wow", shake=math.sin(t * 9) * 4)
        desk(d)
        for i in range(4):  # papers flipping
            a = (t * 3 + i * 0.7) % 1.0
            px, py = 700 + math.sin(i * 2 + t * 4) * 120, 1040 - a * 220
            d.polygon([(px - 50, py), (px + 50, py - 15), (px + 45, py + 55), (px - 55, py + 65)], fill=(250, 246, 230), outline=(150, 130, 90))
        journalist(d, 180, 1250, 1.2, t)
        if p > 0.1:
            bubble(d, 330, 600, "ממתי זה מתחיל?", 0.6 + 0.4 * ease((p - 0.1) * 4), size=62)
        tag(d, 540, 330, "עיתונאי שואל", 76)
        return cinematic(im, light=(540, 900), warm=(255, 225, 180))
    if k == 7:  # PUNCH: "immediately!"
        im = press_room(t); d = ImageDraw.Draw(im)
        schabo(d, 540, 1100, 1.5, t, arms="point", face="smile")
        desk(d)
        q = ease(p * 4)
        bubble(d, 540, 640, "מיד! בלי לחכות!", 0.6 + 0.5 * q, size=70, col=GOLD)
        live(d, 540, 470, t)
        im = cinematic(im, light=(540, 850), warm=(255, 225, 180))
        return punch(im, 1 + 0.1 * q, 540, 800, shake=12 * max(0, 1 - p * 3), t=t)
    if k == 8:  # TV news -> crowd runs to the wall
        im = sky_night(t, 7); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, H), fill=(40, 40, 46))
        wall(d, 900, 1250, x0=720, x1=W)
        n = 3 + int(12 * ease(p * 1.2))
        for i in range(n):
            x = -100 + ((t * 260 + i * 97) % 820)
            person(d, x, 1250 - (i % 3) * 30, 0.8, t + i, body=((180, 60, 60), (60, 90, 160), (200, 170, 60), (90, 140, 90))[i % 4], hair="dark", arms="up" if i % 2 else "down")
        tv(d, 540, 520, 380, 220, content=lambda dd, a, b, c, e: dd.text(((a + c) / 2, (b + e) / 2), "הגבול פתוח!", font=F(58), fill=RED, anchor="mm", direction="rtl"))
        tag(d, 540, 330, "שעה אחרי – בחדשות", 66, fill=WHITE)
        return cinematic(im, light=(540, 900), warm=(220, 225, 255), strength=0.8)
    if k == 9:  # the border: officer with no orders, the phone keeps ringing
        im = gate_scene(t); d = ImageDraw.Draw(im)
        person(d, 830, 1150, 1.1, t, body=GUARD, hair="dark", face="wow")
        d.rectangle((790, 1150 - 205 * 1.1 - 50, 870, 1150 - 205 * 1.1 - 30), fill=GUARD)  # cap
        for i in range(8):
            person(d, 80 + i * 60, 1150, 0.7, t + i, body=((180, 60, 60), (60, 90, 160))[i % 2], hair="dark", arms="up" if (int(t * 3) + i) % 2 else "down")
        tag(d, 540, 330, "הרלד יגר", 86)
        if p > 0.4:
            bubble(d, 830, 700, "אין פקודות?!", 0.6 + 0.4 * ease((p - 0.4) * 4), size=58)
        return cinematic(im, light=(760, 950), warm=(255, 225, 160))
    if k == 10:  # 23:30 the barrier goes up, people flood across; 0 -> 20,000
        q = ease((p - 0.05) / 0.35)
        im = gate_scene(t, lift=q); d = ImageDraw.Draw(im)
        person(d, 830, 1150, 1.1, t, body=GUARD, hair="dark", arms="up" if q > 0.9 else "down")
        d.rectangle((790, 1150 - 205 * 1.1 - 50, 870, 1150 - 205 * 1.1 - 30), fill=GUARD)
        n = 6 + int(14 * q)
        for i in range(n):
            x = 60 + ((t * 300 * q + i * 73) % 1000)
            person(d, x, 1150 + (i % 2) * 20, 0.7, t + i, body=((180, 60, 60), (60, 90, 160), (200, 170, 60))[i % 3], hair="dark", arms="up")
        num = int(20000 * ease((p - 0.35) / 0.6))
        big(d, 540, 330, f"{num:,}", 170)
        clock = "23:30"
        d.rounded_rectangle((420, 440, 660, 530), radius=18, fill=(12, 12, 16), outline=RED, width=5)
        d.text((540, 485), clock, font=F(70), fill=(255, 80, 70), anchor="mm")
        im = cinematic(im, light=(540, 950), warm=(255, 225, 160))
        if p > 0.35:
            return punch(im, 1 + 0.07 * ease((p - 0.35) * 3), 540, 900, shake=8 * max(0, 1 - (p - 0.35) * 6), t=t)
        return im
    if k == 11:  # CTA: people on the wall, fireworks
        im = sky_night(t, 4); d = ImageDraw.Draw(im)
        for i in range(4):
            ph = (t * 0.7 + i * 0.29) % 1.0; cx, cy = 170 + i * 250, 560 + (i % 2) * 120; r = 30 + ph * 150
            for a in range(12):
                ang = a * math.pi / 6
                d.ellipse((cx + math.cos(ang) * r - 7, cy + math.sin(ang) * r - 7, cx + math.cos(ang) * r + 7, cy + math.sin(ang) * r + 7), fill=(GOLD, WHITE, (230, 80, 80))[i % 3])
        d.rectangle((0, 1250, W, H), fill=(40, 40, 46))
        wall(d, 1000, 1250, cracks=1.0)
        for i in range(7):
            person(d, 90 + i * 150, 975 - abs(math.sin(t * 5 + i)) * 25, 0.75, t + i, body=((180, 60, 60), (60, 90, 160), (200, 170, 60))[i % 3], hair="dark", arms="up", face="smile")
        big(d, 540, 330, "1989", 190)
        return cinematic(im, light=(540, 900), warm=(255, 215, 150))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        DD = {1: 3, 2: 6.8, 3: 6.5, 4: 6.3, 5: 4.4, 6: 5, 7: 3, 8: 4.6, 9: 6.4, 10: 6.5, 11: 3.4}
        shots = [(1, 0.3), (1, 2.5), (2, 1), (2, 5), (3, 2), (4, 1), (4, 5), (5, 1), (5, 4), (6, 3), (7, 0.5), (7, 2.5), (8, 1), (8, 4), (9, 4), (10, 1), (10, 5), (11, 2)]
        o = Image.new("RGB", (216 * 9, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, DD[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=74)
            o.paste(im.resize((216, 384)), ((i % 9) * 216, (i // 9) * 384))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/frames035.jpg")
    else:
        total = render_video(D, 11, scene, SUBS, os.path.join(D, "..", "035.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
