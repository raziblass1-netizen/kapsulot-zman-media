"""Video 020 (long, dramatic, default voice) – אולימפיאדת מינכן 1972. Same look as 019 (Operation Solomon).
Facts (Wikipedia, Times of Israel): 5 Sep 1972, 8 Black September members climbed the village fence ~4:10am, helped
unknowingly by athletes sneaking back in; Weinberg and Romano fought and were killed; Gutfreund held the door so
Sokolovsky escaped through a window; 9 hostages; Mossad chief Zamir says he offered Sayeret Matkal and was refused
(German minister denies); failed police rescue at Fürstenfeldbruck, all 9 killed; 3 attackers captured, freed after
the Lufthansa 615 hijack on 29 Oct 1972; Meir authorised Mossad to hunt those responsible; Ankie Spitzer fought
49 years until a moment of silence at the Tokyo opening ceremony (23 Jul 2021)."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v019", os.path.join(ROOT, "videos", "019", "make_video.py"))
v019 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v019)
tag, big, sky_night, israel_flag, jumbo, BLUE = v019.tag, v019.big, v019.sky_night, v019.israel_flag, v019.jumbo, v019.BLUE

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "11 ישראלים נסעו לאולימפיאדה – ולא חזרו הביתה",
    2: "מינכן 1972: גרמניה רוצה פנים חדשות – כמעט בלי אבטחה",
    3: "04:10 – שמונה מחבלים מטפסים על הגדר",
    4: "משה וינברג ויוסף רומנו נלחמים בהם – ונרצחים",
    5: "יוסף גוטפרוינד חוסם את הדלת – חבר בורח מהחלון",
    6: "לפי ראש המוסד: ישראל הציעה את סיירת מטכ\"ל. גרמניה סירבה",
    7: "החילוץ בשדה התעופה נכשל – כל תשעת בני הערובה נרצחים",
    8: "3 מחבלים שוחררו אחרי פחות מחודשיים. המוסד יוצא לדרך",
    9: "49 שנה עד דקת דומייה אחת. יהי זכרם ברוך",
}
COVER = ("11", "ישראלים נסעו לאולימפיאדה", "ולא חזרו הביתה", "מינכן 1972")
F = lambda n: ImageFont.truetype(FB, n)
RINGS = [((0, 129, 200), -2, 0), ((20, 20, 20), 0, 0), ((238, 51, 78), 2, 0), ((252, 177, 49), -1, 1), ((0, 166, 81), 1, 1)]


def rings(d, cx, cy, r=70, w=12):
    for col, ix, iy in RINGS:
        x, y = cx + ix * r * 1.1, cy + iy * r * 0.9
        d.ellipse((x - r, y - r, x + r, y + r), outline=col if col != (20, 20, 20) else (235, 235, 235), width=w)


def candle(d, x, y, s=1.0, t=0.0, i=0):
    d.rounded_rectangle((x - 16 * s, y - 70 * s, x + 16 * s, y), radius=int(6 * s), fill=(245, 240, 225))
    fl = 1 + 0.12 * math.sin(t * 9 + i * 1.7)
    d.ellipse((x - 26 * s * fl, y - 125 * s * fl, x + 26 * s * fl, y - 62 * s), fill=(255, 200, 90))
    d.ellipse((x - 12 * s, y - 108 * s * fl, x + 12 * s, y - 70 * s), fill=(255, 245, 200))


def athlete(d, x, y, s=1.0, t=0.0, face="smile"):
    person(d, x, y, s, t, body=(235, 238, 245), hair="dark", face=face, tie=BLUE)


def building(d, t, lit=(2, 5)):
    d.rectangle((140, 420, 940, 1250), fill=(70, 72, 82), outline=(110, 112, 125), width=6)
    for r in range(4):
        d.rectangle((140, 560 + r * 170, 940, 585 + r * 170), fill=(95, 98, 110))  # balconies
        for c in range(5):
            on = (r * 5 + c) in lit
            d.rectangle((190 + c * 150, 610 + r * 170, 280 + c * 150, 700 + r * 170), fill=(250, 210, 120) if on else (30, 34, 50))
    d.text((540, 470), "31", font=F(60), fill=(200, 200, 210), anchor="mm")


def make_cover(t=0.0):
    im = sky_night(t, 11); d = ImageDraw.Draw(im)
    for i in range(11):
        candle(d, 120 + i * 84, 1420, 1.0, t, i)
    rings(d, 540, 1180, 60, 10)
    return cover(cinematic(im, light=(540, 1300), warm=(255, 200, 140)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # 11 athletes slam in, then each becomes a candle
        im = sky_night(t, 11); d = ImageDraw.Draw(im)
        for i in range(11):
            x = 110 + (i % 6) * 172 + (86 if i >= 6 else 0); y = 900 if i < 6 else 1200
            turn = lt > 1.4 + i * 0.13
            if turn: candle(d, x, y - 20, 1.25, t, i)
            elif lt > i * 0.05: athlete(d, x, y, 0.72, t)
        big(d, 540, 330, "11", 220)
        im = cinematic(im, light=(540, 1000), warm=(255, 200, 140))
        return im
    if k == 2:  # Munich 1972, light security
        im = vgrad((110, 170, 220), (220, 235, 245)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1180, W, H), fill=(120, 170, 95))
        rings(d, 540, 640, 95, 16)
        tag(d, 540, 330, "מינכן 1972", 80)
        if p > 0.35: tag(d, 540, 930, "36 שנה אחרי ברלין 1936", 54, fill=WHITE)
        if p > 0.65:
            person(d, 820, 1250, 1.0, t, body=(120, 170, 210), hair="dark", face="smile")
            tag(d, 540, 1080, "כמעט בלי אבטחה", 62, fill=RED, tcol=WHITE)
        return cinematic(im, light=(540, 800), warm=(255, 230, 190), strength=0.6)
    if k == 3:  # 04:10, climbing the fence
        im = sky_night(t, 12); d = ImageDraw.Draw(im)
        d.rectangle((0, 1180, W, H), fill=(25, 35, 30))
        for x in range(0, W, 40):
            d.line((x, 820, x + 80, 1180), fill=(120, 125, 135), width=3); d.line((x + 80, 820, x, 1180), fill=(120, 125, 135), width=3)
        d.line((0, 820, W, 820), fill=(160, 165, 175), width=8)
        for i in range(8):
            q = ease(min(1, max(0, p * 1.6 - i * 0.08)))
            x = 120 + i * 120; y = 1250 - q * 420 + (380 if q > 0.98 else 0) * 0
            d.ellipse((x - 26, y - 230, x + 26, y - 178), fill=(62, 62, 76), outline=(140, 140, 155), width=3)
            d.rounded_rectangle((x - 34, y - 180, x + 34, y - 60), radius=16, fill=(62, 62, 76), outline=(140, 140, 155), width=3)
        tag(d, 540, 330, "04:10", 100)
        if p > 0.5: tag(d, 540, 500, "8 מחבלים", 70, fill=RED, tcol=WHITE)
        return cinematic(im, light=(540, 1000), warm=(200, 210, 255))
    if k == 4:  # Weinberg and Romano
        im = sky_night(t, 13); d = ImageDraw.Draw(im)
        building(d, t, lit=(2, 7, 12) if p < 0.5 else (2,))
        if p < 0.5:
            tag(d, 540, 330, "דירות המשלחת הישראלית", 60)
            return cinematic(im, light=(540, 800), warm=(255, 210, 150))
        im = vgrad((10, 12, 22), (28, 30, 46)); d = ImageDraw.Draw(im)
        for i, (x, nm, role) in enumerate(((310, "משה וינברג", "מאמן היאבקות"), (770, "יוסף רומנו", "מרים משקולות"))):
            candle(d, x, 1050, 2.0, t, i)
            tag(d, x, 1150, nm, 54, fill=WHITE)
            d.text((x, 1250), role, font=F(42), fill=(210, 210, 220), anchor="mm", direction="rtl")
        tag(d, 540, 330, "נלחמו בהם", 76)
        return cinematic(im, light=(540, 950), warm=(255, 200, 140))
    if k == 5:  # door held, escape through window, 9 hostages
        im = vgrad((40, 38, 46), (22, 20, 28)); d = ImageDraw.Draw(im)
        d.rectangle((120, 460, 520, 1200), fill=(110, 80, 55), outline=(70, 50, 35), width=10)
        d.ellipse((460, 820, 490, 850), fill=GOLD)
        push = math.sin(t * 14) * 6 * (1 if p < 0.55 else 0)
        person(d, 600 + push, 1200, 1.6, t, body=(235, 238, 245), hair="dark", arms="up", face="sad", tie=BLUE)
        d.rectangle((700, 480, 1000, 800), fill=(25, 35, 70), outline=(200, 200, 210), width=10)
        if p > 0.2:
            q = ease(min(1, (p - 0.2) * 3))
            jx, jy = 850 + q * 260, 700 - math.sin(q * math.pi) * 120 + q * 260
            if q < 0.98: person(d, jx, jy, 0.9, t, body=(235, 238, 245), hair="dark", arms="up", face="wow")
        if p < 0.55: tag(d, 540, 330, "חוסם את הדלת", 72)
        else:
            tag(d, 540, 330, "9 בני ערובה", 90, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(540, 850), warm=(255, 200, 140))
        return punch(im, 1 + (0.1 * ease((p - 0.55) * 4) if p > 0.55 else 0), 540, 700, t=t)
    if k == 6:  # Sayeret Matkal offer refused
        im = vgrad((10, 20, 50), (30, 50, 100)); d = ImageDraw.Draw(im)
        israel_flag(d, 120, 420, 1.2, t)
        for i in range(6):
            x = 470 + (i % 3) * 170; y = 1000 + (i // 3) * 200
            person(d, x, y, 0.85, t, body=(80, 100, 70), hair="dark", face="smile")
        tag(d, 540, 330, "סיירת מטכ\"ל מוכנה", 66)
        if p > 0.55:
            d.line((380, 640, 1020, 1260), fill=RED, width=26); d.line((1020, 640, 380, 1260), fill=RED, width=26)
            tag(d, 540, 500, "גרמניה מסרבת", 72, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(640, 900), warm=(220, 220, 255))
        return punch(im, 1 + (0.12 * ease((p - 0.55) * 4) if p > 0.55 else 0), 700, 950, shake=10 * max(0, 1 - abs(p - 0.58) * 10), t=t)
    if k == 7:  # airbase at night, rescue fails
        im = sky_night(t, 14); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, H), fill=(40, 40, 46))
        for i in range(7): d.rectangle((40 + i * 160, 1180, 120 + i * 160, 1192), fill=(220, 220, 220))
        for hx in (300, 760):
            d.ellipse((hx - 120, 960, hx + 120, 1100), fill=(70, 80, 70))
            d.rectangle((hx + 100, 1010, hx + 250, 1035), fill=(70, 80, 70))
            d.line((hx - 200, 950, hx + 200, 950), fill=(50, 55, 50), width=10)
        for i in range(6):
            if math.sin(t * 7 + i * 2.1) > 0.7:
                fx, fy = 140 + i * 160, 900 - (i % 2) * 120
                d.ellipse((fx - 20, fy - 20, fx + 20, fy + 20), fill=(255, 230, 150))
        tag(d, 540, 330, "שדה התעופה, בלילה", 66)
        if p > 0.55:
            ov = Image.new("RGB", (W, H), (0, 0, 0)); im = Image.blend(im, ov, 0.55 * ease((p - 0.55) * 4)); d = ImageDraw.Draw(im)
            for i in range(9): candle(d, 140 + i * 100, 1250, 1.0, t, i)
            big(d, 540, 600, "9", 240, col=WHITE)
        return cinematic(im, light=(540, 1000), warm=(255, 200, 140))
    if k == 8:  # released, Mossad
        im = vgrad((18, 22, 34), (40, 44, 60)); d = ImageDraw.Draw(im)
        if p < 0.5:
            for i, x in enumerate((330, 540, 750)):
                d.ellipse((x - 40, 760, x + 40, 840), fill=(62, 62, 76), outline=(140, 140, 155), width=3); d.rounded_rectangle((x - 55, 840, x + 55, 1060), radius=26, fill=(62, 62, 76), outline=(140, 140, 155), width=3)
            jumbo(d, 540 + (p / 0.5) * 500, 520, 0.55, t, stripe=False)
            tag(d, 540, 330, "שוחררו אחרי פחות מחודשיים", 58, fill=RED, tcol=WHITE)
            return cinematic(im, light=(540, 800), warm=(255, 210, 160))
        q = (p - 0.5) / 0.5
        im = vgrad((14, 16, 24), (30, 32, 42)); d = ImageDraw.Draw(im)
        d.rectangle((150, 1000, 930, 1060), fill=(90, 60, 40))
        person(d, 540, 1000, 1.7, t, body=(40, 45, 60), hair="dark", face="sad")
        israel_flag(d, 850, 520, 0.9, t)
        for i in range(3):
            x = 210 + i * 230; y = 1250 - ease(min(1, q * 2 - i * 0.2)) * 40
            d.rounded_rectangle((x - 70, y - 100, x + 70, y), radius=10, fill=(240, 235, 215))
            d.ellipse((x - 30, y - 80, x + 30, y - 20), fill=(110, 110, 120))
            d.line((x - 40, y - 85, x + 40, y - 15), fill=RED, width=8)
        tag(d, 540, 330, "גולדה מאיר שולחת את המוסד", 58)
        return cinematic(im, light=(540, 900), warm=(255, 210, 160))
    if k == 9:  # 49 years, Tokyo, silence
        im = sky_night(t, 15); d = ImageDraw.Draw(im)
        d.chord((-200, 980, W + 200, 1500), 180, 360, fill=(40, 44, 60))
        for i in range(14):
            lx = 60 + i * 74; d.ellipse((lx - 10, 1000 - abs(7 - i) * 8, lx + 10, 1020 - abs(7 - i) * 8), fill=(255, 250, 220))
        for i in range(11): candle(d, 110 + i * 86, 1240, 1.0, t, i)
        if p < 0.45:
            yrs = int(49 * ease(p / 0.45))
            big(d, 540, 420, f"{yrs}", 240)
            tag(d, 540, 620, "שנים של מאבק", 62, fill=WHITE)
        else:
            rings(d, 540, 560, 70, 12)
            tag(d, 540, 330, "טוקיו: דקת דומייה", 70)
            if p > 0.7: tag(d, 540, 800, "יהי זכרם ברוך", 66, fill=WHITE)
        return cinematic(im, light=(540, 900), warm=(255, 210, 150))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 0.4), (1, 3.2), (2, 7), (3, 6), (4, 2), (4, 6), (5, 3), (5, 6), (6, 2), (6, 5), (7, 2), (7, 7), (8, 2), (8, 7), (9, 2), (9, 10)]
        o = Image.new("RGB", (216 * 8, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            dd = {1: 4, 2: 8, 3: 7, 4: 7, 5: 7, 6: 5.5, 7: 8, 8: 8, 9: 11}[k]
            im = scene(k, lt, dd, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
        o.save("/tmp/f020.jpg")
        make_cover().resize((432, 768)).save("/tmp/c020.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "020.mp4"), ROOT, SUB_SIZE=60)
        print(f"{total:.1f}s")
